import threading
import time
import cv2
import numpy as np

from voice.listener import VoiceListener
from voice.assistant import Voice

from brain.controller import Brain
from brain.state import State

from vision.pose import PoseCamera


voice = Voice()

state = State()

brain = Brain(
    voice,
    state
)

listener = VoiceListener(brain)

threading.Thread(
    target=listener.start,
    daemon=True
).start()

cam = None

print("[ROCKY] Ready. Waiting for wake word...")

try:

    while True:

        current_state = state.get()

        # =========================
        # POSTURE MODE
        # =========================

        if (
            current_state == State.POSTURE
            and brain.stage == "posture"
        ):

            if cam is None:
                cam = PoseCamera()

            frame = cam.get_frame()

            processed = cam.process(
                frame,
                brain
            )

            cv2.imshow(
                "ROCKY",
                processed
            )

            cv2.waitKey(1)

        # =========================
        # IDLE SCREEN
        # =========================

        else:

            if cam is not None:

                cam.stop()

                cam = None

            blank = np.zeros(
                (480, 640, 3),
                dtype=np.uint8
            )

            cv2.putText(
                blank,
                "ROCKY IDLE",
                (220, 200),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                2
            )

            cv2.putText(
                blank,
                "Say: HEY ROCKY",
                (170, 260),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "ROCKY",
                blank
            )

            cv2.waitKey(1)

        time.sleep(0.03)

except KeyboardInterrupt:

    print("Stopping Rocky...")

finally:

    if cam is not None:
        cam.stop()

    cv2.destroyAllWindows()
