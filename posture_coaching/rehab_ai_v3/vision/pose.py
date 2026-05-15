import cv2
import mediapipe as mp
import time

from picamera2 import Picamera2


class PoseCamera:

    def __init__(self):

        print("Initializing camera...")

        self.picam2 = Picamera2()

        config = self.picam2.create_preview_configuration(
            main={
                "size": (640, 480),
                "format": "RGB888"
            }
        )

        self.picam2.configure(config)

        self.picam2.start()

        time.sleep(2)

        self.pose_module = mp.solutions.pose

        self.pose = self.pose_module.Pose(
            static_image_mode=False,
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.drawer = mp.solutions.drawing_utils

        self.styles = mp.solutions.drawing_styles

    def get_frame(self):

        return self.picam2.capture_array()

    def process(self, frame, brain):

        frame_bgr = cv2.cvtColor(
            frame,
            cv2.COLOR_RGB2BGR
        )

        rgb = cv2.cvtColor(
            frame_bgr,
            cv2.COLOR_BGR2RGB
        )

        results = self.pose.process(rgb)

        status = "NO PERSON"
        color = (0, 0, 255)

        if results.pose_landmarks:

            self.drawer.draw_landmarks(
                frame_bgr,
                results.pose_landmarks,
                mp.solutions.pose.POSE_CONNECTIONS,
                landmark_drawing_spec=self.styles.get_default_pose_landmarks_style()
            )

            lm = results.pose_landmarks.landmark

            left_shoulder = lm[11]
            right_shoulder = lm[12]

            left_hip = lm[23]
            right_hip = lm[24]

            nose = lm[0]

            shoulder_delta = abs(
                left_shoulder.y - right_shoulder.y
            )

            hip_delta = abs(
                left_hip.y - right_hip.y
            )

            torso_mid_x = (
                (
                    left_shoulder.x +
                    right_shoulder.x
                ) / 2 +

                (
                    left_hip.x +
                    right_hip.x
                ) / 2

            ) / 2

            nose_offset = abs(
                nose.x - torso_mid_x
            )

            # =========================
            # POSTURE RULES
            # =========================

            if shoulder_delta > 0.04:

                status = "SHOULDERS UNEVEN"
                color = (0, 0, 255)

                brain.posture_feedback(
                    "Keep your shoulders level."
                )

            elif hip_delta > 0.05:

                status = "BAD SITTING POSITION"
                color = (0, 165, 255)

                brain.posture_feedback(
                    "Adjust your sitting position."
                )

            elif nose_offset > 0.08:

                status = "LOOK FORWARD"
                color = (0, 165, 255)

                brain.posture_feedback(
                    "Sit straight and look forward."
                )

            else:

                status = "GOOD POSTURE"
                color = (0, 255, 0)

                brain.posture_feedback(
                    "Good posture."
                )

        # =========================
        # UI
        # =========================

        cv2.putText(
            frame_bgr,
            f"STATE: {brain.stage}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame_bgr,
            "ROCKY POSTURE COACH",
            (10, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 0),
            2
        )

        cv2.putText(
            frame_bgr,
            status,
            (350, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        return frame_bgr

    def stop(self):

        try:
            self.picam2.stop()

        except Exception:
            pass
