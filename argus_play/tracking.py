"""Camera capture and player identity. No camera frames are stored or transmitted."""
from dataclasses import dataclass
import time

@dataclass
class PlayerPose:
    x: float
    y: float
    wrist_x: float
    wrist_y: float
    visible: bool = True

class CameraTracker:
    def __init__(self, index=0):
        import cv2
        import mediapipe as mp
        self.cv2 = cv2
        self.cap = cv2.VideoCapture(index)
        if not self.cap.isOpened():
            raise RuntimeError("Camera unavailable. Check Windows camera permissions and whether another app is using it.")
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.pose = mp.solutions.pose.Pose(model_complexity=0, min_detection_confidence=.55, min_tracking_confidence=.5)
        self.last_frame = None
        self.last_seen = 0.0

    def read(self):
        ok, frame = self.cap.read()
        if not ok:
            return []
        self.last_frame = self.cv2.flip(frame, 1)
        rgb = self.cv2.cvtColor(self.last_frame, self.cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        result = self.pose.process(rgb)
        if not result.pose_landmarks:
            return []
        lm = result.pose_landmarks.landmark
        # MediaPipe Pose estimates one person. Two-player camera mode therefore uses turns.
        shoulder = lm[12]
        wrist = lm[16]
        if shoulder.visibility < .5 or wrist.visibility < .5:
            return []
        self.last_seen = time.monotonic()
        return [PlayerPose(shoulder.x, shoulder.y, wrist.x, wrist.y)]

    def close(self):
        self.pose.close()
        self.cap.release()
