"""Arcade bowling pin collision and ballistic trajectories."""
from math import hypot
from argus_play.physics import Projectile

PINS=tuple((.5+(j-row/2)*.10,.86+.035*row) for row in range(4) for j in range(row+1))

def knocked_pins(aim,power):
    if abs(aim-.5)>.43 or power<.08:
        return set()
    impact=.5+(aim-.5)*.75
    radius=.045+.055*power
    hits={i for i,(x,y) in enumerate(PINS) if abs(x-impact)<radius}
    # Transfer energy through adjacent pins, with finite propagation distance.
    for _ in range(int(power*3)):
        hits |= {i for i,(x,y) in enumerate(PINS) if any(hypot(x-PINS[j][0],y-PINS[j][1])<.12 for j in hits)}
    return hits

def projectile_height(fraction,power):
    """Parabolic flight, scaled to the arena and normalized flight time."""
    scale=.12+.25*power
    flight=Projectile(0,0,1,4*scale,8*scale)
    flight.step(max(0,min(1,fraction)))
    return max(0,flight.y)
