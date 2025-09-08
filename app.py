import cv2
import threading
import argparse
from flask import Flask, render_template, Response, jsonify, request

# Try importing Arduino controller
try:
    from arduino_control import ArduinoController
    arduino = ArduinoController()
except ImportError:
    arduino = None
    print("⚠️ No Arduino found. Running in simulation mode.")

# Import People and Vehicle detectors
from detection import PeopleDetector, VehicleDetector

app = Flask(__name__)
mode = "AUTO"
traffic_signal = "RED"  # default signal

# Initialize cameras
detectors = {
    "people": PeopleDetector(0),   # Laptop camera
    "vehicle": VehicleDetector(0)  # External webcam (use 1 instead of 0 if needed)
}

# Frame generator for streaming
def gen_frames(detector, cam_id):
    global traffic_signal, mode
    while True:
        frame, count = detector.get_frame()

        # Update detector counts
        setattr(detectors[cam_id], "count", count)

        # --- Traffic Signal Logic ---
        if mode == "AUTO":
            people_count = getattr(detectors["people"], "count", 0)
            vehicle_count = getattr(detectors["vehicle"], "count", 0)

            if vehicle_count > people_count:
                traffic_signal = "GREEN"   # Vehicles go
            elif people_count >= vehicle_count and people_count > 0:
                traffic_signal = "RED"     # People go
            else:
                traffic_signal = "YELLOW"  # Idle state
        else:
            traffic_signal = mode  # Manual override

        # Send command to Arduino (if available)
        if arduino:
            arduino.send_command(traffic_signal)

        # Stream frames
        if frame is not None:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# Index route
@app.route("/")
def index():
    return render_template(
        "index.html",
        arduino_status=(arduino is not None and getattr(arduino, "port", None) is not None),
        cam_people=(detectors["people"].cap is not None),
        cam_vehicle=(detectors["vehicle"].cap is not None),
        mode=mode
    )

# Video feed route
@app.route("/video_feed/<cam_id>")
def video_feed(cam_id):
    if cam_id in detectors and detectors[cam_id].cap:
        return Response(gen_frames(detectors[cam_id], cam_id),
                        mimetype="multipart/x-mixed-replace; boundary=frame")
    return "Camera not available"

# Counts + Signal route
@app.route("/counts")
def counts():
    return jsonify({
        "people_count": getattr(detectors["people"], "count", 0),
        "vehicle_count": getattr(detectors["vehicle"], "count", 0),
        "traffic_signal": traffic_signal
    })

# Command route for manual/auto traffic control
@app.route("/command", methods=["POST"])
def command():
    global mode, traffic_signal
    data = request.get_json()
    mode = data.get("mode", "AUTO")

    # Manual override
    if mode in ["RED", "GREEN", "YELLOW"]:
        traffic_signal = mode

    if arduino:
        arduino.send_command(traffic_signal)

    return jsonify({"mode": mode, "traffic_signal": traffic_signal})

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    try:
        app.run(host="0.0.0.0", port=args.port, debug=True, threaded=True)
    except OSError:
        print(f"⚠️ Port {args.port} busy. Try another: python3 app.py --port=8000")
