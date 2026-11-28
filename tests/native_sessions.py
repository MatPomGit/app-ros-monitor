"""Native ROS 2 Jazzy synthetic recorder/reader integration (isolated CI only)."""
import csv
from pathlib import Path
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ros_sessions import record, describe, export_field


def main():
    with tempfile.TemporaryDirectory() as tmp:
        session = Path(tmp) / "session"
        env = os.environ.copy()
        env["ROS_DOMAIN_ID"] = "83"
        pub = subprocess.Popen([sys.executable, "-c", """
import rclpy
from std_msgs.msg import Float64
rclpy.init()
node = rclpy.create_node('synthetic_monitor_publisher')
publisher = node.create_publisher(Float64, '/monitor_test', 10)
def tick():
    publisher.publish(Float64(data=1.25))
node.create_timer(0.05, tick)
rclpy.spin(node)
"""], env=env)
        try:
            result = record(session, ["/monitor_test"], domain=83, duration=8)
            assert result["status"] == "complete", result
        finally:
            pub.terminate()
            pub.wait(timeout=10)
        bag = session / "bag"
        assert any(t["name"] == "/monitor_test" for t in describe(bag))
        out = Path(tmp) / "values.csv"
        result = export_field(bag, "/monitor_test", "data", out)
        assert result["written"] > 0, result
        with out.open(newline="") as handle:
            assert all(float(row["value"]) == 1.25 for row in csv.DictReader(handle))
        print("PASS: native ROS 2 bag record and offline CSV export")


if __name__ == "__main__":
    main()
