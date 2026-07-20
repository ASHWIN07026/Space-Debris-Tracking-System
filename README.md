# 🎯 Space Debris Tracking System

Real-time object detection and threat classification using **YOLOv5** — free, open-source, pre-trained, runs entirely on your machine, **no API key, no cloud service**.

## Why no Claude/OpenAI/Google API key?
Computer vision object detection doesn't need an LLM. YOLOv5 (via `torch.hub`) is the standard free/open-source solution — it downloads its pre-trained weights once (~15MB for yolov5s) and then runs fully offline.

## Features
- Live webcam feed with real-time bounding boxes (30+ FPS on CPU)
- Detects 80 object classes (COCO dataset: people, vehicles, animals, household items, etc.)
- Color-coded threat classification: 🟢 Safe / 🟡 Caution / 🔴 Critical
- Detected objects list with live confidence scores
- Frame capture/screenshot button
- System info panel (CPU/GPU, model, class count)
- Space-themed defense console UI

## Setup

```bash
cd task4-space-debris-tracking
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

First run downloads the YOLOv5s weights automatically via `torch.hub` (one-time, free, no signup). Then open **http://localhost:5000** and click **Start Detection** — your browser will need webcam access via your OS.

## Notes
- Requires a webcam connected to the machine running the Flask server (not the browser's webcam — OpenCV captures directly from the server's device index 0).
- If you have a CUDA-capable GPU and the matching PyTorch build installed, detection automatically uses GPU and runs faster; otherwise it falls back to CPU.
- Threat logic in `calculate_threat()` is illustrative — tune `DANGEROUS_OBJECTS` and confidence thresholds for your actual use case.

## Project Structure
```
task4-space-debris-tracking/
├── app.py
├── requirements.txt
├── templates/
│   └── detection.html
├── static/
│   ├── css/style.css
│   └── js/main.js
├── captured_frames/      (saved screenshots)
└── README.md
```

## Tech Stack
- Backend: Flask
- Computer Vision: OpenCV, PyTorch, YOLOv5 (Ultralytics)
- Frontend: HTML/CSS/JavaScript, no frameworks

## License
MIT (YOLOv5 itself is licensed under AGPL-3.0 by Ultralytics — review their license if you plan to distribute commercially)
