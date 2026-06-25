"""
Location Access (RIGHTS) API endpoints.

Direct CRUD + AI chat flow. The AI flow goes:
    Supervisor -> Location Access sub-agent -> 4-step progress
"""

import json
from datetime import datetime
from time import sleep

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import LocationAccessRequest, ACCESS_TYPES
from apps.agents.crew_main import process_main_agent


def _require_auth(request):
    if not request.user or not hasattr(request.user, "emp_id"):
        return Response({"error": "Not authenticated"}, status=401)
    return None


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except Exception:
        return None


# Sample location catalogue. In real life this would come from a config service.
LOCATIONS = {
    "India": ["TCS-Chennai-Sholinganallur", "TCS-Bangalore-Whitefield",
              "TCS-Hyderabad-Madhapur", "TCS-Pune-Hinjewadi",
              "TCS-Mumbai-Powai", "TCS-Delhi-Noida"],
    "United States": ["TCS-Edison NJ", "TCS-Cincinnati OH", "TCS-Plano TX"],
    "United Kingdom": ["TCS-London", "TCS-Edinburgh"],
    "Singapore": ["TCS-Singapore Tower"],
}


def _ai_fail(steps, idx, msg, agent="LOCATION_AGENT"):
    for i, s in enumerate(steps):
        if i == idx: s["status"] = "failed"
        elif i > idx: s["status"] = "pending"
    return Response({"status": "error", "agent": agent, "message": msg, "steps": steps},
                    status=400)


# ---------------- direct endpoints ----------------

@api_view(["GET"])
def list_locations(request):
    """Return the location catalogue (country -> [office names])."""
    return Response({"locations": LOCATIONS})


@api_view(["GET"])
def list_requests(request):
    err = _require_auth(request)
    if err: return err
    items = LocationAccessRequest.objects(emp_id=request.user.emp_id).order_by("-created_on")
    return Response({"requests": [r.to_dict() for r in items]})


@api_view(["POST"])
def create_request(request):
    """Direct (non-AI) submit."""
    err = _require_auth(request)
    if err: return err
    data = request.data

    access_type = (data.get("access_type") or "").lower().strip()
    if access_type not in ACCESS_TYPES:
        return Response({"error": "access_type must be 'permanent' or 'temporary'"}, status=400)

    country = (data.get("country") or "").strip()
    location = (data.get("location") or "").strip()
    if not country or not location:
        return Response({"error": "country and location are required"}, status=400)

    start = _parse_date(data.get("start_date"))
    if not start:
        return Response({"error": "Valid start_date (YYYY-MM-DD) required"}, status=400)

    end = _parse_date(data.get("end_date")) if access_type == "temporary" else None
    if access_type == "temporary" and not end:
        return Response({"error": "end_date required for temporary access"}, status=400)
    if end and end < start:
        return Response({"error": "end_date must be on or after start_date"}, status=400)

    req = LocationAccessRequest(
        emp_id=request.user.emp_id,
        access_type=access_type,
        country=country,
        location=location,
        reason=(data.get("reason") or "").strip(),
        start_date=datetime.combine(start, datetime.min.time()),
        end_date=datetime.combine(end, datetime.min.time()) if end else None,
    )
    req.save()
    return Response({"message": "Access request submitted", "request": req.to_dict()})


@api_view(["POST"])
def revoke_request(request, req_id):
    err = _require_auth(request)
    if err: return err
    req = LocationAccessRequest.objects(id=req_id, emp_id=request.user.emp_id).first()
    if not req:
        return Response({"error": "Request not found"}, status=404)
    if req.status not in ("granted", "pending"):
        return Response({"error": f"Cannot revoke a {req.status} request"}, status=400)
    req.status = "revoked"
    req.revoked_on = datetime.utcnow()
    req.save()
    return Response({"message": "Access revoked", "request": req.to_dict()})


# ---------------- AI CHAT ----------------

@api_view(["POST"])
def ai_location_chat(request):
    err = _require_auth(request)
    if err: return err

    session_id = request.user.emp_id
    message = request.data.get("message")
    if not message:
        return Response({"error": "No message provided"}, status=400)

    if not isinstance(message, str):
        if isinstance(message, dict):
            message["_agent"] = "LOCATION_AGENT"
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

    access_type = (data.get("access_type") or "").lower().strip()
    country = (data.get("country") or "").strip()
    location = (data.get("location") or "").strip()
    start = _parse_date(data.get("start_date"))
    end = _parse_date(data.get("end_date"))

    if access_type not in ACCESS_TYPES:
        return _ai_fail(steps, idx=1, msg="Access type must be 'permanent' or 'temporary'.")
    if not country or not location:
        return _ai_fail(steps, idx=1, msg="Country and location are required.")
    if not start:
        return _ai_fail(steps, idx=1, msg="Start date is required.")
    if access_type == "temporary" and not end:
        return _ai_fail(steps, idx=1, msg="End date is required for temporary access.")

    try:
        req = LocationAccessRequest(
            emp_id=request.user.emp_id,
            access_type=access_type,
            country=country,
            location=location,
            reason=(data.get("reason") or "").strip(),
            start_date=datetime.combine(start, datetime.min.time()),
            end_date=datetime.combine(end, datetime.min.time()) if end else None,
        )
        req.save()
    except Exception as e:
        return _ai_fail(steps, idx=1, msg=f"Could not save access request: {e}")

    steps[1]["status"] = "done"
    steps[2]["status"] = "running"
    sleep(0.1)

    # Light post-DB validation
    if req.end_date and req.end_date < req.start_date:
        try: req.delete()
        except Exception: pass
        steps[2]["status"] = "failed"
        return Response({
            "status": "error",
            "agent": "LOCATION_AGENT",
            "message": "End date must be on or after start date.",
            "steps": steps,
        }, status=400)

    steps[2]["status"] = "done"
    steps[3]["status"] = "done"
    return Response({
        "status": "complete",
        "agent": "LOCATION_AGENT",
        "message": f"{access_type.title()} access request submitted for {location}",
        "steps": steps,
        "request": req.to_dict(),
        "trace": ai_response.get("trace", []),
    }, status=200)
