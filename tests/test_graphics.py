import os
os.environ["SDL_VIDEODRIVER"]="dummy"
os.environ["SDL_AUDIODRIVER"]="dummy"
import unittest
from unittest.mock import patch
import pygame as pg
from argus_play.graphics import Graphics
from argus_play.renderer3d import Renderer,OpenGLUnavailable
class GraphicsTests(unittest.TestCase):
    def test_compatibility_is_explicit(self):
        pg.init()
        try:
            pg.display.set_mode((320,180))
            g=Graphics(pg,"compatibility")
            try:
                g.draw(pg.display.get_surface(),(0,0,320,180),"bowling",.5,.5)
                self.assertIn("Compatibility",g.label)
            finally:g.close()
        finally:pg.quit()
    def test_real_desktop_framebuffer_bridge(self):
        try:r=Renderer("fast")
        except OpenGLUnavailable as exc:self.skipTest(str(exc))
        r.close()
        pg.init()
        try:
            pg.display.set_mode((320,180))
            with patch.dict(os.environ,{"ARGUS_FORCE_3D":"1"}):
                g=Graphics(pg,"fast")
                try:
                    g.draw(pg.display.get_surface(),(0,0,320,180),"golf",.5,.5)
                    self.assertIsNotNone(g.renderer,g.error)
                    self.assertIn("3D",g.label)
                    self.assertGreater(len(g.cache),0)
                    g.draw(pg.display.get_surface(),(0,0,320,180),"golf",.5,.5)
                    self.assertEqual(len(g.cache),1)
                    g.set_quality("compatibility")
                    self.assertIsNone(g.renderer)
                finally:g.close()
        finally:pg.quit()
