"""
Utility functions for the line following robot.
"""
import cv2
import numpy as np
import glob
from typing import List, Tuple, Optional
from constants import CameraIndex

def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value between min and max"""
    return max(min_val, min(max_val, value))

def ensure_odd_kernel_size(size: int) -> int:
    """Ensure kernel size is odd for OpenCV operations"""
    return size if size % 2 == 1 else size + 1

def calculate_line_length(x1: int, y1: int, x2: int, y2: int) -> float:
    """Calculate length of a line segment"""
    return np.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def scale_to_range(value: float, old_min: float, old_max: float, 
                  new_min: float, new_max: float) -> float:
    """Scale a value from one range to another"""
    old_range = old_max - old_min
    new_range = new_max - new_min
    if old_range == 0:
        return new_min
    return (((value - old_min) * new_range) / old_range) + new_min

def scan_available_cameras() -> List[int]:
    """
    Scan for available cameras and return list of working camera indices.
    
    Returns:
        List of working camera indices
    """
    print("Scanning for cameras...")
    available_cameras = []
    
    # Check for cameras in /dev/video*
    video_devices = glob.glob('/dev/video*')
    
    for i, device in enumerate(sorted(video_devices)):
        # Try to open each camera to see if it works
        test_cap = cv2.VideoCapture(i)
        if test_cap.isOpened():
            # Try to read a frame to verify it's working
            ret, _ = test_cap.read()
            if ret:
                available_cameras.append(i)
                print(f"Camera {i} - Working")
            else:
                # Don't print failure messages to keep output clean
                pass
        test_cap.release()
    
    if available_cameras:
        print(f"Found {len(available_cameras)} working camera(s): {available_cameras}")
    else:
        print("No cameras found. Please check your connections.")
    
    return available_cameras

def create_morphological_kernel(size: int = 3, shape: int = cv2.MORPH_RECT) -> np.ndarray:
    """Create morphological operation kernel"""
    return cv2.getStructuringElement(shape, (size, size))

def apply_morphological_operations(binary: np.ndarray) -> np.ndarray:
    """Apply standard morphological operations to clean up binary image"""
    kernel = create_morphological_kernel(3)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)  # Close gaps
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)   # Remove noise
    return binary

def validate_roi_parameters(roi_height: int, roi_y_offset: int, 
                           frame_height: int) -> Tuple[int, int]:
    """
    Validate and adjust ROI parameters.
    
    Args:
        roi_height: Height of ROI
        roi_y_offset: Y offset of ROI
        frame_height: Frame height
        
    Returns:
        Tuple of validated (roi_height, roi_y_offset)
    """
    # Ensure minimum ROI height
    roi_height = max(50, roi_height)
    
    # Ensure ROI fits within frame
    roi_y_offset = clamp(roi_y_offset, 0, frame_height - roi_height)
    
    return roi_height, roi_y_offset

def format_debug_text(label: str, value: any, precision: int = 1) -> str:
    """Format text for debug display"""
    if isinstance(value, float):
        return f"{label}: {value:.{precision}f}"
    else:
        return f"{label}: {value}"