"""ROS 2 Explorer: local, read-only desktop application."""
import argparse
import json
import sys
from types import SimpleNamespace

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QMainWindow, QPlainTextEdit, QPushButton, QSpinBox, QSplitter, QTabWidget,
    QVBoxLayout, QWidget,
)
from lib_ros import RosClient
from ros_monitor import demo_backend, graph, health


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
        self.backend_choice = QComboBox()
        self.backend_choice.addItems(["mock", "native"])
        self.domain = QSpinBox()
        self.domain.setRange(-1, 232)
        self.domain.setSpecialValueText("Environment")
        self.domain.setValue(-1)
        self.connect_button = QPushButton("Connect")
        self.connect_button.clicked.connect(self.toggle_connection)
        self.connection = QLabel("Disconnected")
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
        controls = QHBoxLayout()
        for widget in (QLabel("QoS"), self.qos, self.watch, self.stop):
            controls.addWidget(widget)
        left = QTabWidget()
        left.addTab(self.topics, "Topics")
        left.addTab(self.nodes, "Nodes")
        left.addTab(self.services, "Services")
        right = QWidget()
        layout = QVBoxLayout(right)
        layout.addLayout(controls)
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
        layout.addWidget(splitter)
        self.setCentralWidget(root)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.poll)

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
            self.subscription = self.ros.subscribe(
                topic, self.on_message, message_type=kind,
                qos=10 if self.qos.currentText() == "default" else "sensor_data")
            self.preview.setPlainText(f"Waiting for {topic} ...")
            self.stop.setEnabled(True)
        except Exception as exc:
            self.preview.setPlainText(f"Subscription error: {exc}")

    def on_message(self, message):
        content = repr(message)
        self.preview.setPlainText(content[:2000] + ("\n[truncated]" if len(content) > 2000 else ""))

    def stop_subscription(self):
        if self.subscription is not None:
            handle, self.subscription = self.subscription, None
            handle.close()
        self.stop.setEnabled(False)

    def poll(self):
        if self.ros is None:
            return
        try:
            if self.backend is not None and self.subscription is not None:
                self.demo_count += 1
                self.backend.emit("/demo", SimpleNamespace(data=f"Synthetic sample {self.demo_count}"))
            self.ros.spin_once(0)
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
