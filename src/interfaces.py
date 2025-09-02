"""
Abstract base classes and interfaces for the robot system.
"""
from abc import ABC, abstractmethod
from typing import Tuple, Optional, Any
import numpy as np

class CameraInterface(ABC):
    """Abstract interface for camera handlers"""
    
    @abstractmethod
    def initialize_camera(self) -> bool:
        """Initialize the camera"""
        pass
    
    @abstractmethod
    def get_frame(self) -> Tuple[bool, Any]:
        """Get a frame from the camera"""
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """Clean up camera resources"""
        pass

class LineDetectorInterface(ABC):
    """Abstract interface for line detection algorithms"""
    
    @abstractmethod
    def detect_line(self, binary_image: np.ndarray) -> Tuple[Optional[Any], Optional[int]]:
        """Detect line in binary image"""
        pass
    
    @abstractmethod
    def update_parameters(self, **kwargs) -> None:
        """Update detection parameters"""
        pass

class MotorControllerInterface(ABC):
    """Abstract interface for motor controllers"""
    
    @abstractmethod
    def calculate_control(self, line_center_x: Optional[int], 
                         frame_center_x: Optional[int], 
                         frame_width: int) -> Tuple[str, float]:
        """Calculate control command"""
        pass
    
    @abstractmethod
    def get_motor_commands(self) -> Tuple[int, int]:
        """Get motor command values"""
        pass
    
    @abstractmethod
    def reset(self) -> None:
        """Reset controller state"""
        pass

class ServoControllerInterface(ABC):
    """Abstract interface for servo controllers"""
    
    @abstractmethod
    def set_motors(self, left: int, right: int) -> None:
        """Set motor values"""
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """Clean up resources"""
        pass

class ConfigManagerInterface(ABC):
    """Abstract interface for configuration managers"""
    
    @abstractmethod
    def load_config(self) -> dict:
        """Load configuration"""
        pass
    
    @abstractmethod
    def save_config(self, config: dict) -> None:
        """Save configuration"""
        pass