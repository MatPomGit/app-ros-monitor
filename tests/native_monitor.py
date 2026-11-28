"""Native consumer test: synthetic ROS 2 Jazzy graph, data and TF2 through lib-ros."""
from pathlib import Path
import sys
from threading import Event, Thread
from time import monotonic

import rclpy
from rclpy.context import Context
from rclpy.executors import SingleThreadedExecutor
from geometry_msgs.msg import TransformStamped
from std_msgs.msg import Float64
from tf2_ros import StaticTransformBroadcaster
from lib_ros import RosClient, RosWriteDisabled

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ros_monitor import graph, health, inspect_message
from tf_track import sample
from telemetry import Telemetry


def main():
    domain = 84
    context = Context()
    rclpy.init(args=[], context=context, domain_id=domain)
    node = rclpy.create_node("monitor_synthetic_source", context=context)
    executor = SingleThreadedExecutor(context=context)
    executor.add_node(node)
    publisher = node.create_publisher(Float64, "/monitor_numeric", 10)
    timer = node.create_timer(0.05, lambda: publisher.publish(Float64(data=1.25)))
    broadcaster = StaticTransformBroadcaster(node)
    transform = TransformStamped()
    transform.header.stamp = node.get_clock().now().to_msg()
    transform.header.frame_id = "map"
    transform.child_frame_id = "base_link"
    transform.transform.translation.x = 2.0
    transform.transform.translation.y = 3.0
    transform.transform.rotation.w = 1.0
    broadcaster.sendTransform(transform)
    stop = Event()

    def spin():
        while not stop.is_set():
            executor.spin_once(timeout_sec=0.1)

    thread = Thread(target=spin)
    thread.start()
    try:
        with RosClient(domain_id=domain, allow_writes=False) as ros:
            deadline = monotonic() + 10
            while monotonic() < deadline:
                if any(t["name"] == "/monitor_numeric" for t in graph(ros)["topics"]):
                    break
                ros.spin_once(0.1)
            else:
                raise AssertionError("Synthetic topic not discovered")
            data = inspect_message(ros, "/monitor_numeric", "std_msgs/msg/Float64", 5, 10)
            assert "1.25" in data["representation"], data
            series = Telemetry("/monitor_numeric", "std_msgs/msg/Float64", "data")
            with ros.subscribe("/monitor_numeric", series.observe,
                               message_type="std_msgs/msg/Float64"):
                deadline = monotonic() + 5
                while series.total < 3 and monotonic() < deadline:
                    ros.spin_once(0.1)
            assert series.total >= 3 and all(v == 1.25 for _, _, v in series.samples)
            result = sample(ros, "map", "base_link", 10)
            assert result["xyz"] == [2.0, 3.0, 0.0], result
            assert result["yaw_rad"] == 0
            assert health(ros)["messages_published"] == 0
            try:
                ros.publish("/monitor_numeric", Float64(data=0.0))
            except RosWriteDisabled:
                pass
            else:
                raise AssertionError("Read-only guard failed")
    finally:
        stop.set()
        thread.join(timeout=5)
        executor.shutdown()
        node.destroy_node()
        context.try_shutdown()
    print("PASS: native application discovery, read, subscription, TF2 and write guard")


if __name__ == "__main__":
    main()
