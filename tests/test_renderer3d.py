import unittest
import numpy as np
from argus_play.arena import SPORTS,Shot
from argus_play.renderer3d import Renderer,OpenGLUnavailable
class RendererTests(unittest.TestCase):
    def test_real_framebuffers(self):
        try:r=Renderer("fast")
        except OpenGLUnavailable as exc:self.skipTest("OpenGL context unavailable: "+str(exc))
        try:
            hashes=set()
            for sport in SPORTS:
                raw=r.render(sport,.5,.5,None,320,180)
                pixels=np.frombuffer(raw,dtype=np.uint8)
                self.assertEqual(len(pixels),320*180*3)
                self.assertGreater(pixels.std(),12)
                hashes.add(hash(raw))
            self.assertEqual(len(hashes),10)
            shot=Shot("bowling",.5,.8,.5);shot.step(.8)
            self.assertNotEqual(r.render("bowling",.5,.5,shot,320,180),r.render("bowling",.5,.5,None,320,180))
            self.assertEqual(len(r.render("tennis",.5,.5,None,280,300)),280*300*3)
        finally:r.close()
    def test_broadcast_and_player_views_differ(self):
        try:r=Renderer("fast")
        except OpenGLUnavailable as exc:self.skipTest("OpenGL context unavailable: "+str(exc))
        try:
            self.assertNotEqual(r.render("golf",.5,.5,None,320,180),r.render("golf",.5,.5,None,320,180,"broadcast"))
        finally:r.close()
