"""
Business rules for attendance fill windows.

Rules:
- Employees can normally fill TODAY and YESTERDAY (if missed).
- Cannot fill TOMORROW or any future date... EXCEPT:
    * On Thursday: can fill Thursday only, OR Thursday and Friday.
    * On the LAST WEEK of the month, from Tuesday onwards: can fill
      Tuesday, or Tuesday through any later weekday up to Friday
      (but never crossing into the next month / next week).
- Cannot fill more than 12 hours per day.
"""

from datetime import datetime, timedelta, date
from calendar import monthrange


def end_of_month(d: date) -> date:
    last_day = monthrange(d.year, d.month)[1]
    return date(d.year, d.month, last_day)


def is_last_week_of_month(d: date) -> bool:
    """A date is in the last week of its month if its end-of-month is within
    6 days (i.e. the date is among the final 7 days of the month)."""
    last = end_of_month(d)
    return 0 <= (last - d).days <= 6


def _week_friday(d: date) -> date:
    """Return Friday of the same ISO week as d (Mon=0..Sun=6)."""
    return d + timedelta(days=(4 - d.weekday()))


def allowed_fill_dates(today: date) -> list:
    """
    Return the sorted list of dates the employee is allowed to log
    attendance for, given today.

    Today + Yesterday are always in the list (Mon-Fri only for yesterday;
    weekends aren't workdays).

    Exceptions add future weekday(s):
      - Thursday: + Friday
      - Last week of month, Tue+: + remaining weekdays of that week
        (capped at Friday and at the last day of the month)
    """
    allowed = set()

    # Today (workday or not - we allow weekend logging if HR ever wants)
    allowed.add(today)

    # Yesterday (only if it's still in the same week; if yesterday is Sunday and
    # today is Monday, we don't roll backward into another week)
    yesterday = today - timedelta(days=1)
    if yesterday.weekday() < 5:   # Mon-Fri
        # And only if it's still within this work-week: monday onwards
        monday = today - timedelta(days=today.weekday())
        if yesterday >= monday:
            allowed.add(yesterday)
        # Special case: today is Monday -> yesterday is Sunday, skip
        # Special case: today is Saturday -> yesterday is Friday, keep
        elif today.weekday() == 5:
            allowed.add(yesterday)

    weekday = today.weekday()  # Mon=0 .. Sun=6
    friday_of_this_week = _week_friday(today)
    eom = end_of_month(today)

    # Thursday rule: + Friday of this week (only if same month)
    if weekday == 3:  # Thursday
        fri = today + timedelta(days=1)
        if fri.month == today.month:
            allowed.add(fri)

    # Last-week-of-month rule: from Tue onward, allow rest of week through Fri,
    # but never cross into next month
    if is_last_week_of_month(today) and 1 <= weekday <= 4:
        # From tomorrow up to Friday of this week, capped at end-of-month
        max_d = min(friday_of_this_week, eom)
        d = today + timedelta(days=1)
        while d <= max_d:
            if d.weekday() < 5:
                allowed.add(d)
            d += timedelta(days=1)

    return sorted(allowed)


def can_fill_date(today: date, target: date) -> tuple:
    """Returns (ok: bool, reason: str)."""
    if target in allowed_fill_dates(today):
        return True, ''
    if target > today:
        return False, (
            "You can't fill a future date. The only future dates allowed are "
            "Friday on Thursdays, or the rest of this week (Tue-Fri) in the "
            "last week of the month."
        )
    if target < today:
        return False, (
            "Past dates beyond yesterday can't be filled through automation. "
            "Please contact HR."
        )
    return False, "Invalid date"


def validate_hours(hours) -> tuple:
    if hours is None:
        return False, 'Hours is required'
    try:
        h = float(hours)
    except (TypeError, ValueError):
        return False, 'Hours must be a number'
    if h <= 0:
        return False, 'Hours must be greater than 0'
    if h > 12:
        return False, 'Cannot log more than 12 hours per day'
    return True, ''
