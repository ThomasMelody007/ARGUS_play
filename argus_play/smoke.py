"""Synthetic end-to-end motion replay used by tests and the packaged executable.

No real webcam or recorded person is needed. This verifies software wiring,
not human tracking accuracy.
"""
from argus_play.arena import SPORTS
from argus_play.session import Session
from argus_play.sport_action import SportAction
from argus_play.tracking import PlayerPose

def replay(sport,fps):
    model=SportAction()
    match=Session(sport,"solo",1)
    ideal=match.target(0)
    fired=0
    for i in range(int(fps*.4)+int(fps*.65)+1):
        t=i/fps
        v=max(0.,min(1.,(t-.4)/.6))
        x=y=z=0.
        if sport in ("golf","archery"):
            x=1.5*(1-abs(2*v-1))
        elif sport in ("boxing","darts"):
            z=-v*1.25
        elif sport in ("bowling","basketball","football"):
            y=-v*1.25
        else:
            x=v*1.25
        p=PlayerPose(.5,.5,.5+x*.25,.5+y*.25,scale=.25,depth_relative=z*.25)
        power=model.update(sport,p,t,ideal)
        if power is not None:
            assert match.launch(0,model.locked_aim,power,timing=1.)
            fired+=1
    assert fired==1, (sport,fps,fired)
    match.update(2.)
    assert match.finished and match.attempts==[1] and match.scores[0]>0, (sport,fps,match.scores)
    return match.scores[0]

def run_motion_smoke():
    count=0
    for sport in SPORTS:
        for fps in (15,30,60):
            replay(sport,fps);count+=1
    return count
