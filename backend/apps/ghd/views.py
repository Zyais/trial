
import json
import random
import string
from time import sleep

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import GHDRequest
from apps.agents.crew_main import process_main_agent
from apps.agents.ghd.catalogue import list_catalogues, get_catalogue_item, all_field_options


def _require_auth(request):
    if not request.user or not hasattr(request.user, "emp_id"):
        return Response({"error": "Not authenticated"}, status=401)
    return None


def _generate_ticket_no(request_type: str):
    prefix = "RFC" if request_type == "rfc" else "TKT"
    rand = "".join(random.choices(string.digits, k=6))
    return f"{prefix}-{rand}"


def _ai_fail(steps, idx, msg, agent="GHD_AGENT"):
    for i, s in enumerate(steps):
        if i == idx:
            s["status"] = "failed"
        elif i > idx:
            s["status"] = "pending"
    return Response(
        {"status": "error", "agent": agent, "message": msg, "steps": steps},
        status=400,
    )
@api_view(["GET"])
def get_request_detail(request, ticket_no):
    err = _require_auth(request)
    if err:
        return err

    req = GHDRequest.objects(
        emp_id=request.user.emp_id,
        ticket_no=ticket_no
    ).first()

    if not req:
        return Response({"error": "Request not found"}, status=404)

    return Response({"request": req.to_dict()})


@api_view(["GET"])
def get_catalogues(request):
    err = _require_auth(request)
    if err:
        return err
    return Response({
        "catalogues": list_catalogues(),
        "field_options": all_field_options(),
    })


@api_view(["GET"])
def list_requests(request):
    err = _require_auth(request)
    if err:
        return err
    items = GHDRequest.objects(emp_id=request.user.emp_id).order_by("-created_on")
    return Response({"requests": [r.to_dict() for r in items]})


@api_view(["POST"])
def register_ticket(request):
    """Direct register (without the AI agent)."""
    err = _require_auth(request)
    if err:
        return err

    data = request.data
    catalogue = data.get("catalogue")
    item_key = data.get("catalogue_item")
    description = (data.get("description") or "").strip()
    request_type = data.get("request_type", "ticket")

    if not catalogue or not item_key or not description:
        return Response(
            {"error": "catalogue, catalogue_item and description are required"},
            status=400,
        )

    item = get_catalogue_item(catalogue, item_key)
    if not item:
        return Response({"error": "Unknown catalogue/item"}, status=400)

    extra = {k: data.get(k) for k in item.get("fields", []) if data.get(k)}
    document_urls = data.get("document_urls", []) or []

    req = GHDRequest(
        emp_id=request.user.emp_id,
        request_type=request_type,
        ticket_no=_generate_ticket_no(request_type),
        catalogue=catalogue,
        catalogue_item=item_key,
        description=description,
        extra_fields=extra,
        document_urls=document_urls,
    )
    req.save()

    return Response({"message": "Registered", "request": req.to_dict()})


# -------------------------------
# AI CHAT
# -------------------------------
@api_view(["POST"])
def ai_ghd_chat(request):
    err = _require_auth(request)
    if err:
        return err

    session_id = request.user.emp_id
    message = request.data.get("message")
    if not message:
        return Response({"error": "No message provided"}, status=400)

    if not isinstance(message, str):
        if isinstance(message, dict):
            message["_agent"] = "GHD_AGENT"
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

    request_type = data.get("request_type", "ticket")
    catalogue = data.get("catalogue")
    item_key = data.get("catalogue_item")
    description = (data.get("description") or "").strip()

    item = get_catalogue_item(catalogue, item_key)
    if not item:
        return _ai_fail(steps, idx=1, msg="Unknown catalogue/item")

    if not description:
        return _ai_fail(steps, idx=1, msg="Description is required.")

    # Only keep the fields this item actually declares
    extra = {k: data.get(k) for k in item.get("fields", []) if data.get(k)}
    document_urls = data.get("document_urls", []) or []

    try:
        req = GHDRequest(
            emp_id=request.user.emp_id,
            request_type=request_type,
            ticket_no=_generate_ticket_no(request_type),
            catalogue=catalogue,
            catalogue_item=item_key,
            description=description,
            extra_fields=extra,
            document_urls=document_urls,
        )
        req.save()
    except Exception as e:
        return _ai_fail(steps, idx=1, msg=f"Could not save ticket: {e}")

    steps[1]["status"] = "done"
    steps[2]["status"] = "running"
    sleep(0.15)

    # Post-DB validator check
    from apps.agents.shared.smart_validator import smart_validator
    vr = smart_validator.validate_ghd(
        {"catalogue": catalogue, "catalogue_item": item_key,
         "description": description, **extra},
        {},
    )
    if not vr["ok"]:
        try: req.delete()
        except Exception: pass
        steps[2]["status"] = "failed"
        return Response({
            "status": "error",
            "agent": "GHD_AGENT",
            "message": "; ".join(v["reason"] for v in vr["violations"]),
            "steps": steps,
            "violations": vr["violations"],
        }, status=400)

    steps[2]["status"] = "done"
    steps[3]["status"] = "done"
    return Response({
        "status": "complete",
        "agent": "GHD_AGENT",
        "message": f"{request_type.upper()} {req.ticket_no} registered successfully",
        "steps": steps,
        "request": req.to_dict(),
        "trace": ai_response.get("trace", []),
    }, status=200)
