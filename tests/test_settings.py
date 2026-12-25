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
