import unittest
import numpy as np
from argus_play.scenes3d import build_scene
from argus_play.arena import SPORTS
class SceneTests(unittest.TestCase):
    def test_ten_distinct_worlds(self):
        signatures=[]
        for sport in SPORTS:
            s=build_scene(sport)
            self.assertEqual(s.sport,sport)
            self.assertGreater(len(s.geometry),4)
            self.assertTrue(all(np.isfinite(v).all() and len(v)%3==0 for v in s.geometry.values()))
            signatures.append((s.width,s.length,len(s.geometry),sum(len(v) for v in s.geometry.values())))
        self.assertEqual(len(set(signatures)),10)
