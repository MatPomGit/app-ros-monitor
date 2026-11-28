"""Tests for bounded acquisition and explicit local export."""
import csv
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from telemetry import Telemetry, numeric_field


class TelemetryTests(unittest.TestCase):
    def test_numeric_fields(self):
        msg = SimpleNamespace(vector=SimpleNamespace(x=2.5), bad=float("nan"))
        self.assertEqual(numeric_field(msg, "vector.x"), 2.5)
        for path in ("missing", "bad", "__class__", "vector"):
            self.assertIsNone(numeric_field(msg, path))
        self.assertIsNone(numeric_field({"data": True}, "data"))
        self.assertEqual(numeric_field({"data": 3}, "data"), 3)

    def test_rate_and_bounds(self):
        t = Telemetry("/imu", "type", "x", capacity=3)
        self.assertIsNone(t.rate(0))
        for i in range(4):
            t.observe({"x": i}, now_ns=i * 100_000_000, wall_ns=10+i)
        self.assertAlmostEqual(t.rate(300_000_000), 10)
        self.assertEqual(t.evicted, 1)
        self.assertEqual(t.plot_data()[1], [1, 2, 3])
        t.observe({"x": "not numeric"}, now_ns=400_000_000, wall_ns=14)
        self.assertEqual(t.invalid, 1)
        self.assertEqual(t.rate(6_000_000_000), 0)

    def test_csv_and_no_overwrite(self):
        t = Telemetry("/imu", "type", "x")
        t.observe({"x": 1.25}, now_ns=10, wall_ns=20)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "samples.csv"
            t.export_csv(path, "mock")
            with path.open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["value"], "1.25")
            self.assertEqual(rows[0]["received_monotonic_ns"], "10")
            self.assertEqual(rows[0]["backend"], "mock")
            with self.assertRaises(FileExistsError):
                t.export_csv(path, "mock")

    def test_invalid_field(self):
        with self.assertRaises(ValueError):
            Telemetry("/imu", "type", "__class__")


if __name__ == "__main__":
    unittest.main()
