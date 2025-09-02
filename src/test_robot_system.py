#!/usr/bin/env python3
"""
Robot System Test Script

This script tests the line-following robot system components without requiring
hardware. It verifies that all modules can be imported and instantiated correctly.
"""

import logging
import os
import sys
from pathlib import Path

def setup_test_logging():
    """Setup logging for tests."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def test_imports():
    """Test that all modules can be imported."""
    print("=" * 50)
    print("TESTING MODULE IMPORTS")
    print("=" * 50)
    
    modules_to_test = [
        'constants',
        'exceptions', 
        'interfaces',
        'utils',
        'logging_config',
        'config_manager',
        'line_detector',
        'camera_handler',
        'motor_controller',
        'audio_servo',
        'debug_display',
        'line_following_robot',
        'main'
    ]

    failed_modules = []

    for module in modules_to_test:
        try:
            __import__(module)
            print(f'✓ {module}')
        except Exception as e:
            print(f'✗ {module}: {e}')
            failed_modules.append(module)

    if failed_modules:
        print(f'\n❌ Failed modules: {failed_modules}')
        return False
    else:
        print('\n✅ All modules imported successfully!')
        return True

def test_component_instantiation():
    """Test component instantiation."""
    print("\n" + "=" * 50)
    print("TESTING COMPONENT INSTANTIATION")
    print("=" * 50)
    
    try:
        # Test Config Manager
        from config_manager import ConfigManager
        from constants import DEFAULT_CONFIG_PATH
        
        config_manager = ConfigManager(DEFAULT_CONFIG_PATH)
        config = config_manager.load_config()
        print('✓ ConfigManager instantiated and config loaded')
        
        # Test Motor Controller
        from motor_controller import MotorController
        motor_controller = MotorController(
            base_throttle=config['base_throttle'],
            steering_gain=config['steering_gain'],
            throttle_gain=config['throttle_gain']
        )
        print('✓ MotorController instantiated')
        
        # Test Line Detector
        from line_detector import LineDetector
        line_detector = LineDetector(
            min_line_length=config['min_line_length'],
            max_line_gap=config['max_line_gap'],
            hough_threshold=config['hough_threshold']
        )
        print('✓ LineDetector instantiated')
        
        # Test Audio Servo (import only - requires audio hardware)
        from audio_servo import AudioServoController
        print('✓ AudioServoController imported (requires audio hardware to instantiate)')
        
        # Test Debug Display
        from debug_display import DebugDisplay
        debug_display = DebugDisplay()
        print('✓ DebugDisplay instantiated')
        debug_display.cleanup()
        print('✓ DebugDisplay cleanup completed')
        
        print('\n✅ All components instantiated successfully!')
        return True
        
    except Exception as e:
        print(f'\n❌ Component instantiation failed: {e}')
        import traceback
        traceback.print_exc()
        return False

def test_configuration_system():
    """Test configuration loading and saving."""
    print("\n" + "=" * 50)
    print("TESTING CONFIGURATION SYSTEM")
    print("=" * 50)
    
    try:
        from config_manager import ConfigManager
        
        # Test with temporary config file
        test_config_path = "test_config_temp.json"
        
        # Test config creation
        config_manager = ConfigManager(test_config_path)
        config = config_manager.load_config()  # Creates default if not exists
        print('✓ Default configuration created')
        
        # Test config modification and saving
        config['test_value'] = 12345
        config_manager.save_config(config)
        print('✓ Configuration saved')
        
        # Test config loading
        loaded_config = config_manager.load_config()
        assert loaded_config['test_value'] == 12345
        print('✓ Configuration loaded and verified')
        
        # Cleanup
        if os.path.exists(test_config_path):
            os.remove(test_config_path)
        print('✓ Test configuration cleaned up')
        
        print('\n✅ Configuration system working correctly!')
        return True
        
    except Exception as e:
        print(f'\n❌ Configuration system test failed: {e}')
        import traceback
        traceback.print_exc()
        return False

def test_main_application():
    """Test main application functions."""
    print("\n" + "=" * 50)
    print("TESTING MAIN APPLICATION")
    print("=" * 50)
    
    try:
        # Test main module functions
        from main import print_instructions
        print('✓ Main module imported')
        
        # Test instructions (doesn't require hardware)
        print_instructions()
        print('✓ Instructions function working')
        
        # Test robot class import
        from line_following_robot import LineFollowingRobot
        print('✓ LineFollowingRobot class imported')
        
        print('\n✅ Main application components working!')
        print('Note: Full robot initialization requires camera hardware')
        return True
        
    except Exception as e:
        print(f'\n❌ Main application test failed: {e}')
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("Line Following Robot - System Test")
    print("=" * 50)
    print("This script tests the robot system without requiring hardware.")
    print("=" * 50)
    
    setup_test_logging()
    
    # Run all tests
    tests = [
        ("Module Imports", test_imports),
        ("Component Instantiation", test_component_instantiation),
        ("Configuration System", test_configuration_system),
        ("Main Application", test_main_application)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f'\n❌ {test_name} test crashed: {e}')
    
    # Final results
    print("\n" + "=" * 50)
    print("TEST RESULTS")
    print("=" * 50)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Robot system is ready to use.")
        print("\nTo run the robot (requires camera and audio hardware):")
        print("python3 main.py")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
