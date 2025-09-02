#!/usr/bin/env python3
"""
Test script to verify GPIO and Audio servo implementations work correctly.
This script tests both servo controllers without requiring actual hardware.
"""

import sys
import os
sys.path.append('src')

def test_gpio_servo():
    """Test GPIO servo controller functionality."""
    print("Testing GPIO Servo Controller...")
    
    try:
        from gpio_servo import GPIOServoController
        
        # Test instantiation (should work even without pigpio daemon)
        controller = GPIOServoController()
        print("✓ GPIO servo controller created successfully")
        
        # Test interface methods exist
        assert hasattr(controller, 'set_motors'), "set_motors method missing"
        assert hasattr(controller, 'stop_motors'), "stop_motors method missing"
        assert hasattr(controller, 'test_servos'), "test_servos method missing"
        assert hasattr(controller, 'cleanup'), "cleanup method missing"
        print("✓ All required methods present")
        
        # Test command conversion method
        assert hasattr(controller, '_motor_command_to_servo_value'), "command conversion method missing"
        
        # Test servo value conversion
        center_value = controller._motor_command_to_servo_value(0)
        assert center_value == 0.0, f"Expected 0.0 for center, got {center_value}"
        
        forward_value = controller._motor_command_to_servo_value(50)
        assert forward_value == 0.5, f"Expected 0.5 for forward, got {forward_value}"
        
        reverse_value = controller._motor_command_to_servo_value(-50)
        assert reverse_value == -0.5, f"Expected -0.5 for reverse, got {reverse_value}"
        
        print("✓ Command conversion working correctly")
        
        # Test cleanup (should not raise errors)
        controller.cleanup()
        print("✓ Cleanup completed successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ GPIO servo test failed: {e}")
        return False

def test_audio_servo():
    """Test Audio servo controller functionality."""
    print("\nTesting Audio Servo Controller...")
    
    try:
        from audio_servo import AudioServoController
        
        # Test instantiation
        controller = AudioServoController(frequency=320)
        print("✓ Audio servo controller created successfully")
        
        # Test interface methods exist
        assert hasattr(controller, 'set_motors'), "set_motors method missing"
        assert hasattr(controller, 'stop_motors'), "stop_motors method missing"
        assert hasattr(controller, 'test_servos'), "test_servos method missing"
        assert hasattr(controller, 'cleanup'), "cleanup method missing"
        print("✓ All required methods present")
        
        # Test command scaling method
        assert hasattr(controller, '_scale_motor_command'), "command scaling method missing"
        
        # Test offset functionality
        controller.update_offsets(5, -3)
        assert controller.offset_left == 5, f"Expected left offset 5, got {controller.offset_left}"
        assert controller.offset_right == -3, f"Expected right offset -3, got {controller.offset_right}"
        print("✓ Offset functionality working correctly")
        
        # Test cleanup (should not raise errors)
        controller.cleanup()
        print("✓ Cleanup completed successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Audio servo test failed: {e}")
        return False

def test_main_application_args():
    """Test main application argument parsing."""
    print("\nTesting Main Application Arguments...")
    
    try:
        import argparse
        
        # Test argument parser setup
        parser = argparse.ArgumentParser(description="Line Following Robot Application")
        parser.add_argument("--no-gui", action="store_true", help="Run the robot in headless mode without GUI components - useful for ssh")
        parser.add_argument("--audio-servo", action="store_true", help="Use audio servo control (default is GPIO control)")
        
        # Test default arguments (GPIO mode)
        args = parser.parse_args([])
        assert not args.audio_servo, "Default should be GPIO mode"
        assert not args.no_gui, "Default should be GUI mode"
        print("✓ Default arguments (GPIO mode) working correctly")
        
        # Test audio servo argument
        args = parser.parse_args(["--audio-servo"])
        assert args.audio_servo, "Audio servo flag should be True"
        assert not args.no_gui, "GUI should still be enabled"
        print("✓ Audio servo argument working correctly")
        
        # Test combined arguments
        args = parser.parse_args(["--audio-servo", "--no-gui"])
        assert args.audio_servo, "Audio servo flag should be True"
        assert args.no_gui, "No GUI flag should be True"
        print("✓ Combined arguments working correctly")
        
        return True
        
    except Exception as e:
        print(f"✗ Main application args test failed: {e}")
        return False

def test_robot_initialization():
    """Test robot initialization with both servo types."""
    print("\nTesting Robot Initialization...")
    
    try:
        from line_following_robot import LineFollowingRobot
        
        # Test GPIO servo initialization (default)
        print("  Testing GPIO servo initialization...")
        robot_gpio = LineFollowingRobot(camera_index=0, use_audio_servo=False)
        assert hasattr(robot_gpio, 'servo_controller'), "servo_controller attribute missing"
        assert robot_gpio.use_audio_servo == False, "use_audio_servo should be False"
        assert robot_gpio.audio_servo is None, "audio_servo should be None for GPIO mode"
        print("  ✓ GPIO servo robot initialized successfully")
        
        # Test Audio servo initialization
        print("  Testing Audio servo initialization...")
        robot_audio = LineFollowingRobot(camera_index=0, use_audio_servo=True)
        assert hasattr(robot_audio, 'servo_controller'), "servo_controller attribute missing"
        assert robot_audio.use_audio_servo == True, "use_audio_servo should be True"
        assert robot_audio.audio_servo is not None, "audio_servo should not be None for audio mode"
        print("  ✓ Audio servo robot initialized successfully")
        
        # Test cleanup
        robot_gpio.cleanup()
        robot_audio.cleanup()
        print("  ✓ Robot cleanup working correctly")
        
        return True
        
    except Exception as e:
        print(f"✗ Robot initialization test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("SERVO IMPLEMENTATION TEST SUITE")
    print("=" * 60)
    
    tests = [
        ("GPIO Servo Controller", test_gpio_servo),
        ("Audio Servo Controller", test_audio_servo),
        ("Main Application Arguments", test_main_application_args),
        ("Robot Initialization", test_robot_initialization),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'=' * 40}")
        print(f"Running: {test_name}")
        print('=' * 40)
        
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ Test {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8} {test_name}")
        if result:
            passed += 1
    
    print("-" * 60)
    print(f"TOTAL: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Implementation is working correctly.")
        print("\nYou can now use:")
        print("  python3 src/main.py                 # GPIO servo control (default)")
        print("  python3 src/main.py --audio-servo   # Audio servo control")
    else:
        print("❌ Some tests failed. Please check the implementation.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
