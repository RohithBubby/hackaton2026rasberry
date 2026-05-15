class State:
    IDLE = "idle"
    MOOD = "mood"
    DECISION = "decision"
    POSTURE = "posture"

    def __init__(self):
        self.current = self.IDLE

    def set(self, new_state):
        print(f"[STATE] {self.current} -> {new_state}")
        self.current = new_state

    def get(self):
        return self.current
