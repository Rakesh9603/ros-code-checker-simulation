#!/usr/bin/env python3

import zipfile
import os
import tempfile
import subprocess
import json
import re
import sys

# ------------------ Utility Functions ------------------

def extract_zip(zip_path):
    temp_dir = tempfile.mkdtemp()
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(temp_dir)
    return temp_dir

def find_ros_files(base_path):
    ros_files = {
        "package_xml": None,
        "build_file": None,
        "python_nodes": [],
        "cpp_nodes": []
    }

    for root, _, files in os.walk(base_path):
        for f in files:
            full_path = os.path.join(root, f)
            if f == "package.xml":
                ros_files["package_xml"] = full_path
            elif f in ["CMakeLists.txt", "setup.py"]:
                ros_files["build_file"] = full_path
            elif f.endswith(".py"):
                ros_files["python_nodes"].append(full_path)
            elif f.endswith(".cpp"):
                ros_files["cpp_nodes"].append(full_path)

    return ros_files

# ------------------ Syntax Checks ------------------

def check_python_syntax(py_file):
    result = subprocess.run(
        ["flake8", py_file],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return result.stdout.strip()

def check_cpp_syntax(cpp_file):
    result = subprocess.run(
        ["g++", "-fsyntax-only", cpp_file],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return result.stderr.strip()

# ------------------ ROS Pattern Detection ------------------

def detect_ros_entities(file_path):
    patterns = {
        "publisher": r"Publisher\(",
        "subscriber": r"Subscriber\(",
        "service": r"Service\(",
        "init_node": r"init_node\("
    }

    detected = []
    with open(file_path, "r", errors="ignore") as f:
        content = f.read()
        for name, pattern in patterns.items():
            if re.search(pattern, content):
                detected.append(name)

    return detected, content

# ------------------ Safety Heuristics ------------------

def safety_checks(code_text):
    issues = []

    if "while" in code_text and "sleep" not in code_text:
        issues.append("Infinite loop without rate.sleep() detected")

    joint_pattern = r"\[(\-?\d+\.?\d*)"
    joints = re.findall(joint_pattern, code_text)
    for j in joints:
        try:
            val = float(j)
            if abs(val) > 3.14:
                issues.append(f"Unsafe joint value detected: {val}")
        except ValueError:
            pass

    return issues

# ------------------ Main Checker Logic ------------------

def main(zip_file):
    report = {
        "errors": [],
        "warnings": [],
        "info": []
    }

    if not os.path.exists(zip_file):
        print("ZIP file does not exist")
        sys.exit(1)

    extracted = extract_zip(zip_file)
    ros_files = find_ros_files(extracted)

    if not ros_files["package_xml"]:
        report["errors"].append("package.xml missing")

    if not ros_files["build_file"]:
        report["errors"].append("Build file missing (CMakeLists.txt or setup.py)")

    # Python checks
    for py in ros_files["python_nodes"]:
        lint = check_python_syntax(py)
        if lint:
            report["warnings"].append(f"flake8 issues in {py}:\n{lint}")

        entities, content = detect_ros_entities(py)
        report["info"].append(f"{py} -> ROS entities: {entities}")

        safety_issues = safety_checks(content)
        for issue in safety_issues:
            report["warnings"].append(f"{py}: {issue}")

    # C++ checks
    for cpp in ros_files["cpp_nodes"]:
        cpp_err = check_cpp_syntax(cpp)
        if cpp_err:
            report["errors"].append(f"C++ syntax error in {cpp}:\n{cpp_err}")

        entities, content = detect_ros_entities(cpp)
        report["info"].append(f"{cpp} -> ROS entities: {entities}")

        safety_issues = safety_checks(content)
        for issue in safety_issues:
            report["warnings"].append(f"{cpp}: {issue}")

    print(json.dumps(report, indent=4))

# ------------------ Entry Point ------------------

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 code_checker.py <ros_package.zip>")
    else:
        main(sys.argv[1])

