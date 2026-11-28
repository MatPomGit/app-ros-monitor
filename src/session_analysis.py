"""Bounded offline analysis of numeric ROS 2 bag exports."""
import csv
from dataclasses import dataclass
from math import isfinite
from statistics import mean, pstdev


@dataclass
class Series:
    topic: str
    kind: str
    field: str
    stamps: list[int]
    values: list[float]
    truncated: bool = False

    @property
    def elapsed(self):
        return [(stamp - self.stamps[0]) / 1e9 for stamp in self.stamps]

    def summary(self):
        return {"samples": len(self.values), "duration_s": self.elapsed[-1],
                "mean": mean(self.values), "std_population": pstdev(self.values),
                "min": min(self.values), "max": max(self.values),
                "truncated": self.truncated}

    def compatible(self, other):
        return (self.kind, self.field) == (other.kind, other.field)


def load_series(path, limit=10000):
    """Read one homogeneous bag CSV, preserving integer timestamps."""
    if not 0 < limit <= 100000:
        raise ValueError("Invalid sample limit")
    stamps, values = [], []
    identity = None
    truncated = False
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"topic", "message_type", "field", "bag_timestamp_ns", "value"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Expected numeric rosbag2 CSV export")
        for row in reader:
            if len(stamps) >= limit:
                truncated = True
                break
            key = tuple(row[name] for name in ("topic", "message_type", "field"))
            if identity is None:
                identity = key
            if key != identity:
                raise ValueError("CSV mixes different signals")
            stamp = int(row["bag_timestamp_ns"])
            value = float(row["value"])
            if stamp < 0 or (stamps and stamp < stamps[-1]) or not isfinite(value):
                raise ValueError("Invalid sample or non-monotonic bag timestamps")
            stamps.append(stamp)
            values.append(value)
    if not stamps:
        raise ValueError("No numeric samples")
    return Series(*identity, stamps, values, truncated)
