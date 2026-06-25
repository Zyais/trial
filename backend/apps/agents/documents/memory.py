# memory.py - mirrors apps/agents/leave/memory.py

class DocumentsSessionMemory:
    def __init__(self):
        self.sessions = {}

    def get_session(self, session_id):
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "doc_type": None,
                "year": None,
                "month": None,
                "data": {},
            }
        return self.sessions[session_id]

    def update(self, session_id, key, value):
        session = self.get_session(session_id)
        session[key] = value

    def update_data(self, session_id, new_data):
        session = self.get_session(session_id)
        session["data"].update(new_data)

    def clear(self, session_id):
        if session_id in self.sessions:
            del self.sessions[session_id]


documents_memory = DocumentsSessionMemory()
