"""Offscreen session viewer without a native ROS runtime."""
from pathlib import Path
import sys
import tempfile
import unittest
from PySide6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from session_gui import SessionManager


class ViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_compare_and_replay(self):
        widget = SessionManager()
        self.addCleanup(widget.close)
        self.addCleanup(widget.shutdown)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "data.csv"
            p.write_text("topic,message_type,field,bag_timestamp_ns,value\n/a,t,x,1000000000,1\n/a,t,x,2000000000,2\n")
            self.assertTrue(widget.load_csv_file(p))
            self.assertTrue(widget.load_csv_file(p, True))
            self.assertEqual(len(widget.curve_b.getData()[0]), 2)
            widget.slider.setValue(500)
            self.assertAlmostEqual(widget.cursor.value(), 0.5)
            widget.toggle_play()
            self.assertTrue(widget.timer.isActive())
            widget.toggle_play()
            self.assertFalse(widget.timer.isActive())
