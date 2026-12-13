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
