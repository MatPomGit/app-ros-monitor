"""Offscreen profile application and TF2 rendering."""
from pathlib import Path
import sys
import unittest
from PySide6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from ros_monitor_gui import Explorer
from device_profiles import DeviceProfile


class ProfileGuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_profile_does_not_connect(self):
        w = Explorer()
        self.addCleanup(w.close)
        w.apply_profile(DeviceProfile("Lab", "native", 21, "sensor_data", "data", ("/imu",)))
        self.assertIsNone(w.ros)
        self.assertFalse(w.sessions.busy)
        self.assertFalse(w.transforms.busy)
        self.assertEqual(w.domain.value(), 21)
        self.assertEqual(w.sessions.topics.text(), "/imu")
        self.assertEqual(w.transforms.domain.value(), 21)

    def test_track_render(self):
        w = Explorer()
        self.addCleanup(w.close)
        w.transforms.apply_sample({"xyz": [1, 2, 3], "yaw_rad": 0, "stamp_ns": 1})
        self.assertEqual(list(w.transforms.curve.getData()[0]), [1])
        self.assertIn("z=3.000", w.transforms.pose.text())
