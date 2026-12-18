"""Record the unmarked camera input and the PID command from the same step."""
import csv
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED

import cv2
import numpy as np
from controller import Supervisor

root = Path(__file__).resolve().parents[2]
sys.path.extend(str(root / 'controllers' / d) for d in ('line_follower', 'pid_driver'))
from vision import detect
from steering import Steering, LapCounter

track = sys.argv[1]
if track not in ('sharp', 'sbend'):
    raise ValueError(track)
robot = Supervisor()
step = int(robot.getBasicTimeStep())
camera = robot.getDevice('track_camera')
camera.enable(step)
left, right = [robot.getDevice(side + ' wheel motor') for side in ('left', 'right')]
for motor in (left, right):
    motor.setPosition(float('inf'))
    motor.setVelocity(0)
limit = min(left.getMaxVelocity(), right.getMaxVelocity())
driver = Steering(.08, .001, .002)
counter = LapCounter()
lap = 1
out = root / 'data' / track
out.mkdir(parents=True, exist_ok=True)
# Only replace previous output after a complete run.
images = out / 'frames.partial.zip'
labels = out / 'labels.partial.csv'
i = -1
try:
    with ZipFile(images, 'w', ZIP_STORED) as archive, labels.open('w', newline='') as log:
        writer = csv.writer(log, lineterminator='\n')
        writer.writerow(['image', 'steering', 'lap', 'time_s', 'error_px', 'left', 'right'])
        for i in range(5000):
            if robot.step(step) == -1:
                raise RuntimeError('Simulation stopped early')
            frame = np.frombuffer(camera.getImage(), np.uint8).reshape(120, 160, 4)
            center = detect(frame)
            if center is None:
                raise RuntimeError(f'Line lost at frame {i}')
            error = center - 80
            a, b = driver.drive(error, step / 1000, limit)
            left.setVelocity(a)
            right.setVelocity(b)
            name = f'frame_{i:05d}.png'
            ok, png = cv2.imencode('.png', frame[:, :, :3], [cv2.IMWRITE_PNG_COMPRESSION, 3])
            if not ok:
                raise IOError(name)
            archive.writestr(name, png.tobytes())
            writer.writerow([name, (a-b)/2, lap, round(robot.getTime(), 3), error, a, b])
            # Mirror y for the clockwise runs. Scale gates to the narrower S track.
            x, y, _ = robot.getSelf().getPosition()
            if counter.crossed(x * (.9 if track == 'sharp' else 1.05), -y * 1.2):
                lap += 1
            if (i+1) % 500 == 0:
                print('Saved', i+1, flush=True)
    images.replace(out / 'frames.zip')
    labels.replace(out / 'labels.csv')
    print(track, 'complete', flush=True)
finally:
    left.setVelocity(0)
    right.setVelocity(0)
    robot.step(step)
    if track == 'sharp' and i == 4999 and not images.exists():
        robot.worldLoad(str(root / 'worlds' / 'sbend.wbt'))
    else:
        robot.simulationSetMode(Supervisor.SIMULATION_MODE_PAUSE)
