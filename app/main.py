"""FastAPI single-microservice entry point for Attendance Sheet PDF Generator."""

from __future__ import annotations

import io
import json
import re
import zipfile
from pathlib import Path
from typing import Literal
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from app.calendar_service import ENGLISH_MONTHS, get_attendance_days
from app.pdf_generator import (
    AttendanceFormInput,
    generate_attendance_pdf,
    generate_bulk_combined_pdf,
)


BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Attendance Sheet PDF Service",
    version="1.0.0",
    description="Lightweight microservice generating A4 Arabic RTL attendance PDFs.",
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class HolidayEntry(BaseModel):
    """A working day marked as a holiday with merged cell label."""

    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    label: str = Field(..., min_length=1, max_length=120)


class AttendanceRequest(BaseModel):
    """Request payload for generating an attendance sheet PDF."""

    name: str = Field(..., min_length=1, max_length=120)
    company: str = Field(..., min_length=1, max_length=150)
    position: str = Field(..., min_length=1, max_length=120)
    project_name: str = Field(..., min_length=1, max_length=150)
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    filename_name: str | None = Field(default=None, max_length=80)
    signatory_name: str = Field(
        default="أحمد بن عبدالله بن خميس المعمري", max_length=120
    )
    signatory_title: str = Field(
        default="مدير دائرة النظم والخدمات الإلكترونية بالندب", max_length=150
    )
    weekend_days: list[int] = Field(default_factory=lambda: [4, 5])
    excluded_dates: list[str] = Field(default_factory=list)
    holidays: list[HolidayEntry] = Field(default_factory=list)
    inline: bool = False

    @field_validator("name", "company", "position", "project_name")
    @classmethod
    def strip_required(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned

    @field_validator("weekend_days")
    @classmethod
    def validate_weekdays(cls, values: list[int]) -> list[int]:
        for d in values:
            if not (0 <= d <= 6):
                raise ValueError("Weekday values must be between 0 (Mon) and 6 (Sun).")
        return sorted(set(values))


class BulkEmployeeItem(BaseModel):
    """Single employee row inside a bulk generation request."""

    name: str = Field(..., min_length=1, max_length=120)
    company: str = Field(..., min_length=1, max_length=150)
    position: str = Field(..., min_length=1, max_length=120)
    project_name: str = Field(..., min_length=1, max_length=150)
    filename_name: str | None = Field(default=None, max_length=80)

    @field_validator("name", "company", "position", "project_name")
    @classmethod
    def strip_required(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Employee field cannot be blank.")
        return cleaned


class BulkAttendanceRequest(BaseModel):
    """Request payload for bulk attendance generation across multiple employees."""

    employees: list[BulkEmployeeItem] = Field(..., min_length=1, max_length=200)
    year: int = Field(..., ge=1900, le=2100)
    month: int = Field(..., ge=1, le=12)
    signatory_name: str = Field(
        default="أحمد بن عبدالله بن خميس المعمري", max_length=120
    )
    signatory_title: str = Field(
        default="مدير دائرة النظم والخدمات الإلكترونية بالندب", max_length=150
    )
    weekend_days: list[int] = Field(default_factory=lambda: [4, 5])
    excluded_dates: list[str] = Field(default_factory=list)
    holidays: list[HolidayEntry] = Field(default_factory=list)
    output_mode: Literal["zip", "pdf"] = "zip"

    @field_validator("weekend_days")
    @classmethod
    def validate_weekdays(cls, values: list[int]) -> list[int]:
        for d in values:
            if not (0 <= d <= 6):
                raise ValueError("Weekday values must be between 0 (Mon) and 6 (Sun).")
        return sorted(set(values))


def _sanitize_filename_part(raw: str, fallback: str = "Employee") -> str:
    """Strip filesystem-unsafe characters from a filename segment."""
    cleaned = re.sub(r'[\\/:*?"<>|]+', "", raw).strip()
    return cleaned or fallback


def _build_content_disposition(
    display_name: str, year: int, month: int, inline: bool
) -> str:
    """Build RFC 6266 Content-Disposition header supporting Arabic & ASCII names."""
    month_name = ENGLISH_MONTHS[month]
    raw_name = _sanitize_filename_part(display_name)
    utf8_filename = f"Attendance {raw_name} {year} {month_name}.pdf"

    ascii_name = re.sub(r"[^A-Za-z0-9 _.-]+", "", raw_name).strip() or "Employee"
    ascii_filename = f"Attendance {ascii_name} {year} {month_name}.pdf"

    disposition = "inline" if inline else "attachment"
    encoded_utf8 = quote(utf8_filename)
    return f'{disposition}; filename="{ascii_filename}"; filename*=UTF-8\'\'{encoded_utf8}'


@app.get("/", include_in_schema=False)
def serve_ui() -> FileResponse:
    """Serve the single-page web UI."""
    return FileResponse(
        STATIC_DIR / "index.html",
        headers={"Cache-Control": "no-store"},
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    """Container health check endpoint."""
    return {"status": "ok"}


@app.get("/api/preview-days")
def preview_days(
    year: int = Query(..., ge=1900, le=2100),
    month: int = Query(..., ge=1, le=12),
    weekend_days: str = Query(default="4,5"),
    excluded_dates: str = Query(default=""),
    holidays: str = Query(default="{}"),
) -> dict:
    """Preview the automatically identified working days and holiday rows."""
    try:
        wknd = {int(x.strip()) for x in weekend_days.split(",") if x.strip()}
        for d in wknd:
            if not (0 <= d <= 6):
                raise ValueError("Invalid weekday index.")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    excluded = {x.strip() for x in excluded_dates.split(",") if x.strip()}

    try:
        parsed_holidays = json.loads(holidays) if holidays.strip() else {}
        if not isinstance(parsed_holidays, dict):
            raise ValueError("holidays must be a JSON object mapping YYYY-MM-DD to label.")
    except (json.JSONDecodeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    days = get_attendance_days(
        year=year,
        month=month,
        weekend_days=wknd,
        excluded_dates=excluded,
        holidays=parsed_holidays,
    )

    return {
        "year": year,
        "month": month,
        "month_name": ENGLISH_MONTHS[month],
        "total_working_days": len(days),
        "days": [
            {
                "serial": d.serial,
                "date_iso": d.date_iso,
                "day_ar": d.day_ar,
                "holiday_text": d.holiday_text,
            }
            for d in days
        ],
    }


@app.post("/api/generate-pdf")
def generate_pdf_endpoint(payload: AttendanceRequest) -> Response:
    """Generate and return the attendance sheet PDF document."""
    holiday_map = {h.date: h.label for h in payload.holidays}
    days = get_attendance_days(
        year=payload.year,
        month=payload.month,
        weekend_days=set(payload.weekend_days),
        excluded_dates=set(payload.excluded_dates),
        holidays=holiday_map,
    )

    if not days:
        raise HTTPException(
            status_code=422,
            detail="No working days remain for the selected month and weekend/exclusion rules.",
        )

    form = AttendanceFormInput(
        name=payload.name,
        company=payload.company,
        position=payload.position,
        project_name=payload.project_name,
        year=payload.year,
        month=payload.month,
        signatory_name=payload.signatory_name,
        signatory_title=payload.signatory_title,
    )

    pdf_bytes = generate_attendance_pdf(form, days)
    filename_label = (payload.filename_name or "").strip() or payload.name
    content_disp = _build_content_disposition(
        filename_label, payload.year, payload.month, payload.inline
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": content_disp},
    )


@app.post("/api/generate-bulk")
def generate_bulk_endpoint(payload: BulkAttendanceRequest) -> Response:
    """Generate attendance sheets for multiple employees as a ZIP or combined PDF."""
    holiday_map = {h.date: h.label for h in payload.holidays}
    days = get_attendance_days(
        year=payload.year,
        month=payload.month,
        weekend_days=set(payload.weekend_days),
        excluded_dates=set(payload.excluded_dates),
        holidays=holiday_map,
    )

    if not days:
        raise HTTPException(
            status_code=422,
            detail="No working days remain for the selected month and weekend/exclusion rules.",
        )

    forms = [
        AttendanceFormInput(
            name=emp.name,
            company=emp.company,
            position=emp.position,
            project_name=emp.project_name,
            year=payload.year,
            month=payload.month,
            signatory_name=payload.signatory_name,
            signatory_title=payload.signatory_title,
        )
        for emp in payload.employees
    ]

    month_name = ENGLISH_MONTHS[payload.month]

    if payload.output_mode == "pdf":
        combined_bytes = generate_bulk_combined_pdf(forms, days)
        out_name = f"Attendance Bulk {payload.year} {month_name}.pdf"
        return Response(
            content=combined_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{out_name}"'},
        )

    zip_buffer = io.BytesIO()
    used_names: dict[str, int] = {}
    with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for emp, form in zip(payload.employees, forms):
            pdf_bytes = generate_attendance_pdf(form, days)
            label = _sanitize_filename_part((emp.filename_name or "").strip() or emp.name)
            base = f"Attendance {label} {payload.year} {month_name}"
            count = used_names.get(base, 0) + 1
            used_names[base] = count
            entry_name = f"{base}.pdf" if count == 1 else f"{base} ({count}).pdf"
            zf.writestr(entry_name, pdf_bytes)

    zip_name = f"Attendance Bulk {payload.year} {month_name}.zip"
    return Response(
        content=zip_buffer.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{zip_name}"'},
    )
