"""Headless Gazebo Harmonic -> ROS 2 Jazzy -> lib-ros -> ROS Monitor."""
import json
import math
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
from time import monotonic, sleep

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lib_ros import RosClient, RosTimeout
from ros_monitor import graph, health
from ros_sessions import record, export_field
from telemetry import Telemetry
from tf_track import sample

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 87
ODOM = "/monitor_sim/odom"
IMU = "/monitor_sim/imu"
BRIDGE = ["ros2", "run", "ros_gz_bridge", "parameter_bridge",
          ODOM + "@nav_msgs/msg/Odometry[gz.msgs.Odometry",
          IMU + "@sensor_msgs/msg/Imu[gz.msgs.IMU",
          "/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V"]


def start(command):
    return subprocess.Popen(command, start_new_session=True,
                            stdout=sys.stderr, stderr=sys.stderr)


def stop(proc):
    if proc.poll() is not None:
        return
    os.killpg(proc.pid, signal.SIGINT)
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.wait(timeout=5)


def read_odom(ros, timeout=15):
    return ros.read(ODOM, message_type="nav_msgs/msg/Odometry",
                    qos="sensor_data", timeout=timeout)


def move():
    # Transport-only command in isolated simulator; no ROS command bridge.
    subprocess.run(["gz", "topic", "-t", "/monitor_sim/cmd_vel", "-m",
                    "gz.msgs.Twist", "-p", "linear: {x: 0.2}"], check=True, timeout=10)


def main():
    if os.environ.get("MONITOR_ISOLATED_SIM") != "1":
        raise RuntimeError("Run only inside the isolated simulation container")
    assert os.environ.get("ROS_DISTRO") == "jazzy"
    assert os.environ.get("ROS_DOMAIN_ID") == str(DOMAIN)
    sim = start(["gz", "sim", "-s", "-r", str(ROOT / "simulation/monitor_lab.sdf")])
    bridge = None
    try:
        bridge = start(BRIDGE)
        with RosClient(domain_id=DOMAIN, allow_writes=False) as ros:
            initial = read_odom(ros, 45)
            imu = ros.read(IMU, message_type="sensor_msgs/msg/Imu", qos="sensor_data", timeout=15)
            assert math.isfinite(imu.linear_acceleration.z)
            assert {ODOM, IMU}.issubset({t["name"] for t in graph(ros)["topics"]})
            series = Telemetry(ODOM, "nav_msgs/msg/Odometry", "pose.pose.position.x", capacity=2000)
            with ros.subscribe(ODOM, series.observe, message_type="nav_msgs/msg/Odometry", qos="sensor_data"):
                start_time = monotonic()
                next_command = start_time
                while monotonic() - start_time < 15:
                    if monotonic() >= next_command:
                        move()
                        next_command = monotonic() + 1
                    ros.spin_once(0.1)
                elapsed = monotonic() - start_time
            assert series.total >= 30, series.total
            assert series.invalid == 0
            assert max(v for _, _, v in series.samples) - min(v for _, _, v in series.samples) > 0.05
            tf = sample(ros, "monitor_odom", "monitor_base", 10)
            assert math.isfinite(tf["xyz"][0])
            assert health(ros)["messages_published"] == 0
            # Reuse the same client across a real bridge outage.
            stop(bridge)
            bridge = None
            try:
                read_odom(ros, 2)
            except RosTimeout:
                pass
            else:
                raise AssertionError("Expected read timeout while bridge is stopped")
            bridge = start(BRIDGE)
            read_odom(ros, 30)
            metrics = {"received": series.total, "elapsed_s": elapsed,
                       "callbacks_per_s": series.total / elapsed,
                       "peak_test_process_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                       "test_process_cpu_s": resource.getrusage(resource.RUSAGE_SELF).ru_utime +
                                             resource.getrusage(resource.RUSAGE_SELF).ru_stime}
            print(json.dumps(metrics), flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / "session"
            result = record(session, [ODOM, IMU], domain=DOMAIN, duration=8)
            assert result["status"] == "complete"
            result = export_field(session / "bag", ODOM, "pose.pose.position.x", Path(tmp) / "odom.csv")
            assert result["written"] > 0 and result["invalid"] == 0, result
        print("PASS: Gazebo Harmonic odometry, IMU, TF2, outage/recovery, rosbag2 and export")
    finally:
        if bridge is not None:
            stop(bridge)
        stop(sim)


if __name__ == "__main__":
    main()
