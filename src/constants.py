"""
Constants and configuration values for the line following robot.
"""
from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any

class CameraIndex(Enum):
    """Available camera indices"""
    MAIN = 0
    FRONT = 1

class ServoCommand(Enum):
    """Servo command types"""
    STOP = "STOP"
    FORWARD = "FORWARD"
    TURN = "TURN"
    SHARP_TURN = "SHARP_TURN"

@dataclass
class ServoLimits:
    """Servo control limits"""
    PWM_MIN: int = 40   # Full left (1ms)
    PWM_CENTER: int = 60  # Stop (1.5ms)  
    PWM_MAX: int = 80   # Full right (2ms)
    MOTOR_MIN: int = -20
    MOTOR_MAX: int = 20
    COMMAND_MIN: int = -100
    COMMAND_MAX: int = 100

@dataclass
class CameraDefaults:
    """Default camera configuration"""
    WIDTH: int = 640
    HEIGHT: int = 480
    ROI_HEIGHT: int = 100
    ROI_Y_OFFSET: int = 0

@dataclass
class ProcessingDefaults:
    """Default image processing parameters"""
    BLUR_KERNEL: int = 5
    THRESHOLD: int = 120
    CENTER_TOLERANCE: int = 20
    MIN_CONTOUR_AREA: int = 100

@dataclass
class LineDetectionDefaults:
    """Default line detection parameters"""
    MIN_LINE_LENGTH: int = 30
    MAX_LINE_GAP: int = 15
    HOUGH_THRESHOLD: int = 30

@dataclass
class MotorDefaults:
    """Default motor control parameters"""
    BASE_THROTTLE: int = 30
    STEERING_GAIN: float = 1.0
    THROTTLE_GAIN: float = 1.0

@dataclass
class AudioDefaults:
    """Default audio servo parameters"""
    FREQUENCY: int = 320
    SAMPLE_RATE: int = 40000
    OFFSET_LEFT: int = 0
    OFFSET_RIGHT: int = 0

@dataclass
class GPIODefaults:
    """Default GPIO servo parameters"""
    THROTTLE_PIN: int = 15
    STEERING_PIN: int = 14
    MIN_PULSE_WIDTH: float = 0.9/1000  # 0.9ms
    MAX_PULSE_WIDTH: float = 2.1/1000  # 2.1ms
    SERVO_CENTER_VALUE: float = 0.0

# File paths
DEFAULT_CONFIG_PATH = "line_following_config.json"

# Control thresholds
SHARP_TURN_THRESHOLD = 50
MEDIUM_TURN_THRESHOLD = 20

# Audio signal values
AUDIO_SIGNAL_LOW = -32767
AUDIO_SIGNAL_HIGH = 32767