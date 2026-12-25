import unittest
from argus_play.gestures import Gesture

class GestureTests(unittest.TestCase):
    def test_release_and_cooldown(self):
        g = Gesture()
        self.assertIsNone(g.update(.5,.2,0))
        self.assertAlmostEqual(g.update(.5,.7,.1),.69)
        self.assertIsNone(g.update(.5,.2,.2))
        self.assertIsNone(g.update(.5,.7,.3))
    def test_reset(self):
        g = Gesture()
        g.update(.5,.2,0)
        g.reset()
        self.assertIsNone(g.update(.5,.7,1))
