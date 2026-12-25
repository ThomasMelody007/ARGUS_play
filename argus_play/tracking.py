"""Local camera capture. Split mode assigns players by fixed left/right camera zones."""
from dataclasses import dataclass
import time

@dataclass
class PlayerPose:
    x: float
    y: float
    wrist_x: float
    wrist_y: float
    visible: bool = True
    scale: float = .25
    slot: int = 0

class CameraTracker:
    def __init__(self,index=0,split=False,left=False,foot=False):
        import cv2
        import mediapipe as mp
        self.cv2=cv2
        self.mp=mp
        self.cap=cv2.VideoCapture(index)
        if not self.cap.isOpened():
            self.cap.release()
            raise RuntimeError("Camera unavailable")
        self.models=[]
        try:
            for _ in range(2 if split else 1):
                self.models.append(mp.solutions.pose.Pose(model_complexity=0,min_detection_confidence=.55,min_tracking_confidence=.5))
        except Exception:
            self.close()
            raise
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
        self.split,self.left,self.foot=split,left,foot
        self.last_frame=None
        self.last_seen=0.
        self.failures=0

    def read(self):
        ok,frame=self.cap.read()
        if not ok:
            self.failures+=1
            if self.failures>30:
                raise RuntimeError("Camera stopped responding")
            return []
        self.failures=0
        frame=self.cv2.flip(frame,1)
        width=frame.shape[1]
        poses=[]
        for slot,model in enumerate(self.models):
            start=slot*width//len(self.models)
            end=(slot+1)*width//len(self.models)
            crop=frame[:,start:end].copy()
            rgb=self.cv2.cvtColor(crop,self.cv2.COLOR_BGR2RGB)
            result=model.process(rgb)
            if not result.pose_landmarks:
                continue
            lm=result.pose_landmarks.landmark
            side=11 if self.left else 12
            shoulder=lm[(25 if self.left else 26) if self.foot else side]
            wrist=lm[27 if self.left else 28] if self.foot else lm[15 if self.left else 16]
            if min(shoulder.visibility,wrist.visibility)<.5:
                continue
            scale=max(.1,abs(lm[11].x-lm[12].x),abs(lm[23].y-lm[11].y))
            poses.append(PlayerPose(shoulder.x,shoulder.y,wrist.x,wrist.y,True,scale,slot))
            self.mp.solutions.drawing_utils.draw_landmarks(crop,result.pose_landmarks,self.mp.solutions.pose.POSE_CONNECTIONS)
            frame[:,start:end]=crop
        self.last_frame=frame
        if poses:
            self.last_seen=time.monotonic()
        return poses

    def close(self):
        for model in self.models:
            model.close()
        self.cap.release()
