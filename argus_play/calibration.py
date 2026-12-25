"""Calibrate from several independent camera frames, rejecting a moving player."""
from collections import defaultdict
from statistics import median

class Calibration:
    def __init__(self,slots,started,seconds=.6):
        self.slots=set(slots)
        self.started=started
        self.seconds=seconds
        self.samples=defaultdict(list)

    def feed(self,poses,now):
        for pose in poses:
            if pose.slot in self.slots:
                self.samples[pose.slot].append((now,pose.relative[0],pose.scale))
        if now-self.started<self.seconds:
            return None
        output={}
        for slot in self.slots:
            values=self.samples[slot]
            if len(values)<5: return {}
            xs=[v[1] for v in values]
            scale=median(v[2] for v in values)
            if max(xs)-min(xs)>.35*scale: return {}
            output[slot]=median(xs)
        return output
