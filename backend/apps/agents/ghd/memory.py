class GHDMemory:
    def __init__(self):
        self.sessions = {}

    def get_session(self, session_id):
        if session_id not in self.sessions:
            self.sessions[session_id] = {"data": {}}
        return self.sessions[session_id]

    def update_data(self, session_id, new_data):
        s = self.get_session(session_id)
        s["data"].update(new_data)

    def clear(self, session_id):
        if session_id in self.sessions:
            del self.sessions[session_id]


ghd_memory = GHDMemory()
