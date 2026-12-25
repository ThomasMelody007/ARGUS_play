"""Debounced motion input independent of camera hardware."""
from dataclasses import dataclass

@dataclass
class Gesture:
    peak: float = 0.0
    last_fire: float = -10.0
    cooldown: float = 0.8

    def reset(self):
        self.peak = 0.0

    def update(self, shoulder_y, wrist_y, now):
        raised = shoulder_y - wrist_y
        if now - self.last_fire < self.cooldown:
            return None
        if raised > .12:
            self.peak = max(self.peak, raised)
        elif self.peak and raised < -.09:
            power = min(1.0, self.peak * 2.3)
            self.reset()
            self.last_fire = now
            return power
        return None
