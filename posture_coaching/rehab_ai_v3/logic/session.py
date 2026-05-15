class Session:
    def __init__(self):
        self.reps = 0
        self.arm_stage = None

    def update_rep(self, angle):
        if angle > 160:
            self.arm_stage = "down"

        if angle < 70 and self.arm_stage == "down":
            self.arm_stage = "up"
            self.reps += 1
            return True

        return False
