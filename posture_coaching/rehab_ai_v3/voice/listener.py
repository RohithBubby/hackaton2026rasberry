import queue
import sounddevice as sd
import json
import os

from vosk import Model, KaldiRecognizer


class VoiceListener:

    def __init__(self, brain):

        self.brain = brain

        self.q = queue.Queue()

        model_path = os.path.expanduser("~/vosk-model")

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Vosk model not found at {model_path}"
            )

        self.model = Model(model_path)

        self.rec = KaldiRecognizer(
            self.model,
            16000
        )

    def callback(self, indata, frames, time, status):

        if status:
            print(status)

        self.q.put(bytes(indata))

    def start(self):

        with sd.RawInputStream(
            samplerate=16000,
            blocksize=8000,
            dtype="int16",
            channels=1,
            callback=self.callback
        ):

            print("ROCKY LISTENING...")

            while True:

                data = self.q.get()

                if self.rec.AcceptWaveform(data):

                    result = json.loads(
                        self.rec.Result()
                    )

                    text = result.get("text", "")

                    if text:

                        print("USER:", text)

                        self.brain.handle_command(text)
