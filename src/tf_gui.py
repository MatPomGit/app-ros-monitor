"""Read-only XY trajectory and latest TF2 pose; independent of the UI executor."""
import json
from pathlib import Path
import sys
import os
import signal
from math import cos, sin, degrees

import pyqtgraph as pg
from PySide6.QtCore import QProcess
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QComboBox, QSpinBox

from device_profiles import frame_name
from tf_track import Track


class TransformView(QWidget):
    def __init__(self):
        super().__init__()
        self.process = QProcess(self)
        self.process.readyReadStandardOutput.connect(self.consume)
        self.process.readyReadStandardError.connect(self.consume_errors)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.error)
        self.pending = bytearray()
        self.errors = ""
        self.track = Track()
        self.backend = QComboBox()
        self.backend.addItems(["mock", "native"])
        self.domain = QSpinBox()
        self.domain.setRange(-1, 232)
        self.domain.setValue(-1)
        self.domain.setSpecialValueText("Environment")
        self.target = QLineEdit("map")
        self.source = QLineEdit("base_link")
        self.duration = QSpinBox()
        self.duration.setRange(1, 3600)
        self.duration.setValue(60)
        self.start = QPushButton("Start TF2 tracking")
        self.start.clicked.connect(self.launch)
        self.stop = QPushButton("Stop")
        self.stop.clicked.connect(self.stop_tracking)
        self.stop.setEnabled(False)
        self.status = QLabel("Idle | no connection")
        self.pose = QLabel("No transform")
        self.plot = pg.PlotWidget()
        self.plot.setAspectLocked(True)
        self.plot.setLabel("bottom", "X", units="m")
        self.plot.setLabel("left", "Y", units="m")
        self.plot.showGrid(x=True, y=True, alpha=0.25)
        self.curve = self.plot.plot(pen=pg.mkPen("#4da3ff", width=2), symbol="o", symbolSize=3)
        self.heading = self.plot.plot(pen=pg.mkPen("#ed9c45", width=3))
        layout = QVBoxLayout(self)
        for items in ((QLabel("Backend"), self.backend, QLabel("ROS domain"), self.domain),
                      (QLabel("Target"), self.target, QLabel("Source"), self.source,
                       QLabel("Seconds"), self.duration, self.start, self.stop)):
            row = QHBoxLayout()
            for item in items:
                row.addWidget(item)
            layout.addLayout(row)
        layout.addWidget(self.status)
        layout.addWidget(self.pose)
        layout.addWidget(self.plot)

    @property
    def busy(self):
        return self.process.state() != QProcess.ProcessState.NotRunning

    def controls(self, running):
        for widget in (self.backend, self.domain, self.target, self.source, self.duration, self.start):
            widget.setEnabled(not running)
        self.stop.setEnabled(running)

    def launch(self):
        if self.busy:
            return
        try:
            target, source = frame_name(self.target.text()), frame_name(self.source.text())
        except ValueError as exc:
            self.status.setText(str(exc))
            return
        self.track = Track()
        self.pending.clear()
        self.errors = ""
        self.curve.setData([], [])
        self.heading.setData([], [])
        self.pose.setText("No transform")
        self.controls(True)
        self.status.setText("Starting " + self.backend.currentText() + " TF2")
        self.process.start(sys.executable, [str(Path(__file__).with_name("tf_track.py")),
            "--backend", self.backend.currentText(), "--domain", str(self.domain.value()),
            "--target", target, "--source", source, "--duration", str(self.duration.value())])

    def apply_sample(self, value):
        self.track.append(value)
        x, y, z = value["xyz"]
        yaw = value["yaw_rad"]
        self.curve.setData(*self.track.xy())
        self.heading.setData([x, x + 0.2*cos(yaw)], [y, y + 0.2*sin(yaw)])
        self.pose.setText(f"x={x:.3f} m  y={y:.3f} m  z={z:.3f} m | yaw={degrees(yaw):.1f}°")
        self.status.setText(f"{self.backend.currentText()} | samples: {len(self.track.points)} | evicted: {self.track.evicted}")

    def consume(self):
        self.pending.extend(bytes(self.process.readAllStandardOutput()))
        while b"\n" in self.pending:
            line, _, self.pending = self.pending.partition(b"\n")
            try:
                item = json.loads(line)
                if "sample" in item:
                    self.apply_sample(item["sample"])
                else:
                    self.status.setText("Waiting for TF2; previous pose may be stale")
            except (ValueError, KeyError, TypeError):
                self.status.setText("Invalid TF2 worker output")
        if len(self.pending) > 65536:
            self.pending.clear()

    def consume_errors(self):
        self.errors = (self.errors + bytes(self.process.readAllStandardError()).decode(errors="replace"))[-2000:]

    def stop_tracking(self):
        if self.busy and self.process.processId():
            try:
                os.kill(self.process.processId(), signal.SIGINT)
                self.stop.setEnabled(False)
            except OSError as exc:
                self.status.setText(str(exc))

    def error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.controls(False)
            self.status.setText(self.process.errorString())

    def finished(self, code, exit_status):
        self.consume()
        self.consume_errors()
        self.controls(False)
        self.status.setText("Stopped | last pose is historical" if code == 0 else "TF2 failed: " + self.errors[-500:])

    def shutdown(self):
        if self.busy:
            self.stop_tracking()
            return False
        return True
