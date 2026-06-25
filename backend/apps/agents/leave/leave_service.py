"""
Leave sub-agent.

Pipeline for ONE user turn:

  1.  EXTRACTOR_AGENT pulls structured fields out of the prompt
      (leave_type, dates, num_days, reason, sub-fields).
  2.  Sub-agent merges with prior session memory.
  3.  Sub-agent computes still-missing fields against the per-leave-type schema.
  4.  If anything's missing -> return 'form' with prefilled data + missing list.
  5.  If complete -> ask VALIDATOR_AGENT for a pre-DB check; if it returns
      `corrections`, apply them silently. If it returns violations,
      surface them as a form again with helpful field-level messages.
  6.  If validator OK -> return status='processing' and the view writes to DB.

Inter-agent trace is bubbled up so the frontend can show "who did what".
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from typing import Any, Dict

from apps.agents.shared.agent_bus import AgentBus
from apps.agents.shared.extractor_agent import extractor_agent
from apps.agents.shared.smart_validator import smart_validator

from .memory import memory_store


# ---------------- schema per leave type ----------------

LEAVE_TYPES_ALL = [
    "adoption", "advance_earned", "casual", "earned",
    "flexi", "lwp", "sick",
]

PER_TYPE_FIELDS = {
    "adoption":       ["leave_type", "start_date", "end_date", "reason", "date_of_adoption"],
    "advance_earned": ["leave_type", "start_date", "end_date", "reason", "subcategory"],
    "casual":         ["leave_type", "start_date", "end_date", "reason", "day_type"],
    "earned":         ["leave_type", "start_date", "end_date", "reason"],
    "flexi":          ["leave_type", "start_date", "end_date", "reason", "festival_category"],
    "lwp":            ["leave_type", "start_date", "end_date", "reason", "sub_reason", "email"],
    "sick":           ["leave_type", "start_date", "end_date", "reason", "day_type", "subcategory"],
}

LWP_SUB_REASONS = [
    "hospitalization of dependent",
    "self illness",
    "marriage of self",
    "maternity",
    "preparation of exam",
]


def base_form() -> Dict[str, Any]:
    return {
        "leave_type": "",
        "start_date": "",
        "end_date": "",
        "num_days": "",
        "reason": "",
        "day_type": "",
        "half_period": "",
        "subcategory": "",
        "date_of_adoption": "",
        "festival_category": "",
        "sub_reason": "",
        "email": "",
        "document_urls": [],
    }


def _detect_leave_type(text: str) -> str:
    t = (text or "").lower()
    if "adoption" in t:
        return "adoption"
    if "advance" in t and "earned" in t:
        return "advance_earned"
    if "flexi" in t or "festival" in t:
        return "flexi"
    if "without pay" in t or "lwp" in t or "leave without play" in t:
        return "lwp"
    if "sick" in t:
        return "sick"
    if "casual" in t:
        return "casual"
    if "earned" in t:
        return "earned"
    return ""


def _derive_dates(data: Dict[str, Any]) -> Dict[str, Any]:
    """Fill in end_date / num_days from whichever was provided."""
    out = dict(data)
    s = out.get("start_date")
    e = out.get("end_date")
    n = out.get("num_days")
    try:
        s_d = datetime.strptime(s, "%Y-%m-%d").date() if s else None
    except Exception:
        s_d = None
    try:
        e_d = datetime.strptime(e, "%Y-%m-%d").date() if e else None
    except Exception:
        e_d = None
    try:
        n_i = int(n) if n not in (None, "", 0) else None
    except Exception:
        n_i = None

    if s_d and not e_d and n_i:
        e_d = s_d + timedelta(days=n_i - 1)
        out["end_date"] = e_d.isoformat()
    if s_d and e_d and not n_i:
        out["num_days"] = (e_d - s_d).days + 1
    if s_d and not e_d and not n_i:
        out["end_date"] = s_d.isoformat()
        out["num_days"] = 1
    return out


def _schema_for_extractor(detected_type: str) -> Dict[str, Any]:
    fields = {
        "leave_type": {
            "type": "enum",
            "values": LEAVE_TYPES_ALL,
            "desc": "Type of leave the employee is applying for.",
        },
        "start_date": {"type": "date", "desc": "First day of leave."},
        "end_date":   {"type": "date", "desc": "Last day of leave (inclusive)."},
        "num_days":   {"type": "integer", "desc": "Number of leave days requested."},
        "reason":     {"type": "string", "desc": "Why the leave is being taken."},
    }
    if detected_type in ("casual", "sick"):
        fields["day_type"] = {
            "type": "enum",
            "values": ["full day", "half day"],
            "desc": "Whether the leave is for a full or half day.",
            "optional": True,
        }
        fields["half_period"] = {
            "type": "enum",
            "values": ["1st half", "2nd half"],
            "desc": "If half-day, which half.",
            "optional": True,
        }
    if detected_type == "sick":
        fields["subcategory"] = {
            "type": "string",
            "desc": "Specific sickness category.",
            "optional": True,
        }
    if detected_type == "advance_earned":
        fields["subcategory"] = {
            "type": "string",
            "desc": "Always 'adv leave' for advance earned leave.",
            "optional": True,
        }
    if detected_type == "adoption":
        fields["date_of_adoption"] = {"type": "date", "desc": "Date of the adoption.", "optional": True}
    if detected_type == "flexi":
        fields["festival_category"] = {
            "type": "string",
            "desc": "Festival / category of leave (e.g. Diwali, Christmas).",
            "optional": True,
        }
    if detected_type == "lwp":
        fields["sub_reason"] = {
            "type": "enum",
            "values": LWP_SUB_REASONS,
            "desc": "Sub-reason for the LWP.",
            "optional": True,
        }
        fields["email"] = {"type": "string", "desc": "Contact email.", "optional": True}
    return {"fields": fields, "context": "Indian/TCS HR context. Default DD-MM-YYYY date order."}


# ---------------- main ----------------

def process_leave_chat(session_id: str, user_input: str) -> Dict[str, Any]:
    # Build bus, register agents
    bus = AgentBus(session_id, str(user_input))
    bus.register(extractor_agent.name, extractor_agent.handle)
    bus.register(smart_validator.name, smart_validator.handle)

    # Reset on a new request keyword
    if isinstance(user_input, str) and any(
        kw in user_input.lower()
        for kw in ["apply leave", "new leave", "request leave", "want leave"]
    ):
        memory_store.clear(session_id)

    # JSON form submission vs free text
    is_json = False
    payload_in: Dict[str, Any] = {}
    try:
        parsed = json.loads(user_input) if isinstance(user_input, str) else user_input
        if isinstance(parsed, dict):
            is_json = True
            payload_in = parsed
    except Exception:
        pass

    session = memory_store.get_session(session_id)
    detected_type = session.get("leave_type") or ""

    if is_json:
        if payload_in.get("leave_type"):
            detected_type = payload_in["leave_type"]
        memory_store.update_data(session_id, payload_in)
    else:
        # Detect leave type from text
        dt = _detect_leave_type(user_input)
        if dt:
            detected_type = dt
            memory_store.update(session_id, "leave_type", dt)

        # Ask the extractor agent over the bus
        schema = _schema_for_extractor(detected_type)
        extracted = bus.send(
            from_agent="LEAVE_AGENT",
            to_agent=extractor_agent.name,
            intent="extract",
            payload={"text": user_input, "schema": schema},
        ) or {}
        if extracted.get("leave_type") and not detected_type:
            detected_type = extracted["leave_type"]
            memory_store.update(session_id, "leave_type", detected_type)
        memory_store.update_data(session_id, extracted)

    # Pull merged session state
    session = memory_store.get_session(session_id)
    data = dict(session.get("data", {}))
    if detected_type:
        data["leave_type"] = detected_type

    # Derive missing dates from num_days etc.
    data = _derive_dates(data)
    memory_store.update_data(session_id, data)

    # If we still don't know the leave type, ask for it (no validator needed yet)
    if not detected_type:
        return {
            "status": "form",
            "message": "Which type of leave are you applying for?",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "missing": ["leave_type"],
            "trace": bus.trace_dicts(),
        }

    # Compute per-type required-field gap
    required = PER_TYPE_FIELDS.get(detected_type, ["leave_type", "start_date", "end_date", "reason"])
    missing = [f for f in required if not data.get(f)]

    if missing:
        return {
            "status": "form",
            "message": "Please confirm your leave details",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "missing": missing,
            "leave_type_detected": detected_type,
            "trace": bus.trace_dicts(),
        }

    # ---- Pre-DB validation via validator agent ----
    # The view (with auth) injects the employee; here we run rules without balance.
    vr = bus.send(
        from_agent="LEAVE_AGENT",
        to_agent=smart_validator.name,
        intent="validate",
        payload={"domain": "leave", "data": data, "context": {}},
    ) or {"ok": True, "corrections": {}, "violations": []}

    # Apply corrections silently
    if vr.get("corrections"):
        memory_store.update_data(session_id, vr["corrections"])
        data.update(vr["corrections"])

    if not vr.get("ok"):
        return {
            "status": "form",
            "message": "I need to fix a few things before submitting",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "missing": [v["field"] for v in vr.get("violations", [])],
            "violations": vr.get("violations", []),
            "warnings": vr.get("warnings", []),
            "leave_type_detected": detected_type,
            "trace": bus.trace_dicts(),
        }

    # All good - hand off to the view's DB write
    memory_store.clear(session_id)
    return {
        "status": "processing",
        "steps": [
            {"step": "Analysis",     "status": "done"},
            {"step": "Integration",  "status": "running"},
            {"step": "Verification", "status": "pending"},
            {"step": "Execution",    "status": "pending"},
        ],
        "final_data": data,
        "warnings": vr.get("warnings", []),
        "trace": bus.trace_dicts(),
    }
