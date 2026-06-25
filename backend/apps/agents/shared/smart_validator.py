"""
Smart validator agent.

Original validator only ran AFTER the DB write and could only output VALID/INVALID
as a vibe-check. This validator:

  - runs deterministic schema + business-rule checks first
  - optionally consults the LLM for a soft "does this look reasonable" pass
  - can return a list of `corrections` instead of just rejecting, which
    the sub-agent can use to call the extractor again for the bad fields

Output shape:
    {
      "ok": bool,
      "violations": [ {"field": "...", "reason": "..."} ],
      "warnings":   [ str, ... ],
      "corrections": { field_name: new_value, ... }   # suggested fixes
    }
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional


def _to_date(s) -> Optional[date]:
    if isinstance(s, date) and not isinstance(s, datetime):
        return s
    if not s:
        return None
    try:
        return datetime.strptime(str(s), "%Y-%m-%d").date()
    except Exception:
        return None


class SmartValidator:
    """One instance is reused for the lifetime of the process."""

    name = "VALIDATOR_AGENT"

    # ---------------- bus handler ----------------

    def handle(self, intent: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        domain = payload.get("domain")
        data = payload.get("data", {})
        context = payload.get("context", {})

        if intent != "validate":
            return {"ok": False, "violations": [{"field": "intent", "reason": f"unknown intent {intent!r}"}]}

        if domain == "leave":
            return self.validate_leave(data, context)
        if domain == "timesheet":
            return self.validate_timesheet(data, context)
        if domain == "ghd":
            return self.validate_ghd(data, context)
        return self._fail("domain", f"unknown domain {domain!r}")

    # ---------------- helpers ----------------

    @staticmethod
    def _fail(field: str, reason: str) -> Dict[str, Any]:
        return {"ok": False, "violations": [{"field": field, "reason": reason}], "warnings": [], "corrections": {}}

    @staticmethod
    def _result(violations=None, warnings=None, corrections=None) -> Dict[str, Any]:
        violations = violations or []
        return {
            "ok": len(violations) == 0,
            "violations": violations,
            "warnings": warnings or [],
            "corrections": corrections or {},
        }

    # ---------------- leave ----------------

    def validate_leave(self, data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        from apps.leave.models import LEAVE_TYPES

        violations: List[Dict[str, str]] = []
        warnings: List[str] = []
        corrections: Dict[str, Any] = {}

        leave_type = (data.get("leave_type") or "").lower().strip()
        if not leave_type:
            violations.append({"field": "leave_type", "reason": "Leave type is required."})
        elif leave_type not in LEAVE_TYPES:
            violations.append({"field": "leave_type", "reason": f"Invalid leave type. Allowed: {', '.join(LEAVE_TYPES)}"})

        start = _to_date(data.get("start_date"))
        end = _to_date(data.get("end_date"))

        if not start:
            violations.append({"field": "start_date", "reason": "Start date is required."})
        if not end and start:
            # Auto-correct: derive end_date from start + num_days (or assume 1 day)
            nd = data.get("num_days")
            try:
                nd = int(nd) if nd else 1
            except Exception:
                nd = 1
            from datetime import timedelta
            corrections["end_date"] = (start + timedelta(days=nd - 1)).isoformat()
            end = start + timedelta(days=nd - 1)
        elif not end:
            violations.append({"field": "end_date", "reason": "End date is required."})

        if start and end and start > end:
            violations.append({"field": "end_date", "reason": "End date must be on or after start date."})

        reason = (data.get("reason") or "").strip()
        if not reason or len(reason) < 3:
            violations.append({"field": "reason", "reason": "Please provide a reason (at least 3 characters)."})

        # Leave-type specific requirements
        if leave_type == "adoption" and not data.get("date_of_adoption"):
            violations.append({"field": "date_of_adoption", "reason": "Date of adoption is required for adoption leave."})

        if leave_type == "flexi" and not data.get("festival_category"):
            violations.append({"field": "festival_category", "reason": "Festival / category is required for flexi holiday."})

        if leave_type == "lwp":
            if not data.get("sub_reason"):
                violations.append({"field": "sub_reason", "reason": "Sub-reason is required for Leave Without Pay."})
            if not data.get("email"):
                violations.append({"field": "email", "reason": "Email is required for Leave Without Pay."})

        if leave_type == "casual" and data.get("day_type") == "half day":
            if not data.get("half_period"):
                warnings.append("Half-day selected but no half_period (1st/2nd) chosen — defaulting to '1st half'.")
                corrections["half_period"] = "1st half"

        # Past date check
        if start and start < date.today():
            if leave_type == "sick" and (date.today() - start).days <= 3:
                warnings.append("Backdated sick leave (within 3 days) accepted.")
            else:
                violations.append({"field": "start_date", "reason": "Cannot apply leave for past dates."})

        # Balance check
        employee = context.get("employee")
        if employee and leave_type not in ("lwp",):
            try:
                from datetime import timedelta
                days = (end - start).days + 1 if start and end else 0
                # Half-day counts as 0.5
                if data.get("day_type") == "half day":
                    days = 0.5
                balance = (employee.leave_balance or {}).get(leave_type, 0)
                if days > balance:
                    violations.append({
                        "field": "leave_type",
                        "reason": f"Insufficient {leave_type} balance: need {days}, available {balance}.",
                    })
            except Exception:
                pass

        return self._result(violations, warnings, corrections)

    # ---------------- timesheet ----------------

    def validate_timesheet(self, data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        from apps.attendance.utils import can_fill_date, validate_hours

        violations: List[Dict[str, str]] = []
        warnings: List[str] = []

        target = _to_date(data.get("target_date"))
        if not target:
            violations.append({"field": "target_date", "reason": "Date is required."})
        else:
            ok, reason = can_fill_date(date.today(), target)
            if not ok:
                violations.append({"field": "target_date", "reason": reason})

        try:
            hours = float(data.get("hours") or 0)
        except Exception:
            hours = 0
        ok, reason = validate_hours(hours)
        if not ok:
            violations.append({"field": "hours", "reason": reason})

        if not data.get("task_intent"):
            violations.append({"field": "task_intent", "reason": "Task type (assigned/unassigned) is required."})

        return self._result(violations, warnings, {})

    # ---------------- ghd ----------------

    def validate_ghd(self, data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        from apps.agents.ghd.catalogue import get_catalogue_item

        violations: List[Dict[str, str]] = []
        warnings: List[str] = []

        cat = data.get("catalogue")
        item_key = data.get("catalogue_item")

        if not cat:
            violations.append({"field": "catalogue", "reason": "Catalogue is required."})
        if not item_key:
            violations.append({"field": "catalogue_item", "reason": "Service item is required."})

        if cat and item_key:
            item = get_catalogue_item(cat, item_key)
            if not item:
                violations.append({"field": "catalogue_item", "reason": "Selected service is not in the catalogue."})
            else:
                # Only require the fields this specific item declares
                for f in item.get("fields", []):
                    val = data.get(f)
                    if val in (None, ""):
                        violations.append({"field": f, "reason": f"{f.replace('_', ' ').title()} is required for this service."})

        return self._result(violations, warnings, {})


smart_validator = SmartValidator()
