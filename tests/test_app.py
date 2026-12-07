"""Unit and integration tests for the Attendance Sheet PDF microservice."""

from __future__ import annotations

import io
import zipfile

from fastapi.testclient import TestClient

from app.calendar_service import get_attendance_days
from app.main import app


client = TestClient(app)


def test_october_2026_working_days_match_reference() -> None:
    """October 2026 with Sun-Thu workweek must have 21 working days (Oct 1 to Oct 29)."""
    days = get_attendance_days(2026, 10)
    assert len(days) == 21
    assert days[0].serial == 1
    assert days[0].date_iso == "2026-10-01"
    assert days[0].day_ar == "الخميس"
    assert days[1].date_iso == "2026-10-04"
    assert days[1].day_ar == "الاحد"
    assert days[-1].serial == 21
    assert days[-1].date_iso == "2026-10-29"
    assert days[-1].day_ar == "الخميس"


def test_holiday_keeps_row_with_label() -> None:
    """Holiday entries keep their row and serial number while carrying holiday_text."""
    days = get_attendance_days(
        2026,
        10,
        holidays={"2026-10-15": "إجازة رسمية"},
    )
    assert len(days) == 21
    row_11 = days[10]
    assert row_11.serial == 11
    assert row_11.date_iso == "2026-10-15"
    assert row_11.holiday_text == "إجازة رسمية"


def test_leap_year_february_2024() -> None:
    """February 2024 includes leap day 2024-02-29 (Thursday)."""
    days = get_attendance_days(2024, 2)
    assert days[-1].date_iso == "2024-02-29"
    assert days[-1].day_ar == "الخميس"


def test_health_and_ui_endpoints() -> None:
    """Health check and root HTML UI return 200 OK."""
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    ui = client.get("/")
    assert ui.status_code == 200
    assert "Attendance Sheet PDF Generator" in ui.text
    assert 'value="صفوان سي كي"' in ui.text
    assert 'value="تكنولوجيا الرؤية ش م م"' in ui.text
    assert 'value="مشروع الانتخابات"' in ui.text
    assert "Multiple Employees" in ui.text
    assert "Multiple Employees (Bulk)" not in ui.text
    assert 'id="btnLangToggle"' in ui.text
    assert "العربية" in ui.text


def test_preview_days_endpoint() -> None:
    """Preview endpoint returns calculated days and holiday labels."""
    resp = client.get(
        "/api/preview-days",
        params={
            "year": 2026,
            "month": 10,
            "holidays": '{"2026-10-22": "National Holiday"}',
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_working_days"] == 21
    assert data["month_name"] == "October"
    row_22 = next(d for d in data["days"] if d["date_iso"] == "2026-10-22")
    assert row_22["holiday_text"] == "National Holiday"


def test_generate_pdf_endpoint_returns_valid_two_page_pdf() -> None:
    """POST /api/generate-pdf returns a valid 2-page PDF with expected headers."""
    resp = client.post(
        "/api/generate-pdf",
        json={
            "name": "صفوان سي كي",
            "company": "تكنولوجيا الرؤية ش م م",
            "position": "مبرمج",
            "project_name": "مبرمج",
            "year": 2026,
            "month": 10,
            "filename_name": "Safvan",
            "holidays": [{"date": "2026-10-15", "label": "إجازة رسمية"}],
        },
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert 'filename="Attendance Safvan 2026 October.pdf"' in resp.headers["content-disposition"]
    assert resp.content.startswith(b"%PDF-")
    # Verify 2 pages exist in PDF structure
    assert resp.content.count(b"/Type /Page\n") == 2 or resp.content.count(b"/Type /Page") >= 2


def test_generate_bulk_zip_and_deduplication() -> None:
    """POST /api/generate-bulk with output_mode=zip creates one PDF per employee."""
    resp = client.post(
        "/api/generate-bulk",
        json={
            "employees": [
                {
                    "name": "صفوان سي كي",
                    "company": "تكنولوجيا الرؤية ش م م",
                    "position": "مبرمج",
                    "project_name": "مبرمج",
                    "filename_name": "Safvan",
                },
                {
                    "name": "صفوان سي كي",
                    "company": "تكنولوجيا الرؤية ش م م",
                    "position": "مبرمج",
                    "project_name": "مشروع 2",
                    "filename_name": "Safvan",
                },
            ],
            "year": 2026,
            "month": 10,
            "output_mode": "zip",
        },
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        names = zf.namelist()
        assert names == [
            "Attendance Safvan 2026 October.pdf",
            "Attendance Safvan 2026 October (2).pdf",
        ]
        for entry in names:
            assert zf.read(entry).startswith(b"%PDF-")


def test_generate_bulk_combined_pdf() -> None:
    """POST /api/generate-bulk with output_mode=pdf combines all employees into one PDF."""
    resp = client.post(
        "/api/generate-bulk",
        json={
            "employees": [
                {
                    "name": "صفوان سي كي",
                    "company": "تكنولوجيا الرؤية ش م م",
                    "position": "مبرمج",
                    "project_name": "مبرمج",
                },
                {
                    "name": "علي بن سالم",
                    "company": "تكنولوجيا الرؤية ش م م",
                    "position": "محلل نظم",
                    "project_name": "منصة الخدمات",
                },
            ],
            "year": 2026,
            "month": 10,
            "output_mode": "pdf",
        },
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content.startswith(b"%PDF-")
    assert resp.content.count(b"/Type /Page\n") == 4 or resp.content.count(b"/Type /Page") >= 4
