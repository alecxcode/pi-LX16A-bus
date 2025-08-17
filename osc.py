import time
import math
from lx16a import LX16A


# SineOscillator class:
class SineOscillator:
    def __init__(self, motor):
        self.servo = motor
        self.max_angle = 0
        self.num_oscillations = 0
        self.x = -math.pi / 2.0
        self.last_update = time.time()
        self.running = False

    def start(self, max_angle, num_oscillations):
        self.max_angle = max_angle
        self.num_oscillations = num_oscillations
        self.x = -math.pi / 2.0
        self.last_update = time.time()
        self.running = True

    def update(self, now):
        if not self.running:
            return

        if (now - self.last_update) * 1000 >= 50:
            if self.x >= (math.pi * 2 * self.num_oscillations - math.pi / 2.0):
                self.servo.move(0, 50)
                self.running = False
                return

            a = math.sin(self.x) * (self.max_angle / 2.0) + (self.max_angle / 2.0)
            self.servo.move(a, 50)
            self.x += 0.05
            self.last_update = now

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

motor1.move(0, 2000)
motor2.move(0, 2000)

time.sleep(3)

osc1 = SineOscillator(motor1)
osc2 = SineOscillator(motor2)

osc_angle = 240.0

# Main loop:
try:
    while True:
        now = time.time()
        osc1.update(now)
        osc2.update(now)

        if not osc1.is_running() and not osc2.is_running():
            osc1.start(osc_angle, 2)
            osc2.start(osc_angle, 2)
            osc_angle -= 90.0
            if osc_angle <= 0.0:
                osc_angle = 240.0

        time.sleep(0.01)
except KeyboardInterrupt:
    print("\nProgram stopped.")
