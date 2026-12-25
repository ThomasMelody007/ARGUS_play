"""Adaptive low-pass motion filter: quiet when still, responsive during swings."""
from dataclasses import dataclass
from math import exp, hypot, isfinite

@dataclass
class PoseFilter:
    point: tuple | None = None
    raw: tuple | None = None
    stamp: float | None = None
    velocity: float = 0.
    scale: float | None = None
    responsiveness: float = 1.

    def reset(self):
        self.point=self.raw=self.stamp=self.scale=None
        self.velocity=0.

    def update(self,x,y,scale,stamp):
        if not all(isfinite(v) for v in (x,y,scale,stamp)) or scale<=0:
            return None
        if self.stamp is not None and stamp<=self.stamp:
            return None
        if self.stamp is None or stamp-self.stamp>.35:
            self.reset()
            self.point=self.raw=(x,y)
            self.scale=scale
            self.stamp=stamp
            return x,y,0.,scale
        dt=stamp-self.stamp
        # Slow changes to the estimated shoulder/torso size must not create swings.
        self.scale+=(scale-self.scale)*(1-exp(-dt*4))
        old=self.raw
        speed=hypot(x-old[0],y-old[1])/max(.15,self.scale)/dt
        # One isolated landmark teleport is rejected rather than treated as a throw.
        if speed>18:
            return None
        self.velocity+=(min(speed,8)-self.velocity)*(1-exp(-dt*12))
        cutoff=(3+min(15,self.velocity*3))*self.responsiveness
        alpha=1-exp(-dt*cutoff)
        px,py=self.point
        self.point=(px+alpha*(x-px),py+alpha*(y-py))
        self.raw=(x,y)
        self.stamp=stamp
        return *self.point,self.velocity,self.scale
