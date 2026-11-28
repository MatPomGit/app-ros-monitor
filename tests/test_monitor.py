"""Integration checks with the installed lib-ros mock backend."""
import io
import json
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ros_monitor import main, inspect_message


class MonitorTests(unittest.TestCase):
    def invoke(self, *args):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            self.assertEqual(main(list(args)), 0)
        return json.loads(stdout.getvalue())

    def test_graph(self):
        result = self.invoke("graph")
        self.assertEqual(result["topics"][0]["name"], "/demo")
        self.assertEqual(result["nodes"], [["demo", "/"]])

    def test_health(self):
        result = self.invoke("health")
        self.assertEqual(result["backend"], "mock")
        self.assertEqual(result["messages_published"], 0)

    def test_tf(self):
        result = self.invoke("tf", "map", "base_link")
        self.assertEqual(result["translation_m"], [1, 0, 0])
        self.assertEqual(result["quaternion_xyzw"], [0, 0, 0, 1])

    def test_unknown_tf(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["tf", "map", "missing", "--timeout", "0"]), 1)

    def test_read_truncation(self):
        ros = Mock()
        ros.read.return_value = "x" * 3000
        result = inspect_message(ros, "/demo", "type", 1, 10)
        self.assertTrue(result["truncated"])
        self.assertEqual(len(result["representation"]), 2000)
        ros.read.assert_called_once_with("/demo", message_type="type", timeout=1, qos=10)


if __name__ == "__main__":
    unittest.main()
