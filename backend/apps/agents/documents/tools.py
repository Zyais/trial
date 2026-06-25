"""
Tools for the Documents agent.

  - detect_doc_type       -> salary | insurance | medical | hr_policy | holiday_policy | other
  - extract_period        -> {year, month}
  - parse_pdf             -> {parsed_data, raw_text}
  - answer_from_text      -> LLM-backed grounded QA (with a heuristic fallback)
  - llm_summarize_doc     -> short summary of a document for cross-questioning
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Optional

from apps.agents.shared.date_parser import parse_date as _parse_date_shared


MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}

MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]


# -------- intent classification ---------------------------------------------

DOC_TYPE_KEYWORDS = [
    # (doc_type, [keywords]) - first match wins
    ("global",          ["organization announcement", "org announcement", "company announcement",
                         "hierarchy change", "policy update", "global document",
                         "company circular", "internal broadcast"]),
    ("hr_policy",       ["hr policy", "hr policies", "human resources policy", "employee policy", "code of conduct"]),
    ("holiday_policy",  ["holiday policy", "holiday list", "leave policy", "company holiday", "list of holidays"]),
    ("medical",         ["medical claim", "medical bill", "medical report", "medical record",
                         "medical", "hospital bill", "treatment", "prescription", "diagnosis"]),
    ("insurance",       ["insurance", "mediclaim", "health insurance", "policy",
                         "premium", "sum insured", "insurance claim"]),
    ("salary",          ["salary slip", "payslip", "pay slip", "pay-slip",
                         "salary", "payroll", "ctc", "earnings", "net pay", "gross pay"]),
]


def detect_doc_type(text: str) -> str:
    if not text:
        return "unknown"
    t = text.lower()
    for doc_type, kws in DOC_TYPE_KEYWORDS:
        for kw in kws:
            if kw in t:
                return doc_type
    return "unknown"


# -------- period extraction --------------------------------------------------

def _prev_month(today=None):
    today = today or datetime.today().date()
    first = today.replace(day=1)
    last_month_end = first - timedelta(days=1)
    return last_month_end.year, last_month_end.month


def extract_period(text: str):
    """Returns {'year': int|None, 'month': int|None} for free-text references."""
    out = {"year": None, "month": None}
    if not text:
        return out
    t = text.lower()
    today = datetime.today().date()

    if "previous month" in t or "last month" in t:
        y, m = _prev_month(today)
        out["year"], out["month"] = y, m
        return out
    if "this month" in t or "current month" in t:
        out["year"], out["month"] = today.year, today.month
        return out

    m_year = re.search(
        r"\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
        r"aug(?:ust)?|sep(?:t)?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+"
        r"(\d{4})\b", t)
    if m_year:
        out["month"] = MONTHS.get(m_year.group(1))
        out["year"] = int(m_year.group(2))
        return out

    ym = re.search(r"\b(20\d{2})[-/](0?[1-9]|1[0-2])\b", t)
    if ym:
        out["year"] = int(ym.group(1))
        out["month"] = int(ym.group(2))
        return out

    my = re.search(r"\b(0?[1-9]|1[0-2])[-/](20\d{2})\b", t)
    if my:
        out["month"] = int(my.group(1))
        out["year"] = int(my.group(2))
        return out

    for name, idx in MONTHS.items():
        if re.search(rf"\b{name}\b", t):
            out["month"] = idx
            break

    y_only = re.search(r"\b(20\d{2})\b", t)
    if y_only:
        out["year"] = int(y_only.group(1))

    return out


# -------- PDF parsing -------------------------------------------------------

def parse_pdf(file_path: str):
    """Returns {'raw_text': str, 'parsed_data': dict}."""
    try:
        import pdfplumber  # type: ignore
    except Exception:
        return {"raw_text": "", "parsed_data": {}}

    raw_text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                txt = page.extract_text() or ""
                raw_text += txt + "\n"
    except Exception as e:
        print("PDF READ ERROR:", file_path, e)
        return {"raw_text": "", "parsed_data": {}}

    return {"raw_text": raw_text, "parsed_data": _heuristic_key_values(raw_text)}


def _heuristic_key_values(text: str):
    if not text:
        return {}
    data = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^([A-Za-z][A-Za-z0-9 /()&._-]{2,40})\s*[:\-]\s+(.+)$", line)
        if m:
            key = m.group(1).strip().lower().replace(" ", "_")
            val = m.group(2).strip()
            if key and val and len(val) < 200:
                data[key] = val
    return data


# -------- LLM-grounded QA ---------------------------------------------------

def _get_llm():
    try:
        from apps.agents.llm_config import get_llm
        return get_llm()
    except Exception:
        return None


def _call_llm(llm, prompt: str) -> Optional[str]:
    if llm is None:
        return None
    try:
        if hasattr(llm, "call"):
            return str(llm.call(prompt))
        if callable(llm):
            return str(llm(prompt))
    except Exception as e:
        print("LLM call failed:", e)
    return None


def answer_from_text(question: str, parsed: dict, raw_text: str, doc_title: str = "") -> Optional[str]:
    """
    Cross-question answering on a presented document.

    Strategy:
      1. LLM with the document text as context (the interactive feel).
      2. Heuristic substring / parsed-key fallback if LLM is unreachable.
    """
    if not question:
        return None

    # 1) LLM-grounded path
    llm = _get_llm()
    if llm and raw_text:
        # Trim to keep the prompt reasonable
        text_for_prompt = raw_text[:6000]
        prompt = f"""You are a helpful HR assistant answering questions about an employee's document.

DOCUMENT TITLE: {doc_title or "(untitled)"}

DOCUMENT CONTENT:
\"\"\"
{text_for_prompt}
\"\"\"

EMPLOYEE'S QUESTION:
\"\"\"{question}\"\"\"

Instructions:
- Answer using ONLY information visible in the document above.
- If the answer is a number/amount, quote the exact figure as shown.
- If the answer is not in the document, reply exactly: "I couldn't find that in this document."
- Keep your answer to 1-3 sentences.
- Do NOT invent details. Do NOT add disclaimers.
"""
        out = _call_llm(llm, prompt)
        if out:
            cleaned = out.strip()
            # Strip "Answer:" prefix if the model added one
            cleaned = re.sub(r"^(answer\s*[:\-]\s*)", "", cleaned, flags=re.IGNORECASE).strip()
            if cleaned:
                return cleaned

    # 2) Heuristic fallback
    return _heuristic_answer(question, parsed, raw_text)


def _heuristic_answer(question: str, parsed: dict, raw_text: str) -> Optional[str]:
    if not question:
        return None
    q = question.lower()
    if parsed:
        for key, val in parsed.items():
            pretty = key.replace("_", " ")
            if pretty in q:
                return f"{pretty.title()}: {val}"
        ALIASES = {
            "net pay":    ["net_pay", "net_salary", "net_amount", "net"],
            "gross":      ["gross_pay", "gross_salary", "gross"],
            "basic":      ["basic", "basic_pay", "basic_salary"],
            "hra":        ["hra", "house_rent_allowance"],
            "tax":        ["tax", "income_tax", "tds"],
            "pf":         ["pf", "provident_fund", "employee_pf"],
            "deductions": ["total_deductions", "deductions"],
        }
        for alias, keys in ALIASES.items():
            if alias in q:
                for k in keys:
                    if k in parsed:
                        return f"{alias.title()}: {parsed[k]}"
    if raw_text:
        for line in raw_text.splitlines():
            low = line.lower()
            for token in q.split():
                if len(token) > 3 and token in low:
                    return line.strip()
    return None


def llm_summarize_doc(parsed: dict, raw_text: str, doc_title: str = "") -> str:
    """One-paragraph summary of the document. Empty string if unreachable."""
    llm = _get_llm()
    if not llm or not raw_text:
        return ""
    prompt = f"""Write a 2-sentence summary of this document for the employee.

TITLE: {doc_title}

CONTENT:
\"\"\"
{raw_text[:4000]}
\"\"\"

Summary (factual, no greeting, no formatting):"""
    out = _call_llm(llm, prompt) or ""
    return out.strip().strip('"')
