"""
Motor Controller Module

This module handles motor control calculations and command generation
for the line-following robot.
"""

import numpy as np
from typing import Tuple, Optional
from constants import ServoCommand
from logging_config import get_logger

class MotorController:
    """
    Handles motor control calculations and command generation.
    
    This class calculates appropriate throttle and steering commands based on
    line detection results and applies configurable gain values for fine-tuning.
    
    Attributes:
        base_throttle: Base forward power (0-100)
        steering_gain: Steering sensitivity multiplier
        throttle_gain: Throttle sensitivity multiplier
        throttle_value: Current throttle command
        steering_value: Current steering command  
        pixels_to_center: Distance from line to frame center
    """
    
    # Control thresholds
    SHARP_TURN_THRESHOLD = 50
    MEDIUM_TURN_THRESHOLD = 20
    SHARP_TURN_THROTTLE_REDUCTION = 0.8
    MEDIUM_TURN_THROTTLE_REDUCTION = 0.9
    
    def __init__(self, base_throttle: int = 30, steering_gain: float = 1.0, 
                 throttle_gain: float = 1.0) -> None:
        """
        Initialize motor controller.
        
        Args:
            base_throttle: Base forward power (0-100)
            steering_gain: Steering sensitivity multiplier
            throttle_gain: Throttle sensitivity multiplier
        """
        self.logger = get_logger(__name__)
        
        self.base_throttle = base_throttle
        self.steering_gain = steering_gain
        self.throttle_gain = throttle_gain
        
        # Control state
        self.throttle_value = 0
        self.steering_value = 0
        self.pixels_to_center = 0
        
        self.logger.info(f"MotorController initialized with base_throttle={base_throttle}, "
                        f"steering_gain={steering_gain}, throttle_gain={throttle_gain}")
    
    def calculate_control(self, line_center_x: Optional[int], frame_center_x: Optional[int], 
                         frame_width: int) -> Tuple[str, float]:
        """
        Calculate control signal based on line position.
        
        Args:
            line_center_x: X position of detected line center
            frame_center_x: X position of frame center
            frame_width: Width of the camera frame
            
        Returns:
            Tuple of (command_type, steering_intensity)
        """
        if line_center_x is None or frame_center_x is None:
            return self._handle_no_line_detected()
        
        return self._calculate_line_following_control(line_center_x, frame_center_x, frame_width)
    
    def _handle_no_line_detected(self) -> Tuple[str, float]:
        """Handle case when no line is detected."""
        self.throttle_value = 0
        self.steering_value = 0
        self.pixels_to_center = 0
        return ServoCommand.STOP.value, 0.0
    
    def _calculate_line_following_control(self, line_center_x: int, frame_center_x: int, 
                                        frame_width: int) -> Tuple[str, float]:
        """Calculate control when line is detected."""
        self.pixels_to_center = line_center_x - frame_center_x
        
        # Calculate steering value (-100 to +100) with gain
        max_pixels = frame_width // 2
        raw_steering = (self.pixels_to_center / max_pixels) * 100
        self.steering_value = np.clip(int(raw_steering * self.steering_gain), -100, 100)
        
        # Determine command type and throttle based on steering requirement
        command, throttle_multiplier = self._determine_command_type(abs(self.steering_value))
        
        # Apply throttle calculation
        base_throttle_adjusted = int(self.base_throttle * self.throttle_gain)
        self.throttle_value = int(base_throttle_adjusted * throttle_multiplier)
        self.throttle_value = np.clip(self.throttle_value, 0, 100)
        
        return command, abs(self.steering_value)
    
    def _determine_command_type(self, steering_intensity: float) -> Tuple[str, float]:
        """
        Determine command type based on steering intensity.
        
        Args:
            steering_intensity: Absolute steering value
            
        Returns:
            Tuple of (command_type, throttle_multiplier)
        """
        if steering_intensity > self.SHARP_TURN_THRESHOLD:
            return ServoCommand.SHARP_TURN.value, self.SHARP_TURN_THROTTLE_REDUCTION
        elif steering_intensity > self.MEDIUM_TURN_THRESHOLD:
            return ServoCommand.TURN.value, self.MEDIUM_TURN_THROTTLE_REDUCTION
        else:
            return ServoCommand.FORWARD.value, 1.0
    
    def get_motor_commands(self) -> Tuple[int, int]:
        """
        Get current motor command values.
        
        Returns:
            Tuple of (throttle_servo, steering_servo) values clamped to valid range
        """
        throttle_servo = np.clip(self.throttle_value, -100, 100)
        steering_servo = np.clip(self.steering_value, -100, 100)
        
        return int(throttle_servo), int(steering_servo)
    
    def update_gains(self, base_throttle: Optional[int] = None, 
                    steering_gain: Optional[float] = None, 
                    throttle_gain: Optional[float] = None) -> None:
        """
        Update control gains.
        
        Args:
            base_throttle: New base throttle value
            steering_gain: New steering gain
            throttle_gain: New throttle gain
        """
        if base_throttle is not None:
            self.base_throttle = base_throttle
            self.logger.debug(f"Updated base_throttle to {base_throttle}")
            
        if steering_gain is not None:
            self.steering_gain = steering_gain
            self.logger.debug(f"Updated steering_gain to {steering_gain}")
            
        if throttle_gain is not None:
            self.throttle_gain = throttle_gain
            self.logger.debug(f"Updated throttle_gain to {throttle_gain}")
    
    def reset(self) -> None:
        """Reset control values to initial state."""
        self.throttle_value = 0
        self.steering_value = 0
        self.pixels_to_center = 0
        self.logger.info("Motor controller reset to initial state")