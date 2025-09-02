from gpiozero import Servo
import math
from time import sleep

from gpiozero.pins.pigpio import PiGPIOFactory

factory = PiGPIOFactory()

servo = Servo(18, min_pulse_width=0.9/1000, max_pulse_width=2.1/1000, pin_factory=factory)

while True:
    for i in range(-100, 101):
        servo.value = i / 100.0  # Convert range -100 to 100 into -1.0 to 1.0
        sleep(0.01)