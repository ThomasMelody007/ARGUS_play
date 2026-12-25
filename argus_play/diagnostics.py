"""Per-slot tracking diagnostics. No frame or identifying data is persisted."""
from dataclasses import dataclass

@dataclass(frozen=True)
class TrackingStatus:
    label:str
    good:bool
    color:tuple

GOOD=(96,225,159)
WARN=(245,190,91)
BAD=(248,116,121)

def tracking_status(pose, fps, age, foot=False):
    if age>.45:return TrackingStatus("Camera delayed",False,BAD)
    if pose is None:return TrackingStatus("Move into camera view",False,BAD)
    if pose.confidence<.72:return TrackingStatus("Keep active limb visible",False,WARN)
    if pose.scale<.15:return TrackingStatus("Move a little closer",False,WARN)
    if pose.scale>.60:return TrackingStatus("Step back slightly",False,WARN)
    # In mirrored local crop coordinates, a clipped limb is likely to disappear.
    if not .025<pose.wrist_x<.975 or not .025<pose.wrist_y<.975:
        return TrackingStatus("Keep "+("foot" if foot else "hand")+" inside frame",False,WARN)
    if 0<fps<12:return TrackingStatus("Low FPS: try Fast camera",False,WARN)
    return TrackingStatus("Tracking ready",True,GOOD)
