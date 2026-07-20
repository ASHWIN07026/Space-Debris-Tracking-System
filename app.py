"""
Space Debris Tracking System - Defense Subsystem
Real-time object detection using YOLOv5 (free, open-source, pre-trained, no API key).
"""
from flask import Flask, render_template, jsonify, request, Response
import cv2
from ultralytics import YOLO
import torch  # Used for torch.cuda.is_available() in /system_info
import numpy as np
import os
from datetime import datetime

app = Flask(__name__)

CAPTURE_DIR = 'captured_frames'
os.makedirs(CAPTURE_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Loaded via the ultralytics package (NOT torch.hub). Weights are downloaded
# automatically on first run into the Ultralytics cache directory. Free,
# no account or API key needed.
# ---------------------------------------------------------------------------
print("Loading YOLOv5 model...")
model = YOLO("yolov5su.pt")
print("YOLOv5 model loaded.")

camera = None
detection_active = False
current_frame = None
detections = []

DANGEROUS_OBJECTS = {'person', 'car', 'truck', 'airplane', 'train', 'bus', 'motorcycle'}


def calculate_threat(label, confidence):
    if label in DANGEROUS_OBJECTS:
        if confidence > 0.8:
            return 'RED'
        elif confidence > 0.6:
            return 'YELLOW'
    return 'GREEN'


def get_overall_threat_level():
    levels = [d.get('threat', 'GREEN') for d in detections]
    if 'RED' in levels:
        return 'CRITICAL'
    elif 'YELLOW' in levels:
        return 'CAUTION'
    return 'SAFE'


def get_threat_color_bgr(level):
    return {
        'SAFE': (0, 255, 0),
        'CAUTION': (0, 255, 255),
        'CRITICAL': (0, 0, 255)
    }.get(level, (0, 255, 0))


def generate_frames():
    global camera, detection_active, current_frame, detections

    if camera is None:
        camera = cv2.VideoCapture(0)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    while detection_active:
        success, frame = camera.read()
        if not success:
            continue

        # Modern ultralytics API: returns a list of Results objects (one per image)
        results = model(frame, verbose=False)[0]

        detections = []
        for box in results.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            label = results.names[int(box.cls[0])]
            confidence = float(box.conf[0])
            threat = calculate_threat(label, confidence)

            detections.append({
                'label': label,
                'confidence': round(confidence, 2),
                'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
                'threat': threat
            })

            box_color = get_threat_color_bgr(
                'CRITICAL' if threat == 'RED' else ('CAUTION' if threat == 'YELLOW' else 'SAFE')
            )
            cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
            text = f"{label} ({confidence:.2f})"
            cv2.putText(frame, text, (x1, max(y1 - 10, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 2)

        cv2.putText(frame, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        threat_level = get_overall_threat_level()
        threat_color = get_threat_color_bgr(threat_level)
        cv2.putText(frame, f"Objects: {len(detections)} | Threat: {threat_level}",
                    (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, threat_color, 2)

        current_frame = frame.copy()

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_data = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n')


@app.route('/')
def index():
    return render_template('detection.html')


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                     mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/start_detection', methods=['POST'])
def start_detection():
    global detection_active, camera
    detection_active = True
    if camera is None:
        camera = cv2.VideoCapture(0)
    return jsonify({
        'success': True,
        'status': 'Scanning space for threats...',
        'model': 'YOLOv5s (free, local)',
    })


@app.route('/stop_detection', methods=['POST'])
def stop_detection():
    global detection_active, camera
    detection_active = False
    if camera is not None:
        camera.release()
        camera = None
    return jsonify({'success': True, 'status': 'Scanning paused'})


@app.route('/get_detections', methods=['GET'])
def get_detections():
    return jsonify({
        'detections': detections,
        'count': len(detections),
        'threat_level': get_overall_threat_level(),
        'timestamp': datetime.now().isoformat()
    })


@app.route('/save_frame', methods=['POST'])
def save_frame():
    global current_frame
    if current_frame is None:
        return jsonify({'error': 'No frame available'}), 400

    filename = f"frame_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    filepath = os.path.join(CAPTURE_DIR, filename)
    cv2.imwrite(filepath, current_frame)

    return jsonify({
        'success': True,
        'filename': filename,
        'objects_detected': len(detections)
    })


@app.route('/system_info', methods=['GET'])
def system_info():
    return jsonify({
        'model': 'YOLOv5s',
        'framework': 'PyTorch',
        'gpu_available': torch.cuda.is_available(),
        'device': 'GPU' if torch.cuda.is_available() else 'CPU',
        'supported_classes': len(model.names)
    })


if __name__ == '__main__':
    print("Space Debris Tracking System - http://localhost:5000")
    print("Using YOLOv5 (free, open-source, runs locally, no API key)")
    app.run(debug=True, port=5000, threaded=True)