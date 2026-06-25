from crewai import Agent
from apps.agents.llm_config import get_llm

llm = get_llm()

supervisor_agent = Agent(
    role="Supervisor Agent",
    goal="Route user requests to the correct agent",
    backstory="You decide which system should handle the request",
    llm=llm,
    verbose=True
)