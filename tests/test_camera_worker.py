import unittest,time,threading
from argus_play.camera_worker import CameraWorker
from argus_play.calibration import Calibration
from argus_play.tracking import PlayerPose

class WorkerTests(unittest.TestCase):
    def test_worker_latest_packet_and_release(self):
        closed=threading.Event()
        class Fake:
            last_frame=None
            def __init__(self,*args): self.calls=0
            def read(self):
                self.calls+=1
                time.sleep(.01)
                return [PlayerPose(0,0,.2,0)]
            def close(self): closed.set()
        worker=CameraWorker(factory=Fake)
        try:
            deadline=time.monotonic()+1
            while not worker.snapshot() and time.monotonic()<deadline: time.sleep(.005)
            self.assertIsNotNone(worker.snapshot())
            first=worker.snapshot().sequence
            deadline=time.monotonic()+1
            while worker.snapshot().sequence<=first and time.monotonic()<deadline: time.sleep(.005)
            self.assertGreater(worker.snapshot().sequence,first)
        finally:
            self.assertTrue(worker.close())
        self.assertTrue(closed.is_set())
    def test_calibrate_median_and_two_slots(self):
        cal=Calibration([0,1],0)
        for i in range(7):
            result=cal.feed([PlayerPose(0,0,.10+i*.001,0,slot=0),PlayerPose(0,0,.2,0,slot=1)],i*.1)
        self.assertAlmostEqual(result[0],.103)
        self.assertAlmostEqual(result[1],.2)
    def test_calibration_rejects_missing_player(self):
        cal=Calibration([0,1],0)
        for i in range(7):
            result=cal.feed([PlayerPose(0,0,.1,0)],i*.1)
        self.assertEqual(result,{})

    def test_calibration_handles_body_scale_change(self):
        cal=Calibration([0],0)
        for i in range(7):
            scale=.2+i*.02
            result=cal.feed([PlayerPose(0,0,scale*.4,0,scale=scale)],i*.1)
        self.assertAlmostEqual(result[0]/cal.scales[0],.4)
