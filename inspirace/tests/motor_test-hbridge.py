
import numpy as np
import pygame
import time

# Configuration
frequency = 500               # PWM frequency (Hz)
duration = 1 / frequency      # Duration of one PWM cycle (s)
sample_rate = 40000           # Audio sample rate (samples per second)
signal_length = int(sample_rate * duration) * 2  # Stereo: L + R

# Initial signal array
signalLR = np.int16(np.zeros(signal_length))

# Mixer setup
pygame.mixer.pre_init(frequency=sample_rate, channels=2)
pygame.init()
sound = pygame.mixer.Sound(signalLR.tobytes())
sound.play(-1)

# Previous motor values
mL0, mR0 = 200, 200  # out-of-range to force first update

# Simple motor function using stereo audio
def motory(mL, mR):
    global mL0, mR0, signalLR, sound
    mL = np.clip(int(mL / 5), -20, 20)
    mR = np.clip(int(mR / 5), -20, 20)

    if mL != mL0 or mR != mR0:
        dutyL = 60 + mL
        dutyR = 60 - mR

        # Generate PWM on L-channel
        signalLR[0:(2*dutyL):2] = -32767
        signalLR[(2*dutyL)::2] = 32767

        # Generate PWM on R-channel
        signalLR[1:(2*dutyR+1):2] = -32767
        signalLR[(2*dutyR+1)::2] = 32767

        sound.stop()
        sound = pygame.mixer.Sound(signalLR.tobytes())
        sound.play(-1)

        mL0, mR0 = mL, mR

# Example test loop (demo)
while True:
    for power in range(-100, 101, 5):
        motory(power, power)
        time.sleep(0.05)
    for power in range(100, -101, -5):
        motory(power, power)
        time.sleep(0.05)
