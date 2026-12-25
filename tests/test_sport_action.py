import unittest
from argus_play.sport_action import SportAction
from argus_play.tracking import PlayerPose
def pose(x=0,y=0,z=0):
    return PlayerPose(.5,.5,.5+x*.25,.5+y*.25,scale=.25,depth_relative=z*.25)
class SportActionTests(unittest.TestCase):
    def play(self,sport,axis,fps=30):
        a=SportAction();hits=[]
        for i in range(int(fps*.4)):
            a.update(sport,pose(),i/fps)
        for i in range(1,int(fps*.6)+1):
            v=i/(fps*.6)*1.25
            if sport in ("golf","archery"):v=1.5*(1-abs(2*i/(fps*.6)-1))
            p=pose(v,0) if axis=="side" else pose(0,-v)
            r=a.update(sport,p,.4+i/fps)
            if r is not None:hits.append(r)
        return hits
    def test_backswing_does_not_fire(self):
        a=SportAction()
        for i in range(12):a.update("golf",pose(),i/30)
        for i in range(1,15):self.assertIsNone(a.update("golf",pose(i*.08),.4+i/30))
    def test_side_sports_across_rates(self):
        for sport in ("golf","tennis","table tennis","archery","badminton","darts","boxing"):
            for fps in (15,30,60):
                with self.subTest(sport=sport,fps=fps):self.assertEqual(len(self.play(sport,"side",fps)),1)
    def test_upward_sports(self):
        for sport in ("bowling","football","basketball"):
            self.assertEqual(len(self.play(sport,"up")),1)
    def test_wrong_axis_and_idle(self):
        self.assertEqual(self.play("basketball","side"),[])
        a=SportAction()
        for i in range(100):self.assertIsNone(a.update("golf",pose(.01*(-1)**i),i/30))
    def test_spike_and_loss(self):
        a=SportAction()
        for i in range(12):a.update("golf",pose(),i/30)
        self.assertIsNone(a.update("golf",pose(3),.4))
        self.assertIsNone(a.update("golf",pose(),.43))
        self.assertIsNone(a.update("golf",pose(1),2.))
        self.assertEqual(a.phase,"Find a steady stance")
