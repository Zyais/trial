"""
Location Access sub-agent.

Mirrors the leave_service pipeline: extract -> merge with memory -> ask
for missing fields via 'form' -> on submit, return status='processing' so
the view writes to DB.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime, timedelta
from typing import Any, Dict

from apps.agents.shared.agent_bus import AgentBus
from .memory import location_memory


REQUIRED_PERMANENT = ["access_type", "country", "location", "start_date", "reason"]
REQUIRED_TEMPORARY = ["access_type", "country", "location", "start_date", "end_date", "reason"]


# Match the catalogue in views.py so the agent suggests the right options
LOCATIONS = {
    "India": ["TCS-Chennai-Sholinganallur", "TCS-Bangalore-Whitefield",
              "TCS-Hyderabad-Madhapur", "TCS-Pune-Hinjewadi",
              "TCS-Mumbai-Powai", "TCS-Delhi-Noida"],
    "United States": ["TCS-Edison NJ", "TCS-Cincinnati OH", "TCS-Plano TX"],
    "United Kingdom": ["TCS-London", "TCS-Edinburgh"],
    "Singapore": ["TCS-Singapore Tower"],
}


def base_form() -> Dict[str, Any]:
    return {
        "access_type": "",
        "country": "",
        "location": "",
        "start_date": "",
        "end_date": "",
        "reason": "",
    }


def _detect_access_type(text: str) -> str:
    t = (text or "").lower()
    if "temporary" in t or "temp " in t or "visit" in t or "short-term" in t:
        return "temporary"
    if "permanent" in t or "preferred" in t or "ongoing" in t:
        return "permanent"
    return ""


def _detect_country(text: str) -> str:
    t = (text or "").lower()
    for c in LOCATIONS:
        if c.lower() in t:
            return c
    if "india" in t or "chennai" in t or "bangalore" in t or "hyderabad" in t or \
       "pune" in t or "mumbai" in t or "delhi" in t or "noida" in t:
        return "India"
    if "us" in t or "usa" in t or "united states" in t:
        return "United States"
    if "uk" in t or "united kingdom" in t or "london" in t:
        return "United Kingdom"
    return ""


def _detect_location(text: str, country: str) -> str:
    if not country:
        return ""
    t = (text or "").lower()
    for loc in LOCATIONS.get(country, []):
        if loc.lower() in t:
            return loc
        # Match city-name portion
        city = loc.split("-")[1].lower() if "-" in loc else loc.lower()
        if city in t:
            return loc
    return ""


def _parse_iso_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(str(s).strip(), "%Y-%m-%d").date()
    except Exception:
        return None


def _detect_dates(text: str) -> Dict[str, str]:
    """Pull common date phrases out of free text."""
    t = (text or "").lower()
    today = date.today()
    out = {"start_date": "", "end_date": ""}

    if "tomorrow" in t:
        out["start_date"] = (today + timedelta(days=1)).isoformat()
    elif "today" in t:
        out["start_date"] = today.isoformat()
    elif "next week" in t:
        out["start_date"] = (today + timedelta(days=7)).isoformat()

    # explicit YYYY-MM-DD
    iso_matches = re.findall(r"\b(20\d{2}-\d{1,2}-\d{1,2})\b", text or "")
    if iso_matches:
        if not out["start_date"]:
            out["start_date"] = iso_matches[0]
        if len(iso_matches) > 1:
            out["end_date"] = iso_matches[1]

    return out


def _extract_fields(text: str) -> Dict[str, Any]:
    if not text:
        return {}
    out = {}
    at = _detect_access_type(text)
    if at:
        out["access_type"] = at
    country = _detect_country(text)
    if country:
        out["country"] = country
    if country:
        loc = _detect_location(text, country)
        if loc:
            out["location"] = loc
    dates = _detect_dates(text)
    for k, v in dates.items():
        if v:
            out[k] = v
    # reason hint
    m = re.search(r"(because|for|due to)\s+(.+)", text, re.IGNORECASE)
    if m:
        out["reason"] = m.group(2).strip()[:200]
    return out


def _required_fields(access_type: str):
    return REQUIRED_TEMPORARY if access_type == "temporary" else REQUIRED_PERMANENT


def _missing(form: Dict[str, Any]) -> list:
    req = _required_fields(form.get("access_type") or "")
    return [k for k in req if not form.get(k)]


def process_location_chat(session_id: str, user_input: str) -> Dict[str, Any]:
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

    session_form = location_memory.get_session(session_id).get("form") or base_form()

    if is_json:
        # User submitted the form
        form = {**session_form, **{k: v for k, v in payload.items() if not k.startswith("_")}}
    else:
        # Free text - extract fields and merge
        bus.invoke("EXTRACTOR_AGENT", "extract location-access fields", {"text": user_input})
        extracted = _extract_fields(user_input)
        bus.result("EXTRACTOR_AGENT", "extracted", extracted)
        form = {**session_form, **{k: v for k, v in extracted.items() if v}}

    location_memory.update(session_id, "form", form)

    missing = _missing(form)
    if missing:
        msg = ("I need a few details for your office access request:"
               if not is_json else "Some required fields are still missing.")
        return {
            "status": "form",
            "agent": "LOCATION_AGENT",
            "message": msg,
            "prefilled_data": form,
            "missing": missing,
            "locations": LOCATIONS,
            "trace": bus.trace_dicts(),
        }

    # Light pre-validation
    s = _parse_iso_date(form.get("start_date"))
    e = _parse_iso_date(form.get("end_date"))
    violations = []
    if s and s < date.today():
        violations.append({"field": "start_date", "reason": "Start date can't be in the past."})
    if form.get("access_type") == "temporary":
        if e and s and e < s:
            violations.append({"field": "end_date", "reason": "End date must be on or after start date."})

    if violations:
        return {
            "status": "form",
            "agent": "LOCATION_AGENT",
            "message": "Please fix the highlighted fields.",
            "prefilled_data": form,
            "missing": [],
            "violations": violations,
            "locations": LOCATIONS,
            "trace": bus.trace_dicts(),
        }

    # Hand off to the view layer to do the DB write
    location_memory.clear(session_id)
    return {
        "status": "processing",
        "agent": "LOCATION_AGENT",
        "message": "Submitting your access request...",
        "final_data": form,
        "trace": bus.trace_dicts(),
    }
