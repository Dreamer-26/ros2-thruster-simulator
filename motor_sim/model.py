"""Basic two-thruster model. No ROS dependencies."""
import math


class MotorPair:
    def __init__(self, max_rpm=1000.0, ramp_rate=1000.0, timeout=1.0):
        if not all(math.isfinite(x) and x > 0 for x in (max_rpm, ramp_rate, timeout)):
            raise ValueError("Limits, ramp rate and timeout must be positive and finite")
        self.max_rpm = max_rpm
        self.ramp_rate = ramp_rate
        self.timeout = timeout
        self.last_command = None
        self.target = (0.0, 0.0)
        self.rpm = (0.0, 0.0)

    def limit(self, rpm):
        return max(-self.max_rpm, min(self.max_rpm, rpm))

    def command(self, speed, yaw, now):
        # Example gains in RPM per m/s and RPM per rad/s.
        forward = 1000.0 * speed
        turn = 500.0 * yaw
        left, right = forward - turn, forward + turn
        if not (math.isfinite(left) and math.isfinite(right)):
            self.target = (0.0, 0.0)
            self.last_command = None
            return
        self.target = (self.limit(left), self.limit(right))
        self.last_command = now

    def step(self, now, dt):
        # Lost commands change the target. The motor still slows gradually.
        if self.last_command is None or now - self.last_command >= self.timeout:
            self.target = (0.0, 0.0)
        change = self.ramp_rate * dt

        def approach(current, goal):
            if current < goal:
                return min(current + change, goal)
            return max(current - change, goal)

        self.rpm = tuple(approach(x, y) for x, y in zip(self.rpm, self.target))
        return self.rpm
