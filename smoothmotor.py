import time
from lx16a import LX16A


# SmoothMotor class:
class SmoothMotor:
    def __init__(self, motor):
        self.servo = motor
        self.current_speed = 0
        self.target_speed = 0
        self.step = 0
        self.last_update = time.time()
        self.running = False
        self.starting = False
        self.stopping = False

    def start(self, target_speed):
        if not self.servo.is_motor_mode():
            return
        self.servo = self.servo
        self.current_speed = 0
        self.target_speed = target_speed
        self.step = 25 if target_speed > 0 else -25
        self.last_update = time.time()
        self.running = True
        self.starting = True
        self.stopping = False

    def stop(self):
        if not self.servo or not self.servo.is_motor_mode():
            return
        if not self.running or self.stopping:
            return
        self.target_speed = 0
        self.step = -25 if self.current_speed > 0 else 25
        self.last_update = time.time()
        self.running = True
        self.starting = False
        self.stopping = True

    def update(self, now):
        if not (self.running or self.starting or self.stopping) or not self.servo:
            return

        if (now - self.last_update) * 1000 >= 25:
            self.current_speed += self.step
            self.last_update = now

            reached_target = (
                self.step > 0 and self.current_speed >= self.target_speed
            ) or (self.step < 0 and self.current_speed <= self.target_speed)

            if reached_target:
                self.current_speed = self.target_speed
                if self.stopping:
                    self.running = False
                    self.stopping = False
                if self.starting:
                    self.starting = False

            self.servo.motor_mode(self.current_speed)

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

motor1.motor_mode(0)
motor2.motor_mode(0)

print("Motor 1 mode:", motor1.is_motor_mode())
print("Motor 2 mode:", motor2.is_motor_mode())

smotor1 = SmoothMotor(motor1)
smotor2 = SmoothMotor(motor2)

sini = time.time()
speed = 1000

smotor1.start(speed)
smotor2.start(speed)

# Main loop:
try:
    while True:
        now = time.time()

        smotor1.update(now)
        smotor2.update(now)

        if now - sini > 5:
            smotor1.stop()
            smotor2.stop()

        if not smotor1.is_running() and not smotor2.is_running():
            time.sleep(2)
            sini = time.time()
            speed = -speed
            smotor1.start(speed)
            smotor2.start(speed)

        time.sleep(0.01)

except KeyboardInterrupt:
    print("\nStopping motors.")
    smotor1.stop()
    smotor2.stop()
    while smotor1.is_running() and smotor2.is_running():
        now = time.time()
        smotor1.update(now)
        smotor2.update(now)
    print("Program stopped.")
