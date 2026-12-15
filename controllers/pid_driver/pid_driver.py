import csv
import sys
from pathlib import Path

import cv2
import numpy as np
from controller import Supervisor
from steering import LapCounter, Steering

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'controllers' / 'line_follower'))
from vision import annotate, detect

gains = {
    'P': (0.05, 0, 0),
    'PD': (0.05, 0, 0.002),
    'PID': (0.05, 0.001, 0.002),
    'Tuned': (0.08, 0.001, 0.002),
}
mode = sys.argv[1] if len(sys.argv) > 1 else 'PID'
target = int(sys.argv[2]) if len(sys.argv) > 2 else 5
steering = Steering(*gains[mode])
counter = LapCounter()

robot = Supervisor()
body = robot.getSelf()
step = int(robot.getBasicTimeStep())
dt = step / 1000
camera = robot.getDevice('track_camera')
camera.enable(step)
width, height = camera.getWidth(), camera.getHeight()
left = robot.getDevice('left wheel motor')
right = robot.getDevice('right wheel motor')
for motor in (left, right):
    motor.setPosition(float('inf'))
    motor.setVelocity(0)
limit = min(left.getMaxVelocity(), right.getMaxVelocity())

folder = root / 'results'
folder.mkdir(exist_ok=True)
name = f'{mode}_{target}'
lap = 0
start = 0
errors = []
video = None
print(name, gains[mode], 'dt', dt, flush=True)

try:
    if target == 5:
        video = cv2.VideoWriter(str(folder / 'camera.mp4'),
                                cv2.VideoWriter_fourcc(*'mp4v'), 30, (480, 360))
    with (folder / f'{name}.csv').open('w', newline='') as log:
        writer = csv.writer(log)
        writer.writerow(['lap', 'time', 'x', 'y', 'error', 'left', 'right'])
        while robot.step(step) != -1:
            t = robot.getTime()
            raw = camera.getImage()
            center = None
            if raw is not None:
                frame = np.frombuffer(raw, np.uint8).reshape(height, width, 4)
                center = detect(frame)
            error = None if center is None else center - width / 2
            a, b = steering.drive(error, dt, limit)
            left.setVelocity(a)
            right.setVelocity(b)

            # Ground truth is only used for timing and evaluation.
            x, y, _ = body.getPosition()
            writer.writerow([lap + 1, round(t, 4), round(x, 6), round(y, 6),
                             error, round(a, 5), round(b, 5)])
            if error is None or t - start > 60:
                print('Stopped at', t, 'error', error, flush=True)
                break

            errors.append(abs(error))
            if video:
                view = cv2.resize(annotate(frame, center), (480, 360))
                cv2.putText(view, f'{mode}   Lap {lap+1}   {t:.2f}s', (10, 28),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 120, 255), 2)
                video.write(view)
                cv2.imshow('PID camera', view)
                if cv2.waitKey(1) == ord('q'):
                    break

            if counter.crossed(x, y):
                lap += 1
                print(f'{mode} lap {lap}: {t-start:.3f}s MAE {np.mean(errors):.3f} '
                      f'RMSE {np.sqrt(np.mean(np.square(errors))):.3f} '
                      f'max {max(errors)} losses 0', flush=True)
                log.flush()
                start = t
                errors.clear()
                if lap == target:
                    break
finally:
    left.setVelocity(0)
    right.setVelocity(0)
    if video:
        video.release()
        cv2.destroyAllWindows()
    robot.step(step)
