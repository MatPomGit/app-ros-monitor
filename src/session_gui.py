"""Local session manager; all bag operations run in a separate process."""
import json
import os
from pathlib import Path
import signal
import sys
import tempfile
from time import monotonic

import pyqtgraph as pg
from PySide6.QtCore import QProcess, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QSpinBox, QPlainTextEdit, QFileDialog,
    QSlider)
from PySide6.QtCore import Qt

from session_analysis import load_series
from ros_sessions import selected_topics


class SessionManager(QWidget):
    def __init__(self):
        super().__init__()
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels)
        self.process.finished.connect(self.finished)
        self.process.started.connect(self.deliver_stop)
        self.process.errorOccurred.connect(self.process_error)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.readyReadStandardError.connect(self.read_error)
        self.output = bytearray()
        self.errors = bytearray()
        self.operation = None
        self.stop_requested = False
        self.stop_sent = False
        self.temp = None
        self.bag = None
        self.primary = self.secondary = None
        self.play_started = 0.0
        self.play_offset = 0.0
        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.advance)
        self.topics = QLineEdit("/imu /scan")
        self.domain = QSpinBox()
        self.domain.setRange(-1, 232)
        self.domain.setValue(-1)
        self.domain.setSpecialValueText("Environment")
        self.duration = QSpinBox()
        self.duration.setRange(1, 86400)
        self.duration.setValue(60)
        self.size = QSpinBox()
        self.size.setRange(1, 1048576)
        self.size.setValue(1024)
        self.start = QPushButton("Record new session")
        self.start.clicked.connect(self.choose_record)
        self.stop = QPushButton("Stop recording")
        self.stop.clicked.connect(self.stop_record)
        self.stop.setEnabled(False)
        self.open_bag = QPushButton("Open local bag")
        self.open_bag.clicked.connect(self.choose_bag)
        self.signal = QComboBox()
        self.field = QLineEdit("data")
        self.load_bag = QPushButton("Load signal")
        self.load_bag.clicked.connect(self.choose_signal)
        self.load_bag.setEnabled(False)
        self.load_csv = QPushButton("Open bag CSV")
        self.load_csv.clicked.connect(lambda: self.choose_csv(False))
        self.compare = QPushButton("Compare CSV")
        self.compare.clicked.connect(lambda: self.choose_csv(True))
        self.play = QPushButton("Play offline")
        self.play.clicked.connect(self.toggle_play)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 1000)
        self.slider.valueChanged.connect(self.seek)
        self.status = QPlainTextEdit(readOnly=True)
        self.status.setMaximumBlockCount(100)
        self.plot = pg.PlotWidget()
        self.plot.addLegend()
        self.plot.setLabel("bottom", "Elapsed bag time (each series starts at zero)", units="s")
        self.plot.setLabel("left", "Numeric value (source units)")
        self.plot.showGrid(x=True, y=True, alpha=0.25)
        self.curve_a = self.plot.plot(name="Primary", pen=pg.mkPen("#4da3ff", width=2))
        self.curve_b = self.plot.plot(name="Comparison", pen=pg.mkPen("#ed9c45", width=2))
        self.cursor = pg.InfiniteLine(pos=0, angle=90, movable=False)
        self.plot.addItem(self.cursor)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("ROS 2 sessions | offline replay never publishes to DDS"))
        for widgets in ((QLabel("Explicit topics"), self.topics),
                        (QLabel("Domain"), self.domain, QLabel("Seconds"), self.duration,
                         QLabel("MiB (soft)"), self.size, self.start, self.stop),
                        (self.open_bag, self.signal, QLabel("Field"), self.field, self.load_bag),
                        (self.load_csv, self.compare, self.play)):
            row = QHBoxLayout()
            for item in widgets:
                row.addWidget(item)
            layout.addLayout(row)
        layout.addWidget(self.plot, 4)
        layout.addWidget(self.slider)
        layout.addWidget(self.status, 1)
        self.set_busy(False)

    @property
    def busy(self):
        return self.operation is not None

    def set_busy(self, busy):
        for widget in (self.start, self.open_bag, self.load_csv, self.compare):
            widget.setEnabled(not busy)
        self.load_bag.setEnabled(not busy and self.bag is not None and self.signal.count() > 0)
        self.stop.setEnabled(busy and self.operation == "record" and not self.stop_requested)

    def launch(self, operation, args):
        if self.busy:
            return
        self.output.clear()
        self.errors.clear()
        self.operation = operation
        self.stop_requested = self.stop_sent = False
        self.set_busy(True)
        self.status.setPlainText(f"{operation}: running")
        script = str(Path(__file__).with_name("ros_sessions.py"))
        self.process.start(sys.executable, [script, *args])

    def read_output(self):
        self.output.extend(bytes(self.process.readAllStandardOutput()))
        if len(self.output) > 1024**2:
            del self.output[:-1024**2]

    def read_error(self):
        self.errors.extend(bytes(self.process.readAllStandardError()))
        if len(self.errors) > 65536:
            del self.errors[:-65536]

    def process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.operation = None
            self.set_busy(False)
            self.status.setPlainText(self.process.errorString())
            self.cleanup_temp()

    def choose_record(self):
        parent = QFileDialog.getExistingDirectory(self, "Choose authorized local parent directory")
        if not parent:
            return
        from datetime import datetime, timezone
        from uuid import uuid4
        name = "session-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
        try:
            topics = selected_topics(self.topics.text().split())
        except ValueError as exc:
            self.status.setPlainText(str(exc))
            return
        self.pending_session = Path(parent) / name
        args = ["record", str(self.pending_session), *topics, "--duration",
                str(self.duration.value()), "--max-mib", str(self.size.value())]
        if self.domain.value() >= 0:
            args += ["--domain-id", str(self.domain.value())]
        self.launch("record", args)

    def stop_record(self):
        if self.operation != "record":
            return
        self.stop_requested = True
        self.stop.setEnabled(False)
        self.status.setPlainText("Stopping; waiting for rosbag2 finalisation")
        self.deliver_stop()

    def deliver_stop(self):
        if (self.operation != "record" or not self.stop_requested
                or self.stop_sent or not self.process.processId()):
            return
        try:
            os.kill(self.process.processId(), signal.SIGINT)
            self.stop_sent = True
        except (OSError, AttributeError) as exc:
            self.status.setPlainText(str(exc))
            self.stop.setEnabled(True)

    def choose_bag(self):
        path = QFileDialog.getExistingDirectory(self, "Select finalized rosbag2 directory")
        if path:
            self.pending_bag = Path(path)
            self.launch("info", ["info", path])

    def choose_signal(self):
        if self.bag is None or self.busy:
            return
        self.cleanup_temp()
        self.temp = tempfile.TemporaryDirectory(prefix="ros-monitor-")
        path = str(Path(self.temp.name) / "signal.csv")
        self.launch("export", ["export", str(self.bag), self.signal.currentData(),
                                self.field.text().strip(), path, "--max-messages", "100000"])

    def choose_csv(self, comparison):
        path, _ = QFileDialog.getOpenFileName(self, "Open local bag CSV", "", "CSV (*.csv)")
        if path:
            self.load_csv_file(path, comparison)

    def load_csv_file(self, path, comparison=False):
        try:
            series = load_series(path)
            if comparison and (self.primary is None or not self.primary.compatible(series)):
                raise ValueError("Comparison requires the same ROS message type and field")
            self.timer.stop()
            self.play.setText("Play offline")
            if comparison:
                self.secondary = series
            else:
                self.primary, self.secondary = series, None
            self.curve_a.setData(self.primary.elapsed, self.primary.values)
            self.curve_b.setData(self.secondary.elapsed, self.secondary.values) if self.secondary else self.curve_b.setData([], [])
            self.slider.setValue(0)
            self.cursor.setPos(0)
            self.play_offset = 0.0
            result = {"primary": self.primary.summary()}
            if self.secondary:
                result["comparison"] = self.secondary.summary()
            self.status.setPlainText(json.dumps(result, indent=2))
            return True
        except (OSError, ValueError, TypeError) as exc:
            self.status.setPlainText(str(exc))
            return False

    def cleanup_temp(self):
        if self.temp is not None:
            self.temp.cleanup()
            self.temp = None

    def finished(self, code, exit_status):
        operation = self.operation
        self.read_output()
        self.read_error()
        self.operation = None
        try:
            if code != 0 or exit_status != QProcess.ExitStatus.NormalExit:
                raise RuntimeError(self.errors.decode(errors="replace")[-2000:] or f"Exit {code}")
            if operation == "record":
                # rosbag2 also writes console output; manifest is authoritative.
                result = json.loads((self.pending_session / "session.json").read_text())
                self.status.setPlainText(str(self.pending_session) + "\n" + json.dumps(result, indent=2))
            elif operation == "info":
                result = json.loads(self.output)
                self.bag = self.pending_bag
                self.signal.clear()
                for topic in result:
                    self.signal.addItem(topic["name"] + " | " + topic["type"], topic["name"])
                self.status.setPlainText(json.dumps(result, indent=2))
            elif operation == "export":
                result = json.loads(self.output)
                if self.load_csv_file(Path(self.temp.name) / "signal.csv"):
                    self.status.appendPlainText("Bag scan: " + json.dumps(result))
        except (OSError, ValueError, RuntimeError, TypeError) as exc:
            self.status.setPlainText(str(exc))
        finally:
            self.cleanup_temp()
            self.set_busy(False)

    def duration_s(self):
        return max((s.elapsed[-1] for s in (self.primary, self.secondary) if s), default=0)

    def seek(self, position):
        self.play_offset = self.duration_s() * position / 1000
        self.play_started = monotonic()
        self.cursor.setPos(self.play_offset)

    def toggle_play(self):
        if self.primary is None or self.duration_s() <= 0:
            return
        if self.timer.isActive():
            self.play_offset = min(self.duration_s(), self.play_offset + monotonic() - self.play_started)
            self.timer.stop()
            self.play.setText("Play offline")
        else:
            if self.play_offset >= self.duration_s():
                self.slider.setValue(0)
            self.play_started = monotonic()
            self.timer.start()
            self.play.setText("Pause")

    def advance(self):
        duration = self.duration_s()
        position = min(duration, self.play_offset + monotonic() - self.play_started)
        self.cursor.setPos(position)
        self.slider.blockSignals(True)
        self.slider.setValue(round(position / duration * 1000))
        self.slider.blockSignals(False)
        if position >= duration:
            self.timer.stop()
            self.play_offset = duration
            self.play.setText("Play offline")

    def shutdown(self):
        if self.busy:
            if self.operation == "record":
                self.stop_record()
            self.status.appendPlainText("Wait for the local operation to finish before closing.")
            return False
        self.timer.stop()
        self.cleanup_temp()
        return True
