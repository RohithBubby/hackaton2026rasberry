import time

from brain.state import State
from utils.api_client import send_session


class Brain:

    def __init__(self, voice, state):

        self.voice = voice
        self.state = state

        self.stage = "idle"

        self.session_start = None

        self.last_feedback = 0

        self.wake_keywords = [
            "hey rocky",
            "rocky"
        ]

        # session storage
        self.session_data = {
            "conversation": [],
            "posture_events": [],
            "warnings": 0,
            "good_posture": 0,
            "mood": "unknown"
        }

    def handle_command(self, cmd):

        cmd = (cmd or "").lower().strip()

        if not cmd:
            return

        print(f"[CMD] stage={self.stage} cmd={cmd}")

        # store user speech
        self.session_data["conversation"].append({
            "speaker": "user",
            "text": cmd,
            "timestamp": time.time()
        })

        # =========================
        # IDLE
        # =========================

        if self.stage == "idle":

            if any(k in cmd for k in self.wake_keywords):

                # reset session
                self.session_data = {
                    "conversation": [],
                    "posture_events": [],
                    "warnings": 0,
                    "good_posture": 0,
                    "mood": "unknown"
                }

                self.stage = "mood"

                self.state.set(State.MOOD)

                self.voice.safe_speak(
                    "Hi there. How are you feeling today?",
                    brain=self
                )

            return

        # =========================
        # MOOD
        # =========================

        if self.stage == "mood":

            self.session_data["mood"] = cmd

            self.stage = "decision"

            self.state.set(State.DECISION)

            self.voice.safe_speak(
                "Would you like to start the posture coaching session?",
                brain=self
            )

            return

        # =========================
        # DECISION
        # =========================

        if self.stage == "decision":

            if any(w in cmd for w in [
                "yes",
                "yeah",
                "start",
                "ready",
                "ok",
                "okay"
            ]):

                self.stage = "posture"

                self.state.set(State.POSTURE)

                self.session_start = time.time()

                self.voice.safe_speak(
                    "Session started. Keep your back straight and look forward.",
                    brain=self
                )

            elif any(w in cmd for w in [
                "no",
                "later",
                "skip"
            ]):

                self.stage = "idle"

                self.state.set(State.IDLE)

                self.voice.safe_speak(
                    "No problem. I will be here when you are ready.",
                    brain=self
                )

            return

        # =========================
        # POSTURE
        # =========================

        if self.stage == "posture":

            if "stop" in cmd:

                self._end_session()

            return

    def posture_feedback(self, message):

        now = time.time()

        if now - self.last_feedback < 5:
            return

        self.last_feedback = now

        # store posture events
        self.session_data["posture_events"].append({
            "message": message,
            "timestamp": time.time()
        })

        if "good posture" in message.lower():

            self.session_data["good_posture"] += 1

        else:

            self.session_data["warnings"] += 1

        self.voice.safe_speak(
            message,
            brain=self
        )

    def _end_session(self):

        duration = 0

        if self.session_start:

            duration = int(
                time.time() - self.session_start
            )

        payload = {

            "device_id": "rocky-pi-01",

            "start_time": self.session_start,

            "end_time": time.time(),

            "duration": duration,

            "mood":
                self.session_data["mood"],

            "warnings":
                self.session_data["warnings"],

            "good_posture_count":
                self.session_data["good_posture"],

            "conversation":
                self.session_data["conversation"],

            "posture_events":
                self.session_data["posture_events"]
        }

        print("SENDING SESSION DATA")

        send_session(payload)

        self.stage = "idle"

        self.state.set(State.IDLE)

        self.voice.safe_speak(
            f"Session ended. Total session time was {duration} seconds.",
            brain=self
        )
