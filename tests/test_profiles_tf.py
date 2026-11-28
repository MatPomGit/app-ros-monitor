"""Configuration and TF2 trajectory regression against real lib-ros mock."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from device_profiles import DeviceProfile
from tf_track import Track, sample
from lib_ros import RosClient
from ros_monitor import demo_backend


class ProfileTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "robot.json"
            profile = DeviceProfile("Lab", "native", 12, "sensor_data", "data", ("/scan", "/imu"))
            profile.save(path)
            self.assertEqual(profile, DeviceProfile.load(path))
            with self.assertRaises(FileExistsError):
                profile.save(path)

    def test_invalid_profile(self):
        for kwargs in ({"domain": True}, {"backend": "ros1"}, {"topics": ["--all"]},
                       {"target_frame": "/map"}, {"field": "__class__"}):
            with self.assertRaises(ValueError):
                DeviceProfile("Lab", **kwargs)

    def test_tf_mock_and_track(self):
        with RosClient(backend=demo_backend(), allow_writes=False) as ros:
            value = sample(ros, "map", "base_link", 0.1)
            self.assertEqual(value["xyz"], [1, 0, 0])
            self.assertEqual(value["yaw_rad"], 0)
        track = Track(2)
        for stamp in (1, 1, 2, 3):
            track.append({"xyz": [stamp, 0, 0], "stamp_ns": stamp})
        self.assertEqual(track.xy(), ([2, 3], [0, 0]))
        self.assertEqual(track.evicted, 1)
        track.append({"xyz": [0, 0, 0], "stamp_ns": 0})
        self.assertEqual(track.xy(), ([0], [0]))


if __name__ == "__main__":
    unittest.main()
