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
