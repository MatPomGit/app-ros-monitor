"""Offline bag CSV signal contract."""
import csv
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from session_analysis import load_series


class AnalysisTests(unittest.TestCase):
    def test_integer_timestamps_and_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.csv"
            with p.open("w", newline="") as stream:
                w = csv.writer(stream)
                w.writerow(["topic", "message_type", "field", "bag_timestamp_ns", "value"])
                for i in range(3):
                    w.writerow(["/imu", "type", "x", 1700000000000000000 + i * 100000000, i])
            series = load_series(p, limit=2)
            self.assertEqual(series.elapsed, [0, 0.1])
            self.assertEqual(series.summary()["mean"], 0.5)
            self.assertTrue(series.truncated)
            self.assertTrue(series.compatible(load_series(p)))

    def test_mixed_and_invalid_series(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.csv"
            header = "topic,message_type,field,bag_timestamp_ns,value\n"
            for data in ("/a,t,x,2,1\n/b,t,x,3,2\n",
                         "/a,t,x,2,1\n/a,t,x,1,2\n",
                         "/a,t,x,2,nan\n", ""):
                p.write_text(header + data)
                with self.assertRaises(ValueError):
                    load_series(p)


if __name__ == "__main__":
    unittest.main()
