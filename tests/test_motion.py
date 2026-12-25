import unittest
from argus_play.motion import Motion
from argus_play.smoothing import PoseFilter

def feed(m, seq, kind):
    return [m.update(x,y,i*.05+1,kind)[1] for i,(x,y) in enumerate(seq)]

class MotionTests(unittest.TestCase):
    def test_low_swing(self):
        m=Motion()
        shots=feed(m,[(0,.5)]*8+[(0,.2),(0,-.2),(0,-.45),(0,-.45)]+[(0,.5)]*8,"lane")
        self.assertEqual(sum(s is not None for s in shots),1)
    def test_side_swing(self):
        m=Motion()
        shots=feed(m,[(.7,0)]*8+[(.5,0),(.2,0),(.05,0),(0,0),(0,0)],"court")
        self.assertEqual(sum(s is not None for s in shots),1)
    def test_tracking_loss(self):
        m=Motion()
        feed(m,[(.7,0)]*8,"court")
        m.lost(1.4)
        shots=[m.update(.1,0,1.45+i*.05,"court")[1] for i in range(8)]
        self.assertTrue(all(x is None for x in shots))
    def test_jitter_not_a_shot(self):
        m=Motion()
        shots=feed(m,[(.015*(-1)**i,.012*(-1)**i) for i in range(100)],"court")
        self.assertTrue(all(x is None for x in shots))
    def test_duplicate_and_jump_rejected(self):
        f=PoseFilter()
        f.update(0,0,.25,1.)
        self.assertIsNone(f.update(9,9,.25,1.01))
        self.assertIsNone(f.update(0,0,.25,1.))
    def test_filter_reduces_idle_jitter(self):
        f=PoseFilter()
        values=[f.update(.005*(-1)**i,0,.25,1+i/30)[0] for i in range(80)]
        self.assertLess(max(abs(v) for v in values[10:]),.003)
