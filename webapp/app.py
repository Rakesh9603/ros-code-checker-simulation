from flask import Flask, render_template, request
import subprocess
import os

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
LOG_FOLDER = "../simulation/logs"

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    logs = []

    if request.method == "POST":
        file = request.files["zipfile"]
        if file:
            path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(path)

            checker = subprocess.check_output(
                ["python3", "../checker/code_checker.py", path],
                stderr=subprocess.STDOUT
            ).decode()

            subprocess.call(
                ["python3", "../simulation/simulation_runner.py"]
            )

            if os.path.exists(LOG_FOLDER):
                logs = os.listdir(LOG_FOLDER)

            result = checker

    return render_template("index.html", result=result, logs=logs)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
