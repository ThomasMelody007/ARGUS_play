import unittest
from argus_play.motion import Motion

class MotionTests(unittest.TestCase):
    def test_low_swing(self):
        m=Motion()
        self.assertIsNone(m.update(0,.5,1,"lane")[1])
        self.assertIsNotNone(m.update(0,-.1,1.15,"lane")[1])
        self.assertIsNone(m.update(0,.5,1.3,"lane")[1])
    def test_side_swing(self):
        m=Motion()
        m.update(.7,0,1,"court")
        self.assertIsNotNone(m.update(.1,0,1.2,"court")[1])
    def test_tracking_loss(self):
        m=Motion()
        m.update(.7,0,1,"court")
        m.reset()
        self.assertIsNone(m.update(.1,0,1.2,"court")[1])
