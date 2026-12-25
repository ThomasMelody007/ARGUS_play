"""Deterministic sport rules, independent of graphics and camera hardware."""
from dataclasses import dataclass, field

@dataclass
class Match:
    players: int = 1
    game: str = "bowling"
    scores: list[int] = field(default_factory=list)
    turn: int = 0
    rounds: int = 0
    max_rounds: int = 5

    def __post_init__(self):
        if self.players not in (1, 2):
            raise ValueError("Only one or two players are supported")
        self.scores = [0] * self.players

    @property
    def finished(self):
        return self.rounds >= self.max_rounds

    def award(self, points):
        if self.finished:
            return
        self.scores[self.turn] += max(0, int(points))
        self.turn = (self.turn + 1) % self.players
        if self.turn == 0:
            self.rounds += 1

    @property
    def winner(self):
        if not self.finished:
            return None
        if self.players == 1:
            return 0
        if self.scores[0] == self.scores[1]:
            return -1
        return self.scores.index(max(self.scores))

def bowl_score(aim, power):
    """Arcade pins: aim/power are normalized; returns 0..10."""
    accuracy = max(0.0, 1.0 - abs(aim - .5) * 1.65)
    return min(10, max(0, round(10 * accuracy * min(1, max(0, power) * 1.25))))

def golf_score(aim, power):
    """Arcade target points; higher accuracy and power reward more points."""
    return max(0, round(100 * (1 - min(1, abs(aim - .5) * 2)) * min(1, max(0, power))))

def tennis_score(timing, power):
    """One rally per turn, scored 0..10 from timing and movement."""
    return max(0, round(10 * (1 - min(1, abs(timing - .5) * 2)) * min(1, max(0, power))))
