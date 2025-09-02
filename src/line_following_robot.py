"""
Line Following Robot with Audio Servo Control

This module contains the main LineFollowingRobot class that orchestrates
all components for autonomous line following with audio-based servo control.
"""

import cv2
import numpy as np
import time
from typing import Optional, Tuple, Dict, Any

# Import modular components
from config_manager import ConfigManager
from audio_servo import AudioServoController
from gpio_servo import GPIOServoController
from camera_handler import CameraHandler
from line_detector import LineDetector
from motor_controller import MotorController
from debug_display import DebugDisplay
from constants import DEFAULT_CONFIG_PATH, ServoCommand
from logging_config import get_logger, log_session_start, log_session_end
from exceptions import CameraInitializationError, ConfigurationException

class LineFollowingRobot:
    """
    Main controller class for a line-following robot with configurable servo control.
    
    This robot uses computer vision to detect white lines on dark backgrounds
    and controls servos through either audio signals (via headphone jack) or 
    GPIO pins (direct servo control).
    
    Attributes:
        config_manager: Handles configuration loading/saving
        camera_handler: Manages camera operations
        line_detector: Processes images to detect lines
        motor_controller: Calculates motor control commands
        servo_controller: Sends control signals (audio or GPIO)
        debug_display: Provides visual debugging interface
    """
    
    def __init__(self, camera_index: int = 0, use_config_camera: bool = False, use_audio_servo: bool = False) -> None:
        """
        Initialize the line following robot with configurable servo control.
        
        Args:
            camera_index: Camera index (0 for main camera, 1 for secondary)
            use_config_camera: If True, use camera_index from config file instead of parameter
            use_audio_servo: If True, use audio servo control; if False, use GPIO servo control
            
        Raises:
            ConfigurationException: If configuration cannot be loaded
        """
        self.logger = get_logger(__name__)
        self.use_audio_servo = use_audio_servo
        servo_type = "audio" if use_audio_servo else "GPIO"
        
        # Log robot session start
        robot_session_name = f"LineFollowingRobot ({servo_type} servo, camera {camera_index})"
        log_session_start(self.logger, robot_session_name)
        
        self.logger.info(f"Initializing LineFollowingRobot with camera {camera_index} and {servo_type} servo control")
        
        # Configuration management
        self._load_configuration(camera_index, use_config_camera)
        
        # Robot state
        self.line_center_x: Optional[int] = None
        self.frame_center_x: Optional[int] = None
        self.running: bool = False
        
        # Initialize components
        self._initialize_components()
        
        self.logger.info("LineFollowingRobot initialization complete")
        
        # Store session name for cleanup
        servo_type = "audio" if self.use_audio_servo else "GPIO"
        self._session_name = f"LineFollowingRobot ({servo_type} servo, camera {self.camera_index})"
    
    def _load_configuration(self, camera_index: int, use_config_camera: bool = False) -> None:
        """Load and apply configuration settings."""
        try:
            self.config_manager = ConfigManager(DEFAULT_CONFIG_PATH)
            config = self.config_manager.load_config()
            
            # Apply configuration
            # Use config camera_index only if use_config_camera is True, otherwise use provided camera_index
            if use_config_camera:
                self.camera_index = config.get("camera_index", camera_index)
                self.logger.info(f"Using camera index from config: {self.camera_index}")
            else:
                self.camera_index = camera_index
                self.logger.info(f"Using provided camera index: {self.camera_index}")
                
            self.frame_width = config["frame_width"]
            self.frame_height = config["frame_height"]
            self.roi_height = config["roi_height"]
            self.roi_y_offset = config["roi_y_offset"]
            self.center_tolerance = config["center_tolerance"]
            self.blur_kernel = config["blur_kernel"]
            self.threshold_value = config["threshold_value"]
            
            self.logger.info(f"Configuration loaded from: {DEFAULT_CONFIG_PATH}")
            
        except Exception as e:
            raise ConfigurationException(f"Failed to load configuration: {e}")
    
    def _initialize_components(self) -> None:
        """Initialize all robot components."""
        config = self.config_manager.load_config()
        
        self.camera_handler = CameraHandler(
            self.camera_index, 
            self.frame_width, 
            self.frame_height
        )
        
        self.line_detector = LineDetector(
            min_line_length=config["min_line_length"],
            max_line_gap=config["max_line_gap"],
            hough_threshold=config["hough_threshold"]
        )
        
        self.motor_controller = MotorController(
            base_throttle=config["base_throttle"],
            steering_gain=config["steering_gain"],
            throttle_gain=config["throttle_gain"]
        )
        
        # Initialize servo controller based on configuration
        if self.use_audio_servo:
            self.servo_controller = AudioServoController(
                frequency=config["frequency"]
            )
            self.servo_controller.update_offsets(
                config["offset_left"], 
                config["offset_right"]
            )
            self.logger.info("Audio servo controller initialized")
        else:
            self.servo_controller = GPIOServoController()
            self.logger.info("GPIO servo controller initialized")
        
        # Maintain backward compatibility for audio_servo attribute
        self.audio_servo = self.servo_controller if self.use_audio_servo else None
        
        # Debug display will be initialized only when needed (in GUI mode)
        self.debug_display = None
    
    def save_config(self) -> None:
        """Save current settings to configuration file."""
        config = {
            "camera_index": self.camera_index,
            "frame_width": self.frame_width,
            "frame_height": self.frame_height,
            "roi_height": self.roi_height,
            "roi_y_offset": self.roi_y_offset,
            "center_tolerance": self.center_tolerance,
            "blur_kernel": self.blur_kernel,
            "threshold_value": self.threshold_value,
            "min_line_length": self.line_detector.min_line_length,
            "max_line_gap": self.line_detector.max_line_gap,
            "hough_threshold": self.line_detector.hough_threshold,
            "steering_gain": self.motor_controller.steering_gain,
            "throttle_gain": self.motor_controller.throttle_gain,
            "base_throttle": self.motor_controller.base_throttle,
        }
        
        # Add servo-specific configuration
        if self.use_audio_servo and hasattr(self.servo_controller, 'frequency'):
            config["frequency"] = self.servo_controller.frequency
            config["offset_left"] = self.servo_controller.offset_left
            config["offset_right"] = self.servo_controller.offset_right
        else:
            # For GPIO servo, we still need these fields for backward compatibility
            config["frequency"] = 320  # Default frequency
            config["offset_left"] = 0
            config["offset_right"] = 0
        
        self.config_manager.save_config(config)
        self.logger.info("Configuration saved successfully")
    
    # Parameter update methods for trackbars
    def update_threshold(self, val: int) -> None:
        """Update binary threshold value."""
        self.threshold_value = val
    
    def update_blur_kernel(self, val: int) -> None:
        """Update blur kernel size (ensures odd number)."""
        self.blur_kernel = val if val % 2 == 1 else val + 1
    
    def update_base_throttle(self, val: int) -> None:
        """Update base throttle value."""
        self.motor_controller.update_gains(base_throttle=val)
    
    def update_steering_gain(self, val: int) -> None:
        """Update steering gain (converted from trackbar scale)."""
        self.motor_controller.update_gains(steering_gain=val / 10.0)
    
    def update_throttle_gain(self, val: int) -> None:
        """Update throttle gain (converted from trackbar scale)."""
        self.motor_controller.update_gains(throttle_gain=val / 10.0)
    
    def update_roi_height(self, val: int) -> None:
        """Update ROI height with minimum constraint."""
        self.roi_height = max(50, val)  # Minimum height of 50 pixels
    
    def update_roi_y_offset(self, val: int) -> None:
        """Update ROI Y offset."""
        self.roi_y_offset = val
    
    def update_min_line_length(self, val: int) -> None:
        """Update minimum line length for detection."""
        self.line_detector.update_parameters(min_line_length=val)
    
    def update_max_line_gap(self, val: int) -> None:
        """Update maximum line gap for detection."""
        self.line_detector.update_parameters(max_line_gap=val)
    
    def update_hough_threshold(self, val: int) -> None:
        """Update Hough transform threshold."""
        self.line_detector.update_parameters(hough_threshold=val)
    
    def initialize_camera(self) -> bool:
        """
        Initialize the camera system.
        
        Returns:
            True if camera initialized successfully, False otherwise
            
        Raises:
            CameraInitializationError: If camera fails to initialize
        """
        try:
            success = self.camera_handler.initialize_camera()
            if not success:
                raise CameraInitializationError("Camera hardware initialization failed")
            return success
        except Exception as e:
            self.logger.error(f"Camera initialization failed: {e}")
            raise CameraInitializationError(f"Camera initialization error: {e}")
    
    def get_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Get frame from camera.
        
        Returns:
            Tuple of (success, frame) where success is bool and frame is numpy array
        """
        return self.camera_handler.get_frame()
    
    def preprocess_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, int]:
        """
        Preprocess frame for white line detection on black background.
        
        Args:
            frame: Input camera frame
            
        Returns:
            Tuple of (roi, gray, binary, roi_y_start)
        """
        return self.camera_handler.preprocess_frame(
            frame, 
            self.roi_height, 
            self.roi_y_offset, 
            self.blur_kernel, 
            self.threshold_value
        )
    
    def detect_line(self, binary: np.ndarray) -> Tuple[Optional[Any], Optional[int]]:
        """
        Detect white line using computer vision.
        
        Args:
            binary: Binary processed image
            
        Returns:
            Tuple of (line_coordinates, line_center_x)
        """
        return self.line_detector.detect_line(binary)
    
    def calculate_control(self) -> Tuple[str, float]:
        """
        Calculate control signal based on line position.
        
        Returns:
            Tuple of (command_type, steering_intensity)
        """
        command, intensity = self.motor_controller.calculate_control(
            self.line_center_x, 
            self.frame_center_x, 
            self.frame_width
        )
        return command, intensity
    
    def send_motor_command(self, command: str, intensity: float) -> None:
        """
        Send motor command to robot via servo control.
        
        Servo channel mapping:
        - Left channel/pin: Throttle control 
        - Right channel/pin: Steering control
        
        Args:
            command: Command type (STOP, FORWARD, TURN, SHARP_TURN)
            intensity: Command intensity (0-100)
        """
        # Get motor command values from motor controller
        throttle_servo, steering_servo = self.motor_controller.get_motor_commands()
        
        if command == ServoCommand.STOP.value:
            throttle_servo = 0
            steering_servo = 0
        
        # Send to servos (works with both audio and GPIO controllers)
        self.servo_controller.set_motors(int(throttle_servo), int(steering_servo))
    
    def draw_debug_info(self, frame: np.ndarray, roi: np.ndarray, binary: np.ndarray, 
                       line_coords: Optional[Any], roi_y_start: int) -> np.ndarray:
        """
        Draw debug information on frame.
        
        Args:
            frame: Original camera frame
            roi: Region of interest
            binary: Binary processed image
            line_coords: Detected line coordinates
            roi_y_start: ROI starting Y position
            
        Returns:
            Debug display frame with overlays
        """
        # Calculate frame center for consistency
        self.frame_center_x = self.frame_width // 2
        
        # Only draw debug info if debug display is available
        if self.debug_display is not None:
            return self.debug_display.draw_debug_info(
                frame, roi, binary, line_coords, roi_y_start,
                self.line_center_x, self.frame_center_x, self.frame_width, 
                self.roi_height, self.motor_controller, self.threshold_value
            )
        else:
            # Return the original frame if no debug display
            return frame
    
    def run(self, no_gui: bool = False) -> None:
        """
        Main loop for the robot.

        Args:
            no_gui: If True, run the robot without GUI components
        """
        # Initialize camera before starting
        if not self.initialize_camera():
            self.logger.error("Failed to initialize camera")
            return
            
        # Calculate frame center
        self.frame_center_x = self.frame_width // 2
        
        # Setup debug interface only if GUI is enabled
        if not no_gui:
            # Initialize debug display only when needed
            if self.debug_display is None:
                self.debug_display = DebugDisplay()
            self.debug_display.setup_trackbars(self)
        
        self.running = True

        try:
            while self.running:
                # Capture frame
                success, frame = self.get_frame()
                if not success:
                    self.logger.warning("Failed to capture frame")
                    continue

                # Preprocess frame
                roi, gray, binary, roi_y_start = self.preprocess_frame(frame)

                # Detect line (call once and reuse results)
                line_coords, line_center_x = self.line_detector.detect_line(binary)
                
                # Calculate control commands
                command, intensity = self.motor_controller.calculate_control(
                    line_center_x, self.frame_center_x, self.frame_width
                )

                # Get motor commands
                throttle_command, steering_command = self.motor_controller.get_motor_commands()

                # Send commands to servo controller
                self.servo_controller.set_motors(throttle_command, steering_command)

                # If GUI is enabled, update debug display
                if not no_gui and self.debug_display is not None:
                    # Draw debug information and show display
                    debug_display = self.draw_debug_info(
                        frame, roi, binary, line_coords, roi_y_start
                    )
                    self.debug_display.show(debug_display)
                    
                    # Handle keyboard input for GUI mode
                    if self._handle_keyboard_input():
                        break

        except KeyboardInterrupt:
            self.logger.info("Robot stopped by user")
        finally:
            self.running = False
            self.cleanup()
            self.logger.info("Robot main loop exited")
    
    def _handle_keyboard_input(self) -> bool:
        """
        Handle keyboard input during operation.
        
        Returns:
            True if program should exit, False otherwise
        """
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            self.logger.info("Quit command received")
            return True
        elif key == ord('r'):
            self.logger.info("Reset command received")
            self.line_center_x = None
            self.motor_controller.reset()
        elif key == ord('s'):
            self.logger.info("Stop motors command received")
            self.servo_controller.set_motors(0, 0)
            time.sleep(0.5)
        elif key == ord('c'):
            self.logger.info("Save configuration command received")
            self.save_config()
        
        return False
    
    def cleanup(self) -> None:
        """Clean up all robot resources."""
        self.logger.info("Starting robot cleanup...")
        self.running = False
        
        # Stop all motors
        self.servo_controller.set_motors(0, 0)
        time.sleep(0.1)
        
        # Clean up components
        self.servo_controller.cleanup()
        self.camera_handler.cleanup()
        if self.debug_display is not None:
            self.debug_display.cleanup()
        
        self.logger.info("Robot cleanup completed successfully")
        
        # Log robot session end
        if hasattr(self, '_session_name'):
            log_session_end(self.logger, self._session_name, "Robot cleanup completed")

# Example usage
if __name__ == "__main__":
    from main import main
    main()