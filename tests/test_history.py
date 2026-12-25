import tempfile
import unittest
from pathlib import Path
from argus_play.history import read_history, save_match

class HistoryTests(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'history.json'
            self.assertEqual(read_history(path), [])
            save_match('bowling', [9, 8], path)
            self.assertEqual(read_history(path), [{'game': 'bowling', 'scores': [9, 8]}])

    def test_corrupt_history_is_recovered(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'history.json'
            path.write_text('{bad', encoding='utf-8')
            self.assertEqual(read_history(path), [])
            save_match('golf', [30], path)
            self.assertEqual(len(read_history(path)), 1)
    def test_challenge_mode_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"history.json"
            save_match("golf",[200],path,mode="challenge")
            self.assertEqual(read_history(path)[0]["mode"],"challenge")
            self.assertFalse(path.with_suffix(".tmp").exists())
