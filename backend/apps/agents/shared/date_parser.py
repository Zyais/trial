"""
Robust date / duration parser used by every sub-agent.

Strategy:
  1. Try a chain of deterministic regex parsers — these handle every
     unambiguous format we've seen (ISO, slash, dotted, "21st january 2026",
     "jan 21, 2026", "tomorrow", "next monday", "in 3 days", etc).
  2. If the deterministic pass fails AND an LLM is reachable, fall back
     to a structured-output LLM call.
  3. If both fail, return None and let the caller ask the user.

This module is the SINGLE source of truth for date handling across the
project. Do not write ad-hoc date regexes in agent code.
"""

from __future__ import annotations

import os
import re
import json
import calendar
from datetime import date, datetime, timedelta
from typing import Optional, Tuple

# ---------------------------------------------------------------------------
# Month + ordinal vocab
# ---------------------------------------------------------------------------
_MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sept": 9, "sep": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}

_ORDINAL_RE = re.compile(r"(\d{1,2})(st|nd|rd|th)", re.IGNORECASE)
_WEEKDAYS = {
    "monday": 0, "mon": 0,
    "tuesday": 1, "tue": 1, "tues": 1,
    "wednesday": 2, "wed": 2,
    "thursday": 3, "thu": 3, "thurs": 3,
    "friday": 4, "fri": 4,
    "saturday": 5, "sat": 5,
    "sunday": 6, "sun": 6,
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _today() -> date:
    """Indirection so tests can monkey-patch."""
    return date.today()


def _safe_date(y: int, m: int, d: int) -> Optional[date]:
    try:
        return date(y, m, d)
    except ValueError:
        return None


def _strip_ordinals(text: str) -> str:
    return _ORDINAL_RE.sub(r"\1", text)


def _two_digit_year(yy: int) -> int:
    # 00..69 -> 2000..2069, 70..99 -> 1970..1999
    return 2000 + yy if yy < 70 else 1900 + yy


# ---------------------------------------------------------------------------
# Single-date deterministic parser
# ---------------------------------------------------------------------------

def _parse_relative(text: str, today: date) -> Optional[date]:
    """today / tomorrow / yesterday / day after tomorrow / next monday / in N days.

    Matches as whole-word tokens so 'sick leave today' resolves to today.
    Order matters: longer phrases first.
    """
    t = text.lower().strip()

    if "day after tomorrow" in t:
        return today + timedelta(days=2)
    if "day before yesterday" in t:
        return today - timedelta(days=2)
    if re.search(r"\btomorrow\b|\btmrw\b|\btmr\b", t):
        return today + timedelta(days=1)
    if re.search(r"\byesterday\b", t):
        return today - timedelta(days=1)
    if re.search(r"\btoday\b", t):
        return today

    # "in N days" / "after N days"
    m = re.search(r"(?:in|after)\s+(\d{1,3})\s+day", t)
    if m:
        return today + timedelta(days=int(m.group(1)))

    # "N days from now" / "N days later"
    m = re.search(r"(\d{1,3})\s+days?\s+(?:from\s+now|later|hence)", t)
    if m:
        return today + timedelta(days=int(m.group(1)))

    # "next monday" / "this friday"
    m = re.search(r"(?:next|this|coming)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|tues|wed|thu|thurs|fri|sat|sun)", t)
    if m:
        target_wd = _WEEKDAYS[m.group(1)]
        cur_wd = today.weekday()
        delta = (target_wd - cur_wd) % 7
        if delta == 0:
            delta = 7  # "next monday" when today is monday -> 7 days
        return today + timedelta(days=delta)

    return None


def _parse_numeric(text: str, today: date) -> Optional[date]:
    """
    Handle all numeric / ISO / slash / dotted forms.

    Disambiguation rules:
      - If a component > 31  -> that's the year.
      - If first component > 12 and <= 31 -> DD-MM-YYYY (Indian style; matches your example "2026-21-01").
      - Otherwise prefer ISO YYYY-MM-DD when length suggests it.
    """
    t = text.strip()

    # YYYY[-/.]MM[-/.]DD  (ISO standard)
    m = re.search(r"\b(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})\b", t)
    if m:
        y, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        # If middle > 12 and last <= 12, user wrote YYYY-DD-MM (matches "2026-21-01")
        if a > 12 and b <= 12:
            return _safe_date(y, b, a)
        return _safe_date(y, a, b)

    # DD[-/.]MM[-/.]YYYY  or  MM[-/.]DD[-/.]YYYY
    m = re.search(r"\b(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})\b", t)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        # If first > 12 it must be a day
        if a > 12:
            return _safe_date(y, b, a)
        # If second > 12 it must be a day -> MM/DD/YYYY (American)
        if b > 12:
            return _safe_date(y, a, b)
        # Both <= 12: ambiguous. Default to DD/MM/YYYY (project context is India/TCS).
        return _safe_date(y, b, a)

    # DD[-/.]MM[-/.]YY
    m = re.search(r"\b(\d{1,2})[-/.](\d{1,2})[-/.](\d{2})\b", t)
    if m:
        a, b, yy = int(m.group(1)), int(m.group(2)), int(m.group(3))
        y = _two_digit_year(yy)
        if a > 12:
            return _safe_date(y, b, a)
        if b > 12:
            return _safe_date(y, a, b)
        return _safe_date(y, b, a)

    # DD-MM (no year) -> assume current year (or next year if already passed)
    m = re.search(r"\b(\d{1,2})[-/.](\d{1,2})\b", t)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        if a > 12 and b <= 12:
            d, mo = a, b
        elif b > 12 and a <= 12:
            d, mo = b, a
        else:
            d, mo = a, b   # default DD-MM
        cand = _safe_date(today.year, mo, d)
        if cand and cand < today - timedelta(days=180):
            cand = _safe_date(today.year + 1, mo, d)
        return cand

    return None


def _parse_textual(text: str, today: date) -> Optional[date]:
    """Handle 'Jan 21, 2026', '21st January 2026', '21 Jan', 'January 21',
    '21-Jan-2026', '21_jan_2026' etc."""
    # Normalize hyphens/underscores between numbers and month words to spaces,
    # so the existing patterns also catch '21-jan-2026'.
    t = _strip_ordinals(text.lower())
    t = re.sub(r"([0-9])[-_]([a-z])", r"\1 \2", t)
    t = re.sub(r"([a-z])[-_]([0-9])", r"\1 \2", t)

    # day month year   ("21 january 2026", "21st jan 2026")
    m = re.search(
        r"\b(\d{1,2})\s+(jan|january|feb|february|mar|march|apr|april|may|jun|june|"
        r"jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)"
        r"(?:\s+(\d{2,4}))?\b",
        t,
    )
    if m:
        d = int(m.group(1))
        mo = _MONTHS[m.group(2)]
        y = int(m.group(3)) if m.group(3) else today.year
        if y < 100:
            y = _two_digit_year(y)
        cand = _safe_date(y, mo, d)
        if cand and not m.group(3) and cand < today - timedelta(days=180):
            cand = _safe_date(today.year + 1, mo, d)
        return cand

    # month day year   ("january 21, 2026", "jan 21 2026")
    m = re.search(
        r"\b(jan|january|feb|february|mar|march|apr|april|may|jun|june|"
        r"jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)"
        r"\s+(\d{1,2})(?:,?\s+(\d{2,4}))?\b",
        t,
    )
    if m:
        mo = _MONTHS[m.group(1)]
        d = int(m.group(2))
        y = int(m.group(3)) if m.group(3) else today.year
        if y < 100:
            y = _two_digit_year(y)
        cand = _safe_date(y, mo, d)
        if cand and not m.group(3) and cand < today - timedelta(days=180):
            cand = _safe_date(today.year + 1, mo, d)
        return cand

    return None


def parse_date(text: str, today: Optional[date] = None) -> Optional[date]:
    """
    Parse a single date out of free text.

    Tries (in order): relative words, ISO/slash/dotted numeric, textual month names.
    Returns a `date` or None.
    """
    if not text:
        return None
    today = today or _today()
    text = str(text).strip()

    for fn in (_parse_relative, _parse_numeric, _parse_textual):
        d = fn(text, today)
        if d:
            return d
    return None


# ---------------------------------------------------------------------------
# Date-range / duration extraction
# ---------------------------------------------------------------------------

_DURATION_RE = re.compile(
    r"\b(?:for\s+)?(\d{1,3})\s*(day|days|d|week|weeks|wk|wks)\b",
    re.IGNORECASE,
)


def extract_num_days(text: str) -> Optional[int]:
    """Pull '3 days', '2 weeks', 'for 5 d' out of text -> integer day count."""
    if not text:
        return None
    m = _DURATION_RE.search(text)
    if not m:
        return None
    n = int(m.group(1))
    unit = m.group(2).lower()
    if unit.startswith("w"):
        n *= 7
    return n


def extract_date_range(text: str, today: Optional[date] = None) -> dict:
    """
    Pull (start_date, end_date, num_days) out of free text. Returns a dict with
    ISO-formatted strings or None for each field.

    Recognises:
      - "from X to Y", "X till Y", "X through Y"
      - "X for N days"
      - explicit ranges using `-` between two dates
      - single date with no duration -> end = start, num_days = 1
      - duration with no date -> start = today
    """
    today = today or _today()
    out = {"start_date": None, "end_date": None, "num_days": None}
    if not text:
        return out

    raw = str(text)
    cleaned = _strip_ordinals(raw)

    # "from X to Y" / "X to Y" / "X till Y" / "X through Y" / "between X and Y"
    range_patterns = [
        r"from\s+(.+?)\s+(?:to|till|until|through|thru|-)\s+(.+?)(?:[.,]|$|\s+for\s|\s+because|\s+due|\s+reason)",
        r"between\s+(.+?)\s+and\s+(.+?)(?:[.,]|$|\s+for\s|\s+because|\s+due|\s+reason)",
    ]
    for pat in range_patterns:
        m = re.search(pat, cleaned, re.IGNORECASE)
        if m:
            s = parse_date(m.group(1), today)
            e = parse_date(m.group(2), today)
            if s and e:
                if e < s:
                    s, e = e, s
                out["start_date"] = s.isoformat()
                out["end_date"] = e.isoformat()
                out["num_days"] = (e - s).days + 1
                return out

    # "X for N days"
    m = re.search(
        r"(?:from\s+|starting\s+|on\s+)?(.+?)\s+for\s+(\d{1,3})\s*(day|days|week|weeks)\b",
        cleaned,
        re.IGNORECASE,
    )
    if m:
        s = parse_date(m.group(1), today)
        n = int(m.group(2))
        if m.group(3).lower().startswith("w"):
            n *= 7
        if s and n > 0:
            e = s + timedelta(days=n - 1)
            out["start_date"] = s.isoformat()
            out["end_date"] = e.isoformat()
            out["num_days"] = n
            return out

    # Plain "N days" -> starting today
    n = extract_num_days(cleaned)

    # Single date anywhere in the text
    single = parse_date(cleaned, today)

    if single and n:
        e = single + timedelta(days=n - 1)
        out["start_date"] = single.isoformat()
        out["end_date"] = e.isoformat()
        out["num_days"] = n
        return out

    if single:
        out["start_date"] = single.isoformat()
        out["end_date"] = single.isoformat()
        out["num_days"] = 1
        return out

    if n:
        s = today
        e = s + timedelta(days=n - 1)
        out["start_date"] = s.isoformat()
        out["end_date"] = e.isoformat()
        out["num_days"] = n
        return out

    return out


# ---------------------------------------------------------------------------
# LLM fallback (only when deterministic pass returns nothing useful)
# ---------------------------------------------------------------------------

def llm_extract_dates(text: str, today: Optional[date] = None) -> dict:
    """
    Ask the LLM for {start_date, end_date, num_days} as a strict JSON object.
    Used only when the deterministic parser couldn't find a range.
    Falls back to {} if the LLM is unreachable / returns junk.
    """
    today = today or _today()
    try:
        from apps.agents.llm_config import get_llm
        llm = get_llm()
    except Exception:
        return {}

    prompt = f"""
You are a strict JSON date extractor. Today is {today.isoformat()}.

Read this user message:
\"\"\"{text}\"\"\"

Return ONLY a JSON object with these keys:
- start_date: "YYYY-MM-DD" or null
- end_date: "YYYY-MM-DD" or null
- num_days: integer or null

Rules:
- If only one date is mentioned, set end_date = start_date and num_days = 1.
- If a duration is mentioned without a date (e.g. "for 3 days"),
  use today as start_date.
- Output JSON only, no explanation, no markdown.
"""
    try:
        # CrewAI LLM object exposes .call() / __call__ depending on version.
        call = getattr(llm, "call", None) or llm
        raw = call(prompt) if callable(call) else None
        if raw is None:
            return {}
        s = str(raw).strip()
        # Strip ``` fences if present
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.IGNORECASE).strip()
        # Grab the first {...} block
        m = re.search(r"\{.*\}", s, re.DOTALL)
        if m:
            s = m.group(0)
        data = json.loads(s)
        return {
            "start_date": data.get("start_date"),
            "end_date":   data.get("end_date"),
            "num_days":   data.get("num_days"),
        }
    except Exception as e:
        print("LLM date extract failed:", e)
        return {}


def smart_extract_date_range(text: str, today: Optional[date] = None) -> dict:
    """Public API: deterministic first, LLM second."""
    today = today or _today()
    out = extract_date_range(text, today)
    if out.get("start_date"):
        return out
    fallback = llm_extract_dates(text, today)
    if fallback.get("start_date"):
        return fallback
    return out


# ---------------------------------------------------------------------------
# Convenience exports
# ---------------------------------------------------------------------------

__all__ = [
    "parse_date",
    "extract_num_days",
    "extract_date_range",
    "smart_extract_date_range",
    "llm_extract_dates",
]
