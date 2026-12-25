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
    def test_dynamic_geometry_and_camera_all_sports(self):
        from argus_play.scene_motion import dynamic_geometry,ball_position,camera_pose
        from argus_play.arena import Shot
        for sport in SPORTS:
            s=build_scene(sport)
            shot=Shot(sport,.65,.8,.65)
            start=ball_position(s,.65)
            shot.step(.7)
            end=ball_position(s,.65,shot)
            self.assertLess(end[2],start[2])
            self.assertTrue(all(np.isfinite(v).all() for v in dynamic_geometry(s,.65,.65,shot).values()))
            self.assertTrue(np.isfinite(camera_pose(s,shot)).all())
