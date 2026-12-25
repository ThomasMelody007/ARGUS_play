"""Frame-rate independent arcade projectile simulation."""
from dataclasses import dataclass

@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    vy: float
    gravity: float = 9.81
    elapsed: float = 0.0

    def step(self, dt: float):
        if dt < 0:
            raise ValueError('Negative time step')
        self.x += self.vx * dt
        self.y += self.vy * dt - 0.5 * self.gravity * dt * dt
        self.vy -= self.gravity * dt
        self.elapsed += dt
        return self.x, self.y

    @property
    def landed(self):
        return self.elapsed > 0 and self.y <= 0 and self.vy < 0
