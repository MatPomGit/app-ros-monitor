"""Sample TF2 through lib-ros in a dedicated local process; no robot writes."""
import argparse
import json
from math import atan2, isfinite, sqrt
from collections import deque
from time import monotonic, sleep

from lib_ros import RosClient, RosTimeout
from ros_monitor import demo_backend
from device_profiles import frame_name


def sample(ros, target, source, timeout):
    message = ros.transform(target, source, timeout=timeout)
    t, q = message.transform.translation, message.transform.rotation
    xyz = [float(t.x), float(t.y), float(t.z)]
    rotation = [float(q.x), float(q.y), float(q.z), float(q.w)]
    if not all(isfinite(x) for x in xyz + rotation):
        raise ValueError("Non-finite transform")
    norm = sqrt(sum(x*x for x in rotation))
    if not isfinite(norm) or norm < 1e-12:
        raise ValueError("Invalid quaternion")
    x, y, z, w = (v / norm for v in rotation)
    yaw = atan2(2*(w*z+x*y), 1-2*(y*y+z*z))
    stamp = getattr(getattr(message, "header", None), "stamp", None)
    return {"xyz": xyz, "quaternion_xyzw": rotation, "yaw_rad": yaw,
            "stamp_ns": None if stamp is None else int(stamp.sec)*10**9+int(stamp.nanosec)}


class Track:
    def __init__(self, capacity=2000):
        self.points = deque(maxlen=capacity)
        self.last_stamp = None
        self.evicted = 0

    def append(self, item):
        stamp = item["stamp_ns"]
        if stamp is not None and stamp == self.last_stamp:
            return False
        if stamp is not None and self.last_stamp is not None and stamp < self.last_stamp:
            self.points.clear()
            self.evicted = 0
        self.last_stamp = stamp
        if len(self.points) == self.points.maxlen:
            self.evicted += 1
        self.points.append(tuple(item["xyz"]))
        return True

    def xy(self):
        return ([p[0] for p in self.points], [p[1] for p in self.points])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=("mock", "native"), default="mock")
    parser.add_argument("--domain", type=int, default=-1)
    parser.add_argument("--target", default="map")
    parser.add_argument("--source", default="base_link")
    parser.add_argument("--duration", type=int, default=60)
    args = parser.parse_args()
    frame_name(args.target)
    frame_name(args.source)
    if not -1 <= args.domain <= 232 or not 1 <= args.duration <= 3600:
        parser.error("Invalid domain or duration")
    backend = demo_backend() if args.backend == "mock" else None
    with RosClient(backend=backend, node_name="ros_monitor_tf",
                   domain_id=None if args.domain < 0 else args.domain, allow_writes=False) as ros:
        deadline = monotonic() + args.duration
        while monotonic() < deadline:
            try:
                value = sample(ros, args.target, args.source, 0.25)
                print(json.dumps({"sample": value}, allow_nan=False), flush=True)
            except RosTimeout:
                print(json.dumps({"waiting": True}), flush=True)
            sleep(0.1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
