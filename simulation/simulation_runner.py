#!/usr/bin/env python3

import subprocess
import time
import os

def run_simulation():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base_dir, "logs")
    os.makedirs(log_dir, exist_ok=True)

    print("[INFO] Starting ROS master...")
    roscore = subprocess.Popen(["roscore"])
    time.sleep(5)

    print("[INFO] Loading UR5 description (no Gazebo physics)...")
    ur5 = subprocess.Popen(
        ["roslaunch", "ur_description", "load_ur5.launch"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    time.sleep(5)

    print("[INFO] Capturing ROS topics...")
    with open(os.path.join(log_dir, "ros_topics.log"), "w") as f:
        subprocess.call(["rostopic", "list"], stdout=f)

    print("[INFO] Capturing ROS nodes...")
    with open(os.path.join(log_dir, "ros_nodes.log"), "w") as f:
        subprocess.call(["rosnode", "list"], stdout=f)

    print("[INFO] Shutting down...")
    ur5.terminate()
    roscore.terminate()

    print("[SUCCESS] Simulation pipeline completed (headless-safe)")

if __name__ == "__main__":
    run_simulation()

