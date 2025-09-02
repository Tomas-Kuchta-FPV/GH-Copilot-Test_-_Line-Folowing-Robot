"""
Camera Handler Module

This module handles camera initialization, frame capture, and image preprocessing
for the line-following robot.
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from logging_config import get_logger
from exceptions import CameraInitializationError, CameraFrameError
from utils import ensure_odd_kernel_size, validate_roi_parameters
from interfaces import CameraInterface

class CameraHandler(CameraInterface):
    """
    Handles camera initialization and frame processing.
    
    This class manages camera operations including initialization, frame capture,
    and image preprocessing optimized for white line detection on dark backgrounds.
    
    Attributes:
        camera_index: Camera device index
        frame_width: Target frame width
        frame_height: Target frame height
        cap: OpenCV VideoCapture object
    """
    
    def __init__(self, camera_index: int = 0, frame_width: int = 640, 
                 frame_height: int = 480) -> None:
        """
        Initialize camera handler.
        
        Args:
            camera_index: Camera device index (0 for main camera)
            frame_width: Target frame width in pixels
            frame_height: Target frame height in pixels
        """
        self.logger = get_logger(__name__)
        
        self.camera_index = camera_index
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.cap: Optional[cv2.VideoCapture] = None
        
        self.logger.info(f"CameraHandler initialized for camera {camera_index}, "
                        f"resolution {frame_width}x{frame_height}")
    
    def initialize_camera(self) -> bool:
        """
        Initialize camera system.
        
        Returns:
            True if camera initialized successfully, False otherwise
            
        Raises:
            CameraInitializationError: If camera cannot be opened or configured
        """
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                raise CameraInitializationError(f"Cannot open camera {self.camera_index}")
            
            # Configure camera properties
            self._configure_camera_properties()
            
            # Test frame capture
            ret, _ = self.cap.read()
            if not ret:
                raise CameraInitializationError("Camera opened but cannot capture frames")
            
            self.logger.info(f"Camera {self.camera_index} initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Camera initialization failed: {e}")
            if self.cap:
                self.cap.release()
                self.cap = None
            return False
    
    def _configure_camera_properties(self) -> None:
        """Configure camera properties for optimal line detection."""
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
        
        # Set manual exposure for consistent lighting
        self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
        
        self.logger.debug("Camera properties configured")
    
    def get_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Get frame from camera.
        
        Returns:
            Tuple of (success, frame) where success indicates if frame was captured
            
        Raises:
            CameraFrameError: If camera is not initialized
        """
        if self.cap is None:
            raise CameraFrameError("Camera not initialized")
        
        ret, frame = self.cap.read()
        
        if not ret:
            self.logger.warning("Failed to capture frame")
            return False, None
            
        return True, frame
    
    def preprocess_frame(self, frame: np.ndarray, roi_height: int, roi_y_offset: int, 
                        blur_kernel: int, threshold_value: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray, int]:
        """
        Preprocess frame for white line detection on black background.
        
        Args:
            frame: Input camera frame
            roi_height: Height of region of interest
            roi_y_offset: Y offset for ROI positioning
            blur_kernel: Gaussian blur kernel size
            threshold_value: Binary threshold value
            
        Returns:
            Tuple of (roi, gray, binary, roi_y_start)
        """
        # Resize frame to target dimensions
        frame = cv2.resize(frame, (self.frame_width, self.frame_height))
        
        # Extract region of interest
        roi, roi_y_start = self._extract_roi(frame, roi_height, roi_y_offset)
        
        # Convert to grayscale
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        
        # Apply preprocessing pipeline
        binary = self._apply_preprocessing_pipeline(gray, blur_kernel, threshold_value)
        
        return roi, gray, binary, roi_y_start
    
    def _extract_roi(self, frame: np.ndarray, roi_height: int, 
                    roi_y_offset: int) -> Tuple[np.ndarray, int]:
        """
        Extract region of interest from frame.
        
        Args:
            frame: Input frame
            roi_height: Height of ROI
            roi_y_offset: Y offset from bottom
            
        Returns:
            Tuple of (roi_frame, roi_y_start)
        """
        # Validate and adjust ROI parameters
        roi_height, roi_y_offset = validate_roi_parameters(
            roi_height, roi_y_offset, self.frame_height
        )
        
        # Calculate ROI boundaries
        roi_y_end = self.frame_height - roi_y_offset
        roi_y_start = max(0, roi_y_end - roi_height)
        roi_y_end = min(self.frame_height, roi_y_start + roi_height)
        
        # Extract ROI
        roi = frame[roi_y_start:roi_y_end, 0:self.frame_width]
        
        return roi, roi_y_start
    
    def _apply_preprocessing_pipeline(self, gray: np.ndarray, blur_kernel: int, 
                                    threshold_value: int) -> np.ndarray:
        """
        Apply image preprocessing pipeline for line detection.
        
        Args:
            gray: Grayscale image
            blur_kernel: Blur kernel size
            threshold_value: Binary threshold value
            
        Returns:
            Binary processed image
        """
        # Ensure odd kernel size
        blur_kernel = ensure_odd_kernel_size(blur_kernel)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (blur_kernel, blur_kernel), 0)
        
        # Binary threshold to isolate white line from black background
        _, binary = cv2.threshold(blurred, threshold_value, 255, cv2.THRESH_BINARY)
        
        # Apply morphological operations to clean up the binary image
        binary = self._apply_morphological_operations(binary)
        
        return binary
    
    def _apply_morphological_operations(self, binary: np.ndarray) -> np.ndarray:
        """Apply morphological operations to clean up binary image."""
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        
        # Close gaps in the line
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # Remove small noise
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        
        return binary
    
    def cleanup(self) -> None:
        """Clean up camera resources."""
        if self.cap:
            self.cap.release()
            self.cap = None
            self.logger.info("Camera resources cleaned up")