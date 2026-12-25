"""Short original synthesized UI and impact sound effects (no music)."""
import math
from array import array

class Effects:
    def __init__(self,pg):
        self.sounds={}
        if not pg.mixer.get_init():
            return
        rate,fmt,channels=pg.mixer.get_init()
        if fmt!=-16:
            return
        for name,freq,length in (("shot",170,.11),("score",510,.16),("win",760,.22)):
            samples=array("h")
            for i in range(int(rate*length)):
                t=i/rate
                amplitude=int(5000*(1-t/length)**2*math.sin(2*math.pi*freq*t))
                samples.extend([amplitude]*channels)
            self.sounds[name]=pg.mixer.Sound(buffer=samples.tobytes())

    def play(self,name):
        sound=self.sounds.get(name)
        if sound: sound.play()
