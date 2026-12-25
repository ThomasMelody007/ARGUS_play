import unittest
from argus_play.arena import SPORTS, Shot, target_for, timing_quality

class ArenaTests(unittest.TestCase):
    def test_all_sports_have_bounded_scores(self):
        for name, spec in SPORTS.items():
            with self.subTest(sport=name):
                perfect = Shot(name,.5,spec.target_power,.5)
                self.assertEqual(perfect.points,spec.points)
                for aim in (0,.5,1):
                    for power in (0,.5,1):
                        s = Shot(name,aim,power,.5)
                        self.assertTrue(0 <= s.points <= spec.points)
    def test_shot_animation_finishes(self):
        s=Shot("golf",.7,.8,.5)
        s.step(.6)
        self.assertGreater(s.position[2],0)
        s.step(1)
        self.assertTrue(s.done)
        self.assertAlmostEqual(s.position[0],.7)
    def test_timed_return(self):
        self.assertEqual(timing_quality("tennis",1.2),1)
        self.assertEqual(timing_quality("tennis",0),0)
    def test_fair_target(self):
        self.assertEqual(target_for("golf",2,0), target_for("golf",2,1))
