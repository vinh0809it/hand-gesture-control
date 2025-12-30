import cv2
import time
import subprocess
from collections import deque
import math

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ---------------- CONFIG ----------------
MODEL_PATH = "models/hand_landmarker.task"
SWIPE_THRESHOLD = 0.15
COOLDOWN_SECONDS = 1.0
HISTORY_SIZE = 7

x_history = deque(maxlen=HISTORY_SIZE)
y_history = deque(maxlen=HISTORY_SIZE)

last_action_time = 0

KEY = {
    "PAGE_UP": 104,
    "PAGE_DOWN": 109,
    "UP": 103,
    "DOWN": 108,
    "LEFT": 105,
    "RIGHT": 106,
    "ENTER": 28,
    "ESC": 1,
    "SPACE": 57,
    "PLUS": 13,
    "MINUS": 12
}

pinch_history = deque(maxlen=5)
PINCH_THRESHOLD = 0.015


# ---------------------------------------
import subprocess
import time

def send_ctrl_plus():
    subprocess.run(["sudo", "env", f"YDOTOOL_SOCKET={YDOTOOL_SOCKET}", "ydotool", "key", "29:1", "13:1", "13:0", "29:0"])

def send_ctrl_minus():
    subprocess.run(["sudo", "env", f"YDOTOOL_SOCKET={YDOTOOL_SOCKET}", "ydotool", "key", "29:1", "12:1", "12:0", "29:0"])

def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

YDOTOOL_SOCKET = "/run/ydotoold/socket"

def send_key(keycode: int, hold: float = 0.02):
    subprocess.run(
        [
            "sudo",
            "env",
            f"YDOTOOL_SOCKET={YDOTOOL_SOCKET}",
            "ydotool",
            "key",
            f"{keycode}:1"
        ],
        check=False
    )

    time.sleep(hold)

    subprocess.run(
        [
            "sudo",
            "env",
            f"YDOTOOL_SOCKET={YDOTOOL_SOCKET}",
            "ydotool",
            "key",
            f"{keycode}:0"
        ],
        check=False
    )

# MediaPipe Tasks setup
base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1,
)
detector = vision.HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)
x_history = deque(maxlen=HISTORY_SIZE)
last_action_time = 0.0

print("Hand gesture control started")
print("Swipe RIGHT → Next")
print("Swipe LEFT  → Previous")
print("Press 'q' to quit")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = detector.detect(mp_image)

    if result.hand_landmarks:
        landmarks = result.hand_landmarks[0]
        index_tip = landmarks[8]  # index finger tip

        x_history.append(index_tip.x)
        y_history.append(index_tip.y)

        if len(x_history) == HISTORY_SIZE and len(y_history) == HISTORY_SIZE:
            dx = x_history[-1] - x_history[0]
            dy = y_history[-1] - y_history[0]
            now = time.time()

            if (abs(dx) > SWIPE_THRESHOLD or abs(dy) > SWIPE_THRESHOLD) \
                and (now - last_action_time) > COOLDOWN_SECONDS:

                if abs(dx) > abs(dy):
                    if dx > 0:
                        send_key(KEY["RIGHT"])
                        print("➡️ Swipe Right")
                    else:
                        send_key(KEY["LEFT"])
                        print("⬅️ Swipe Left")
                else:
                    if dy > 0:
                        send_key(KEY["DOWN"])
                        print("⬇️ Swipe Down")
                    else:
                        send_key(KEY["UP"])
                        print("⬆️ Swipe Up")

                last_action_time = now
                x_history.clear()
                y_history.clear()
        
        # thumb_tip = landmarks[4]
        # index_tip = landmarks[8]

        # d = distance(thumb_tip, index_tip)
        # pinch_history.append(d)

        # if len(pinch_history) == pinch_history.maxlen:
        #     delta = pinch_history[-1] - pinch_history[0]
        #     now = time.time()

        #     if abs(delta) > PINCH_THRESHOLD and (now - last_action_time) > COOLDOWN_SECONDS:
        #         if delta > 0:
        #             send_ctrl_plus()
        #             print("🔍 Zoom In")
        #         else:
        #             send_ctrl_minus()
        #             print("🔎 Zoom Out")

        #         last_action_time = now
        #         pinch_history.clear()

        # draw landmarks
        h, w, _ = frame.shape
        for lm in landmarks:
            cx, cy = int(lm.x * w), int(lm.y * h)
            cv2.circle(frame, (cx, cy), 3, (0, 255, 0), -1)

    cv2.imshow("Hand Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

