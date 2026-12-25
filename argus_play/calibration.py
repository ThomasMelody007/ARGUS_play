"""Calibrate from several independent camera frames, rejecting a moving player."""
from collections import defaultdict
from statistics import median
from math import isfinite

class Calibration:
    def __init__(self,slots,started,seconds=.6):
        self.slots=set(slots)
        self.started=started
        self.seconds=seconds
        self.samples=defaultdict(list)
        self.scales={}

    def feed(self,poses,now):
        for pose in poses:
            if pose.slot in self.slots and pose.confidence>=.6 and pose.scale>=.12 and all(isfinite(v) for v in (*pose.relative,pose.scale,now)):
                self.samples[pose.slot].append((now,pose.relative[0],pose.scale))
        if now-self.started<self.seconds:
            return None
        output={}
        for slot in self.slots:
            values=self.samples[slot]
            if len(values)<5 or now-values[-1][0]>.25 or any(b[0]-a[0]>.25 for a,b in zip(values,values[1:])): return {}
            xs=[v[1] for v in values]
            scale=median(v[2] for v in values)
            ratios=[v[1]/v[2] for v in values]
            if max(ratios)-min(ratios)>.35: return {}
            self.scales[slot]=scale
            output[slot]=median(ratios)*scale
        return output
