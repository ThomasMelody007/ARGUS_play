import unittest
from argus_play.session import Session
class ChallengeTests(unittest.TestCase):
    def test_timer_and_inflight_completion(self):
        s=Session("bowling","challenge",1,challenge_duration=2)
        s.update(1.9)
        self.assertTrue(s.launch(0,.5,1))
        s.update(.2)
        self.assertFalse(s.finished)
        self.assertFalse(s.launch(0,.5,1))
        s.update(2)
        self.assertTrue(s.finished)
        self.assertEqual(s.scores,[10])
    def test_streak_bonus_and_reset(self):
        s=Session("bowling","challenge")
        for _ in range(3):
            self.assertTrue(s.launch(0,.5,1));s.update(1.2)
        self.assertEqual(s.streaks,[3]);self.assertEqual(s.best_streaks,[3])
        self.assertGreater(s.scores[0],30)
        s.launch(0,0,1);s.update(1.2)
        self.assertEqual(s.streaks,[0]);self.assertEqual(s.best_streaks,[3])
    def test_normal_match_does_not_get_bonus(self):
        s=Session("bowling","solo",2)
        for _ in range(2):s.launch(0,.5,1);s.update(1.2)
        self.assertEqual(s.scores,[20])
