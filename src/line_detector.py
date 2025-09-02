"""
Line Detector Module

This module handles line detection using computer vision techniques including
contour analysis and Hough Line Transform.
"""

import cv2
import numpy as np
from typing import Tuple, Optional, Any
from logging_config import get_logger
from interfaces import LineDetectorInterface
from constants import ProcessingDefaults

class LineDetector(LineDetectorInterface):
    """
    Handles line detection using various computer vision techniques.
    
    This class implements multiple line detection methods including contour-based
    detection for thick lines and Hough Line Transform for thin lines.
    
    Attributes:
        min_line_length: Minimum line length for Hough transform
        max_line_gap: Maximum gap between line segments
        hough_threshold: Threshold for Hough line detection
    """
    
    def __init__(self, min_line_length: int = 30, max_line_gap: int = 15, 
                 hough_threshold: int = 30) -> None:
        """
        Initialize line detector.
        
        Args:
            min_line_length: Minimum line length for Hough transform
            max_line_gap: Maximum gap between line segments  
            hough_threshold: Threshold for Hough line detection
        """
        self.logger = get_logger(__name__)
        
        self.min_line_length = min_line_length
        self.max_line_gap = max_line_gap
        self.hough_threshold = hough_threshold
        
        self.logger.info(f"LineDetector initialized with min_line_length={min_line_length}, "
                        f"max_line_gap={max_line_gap}, hough_threshold={hough_threshold}")
    
    def detect_line(self, binary: np.ndarray) -> Tuple[Optional[Any], Optional[int]]:
        """
        Detect white line using contour analysis and Hough Line Transform.
        
        Uses a two-method approach:
        1. Contour-based detection (good for thick white lines)
        2. Hough Line Transform (backup method for thin lines)
        
        Args:
            binary: Binary processed image
            
        Returns:
            Tuple of (line_coordinates, line_center_x)
        """
        # Method 1: Contour-based detection
        line_coords, line_center_x = self._detect_line_by_contours(binary)
        
        # Method 2: Hough Line Transform (backup method)
        if line_center_x is None:
            line_coords, line_center_x = self._detect_line_by_hough(binary)
        
        if line_center_x is not None:
            self.logger.debug(f"Line detected at center_x: {line_center_x}")
        
        return line_coords, line_center_x
    
    def _detect_line_by_contours(self, binary: np.ndarray) -> Tuple[Optional[Any], Optional[int]]:
        """
        Detect line using contour analysis (good for thick white lines).
        
        Args:
            binary: Binary processed image
            
        Returns:
            Tuple of (line_coordinates, line_center_x)
        """
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None, None
        
        # Find the largest contour (assuming it's the line)
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Check if contour meets minimum area threshold
        if cv2.contourArea(largest_contour) < ProcessingDefaults.MIN_CONTOUR_AREA:
            return None, None
        
        # Get bounding rectangle of the contour
        x, y, w, h = cv2.boundingRect(largest_contour)
        line_center_x = x + w // 2
        line_coords = (x, y, x + w, y + h)  # For visualization
        
        return line_coords, line_center_x
    
    def _detect_line_by_hough(self, binary: np.ndarray) -> Tuple[Optional[Any], Optional[int]]:
        """
        Detect line using Hough Line Transform (backup method).
        
        Args:
            binary: Binary processed image
            
        Returns:
            Tuple of (line_coordinates, line_center_x)
        """
        lines = cv2.HoughLinesP(
            binary, 
            rho=1, 
            theta=np.pi/180, 
            threshold=self.hough_threshold,
            minLineLength=self.min_line_length,
            maxLineGap=self.max_line_gap
        )
        
        if lines is None:
            return None, None
        
        # Find the longest line (assuming it's the line to follow)
        longest_line = self._find_longest_line(lines)
        
        if longest_line is None:
            return None, None
        
        x1, y1, x2, y2 = longest_line
        line_center_x = (x1 + x2) // 2
        
        return longest_line, line_center_x
    
    def _find_longest_line(self, lines: np.ndarray) -> Optional[np.ndarray]:
        """
        Find the longest line from detected lines.
        
        Args:
            lines: Array of detected lines
            
        Returns:
            Longest line coordinates or None
        """
        longest_line = None
        max_length = 0
        
        for line in lines:
            x1, y1, x2, y2 = line[0]
            length = np.sqrt((x2-x1)**2 + (y2-y1)**2)
            
            if length > max_length:
                max_length = length
                longest_line = line[0]
        
        return longest_line
    
    def update_parameters(self, min_line_length: Optional[int] = None, 
                         max_line_gap: Optional[int] = None, 
                         hough_threshold: Optional[int] = None) -> None:
        """
        Update line detection parameters.
        
        Args:
            min_line_length: New minimum line length
            max_line_gap: New maximum line gap
            hough_threshold: New Hough threshold
        """
        if min_line_length is not None:
            self.min_line_length = min_line_length
            self.logger.debug(f"Updated min_line_length to {min_line_length}")
            
        if max_line_gap is not None:
            self.max_line_gap = max_line_gap
            self.logger.debug(f"Updated max_line_gap to {max_line_gap}")
            
        if hough_threshold is not None:
            self.hough_threshold = hough_threshold
            self.logger.debug(f"Updated hough_threshold to {hough_threshold}")