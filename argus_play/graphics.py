"""Bridge the hardware 3-D framebuffer into the existing Pygame desktop UI."""
from collections import OrderedDict

class Graphics:
    def __init__(self,pg,quality="high"):
        self.pg=pg;self.quality=quality;self.renderer=None;self.attempted=False;self.error=""
        self.cache=OrderedDict()

    def ensure(self):
        if self.attempted:return
        self.attempted=True
        if self.quality=="compatibility":return
        import os
        if self.pg.display.get_driver()=="dummy" and os.environ.get("ARGUS_FORCE_3D")!="1":
            self.error="Headless compatibility mode";return
        try:
            from argus_play.renderer3d import Renderer
            self.renderer=Renderer("high" if self.quality=="high" else "fast")
        except Exception as exc:self.error=str(exc)

    @property
    def label(self):
        if self.renderer:return "3D · "+self.quality.title()
        if self.quality=="compatibility":return "Compatibility · 2D"
        return "3D unavailable · compatibility view" if self.attempted else "3D · "+self.quality.title()

    def set_quality(self,quality):
        self.close();self.quality=quality;self.attempted=False;self.error=""

    def draw(self,screen,rect,sport,target,aim,shot=None,clock=0.,style="player"):
        self.ensure()
        if self.renderer:
            try:
                x,y,w,h=rect
                scale={"high":1.,"balanced":.85,"fast":.65}.get(self.quality,1.)
                # Menu thumbnails and live views have separate cached frame keys.
                rw,rh=max(32,int(w*scale)),max(32,int(h*scale))
                # Quantized idle aim avoids redundant GPU readback for stationary controls.
                key=(sport,rw,rh,style,round(target,3),round(aim,2),None if shot is None else (round(shot.fraction,3),round(shot.aim,3),round(shot.power,3)))
                frame=self.cache.get(key)
                if frame is None:
                    raw=self.renderer.render(sport,target,aim,shot,rw,rh,style)
                    frame=self.pg.image.frombytes(raw,(rw,rh),"RGB",True)
                    if (rw,rh)!=(w,h):frame=self.pg.transform.smoothscale(frame,(w,h))
                    self.cache[key]=frame
                    if len(self.cache)>18:self.cache.popitem(last=False)
                else:self.cache.move_to_end(key)
                screen.blit(frame,(x,y));return
            except Exception as exc:
                self.error=str(exc);self.close();self.attempted=True
        from argus_play.render import draw_arena
        draw_arena(self.pg,screen,rect,sport,target,aim,shot,clock)

    def close(self):
        self.cache.clear()
        if self.renderer:
            try:self.renderer.close()
            finally:self.renderer=None
