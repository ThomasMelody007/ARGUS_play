"""Headless interaction tests exercise the actual desktop menu and match loop."""
import os
os.environ["SDL_VIDEODRIVER"]="dummy"
os.environ["SDL_AUDIODRIVER"]="dummy"
import unittest
from unittest.mock import patch
import pygame as pg
from argus_play.app import main
from argus_play.arena import SPORTS
from argus_play.settings import DEFAULTS

class UITests(unittest.TestCase):
    def run_events(self,events):
        batches=iter(events)
        with patch("argus_play.app.load_settings",return_value=DEFAULTS.copy()),patch("argus_play.app.read_history",return_value=[]),patch("argus_play.app.save_match"),patch("pygame.event.get",side_effect=lambda:next(batches,[])):
            main(max_frames=len(events)+1)

    def click(self,x,y):
        return pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(x,y))

    def key(self,key):
        return pg.event.Event(pg.KEYDOWN,key=key)

    def test_all_sports_launch_from_menu(self):
        for i,name in enumerate(SPORTS):
            with self.subTest(sport=name):
                self.run_events([[],[self.click(50+(i%5)*230,225+(i//5)*102)],[self.click(45,550)],[self.key(pg.K_SPACE)],[],[self.key(pg.K_ESCAPE)]])

    def test_all_modes(self):
        for i in range(6):
            with self.subTest(mode=i):
                self.run_events([[],[self.click(45+i*190,470)],[self.click(45,550)],[self.key(pg.K_SPACE),self.key(pg.K_RETURN)],[self.key(pg.K_p)],[self.key(pg.K_ESCAPE)]])

    def test_navigation(self):
        self.run_events([[],[self.click(210,110)],[self.click(350,110)],[self.click(45,110)]])

    def test_full_keyboard_match(self):
        # Advance the animation clock deterministically so every shot lands.
        ticks=type("FastClock",(),{"tick":lambda self,fps:100})()
        events=[[],[self.click(45,550)]]
        for _ in range(5):
            events.extend([[self.key(pg.K_SPACE)]]+[[] for _ in range(14)])
        batches=iter(events)
        with patch("argus_play.app.load_settings",return_value=DEFAULTS.copy()),patch("argus_play.app.read_history",return_value=[]),patch("argus_play.app.save_match") as saved,patch("pygame.event.get",side_effect=lambda:next(batches,[])),patch("pygame.time.Clock",return_value=ticks):
            main(max_frames=len(events)+1)
        saved.assert_called_once()
        self.assertEqual(saved.call_args.args[0],"bowling")
        self.assertEqual(len(saved.call_args.args[1]),1)

    def test_camera_packet_only_processed_once(self):
        import time
        from argus_play.camera_worker import CameraPacket
        from argus_play.tracking import PlayerPose
        from unittest.mock import Mock
        camera=Mock()
        now=time.monotonic()
        packets=iter([None,None,CameraPacket(1,now,(PlayerPose(.4,.4,.45,.6),))])
        fallback=CameraPacket(1,now,(PlayerPose(.4,.4,.45,.6),))
        camera.snapshot.side_effect=lambda:next(packets,fallback)
        with patch("argus_play.app.CameraWorker",return_value=camera),patch("argus_play.app.Motion.update",return_value=(.5,None)) as update:
            self.run_events([[],[self.click(45,550)],[self.key(pg.K_c)],[],[],[],[]])
        self.assertEqual(update.call_count,1)
        camera.close.assert_called_once()

    def test_stale_camera_packet_does_not_fire(self):
        import time
        from argus_play.camera_worker import CameraPacket
        from argus_play.tracking import PlayerPose
        from unittest.mock import Mock
        camera=Mock()
        camera.snapshot.return_value=CameraPacket(1,time.monotonic()-3,(PlayerPose(.4,.4,.8,.6),))
        with patch("argus_play.app.CameraWorker",return_value=camera),patch("argus_play.app.Motion.update") as update:
            self.run_events([[],[self.click(45,550)],[self.key(pg.K_c)],[],[]])
        update.assert_not_called()

    def test_motion_ai_navigation(self):
        self.run_events([[],[self.click(650,110)],[self.click(45,440)],[self.click(240,290)],[self.click(45,110)]])

    def test_trained_match_uses_learned_trigger_not_threshold(self):
        import time
        from argus_play.camera_worker import CameraPacket
        from argus_play.tracking import PlayerPose
        from unittest.mock import Mock
        for result in (None,.65):
            with self.subTest(result=result):
                camera=Mock()
                camera.snapshot.return_value=CameraPacket(1,time.monotonic(),(PlayerPose(.4,.4,.45,.6),))
                library=Mock()
                library.examples.return_value=[object()]*3
                with patch("argus_play.app.CameraWorker",return_value=camera),patch("argus_play.app.GestureLibrary",return_value=library),patch("argus_play.app.Motion.update",return_value=(.5,.9)),patch("argus_play.app.Recognizer.update",return_value=result) as model,patch("argus_play.app.Session.launch",return_value=True) as launch:
                    self.run_events([[],[self.click(45,550)],[self.key(pg.K_c)],[],[]])
                model.assert_called_once()
                self.assertEqual(launch.call_count,int(result is not None))

    def test_untrained_smart_motion_routes_to_game(self):
        import time
        from argus_play.camera_worker import CameraPacket
        from argus_play.tracking import PlayerPose
        from unittest.mock import Mock
        camera=Mock()
        camera.snapshot.return_value=CameraPacket(1,time.monotonic(),(PlayerPose(.4,.4,.45,.6),))
        library=Mock();library.examples.return_value=[]
        with patch("argus_play.app.CameraWorker",return_value=camera),patch("argus_play.app.GestureLibrary",return_value=library),patch("argus_play.app.Motion.update",return_value=(.5,.9)),patch("argus_play.app.SportAction.update",return_value=None) as smart,patch("argus_play.app.Session.launch") as launch:
            self.run_events([[],[self.click(45,550)],[self.key(pg.K_c)],[],[]])
        smart.assert_called_once()
        launch.assert_not_called()

    def test_real_smart_classifier_launches_from_synthetic_camera(self):
        from argus_play.camera_worker import CameraPacket
        from argus_play.tracking import PlayerPose
        from unittest.mock import Mock
        camera=Mock();library=Mock();library.examples.return_value=[]
        i=0;now=100.
        def snapshot():
            nonlocal i,now
            i+=1;now=100+i/30
            y=.15 if i<=14 else .15-min(.30,(i-14)*.018)
            return CameraPacket(i,now,(PlayerPose(.5,.5,.5,.5+y,scale=.25),),fps=30)
        camera.snapshot.side_effect=snapshot
        with patch("argus_play.app.CameraWorker",return_value=camera),patch("argus_play.app.GestureLibrary",return_value=library),patch("argus_play.app.time.monotonic",side_effect=lambda:now),patch("argus_play.app.Session.launch",return_value=True) as launch:
            self.run_events([[],[self.click(45,550)],[self.key(pg.K_c)]]+[[]]*40)
        launch.assert_called_once()

    def test_challenge_menu_launch(self):
        self.run_events([[],[self.click(890,550)],[self.key(pg.K_SPACE)],[],[self.key(pg.K_ESCAPE)]])

    def test_future_camera_packet_is_ignored(self):
        import time
        from argus_play.camera_worker import CameraPacket
        from argus_play.tracking import PlayerPose
        from unittest.mock import Mock
        camera=Mock()
        camera.snapshot.return_value=CameraPacket(1,time.monotonic()+10,(PlayerPose(.4,.4,.8,.6),))
        with patch("argus_play.app.CameraWorker",return_value=camera),patch("argus_play.app.Motion.update") as update:
            self.run_events([[],[self.click(45,550)],[self.key(pg.K_c)],[],[]])
        update.assert_not_called()
