
from pathlib import Path
import numpy as np
import cv2

# Load the camera image
project_dir = Path(__file__).resolve().parent
image_path = project_dir / "controllers/camera_capture/frames/frame_000.png"
image = cv2.imread(str(image_path))

if image is None:
    raise SystemExit(f"Could not load image: {image_path}")

print("Image shape:", image.shape)

# Convert to grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
print("Grayscale shape:", gray.shape)

# Apply thresholding
_, binary = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY_INV)

# Check row 100 for white pixels
row = binary[100]
white_pixels = np.where(row == 255)[0]

base_speed = 3.0
kp = 0.05

if len(white_pixels) > 0:

    line_center = np.mean(white_pixels)
    image_center = binary.shape[1] / 2

    error = line_center - image_center

    correction = kp * error
    left_speed = base_speed + correction
    right_speed = base_speed - correction

    print("Line center:", line_center)
    print("Image center:", image_center)
    print("Error:", error)
    print("Correction:", correction)

    # Draw the centre lines
    cv2.line(image, (80, 0), (80, 119), (0, 255, 0), 1)
    cv2.line(image, (0, 100), (159, 100), (255, 0, 0), 1)

    cv2.circle(image, (int(line_center), 100),4, (0, 0, 255), -1)

else:
    print("Line not detected")
    left_speed = 0.0
    right_speed = 0.0

print("Left speed:", left_speed)
print("Right speed:", right_speed)

# Display the images
cv2.imshow("Original", image)
cv2.imshow("Grayscale", gray)
cv2.imshow("Binary", binary)

cv2.waitKey(0)
cv2.destroyAllWindows()
