from lx16a import *
import time

try:
    LX16A.initialize("/dev/ttyUSB0")
except Exception as e:
    print("Initialisation ERROR")
    print(e)
    quit()

# Old ID (by default 1 on new motors):
motor = LX16A(1)

# New ID:
motor.set_id(11)

print("Setup complete.")

while True:
    print("Setup complete.")
    time.sleep(1)
