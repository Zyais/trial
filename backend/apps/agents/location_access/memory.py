"""Per-session memory for the Location Access agent."""

from typing import Dict, Any


class _LocationMemory:
    def __init__(self):
        self._store: Dict[str, Dict[str, Any]] = {}

    def get_session(self, session_id: str) -> Dict[str, Any]:
        return self._store.setdefault(session_id, {})

    def update(self, session_id: str, key: str, value: Any):
        self.get_session(session_id)[key] = value

    def clear(self, session_id: str):
        self._store[session_id] = {}


location_memory = _LocationMemory()
