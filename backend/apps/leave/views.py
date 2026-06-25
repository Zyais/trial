"""
Leave API endpoints.

The AI flow now uses the bus + smart validator written in apps/agents/shared:
the agents pre-validate before the DB write so the user gets actionable
field-level errors instead of an opaque "VALIDATION FAILED" at the end.
"""

import json
from datetime import datetime
from time import sleep

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import LeaveApplication
from .utils import num_days_inclusive, validate_leave
from apps.agents.crew_main import process_main_agent


def _require_auth(request):
    if not request.user or not hasattr(request.user, "emp_id"):
        return Response({"error": "Not authenticated"}, status=401)
    return None


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(str(s).strip(), "%Y-%m-%d").date()
    except Exception:
        return None


# ---------------- direct endpoints ----------------

@api_view(["GET"])
def leave_balance(request):
    err = _require_auth(request)
    if err: return err
    return Response({"leave_balance": dict(request.user.leave_balance or {})})


@api_view(["GET"])
def list_leaves(request):
    err = _require_auth(request)
    if err: return err
    leaves = LeaveApplication.objects(emp_id=request.user.emp_id).order_by("-applied_on")
    return Response({"leaves": [l.to_dict() for l in leaves]})


@api_view(["POST"])
def apply_leave(request):
    err = _require_auth(request)
    if err: return err

    data = request.data
    leave_type = (data.get("leave_type") or "").lower().strip()
    start = _parse_date(data.get("start_date"))
    end = _parse_date(data.get("end_date"))
    reason = (data.get("reason") or "").strip()
    day_type = (data.get("day_type") or "").strip()

    if not leave_type or not start or not end or not reason:
        return Response({"error": "Missing required fields"}, status=400)

    ok, err_msg = validate_leave(request.user, leave_type, start, end, reason,
                                 data.get("document_urls", []), day_type=day_type)
    if not ok:
        return Response({"error": err_msg}, status=400)

    days = num_days_inclusive(start, end, day_type)
    leave = _build_leave(request.user.emp_id, data, start, end, days)
    leave.save()
    # NOTE: status stays 'pending' until a manager/HR approves it via the
    # admin pipeline. We do NOT auto-approve client requests.
    return Response({"message": "Leave application submitted (pending approval)", "leave": leave.to_dict()})


@api_view(["POST"])
def cancel_leave(request, leave_id):
    err = _require_auth(request)
    if err: return err
    leave = LeaveApplication.objects(id=leave_id, emp_id=request.user.emp_id).first()
    if not leave:
        return Response({"error": "Leave not found"}, status=404)
    leave.status = "cancelled"
    leave.save()
    return Response({"message": "Leave cancelled", "leave": leave.to_dict()})


@api_view(["GET"])
def get_leave(request, leave_id):
    err = _require_auth(request)
    if err: return err
    leave = LeaveApplication.objects(id=leave_id, emp_id=request.user.emp_id).first()
    if not leave:
        return Response({"error": "Leave not found"}, status=404)
    return Response({"leave": leave.to_dict()})


@api_view(["GET"])
def filter_leaves(request):
    err = _require_auth(request)
    if err: return err
    leave_type = request.GET.get("leave_type")
    query = LeaveApplication.objects(emp_id=request.user.emp_id)
    if leave_type:
        query = query.filter(leave_type=leave_type)
    return Response({"leaves": [l.to_dict() for l in query.order_by("-applied_on")]})


@api_view(["POST"])
def approve_leave(request, leave_id):
    """Manager/HR approves a pending leave. Decrements the balance on approval."""
    err = _require_auth(request)
    if err: return err
    leave = LeaveApplication.objects(id=leave_id).first()
    if not leave:
        return Response({"error": "Leave not found"}, status=404)
    if leave.status != "pending":
        return Response({"error": f"Leave is already {leave.status}"}, status=400)

    # Decrement the owner's balance
    from apps.employees.models import Employee
    owner = Employee.objects(emp_id=leave.emp_id).first()
    if owner:
        _decrement_balance(owner, leave.leave_type, leave.num_days)

    leave.status = "approved"
    leave.updated_on = datetime.utcnow()
    leave.save()
    return Response({"message": "Leave approved", "leave": leave.to_dict()})


@api_view(["POST"])
def reject_leave(request, leave_id):
    """Manager/HR rejects a pending leave."""
    err = _require_auth(request)
    if err: return err
    leave = LeaveApplication.objects(id=leave_id).first()
    if not leave:
        return Response({"error": "Leave not found"}, status=404)
    if leave.status != "pending":
        return Response({"error": f"Leave is already {leave.status}"}, status=400)
    leave.status = "rejected"
    leave.rejection_reason = (request.data.get("reason") or "").strip()
    leave.updated_on = datetime.utcnow()
    leave.save()
    return Response({"message": "Leave rejected", "leave": leave.to_dict()})


# ---------------- helpers ----------------

def _build_leave(emp_id, data, start, end, days):
    """Construct a LeaveApplication from a payload dict + parsed dates."""
    doa = _parse_date(data.get("date_of_adoption"))
    return LeaveApplication(
        emp_id            = emp_id,
        leave_type        = (data.get("leave_type") or "").lower(),
        start_date        = datetime.combine(start, datetime.min.time()),
        end_date          = datetime.combine(end, datetime.min.time()),
        num_days          = days,
        reason            = (data.get("reason") or "").strip(),
        day_type          = (data.get("day_type") or "").strip(),
        half_period       = (data.get("half_period") or "").strip(),
        subcategory       = (data.get("subcategory") or "").strip(),
        date_of_adoption  = datetime.combine(doa, datetime.min.time()) if doa else None,
        festival_category = (data.get("festival_category") or "").strip(),
        sub_reason        = (data.get("sub_reason") or "").strip(),
        email             = (data.get("email") or "").strip(),
        document_urls     = data.get("document_urls", []) or [],
        status            = "pending",
    )


def _decrement_balance(user, leave_type, days):
    if leave_type == "lwp":
        return
    balance = dict(user.leave_balance or {})
    balance[leave_type] = max(0, balance.get(leave_type, 0) - days)
    user.leave_balance = balance
    user.save()


# ---------------- AI CHAT ----------------

@api_view(["POST"])
def ai_leave_chat(request):
    err = _require_auth(request)
    if err: return err

    session_id = request.user.emp_id
    message = request.data.get("message")
    if not message:
        return Response({"error": "No message provided"}, status=400)

    if not isinstance(message, str):
        if isinstance(message, dict):
            message["_agent"] = "LEAVE_AGENT"
        message = json.dumps(message)

    ai_response = process_main_agent(session_id, message)

    # If the sub-agent still needs more input (form / picker), just bubble it up.
    if ai_response.get("status") != "processing":
        return Response(ai_response, status=200)

    # Pre-validation already happened inside the sub-agent. We trust final_data.
    data = ai_response.get("final_data", {})
    leave_type = (data.get("leave_type") or "").lower()
    start = _parse_date(data.get("start_date"))
    end = _parse_date(data.get("end_date"))
    reason = (data.get("reason") or "").strip()
    documents = data.get("document_urls", []) or []
    day_type = (data.get("day_type") or "").strip()

    # Common 4-step UI shape - clone so we never accidentally mutate the agent's copy
    steps = [
        {"step": "Analysis",     "status": "done"},
        {"step": "Integration",  "status": "running"},
        {"step": "Verification", "status": "pending"},
        {"step": "Execution",    "status": "pending"},
    ]

    # Hard safety net (the agent's validator should already have caught this).
    missing = []
    if not leave_type: missing.append("leave_type")
    if not start:      missing.append("start_date")
    if not end:        missing.append("end_date")
    if not reason:     missing.append("reason")
    if missing:
        return _ai_fail(steps, idx=1, msg=f"Missing fields: {', '.join(missing)}")

    ok, err_msg = validate_leave(request.user, leave_type, start, end, reason, documents, day_type=day_type)
    if not ok:
        return _ai_fail(steps, idx=1, msg=err_msg)

    # ----- Integration: write DB (status stays 'pending' until approval) -----
    days = num_days_inclusive(start, end, day_type)
    try:
        leave = _build_leave(request.user.emp_id, data, start, end, days)
        leave.save()
        # status remains 'pending'; balance is NOT decremented yet.
        # Manager/HR approves via the admin pipeline -> then balance decrements.
    except Exception as e:
        return _ai_fail(steps, idx=1, msg=f"Could not save leave: {e}")

    steps[1]["status"] = "done"
    steps[2]["status"] = "running"
    sleep(0.15)

    # ----- Verification: validator agent (post-DB sanity check) -----
    from apps.agents.shared.smart_validator import smart_validator
    vr = smart_validator.validate_leave(leave.to_dict(), {"employee": request.user})
    if not vr["ok"]:
        # Post-DB validator failed. Roll back and surface error.
        try:
            leave.delete()
        except Exception:
            pass
        steps[2]["status"] = "failed"
        return Response({
            "status": "error",
            "agent": "LEAVE_AGENT",
            "message": "; ".join(v["reason"] for v in vr["violations"]),
            "steps": steps,
            "violations": vr["violations"],
        }, status=400)

    steps[2]["status"] = "done"
    steps[3]["status"] = "done"

    return Response({
        "status": "complete",
        "agent": "LEAVE_AGENT",
        "message": "Leave application submitted (pending approval)",
        "steps": steps,
        "leave": leave.to_dict(),
        "trace": ai_response.get("trace", []),
    }, status=200)


def _ai_fail(steps, idx, msg):
    """Return a CLEAR failure response so the frontend shows the error screen,
    not a success notification."""
    for i, s in enumerate(steps):
        if i == idx:
            s["status"] = "failed"
        elif i > idx:
            s["status"] = "pending"
    return Response({
        "status": "error",
        "agent": "LEAVE_AGENT",
        "message": msg,
        "steps": steps,
    }, status=400)
