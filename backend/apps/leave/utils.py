"""
Leave business rules - thin convenience layer over the smart validator.

The big rule-set now lives in apps.agents.shared.smart_validator.SmartValidator
so it can be called BEFORE the DB write. The functions here remain so older
direct endpoints (non-AI) keep working.
"""

from datetime import datetime, timedelta, date

from .models import LEAVE_TYPES


def num_days_inclusive(start, end, day_type: str = "") -> float:
    """Return inclusive day count. Half-days count as 0.5."""
    days = (end - start).days + 1
    if (day_type or "").lower() == "half day":
        return 0.5
    return float(days)


def validate_leave(employee, leave_type, start, end, reason, documents, day_type="") -> tuple:
    """Returns (ok: bool, error_message: str)."""

    if leave_type not in LEAVE_TYPES:
        return False, f'Invalid leave type. Allowed: {", ".join(LEAVE_TYPES)}'

    if not reason or len(reason.strip()) < 3:
        return False, 'Please provide a reason (at least 3 characters).'

    if start > end:
        return False, 'Start date must be on or before end date.'

    if start < date.today():
        if leave_type == 'sick' and (date.today() - start).days <= 3:
            pass
        else:
            return False, 'Cannot apply leave for past dates.'

    days = num_days_inclusive(start, end, day_type)

    if leave_type == 'sick' and days > 3 and not documents:
        return False, 'Sick leave longer than 3 days requires medical documents.'

    balance = (employee.leave_balance or {}).get(leave_type, 0)
    if leave_type != 'lwp' and days > balance:
        return False, (
            f'Insufficient {leave_type} leave balance. '
            f'You requested {days} day(s) but only {balance} available.'
        )

    return True, ''
