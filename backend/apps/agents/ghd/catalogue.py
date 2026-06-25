"""
GHD service catalogue.

Field-set rules (READ BEFORE EDITING):

  - Every item declares its OWN field list. The agent only asks for the fields
    that item declares. Asset id is NOT a global field — only hardware/laptop/
    network items ask for it.

  - 'description' is implicit for every item and is appended by
    `required_fields_for()` in ghd_service.py. DON'T list it here.

  - Type: 'ticket' = incident/service request, 'rfc' = change request.
"""

CATALOGUES = {
    "internal_it": {
        "name": "Internal IT Services",
        "items": {
            "email_services": {
                "name": "Email Services",
                "type": "ticket",
                "fields": ["mail_box", "issue_request_details", "preferred_time"],
                "mail_box_options": ["On Prem - Outlook", "O365", "Webmail"],
                "preferred_time_options": ["8 AM to 2 PM", "2 PM to 8 PM"],
            },
            "vpn_access": {
                "name": "VPN / Network Access",
                "type": "ticket",
                "fields": ["asset_id"],
            },
            "laptop_issue": {
                "name": "Laptop / Hardware Issue",
                "type": "ticket",
                "fields": ["asset_id"],
            },
            "access_rights": {
                "name": "Access Rights",
                "type": "ticket",
                "fields": [],
            },
            "backup_restore": {
                "name": "Backup / Restore",
                "type": "ticket",
                "fields": [],
            },
            "office_365": {
                "name": "Office 365",
                "type": "ticket",
                "fields": [],
            },
            "video_conferencing": {
                "name": "Video Conferencing / AV",
                "type": "ticket",
                "fields": [],
            },
        },
    },

    "ultimatix_services": {
        "name": "Ultimatix Services",
        "items": {
            "2office": {
                "name": "2Office",
                "type": "ticket",
                "fields": ["request_related_to"],
                "request_related_to_options": [
                    "Login Issue", "Access Request", "Performance", "Other",
                ],
            },
            "anz_payroll": {
                "name": "ANZ Payroll",
                "type": "ticket",
                "fields": [],
            },
            "apac_payroll": {
                "name": "APAC Payroll",
                "type": "ticket",
                "fields": [],
            },
            "insights": {
                "name": "Insights / iGlance",
                "type": "ticket",
                "fields": [],
            },
            "admintrack": {
                "name": "AdminTrack",
                "type": "ticket",
                "fields": [],
            },
        },
    },

    "hr_services": {
        "name": "HR Services",
        "items": {
            "leave_query": {
                "name": "Leave / Attendance Query",
                "type": "ticket",
                "fields": [],
            },
            "payroll_query": {
                "name": "Payroll Query",
                "type": "ticket",
                "fields": [],
            },
        },
    },

    "payroll_services": {
        "name": "Payroll Services",
        "items": {
            "salary_issue": {"name": "Salary Issue", "type": "ticket", "fields": []},
            "payslip_request": {"name": "Payslip Request", "type": "ticket", "fields": []},
            "tax_query": {"name": "Tax Query", "type": "ticket", "fields": []},
            "reimbursement_issue": {"name": "Reimbursement Issue", "type": "ticket", "fields": []},
            "food_card": {"name": "Food Card", "type": "ticket", "fields": []},
        },
    },

    "change_management": {
        "name": "Change Management Services",
        "items": {
            "ghd_application": {
                "name": "GHD Application Change",
                "type": "rfc",
                "fields": ["change_summary", "business_justification", "rollback_plan"],
            },
            "server_change": {
                "name": "Server Change",
                "type": "rfc",
                "fields": ["change_summary", "business_justification", "rollback_plan"],
            },
            "soe_services": {
                "name": "SOE Services Change",
                "type": "rfc",
                "fields": ["change_summary", "business_justification", "rollback_plan"],
            },
        },
    },

    "corporate_datacenter": {
        "name": "Corporate Datacenter",
        "items": {
            "server_issue": {"name": "Server Issue", "type": "ticket", "fields": []},
            "storage_issue": {"name": "Storage Issue", "type": "ticket", "fields": []},
            "network_downtime": {"name": "Network Downtime", "type": "ticket", "fields": []},
            "data_backup_failure": {"name": "Data Backup Failure", "type": "ticket", "fields": []},
        },
    },
}


def list_catalogues():
    return [
        {
            "key": k,
            "name": v["name"],
            "items": [
                {
                    "key": ik,
                    "name": iv["name"],
                    "type": iv["type"],
                    "fields": iv.get("fields", []),
                }
                for ik, iv in v["items"].items()
            ],
        }
        for k, v in CATALOGUES.items()
    ]


def get_catalogue_item(catalogue_key: str, item_key: str):
    cat = CATALOGUES.get(catalogue_key)
    if not cat:
        return None
    return cat["items"].get(item_key)


def all_field_options():
    """
    Return a flat { 'mail_box': [...], 'preferred_time': [...], ... } map so the
    frontend can render the right dropdown without re-traversing the tree.
    """
    opts = {}
    for cat in CATALOGUES.values():
        for item in cat["items"].values():
            for k, v in item.items():
                if k.endswith("_options"):
                    opts[k.replace("_options", "")] = v
    return opts
