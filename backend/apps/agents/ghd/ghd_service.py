"""
GHD sub-agent.

Fields-shown-to-the-user are entirely driven by the chosen catalogue item
(see catalogue.py). 'description' is required for every item but added here,
not in the catalogue, so it stays out of duplicate-render bugs.

Asset id is only required for items that actually need it (laptop / hardware
/ VPN). It is NEVER a global required field.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List

from apps.agents.shared.agent_bus import AgentBus
from apps.agents.shared.extractor_agent import extractor_agent
from apps.agents.shared.smart_validator import smart_validator

from .catalogue import CATALOGUES, get_catalogue_item, list_catalogues, all_field_options
from .memory import ghd_memory


# ---------- catalogue auto-classification ----------

CLASSIFY_KEYWORDS: List[tuple] = [
    # (keyword list, catalogue_key, item_key)
    (["outlook", "email", "mailbox", "inbox", "o365", "office 365"], "internal_it", "email_services"),
    (["vpn", "remote access", "virtual private"],                    "internal_it", "vpn_access"),
    (["laptop", "hardware", "keyboard", "mouse", "screen", "monitor", "broken", "not turning on"],
                                                                     "internal_it", "laptop_issue"),
    (["video conferencing", "webex", "zoom room", "av issue"],       "internal_it", "video_conferencing"),
    (["2office", "two office"],                                      "ultimatix_services", "2office"),
    (["anz payroll"],                                                "ultimatix_services", "anz_payroll"),
    (["apac payroll"],                                               "ultimatix_services", "apac_payroll"),
    (["leave query", "attendance query", "timesheet query"],         "hr_services", "leave_query"),
    (["payroll query", "hr salary"],                                 "hr_services", "payroll_query"),
    (["salary issue", "salary not credited"],                        "payroll_services", "salary_issue"),
    (["payslip"],                                                    "payroll_services", "payslip_request"),
    (["tax query", "tds query", "form 16"],                          "payroll_services", "tax_query"),
    (["reimburs"],                                                   "payroll_services", "reimbursement_issue"),
    (["food card"],                                                  "payroll_services", "food_card"),
    (["change request", "rfc", "ghd application change"],            "change_management", "ghd_application"),
    (["server change", "server patching", "server reboot"],          "change_management", "server_change"),
    (["soe", "windows image", "standard image"],                     "change_management", "soe_services"),
    (["server issue", "server down"],                                "corporate_datacenter", "server_issue"),
    (["storage issue", "san", "disk full"],                          "corporate_datacenter", "storage_issue"),
    (["network down", "network outage"],                             "corporate_datacenter", "network_downtime"),
    (["backup failure"],                                             "corporate_datacenter", "data_backup_failure"),
]


def _classify(text: str) -> tuple:
    t = (text or "").lower()
    best, best_len = None, 0
    for keywords, cat, item in CLASSIFY_KEYWORDS:
        for kw in keywords:
            if kw in t and len(kw) > best_len:
                best, best_len = (cat, item), len(kw)
    return best if best else (None, None)


def _detect_request_type(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ["change request", "rfc", "request for change"]):
        return "rfc"
    return "ticket"


def base_form() -> Dict[str, Any]:
    return {
        "request_type": "ticket",
        "catalogue": "",
        "catalogue_item": "",
        "description": "",
        # per-item fields - only some are needed depending on item
        "mail_box": "",
        "preferred_time": "",
        "asset_id": "",
        "issue_request_details": "",
        "request_related_to": "",
        "change_summary": "",
        "business_justification": "",
        "rollback_plan": "",
        "document_urls": [],
    }


def required_fields_for(cat_key: str, item_key: str) -> List[str]:
    """Catalogue + item -> [catalogue, catalogue_item, description, <item-specific>]."""
    base = ["catalogue", "catalogue_item", "description"]
    item = get_catalogue_item(cat_key, item_key)
    if item:
        for f in item.get("fields", []):
            if f not in base:
                base.append(f)
    return base


def _schema_for_extractor() -> Dict[str, Any]:
    return {
        "fields": {
            "catalogue":      {"type": "string", "desc": "Catalogue key (e.g. internal_it).", "optional": True},
            "catalogue_item": {"type": "string", "desc": "Catalogue item key.", "optional": True},
            "description":    {"type": "string", "desc": "Free-text description of the issue."},
            "asset_id":       {"type": "string", "desc": "Asset / laptop / device ID.", "optional": True},
            "mail_box":       {"type": "string", "desc": "Mailbox type if applicable.", "optional": True},
            "preferred_time": {"type": "string", "desc": "Preferred contact window.", "optional": True},
            "request_type":   {"type": "enum", "values": ["ticket", "rfc"], "desc": "Type of request.", "optional": True},
            "request_related_to":     {"type": "string", "desc": "2Office sub-topic.", "optional": True},
            "change_summary":         {"type": "string", "desc": "RFC: change summary.", "optional": True},
            "business_justification": {"type": "string", "desc": "RFC: business justification.", "optional": True},
            "rollback_plan":          {"type": "string", "desc": "RFC: rollback plan.", "optional": True},
        }
    }


# ---------- main entry ----------

def process_ghd_chat(session_id: str, user_input: str) -> Dict[str, Any]:
    bus = AgentBus(session_id, str(user_input))
    bus.register(extractor_agent.name, extractor_agent.handle)
    bus.register(smart_validator.name, smart_validator.handle)

    if isinstance(user_input, str) and any(
        kw in user_input.lower()
        for kw in ["raise ticket", "raise a ticket", "open ticket", "ghd", "helpdesk", "rfc", "change request"]
    ):
        ghd_memory.clear(session_id)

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
        ghd_memory.update_data(session_id, payload_in)
    else:
        # Auto-classify first (fast path), then ask extractor for the rest
        cat, item = _classify(user_input)
        seed: Dict[str, Any] = {
            "request_type": _detect_request_type(user_input),
            "description": (user_input or "").strip(),
        }
        if cat and item:
            seed["catalogue"] = cat
            seed["catalogue_item"] = item
        ghd_memory.update_data(session_id, seed)

        extracted = bus.send(
            from_agent="GHD_AGENT",
            to_agent=extractor_agent.name,
            intent="extract",
            payload={"text": user_input, "schema": _schema_for_extractor()},
        ) or {}
        # Don't let the extractor's catalogue guess override the keyword classifier
        # (the keyword classifier is more accurate for this domain)
        extracted.pop("catalogue", None)
        extracted.pop("catalogue_item", None)
        ghd_memory.update_data(session_id, extracted)

    data = dict(ghd_memory.get_session(session_id).get("data", {}))
    data.setdefault("request_type", "ticket")

    cat_key = data.get("catalogue")
    item_key = data.get("catalogue_item")

    # Catalogue / item not yet known -> ask
    if not cat_key or not item_key:
        return {
            "status": "form",
            "message": "Which service is this about?",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "catalogues": list_catalogues(),
            "field_options": all_field_options(),
            "missing": ["catalogue", "catalogue_item"],
            "trace": bus.trace_dicts(),
        }

    # Bad catalogue/item -> ask again
    item = get_catalogue_item(cat_key, item_key)
    if not item:
        data["catalogue"] = ""
        data["catalogue_item"] = ""
        ghd_memory.update_data(session_id, data)
        return {
            "status": "form",
            "message": "That service wasn't recognised, please pick again",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "catalogues": list_catalogues(),
            "field_options": all_field_options(),
            "missing": ["catalogue", "catalogue_item"],
            "trace": bus.trace_dicts(),
        }

    required = required_fields_for(cat_key, item_key)
    missing = [f for f in required if not data.get(f)]

    if missing:
        return {
            "status": "form",
            "message": "A few details to register your ticket",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "catalogues": list_catalogues(),
            "field_options": all_field_options(),
            "missing": missing,
            "active_fields": required,
            "trace": bus.trace_dicts(),
        }

    # Pre-DB validate
    vr = bus.send(
        from_agent="GHD_AGENT",
        to_agent=smart_validator.name,
        intent="validate",
        payload={"domain": "ghd", "data": data, "context": {}},
    ) or {"ok": True}

    if not vr.get("ok"):
        return {
            "status": "form",
            "message": "Almost there - a few fields need correction",
            "form": base_form(),
            "prefilled_data": {**base_form(), **data},
            "catalogues": list_catalogues(),
            "field_options": all_field_options(),
            "missing": [v["field"] for v in vr.get("violations", [])],
            "violations": vr.get("violations", []),
            "active_fields": required,
            "trace": bus.trace_dicts(),
        }

    ghd_memory.clear(session_id)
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
