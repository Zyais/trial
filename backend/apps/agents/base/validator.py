from crewai import Agent
from apps.agents.llm_config import get_llm

llm = get_llm()

validator_agent = Agent(
    role="Validator Agent",
    goal="Verify if the sub-agent output is correct and completed",
    backstory=(
        "You validate whether the requested task was successfully completed "
        "and correctly processed."
    ),
    llm=llm,
    verbose=True
)