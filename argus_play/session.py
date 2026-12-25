"""Match state for practice, versus CPU, local turns and split-lane play."""
from dataclasses import dataclass, field
from random import Random
from argus_play.arena import Shot, SPORTS, target_for, timing_quality

@dataclass
class Session:
    sport: str
    mode: str = "solo"
    rounds: int = 5
    scores: list = field(init=False)
    attempts: list = field(init=False)
    shots: dict = field(default_factory=dict, init=False)
    turn: int = 0
    clock: float = 0.
    last_result: str = ""
    difficulty: str = "normal"

    def __post_init__(self):
        if self.sport not in SPORTS or self.mode not in ("solo","cpu","duo","party","split","practice"):
            raise ValueError("Unknown game or mode")
        if self.rounds < 1:
            raise ValueError("Invalid rounds")
        count = {"solo":1,"practice":1,"cpu":2,"duo":2,"party":4,"split":2}[self.mode]
        self.scores=[0]*count
        self.attempts=[0]*count

    @property
    def finished(self):
        return self.mode != "practice" and min(self.attempts) >= self.rounds

    @property
    def winner(self):
        if not self.finished:
            return None
        highest=max(self.scores)
        return [i for i,s in enumerate(self.scores) if s==highest]

    def target(self, player):
        return target_for(self.sport,self.attempts[player],player)

    def launch(self, player, aim, power, timing=None):
        if self.finished or player in self.shots or not 0<=player<len(self.scores):
            return False
        if self.mode != "split" and player != self.turn:
            return False
        if self.mode != "practice" and self.attempts[player]>=self.rounds:
            return False
        self.shots[player]=Shot(self.sport,aim,power,self.target(player),
                                timing_quality(self.sport,self.clock) if timing is None else timing)
        return True

    def update(self, dt):
        self.clock += max(0,dt)
        for player, shot in list(self.shots.items()):
            shot.step(dt)
            if shot.done:
                self.scores[player]+=shot.points
                self.attempts[player]+=1
                self.last_result=f"Player {player+1}: +{shot.points}"
                del self.shots[player]
                if self.mode!="split":
                    self.turn=(self.turn+1)%len(self.scores)
                    self.clock=0.
        if self.mode=="cpu" and self.turn==1 and not self.finished and not self.shots and self.clock>=.8:
            spread={"easy":.25,"normal":.13,"hard":.06}.get(self.difficulty,.13)
            rng=Random(self.attempts[1]+len(self.sport)*17)
            target=self.target(1)
            self.launch(1,target+rng.uniform(-spread,spread),SPORTS[self.sport].target_power+rng.uniform(-spread,spread),.8)
