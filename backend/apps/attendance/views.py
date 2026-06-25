"""
Attendance / Timesheet API endpoints.

Direct CRUD endpoints + AI chat that goes through supervisor -> timesheet
sub-agent (bus + extractor + smart validator).
"""

import json
from datetime import datetime, date, timedelta
from time import sleep

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import AttendanceEntry, TaskHour
from .utils import allowed_fill_dates, can_fill_date, validate_hours
from apps.agents.crew_main import process_main_agent


# ---------------- helpers ----------------

def _require_auth(request):
    if not request.user or not hasattr(request.user, "emp_id"):
        return Response({"error": "Not authenticated"}, status=401)
    return None


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def _build_task_hour_docs(task_hours_in):
    return [
        TaskHour(
            task_id=t.get("task_id", "GENERAL"),
            title=t.get("title", ""),
            is_assigned=bool(t.get("is_assigned", True)),
            hours=float(t.get("hours", 0)),
        )
        for t in (task_hours_in or [])
    ]


def _upsert_entry(emp_id, target_date, total, task_hour_docs, notes):
    entry = AttendanceEntry.objects(
        emp_id=emp_id,
        date=datetime.combine(target_date, datetime.min.time()),
    ).first()

    if entry:
        entry.total_hours = total
        entry.task_hours = task_hour_docs
        entry.notes = notes
        entry.updated_at = datetime.utcnow()
        entry.save()
    else:
        entry = AttendanceEntry(
            emp_id=emp_id,
            date=datetime.combine(target_date, datetime.min.time()),
            total_hours=total,
            task_hours=task_hour_docs,
            notes=notes,
        )
        entry.save()

    return entry


def _ai_fail(steps, idx, msg, agent="TIMESHEET_AGENT", extra=None):
    """Mark step idx as 'failed', everything after as 'pending', and return 400."""
    for i, s in enumerate(steps):
        if i == idx:
            s["status"] = "failed"
        elif i > idx:
            s["status"] = "pending"
    payload = {"status": "error", "agent": agent, "message": msg, "steps": steps}
    if extra:
        payload.update(extra)
    return Response(payload, status=400)


# ---------------- direct endpoints ----------------

@api_view(["GET"])
def get_month(request):
    err = _require_auth(request)
    if err:
        return err

    try:
        year = int(request.GET.get("year", date.today().year))
        month = int(request.GET.get("month", date.today().month))
    except ValueError:
        return Response({"error": "Invalid year/month"}, status=400)

    start = datetime(year, month, 1)
    end = datetime(year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

    entries = AttendanceEntry.objects(
        emp_id=request.user.emp_id, date__gte=start, date__lt=end,
    ).order_by("date")

    return Response({
        "year": year,
        "month": month,
        "entries": [e.to_dict() for e in entries],
        "allowed_dates": [d.isoformat() for d in allowed_fill_dates(date.today())],
    })


@api_view(["POST"])
def fill_attendance(request):
    err = _require_auth(request)
    if err:
        return err

    today = date.today()
    target_date = _parse_date(request.data.get("date")) or today

    ok, reason = can_fill_date(today, target_date)
    if not ok:
        return Response({"error": reason}, status=400)

    task_hours_in = request.data.get("task_hours") or []
    total = (
        sum(float(t.get("hours", 0)) for t in task_hours_in)
        if task_hours_in else float(request.data.get("hours", 0) or 0)
    )

    ok, reason = validate_hours(total)
    if not ok:
        return Response({"error": reason}, status=400)

    entry = _upsert_entry(
        emp_id=request.user.emp_id,
        target_date=target_date,
        total=total,
        task_hour_docs=_build_task_hour_docs(task_hours_in),
        notes=request.data.get("notes", ""),
    )
    return Response(
        {"message": "Attendance saved", "entry": entry.to_dict()},
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
def fill_week(request):
    err = _require_auth(request)
    if err:
        return err

    today = date.today()
    monday = today - timedelta(days=today.weekday())
    allowed = set(allowed_fill_dates(today))

    target_dates = [
        monday + timedelta(days=i)
        for i in range(5)
        if (monday + timedelta(days=i)) in allowed
    ]
    if not target_dates:
        return Response({"error": "No allowed dates in this week to fill."}, status=400)

    task_hours_in = request.data.get("task_hours") or []
    total = (
        sum(float(t.get("hours", 0)) for t in task_hours_in)
        if task_hours_in else float(request.data.get("hours", 0) or 0)
    )
    ok, reason = validate_hours(total)
    if not ok:
        return Response({"error": reason}, status=400)

    saved = []
    for d in target_dates:
        entry = _upsert_entry(
            emp_id=request.user.emp_id,
            target_date=d,
            total=total,
            task_hour_docs=_build_task_hour_docs(task_hours_in),
            notes=request.data.get("notes", ""),
        )
        saved.append(entry.to_dict())

    return Response({"message": f"{len(saved)} day(s) filled", "entries": saved})


@api_view(["GET"])
def allowed_dates(request):
    err = _require_auth(request)
    if err:
        return err
    return Response({
        "today": date.today().isoformat(),
        "allowed": [d.isoformat() for d in allowed_fill_dates(date.today())],
    })


# ---------------- AI CHAT ----------------

@api_view(["POST"])
def ai_timesheet_chat(request):
    err = _require_auth(request)
    if err:
        return err

    session_id = request.user.emp_id
    message = request.data.get("message")
    if not message:
        return Response({"error": "No message provided"}, status=400)

    if not isinstance(message, str):
        if isinstance(message, dict):
            message["_agent"] = "TIMESHEET_AGENT"
        message = json.dumps(message)

    ai_response = process_main_agent(session_id, message)

    if ai_response.get("status") != "processing":
        return Response(ai_response, status=200)

    steps = [
        {"step": "Analysis",     "status": "done"},
        {"step": "Integration",  "status": "running"},
        {"step": "Verification", "status": "pending"},
        {"step": "Execution",    "status": "pending"},
    ]
    data = ai_response.get("final_data", {})

    target_iso = data.get("target_date")
    try:
        hours = float(data.get("hours") or 0)
    except Exception:
        return _ai_fail(steps, idx=1, msg="Invalid hours value.")
    scope = data.get("scope", "today")
    task_intent = data.get("task_intent", "assigned")
    task_id = data.get("task_id") or ("GENERAL_ASSIGNED" if task_intent == "assigned" else "GENERAL_UNASSIGNED")

    today = date.today()

    # ------- compute target dates -------
    if scope == "week":
        monday = today - timedelta(days=today.weekday())
        allowed = set(allowed_fill_dates(today))
        target_dates = [monday + timedelta(days=i) for i in range(5)
                        if (monday + timedelta(days=i)) in allowed]
        if not target_dates:
            return _ai_fail(steps, idx=1, msg="No fillable dates remain this week.")
    else:
        target = _parse_date(target_iso) or today
        ok, reason = can_fill_date(today, target)
        if not ok:
            return _ai_fail(steps, idx=1, msg=reason)
        target_dates = [target]

    ok, reason = validate_hours(hours)
    if not ok:
        return _ai_fail(steps, idx=1, msg=reason)

    # ------- write DB -------
    task_hour_docs = _build_task_hour_docs([{
        "task_id": task_id,
        "title": task_intent,
        "is_assigned": (task_intent == "assigned"),
        "hours": hours,
    }])

    try:
        saved_entries = []
        for d in target_dates:
            entry = _upsert_entry(
                emp_id=request.user.emp_id,
                target_date=d,
                total=hours,
                task_hour_docs=task_hour_docs,
                notes=data.get("notes", ""),
            )
            saved_entries.append(entry.to_dict())
    except Exception as e:
        return _ai_fail(steps, idx=1, msg=f"Could not save timesheet: {e}")

    steps[1]["status"] = "done"
    steps[2]["status"] = "running"
    sleep(0.15)

    # ------- post-DB verification via validator agent -------
    from apps.agents.shared.smart_validator import smart_validator

    bad = []
    for e in saved_entries:
        vr = smart_validator.validate_timesheet({
            "target_date": e["date"],
            "hours": e["total_hours"],
            "task_intent": task_intent,
        }, {})
        if not vr["ok"]:
            bad.extend(vr["violations"])
    if bad:
        # roll back
        for d in target_dates:
            AttendanceEntry.objects(
                emp_id=request.user.emp_id,
                date=datetime.combine(d, datetime.min.time()),
            ).delete()
        steps[2]["status"] = "failed"
        return Response({
            "status": "error",
            "agent": "TIMESHEET_AGENT",
            "message": "; ".join(v["reason"] for v in bad),
            "steps": steps,
            "violations": bad,
        }, status=400)

    steps[2]["status"] = "done"
    steps[3]["status"] = "done"

    return Response({
        "status": "complete",
        "agent": "TIMESHEET_AGENT",
        "message": f"Timesheet updated for {len(saved_entries)} day(s)",
        "steps": steps,
        "entries": saved_entries,
        "trace": ai_response.get("trace", []),
    }, status=200)
