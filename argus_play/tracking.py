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
    aspect: float = 1.
    confidence: float = 1.
    elbow_relative: tuple | None = None
    depth_relative: float | None = None
    left: bool | None = None
    alternate: "PlayerPose | None" = None

    @property
    def relative(self):
        return (self.wrist_x-self.x)*self.aspect,self.wrist_y-self.y

def select_hand(pose, left):
    """Pick the requested limb without restarting the pose model."""
    if pose.left is None or pose.left==left:return pose
    if pose.alternate is not None and pose.alternate.left==left:return pose.alternate
    return None

class CameraTracker:
    def __init__(self,index=0,split=False,left=False,foot=False,quality="balanced"):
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
                self.models.append(mp.solutions.pose.Pose(model_complexity=0 if quality=="fast" or (split and quality!="detail") else 1,min_detection_confidence=.60,min_tracking_confidence=.55))
        except Exception:
            self.close()
            raise
        width,height={"fast":(480,360),"balanced":(640,480),"detail":(960,720)}.get(quality,(640,480))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT,height)
        self.cap.set(cv2.CAP_PROP_FPS,30)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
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
        self.last_capture=time.monotonic()
        frame=self.cv2.flip(frame,1)
        width=frame.shape[1]
        poses=[]
        for slot,model in enumerate(self.models):
            start=slot*width//len(self.models)
            end=(slot+1)*width//len(self.models)
            crop=frame[:,start:end].copy()
            aspect=crop.shape[1]/max(1,crop.shape[0])
            # Infer on unmirrored pixels, then map coordinates to the mirrored preview.
            model_image=self.cv2.flip(crop,1)
            rgb=self.cv2.cvtColor(model_image,self.cv2.COLOR_BGR2RGB)
            result=model.process(rgb)
            if not result.pose_landmarks:
                continue
            lm=result.pose_landmarks.landmark
            scale=max(.12,abs(lm[11].x-lm[12].x)*aspect,abs(lm[23].y-lm[11].y))
            def limb(left):
                side=11 if left else 12
                shoulder=lm[(25 if left else 26) if self.foot else side]
                wrist=lm[(27 if left else 28) if self.foot else (15 if left else 16)]
                confidence=min(shoulder.visibility,wrist.visibility)
                if confidence<.6:return None
                joint=lm[(23 if left else 24) if self.foot else (13 if left else 14)]
                elbow=((shoulder.x-joint.x)*aspect,joint.y-shoulder.y) if joint.visibility>=.5 else None
                return PlayerPose(1-shoulder.x,shoulder.y,1-wrist.x,wrist.y,True,scale,slot,aspect,confidence,elbow,(getattr(wrist,"z",0.)-getattr(shoulder,"z",0.))*aspect,left)
            primary=limb(self.left);other=limb(not self.left)
            if primary:
                primary.alternate=other
                poses.append(primary)
            elif other:poses.append(other)
            self.mp.solutions.drawing_utils.draw_landmarks(model_image,result.pose_landmarks,self.mp.solutions.pose.POSE_CONNECTIONS)
            frame[:,start:end]=self.cv2.flip(model_image,1)
        self.last_frame=frame
        if poses:
            self.last_seen=time.monotonic()
        return poses

    def close(self):
        for model in self.models:
            model.close()
        self.cap.release()
