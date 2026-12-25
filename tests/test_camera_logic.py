"""Synthetic two-zone camera regression tests without camera hardware."""
import unittest
from unittest.mock import Mock
from argus_play.tracking import CameraTracker

class CameraLogicTests(unittest.TestCase):
    def test_failed_reads_raise_and_release(self):
        t=CameraTracker.__new__(CameraTracker)
        t.cap=Mock()
        t.cap.read.return_value=(False,None)
        t.failures=0
        m=Mock();t.models=[m]
        for _ in range(30): self.assertEqual(t.read(),[])
        with self.assertRaises(RuntimeError): t.read()
        t.close()
        m.close.assert_called_once()
        t.cap.release.assert_called_once()

    def test_split_zones_keep_independent_slots(self):
        import numpy as np
        from types import SimpleNamespace
        t=CameraTracker.__new__(CameraTracker)
        t.cap=Mock()
        frame=np.zeros((20,40,3),dtype=np.uint8)
        t.cap.read.return_value=(True,frame)
        t.cv2=Mock()
        t.cv2.flip.side_effect=lambda a,b:a.copy()
        t.cv2.cvtColor.side_effect=lambda a,b:a.copy()
        landmarks=[SimpleNamespace(x=.4,y=.4,visibility=1.) for _ in range(33)]
        landmarks[16]=SimpleNamespace(x=.6,y=.5,visibility=1.)
        first,second=Mock(),Mock()
        first.process.return_value=SimpleNamespace(pose_landmarks=SimpleNamespace(landmark=landmarks))
        second.process.return_value=SimpleNamespace(pose_landmarks=SimpleNamespace(landmark=landmarks))
        t.models=[first,second];t.mp=Mock()
        t.left=False;t.foot=False;t.failures=0
        poses=t.read()
        self.assertEqual([p.slot for p in poses],[0,1])
        self.assertEqual(first.process.call_args.args[0].shape,(20,20,3))
        second.process.return_value=SimpleNamespace(pose_landmarks=None)
        self.assertEqual([p.slot for p in t.read()],[0])

    def test_select_alternate_limb(self):
        from argus_play.tracking import PlayerPose,select_hand
        left=PlayerPose(.4,.4,.3,.6,left=True)
        right=PlayerPose(.4,.4,.6,.6,left=False,alternate=left)
        self.assertIs(select_hand(right,True),left)
        self.assertIs(select_hand(right,False),right)
        self.assertIsNone(select_hand(left,False))

    def test_detail_split_requests_full_models(self):
        import sys
        from unittest.mock import patch
        from types import SimpleNamespace
        cv=Mock();cv.VideoCapture.return_value.isOpened.return_value=True
        mp=Mock()
        with patch.dict(sys.modules,{"cv2":cv,"mediapipe":mp}):
            tracker=CameraTracker(split=True,quality="detail")
            self.assertEqual(mp.solutions.pose.Pose.call_count,2)
            self.assertEqual(mp.solutions.pose.Pose.call_args.kwargs["model_complexity"],1)
            tracker.close()
