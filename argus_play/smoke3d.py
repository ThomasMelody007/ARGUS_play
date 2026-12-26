"""Validate scene geometry and actual OpenGL framebuffers in a packaged app."""
import numpy as np
from argus_play.arena import SPORTS,Shot
from argus_play.scenes3d import build_scene
from argus_play.renderer3d import Renderer

def run_3d_smoke():
    for sport in SPORTS:
        scene=build_scene(sport)
        assert len(scene.geometry)>3
        assert all(np.isfinite(v).all() for v in scene.geometry.values())
    r=Renderer("fast")
    count=0;unique=set()
    try:
        for sport in SPORTS:
            shot=Shot(sport,.62,.82,.62);shot.step(.82)
            for style,motion,w,h in (("player",None,400,225),("broadcast",shot,280,300)):
                raw=r.render(sport,.62,.62,motion,w,h,style)
                a=np.frombuffer(raw,dtype=np.uint8)
                assert len(a)==w*h*3 and a.std()>9,(sport,style)
                unique.add(hash(raw));count+=1
        assert len(unique)==count
    finally:r.close()
    return count
