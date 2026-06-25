"""
Local LLM config (Ollama).

Make sure you have Ollama installed and the model pulled, e.g.:
    ollama pull llama3.1
    ollama serve
"""

import os
from crewai import LLM

# Read from env if set, otherwise use sensible defaults for a local box
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")


def get_llm():
    """
    Return a CrewAI LLM wired to local Ollama.
    CrewAI uses LiteLLM under the hood, so the ollama/<model> prefix
    tells LiteLLM to talk to Ollama at base_url.
    """
    return LLM(
        model=f"ollama/{OLLAMA_MODEL}",
        base_url=OLLAMA_BASE_URL,
        api_key="ollama",   # any non-empty string works for local
        temperature=0.3,
    )
