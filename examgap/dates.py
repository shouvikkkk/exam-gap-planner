"""Date parsing and gap maths.

The one rule that matters: the number of *free days* between two papers is
``(later - earlier).days - 1``. If Maths is on 17 Feb and Science on 22 Feb,
the free days are 18, 19, 20, 21 — four days, not five. The exam days
themselves are not revision days (apart from a light morning review, which
the planner mentions separately and never counts as a full day).
"""

from __future__ import annotations

from datetime import date, timedelta

_DATE_FORMATS = (
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d %b %Y",
    "%d %B %Y",
    "%d/%m/%y",
    "%d-%m-%y",
)


def parse_date(text: str) -> date:
    """Parse a date in any of the common formats students actually type."""
    cleaned = text.strip()
    for fmt in _DATE_FORMATS:
        try:
            from datetime import datetime

            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(
        f"Could not read date {text!r}. Use YYYY-MM-DD, e.g. 2027-02-17."
    )


def free_days(earlier: date, later: date) -> int:
    """Full free days strictly between two exam dates (never negative)."""
    if later <= earlier:
        return 0
    return (later - earlier).days - 1


def free_day_dates(earlier: date, later: date) -> list[date]:
    """The actual calendar dates of the free days between two papers."""
    return [earlier + timedelta(days=i) for i in range(1, (later - earlier).days)]


def days_until(target: date, start: date) -> int:
    """Days from start to target (0 if target is today or in the past)."""
    return max(0, (target - start).days)
