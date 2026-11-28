"""Offline regression for recording boundaries and finalisation."""
import json
import signal
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ros_sessions import cooperative_stop, record, selected_topics


class SessionTests(unittest.TestCase):
    def test_explicit_topics(self):
        self.assertEqual(selected_topics(["/imu", "/imu", "/scan"]), ["/imu", "/scan"])
        for bad in ([], ["--all"], ["relative"], ["/scan;echo"], ["/a//b"]):
            with self.assertRaises(ValueError):
                selected_topics(bad)

    def test_existing_session_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp, patch("ros_sessions.shutil.which", return_value="/usr/bin/ros2"):
            with self.assertRaises(FileExistsError):
                record(tmp, ["/imu"])

    def test_record_duration_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "session"
            child = Mock(pid=123, returncode=0)
            child.poll.return_value = None
            def start(command, **kwargs):
                bag = session / "bag"
                bag.mkdir()
                (bag / "metadata.yaml").write_text("synthetic fixture")
                self.assertEqual(command[-3:], ["--topics", "/imu", "/scan"])
                self.assertTrue(kwargs["start_new_session"])
                self.assertEqual(kwargs["env"]["ROS_DOMAIN_ID"], "12")
                return child
            with patch("ros_sessions.shutil.which", return_value="/usr/bin/ros2"), \
                 patch("ros_sessions.subprocess.Popen", side_effect=start), \
                 patch("ros_sessions.os.killpg") as stop, \
                 patch("ros_sessions.time.monotonic", side_effect=[0, 2]):
                result = record(session, ["/imu", "/scan"], domain=12, duration=1)
            stop.assert_called_once()
            self.assertEqual(result["status"], "complete")
            self.assertEqual(json.loads((session / "session.json").read_text())["stop_reason"],
                             "duration_limit")

    def test_cooperative_signal_handler_is_idempotent(self):
        previous = signal.getsignal(signal.SIGINT)
        with cooperative_stop() as stopped:
            self.assertFalse(stopped())
            handler = signal.getsignal(signal.SIGINT)
            handler(signal.SIGINT, None)
            handler(signal.SIGINT, None)
            self.assertTrue(stopped())
        self.assertEqual(signal.getsignal(signal.SIGINT), previous)

    def test_operator_stop_finalises_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "session"
            child = Mock(pid=123, returncode=0)
            child.poll.return_value = None
            def start(*args, **kwargs):
                bag = session / "bag"
                bag.mkdir()
                (bag / "metadata.yaml").write_text("synthetic fixture")
                return child
            with patch("ros_sessions.shutil.which", return_value="/usr/bin/ros2"), \
                 patch("ros_sessions.subprocess.Popen", side_effect=start), \
                 patch("ros_sessions.os.killpg") as stop:
                result = record(session, ["/imu"], should_stop=Mock(side_effect=[False, True]))
            stop.assert_called_once_with(123, signal.SIGINT)
            self.assertEqual(result["stop_reason"], "operator_stop")
            self.assertEqual(result["status"], "complete")

    def test_early_exit_is_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "session"
            child = Mock(returncode=1)
            child.poll.return_value = 1
            with patch("ros_sessions.shutil.which", return_value="/usr/bin/ros2"), \
                 patch("ros_sessions.subprocess.Popen", return_value=child):
                with self.assertRaisesRegex(RuntimeError, "did not finalise"):
                    record(session, ["/imu"])
            self.assertEqual(json.loads((session / "session.json").read_text())["status"],
                             "incomplete")


if __name__ == "__main__":
    unittest.main()
