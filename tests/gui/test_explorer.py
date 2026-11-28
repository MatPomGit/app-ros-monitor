"""Offscreen desktop integration against the actual installed lib-ros mock."""
import sys
import unittest
from pathlib import Path

from PySide6.QtWidgets import QApplication
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from ros_monitor_gui import Explorer


class ExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = Explorer()
        self.addCleanup(self.window.close)

    def test_mock_subscription_and_cleanup(self):
        w = self.window
        self.assertIsNone(w.ros)
        w.toggle_connection()
        self.assertEqual(w.topics.count(), 2)
        w.topics.setCurrentRow(0)
        w.start_subscription()
        w.poll()
        self.assertIn("Synthetic sample", w.preview.toPlainText())
        self.assertEqual(w.ros.health().subscriptions, 1)
        self.assertEqual(w.ros.health().messages_published, 0)
        w.stop_subscription()
        self.assertEqual(w.ros.health().subscriptions, 0)
        w.toggle_connection()
        self.assertIsNone(w.ros)
        self.assertFalse(w.timer.isActive())

    def test_numeric_plot_and_reset(self):
        w = self.window
        w.toggle_connection()
        w.topics.setCurrentRow(1)
        w.start_subscription()
        for _ in range(3):
            w.poll()
        self.assertEqual(len(w.telemetry.samples), 3)
        self.assertTrue(w.export.isEnabled())
        self.assertIn("received: 3", w.rate_label.text())
        self.assertEqual(len(w.curve.getData()[0]), 3)
        w.disconnect()
        self.assertIsNone(w.telemetry)
        self.assertFalse(w.export.isEnabled())

    def test_reconnect(self):
        w = self.window
        for _ in range(2):
            w.toggle_connection()
            self.assertEqual(w.topics.count(), 2)
            w.disconnect()
            self.assertEqual(w.topics.count(), 0)


if __name__ == "__main__":
    unittest.main()
