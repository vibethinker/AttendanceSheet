"""Exact-layout A4 Arabic Attendance Sheet PDF generator using fpdf2 + uharfbuzz."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import TextMode

from app.calendar_service import AttendanceDay


BASE_DIR = Path(__file__).resolve().parent.parent
LOCAL_FONTS_DIR = BASE_DIR / "assets" / "fonts"
WINDOWS_FONTS_DIR = Path(r"C:\Windows\Fonts")

# A4 Portrait dimensions in points (matches reference PDF MediaBox [0 0 595.32 841.92])
PAGE_WIDTH = 595.32
PAGE_HEIGHT = 841.92

# Shading color from reference PDF (0.851 g -> 217/255)
SHADE_RGB = (217, 217, 217)

# Table geometry (derived from Page 1 of reference PDF, RTL column order)
# Columns right-to-left: م | اليوم | التاريخ | الحضور | الانصراف | ملاحظات
COL_SPECS = [
    {"key": "serial", "label": "م", "x": 476.26, "w": 35.40},
    {"key": "day", "label": "اليوم", "x": 419.59, "w": 55.10},
    {"key": "date", "label": "التاريخ", "x": 340.03, "w": 78.12},
    {"key": "in", "label": "الحضور", "x": 283.49, "w": 55.10},
    {"key": "out", "label": "الانصراف", "x": 217.85, "w": 64.08},
    {"key": "notes", "label": "ملاحظات", "x": 81.50, "w": 134.90},
]

# Span for merged holiday row (الحضور + الانصراف + ملاحظات)
MERGED_HOLIDAY_X = 81.50
MERGED_HOLIDAY_W = (283.49 + 55.10) - 81.50  # 257.09 pt (includes inner gaps)

TABLE_LEFT_X = 81.50
TABLE_RIGHT_X = 476.26 + 35.40  # 511.66 pt
TABLE_W = TABLE_RIGHT_X - TABLE_LEFT_X  # 430.16 pt

HEADER_ROW_H = 34.92
DATA_ROW_H = 35.04
DOUBLE_GAP = 0.96  # 0.48pt line + 0.48pt gap -> outer line offset
LINE_W = 0.48

PAGE1_START_Y = 286.37  # 841.92 - 555.55
PAGE2_START_Y = 146.00
PAGE1_MAX_ROWS = 10

ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")


@dataclass(frozen=True, slots=True)
class AttendanceFormInput:
    """Validated user input for generating an attendance sheet PDF."""

    name: str
    company: str
    position: str
    project_name: str
    year: int
    month: int
    signatory_name: str = "أحمد بن عبدالله بن خميس المعمري"
    signatory_title: str = "مدير دائرة النظم والخدمات الإلكترونية بالندب"


def _resolve_font_path(filename: str) -> str:
    """Resolve font file from workspace assets/fonts first, falling back to Windows Fonts."""
    local_path = LOCAL_FONTS_DIR / filename
    if local_path.is_file():
        return str(local_path)
    win_path = WINDOWS_FONTS_DIR / filename
    if win_path.is_file():
        return str(win_path)
    raise FileNotFoundError(f"Required font file not found: {filename}")


def _has_arabic(text: str) -> bool:
    """Return True if the string contains any Arabic script characters."""
    return bool(ARABIC_CHAR_RE.search(text))


class AttendancePDF(FPDF):
    """Custom FPDF document configured for A4 Arabic RTL attendance sheets."""

    def __init__(self) -> None:
        super().__init__(orientation="P", unit="pt", format=(PAGE_WIDTH, PAGE_HEIGHT))
        self.set_auto_page_break(False)
        self.set_margins(0, 0, 0)
        self._register_fonts()

    def _register_fonts(self) -> None:
        self.add_font("SultanBold", "", _resolve_font_path("SULTAN BOOLD.TTF"))
        self.add_font("SultanMedium", "", _resolve_font_path("SULTAN MEDIUM.TTF"))
        self.add_font("ArialReg", "", _resolve_font_path("arial.ttf"))
        self.add_font("ArialBold", "", _resolve_font_path("arialbd.ttf"))
        self.add_font("TimesReg", "", _resolve_font_path("times.ttf"))
        self.add_font("TimesBold", "", _resolve_font_path("timesbd.ttf"))
        self.set_fallback_fonts(["ArialReg", "ArialBold"])

    def set_shaping_for(self, text: str, force_direction: str | None = None) -> None:
        """Enable HarfBuzz shaping with appropriate base direction."""
        direction = force_direction or ("rtl" if _has_arabic(text) else "ltr")
        self.set_text_shaping(use_shaping_engine=True, direction=direction)

    def draw_text_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        text: str,
        font_family: str,
        font_size: float,
        align: str = "C",
        valign: str = "M",
        force_direction: str | None = None,
        padding_x: float = 4.0,
        bottom_offset: float = 5.0,
    ) -> None:
        """Render single-line (auto-fitted) shaped text inside a box."""
        if not text:
            return

        self.set_text_color(0, 0, 0)
        self.set_shaping_for(text, force_direction=force_direction)

        # Auto-shrink slightly if a long dynamic string exceeds available cell width
        size = font_size
        available_w = max(w - 2 * padding_x, 10.0)
        self.set_font(font_family, "", size)
        while size > 7.5 and self.get_string_width(text) > available_w:
            size -= 0.5
            self.set_font(font_family, "", size)

        if valign == "B":
            text_y = y + h - size - bottom_offset
        elif valign == "T":
            text_y = y + 3.0
        else:
            text_y = y + (h - size) / 2.0

        self.set_xy(x + padding_x, text_y)
        self.cell(w=w - 2 * padding_x, h=size * 1.15, text=text, align=align)


def _draw_cell_box(
    pdf: AttendancePDF,
    x: float,
    y: float,
    w: float,
    h: float,
    shaded: bool = False,
) -> None:
    """Draw a single table cell with optional shading and inner border."""
    pdf.set_line_width(LINE_W)
    pdf.set_draw_color(0, 0, 0)
    if shaded:
        pdf.set_fill_color(*SHADE_RGB)
        pdf.rect(x, y, w, h, style="DF")
    else:
        pdf.rect(x, y, w, h, style="D")


def _draw_double_outer_border(
    pdf: AttendancePDF,
    x: float,
    y: float,
    w: float,
    h: float,
    row_boundaries: list[tuple[float, float]],
    col_boundaries_per_row: list[list[float]],
) -> None:
    """Draw the outer double-line frame and double-line cell dividers."""
    pdf.set_line_width(LINE_W)
    pdf.set_draw_color(0, 0, 0)

    # Outer frame around entire table segment
    pdf.rect(
        x - DOUBLE_GAP,
        y - DOUBLE_GAP,
        w + 2 * DOUBLE_GAP,
        h + 2 * DOUBLE_GAP,
        style="D",
    )

    # Horizontal divider lines (offset by DOUBLE_GAP between rows)
    for row_y, row_h in row_boundaries[:-1]:
        sep_y = row_y + row_h + DOUBLE_GAP / 2.0
        pdf.line(x - DOUBLE_GAP, sep_y, x + w + DOUBLE_GAP, sep_y)


def _draw_row_cells(
    pdf: AttendancePDF,
    y: float,
    h: float,
    cells: list[tuple[float, float, bool]],
) -> None:
    """Draw inner cell boxes and vertical double-border gap fillers for one row."""
    for cx, cw, shaded in cells:
        _draw_cell_box(pdf, cx, y, cw, h, shaded=shaded)


def _render_header_block(pdf: AttendancePDF, form: AttendanceFormInput) -> None:
    """Render the Arabic title and 2x2 RTL metadata block on Page 1."""
    # Main document title centered near y=155pt (SultanMedium + 0.63pt stroke matching Word output)
    with pdf.local_context():
        pdf.text_mode = TextMode.FILL_STROKE
        pdf.set_line_width(0.63)
        pdf.set_draw_color(0, 0, 0)
        pdf.draw_text_box(
            x=0,
            y=153.0,
            w=PAGE_WIDTH,
            h=30.0,
            text="استمارة حضور وانصراف",
            font_family="SultanMedium",
            font_size=22.0,
            align="C",
            force_direction="rtl",
        )

    # Metadata 2x2 RTL layout matching reference coordinates
    row1_y = 221.06
    row1_h = 20.88
    row2_y = 241.94
    row2_h = 28.94

    # Row 1: الاسم / الشركة
    pdf.draw_text_box(496.00, row1_y, 60.00, row1_h, "الاســـــم:", "SultanBold", 14.0, align="R", force_direction="rtl", padding_x=1.0)
    pdf.draw_text_box(316.00, row1_y, 176.00, row1_h, form.name, "ArialReg", 14.0, align="R", padding_x=2.0)
    pdf.draw_text_box(213.00, row1_y, 89.00, row1_h, "الشــركـة:", "SultanBold", 14.0, align="R", force_direction="rtl", padding_x=1.0)
    pdf.draw_text_box(54.00, row1_y, 155.00, row1_h, form.company, "ArialReg", 14.0, align="R", padding_x=2.0)

    # Row 2: الوظيفة / اسم المشروع
    pdf.draw_text_box(496.00, row2_y, 60.00, row2_h, "الوظيفـة:", "SultanBold", 14.0, align="R", force_direction="rtl", padding_x=1.0)
    pdf.draw_text_box(316.00, row2_y, 176.00, row2_h, form.position, "ArialReg", 14.0, align="R", padding_x=2.0)
    pdf.draw_text_box(213.00, row2_y, 89.00, row2_h, "اسم المشروع:", "SultanBold", 14.0, align="R", force_direction="rtl", padding_x=1.0)
    pdf.draw_text_box(54.00, row2_y, 155.00, row2_h, form.project_name, "ArialReg", 14.0, align="R", padding_x=2.0)


def _render_table_header(pdf: AttendancePDF, y: float) -> float:
    """Render the shaded table header row and return the next row Y position."""
    cells = [(col["x"], col["w"], True) for col in COL_SPECS]
    _draw_row_cells(pdf, y, HEADER_ROW_H, cells)

    for col in COL_SPECS:
        font_size = 16.0 if col["key"] == "serial" else 14.0
        pdf.draw_text_box(
            x=col["x"],
            y=y,
            w=col["w"],
            h=HEADER_ROW_H,
            text=col["label"],
            font_family="SultanBold",
            font_size=font_size,
            align="C",
            valign="M",
            force_direction="rtl",
        )

    return y + HEADER_ROW_H + 1.44


def _render_data_rows(
    pdf: AttendancePDF,
    start_y: float,
    rows: list[AttendanceDay],
    has_header: bool,
) -> float:
    """Render attendance rows with double-line borders and optional merged holiday cells."""
    y = start_y
    table_top = start_y - (HEADER_ROW_H + 1.44 if has_header else 0.0)
    row_gap = 1.44

    for idx, day in enumerate(rows):
        row_y = y + idx * (DATA_ROW_H + row_gap)

        if day.holiday_text:
            # Merge الحضور + الانصراف + ملاحظات into one cell
            cells = [
                (COL_SPECS[0]["x"], COL_SPECS[0]["w"], True),
                (COL_SPECS[1]["x"], COL_SPECS[1]["w"], False),
                (COL_SPECS[2]["x"], COL_SPECS[2]["w"], False),
                (MERGED_HOLIDAY_X, MERGED_HOLIDAY_W, False),
            ]
        else:
            cells = [
                (col["x"], col["w"], col["key"] == "serial")
                for col in COL_SPECS
            ]

        _draw_row_cells(pdf, row_y, DATA_ROW_H, cells)

        # Draw text contents
        pdf.draw_text_box(
            COL_SPECS[0]["x"],
            row_y,
            COL_SPECS[0]["w"],
            DATA_ROW_H,
            str(day.serial),
            "ArialReg",
            12.0,
            align="C",
            valign="B",
            force_direction="ltr",
            bottom_offset=6.0,
        )
        pdf.draw_text_box(
            COL_SPECS[1]["x"],
            row_y,
            COL_SPECS[1]["w"],
            DATA_ROW_H,
            day.day_ar,
            "ArialBold",
            14.0,
            align="C",
            valign="M",
            force_direction="rtl",
        )
        pdf.draw_text_box(
            COL_SPECS[2]["x"],
            row_y,
            COL_SPECS[2]["w"],
            DATA_ROW_H,
            day.date_iso,
            "ArialReg",
            12.0,
            align="C",
            valign="M",
            force_direction="ltr",
        )

        if day.holiday_text:
            pdf.draw_text_box(
                MERGED_HOLIDAY_X,
                row_y,
                MERGED_HOLIDAY_W,
                DATA_ROW_H,
                day.holiday_text,
                "ArialBold",
                13.0,
                align="C",
                valign="M",
            )

    total_rows = len(rows)
    if total_rows > 0:
        table_bottom = y + total_rows * DATA_ROW_H + (total_rows - 1) * row_gap
    else:
        table_bottom = start_y - row_gap

    # Outer double-border frame around the whole table block on this page
    pdf.set_line_width(LINE_W)
    pdf.set_draw_color(0, 0, 0)
    pdf.rect(
        TABLE_LEFT_X - DOUBLE_GAP,
        table_top - DOUBLE_GAP,
        TABLE_W + 2 * DOUBLE_GAP,
        (table_bottom - table_top) + 2 * DOUBLE_GAP,
        style="D",
    )

    return table_bottom


def _render_signatory_block(pdf: AttendancePDF, form: AttendanceFormInput, table_bottom_y: float) -> None:
    """Render the signatory name and title aligned bottom-left on the final page."""
    if not (form.signatory_name.strip() or form.signatory_title.strip()):
        return

    sig_y = min(table_bottom_y + 48.0, PAGE_HEIGHT - 140.0)
    block_x = 54.0
    block_w = 240.0

    with pdf.local_context():
        pdf.text_mode = TextMode.FILL_STROKE
        pdf.set_line_width(0.42)
        pdf.set_draw_color(0, 0, 0)
        if form.signatory_name.strip():
            pdf.draw_text_box(
                block_x,
                sig_y,
                block_w,
                24.0,
                form.signatory_name.strip(),
                "SultanBold",
                15.0,
                align="C",
            )
        if form.signatory_title.strip():
            pdf.draw_text_box(
                block_x,
                sig_y + 23.0,
                block_w,
                24.0,
                form.signatory_title.strip(),
                "SultanBold",
                15.0,
                align="C",
            )


def _render_footer(pdf: AttendancePDF, page_num: int, total_pages: int) -> None:
    """Render centered page footer (e.g., 1/2, 2/2)."""
    footer_y = PAGE_HEIGHT - 50.0
    pdf.draw_text_box(
        0,
        footer_y,
        PAGE_WIDTH,
        20.0,
        f"{page_num}/{total_pages}",
        "TimesBold",
        12.0,
        align="C",
        force_direction="ltr",
    )


def _append_employee_pages(
    pdf: AttendancePDF, form: AttendanceFormInput, days: list[AttendanceDay]
) -> None:
    """Append 1 or 2 attendance sheet pages for a single employee."""
    page1_rows = days[:PAGE1_MAX_ROWS]
    remaining_rows = days[PAGE1_MAX_ROWS:]
    total_pages = 2 if remaining_rows else 1

    # Page 1
    pdf.add_page()
    _render_header_block(pdf, form)
    rows_y = _render_table_header(pdf, PAGE1_START_Y)
    p1_bottom = _render_data_rows(pdf, rows_y, page1_rows, has_header=True)
    if total_pages == 1:
        _render_signatory_block(pdf, form, p1_bottom)
    _render_footer(pdf, 1, total_pages)

    # Page 2 (when >10 working days)
    if remaining_rows:
        pdf.add_page()
        p2_bottom = _render_data_rows(pdf, PAGE2_START_Y, remaining_rows, has_header=False)
        _render_signatory_block(pdf, form, p2_bottom)
        _render_footer(pdf, 2, total_pages)


def generate_attendance_pdf(form: AttendanceFormInput, days: list[AttendanceDay]) -> bytes:
    """Generate the complete attendance PDF document for one employee."""
    pdf = AttendancePDF()
    _append_employee_pages(pdf, form, days)
    return bytes(pdf.output())


def generate_bulk_combined_pdf(
    forms: list[AttendanceFormInput], days: list[AttendanceDay]
) -> bytes:
    """Generate a single combined PDF containing attendance sheets for multiple employees."""
    pdf = AttendancePDF()
    for form in forms:
        _append_employee_pages(pdf, form, days)
    return bytes(pdf.output())
