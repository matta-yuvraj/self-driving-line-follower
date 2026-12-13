from pathlib import Path
from controller import Robot
import numpy as np
import cv2
from vision import detect, speeds, annotate

robot = Robot()
timestep = int(robot.getBasicTimeStep())

# Initialise motors
left_motor = robot.getDevice("left wheel motor")
right_motor = robot.getDevice("right wheel motor")

left_motor.setPosition(float("inf"))
right_motor.setPosition(float("inf"))

left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

# Initialise camera
camera = robot.getDevice("track_camera")
camera.enable(timestep)

width = camera.getWidth()
height = camera.getHeight()

max_speed = min(left_motor.getMaxVelocity(), right_motor.getMaxVelocity())
next_log = 0.0
snapshot = Path(__file__).resolve().parents[2] / "day3_live.png"
save_preview = not snapshot.exists()

try:
    while robot.step(timestep) != -1:
        raw_image = camera.getImage()
        if raw_image is None:
            left_motor.setVelocity(0.0)
            right_motor.setVelocity(0.0)
            continue

        frame = np.frombuffer(raw_image, dtype=np.uint8).reshape(height, width, 4)
        center = detect(frame)
        error = None if center is None else center - width / 2
        left, right = speeds(error, max_speed)
        left_motor.setVelocity(left)
        right_motor.setVelocity(right)

        # Draw on a copy so the markings never affect detection.
        preview = annotate(frame, center)
        enlarged = cv2.resize(preview, (width * 3, height * 3))
        cv2.imshow("Live line tracking", enlarged)
        if save_preview and center is not None and robot.getTime() >= 5:
            save_preview = False
            if cv2.imwrite(str(snapshot), enlarged):
                print(f"Saved live preview at center={center}", flush=True)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        if robot.getTime() >= next_log:
            print(f"t={robot.getTime():.1f} center={center} error={error} "
                  f"left={left:.2f} right={right:.2f}", flush=True)
            next_log = robot.getTime() + 0.5
finally:
    left_motor.setVelocity(0.0)
    right_motor.setVelocity(0.0)
    cv2.destroyAllWindows()
