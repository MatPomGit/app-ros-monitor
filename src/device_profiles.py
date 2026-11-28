"""Explicit local ROS 2 configuration; profiles never initiate connections."""
from dataclasses import dataclass, asdict
import json
from pathlib import Path
import re

from ros_sessions import selected_topics


def frame_name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*(/[A-Za-z_][A-Za-z0-9_]*)*", value):
        raise ValueError("Invalid TF2 frame name (no leading slash)")
    return value


@dataclass(frozen=True)
class DeviceProfile:
    name: str
    backend: str = "mock"
    domain: int = -1
    qos: str = "default"
    field: str = "data"
    topics: tuple = ("/demo/value",)
    target_frame: str = "map"
    source_frame: str = "base_link"

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip() or len(self.name) > 100:
            raise ValueError("Profile name is required")
        if self.backend not in ("mock", "native") or type(self.domain) is not int or not -1 <= self.domain <= 232:
            raise ValueError("Invalid backend or ROS domain")
        if self.qos not in ("default", "sensor_data"):
            raise ValueError("Invalid QoS")
        if not isinstance(self.field, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)*", self.field):
            raise ValueError("Invalid numeric field path")
        if not isinstance(self.topics, (tuple, list)) or len(self.topics) > 100:
            raise ValueError("Invalid topic list")
        if any(not isinstance(t, str) for t in self.topics):
            raise ValueError("Topic names must be strings")
        object.__setattr__(self, "topics", tuple(selected_topics(self.topics)))
        frame_name(self.target_frame)
        frame_name(self.source_frame)

    def save(self, path):
        with open(path, "x", encoding="utf-8") as handle:
            json.dump({"schema_version": 1, **asdict(self)}, handle, indent=2)
            handle.write("\n")

    @classmethod
    def load(cls, path):
        with Path(path).open("rb") as handle:
            content = handle.read(65537)
        if len(content) > 65536:
            raise ValueError("Profile is too large")
        data = json.loads(content)
        if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data.pop("schema_version") != 1:
            raise ValueError("Unsupported profile schema")
        return cls(**data)
