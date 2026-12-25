"""Timestamped motion recognition with hysteresis, adaptive smoothing and rearming."""
from dataclasses import dataclass,field
from math import hypot,isfinite
from argus_play.arena import clamp
from argus_play.smoothing import PoseFilter

@dataclass
class Motion:
    neutral: float = 0.
    neutral_scale: float | None = None
    armed: bool = False
    last: tuple | None = None
    last_time: float = 0.
    fired_at: float = -100.
    peak: float = 0.
    armed_since: float | None = None
    samples: int = 0
    aim: float = .5
    sensitivity: float = 1.
    filter: PoseFilter = field(default_factory=PoseFilter)
    tracking_since: float | None = None

    def reset(self):
        self.armed=False
        self.last=None
        self.peak=0.
        self.armed_since=None
        self.samples=0
        self.tracking_since=None
        self.filter.reset()

    def lost(self, now):
        # Brief occlusions keep the last displayed aim but never complete a gesture.
        self.armed=False
        self.armed_since=None
        self.samples=0
        self.peak=0.
        if self.last is not None and now-self.last_time>.25:
            self.reset()

    def update(self, x, y, now, kind, scale=1.):
        if not all(isfinite(v) for v in (x,y,now,scale)):
            self.lost(now)
            return self.aim,None
        if self.last is not None and now-self.last_time>.35:
            self.reset()
        result=self.filter.update(x,y,max(.12,scale),now)
        if result is None:
            self.lost(now)
            return self.aim,None
        fx,fy,speed,body_scale=result
        x=fx/body_scale-self.neutral/(self.neutral_scale or body_scale)
        y=fy/body_scale
        self.aim=clamp(.5+x*.6)
        if self.tracking_since is None:
            self.tracking_since=now
        self.last=(x,y)
        self.last_time=now
        if now-self.fired_at<.85 or now-self.tracking_since<.08:
            return self.aim,None
        threshold=1/max(.65,min(1.5,self.sensitivity))
        if kind in ("lane","goal"):
            charge=y>.28*threshold
            release=y<.02
        elif kind=="hoop":
            charge=y>.15*threshold
            release=y<-.3*threshold
        elif kind in ("court","green","target"):
            charge=abs(x)>.32*threshold
            release=abs(x)<.18*threshold
        else:
            charge=y>.06*threshold and abs(x)<.45
            release=y<-.14*threshold or abs(x)>.45*threshold
        if charge:
            if self.armed_since is None:
                self.armed_since=now
                self.samples=0
            self.samples+=1
            self.peak=max(self.peak,hypot(x,y),speed*.12)
            self.armed=self.samples>=2 and now-self.armed_since>=.035
        elif not self.armed:
            self.samples=0
            self.armed_since=None
            self.peak=0.
        if self.armed and self.armed_since is not None and now-self.armed_since>2.5:
            self.reset()
            return self.aim,None
        if self.armed and release and speed>.35:
            power=clamp(max(self.peak*.8,speed*.18),.1,1.)
            self.fired_at=now
            self.reset()
            return self.aim,power
        return self.aim,None
