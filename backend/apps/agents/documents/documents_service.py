"""
Documents sub-agent.

Document types supported:
  - salary          (monthly slips)
  - insurance       (yearly policy)
  - medical         (yearly claim summary)
  - hr_policy       (HR policy doc - org-wide)
  - holiday_policy  (holiday list / leave policy - org-wide)

Cross-questioning is now interactive: every follow-up question is answered
by the LLM with the full document text in context. The chat keeps a small
QA history per session so the model can reference prior answers.
"""

from __future__ import annotations

import json
from typing import Any, Dict

from apps.agents.shared.agent_bus import AgentBus

from .tools import (
    detect_doc_type,
    extract_period,
    parse_pdf,
    answer_from_text,
    llm_summarize_doc,
    MONTH_NAMES,
)
from .memory import documents_memory
from apps.documents.models import EmployeeDocument


RESET_KEYWORDS = [
    "salary slip", "payslip", "pay slip", "salary",
    "insurance", "policy", "claim",
    "medical", "show my", "show me", "i want",
    "hr policy", "holiday policy", "holiday list",
]


# Org-wide doc types use a shared owner key
ORG_OWNER = "_ORG"
GLOBAL_OWNER = "_GLOBAL"
ORG_DOC_TYPES = {"hr_policy", "holiday_policy"}
GLOBAL_DOC_TYPES = {"global"}


def _doc_title(doc) -> str:
    if doc.doc_type == "salary" and doc.month and doc.year:
        return f"Salary Slip - {MONTH_NAMES[doc.month]} {doc.year}"
    if doc.doc_type == "insurance":
        return doc.title or f"Insurance Policy - {doc.year}"
    if doc.doc_type == "medical":
        return doc.title or f"Medical Record - {doc.year}"
    if doc.doc_type == "hr_policy":
        return doc.title or "HR Policy"
    if doc.doc_type == "holiday_policy":
        return doc.title or "Holiday Policy"
    if doc.doc_type == "global":
        return doc.title or "Organization Announcement"
    return doc.title or f"Document - {doc.year}"


def _present(doc) -> Dict[str, Any]:
    parsed = dict(doc.parsed_data) if doc.parsed_data else {}
    if (not parsed) and doc.file_path:
        result = parse_pdf(doc.file_path)
        parsed = result["parsed_data"]
        if parsed:
            doc.parsed_data = parsed
            doc.raw_text = result["raw_text"]
            doc.save()

    summary = ""
    try:
        summary = llm_summarize_doc(parsed, doc.raw_text or "", _doc_title(doc))
    except Exception:
        summary = ""

    return {
        "id":          str(doc.id),
        "doc_type":    doc.doc_type,
        "year":        doc.year,
        "month":       doc.month,
        "title":       _doc_title(doc),
        "parsed_data": parsed,
        "summary":     summary,
        "download_url": f"/api/documents/view/{str(doc.id)}/",
    }


def _doc_owner(emp_id: str, doc_type: str) -> str:
    if doc_type in GLOBAL_DOC_TYPES:
        return GLOBAL_OWNER
    if doc_type in ORG_DOC_TYPES:
        return ORG_OWNER
    return emp_id


def _find_document(emp_id, doc_type, year=None, month=None):
    owner = _doc_owner(emp_id, doc_type)
    qs = EmployeeDocument.objects(emp_id=owner, doc_type=doc_type)
    if year:
        qs = qs.filter(year=year)
    if month:
        qs = qs.filter(month=month)
    return qs.order_by("-year", "-month").first()


def _list_years(emp_id, doc_type):
    owner = _doc_owner(emp_id, doc_type)
    years = EmployeeDocument.objects(emp_id=owner, doc_type=doc_type).distinct("year")
    return sorted([int(y) for y in years if y], reverse=True)


def _list_months(emp_id, doc_type, year):
    owner = _doc_owner(emp_id, doc_type)
    months = EmployeeDocument.objects(
        emp_id=owner, doc_type=doc_type, year=year
    ).distinct("month")
    return sorted([int(m) for m in months if m])


def process_documents_chat(session_id: str, user_input: str) -> Dict[str, Any]:
    emp_id = session_id
    bus = AgentBus(session_id, str(user_input))

    is_json = False
    payload: Dict[str, Any] = {}
    try:
        parsed = json.loads(user_input) if isinstance(user_input, str) else user_input
        if isinstance(parsed, dict):
            is_json = True
            payload = parsed
    except Exception:
        pass

    if isinstance(user_input, str) and not is_json:
        lower = user_input.lower()
        if any(k in lower for k in RESET_KEYWORDS):
            documents_memory.clear(session_id)

    session = documents_memory.get_session(session_id)
    doc_type = session.get("doc_type")
    year = session.get("year")
    month = session.get("month")
    question = None

    if is_json:
        doc_type = payload.get("doc_type") or doc_type
        if payload.get("year"):
            try: year = int(payload["year"])
            except Exception: pass
        if payload.get("month"):
            try: month = int(payload["month"])
            except Exception: pass
        question = payload.get("question") or None
    else:
        detected = detect_doc_type(user_input)
        if detected != "unknown":
            doc_type = detected
        period = extract_period(user_input)
        if period["year"]:
            year = period["year"]
        if period["month"]:
            month = period["month"]
        had_prior_context = bool(session.get("doc_type"))
        new_intent = (detected != "unknown") or period["year"] or period["month"]
        if had_prior_context and not new_intent:
            question = user_input

    documents_memory.update(session_id, "doc_type", doc_type)
    documents_memory.update(session_id, "year", year)
    documents_memory.update(session_id, "month", month)

    if not doc_type:
        return {
            "status": "complete",
            "message": (
                "Which document would you like? You can ask for your salary slip, "
                "insurance, medical records, HR policy, or holiday policy."
            ),
            "trace": bus.trace_dicts(),
        }

    # Org-wide policy docs: no picker, just fetch the latest
    if doc_type in ORG_DOC_TYPES or doc_type in GLOBAL_DOC_TYPES:
        doc = _find_document(emp_id, doc_type, year=year)
        if not doc:
            owner = GLOBAL_OWNER if doc_type in GLOBAL_DOC_TYPES else ORG_OWNER
            doc = (EmployeeDocument.objects(emp_id=owner, doc_type=doc_type)
                   .order_by("-year").first())
        if not doc:
            return {"status": "complete", "message": f"No {doc_type.replace('_', ' ')} document found.", "trace": bus.trace_dicts()}

        presented = _present(doc)
        answer = None
        if question:
            answer = answer_from_text(question, presented["parsed_data"], doc.raw_text or "", presented["title"])
        return {
            "status": "processing",
            "steps": [
                {"step": "Analysis",     "status": "done"},
                {"step": "Integration",  "status": "done"},
                {"step": "Verification", "status": "running"},
                {"step": "Execution",    "status": "pending"},
            ],
            "message": f"Showing {presented['title']}",
            "presented": presented,
            "answer": answer,
            "trace": bus.trace_dicts(),
        }

    needs_month = (doc_type == "salary")

    if year and (month or not needs_month):
        doc = _find_document(emp_id, doc_type, year=year, month=(month if needs_month else None))
        if not doc:
            return {"status": "complete", "message": f"No {doc_type} document found for the requested period.", "trace": bus.trace_dicts()}

        presented = _present(doc)
        answer = None
        if question:
            answer = answer_from_text(question, presented["parsed_data"], doc.raw_text or "", presented["title"])

        return {
            "status": "processing",
            "steps": [
                {"step": "Analysis",     "status": "done"},
                {"step": "Integration",  "status": "done"},
                {"step": "Verification", "status": "running"},
                {"step": "Execution",    "status": "pending"},
            ],
            "message": f"Showing {presented['title']}",
            "presented": presented,
            "answer": answer,
            "trace": bus.trace_dicts(),
        }

    if year and needs_month:
        months = _list_months(emp_id, doc_type, year)
        if not months:
            return {"status": "complete", "message": f"No {doc_type} documents found for {year}.", "trace": bus.trace_dicts()}
        return {
            "status": "picker",
            "picker_type": "month",
            "doc_type": doc_type,
            "year": year,
            "options": [{"value": m, "label": MONTH_NAMES[m]} for m in months],
            "message": f"Select a month from {year}:",
            "trace": bus.trace_dicts(),
        }

    years = _list_years(emp_id, doc_type)
    if not years:
        return {"status": "complete", "message": f"No {doc_type} documents found on file.", "trace": bus.trace_dicts()}

    return {
        "status": "picker",
        "picker_type": "year",
        "doc_type": doc_type,
        "options": [{"value": y, "label": str(y)} for y in years],
        "message": f"Select a year for your {doc_type.replace('_', ' ')} document:",
        "trace": bus.trace_dicts(),
    }


# --------------------------------------------------------------------------
# Dedicated follow-up Q&A on an already-presented document.
# Bypasses routing entirely - we already know which document the user means.
# --------------------------------------------------------------------------
def answer_followup(emp_id: str, doc_type: str, question: str,
                    year=None, month=None) -> Dict[str, Any]:
    owner = _doc_owner(emp_id, doc_type)
    qs = EmployeeDocument.objects(emp_id=owner, doc_type=doc_type)
    if year:
        qs = qs.filter(year=int(year))
    if month:
        qs = qs.filter(month=int(month))
    doc = qs.order_by("-year", "-month").first()
    if not doc:
        # fall back to latest of that type
        doc = (EmployeeDocument.objects(emp_id=owner, doc_type=doc_type)
               .order_by("-year", "-month").first())
    if not doc:
        return {"answer": "I couldn't find that document anymore. Please re-open it."}

    presented = _present(doc)
    ans = answer_from_text(
        question,
        presented.get("parsed_data", {}),
        doc.raw_text or "",
        presented.get("title", ""),
    )
    return {"answer": ans or "I couldn't find an answer to that in this document."}
