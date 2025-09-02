"""
Line Following Robot Package

A modular line following robot system with audio servo control.
"""

__version__ = "1.0.0"
__author__ = "Robot Developer"
__email__ = "developer@robot.com"

from .line_following_robot import LineFollowingRobot
from .config_manager import ConfigManager
from .audio_servo import AudioServoController
from .gpio_servo import GPIOServoController
from .camera_handler import CameraHandler
from .line_detector import LineDetector
from .motor_controller import MotorController
from .debug_display import DebugDisplay

__all__ = [
    "LineFollowingRobot",
    "ConfigManager", 
    "AudioServoController",
    "GPIOServoController",
    "CameraHandler",
    "LineDetector",
    "MotorController",
    "DebugDisplay"
]