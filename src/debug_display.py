"""
Debug Display Module

This module handles debug visualization and display for the line-following robot,
providing real-time visual feedback and parameter adjustment interfaces.
"""

import cv2
import numpy as np
from typing import Optional, Any
from logging_config import get_logger
from utils import format_debug_text

class DebugDisplay:
    """
    Handles debug visualization and display.
    
    This class creates visual debugging interfaces including overlays on camera frames,
    parameter adjustment trackbars, and combined display views.
    
    Attributes:
        window_name: Name of the debug window
        logger: Logger instance for this class
    """
    
    # Display layout constants
    DISPLAY_WIDTH = 800
    DISPLAY_HEIGHT = 600
    SMALL_VIEW_WIDTH = 320
    SMALL_VIEW_HEIGHT = 240
    DEBUG_FRAME_WIDTH = 640
    DEBUG_FRAME_HEIGHT = 480
    
    # Color constants (BGR format)
    COLOR_ROI_RECT = (0, 255, 255)      # Yellow
    COLOR_CENTER_LINE = (255, 0, 0)      # Blue
    COLOR_DETECTED_LINE = (0, 255, 0)    # Green
    COLOR_LINE_CENTER = (0, 255, 0)      # Green
    COLOR_TEXT = (255, 255, 255)         # White
    
    def __init__(self, window_name: str = 'Line Following Debug') -> None:
        """
        Initialize debug display.
        
        Args:
            window_name: Name for the debug window
        """
        self.logger = get_logger(__name__)
        self.window_name = window_name
        self._setup_window()
        
        self.logger.info(f"DebugDisplay initialized with window: {window_name}")
    
    def _setup_window(self) -> None:
        """Setup the debug window with proper sizing."""
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, self.DISPLAY_WIDTH, self.DISPLAY_HEIGHT)
    
    def draw_debug_info(self, frame: np.ndarray, roi: np.ndarray, binary: np.ndarray, 
                       line_coords: Optional[Any], roi_y_start: int, 
                       line_center_x: Optional[int], frame_center_x: Optional[int], 
                       frame_width: int, roi_height: int, motor_controller: Any,
                       threshold_value: int) -> np.ndarray:
        """
        Draw debug information on frame and create combined display.
        
        Args:
            frame: Original camera frame
            roi: Region of interest
            binary: Binary processed image
            line_coords: Detected line coordinates
            roi_y_start: ROI starting Y position
            line_center_x: X position of detected line center
            frame_center_x: X position of frame center
            frame_width: Width of camera frame
            roi_height: Height of ROI
            motor_controller: Motor controller instance
            threshold_value: Current threshold value
            
        Returns:
            Combined debug display frame
        """
        debug_frame = frame.copy()
        
        # Draw visual overlays
        self._draw_roi_overlay(debug_frame, frame_width, roi_y_start, roi_height)
        self._draw_center_line(debug_frame, frame_center_x, roi_y_start, frame.shape[0])
        self._draw_detected_line(debug_frame, line_coords, line_center_x, roi_y_start, roi_height)
        
        # Add text information
        self._add_debug_text(debug_frame, motor_controller, threshold_value)
        
        # Create combined view
        final_display = self._create_combined_view(debug_frame, roi, binary)
        
        return final_display
    
    def _draw_roi_overlay(self, frame: np.ndarray, frame_width: int, 
                         roi_y_start: int, roi_height: int) -> None:
        """Draw ROI rectangle overlay."""
        cv2.rectangle(
            frame, 
            (0, roi_y_start), 
            (frame_width, roi_y_start + roi_height), 
            self.COLOR_ROI_RECT, 
            2
        )
    
    def _draw_center_line(self, frame: np.ndarray, frame_center_x: Optional[int], 
                         roi_y_start: int, frame_height: int) -> None:
        """Draw center reference line."""
        if frame_center_x is not None:
            cv2.line(
                frame, 
                (frame_center_x, roi_y_start), 
                (frame_center_x, frame_height), 
                self.COLOR_CENTER_LINE, 
                2
            )
    
    def _draw_detected_line(self, frame: np.ndarray, line_coords: Optional[Any], 
                           line_center_x: Optional[int], roi_y_start: int, 
                           roi_height: int) -> None:
        """Draw detected line and its center point."""
        if line_coords is None:
            return
        
        if len(line_coords) == 4:
            self._draw_line_coordinates(frame, line_coords, roi_y_start)
        
        # Draw line center point
        if line_center_x is not None:
            center_y = roi_y_start + roi_height // 2
            cv2.circle(frame, (line_center_x, center_y), 8, self.COLOR_LINE_CENTER, -1)
    
    def _draw_line_coordinates(self, frame: np.ndarray, line_coords: Any, 
                              roi_y_start: int) -> None:
        """Draw line coordinates based on format."""
        if isinstance(line_coords, tuple) and len(line_coords) == 4:
            # Check if it's Hough line format (x1, y1, x2, y2) or bounding box
            if all(isinstance(coord, (int, np.integer)) for coord in line_coords):
                x1, y1, x2, y2 = line_coords
                if abs(x2 - x1) > abs(y2 - y1):  # Likely Hough line
                    cv2.line(
                        frame, 
                        (x1, y1 + roi_y_start), 
                        (x2, y2 + roi_y_start), 
                        self.COLOR_DETECTED_LINE, 
                        3
                    )
                else:  # Likely bounding box
                    cv2.rectangle(
                        frame,
                        (x1, y1 + roi_y_start),
                        (x2, y2 + roi_y_start),
                        self.COLOR_DETECTED_LINE,
                        2
                    )
    
    def _add_debug_text(self, frame: np.ndarray, motor_controller: Any, 
                       threshold_value: int) -> None:
        """Add debug text information to frame."""
        text_items = [
            (format_debug_text("Pixels to center", motor_controller.pixels_to_center), (10, 30)),
            (format_debug_text("Throttle", motor_controller.throttle_value), (10, 60)),
            (format_debug_text("Steering", motor_controller.steering_value), (10, 90)),
            (format_debug_text("Threshold", threshold_value), (10, 120)),
            (format_debug_text("Base Throttle", motor_controller.base_throttle), (400, 30)),
            (format_debug_text("Throttle Gain", motor_controller.throttle_gain), (400, 60)),
            (format_debug_text("Steering Gain", motor_controller.steering_gain), (400, 90)),
        ]
        
        for text, position in text_items:
            cv2.putText(
                frame, text, position, 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                self.COLOR_TEXT, 2
            )
    
    def _create_combined_view(self, debug_frame: np.ndarray, roi: np.ndarray, 
                             binary: np.ndarray) -> np.ndarray:
        """Create combined view with multiple image displays."""
        # Convert binary to color for consistent display
        binary_colored = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
        
        # Resize smaller views
        roi_resized = cv2.resize(roi, (self.SMALL_VIEW_WIDTH, self.SMALL_VIEW_HEIGHT))
        binary_resized = cv2.resize(binary_colored, (self.SMALL_VIEW_WIDTH, self.SMALL_VIEW_HEIGHT))
        
        # Resize main debug view
        debug_resized = cv2.resize(debug_frame, (self.DEBUG_FRAME_WIDTH, self.DEBUG_FRAME_HEIGHT))
        
        # Combine views
        combined_top = np.hstack((roi_resized, binary_resized))
        final_display = np.vstack((debug_resized, combined_top))
        
        return final_display
    
    def show(self, display_frame):
        """Show the debug display"""
        cv2.imshow(self.window_name, display_frame)
    
    def setup_trackbars(self, robot_instance):
        """Setup trackbars for parameter adjustment"""
        cv2.createTrackbar('Threshold', self.window_name, 
                          robot_instance.threshold_value, 255, robot_instance.update_threshold)
        cv2.createTrackbar('Blur Kernel', self.window_name, 
                          robot_instance.blur_kernel, 15, robot_instance.update_blur_kernel)
        cv2.createTrackbar('Base Throttle', self.window_name, 
                          robot_instance.motor_controller.base_throttle, 100, robot_instance.update_base_throttle)
        cv2.createTrackbar('Steering Gain', self.window_name, 
                          int(robot_instance.motor_controller.steering_gain * 10), 20, robot_instance.update_steering_gain)
        cv2.createTrackbar('Throttle Gain', self.window_name, 
                          int(robot_instance.motor_controller.throttle_gain * 10), 20, robot_instance.update_throttle_gain)
        cv2.createTrackbar('ROI Height', self.window_name, 
                          robot_instance.roi_height, 300, robot_instance.update_roi_height)
        cv2.createTrackbar('ROI Y Offset', self.window_name, 
                          robot_instance.roi_y_offset, int(robot_instance.frame_height * 0.75), robot_instance.update_roi_y_offset)
        cv2.createTrackbar('Min Line Length', self.window_name, 
                          robot_instance.line_detector.min_line_length, 100, robot_instance.update_min_line_length)
        cv2.createTrackbar('Max Line Gap', self.window_name, 
                          robot_instance.line_detector.max_line_gap, 50, robot_instance.update_max_line_gap)
        cv2.createTrackbar('Hough Threshold', self.window_name, 
                          robot_instance.line_detector.hough_threshold, 100, robot_instance.update_hough_threshold)
    
    def cleanup(self) -> None:
        """Clean up display resources and destroy windows."""
        try:
            cv2.destroyAllWindows()
            self.logger.info("Debug display resources cleaned up successfully")
        except Exception as e:
            self.logger.error(f"Error during debug display cleanup: {e}")