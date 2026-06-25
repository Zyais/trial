"""
Document API endpoints.

The AI flow follows the same 4-step shape as the other agents:
    Analysis -> Integration -> Verification -> Execution

Documents don't write to the DB (they only READ), so there's nothing to
roll back on failure. We still surface a 4-stage progress to keep the
UX consistent.
"""

import json
from time import sleep

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import EmployeeDocument
from apps.agents.crew_main import process_main_agent


def _require_auth(request):
    if not request.user or not hasattr(request.user, "emp_id"):
        return Response({"error": "Not authenticated"}, status=401)
    return None


# ---------------- direct endpoints ----------------

@api_view(["GET"])
def list_documents(request):
    err = _require_auth(request)
    if err: return err
    doc_type = request.GET.get("doc_type")
    # Personal docs + org-wide (_ORG) + global (_GLOBAL) shared docs
    owners = [request.user.emp_id, "_ORG", "_GLOBAL"]
    qs = EmployeeDocument.objects(emp_id__in=owners)
    if doc_type:
        qs = qs.filter(doc_type=doc_type)
    qs = qs.order_by("-year", "-month")
    return Response({"documents": [d.to_dict() for d in qs]})


@api_view(["GET"])
def list_years(request):
    err = _require_auth(request)
    if err: return err
    doc_type = request.GET.get("doc_type", "salary")
    years = EmployeeDocument.objects(emp_id=request.user.emp_id, doc_type=doc_type).distinct("year")
    years = sorted([int(y) for y in years if y], reverse=True)
    return Response({"doc_type": doc_type, "years": years})


@api_view(["GET"])
def list_months(request):
    err = _require_auth(request)
    if err: return err
    doc_type = request.GET.get("doc_type", "salary")
    year = request.GET.get("year")
    if not year:
        return Response({"error": "year is required"}, status=400)
    try:
        year = int(year)
    except Exception:
        return Response({"error": "year must be an integer"}, status=400)
    months = EmployeeDocument.objects(emp_id=request.user.emp_id, doc_type=doc_type, year=year).distinct("month")
    months = sorted([int(m) for m in months if m])
    return Response({"doc_type": doc_type, "year": year, "months": months})


@api_view(["GET"])
def get_document(request, doc_id):
    err = _require_auth(request)
    if err: return err
    doc = EmployeeDocument.objects(id=doc_id, emp_id=request.user.emp_id).first()
    if not doc:
        return Response({"error": "Document not found"}, status=404)
    return Response({"document": doc.to_dict()})


# ---------------- AI CHAT ----------------

@api_view(["POST"])
def ai_documents_chat(request):
    err = _require_auth(request)
    if err: return err

    session_id = request.user.emp_id
    message = request.data.get("message")
    if not message:
        return Response({"error": "No message provided"}, status=400)

    if not isinstance(message, str):
        if isinstance(message, dict):
            message["_agent"] = "DOCUMENTS_AGENT"
            message["_emp_id"] = request.user.emp_id
        message = json.dumps(message)

    ai_response = process_main_agent(session_id, message)

    # Bubble form / picker / partial responses straight through
    if ai_response.get("status") != "processing":
        return Response(ai_response, status=200)

    presented = ai_response.get("presented") or {}

    # Quick sanity check - presented MUST have parsed data or it's a bad doc
    if not presented or not presented.get("title"):
        return Response({
            "status": "error",
            "agent": "DOCUMENTS_AGENT",
            "message": "Could not retrieve the requested document.",
            "steps": [
                {"step": "Analysis",     "status": "done"},
                {"step": "Integration",  "status": "failed"},
                {"step": "Verification", "status": "pending"},
                {"step": "Execution",    "status": "pending"},
            ],
        }, status=400)

    return Response({
        "status": "complete",
        "agent": "DOCUMENTS_AGENT",
        "message": ai_response.get("message", "Document retrieved"),
        "steps": [
            {"step": "Analysis",     "status": "done"},
            {"step": "Integration",  "status": "done"},
            {"step": "Verification", "status": "done"},
            {"step": "Execution",    "status": "done"},
        ],
        "presented": presented,
        "answer": ai_response.get("answer"),
        "trace": ai_response.get("trace", []),
    }, status=200)


@api_view(["POST"])
def document_followup(request):
    """
    Answer a follow-up question about an already-presented document.
    Body: { doc_type, question, year?, month? }
    This does NOT re-route through the supervisor - the document context
    is already known, so we answer directly (and reliably).
    """
    err = _require_auth(request)
    if err:
        return err

    doc_type = request.data.get("doc_type")
    question = (request.data.get("question") or "").strip()
    year = request.data.get("year")
    month = request.data.get("month")

    if not doc_type or not question:
        return Response({"error": "doc_type and question are required"}, status=400)

    from apps.agents.documents.documents_service import answer_followup
    result = answer_followup(request.user.emp_id, doc_type, question, year, month)
    return Response({"answer": result.get("answer", "")}, status=200)
