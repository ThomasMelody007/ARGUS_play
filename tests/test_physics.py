import unittest
from argus_play.physics import Projectile

class PhysicsTests(unittest.TestCase):
    def test_frame_independence(self):
        a = Projectile(0, 0, 4, 10)
        b = Projectile(0, 0, 4, 10)
        a.step(1)
        for _ in range(10):
            b.step(.1)
        self.assertAlmostEqual(a.x, b.x)
        self.assertAlmostEqual(a.y, b.y)

    def test_landing(self):
        p = Projectile(0, 0, 4, 10)
        p.step(3)
        self.assertTrue(p.landed)

    def test_negative_time(self):
        with self.assertRaises(ValueError):
            Projectile(0, 0, 4, 10).step(-1)
