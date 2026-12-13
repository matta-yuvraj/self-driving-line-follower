"""Use the same row and threshold as the offline experiment."""
import cv2
import numpy as np

ROW = 100
THRESHOLD = 60


def detect(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGRA2GRAY)
    _, mask = cv2.threshold(gray, THRESHOLD, 255, cv2.THRESH_BINARY_INV)
    columns = np.flatnonzero(mask[ROW])
    if columns.size == 0:
        return None
    return float(columns.mean())


def speeds(error, limit, base_speed=3.0, kp=0.05):
    if error is None:
        return 0.0, 0.0
    correction = kp * error
    left = base_speed + correction
    right = base_speed - correction
    return max(-limit, min(limit, left)), max(-limit, min(limit, right))


def annotate(frame, center):
    view = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
    height, width = view.shape[:2]
    mid = width // 2
    cv2.line(view, (mid, 0), (mid, height - 1), (0, 255, 0))
    cv2.line(view, (0, ROW), (width - 1, ROW), (255, 0, 0))
    if center is not None:
        cv2.circle(view, (round(center), ROW), 4, (0, 0, 255), -1)
    else:
        cv2.putText(view, "LINE LOST", (5, 20), cv2.FONT_HERSHEY_SIMPLEX,
                    0.45, (0, 0, 255), 1)
    return view
