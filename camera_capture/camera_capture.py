from controller import Robot
from pathlib import Path

robot = Robot()
timestep = int(robot.getBasicTimeStep())

left_motor = robot.getDevice("left wheel motor")
right_motor = robot.getDevice("right wheel motor")

left_motor.setPosition(float("inf"))
right_motor.setPosition(float("inf"))

left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

camera = robot.getDevice("track_camera")
camera.enable(timestep)

print("Camera controller connected", flush=True)

output_dir = Path(__file__).resolve().parent / "frames"
output_dir.mkdir(exist_ok=True)

frame_count = 0
capture_interval = 0.1
next_capture_time = robot.getTime() + capture_interval

left_motor.setVelocity(0.5)
right_motor.setVelocity(0.5)

while robot.step(timestep) != -1:
    if frame_count < 50 and robot.getTime() >= next_capture_time:
        image = camera.getImage()
      

        if image is not None:
            filename = output_dir / f"frame_{frame_count:03d}.png"
            result = camera.saveImage(str(filename), 100)

            if result != 0:
                left_motor.setVelocity(0.0)
                right_motor.setVelocity(0.0)
                print("Saving failed. Robot stopped.", flush=True)
                break

            frame_count += 1
            print(f"Saved {frame_count}/50", flush=True)
            next_capture_time = robot.getTime() + capture_interval

    if frame_count == 50:
        left_motor.setVelocity(0.0)
        right_motor.setVelocity(0.0)
        print("Done: 50 frames saved. Robot stopped.", flush=True)
        break
