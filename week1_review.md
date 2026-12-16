# Week 1 revision

The square used timing. The line follower measures the result of its last turn before choosing the next one. Row 100 gives the line centre. Subtract 80 to get signed error. At column 72 the error is −8. With Kp = 0.05 the left and right speeds are 2.60 and 3.40 rad/s, turning left.

In steering.py, P reacts to the current error. I adds error × 0.032 each step, in pixel-seconds. Its steering contribution is limited to 0.15 rad/s to prevent a long bend dominating the next straight. D measures the change in error divided by 0.032 seconds. Filtering reduces the effect of pixel jumps. The first frame has no previous error, so the initial slope is zero. Missing detections clear the history and stop both motors.

The live camera drives steering. Webots position provides an independent lap check. The final run lowered the peak error from 6.5 to 5 pixels over five laps. Test on another track before generalising.

## Day 5 reading
[3Blue1Brown, chapter 1](https://www.3blue1brown.com/lessons/neural-networks) covers how weighted inputs and biases give a neuron its activation. [Chapter 2](https://www.3blue1brown.com/lessons/gradient-descent) explains how the gradient of a cost function guides weight updates. In a future learned controller, an image could be the input and a steering correction the output. This week's controller uses fixed gains throughout each run.

## Quick quiz
1. If error falls from 10 to 6 in 0.032 seconds, what is the unfiltered derivative?
2. Why does resetting the integral inside the loop break I control?
3. Write a condition that rejects a finish crossing before the bottom checkpoint.
4. Why can a robot finish faster but have higher RMSE?

Answers: −125 px/s. Only the current sample survives. Require the bottom checkpoint after the top and left gates, then a northbound crossing on the right. Time measures speed and RMSE penalises large deviations.
