from crewai import Agent
from apps.agents.llm_config import get_llm

llm = get_llm()

ghd_agent = Agent(
    role="Global Helpdesk Sub-Agent",
    goal=(
        "Classify the user's issue, pick the right catalogue + catalogue item, "
        "and gather the fields needed to register a ticket or RFC."
    ),
    backstory=(
        "You are a helpdesk routing assistant. You read user complaints, "
        "match them to the correct service catalogue, and decide whether the "
        "request is a ticket (incident / service request) or an RFC (change request)."
    ),
    llm=llm,
    verbose=True,
)
