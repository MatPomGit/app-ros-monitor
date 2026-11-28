"""Read-only ROS 2 diagnostics for operators and developers."""
import argparse
from dataclasses import asdict
import json
import sys
from types import SimpleNamespace

from lib_ros import MockBackend, RosClient, RosError


def graph(ros):
    return {"topics": [asdict(item) for item in ros.topics()],
            "nodes": ros.nodes(),
            "services": [asdict(item) for item in ros.services()]}


def health(ros):
    return asdict(ros.health())


def pose(ros, target, source, timeout):
    value = ros.transform(target, source, timeout=timeout).transform
    t, q = value.translation, value.rotation
    return {"target": target, "source": source, "translation_m": [t.x, t.y, t.z],
            "quaternion_xyzw": [q.x, q.y, q.z, q.w]}


def inspect_message(ros, topic, message_type, timeout, qos):
    value = ros.read(topic, message_type=message_type, timeout=timeout, qos=qos)
    content = repr(value)
    return {"topic": topic, "representation": content[:2000],
            "truncated": len(content) > 2000}


def demo_backend():
    transform = SimpleNamespace(transform=SimpleNamespace(
        translation=SimpleNamespace(x=1.0, y=0.0, z=0.0),
        rotation=SimpleNamespace(x=0.0, y=0.0, z=0.0, w=1.0)))
    return MockBackend({"/demo": "std_msgs/msg/String",
                        "/demo/value": "std_msgs/msg/Float64"},
                       nodes=[("demo", "/")],
                       transforms={("map", "base_link", None): transform})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=("mock", "native"), default="mock")
    parser.add_argument("--domain-id", type=int)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("graph")
    commands.add_parser("health")
    tf = commands.add_parser("tf")
    tf.add_argument("target")
    tf.add_argument("source")
    tf.add_argument("--timeout", type=float, default=5.0)
    read = commands.add_parser("read")
    read.add_argument("topic")
    read.add_argument("--type")
    read.add_argument("--timeout", type=float, default=5.0)
    read.add_argument("--qos", choices=("default", "sensor_data"), default="default")
    args = parser.parse_args(argv)
    if args.backend == "mock" and args.command == "read":
        parser.error("read requires a native source; use graph, health or tf in mock mode")
    backend = demo_backend() if args.backend == "mock" else None
    try:
        with RosClient(backend=backend, node_name="ros_monitor",
                       domain_id=args.domain_id, allow_writes=False) as ros:
            if args.command == "graph":
                result = graph(ros)
            elif args.command == "health":
                result = health(ros)
            elif args.command == "tf":
                result = pose(ros, args.target, args.source, args.timeout)
            else:
                result = inspect_message(ros, args.topic, args.type, args.timeout,
                                         10 if args.qos == "default" else args.qos)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (RosError, ValueError, TypeError) as exc:
        print(f"ROS Monitor: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
