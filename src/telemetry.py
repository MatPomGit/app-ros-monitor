"""Bounded local monitoring of numeric ROS 2 fields and callback timing."""
from collections import deque
import csv
from math import isfinite
from numbers import Real
import re
from time import monotonic_ns, time_ns


def numeric_field(message, path):
    """Extract a finite scalar from an explicit dotted public field path."""
    value = message
    for part in path.split("."):
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", part):
            return None
        try:
            value = value[part] if isinstance(value, dict) else getattr(value, part)
        except (KeyError, AttributeError, TypeError):
            return None
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        value = float(value)
    except (ValueError, OverflowError):
        return None
    return value if isfinite(value) else None


class Telemetry:
    """One subscription, one field; keep only the latest capacity samples."""
    def __init__(self, topic, kind, field, capacity=2000):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)*", field):
            raise ValueError("Field must be a dotted public attribute path")
        self.topic, self.kind, self.field = topic, kind, field
        self.samples = deque(maxlen=capacity)
        self.arrivals = deque(maxlen=capacity)
        self.total = self.invalid = self.evicted = 0
        self.origin_ns = None
        self.window_ns = 5_000_000_000

    def observe(self, message, *, now_ns=None, wall_ns=None):
        now_ns = monotonic_ns() if now_ns is None else now_ns
        wall_ns = time_ns() if wall_ns is None else wall_ns
        if self.origin_ns is None:
            self.origin_ns = now_ns
        self.total += 1
        self.arrivals.append(now_ns)
        value = numeric_field(message, self.field)
        if value is None:
            self.invalid += 1
            return
        if len(self.samples) == self.samples.maxlen:
            self.evicted += 1
        self.samples.append((now_ns, wall_ns, value))

    def rate(self, now_ns=None):
        """Callback interval estimate within five seconds, not publisher rate."""
        now_ns = monotonic_ns() if now_ns is None else now_ns
        while self.arrivals and self.arrivals[0] < now_ns - self.window_ns:
            self.arrivals.popleft()
        if not self.arrivals:
            return 0.0 if self.total else None
        if len(self.arrivals) < 2:
            return None
        span = self.arrivals[-1] - self.arrivals[0]
        return (len(self.arrivals) - 1) * 1e9 / span if span > 0 else None

    def plot_data(self):
        return ([ (t - self.origin_ns) / 1e9 for t, _, _ in self.samples],
                [v for _, _, v in self.samples])

    def export_csv(self, path, backend):
        """Explicit snapshot export; never overwrite existing files."""
        with open(path, "x", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("backend", "topic", "message_type", "field",
                             "received_monotonic_ns", "received_wall_utc_ns", "value"))
            for mono, wall, value in self.samples:
                writer.writerow((backend, self.topic, self.kind, self.field, mono, wall, value))
