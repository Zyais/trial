"""
ExtractorAgent.

A small LLM-backed agent that takes a free-text user prompt + a schema of
fields it should pull out, and returns a strict JSON object. This is the
single brain used by every sub-agent for natural-language understanding;
the sub-agents themselves keep the business rules.

Why this exists:
  Before: each sub-agent had its own regex (`extract_known_fields`) that
  couldn't handle anything outside one or two phrasings, and the agents
  never actually used the LLM for understanding.

  After: sub-agents call `extractor.extract(text, schema)` over the bus.
  The extractor calls the LLM with a focused prompt, then validates the
  shape. Deterministic helpers (dates, hours) run alongside as guards.
"""

from __future__ import annotations

import json
import re
from datetime import date
from typing import Any, Dict, List, Optional

from .date_parser import smart_extract_date_range, parse_date, extract_num_days


def _get_llm():
    try:
        from apps.agents.llm_config import get_llm
        return get_llm()
    except Exception:
        return None


def _call_llm(llm, prompt: str) -> Optional[str]:
    """Call the CrewAI LLM in a version-tolerant way."""
    if llm is None:
        return None
    try:
        if hasattr(llm, "call"):
            return str(llm.call(prompt))
        if callable(llm):
            return str(llm(prompt))
    except Exception as e:
        print("Extractor LLM call failed:", e)
    return None


def _strip_to_json(s: str) -> str:
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s.strip(), flags=re.IGNORECASE).strip()
    m = re.search(r"\{.*\}", s, re.DOTALL)
    return m.group(0) if m else s


class ExtractorAgent:
    """
    Schema-driven structured extractor.

    `schema` shape:
        {
            "fields": {
                "leave_type":  {"type": "enum", "values": [...], "desc": "..."},
                "start_date":  {"type": "date", "desc": "..."},
                "num_days":    {"type": "integer", "desc": "..."},
                "reason":      {"type": "string", "desc": "..."},
                "day_type":    {"type": "enum", "values": ["full", "half"], "optional": True},
                ...
            },
            "context":  "Extra context the LLM should know (e.g. today's date)",
        }

    Returns: dict of field_name -> value (or absent if not found).
    """

    name = "EXTRACTOR_AGENT"

    def __init__(self):
        self.llm = _get_llm()

    # ---- public API ----------------------------------------------------

    def handle(self, intent: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        if intent == "extract":
            return self.extract(payload.get("text", ""), payload.get("schema", {}))
        return {"error": f"Unknown intent {intent!r}"}

    def extract(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        if not text:
            return {}

        # 1. Deterministic prepass: dates, durations, half/full day, etc.
        # These are NEVER overruled by the LLM, because regex is more reliable
        # for unambiguous patterns.
        deterministic = self._deterministic_pass(text, schema)

        # 2. LLM pass for fields we still don't have
        missing = [
            name for name in schema.get("fields", {})
            if name not in deterministic
        ]
        if not missing:
            return deterministic

        llm_result = self._llm_pass(text, schema, want_fields=missing)
        # LLM never overrides deterministic results
        for k, v in llm_result.items():
            if k in deterministic:
                continue
            if v in (None, "", []):
                continue
            deterministic[k] = v

        return deterministic

    # ---- deterministic prepass ----------------------------------------

    def _deterministic_pass(self, text: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        fields = schema.get("fields", {})
        out: Dict[str, Any] = {}
        lower = text.lower()

        # Dates and num_days
        if any(f in fields for f in ("start_date", "end_date", "num_days", "target_date")):
            r = smart_extract_date_range(text)
            if "start_date" in fields and r.get("start_date"):
                out["start_date"] = r["start_date"]
            if "end_date" in fields and r.get("end_date"):
                out["end_date"] = r["end_date"]
            if "num_days" in fields and r.get("num_days"):
                out["num_days"] = r["num_days"]
            if "target_date" in fields and r.get("start_date"):
                out["target_date"] = r["start_date"]

        # Hours (for timesheet)
        if "hours" in fields:
            m = re.search(r"(\d+(?:\.\d+)?)\s*(?:hrs?|hours?|h)\b", text, re.IGNORECASE)
            if m:
                try:
                    out["hours"] = float(m.group(1))
                except ValueError:
                    pass

        # Day type
        if "day_type" in fields:
            if "half" in lower:
                out["day_type"] = "half day"
            elif "full" in lower:
                out["day_type"] = "full day"

        # Half-day half (1st / 2nd)
        if "half_period" in fields:
            if re.search(r"\b(?:1st|first)\s*half\b", lower) or re.search(r"first half", lower):
                out["half_period"] = "1st half"
            elif re.search(r"\b(?:2nd|second)\s*half\b", lower) or re.search(r"second half", lower):
                out["half_period"] = "2nd half"

        # Asset id (GHD): EMP-LAP-1234, LAP12345, ASSET-987, etc.
        if "asset_id" in fields:
            patterns = [
                r"\basset\s*(?:id|#|no\.?|number)?\s*[:\-#]?\s*([A-Z]{0,5}[-_]?\d{3,8})\b",
                r"\b([A-Z]{2,6}[-_]?\d{4,8})\b",  # LAP12345, EMP-1001 etc.
                r"\b(LT|LAP|DT|MAC)\d{4,8}\b",
            ]
            for pat in patterns:
                m = re.search(pat, text, re.IGNORECASE)
                if m:
                    out["asset_id"] = m.group(1) if m.lastindex and m.lastindex >= 1 else m.group(0)
                    out["asset_id"] = out["asset_id"].upper()
                    break

        # Email
        if "email" in fields:
            m = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
            if m:
                out["email"] = m.group(0)

        # Task intent
        if "task_intent" in fields:
            if "unassigned" in lower:
                out["task_intent"] = "unassigned"
            elif "assigned" in lower:
                out["task_intent"] = "assigned"

        # Scope (today vs week)
        if "scope" in fields:
            if any(k in lower for k in ["whole week", "this week", "rest of week", "all allowed", "week's"]):
                out["scope"] = "week"
            else:
                out["scope"] = "today"

        return out

    # ---- LLM pass ------------------------------------------------------

    def _llm_pass(
        self,
        text: str,
        schema: Dict[str, Any],
        want_fields: List[str],
    ) -> Dict[str, Any]:
        if not self.llm or not want_fields:
            return {}

        today = date.today()
        fields = schema.get("fields", {})
        field_lines = []
        for name in want_fields:
            spec = fields.get(name, {})
            t = spec.get("type", "string")
            desc = spec.get("desc", "")
            extra = ""
            if t == "enum":
                extra = f" Allowed: {spec.get('values', [])}."
            optional = " (optional)" if spec.get("optional") else ""
            field_lines.append(f"- {name} ({t}){optional}: {desc}{extra}")

        context_line = schema.get("context", "")

        prompt = f"""You are a strict JSON field extractor. Today is {today.isoformat()}.

User message:
\"\"\"{text}\"\"\"

{("Context: " + context_line) if context_line else ""}

Extract these fields:
{chr(10).join(field_lines)}

Rules:
- Return a single JSON object. No prose, no markdown, no backticks.
- Omit fields you can't find. Don't invent values.
- Dates must be ISO format YYYY-MM-DD.
- Enums must match the allowed list exactly (lower case).
"""

        raw = _call_llm(self.llm, prompt)
        if not raw:
            return {}
        try:
            data = json.loads(_strip_to_json(raw))
            if not isinstance(data, dict):
                return {}
            # Coerce types
            out: Dict[str, Any] = {}
            for name in want_fields:
                if name not in data:
                    continue
                v = data[name]
                if v in (None, "", "null"):
                    continue
                spec = fields.get(name, {})
                t = spec.get("type", "string")
                try:
                    if t == "integer":
                        v = int(v)
                    elif t == "float":
                        v = float(v)
                    elif t == "date":
                        # Allow the LLM to return any format, re-parse it
                        d = parse_date(str(v))
                        if d:
                            v = d.isoformat()
                        else:
                            continue
                    elif t == "enum":
                        if str(v).lower() not in [str(x).lower() for x in spec.get("values", [])]:
                            continue
                        v = str(v).lower()
                    else:
                        v = str(v).strip()
                except Exception:
                    continue
                out[name] = v
            return out
        except Exception as e:
            print("Extractor LLM JSON parse failed:", e, "raw=", raw[:200] if raw else "")
            return {}


# Module-level singleton (cheap to construct)
extractor_agent = ExtractorAgent()
