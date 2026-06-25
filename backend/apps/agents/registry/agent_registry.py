from apps.agents.leave.leave_service import process_leave_chat
from apps.agents.timesheet.timesheet_service import process_timesheet_chat
from apps.agents.ghd.ghd_service import process_ghd_chat
from apps.agents.documents.documents_service import process_documents_chat
from apps.agents.location_access.location_service import process_location_chat


AGENT_REGISTRY = {
    "LEAVE_AGENT":     process_leave_chat,
    "TIMESHEET_AGENT": process_timesheet_chat,
    "GHD_AGENT":       process_ghd_chat,
    "DOCUMENTS_AGENT": process_documents_chat,
    "LOCATION_AGENT":  process_location_chat,
}


def get_agent_handler(agent_key: str):
    return AGENT_REGISTRY.get(agent_key)
