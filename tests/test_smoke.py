import unittest
from argus_play.smoke import run_motion_smoke
class SmokeTests(unittest.TestCase):
    def test_all_sports_replay_through_session(self):
        self.assertEqual(run_motion_smoke(),30)
