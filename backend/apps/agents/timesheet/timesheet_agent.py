from crewai import Agent
from apps.agents.llm_config import get_llm

llm = get_llm()

timesheet_agent = Agent(
    role="Timesheet Sub-Agent",
    goal=(
        "Collect hours, task selections and target dates so the user's "
        "timesheet for the allowed fill window can be submitted."
    ),
    backstory=(
        "You are an attendance assistant. You know the company's fill rules: "
        "today only, plus Friday if today is Thursday, plus the rest of the "
        "current week if today is Tuesday+ in the last week of the month."
    ),
    llm=llm,
    verbose=True,
)
