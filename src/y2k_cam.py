import cv2
import numpy as np
from datetime import datetime
import os

# captures folder banao
if not os.path.exists("captures"):
    os.makedirs("captures")

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

photo_count = 0

def add_noise(frame):
    noise = np.random.randint(0, 25, frame.shape, dtype=np.uint8)
    return cv2.add(frame, noise)

def add_timestamp(frame):
    now = datetime.now().strftime("%m/%d/%Y  %H:%M:%S")
    cv2.putText(
        frame, now,
        (10, 465),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 165, 255),
        1,
        cv2.LINE_AA
    )
    return frame

def y2k_filter(frame):
    small = cv2.resize(frame, (320, 240))
    frame = cv2.resize(small, (640, 480), interpolation=cv2.INTER_NEAREST)

    frame = frame.astype(np.float32)
    frame[:, :, 0] += 20
    frame[:, :, 1] -= 10
    frame[:, :, 2] -= 10
    frame = np.clip(frame, 0, 255).astype(np.uint8)

    frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=20)
    frame = add_noise(frame)
    frame = add_timestamp(frame)

    return frame

def flash_effect(frame):
    white = np.ones_like(frame) * 255
    return white

print("=" * 40)
print("  Y2K DIGICAM CHALU!")
print("=" * 40)
print("  SPACE = Photo tulo")
print("  Q     = Bondho koro")
print("=" * 40)

flash_frames = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    filtered = y2k_filter(frame)

    if flash_frames > 0:
        filtered = flash_effect(filtered)
        flash_frames -= 1

    cv2.putText(
        filtered, f"Photos: {photo_count}",
        (480, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 255),
        2
    )

    cv2.imshow("Y2K DIGICAM", filtered)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break
    elif key == ord(' '):
        photo_count += 1
        filename = f"captures/y2k_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(filename, filtered)
        print(f"📸 Photo saved: {filename}")
        flash_frames = 3

cap.release()
cv2.destroyAllWindows()

print(f"\n✅ Total {photo_count} photos tulse!")