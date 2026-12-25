import tempfile,unittest,math
from pathlib import Path
from argus_play.action_ai import GestureLibrary,Recognizer,make_template,features,profile_key,Demonstration
from argus_play.tracking import PlayerPose

def pose(t):
    return PlayerPose(0,0,.25*math.sin(t*math.pi),.25*(1-t),scale=.25,elbow_relative=(.1*math.sin(t*math.pi),.15*(1-t)))
def sample(duration=1.5):
    return [(i*duration/30,features(pose(i/30))) for i in range(31)]

class ActionAITests(unittest.TestCase):
    def test_learn_and_match(self):
        t=make_template(sample())
        self.assertIsNotNone(t)
        model=Recognizer()
        hits=[]
        for i in range(31):
            r=model.update("bowling",pose(i/30),i*1.5/30,[t]*3)
            if r is not None:hits.append(r)
        self.assertEqual(len(hits),1)
    def test_idle_and_untrained(self):
        t=make_template(sample())
        r=Recognizer()
        for i in range(60):
            self.assertIsNone(r.update("bowling",pose(0),i*.05,[t]*3))
        r=Recognizer()
        for i in range(31):
            self.assertIsNone(r.update("bowling",pose(i/30),i*.05,[t]))
    def test_loss_clears_partial_action(self):
        t=make_template(sample())
        r=Recognizer()
        for i in range(15):r.update("x",pose(i/30),i*.05,[t]*3)
        r.reset()
        for i in range(15,31):
            self.assertIsNone(r.update("x",pose(i/30),i*.05,[t]*3))
    def test_profile_persistence_and_delete(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"gestures.json"
            lib=GestureLibrary(p)
            key=profile_key("golf",False,0)
            for _ in range(3):lib.add(key,make_template(sample()))
            self.assertEqual(len(GestureLibrary(p).examples(key)),3)
            self.assertEqual(GestureLibrary(p).examples(profile_key("golf",True,0)),())
            lib.clear(key)
            self.assertEqual(GestureLibrary(p).examples(key),())
    def test_no_motion_rejected(self):
        self.assertIsNone(make_template([(i*.1,features(pose(0))) for i in range(20)]))
