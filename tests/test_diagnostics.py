import unittest
from argus_play.diagnostics import tracking_status
from argus_play.tracking import PlayerPose
class DiagnosticsTests(unittest.TestCase):
    def test_ready(self):
        self.assertTrue(tracking_status(PlayerPose(.5,.5,.6,.7),30,.04).good)
    def test_delay_and_no_player(self):
        self.assertEqual(tracking_status(None,30,.7).label,"Camera delayed")
        self.assertFalse(tracking_status(None,30,.01).good)
    def test_low_rate_and_clipped(self):
        p=PlayerPose(.5,.5,.6,.7)
        self.assertIn("FPS",tracking_status(p,8,.02).label)
        p.wrist_x=.99
        self.assertIn("inside frame",tracking_status(p,30,.02).label)
