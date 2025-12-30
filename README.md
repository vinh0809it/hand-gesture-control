# Hand Gesture Control (Wayland)

Control your keyboard using **hand gestures via webcam** on Linux (Wayland).

This project uses:

- MediaPipe Hand Landmarker
- OpenCV
- ydotool (Wayland-safe key injection)

Currently supported gestures:

- Swipe Left / Right / Up / Down → Arrow keys
- Pinch (thumb + index) → Zoom In / Zoom Out
- Air tap (optional) → Space key

---

## Requirements

- Linux (Wayland session)
- Python 3.10+
- Webcam
- `ydotool` (must be running as a service)

---

## Install Dependencies

### System packages

```bash
sudo dnf install ydotool opencv python3-devel
```

## Python environment

```bash
python -m venv venv
source venv/bin/activate

pip install opencv-python mediapipe
```

## MediaPipe Model

```bash
mkdir -p models
wget https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task \
     -O models/hand_landmarker.task
```

Run the app

```bash
python app.py
```
