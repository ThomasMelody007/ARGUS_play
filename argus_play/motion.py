"""Camera-neutral movement recognition with calibrated body-relative coordinates."""
from dataclasses import dataclass
from math import hypot
from argus_play.arena import clamp

@dataclass
class Motion:
    neutral: float = .0
    armed: bool = False
    last: tuple | None = None
    last_time: float = 0.
    fired_at: float = -100.
    peak: float = 0.

    def reset(self):
        self.armed=False
        self.last=None
        self.peak=0.

    def update(self, x, y, now, kind, scale=1.):
        x=(x-self.neutral)/max(.2,scale)
        y=y/max(.2,scale)
        aim=clamp(.5+x*.6)
        speed=0.
        if self.last is not None:
            dt=now-self.last_time
            if .001<dt<.4:
                speed=hypot(x-self.last[0],y-self.last[1])/dt
            else:
                self.reset()
        self.last=(x,y)
        self.last_time=now
        if now-self.fired_at < .85:
            return aim,None
        if kind in ("lane","goal"):
            charge=y>.28
            release=y<.02
        elif kind=="hoop":
            charge=y>.15
            release=y<-.3
        elif kind in ("court","green","target"):
            charge=abs(x)>.32
            release=abs(x)<.18
        else:
            charge=y>.06
            release=y<-.14 or abs(x)>.45
        if charge:
            self.armed=True
            self.peak=max(self.peak,hypot(x,y),speed*.12)
        if self.armed and release and speed>.22:
            power=clamp(max(self.peak*.8,speed*.18),.1,1.)
            self.fired_at=now
            self.reset()
            return aim,power
        return aim,None
