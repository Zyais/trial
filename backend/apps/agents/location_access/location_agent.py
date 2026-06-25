from crewai import Agent
from apps.agents.llm_config import get_llm

llm = get_llm()

location_agent = Agent(
    role="Location Access Assistant",
    goal=(
        "Process TCS office premise access requests. Collect access type "
        "(permanent or temporary), country, location, dates and reason. "
        "Validate the inputs before submission."
    ),
    backstory=(
        "You are the RIGHTS sub-agent. You guide employees through requesting "
        "permanent or temporary access to a TCS office location, asking for "
        "country, location, dates, and reason."
    ),
    llm=llm,
    verbose=True,
)
