import unittest
import numpy as np
from argus_play.mesh3d import box,sphere,cylinder,torus,transformed,beam,look_at,perspective
class MeshTests(unittest.TestCase):
    def test_primitives_have_finite_unit_normals(self):
        for mesh in (box(),sphere(),cylinder(),torus()):
            self.assertEqual(len(mesh.vertices)%3,0)
            self.assertTrue(np.isfinite(mesh.vertices).all())
            np.testing.assert_allclose(np.linalg.norm(mesh.vertices[:,3:],axis=1),1,atol=1e-5)
    def test_transform_bounds_and_normals(self):
        v=transformed(box(),(2,3,4),(2,4,6))
        np.testing.assert_allclose(v[:,:3].min(0),(1,1,1))
        np.testing.assert_allclose(v[:,:3].max(0),(3,5,7))
        np.testing.assert_allclose(np.linalg.norm(v[:,3:],axis=1),1,atol=1e-5)
    def test_beam_and_camera(self):
        v=beam((0,0,0),(0,2,0),.1)
        self.assertAlmostEqual(v[:,1].min(),0)
        self.assertAlmostEqual(v[:,1].max(),2)
        m=perspective(50,1.5)@look_at((0,2,5),(0,0,0))
        p=m@np.array((0,0,0,1))
        self.assertGreater(p[3],0)
        self.assertAlmostEqual(p[0]/p[3],0,places=5)
    def test_football_panels_on_sphere(self):
        from argus_play.football_mesh import football_panels
        pent,hexag=football_panels()
        self.assertGreater(len(hexag.vertices),len(pent.vertices))
        for mesh in (pent,hexag):
            np.testing.assert_allclose(np.linalg.norm(mesh.vertices[:,:3],axis=1),.505,atol=1e-5)
