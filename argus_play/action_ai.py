"""Local few-shot action recognition using temporal pose templates and DTW.

This is a nearest-template classifier, not a general-purpose vision-language model.
Only normalized joint coordinates are persisted.
"""
from collections import deque
from dataclasses import dataclass,field
from math import sqrt,isfinite
import json
from pathlib import Path
from argus_play.history import history_path
from argus_play.arena import clamp, SPORTS

POINTS=16
DIM=4
MIN_EXAMPLES=3
MAX_EXAMPLES=5

def features(pose):
    x,y=pose.relative
    s=max(.12,pose.scale)
    ex,ey=pose.elbow_relative if pose.elbow_relative is not None else (x,y)
    return tuple(max(-4.,min(4.,v/s)) if isfinite(v) and isfinite(pose.scale) else float("nan") for v in (x,y,ex,ey))

def distance(a,b):
    return sqrt(sum((x-y)**2 for x,y in zip(a,b))/DIM)

def resample(sequence, count=POINTS):
    if len(sequence)<2: return ()
    start,end=sequence[0][0],sequence[-1][0]
    if end<=start:return ()
    out=[];j=0
    for i in range(count):
        t=start+(end-start)*i/(count-1)
        while j+1<len(sequence)-1 and sequence[j+1][0]<t:j+=1
        a,b=sequence[j],sequence[j+1]
        ratio=clamp((t-a[0])/max(.000001,b[0]-a[0]))
        out.append(tuple(x+(y-x)*ratio for x,y in zip(a[1],b[1])))
    return tuple(out)

def excursion(points):
    if not points:return 0.
    return max(distance(a,b) for a in points for b in points)

def dtw(a,b):
    # Constrained warping tolerates different swing tempo without matching arbitrary actions.
    n,m=len(a),len(b)
    prev=[float("inf")]*(m+1);prev[0]=0.
    for i in range(1,n+1):
        cur=[float("inf")]*(m+1)
        for j in range(max(1,i-4),min(m,i+4)+1):
            cur[j]=distance(a[i-1],b[j-1])+min(prev[j],cur[j-1],prev[j-1])
        prev=cur
    return prev[m]/max(n,m)

@dataclass(frozen=True)
class Template:
    duration: float
    points: tuple

def trim_idle(samples):
    """Trim quiet lead-in and follow-through, retaining short context."""
    if len(samples)<8:return samples
    first,last=samples[0][1],samples[-1][1]
    active=[i for i,(_,p) in enumerate(samples) if distance(p,first)>.065]
    end_active=[i for i,(_,p) in enumerate(samples) if distance(p,last)>.065]
    if not active or not end_active:return samples
    start=max(0,active[0]-2)
    end=min(len(samples),end_active[-1]+3)
    trimmed=samples[start:end]
    return trimmed if len(trimmed)>=6 and trimmed[-1][0]-trimmed[0][0]>=.35 else samples

def make_template(samples):
    if len(samples)<8 or samples[-1][0]-samples[0][0]<.6:return None
    if any(not isfinite(t) or len(p)!=DIM or not all(isfinite(v) for v in p) for t,p in samples):return None
    if any(not 0<b[0]-a[0]<=.30 for a,b in zip(samples,samples[1:])):return None
    samples=trim_idle(samples)
    points=resample(samples)
    if not points or excursion(points)<.24:return None
    return Template(samples[-1][0]-samples[0][0],points)

def profile_key(sport,left,player):
    return f"{sport}|{'left' if left else 'right'}|{player}"

class GestureLibrary:
    def __init__(self,path=None):
        self.path=Path(path or history_path().with_name("gestures.json"))
        self.data={}
        try:
            raw=json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw,dict):return
            for key,items in raw.items():
                if not isinstance(items,list):continue
                valid=[]
                for item in items[-MAX_EXAMPLES:]:
                    try:
                        t=float(item["duration"])
                        p=tuple(tuple(float(v) for v in row) for row in item["points"])
                        if .35<=t<=3.0 and len(p)==POINTS and all(len(row)==DIM and all(isfinite(v) and abs(v)<=4 for v in row) for row in p):
                            valid.append(Template(t,p))
                    except (ValueError,TypeError,KeyError):continue
                if valid:self.data[key]=valid
        except (OSError,ValueError):pass

    def examples(self,key):
        return self.data.get(key,())

    def add(self,key,template):
        self.data[key]=[*self.examples(key),template][-MAX_EXAMPLES:]
        self.save()

    def clear(self,key):
        self.data.pop(key,None)
        self.save()

    def save(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        tmp=self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({k:[{"duration":v.duration,"points":v.points} for v in vv] for k,vv in self.data.items()}),encoding="utf-8")
        tmp.replace(self.path)

@dataclass
class Recognizer:
    history: deque=field(default_factory=lambda:deque(maxlen=150))
    last: float=-100.
    checked: float=-100.
    fired: float=-100.
    confidence: float=0.
    key: str=""

    def reset(self):
        self.history.clear();self.last=-100.;self.checked=-100.;self.confidence=0.

    def update(self,key,pose,stamp,templates):
        if key!=self.key:
            self.reset();self.key=key
        if not isfinite(stamp):self.reset();return None
        if stamp<=self.last:return None
        if stamp-self.last>.3:self.reset()
        self.last=stamp
        p=features(pose)
        if not all(isfinite(v) for v in p):
            self.reset();return None
        self.history.append((stamp,p))
        while self.history and stamp-self.history[0][0]>3.5:self.history.popleft()
        if len(templates)<MIN_EXAMPLES or stamp-self.fired<1.3 or stamp-self.checked<.09:return None
        self.checked=stamp
        best=float("inf");best_points=None;best_duration=0.;best_template=None
        for template in templates:
            for factor in (.65,.85,1.,1.2,1.4):
                duration=template.duration*factor
                window=[v for v in self.history if stamp-v[0]<=duration+.04]
                if len(window)<6 or window[-1][0]-window[0][0]<duration*.85:continue
                points=resample(window)
                if not points:continue
                if distance(points[-1],template.points[-1])>.36 or distance(points[0],template.points[0])>.40:continue
                motion=excursion(points);ref=excursion(template.points)
                if motion<max(.22,ref*.55) or motion>ref*1.8:continue
                score=dtw(points,template.points)
                if score<best:
                    best=score;best_points=points;best_duration=duration;best_template=template
        self.confidence=clamp(1-best/.5) if isfinite(best) else 0.
        if best_points is None or best>.16:return None
        # Power from observed travel over time, aim from ending hand/foot position.
        sport=key.split("|")[0]
        ideal=SPORTS[sport].target_power if sport in SPORTS else .72
        observed=excursion(best_points)/max(.25,best_duration)
        reference=excursion(best_template.points)/max(.25,best_template.duration)
        power=clamp(ideal*(observed/max(.1,reference)),.12,1.)
        self.fired=stamp
        self.reset()
        self.confidence=clamp(1-best/.5)
        return power

@dataclass
class Demonstration:
    started: float
    slot: int
    samples: list=field(default_factory=list)
    countdown: float=2.
    duration: float=2.

    def feed(self,poses,now):
        if now<self.started+self.countdown:return False,None
        for p in poses:
            if p.slot==self.slot:
                self.samples.append((now,features(p)))
                break
        if now<self.started+self.countdown+self.duration:return False,None
        if not self.samples or self.samples[0][0]>self.started+self.countdown+.3 or self.samples[-1][0]<self.started+self.countdown+self.duration-.3:
            return True,None
        return True,make_template(self.samples)
