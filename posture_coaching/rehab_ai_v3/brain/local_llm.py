import random
import time

class LocalLLM:
    """
    Tiny rule/template-based responder to keep replies short and natural.
    Extend this with more templates if needed.
    """

    def __init__(self):
        # small persona snippets
        self.encouragements = [
            "Nice work, keep going.",
            "Great job — stay steady.",
            "Well done, you're doing great."
        ]
        self.cheers = [
            "Awesome!",
            "Nice rep!",
            "Keep it up!"
        ]

    def ask(self, prompt: str) -> str:
        p = (prompt or "").lower()
        # start/stop/how/reps handling
        if "greet" in p or "how are" in p or "how do you feel" in p:
            return "Hi — how are you feeling today?"
        if "patient started" in p or "begin" in p or "start" in p:
            return "Alright, let's begin. Start with controlled movements."
        if "stop" in p or "session stopped" in p:
            return "Okay, stopping now. Take a breather."
        if "reps" in p or "how many" in p:
            # caller might have included a number in prompt; try to echo it
            words = p.split()
            for w in words:
                if w.isdigit():
                    return f"You have completed {w} reps. Great!"
            return random.choice(self.encouragements)
        if "cheer" in p or "short energetic" in p:
            return random.choice(self.cheers)
        if "congratulate" in p or "finished" in p:
            return "Fantastic job finishing today — that's real progress."
        if "declined" in p or "don't want" in p or "not now" in p:
            return "That's okay — we can try later when you're ready."
        # fallback short replies
        fallback = [
            "Okay, noted.",
            "Got it — thank you.",
            "Thanks, let's continue when you're ready."
        ]
        return random.choice(fallback)
