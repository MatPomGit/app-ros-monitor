"""Explicit ROS 2 bag recording and offline inspection; never publishes a bag."""
import argparse
import csv
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import time

from telemetry import numeric_field


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def selected_topics(topics):
    result = list(dict.fromkeys(topics))
    if not result or any(not re.fullmatch(r"/[A-Za-z_][A-Za-z0-9_]*(/[A-Za-z_][A-Za-z0-9_]*)*", t)
                         for t in result):
        raise ValueError("Provide explicit absolute ROS 2 topic names")
    return result


@contextmanager
def cooperative_stop():
    """Signals request a stop, never interrupt finalisation a second time."""
    requested = False

    def request_stop(signum, frame):
        nonlocal requested
        requested = True

    previous = signal.signal(signal.SIGINT, request_stop)
    try:
        yield lambda: requested
    finally:
        signal.signal(signal.SIGINT, previous)


def record(session, topics, *, domain=None, duration=60, max_bytes=1024**3,
           should_stop=None):
    """Run native rosbag2 in a separate process group; interrupt for finalisation."""
    topics = selected_topics(topics)
    should_stop = should_stop or (lambda: False)
    if not math.isfinite(duration) or not 0 < duration <= 86400 or max_bytes <= 0:
        raise ValueError("Invalid recording duration or size limit")
    if domain is not None and not 0 <= domain <= 232:
        raise ValueError("Invalid ROS domain")
    executable = shutil.which("ros2")
    if not executable or os.name != "posix":
        raise RuntimeError("Recording requires a sourced ROS 2 installation on Linux")
    if should_stop():
        raise RuntimeError("Recording cancelled before launch")
    session = Path(session).absolute()
    session.mkdir(mode=0o700, parents=False, exist_ok=False)
    bag = session / "bag"
    env = os.environ.copy()
    if domain is not None:
        env["ROS_DOMAIN_ID"] = str(domain)
    meta = {"schema_version": 1, "topics": topics, "domain": env.get("ROS_DOMAIN_ID", "0"),
            "ros_distro": env.get("ROS_DISTRO"), "started_utc": utc_now(),
            "duration_limit_s": duration, "size_soft_limit_bytes": max_bytes,
            "storage": "sqlite3", "status": "starting"}
    manifest = session / "session.json"
    def save():
        temporary = session / "session.tmp"
        temporary.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        temporary.replace(manifest)
    save()
    child = None
    reason = "process_exit"
    forced = False
    try:
        # --topics is explicit; never use --all, --regex or shell expansion.
        command = [executable, "bag", "record", "--storage", "sqlite3",
                   "--output", str(bag), "--topics", *topics]
        child = subprocess.Popen(command, env=env, start_new_session=True)
        meta["status"] = "recording"
        save()
        deadline = time.monotonic() + duration
        while child.poll() is None:
            if should_stop():
                reason = "operator_stop"
                break
            if time.monotonic() >= deadline:
                reason = "duration_limit"
                break
            size = sum(p.stat().st_size for p in bag.rglob("*") if p.is_file())
            if size >= max_bytes:
                reason = "size_soft_limit"
                break
            time.sleep(0.1)
    except KeyboardInterrupt:
        reason = "operator_stop"
    except BaseException:
        reason = "error"
        raise
    finally:
        if child is not None and child.poll() is None:
            try:
                os.killpg(child.pid, signal.SIGINT)
            except ProcessLookupError:
                pass
            try:
                child.wait(timeout=15)
            except subprocess.TimeoutExpired:
                forced = True
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                child.wait()
        code = child.returncode if child is not None else None
        complete = (reason not in ("error", "process_exit") and not forced
                    and code == 0 and (bag / "metadata.yaml").is_file())
        meta.update(status="complete" if complete else "incomplete",
                    stopped_utc=utc_now(), stop_reason=reason, returncode=code)
        save()
    if meta["status"] != "complete":
        raise RuntimeError("Recording did not finalise cleanly; inspect session.json")
    return meta


def open_reader(bag):
    """Load rosbag2 only when requested; no ROS node or publisher is created."""
    from rosbag2_py import SequentialReader, StorageOptions, ConverterOptions
    bag = Path(bag)
    if not (bag / "metadata.yaml").is_file():
        raise ValueError("Expected a finalised rosbag2 directory")
    reader = SequentialReader()
    reader.open(StorageOptions(uri=str(bag), storage_id="sqlite3"),
                ConverterOptions("", ""))
    return reader


def describe(bag):
    reader = open_reader(bag)
    return [{"name": t.name, "type": t.type, "serialization": t.serialization_format}
            for t in reader.get_all_topics_and_types()]


def export_field(bag, topic, field, output, *, max_messages=100_000):
    """Stream selected scalar values to a new CSV; never publish or load the whole bag."""
    from rosidl_runtime_py.utilities import get_message
    from rclpy.serialization import deserialize_message
    selected_topics([topic])
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)*", field):
        raise ValueError("Invalid field path")
    if max_messages <= 0:
        raise ValueError("max_messages must be positive")
    reader = open_reader(bag)
    types = {t.name: t.type for t in reader.get_all_topics_and_types()}
    if topic not in types:
        raise ValueError("Topic not present in bag")
    cls = get_message(types[topic])
    scanned = written = invalid = 0
    with open(output, "x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("topic", "message_type", "field", "bag_timestamp_ns", "value"))
        while reader.has_next() and scanned < max_messages:
            name, payload, stamp = reader.read_next()
            scanned += 1
            if name != topic:
                continue
            value = numeric_field(deserialize_message(payload, cls), field)
            if value is None:
                invalid += 1
                continue
            writer.writerow((topic, types[topic], field, stamp, value))
            written += 1
    return {"scanned": scanned, "written": written, "invalid": invalid,
            "truncated": reader.has_next()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    rec = commands.add_parser("record")
    rec.add_argument("session")
    rec.add_argument("topics", nargs="+")
    rec.add_argument("--domain-id", type=int)
    rec.add_argument("--duration", type=float, default=60)
    rec.add_argument("--max-mib", type=int, default=1024)
    info = commands.add_parser("info")
    info.add_argument("bag")
    exp = commands.add_parser("export")
    exp.add_argument("bag")
    exp.add_argument("topic")
    exp.add_argument("field")
    exp.add_argument("output")
    exp.add_argument("--max-messages", type=int, default=100_000)
    args = parser.parse_args(argv)
    try:
        if args.command == "record":
            with cooperative_stop() as should_stop:
                result = record(args.session, args.topics, domain=args.domain_id,
                                duration=args.duration, max_bytes=args.max_mib * 1024**2,
                                should_stop=should_stop)
        elif args.command == "info":
            result = describe(args.bag)
        else:
            result = export_field(args.bag, args.topic, args.field, args.output,
                                  max_messages=args.max_messages)
        print(json.dumps(result, indent=2))
    except (OSError, RuntimeError, ValueError, ImportError) as exc:
        print(f"ROS 2 sessions: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
