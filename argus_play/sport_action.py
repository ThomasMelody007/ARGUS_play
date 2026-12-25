"""Sport-aware temporal motion segmentation, complementary to learned templates.

Coordinates are body-relative and scale normalized, not pixel thresholds.
A motion must start after a quiet setup and follow a sustained trajectory.
"""
from dataclasses import dataclass, field
from math import hypot, isfinite
from collections import deque
from argus_play.arena import clamp, SPORTS

# Main axis, minimum travel (body scales), shortest duration, maximum duration.
PROFILES={
    "bowling":("up",.37,.16,2.4), "golf":("side",.52,.20,2.8),
    "tennis":("side",.39,.13,1.8), "table tennis":("side",.28,.11,1.3),
    "badminton":("arc",.40,.14,1.8), "boxing":("extend",.31,.10,1.3),
    "basketball":("up",.45,.17,2.2), "football":("up",.32,.14,1.8),
    "archery":("side",.34,.20,2.4), "darts":("extend",.23,.10,1.4),
}

def vector(pose,scale=None,depth_weight=1.):
    s=max(.12,pose.scale if scale is None else scale)
    x,y=pose.relative
    z=getattr(pose,"depth_relative",None)
    z=0. if z is None else z
    return (x/s,y/s,z/s*depth_weight)

def norm(v): return hypot(*v)
def subtract(a,b): return tuple(x-y for x,y in zip(a,b))

@dataclass
class SportAction:
    phase: str="Find a steady stance"
    confidence: float=0.
    progress: float=0.
    points: deque=field(default_factory=lambda:deque(maxlen=120))
    last: tuple|None=None
    stamp: float=-100.
    ready_since: float|None=None
    start: tuple|None=None
    started: float=0.
    path: float=0.
    extreme: float=0.
    signed_peak: float=0.
    last_release: float=-100.
    pending: tuple|None=None
    locked_aim: float=.5
    scale: float|None=None

    def reset(self):
        self.phase="Find a steady stance"; self.confidence=self.progress=0.
        self.points.clear();self.last=None;self.stamp=-100.
        self.ready_since=None;self.start=None;self.path=self.extreme=self.signed_peak=0.;self.pending=None;self.scale=None

    def update(self,sport,pose,now,aim=.5,sensitivity=1.):
        v=vector(pose)
        if not all(isfinite(x) for x in (*v,pose.scale,now)) or pose.scale<.08 or pose.confidence<.6:
            self.reset();return None
        if now<=self.stamp:return None
        dt=now-self.stamp
        if dt>.30:self.reset()
        if self.scale is None:self.scale=pose.scale
        else:self.scale+=(pose.scale-self.scale)*clamp(dt/(dt+.30),.025,.5)
        axis=PROFILES[sport][0]
        v=vector(pose,self.scale,1. if axis=="extend" else .60 if axis=="up" else .20)
        if self.last is None:
            self.last=v;self.stamp=now;self.ready_since=now;self.points.append((now,v));return None
        dt=now-self.stamp
        # Suppress a single impossible jump; accept the new position only if it persists.
        jump=norm(subtract(v,self.last))
        if jump>max(.60,dt*14):
            if self.pending is None or norm(subtract(v,self.pending))>.30:
                self.pending=v;return None
            # Reacquire rather than interpret a discontinuity as a swing.
            self.reset();self.last=v;self.stamp=now;self.ready_since=now;return None
        self.pending=None
        alpha=clamp(dt/(dt+.035),.22,.85)
        v=tuple(a+(b-a)*alpha for a,b in zip(self.last,v))
        delta=norm(subtract(v,self.last));speed=delta/max(.001,dt)
        self.last=v;self.stamp=now; self.points.append((now,v))
        while self.points and now-self.points[0][0]>3.0:self.points.popleft()
        axis,min_travel,min_time,max_time=PROFILES[sport]
        min_travel/=clamp(sensitivity,.75,1.3)
        if now-self.last_release<.75:
            self.phase="Recover";return None
        if self.start is None:
            if speed<.65:
                if self.ready_since is None:self.ready_since=now
                if now-self.ready_since>=.16:self.phase="Ready"
            elif self.phase=="Ready" and speed>=.65:
                # Use a short pre-motion history rather than the first moving frame.
                anchor=next((p for t,p in self.points if t>=now-.14),v)
                self.start=anchor;self.started=now-dt;self.path=delta
                self.extreme=0.;self.locked_aim=aim;self.phase="Swing"
            else:
                self.ready_since=None;self.phase="Find a steady stance"
            return None
        self.path+=delta
        x,y,z=subtract(v,self.start)
        if axis=="up": travel=max(-y, -z*.85)
        elif axis=="side": travel=abs(x)
        elif axis=="arc": travel=hypot(x,min(0,y))
        else: travel=max(abs(x),-z,abs(y)*.7)
        self.extreme=max(self.extreme,travel)
        if abs(x)>abs(self.signed_peak):self.signed_peak=x
        elapsed=now-self.started
        self.progress=clamp(self.extreme/min_travel)
        self.confidence=clamp(self.progress*min(1.,elapsed/min_time))
        if elapsed>max_time or (elapsed>.28 and speed<.18 and self.extreme<min_travel*.6):
            self.reset();return None
        # An actual directed movement, not a single landmark jump or idle wobble.
        enough=self.extreme>=min_travel and self.path>=min_travel*.8 and elapsed>=min_time and len(self.points)>=5
        if sport in ("golf","archery"):
            # Separate the deliberate draw/back-swing from the release.
            enough=enough and abs(self.signed_peak-x)>=min_travel*.65 and self.signed_peak*(x-self.signed_peak)<0
        if enough and (sport in ("golf","archery") or travel>=min_travel*.85 or speed<.65):
            power=clamp(SPORTS[sport].target_power*(.43+.57*self.extreme/min_travel)*(.75+.25*clamp(self.path/max(.15,elapsed)/1.5)),.12,1.)
            self.last_release=now;self.reset();self.phase="Released";self.confidence=self.progress=1.
            return power
        return None
