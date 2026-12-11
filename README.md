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
