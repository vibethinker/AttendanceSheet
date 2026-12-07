"""Calendar logic for calculating working days and holiday rows."""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date


# Mapped to exact spellings used in the reference document (Monday=0 .. Sunday=6)
ARABIC_WEEKDAYS: dict[int, str] = {
    0: "الاثنين",
    1: "الثلاثاء",
    2: "الأربعاء",
    3: "الخميس",
    4: "الجمعة",
    5: "السبت",
    6: "الاحد",
}

ENGLISH_MONTHS: dict[int, str] = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}

# Oman standard weekend: Friday (4) and Saturday (5)
DEFAULT_WEEKEND_DAYS: frozenset[int] = frozenset({4, 5})


@dataclass(frozen=True, slots=True)
class AttendanceDay:
    """Represents a single row in the attendance table."""

    serial: int
    date_iso: str
    day_ar: str
    holiday_text: str | None = None


def get_attendance_days(
    year: int,
    month: int,
    weekend_days: frozenset[int] | set[int] | None = None,
    excluded_dates: set[str] | None = None,
    holidays: dict[str, str] | None = None,
) -> list[AttendanceDay]:
    """Generate ordered working days for a given year and month.

    Weekends (Friday and Saturday by default) and excluded dates are omitted.
    Dates listed in ``holidays`` remain in the sheet with their custom text
    for the merged In/Out/Notes columns.
    """
    if not (1900 <= year <= 2100):
        raise ValueError("Year must be between 1900 and 2100.")
    if not (1 <= month <= 12):
        raise ValueError("Month must be between 1 and 12.")

    active_weekends = DEFAULT_WEEKEND_DAYS if weekend_days is None else frozenset(weekend_days)
    omitted = excluded_dates or set()
    holiday_map = {
        k.strip(): v.strip()
        for k, v in (holidays or {}).items()
        if k and k.strip() and v and v.strip()
    }

    _, total_days = calendar.monthrange(year, month)
    rows: list[AttendanceDay] = []
    serial = 1

    for day_num in range(1, total_days + 1):
        current = date(year, month, day_num)
        weekday = current.weekday()
        date_iso = current.isoformat()

        if weekday in active_weekends or date_iso in omitted:
            continue

        rows.append(
            AttendanceDay(
                serial=serial,
                date_iso=date_iso,
                day_ar=ARABIC_WEEKDAYS[weekday],
                holiday_text=holiday_map.get(date_iso),
            )
        )
        serial += 1

    return rows
