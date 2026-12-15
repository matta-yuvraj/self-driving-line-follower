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
