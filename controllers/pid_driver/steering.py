def clamp(value, limit):
    return max(-limit, min(value, limit))


class Steering:
    def __init__(self, kp, ki, kd):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.reset()

    def reset(self):
        self.previous = None
        self.area = 0
        self.slope = 0

    def drive(self, error, dt, limit):
        if error is None:
            self.reset()
            return 0, 0

        if self.previous is not None:
            rate = (error - self.previous) / dt
            # Smooth one-pixel jumps over about 80 ms.
            self.slope += dt / (0.08 + dt) * (rate - self.slope)
        self.previous = error

        turn = self.kp * error + self.kd * self.slope
        if self.ki:
            area = clamp(self.area + error * dt, 0.15 / self.ki)
            request = turn + self.ki * area
            if abs(request) <= limit - 3 or request * error < 0:
                self.area = area
            turn += self.ki * self.area
        return clamp(3 + turn, limit), clamp(3 - turn, limit)


class LapCounter:
    def __init__(self):
        self.gate = 0
        self.last_y = 0

    def crossed(self, x, y):
        # Top, left, bottom, then cross the start going north.
        gates = (y > 0.28, x < -0.16, y < -0.28,
                 0.16 < x < 0.28 and self.last_y < 0 <= y)
        self.last_y = y
        if gates[self.gate]:
            self.gate += 1
        if self.gate == 4:
            self.gate = 0
            return True
        return False
