"""
Custom exceptions for the line following robot system.
"""

class RobotException(Exception):
    """Base exception for robot-related errors"""
    pass

class CameraException(RobotException):
    """Exception raised for camera-related errors"""
    pass

class CameraInitializationError(CameraException):
    """Exception raised when camera fails to initialize"""
    pass

class CameraFrameError(CameraException):
    """Exception raised when camera fails to capture frame"""
    pass

class AudioServoException(RobotException):
    """Exception raised for audio servo system errors"""
    pass

class AudioStreamError(AudioServoException):
    """Exception raised when audio stream fails"""
    pass

class ConfigurationException(RobotException):
    """Exception raised for configuration-related errors"""
    pass

class ConfigurationLoadError(ConfigurationException):
    """Exception raised when configuration fails to load"""
    pass

class ConfigurationSaveError(ConfigurationException):
    """Exception raised when configuration fails to save"""
    pass

class LineDetectionException(RobotException):
    """Exception raised for line detection errors"""
    pass

class MotorControlException(RobotException):
    """Exception raised for motor control errors"""
    pass