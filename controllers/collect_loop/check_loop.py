"""Verify the saved camera frames by replaying the Week 1 steering controller."""
import csv
import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile

import cv2
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.extend(str(root / 'controllers' / d) for d in ('line_follower', 'pid_driver'))
from vision import detect
from steering import Steering

folder = root / 'data' / 'loop'
driver = Steering(.08, .001, .002)
with (folder / 'labels.csv').open() as log:
    rows = list(csv.DictReader(log))
seen = set()
with ZipFile(folder / 'frames.zip') as archive:
    assert len(rows) == len(archive.namelist()) == 5000
    for i, row in enumerate(rows):
        name = f'frame_{i:05d}.png'
        assert row['image'] == name
        assert abs(float(row['time_s']) - (i+1)*.032) < 1e-8, name
        frame = cv2.imdecode(np.frombuffer(archive.read(name), np.uint8), cv2.IMREAD_UNCHANGED)
        assert frame.shape == (120, 160, 3), name
        seen.add(hashlib.sha256(frame).digest())
        error = detect(frame) - 80
        left, right = driver.drive(error, .032, 6.28)
        expected = [error, left, right, (left-right)/2]
        actual = [float(row[k]) for k in ('error_px', 'left', 'right', 'steering')]
        assert np.allclose(actual, expected, rtol=0, atol=1e-8), name
turn = np.array([float(r['steering']) for r in rows])
print('Verified', len(rows), 'pairs.', len(seen), 'distinct images.')
print('Left / near zero / right at ±0.05 rad/s:',
      sum(turn < -.05), sum(abs(turn) <= .05), sum(turn > .05))
print('Range:', turn.min(), turn.max())
