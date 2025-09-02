#!/usr/bin/env python3
"""
Line Following Robot with Audio Servo Control - Main Entry Point

This module provides the main entry point for the line following robot system.
It handles camera scanning, user interaction, and robot initialization.
"""

import cv2
import json
import os
import glob
import logging
import argparse
from typing import List, Optional, Tuple

from line_following_robot import LineFollowingRobot
from logging_config import get_logger, log_session_start, log_session_end

logger = get_logger(__name__)


class RobotMainError(Exception):
    """Custom exception for main application errors."""
    pass

def scan_available_cameras() -> List[int]:
    """
    Scan for available cameras in the system.
    
    Returns:
        List of available camera indices
        
    Raises:
        RobotMainError: If no cameras are found
    """
    print("Scanning for cameras...")
    logger.info("Scanning for available cameras...")
    available_cameras = []
    
    # Check for cameras in /dev/video*
    video_devices = glob.glob('/dev/video*')
    logger.debug(f"Found video devices: {video_devices}")
    
    for i, device in enumerate(sorted(video_devices)):
        # Try to open each camera to see if it works
        test_cap = cv2.VideoCapture(i)
        try:
            if test_cap.isOpened():
                # Try to read a frame to verify it's working
                ret, _ = test_cap.read()
                if ret:
                    available_cameras.append(i)
                    logger.info(f"Camera {i}: {device} - Working")
                    print(f"Camera {i} - Working")
                else:
                    logger.warning(f"Camera {i}: {device} - Found but not accessible")
            else:
                logger.warning(f"Camera {i}: {device} - Not accessible")
        finally:
            test_cap.release()
    
    if not available_cameras:
        print("No working cameras found. Please check your connections.")
        raise RobotMainError("No working cameras found")
    
    print(f"Found {len(available_cameras)} working camera(s): {available_cameras}")
    return available_cameras

def get_camera_choice(available_cameras: List[int]) -> Tuple[int, bool]:
    """
    Get camera choice from user input or configuration.
    
    Args:
        available_cameras: List of available camera indices
        
    Returns:
        Tuple of (selected camera index, whether to use config default)
    """
    # Check if we have a saved configuration
    config_file = "/home/tomas/Documents/projects_synced/electronics/tulák po krasu/line_following_config.json"
    default_camera = 0
    
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                default_camera = config.get("camera_index", 0)
                print(f"Found saved camera setting: {default_camera}")
                logger.debug(f"Loaded camera configuration: {default_camera}")
        except Exception as e:
            logger.warning(f"Failed to load camera configuration: {e}")
    
    # Flag to track if cameras have been scanned
    cameras_scanned = len(available_cameras) > 0
    
    while True:
        if cameras_scanned:
            # Only show available cameras if we've already scanned
            print(f"\nAvailable working cameras: {available_cameras}")
            
            # Check if default camera is available
            if default_camera not in available_cameras and available_cameras:
                print(f"Note: Default camera {default_camera} is not available.")
                suggested_camera = available_cameras[0]
                print(f"Using camera {suggested_camera} as alternative.")
                default_camera = suggested_camera
        
        print("\nWhat would you like to do?")
        print("1. Use default camera (press ENTER)")
        print(f"   Current default: {default_camera}" + 
              (" (Available)" if cameras_scanned and default_camera in available_cameras else 
               " (Not verified - may not be available)" if not cameras_scanned else 
               " (NOT AVAILABLE - will need to select another camera)"))
        print("2. Choose a specific camera (enter camera number)")
        print("3. Search for available cameras (enter 's')")
        
        try:
            choice = input("\nYour choice (ENTER/number/s): ")
            
            # Option 3: Search for cameras
            if choice.lower() == 's':
                from utils import scan_available_cameras
                available_cameras = scan_available_cameras()
                cameras_scanned = True
                
                if not available_cameras:
                    print("No cameras found. Please check your connections.")
                continue  # Return to main menu after search
            
            # Option 1: Use default camera
            elif choice.strip() == '':
                if not cameras_scanned:
                    # Try to verify the default camera if we haven't scanned yet
                    print(f"Checking camera {default_camera}...")
                    test_cap = cv2.VideoCapture(default_camera)
                    if test_cap.isOpened():
                        ret, _ = test_cap.read()
                        if ret:
                            print(f"Camera {default_camera} is working.")
                            camera_choice = default_camera
                            use_config_camera = True
                            test_cap.release()
                            break
                        else:
                            print(f"Camera {default_camera} is not working properly.")
                            test_cap.release()
                            continue
                    else:
                        print(f"Camera {default_camera} cannot be accessed.")
                        test_cap.release()
                        continue
                elif default_camera in available_cameras:
                    camera_choice = default_camera
                    use_config_camera = True
                    logger.info(f"Using default camera from config ({camera_choice})")
                    print(f"Using default camera from config ({camera_choice})")
                    break
                else:
                    print(f"Error: Default camera {default_camera} is not available.")
                    if available_cameras:
                        print(f"Please select from available cameras: {available_cameras}")
                    else:
                        print("No cameras are currently available. Try searching again.")
                    continue
            
            # Option 2: Choose specific camera
            else:
                camera_choice = int(choice)
                
                if not cameras_scanned:
                    # Try to verify the chosen camera if we haven't scanned yet
                    print(f"Checking camera {camera_choice}...")
                    test_cap = cv2.VideoCapture(camera_choice)
                    if test_cap.isOpened():
                        ret, _ = test_cap.read()
                        if ret:
                            print(f"Camera {camera_choice} is working.")
                            use_config_camera = False
                            test_cap.release()
                            break
                        else:
                            print(f"Camera {camera_choice} is not working properly.")
                            test_cap.release()
                            continue
                    else:
                        print(f"Camera {camera_choice} cannot be accessed.")
                        test_cap.release()
                        continue
                elif camera_choice not in available_cameras:
                    print(f"Warning: Camera {camera_choice} not detected in available cameras list.")
                    confirm = input(f"Do you still want to try using camera {camera_choice}? (y/n): ")
                    if confirm.lower() != 'y':
                        continue
                
                use_config_camera = False
                logger.info(f"User selected camera {camera_choice}")
                print(f"Using user-selected camera {camera_choice}")
                break
                
        except ValueError:
            print(f"Invalid input. Please enter a valid option.")
    
    return camera_choice, use_config_camera

def print_instructions(use_audio_servo: bool = False) -> None:
    """Print comprehensive setup and usage instructions."""
    servo_type = "Audio" if use_audio_servo else "GPIO"
    
    instructions = [
        "\n" + "=" * 50,
        "SETUP INSTRUCTIONS:",
        "=" * 50,
    ]
    
    if use_audio_servo:
        instructions.extend([
            "1. Connect headphone cable to servo controller",
            "2. Mount the camera around 45 degrees angle looking down",
            "3. Ensure white line is clearly visible",
            "4. Adjust trackbars for optimal line detection",
        ])
    else:
        instructions.extend([
            "1. Connect servos to GPIO pins (Pin 18: Throttle, Pin 19: Steering)",
            "2. Ensure pigpio daemon is running (sudo pigpiod)",
            "3. Mount the camera around 45 degrees angle looking down",
            "4. Ensure white line is clearly visible",
            "5. Adjust trackbars for optimal line detection",
        ])
    
    instructions.extend([
        "=" * 50,
        "\nCamera Selection (at startup):",
        "- Option 1: Press ENTER to use default camera",
        "- Option 2: Enter camera number for specific camera",
        "- Option 3: Enter 's' to search for available cameras",
        "- Your choice overrides config until you save with 'c'",
        "=" * 50,
    ])
    
    if use_audio_servo:
        instructions.extend([
            "\nAudio Channel Mapping:",
            "- Left Channel:  Throttle control (servo 0)",
            "- Right Channel: Steering control (servo 2)",
        ])
    else:
        instructions.extend([
            "\nGPIO Pin Mapping:",
            "- GPIO Pin 18:  Throttle control (servo 0)",
            "- GPIO Pin 19: Steering control (servo 2)",
        ])
    
    instructions.extend([
        "=" * 50,
        "\nGain Controls (via trackbars):",
        "- Base Throttle: 0-100 (base forward power)",
        "- Throttle Gain: 0.1-2.0 (throttle sensitivity)",
        "- Steering Gain: 0.1-2.0 (steering sensitivity)",
        "  * Lower gain = less sensitive/smoother",
        "  * Higher gain = more sensitive/aggressive",
        "=" * 50,
        "\nControls in debug window:",
        "- 'q' to quit",
        "- 'r' to reset",
        "- 's' to stop motors",
        "- 'c' to save configuration (including current camera)",
        "- Adjust trackbars for tuning",
        "=" * 50
    ])
    
    for line in instructions:
        print(line)
    
    logger.info("Setup instructions displayed to user")

def main() -> None:
    """
    Main entry point for the line following robot application.
    
    Raises:
        RobotMainError: If initialization or execution fails
    """
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Line Following Robot Application")
    parser.add_argument("--no-gui", action="store_true", help="Run the robot in headless mode without GUI components - useful for ssh")
    parser.add_argument("--audio-servo", action="store_true", help="Use audio servo control (default is GPIO control)")
    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Log session start
    servo_type = "Audio" if args.audio_servo else "GPIO"
    session_name = f"Line Following Robot Application ({servo_type} Servo)"
    log_session_start(logger, session_name)
    
    logger.info("Starting Line Following Robot application")
    
    # Display application info
    servo_type = "Audio" if args.audio_servo else "GPIO"
    app_info = [
        f"Line Following Robot with {servo_type} Servo Control",
        "=" * 50,
        "Features:",
        f"- {servo_type}-based servo control",
        "- Left channel/pin: Throttle control",
        "- Right channel/pin: Steering control", 
        "- Adjustable gains for fine-tuning response",
        "- Enhanced camera selection (default, manual, or search)",
        "- Optimized for: WHITE line on BLACK background",
        "=" * 50
    ]
    
    for line in app_info:
        print(line)
    
    try:
        # Get camera choice without initial scanning
        # We'll pass an empty list and let the user decide whether to scan
        camera_choice, use_config_camera = get_camera_choice([])
        
        # Create and start robot
        logger.info(f"Initializing robot with camera {camera_choice} and {servo_type} servo control")
        robot = LineFollowingRobot(camera_index=camera_choice, use_config_camera=use_config_camera, use_audio_servo=args.audio_servo)
        
        print(f"\nInitializing camera {camera_choice}...")
        
        # Print instructions if GUI is enabled
        if not args.no_gui:
            print_instructions(use_audio_servo=args.audio_servo)
        
        # Start the robot
        logger.info("Starting robot main loop")
        robot.run(no_gui=args.no_gui)
        
        # Log successful completion
        log_session_end(logger, session_name, "Normal completion")
        
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
        print("\nApplication stopped by user")
        log_session_end(logger, session_name, "User interrupt (Ctrl+C)")
    except RobotMainError as e:
        logger.error(f"Robot application error: {e}")
        print(f"Error: {e}")
        log_session_end(logger, session_name, f"Application error: {e}")
    except Exception as e:
        # Check if it's a GPIO servo error
        error_msg = str(e)
        if "pigpiod" in error_msg or "GPIO" in error_msg:
            logger.error(f"GPIO servo initialization failed: {e}")
            print(f"\n❌ GPIO servo initialization failed!")
            print("💡 Try running with audio servo control instead:")
            print(f"   python3 src/main.py --audio-servo{' --no-gui' if args.no_gui else ''}")
            log_session_end(logger, session_name, f"GPIO servo error: {e}")
        else:
            logger.error(f"Unexpected error: {e}")
            print(f"Unexpected error: {e}")
            log_session_end(logger, session_name, f"Unexpected error: {e}")
        raise

if __name__ == "__main__":
    main()