"""Game definitions and timed shot mechanics, independent of the renderer."""
from dataclasses import dataclass
from math import sin, pi, hypot
from random import Random
from argus_play.ballistics import knocked_pins,projectile_height

def clamp(x, lo=0., hi=1.):
    return max(lo, min(hi, x))

@dataclass(frozen=True)
class Sport:
    name: str
    gesture: str
    target_power: float
    points: int
    kind: str
    palette: tuple

SPORTS = {
    "bowling": Sport("Bowling", "Swing low, then lift your hand", .85, 10, "lane", (187,139,82)),
    "golf": Sport("Golf", "Draw your hand sideways, then swing across", .72, 100, "green", (56,144,83)),
    "tennis": Sport("Tennis", "Swing your hand across as the ball arrives", .75, 10, "court", (49,115,150)),
    "boxing": Sport("Boxing", "Pull back, then extend your fist", .8, 10, "ring", (133,68,89)),
    "basketball": Sport("Basketball", "Raise your hand and release upward", .66, 10, "hoop", (185,119,72)),
    "table tennis": Sport("Table Tennis", "Make a quick sideways return", .55, 10, "court", (44,128,117)),
    "archery": Sport("Archery", "Draw sideways and release", .8, 10, "target", (76,133,105)),
    "football": Sport("Football", "Lift your knee and extend your foot", .88, 10, "goal", (53,145,89)),
    "badminton": Sport("Badminton", "Raise your hand and swing across", .68, 10, "court", (66,115,142)),
    "darts": Sport("Darts", "Pull your hand back and flick forward", .45, 10, "target", (134,90,116)),
}

@dataclass
class Shot:
    sport: str
    aim: float
    power: float
    target: float
    timing: float = 1.
    duration: float = 1.2
    elapsed: float = 0.

    def step(self, dt):
        self.elapsed = min(self.duration, self.elapsed + max(0, dt))

    @property
    def done(self):
        return self.elapsed >= self.duration

    @property
    def fraction(self):
        return clamp(self.elapsed / self.duration)

    @property
    def position(self):
        return self.position_at(self.fraction)

    def position_at(self, fraction):
        t=clamp(fraction)
        kind = SPORTS[self.sport].kind
        x = .5 + (self.aim - .5) * t
        depth = t
        height = 0. if kind in ("lane", "ring") else projectile_height(t,self.power)*{"golf":1.6,"basketball":1.85,"football":.65,"tennis":.85,"table tennis":.55,"badminton":1.65,"archery":.35,"darts":.25}.get(self.sport,1.)
        return x, depth, height

    @property
    def points(self):
        spec = SPORTS[self.sport]
        if spec.kind == "lane":
            if abs(self.aim - .5) > .43:
                return 0
            return len(knocked_pins(self.aim,self.power))
        error = hypot((self.aim-self.target)*2.4, (self.power-spec.target_power)*1.6)
        accuracy = clamp(1-error)
        return round(spec.points * accuracy * clamp(self.timing))

def target_for(sport, round_index, player):
    if sport in ("bowling","basketball","darts"):
        return .5
    return Random(f"{sport}:{round_index}").uniform(.25, .75)

def timing_quality(sport, elapsed):
    if SPORTS[sport].kind not in ("court", "ring"):
        return 1.
    phase = elapsed % 2.4
    return clamp(1 - abs(phase - 1.2)/1.2)
