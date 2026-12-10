## Day 1 — E-puck square movement

- Created a Webots world with an arena and an e-puck.
- Connected a Python controller and configured Webots' Python path.
- Implemented forward movement, turning, and automatic stopping.
- Repeated four movement cycles to drive an approximate square.
- Verified visually that the robot completes four sides and stops
  after approximately 21 simulation seconds.

Settings:
- Wheel speed magnitude: 1.0 rad/s
- Forward duration per side: 3.0 seconds
- Turn duration: 2.25 seconds

Observed result from one run:
- Final position approximately 4.1 mm from the starting point.
- Final orientation approximately 5.6 degrees from the initial heading.

Limitation:
Movement uses fixed timings without sensor feedback, so small
position and turning errors accumulate.
