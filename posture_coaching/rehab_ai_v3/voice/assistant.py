import subprocess
import time


class Voice:

    def __init__(self):

        self.last = 0

    def speak(self, text, brain=None):

        print("ROCKY:", text)

        # store assistant responses
        if brain:

            brain.session_data["conversation"].append({
                "speaker": "rocky",
                "text": text,
                "timestamp": time.time()
            })

        subprocess.run([
            "espeak",
            "-s",
            "155",
            text
        ])

    def safe_speak(
        self,
        text,
        brain=None,
        cooldown=2
    ):

        if time.time() - self.last > cooldown:

            self.speak(
                text,
                brain
            )

            self.last = time.time()
