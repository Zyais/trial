"""
Inter-agent communication bus.

The original architecture was strictly hierarchical: super -> sub -> view-runs-validator.
The agents never actually talked to each other; the "validator" only ran after the DB
write to label the result VALID/INVALID. That makes them feel like a chatbot, not
collaborating agents.

This module gives every agent the same `AgentBus` handle. A sub-agent can:
  - ask the extractor agent to parse free text into structured fields
  - ask the validator agent to *pre-check* a candidate payload BEFORE the DB write
  - ask the supervisor to re-route if it discovers the user actually wanted
    something else

Each call is recorded in `trace`, which we ship back to the frontend so the
user can see WHY the agent decided what it did — that's the "alive" feel.
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class AgentMessage:
    """One step in the inter-agent conversation log."""
    from_agent: str
    to_agent: str
    intent: str                       # 'extract', 'validate', 'reroute', 'reply'
    payload: Any
    response: Any = None
    started_at: float = field(default_factory=time.time)
    duration_ms: int = 0
    ok: bool = True
    error: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "from": self.from_agent,
            "to": self.to_agent,
            "intent": self.intent,
            "ok": self.ok,
            "error": self.error,
            "duration_ms": self.duration_ms,
        }


class AgentBus:
    """
    Tiny in-memory bus used during ONE user turn. Not shared across requests.
    """

    def __init__(self, session_id: str, original_input: str):
        self.id = str(uuid.uuid4())[:8]
        self.session_id = session_id
        self.original_input = original_input
        self.trace: List[AgentMessage] = []
        self._handlers: Dict[str, Callable[[str, Any], Any]] = {}

    # ---- registration ----------------------------------------------------

    def register(self, agent_name: str, handler: Callable[[str, Any], Any]):
        """Register a handler: (intent: str, payload: Any) -> Any."""
        self._handlers[agent_name] = handler

    # ---- messaging --------------------------------------------------------

    def send(self, from_agent: str, to_agent: str, intent: str, payload: Any) -> Any:
        msg = AgentMessage(
            from_agent=from_agent, to_agent=to_agent,
            intent=intent, payload=payload,
        )
        t0 = time.time()
        try:
            handler = self._handlers.get(to_agent)
            if not handler:
                raise RuntimeError(f"No handler registered for agent {to_agent!r}")
            msg.response = handler(intent, payload)
            msg.ok = True
        except Exception as e:
            msg.ok = False
            msg.error = str(e)
            msg.response = None
        finally:
            msg.duration_ms = int((time.time() - t0) * 1000)
            self.trace.append(msg)
        return msg.response

    # ---- introspection ----------------------------------------------------

    def trace_dicts(self) -> List[Dict[str, Any]]:
        return [m.to_dict() for m in self.trace]

    def summary(self) -> str:
        """One-line human-readable summary of who-talked-to-who."""
        if not self.trace:
            return "(no inter-agent calls)"
        parts = []
        for m in self.trace:
            arrow = "→" if m.ok else "⚠"
            parts.append(f"{m.from_agent} {arrow} {m.to_agent}:{m.intent}")
        return " | ".join(parts)
