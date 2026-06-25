"""
Timesheet sub-agent.

Wired the same way as leave_service: agent bus, extractor agent, smart
validator. See leave_service.py docstring for the high-level flow.

Specific date rules:
  - 'today' and 'yesterday' always allowed
  - Thursday: + Friday
  - Last week of month, Tue+: + remaining weekdays of that week
  - No future dates outside those exceptions
"""

from __future__ import annotations

import json
from datetime import date
from typing import Any, Dict

from apps.agents.shared.agent_bus import AgentBus
from apps.agents.shared.extractor_agent import extractor_agent
from apps.agents.shared.smart_validator import smart_validator

from .memory import timesheet_memory
from apps.attendance.utils import allowed_fill_dates


def base_form() -> Dict[str, Any]:
    return {
        "hours": "",
        "target_date": "",
        "task_intent": "",
        "task_id": "",
        "notes": "",
        "scope": "today",
    }


def _schema() -> Dict[str, Any]:
    return {
        "fields": {
            "hours":       {"type": "float", "desc": "Hours worked that day (max 12)."},
            "target_date": {"type": "date", "desc": "Date being logged."},
            "task_intent": {
                "type": "enum",
                "values": ["assigned", "unassigned"],
                "desc": "Whether the work was on an assigned project task or unassigned (training, hackathon, etc).",
            },
            "scope": {
                "type": "enum",
                "values": ["today", "week"],
                "desc": "Fill just the chosen date or all allowed dates this week.",
                "optional": True,
            },
            "notes": {"type": "string", "desc": "Optional notes.", "optional": True},
        },
    }


def process_timesheet_chat(session_id: str, user_input: str) -> Dict[str, Any]:
    bus = AgentBus(session_id, str(user_input))
    bus.register(extractor_agent.name, extractor_agent.handle)
    bus.register(smart_validator.name, smart_validator.handle)

    if isinstance(user_input, str) and any(
        kw in user_input.lower()
        for kw in ["fill timesheet", "log hours", "log timesheet", "fill attendance"]
    ):
        timesheet_memory.clear(session_id)

    is_json = False
    payload_in: Dict[str, Any] = {}
    try:
        parsed = json.loads(user_input) if isinstance(user_input, str) else user_input
        if isinstance(parsed, dict):
            is_json = True
            payload_in = parsed
    except Exception:
        pass

    if is_json:
        timesheet_memory.update_data(session_id, payload_in)
    else:
        extracted = bus.send(
            from_agent="TIMESHEET_AGENT",
            to_agent=extractor_agent.name,
            intent="extract",
            payload={"text": user_input, "schema": _schema()},
        ) or {}
        timesheet_memory.update_data(session_id, extracted)

    data = dict(timesheet_memory.get_session(session_id).get("data", {}))
    data.setdefault("scope", "today")

    allowed = [d.isoformat() for d in allowed_fill_dates(date.today())]

    # Required gap
    required = ["hours", "target_date", "task_intent"]
    missing = [f for f in required if not data.get(f)]

    if missing:
        return {
            "status": "form",
            "message": "Please confirm your timesheet details",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "allowed_dates": allowed,
            "missing": missing,
            "trace": bus.trace_dicts(),
        }

    # Pre-DB validate (date in window, hours <=12, etc.)
    vr = bus.send(
        from_agent="TIMESHEET_AGENT",
        to_agent=smart_validator.name,
        intent="validate",
        payload={"domain": "timesheet", "data": data, "context": {}},
    ) or {"ok": True}

    if not vr.get("ok"):
        return {
            "status": "form",
            "message": "Some fields need to be corrected",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "allowed_dates": allowed,
            "missing": [v["field"] for v in vr.get("violations", [])],
            "violations": vr.get("violations", []),
            "trace": bus.trace_dicts(),
        }

    timesheet_memory.clear(session_id)
    return {
        "status": "processing",
        "steps": [
            {"step": "Analysis",     "status": "done"},
            {"step": "Integration",  "status": "running"},
            {"step": "Verification", "status": "pending"},
            {"step": "Execution",    "status": "pending"},
        ],
        "final_data": data,
        "trace": bus.trace_dicts(),
    }
