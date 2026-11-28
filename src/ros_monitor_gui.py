"""ROS 2 Explorer: local, read-only desktop application."""
import argparse
import json
from math import sin
import sys
from types import SimpleNamespace

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem,
    QMainWindow, QPlainTextEdit, QPushButton, QSpinBox, QSplitter, QTabWidget,
    QVBoxLayout, QWidget,
)
import pyqtgraph as pg
from lib_ros import RosClient
from ros_monitor import demo_backend, graph, health
from telemetry import Telemetry
from session_gui import SessionManager
from device_profiles import DeviceProfile
from tf_gui import TransformView


class Explorer(QMainWindow):
    """Owns the client on the UI thread; polling never waits for a ROS message."""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ROS 2 Monitor | Explorer")
        self.resize(960, 600)
        self.ros = None
        self.backend = None
        self.subscription = None
        self.signature = ()
        self.tick_count = 0
        self.demo_count = 0
        self.telemetry = None
        self.capture_backend = None
        self.latest_preview = None
        self.backend_choice = QComboBox()
        self.backend_choice.addItems(["mock", "native"])
        self.domain = QSpinBox()
        self.domain.setRange(-1, 232)
        self.domain.setSpecialValueText("Environment")
        self.domain.setValue(-1)
        self.connect_button = QPushButton("Connect")
        self.connect_button.clicked.connect(self.toggle_connection)
        self.connection = QLabel("Disconnected")
        self.profile_name = QLineEdit("Local robot")
        self.profile_name.setMaximumWidth(140)
        self.load_profile_button = QPushButton("Load profile")
        self.load_profile_button.clicked.connect(self.load_profile)
        self.save_profile_button = QPushButton("Save profile")
        self.save_profile_button.clicked.connect(self.save_profile)
        bar = QHBoxLayout()
        for widget in (QLabel("Backend"), self.backend_choice, QLabel("ROS domain"),
                       self.domain, self.connect_button, self.connection):
            bar.addWidget(widget)
        self.topics = QListWidget()
        self.nodes = QPlainTextEdit(readOnly=True)
        self.services = QPlainTextEdit(readOnly=True)
        self.diagnostics = QPlainTextEdit(readOnly=True)
        self.preview = QPlainTextEdit(readOnly=True)
        self.preview.setPlaceholderText("Select a topic and start a subscription.")
        self.qos = QComboBox()
        self.qos.addItems(["default", "sensor_data"])
        self.watch = QPushButton("Subscribe")
        self.watch.setEnabled(False)
        self.watch.clicked.connect(self.start_subscription)
        self.stop = QPushButton("Stop")
        self.stop.setEnabled(False)
        self.stop.clicked.connect(self.stop_subscription)
        self.field = QLineEdit("data")
        self.field.setPlaceholderText("e.g. linear_acceleration.x")
        self.rate_label = QLabel("Callback rate: n/a")
        self.export = QPushButton("Export CSV snapshot")
        self.export.setEnabled(False)
        self.export.clicked.connect(self.export_snapshot)
        self.plot = pg.PlotWidget()
        self.plot.setLabel("bottom", "Local elapsed time", units="s")
        self.plot.setLabel("left", "Numeric field (source units)")
        self.plot.showGrid(x=True, y=True, alpha=0.25)
        self.curve = self.plot.plot(pen=pg.mkPen("#4da3ff", width=2))
        controls = QHBoxLayout()
        for widget in (QLabel("QoS"), self.qos, QLabel("Field"), self.field, self.watch, self.stop):
            controls.addWidget(widget)
        left = QTabWidget()
        left.addTab(self.topics, "Topics")
        left.addTab(self.nodes, "Nodes")
        left.addTab(self.services, "Services")
        right = QWidget()
        layout = QVBoxLayout(right)
        layout.addLayout(controls)
        layout.addWidget(self.rate_label)
        layout.addWidget(self.plot, 3)
        layout.addWidget(self.export)
        layout.addWidget(self.preview, 2)
        layout.addWidget(QLabel("Local health (not DDS loss or connectivity proof)"))
        layout.addWidget(self.diagnostics, 1)
        splitter = QSplitter()
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([350, 610])
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.addLayout(bar)
        profiles = QHBoxLayout()
        for widget in (QLabel("Profile"), self.profile_name, self.load_profile_button, self.save_profile_button):
            profiles.addWidget(widget)
        layout.addLayout(profiles)
        layout.addWidget(splitter)
        self.sessions = SessionManager()
        self.transforms = TransformView()
        self.main_tabs = QTabWidget()
        self.main_tabs.addTab(root, "Explorer")
        self.main_tabs.addTab(self.sessions, "Sessions")
        self.main_tabs.addTab(self.transforms, "TF2 / Trajectory")
        self.setCentralWidget(self.main_tabs)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.poll)

    def apply_profile(self, profile):
        if self.ros is not None or self.sessions.busy or self.transforms.busy:
            raise ValueError("Disconnect and stop active operations before applying a profile")
        self.profile_name.setText(profile.name)
        self.backend_choice.setCurrentText(profile.backend)
        self.domain.setValue(profile.domain)
        self.qos.setCurrentText(profile.qos)
        self.field.setText(profile.field)
        self.sessions.domain.setValue(profile.domain)
        self.sessions.topics.setText(" ".join(profile.topics))
        self.transforms.backend.setCurrentText(profile.backend)
        self.transforms.domain.setValue(profile.domain)
        self.transforms.target.setText(profile.target_frame)
        self.transforms.source.setText(profile.source_frame)

    def load_profile(self):
        path, _ = QFileDialog.getOpenFileName(self, "Load local robot profile", "", "JSON (*.json)")
        if path:
            try:
                self.apply_profile(DeviceProfile.load(path))
                self.statusBar().showMessage("Profile applied; no connection started", 5000)
            except (OSError, ValueError, TypeError) as exc:
                self.statusBar().showMessage(str(exc), 5000)

    def save_profile(self):
        try:
            profile = DeviceProfile(self.profile_name.text(), self.backend_choice.currentText(),
                self.domain.value(), self.qos.currentText(), self.field.text().strip(),
                tuple(self.sessions.topics.text().split()), self.transforms.target.text(),
                self.transforms.source.text())
            path, _ = QFileDialog.getSaveFileName(self, "Save new local profile", "", "JSON (*.json)")
            if path:
                profile.save(path)
                self.statusBar().showMessage("Profile saved", 5000)
        except (OSError, ValueError, TypeError) as exc:
            self.statusBar().showMessage(str(exc), 5000)

    def toggle_connection(self):
        if self.ros is not None:
            self.disconnect()
            return
        try:
            self.backend = demo_backend() if self.backend_choice.currentText() == "mock" else None
            self.ros = RosClient(backend=self.backend, node_name="ros_monitor_gui",
                                 domain_id=None if self.domain.value() == -1 else self.domain.value(),
                                 allow_writes=False)
            self.connect_button.setText("Disconnect")
            self.backend_choice.setEnabled(False)
            self.domain.setEnabled(False)
            self.watch.setEnabled(True)
            self.connection.setText("Mock session" if self.backend is not None else "ROS 2 session")
            self.tick_count = 0
            self.refresh_graph()
            self.timer.start()
        except Exception as exc:
            self.disconnect()
            self.connection.setText(f"Error: {exc}")

    def refresh_graph(self):
        snapshot = graph(self.ros)
        pairs = tuple((item["name"], kind) for item in snapshot["topics"]
                      for kind in item["types"])
        if pairs != self.signature:
            selected = self.topics.currentItem()
            previous = selected.data(Qt.ItemDataRole.UserRole) if selected else None
            self.topics.clear()
            for pair in pairs:
                item = QListWidgetItem(f"{pair[0]}  |  {pair[1]}")
                item.setData(Qt.ItemDataRole.UserRole, pair)
                self.topics.addItem(item)
                if pair == previous:
                    self.topics.setCurrentItem(item)
            self.signature = pairs
        self.nodes.setPlainText(json.dumps(snapshot["nodes"], indent=2))
        self.services.setPlainText(json.dumps(snapshot["services"], indent=2))
        self.diagnostics.setPlainText(json.dumps(health(self.ros), indent=2))

    def start_subscription(self):
        item = self.topics.currentItem()
        if self.ros is None or item is None:
            return
        self.stop_subscription()
        topic, kind = item.data(Qt.ItemDataRole.UserRole)
        try:
            self.telemetry = Telemetry(topic, kind, self.field.text().strip())
            self.capture_backend = self.backend_choice.currentText()
            self.latest_preview = None
            self.curve.setData([], [])
            self.export.setEnabled(False)
            self.field.setEnabled(False)
            self.subscription = self.ros.subscribe(
                topic, self.on_message, message_type=kind,
                qos=10 if self.qos.currentText() == "default" else "sensor_data")
            self.preview.setPlainText(f"Waiting for {topic} ...")
            self.stop.setEnabled(True)
        except Exception as exc:
            self.field.setEnabled(True)
            self.preview.setPlainText(f"Subscription error: {exc}")

    def on_message(self, message):
        content = repr(message)
        self.latest_preview = content[:2000] + ("\n[truncated]" if len(content) > 2000 else "")
        if self.telemetry is not None:
            self.telemetry.observe(message)

    def stop_subscription(self):
        if self.subscription is not None:
            handle, self.subscription = self.subscription, None
            handle.close()
        self.stop.setEnabled(False)
        self.field.setEnabled(True)

    def render_telemetry(self):
        if self.telemetry is None:
            return
        series = self.telemetry
        rate = series.rate()
        text = "n/a" if rate is None else f"{rate:.1f} Hz"
        self.rate_label.setText(f"Callback rate: {text} | received: {series.total} | "
                                f"invalid field: {series.invalid} | evicted: {series.evicted}")
        self.curve.setData(*series.plot_data())
        self.export.setEnabled(bool(series.samples))
        if self.latest_preview is not None:
            self.preview.setPlainText(self.latest_preview)
            self.latest_preview = None

    def export_snapshot(self):
        if self.telemetry is None or not self.telemetry.samples:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export local numeric snapshot", "", "CSV (*.csv)")
        if not path:
            return
        try:
            self.telemetry.export_csv(path, self.capture_backend)
            self.statusBar().showMessage("Local CSV snapshot exported", 5000)
        except OSError as exc:
            self.statusBar().showMessage(f"Export failed: {exc}", 5000)

    def poll(self):
        if self.ros is None:
            return
        try:
            if self.backend is not None and self.subscription is not None:
                self.demo_count += 1
                self.backend.emit("/demo", SimpleNamespace(data=f"Synthetic sample {self.demo_count}"))
                self.backend.emit("/demo/value", SimpleNamespace(data=sin(self.demo_count / 10)))
            # Bound executor work per timer tick; never block waiting for messages.
            for _ in range(16):
                self.ros.spin_once(0)
            self.render_telemetry()
            self.tick_count += 1
            if self.tick_count % 10 == 0:
                self.refresh_graph()
        except Exception as exc:
            self.disconnect()
            self.connection.setText(f"Error: {exc}")

    def disconnect(self):
        self.timer.stop()
        try:
            self.stop_subscription()
        except Exception as exc:
            self.preview.setPlainText(f"Cleanup error: {exc}")
        finally:
            if self.ros is not None:
                try:
                    self.ros.close()
                except Exception as exc:
                    self.preview.setPlainText(f"Cleanup error: {exc}")
            self.ros = self.backend = None
        self.signature = ()
        self.telemetry = self.capture_backend = self.latest_preview = None
        self.curve.setData([], [])
        self.preview.clear()
        self.rate_label.setText("Callback rate: n/a")
        self.export.setEnabled(False)
        self.field.setEnabled(True)
        self.topics.clear()
        for pane in (self.nodes, self.services, self.diagnostics):
            pane.clear()
        self.connect_button.setText("Connect")
        self.connection.setText("Disconnected")
        self.backend_choice.setEnabled(True)
        self.domain.setEnabled(True)
        self.watch.setEnabled(False)
        self.stop.setEnabled(False)

    def closeEvent(self, event):
        if not self.sessions.shutdown() or not self.transforms.shutdown():
            event.ignore()
            return
        self.disconnect()
        super().closeEvent(event)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=("mock", "native"), default="mock")
    args = parser.parse_args(argv)
    app = QApplication(sys.argv[:1])
    window = Explorer()
    window.backend_choice.setCurrentText(args.backend)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
