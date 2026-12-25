"""Multi-sport cup with consistent normalized point totals."""
from dataclasses import dataclass,field
from argus_play.arena import SPORTS

@dataclass
class Cup:
    sports: tuple = tuple(SPORTS)
    players: int = 2
    totals: list = field(init=False)
    index: int = 0

    def __post_init__(self):
        if not self.sports or self.players<1: raise ValueError("Invalid cup")
        self.totals=[0]*self.players

    @property
    def finished(self): return self.index>=len(self.sports)

    @property
    def current(self): return None if self.finished else self.sports[self.index]

    def award(self,scores,rounds):
        if self.finished or len(scores)!=self.players or rounds<1: raise ValueError("Invalid cup result")
        maximum=SPORTS[self.current].points*rounds
        for i,s in enumerate(scores):
            self.totals[i]+=round(100*max(0,min(s,maximum))/maximum)
        self.index+=1

    @property
    def winners(self):
        return [i for i,s in enumerate(self.totals) if s==max(self.totals)] if self.finished else []
