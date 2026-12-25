import unittest
from argus_play.session import Session

class SessionTests(unittest.TestCase):
    def test_party_round(self):
        s=Session("golf","party",1)
        for p in range(4):
            self.assertFalse(s.launch((p+1)%4,.5,.7))
            self.assertTrue(s.launch(p,s.target(p),.72))
            self.assertFalse(s.launch(p,.5,.7))
            s.update(2)
        self.assertTrue(s.finished)
        self.assertEqual(s.winner,[0,1,2,3])
    def test_split_independent(self):
        s=Session("bowling","split",1)
        self.assertTrue(s.launch(0,.5,1))
        self.assertTrue(s.launch(1,.5,1))
        s.update(2)
        self.assertEqual(s.scores,[10,10])
        self.assertTrue(s.finished)
    def test_cpu(self):
        s=Session("basketball","cpu",1)
        s.launch(0,s.target(0),.66)
        s.update(2)
        s.update(1)
        self.assertIn(1,s.shots)
        s.update(2)
        self.assertTrue(s.finished)
    def test_practice(self):
        s=Session("darts","practice",1)
        for _ in range(3):
            self.assertTrue(s.launch(0,.5,.5))
            s.update(2)
        self.assertFalse(s.finished)
