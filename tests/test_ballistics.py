import unittest
from argus_play.ballistics import knocked_pins,projectile_height
class BallisticsTests(unittest.TestCase):
    def test_strike_and_gutter(self):
        self.assertEqual(len(knocked_pins(.5,1)),10)
        self.assertEqual(len(knocked_pins(0,1)),0)
        self.assertEqual(len(knocked_pins(.5,0)),0)
    def test_flight(self):
        self.assertAlmostEqual(projectile_height(0,.7),0)
        self.assertGreater(projectile_height(.5,.7),0)
        self.assertAlmostEqual(projectile_height(1,.7),0)
