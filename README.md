## Run the Day 1 demo

1. Install Webots R2027a and Python 3.
2. Download this repository using Code → Download ZIP, then extract it.
3. Keep the worlds and controllers folders together.
4. In Webots, open worlds/epuck_square.wbt.
5. In Webots Preferences, set Python command to your Python executable
   if Webots cannot find Python.
6. Press Play.

The e-puck drives an approximate square and stops after about
21 simulation seconds. Reload the world before repeating the demo.

This demo uses Webots' built-in Python controller API.
No additional Python packages are required for Day 1.

## Day 2 — Loop Track and Camera Capture

- Created a closed-loop track in Webots R2027a.
- Added an elevated, downward-facing camera to the e-puck.
- Captured 50 distinct PNG frames at 160 × 120 resolution.
- Robot moves slowly forward and stops after saving frame 50.
- Verified all 50 files; inspected first, middle, and last frames.
- Preserved the separate Day 1 square-driving demo.

World: worlds/line_track.wbt
Controller: controllers/camera_capture/camera_capture.py
Track texture: worlds/textures/loop_track.png
Images: controllers/camera_capture/frames/

These images test camera capture; they are not yet a training dataset.

## Day 3 — Live line detection

Open `worlds/line_track.wbt` in Webots R2027a and press Play. The world now uses `line_follower`. Install NumPy and opencv-python in the Python interpreter configured in Webots. For Day 2, select `camera_capture` and reset the simulation.

The controller converts each 160 × 120 BGRA frame to grayscale. Pixels at or below 60 become white in the mask. The mean column of the white pixels on row 100 gives the line centre. The preview draws the centre in red, row 100 in blue and column 80 in green. Press q in the preview to stop the controller.

![Live detection on a bend](day3_live.png)

At the bend, the centre was 72. An error of −8 pixels gives a correction of −0.40 with proportional gain 0.05. The left wheel runs at 2.60 rad/s and the right at 3.40 rad/s, steering left. Commands are limited to the motor range. Missing frames or an empty scan row stop both wheels.

### Checks

- All 50 saved frames produced a centre and a red marker. A blank frame returned no detection.
- During 299.5 seconds of simulation, all 585 logged samples reported a centre. Sampling roughly twice per simulated second does not measure every frame or count laps.
- The preview came from a second live run. The controller saves it after five simulated seconds if the file is absent.

A single row can give a misleading centre if multiple dark regions cross it. PID tuning and lap verification remain for Day 4.

## Day 4 | Comparing steering controllers

Open [worlds/pid_track.wbt](worlds/pid_track.wbt) in Webots R2027a. Use Python 3.13 with NumPy and opencv-python. Press Play. The original line_track.wbt still runs the Day 3 controller.

The new controller uses the same camera, row 100, threshold 60 and base speed of 3 rad/s. It reads one frame every 32 ms. The camera controls steering. Supervisor coordinates are used only to check laps and log the path.

To repeat a single lap, edit controllerArgs in the new world to read `[ "P" "1" ]`, substituting PD, PID or Tuned as needed. Reload the world before each run. The controller stops on a missing detection or after 60 seconds without a lap. A rerun replaces the CSV for that mode and lap count.

| Mode | Kp / Ki / Kd | Time (s) | MAE (px) | RMSE (px) | Peak (px) | Straight / bend MAE (px) | Losses |
|---|---|---:|---:|---:|---:|---:|---:|
| P | .05 / 0 / 0 | 30.432 | 5.830 | 6.576 | 10 | 1.92 / 7.59 | 0 |
| PD | .05 / 0 / .002 | 30.432 | 5.830 | 6.573 | 10 | 1.91 / 7.59 | 0 |
| PID | .05 / .001 / .002 | 30.304 | 4.621 | 5.401 | 9 | 1.27 / 6.14 | 0 |
| Tuned PID | .08 / .001 / .002 | 30.176 | 3.093 | 3.631 | 6.5 | 0.77 / 4.15 | 0 |

Adding D barely changed the first lap. Adding I reduced the persistent error on the bends. With the peak still at 9 pixels, raising Kp to .08 brought it down to 6.5. These are single trials on one track. Further tests would be needed to tell whether D helps at the higher Kp.

## Day 5 | Five consecutive laps

[Watch the demo](results/demo.mp4) · [Download the simulation log](results/Tuned_5.csv)

The default arguments are `[ "Tuned" "5" ]`. Each lap must pass the top, left and bottom checkpoints before crossing y = 0 northbound on the right straight. Steering memory stays intact between laps.

| Lap | Seconds | MAE (px) | RMSE (px) | Peak (px) |
|---|---:|---:|---:|---:|
| 1 | 30.176 | 3.093 | 3.631 | 6.5 |
| 2 | 29.984 | 2.477 | 2.889 | 5.5 |
| 3 | 29.984 | 2.298 | 2.669 | 5 |
| 4 | 29.984 | 2.297 | 2.670 | 5 |
| 5 | 29.984 | 2.298 | 2.667 | 5 |

All 4,691 frames had a detection. Total time was 150.112 simulation seconds. Across the run, MAE was 2.493 px and RMSE was 2.930 px. Error changed sign 13 times after excluding values within 1 pixel of zero. That count includes normal corrections at bends. Peak error settled at 5 px over the last three laps.

Straight and bend labels use the robot's location (absolute y below 0.14 m for straights). The camera looks ahead, so these sections overlap visually. The video plays at 4x with recorded camera frames and a path drawn from the position log. A five-lap run saves the raw preview as results/camera.mp4.

Run `python3 controllers/pid_driver/test_steering.py` for steering tests and `python3 results/check.py` to check the logs. The log checker expects the original 32 ms timestep.

### Week 1 demo walkthrough

- **0–8 s** — Watch the camera view. The robot measures how far the line is from column 80. When the line moves left, the left wheel slows and the right wheel speeds up.
- **8–23 s** — Follow the plotted path through the bends. The controller uses the current error, accumulated error and rate of change. Tuning cut first-lap mean absolute error by 47%, from 5.83 to 3.09 pixels.
- **23–38 s** — Watch the final two laps. The robot kept the line in view for all 4,691 frames. This establishes a baseline on one loop. The next test is whether it can handle bends in both directions.

See the [revision notes](week1_review.md) for a worked steering example and the Day 5 neural network reading.

## Day 6 | Learning from the PID controller

[5,000 camera frames](data/loop/frames.zip) · [Steering labels](data/loop/labels.csv) · [Collector](controllers/collect_loop/collect_loop.py)

Open [collect_loop.wbt](worlds/collect_loop.wbt) in Webots R2027a and run from time zero in Fast mode. Use the same Python environment as Day 4. The robot pauses after saving 5,000 samples at 32 ms intervals. A complete run replaces both files under `data/loop`. The Week 1 logs stay separate.

Each CSV image name matches a 160 × 120 colour PNG inside the ZIP. The input has no tracker overlays. The target is the same step's steering command in rad/s, calculated as `(left - right) / 2`. Negative means left. For example, frame 00000 has wheel speeds 2.919968 and 3.080032, giving −0.080032. Use only the image as model input. The other columns are for auditing and grouping samples.

Run `python3 controllers/collect_loop/check_loop.py` from the project root with the ZIP intact. The checker decoded 5,000 distinct images, detected the line and reproduced every wheel command and steering label over 160 seconds.

The loop mostly turns left. At a threshold of ±0.05 rad/s, 4,671 commands turned left, 329 were near zero and none exceeded the right-turn threshold. Day 7 needs right turns and S-bends. Keep adjacent frames together when splitting data and evaluate on a separate track to avoid overestimating accuracy.
