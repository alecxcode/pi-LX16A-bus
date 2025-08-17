import time
from lx16a import LX16A


# SmoothServo class:
class SmoothServo:
    def __init__(self, motor):
        self.servo = motor
        self.start_angle = 0.0
        self.target_angle = 0.0
        self.x = 0.0
        self.last_update = time.time_ns() // 1_000_000
        self.running = False

    def start(self, to_angle):
        self.start_angle = self.servo.get_physical_angle()
        if self.start_angle < 0.0:  self.start_angle = 0.0
        if self.start_angle > 240.0:  self.start_angle = 240.0
        print(self.start_angle)
        self.target_angle = to_angle
        self.x = 0.0
        self.last_update = time.time_ns() // 1_000_000
        self.running = True

    def update(self, ms):
        if not self.running:
            return

        if ms - self.last_update >= 50:
            if self.x > 1.0:
                self.running = False
                return

            # the function is a = s+(t-s)(6x^5-15x^4+10x^3)
            a = self.start_angle + (self.target_angle - self.start_angle) * (
                self.x ** 3) * (self.x * (6 * self.x - 15) + 10)
            self.servo.move(a, 50)
            self.x += 0.025
            self.last_update = ms

    def is_running(self):
        return self.running


# Setup:
try:
    LX16A.initialize("/dev/ttyUSB0")
except Exception as e:
    print("Initialisation ERROR")
    print(e)
    quit()

motor1 = LX16A(1)
motor2 = LX16A(2)

motor1.enable_torque()
motor2.enable_torque()
motor1.servo_mode()
motor2.servo_mode()

smove1 = SmoothServo(motor1)
smove2 = SmoothServo(motor2)

msini = time.time_ns() // 1_000_000
target_angle1 = 120.0
target_angle2 = 120.0
moving_fwd1 = True
moving_fwd2 = True

# Main loop:
try:
    while True:
        ms = time.time_ns() // 1_000_000
        smove1.update(ms)
        smove2.update(ms)

        # Motor 1 logic:
        if not smove1.is_running():
            smove1.start(target_angle1)
            if target_angle1 in [0.0, 240.0]:
                target_angle1 = 120.0
            else:
                target_angle1 = 240.0 if moving_fwd1 else 0.0
                moving_fwd1 = moving_fwd1 if target_angle1 == 120.0 else not moving_fwd1

        # Motor 2 logic:
        if not smove2.is_running() and (ms - msini) > 500:
            smove2.start(target_angle2)
            if target_angle2 in [0.0, 240.0]:
                target_angle2 = 120.0
            else:
                target_angle2 = 240.0 if moving_fwd2 else 0.0
                moving_fwd2 = moving_fwd2 if target_angle2 == 120.0 else not moving_fwd2
            msini = ms

        time.sleep(0.01)

except KeyboardInterrupt:
    print("Program stopped.")
