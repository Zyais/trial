"""
Top-level CrewAI orchestration.

Architecture:
    Super-Agent (supervisor)
        |
        v
    Sub-Agent (leave | timesheet | ghd | documents)
        |
        +--- talks to ExtractorAgent (LLM-backed field extraction)
        +--- talks to SmartValidator (pre + post-DB rule enforcement)
        |
    A shared AgentBus inside the sub-agent records the inter-agent calls
    so the frontend can render a 'who talked to who' trace. This is what
    makes the agents feel alive rather than chatbot-like.
"""

from crewai import Task, Crew, Process

from apps.agents.base.supervisor import supervisor_agent
from apps.agents.registry.agent_registry import get_agent_handler


# Cheap keyword fallback for when the LLM picks something weird
KEYWORD_ROUTES = [
    ("LEAVE_AGENT",     ["leave", "sick leave", "casual leave", "earned leave", "lwp", "adoption", "advance earned"]),
    ("TIMESHEET_AGENT", ["timesheet", "log hours", "fill timesheet", "attendance", "log my hours"]),
    ("GHD_AGENT",       ["ticket", "helpdesk", "ghd", "rfc", "change request", "outlook", "vpn", "laptop issue", "2office", "not working", "issue", "assets"]),
    ("LOCATION_AGENT",  ["office access", "premise access", "rights access", "location access",
                         "request access", "permanent access", "temporary access", "visit office",
                         "office premise", "access to office"]),
    ("DOCUMENTS_AGENT", [
        "salary slip", "payslip", "pay slip", "salary", "payroll",
        "insurance", "mediclaim", "premium", "sum insured",
        "medical claim", "medical record", "medical bill", "medical report",
        "hr policy", "hr policies", "holiday policy", "holiday list",
        "leave policy", "list of holidays",
        "show my", "previous month salary", "last month salary",
        "show document", "my documents",
        "organization announcement", "org announcement", "hierarchy change",
        "policy update", "global document",
    ]),
]


def keyword_route(text: str):
    lower = (text or "").lower()
    for agent_key, words in KEYWORD_ROUTES:
        for w in words:
            if w in lower:
                return agent_key
    return None


def llm_route(user_input: str) -> str:
    routing_task = Task(
        description=f"""
You are a routing system.

User query:
"{user_input}"

Available agents:
- LEAVE_AGENT      - leave applications (casual / sick / earned / advance earned / adoption / LWP)
- TIMESHEET_AGENT  - log attendance hours / fill timesheet
- GHD_AGENT        - raise tickets / RFCs / helpdesk requests
- DOCUMENTS_AGENT  - retrieve & present personal documents (salary slips, insurance, medical records, HR/holiday policies, global org documents)
- LOCATION_AGENT   - request access to TCS office locations (permanent / temporary visit)

Rules:
- Return ONLY the agent key
- No explanation, no punctuation
- Output must be EXACT

Valid outputs:
LEAVE_AGENT
TIMESHEET_AGENT
GHD_AGENT
DOCUMENTS_AGENT
LOCATION_AGENT
UNKNOWN
""",
        agent=supervisor_agent,
        expected_output="LEAVE_AGENT or TIMESHEET_AGENT or GHD_AGENT or DOCUMENTS_AGENT or LOCATION_AGENT or UNKNOWN",
    )
    crew = Crew(
        agents=[supervisor_agent],
        tasks=[routing_task],
        process=Process.sequential,
    )
    result = crew.kickoff()
    raw = str(result).strip().upper().replace("\n", "").replace(".", "")
    if "DOCUMENT" in raw or "SALARY" in raw or "PAYSLIP" in raw or "INSURANCE" in raw:
        return "DOCUMENTS_AGENT"
    if "TIMESHEET" in raw or "ATTENDANCE" in raw:
        return "TIMESHEET_AGENT"
    if "GHD" in raw or "TICKET" in raw or "HELPDESK" in raw or "RFC" in raw:
        return "GHD_AGENT"
    if "LOCATION" in raw or "ACCESS" in raw or "PREMISE" in raw or "OFFICE" in raw:
        return "LOCATION_AGENT"
    if "LEAVE" in raw:
        return "LEAVE_AGENT"
    return "UNKNOWN"


def process_main_agent(session_id: str, user_input: str):
    """
    Decide which sub-agent owns this request, then run it.

    Note on JSON input: if the frontend POSTs the filled form as JSON,
    we skip LLM routing entirely and use the explicit '_agent' marker
    or fall back to keyword routing on the raw payload.
    """

    # When the user resubmits as JSON form, the frontend may include
    # a hint like {"_agent": "LEAVE_AGENT", ...}. Honour it.
    agent_key = None
    try:
        import json
        parsed = json.loads(user_input)
        if isinstance(parsed, dict) and parsed.get("_agent") in (
            "LEAVE_AGENT", "TIMESHEET_AGENT", "GHD_AGENT", "DOCUMENTS_AGENT", "LOCATION_AGENT"
        ):
            agent_key = parsed["_agent"]
    except Exception:
        pass

    # Else, keyword fast-path (saves an LLM call on common phrasing)
    if not agent_key:
        agent_key = keyword_route(user_input)

    # Else, ask the supervisor LLM
    if not agent_key:
        try:
            agent_key = llm_route(user_input)
        except Exception as e:
            print("LLM ROUTING ERROR:", e)
            agent_key = "UNKNOWN"

    print("AGENT SELECTED:", agent_key)

    handler = get_agent_handler(agent_key)
    if not handler:
        return {
            "status": "complete",
            "agent": "UNKNOWN",
            "message": "Sorry, I couldn't understand your request. Try 'apply sick leave', 'fill timesheet 8 hours today', 'raise outlook ticket', or 'show my salary slip'.",
        }

    try:
        sub_result = handler(session_id, user_input)
    except Exception as e:
        print("SUB AGENT ERROR:", e)
        return {
            "status": "complete",
            "agent": agent_key,
            "message": f"Error processing request: {e}",
        }

    # Tag the agent on the response so the frontend knows which page to navigate to
    sub_result["agent"] = agent_key
    return sub_result
