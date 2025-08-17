import time
from lx16a import *


try:
    LX16A.initialize("/dev/ttyUSB0")
except Exception as e:
    print("Initialisation ERROR")
    print(e)
    quit()

motor = LX16A(1)


def print_slowly(text, delay_ms=30):
    for c in text:
        print(c, end="", flush=True)
        time.sleep(delay_ms / 1000.0)
    print()


def print_nix_robot():
    print("\033[32m")
    print("          *NIX "); time.sleep(0.08)
    print("       _--------_"); time.sleep(0.08)
    print("      |[0]    [0]|"); time.sleep(0.08)
    print("      |    ..    |"); time.sleep(0.08)
    print("       \\__====__/"); time.sleep(0.08)
    print("          |  |"); time.sleep(0.08)
    print("         :ROBOT"); time.sleep(0.08)
    print("\033[0m")


def setup():
    motor.enable_torque()
    print_nix_robot()


sini = time.time()
ledon = False


def loop():
    global sini, ledon
    vin = motor.get_vin()
    time.sleep(0.05)
    temp = motor.get_temp()
    time.sleep(0.05)

    print_slowly("\n=== ServoMotor Readings ===")
    print("Motor Mode:", "on" if motor.is_motor_mode() else "off")
    time.sleep(0.05)
    print("Torque:", "on" if motor.is_torque_enabled() else "off")
    time.sleep(0.05)
    print("LED:", "on" if motor.is_led_power_on() else "off")
    time.sleep(0.05)
    print(f"Voltage [mV]: {vin}")
    print(f"Temperature [deg.C]: {temp}")

    if time.time() - sini >= 6:
        ledon = not ledon
        if ledon:
            motor.led_power_on()
        else:
            motor.led_power_off()
        sini = time.time()

    time.sleep(5.5)


if __name__ == "__main__":
    setup()
    while True:
        loop()
