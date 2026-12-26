import unittest,tempfile,json
from pathlib import Path
from argus_play.settings import load_settings,save_settings

class SettingsTests(unittest.TestCase):
    def test_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"settings.json"
            p.write_text(json.dumps({"camera":999,"rounds":10,"left":"yes","difficulty":"hard"}))
            s=load_settings(p)
            self.assertEqual(s["camera"],0)
            self.assertEqual(s["rounds"],10)
            self.assertFalse(s["left"])
            save_settings(s,p)
            self.assertEqual(load_settings(p),s)

    def test_player_handedness(self):
        from argus_play.settings import DEFAULTS,player_left
        settings=DEFAULTS.copy();settings["hands"]=["left","right","default","default"];settings["left"]=True
        self.assertTrue(player_left(settings,0))
        self.assertFalse(player_left(settings,1))
        self.assertTrue(player_left(settings,2))

    def test_detail_camera_quality_persists(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"settings.json"
            p.write_text(json.dumps({"camera_quality":"detail"}))
            self.assertEqual(load_settings(p)["camera_quality"],"detail")

    def test_graphics_preference(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"settings.json"
            for value,expected in (("fast","fast"),("compatibility","compatibility"),("invalid","high")):
                path.write_text(json.dumps({"graphics":value}))
                self.assertEqual(load_settings(path)["graphics"],expected)
