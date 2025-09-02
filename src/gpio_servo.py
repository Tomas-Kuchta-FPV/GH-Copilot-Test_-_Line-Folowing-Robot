"""
GPIO Servo Controller Module

This module provides GPIO-based servo control functionality for Raspberry Pi.
It uses the gpiozero library with pigpio backend for precise servo control.
"""

from typing import Optional
import logging
import time
import subprocess
import socket

try:
    from gpiozero import Servo
    from gpiozero.pins.pigpio import PiGPIOFactory
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False

from interfaces import ServoControllerInterface
from constants import GPIODefaults
from logging_config import get_logger

logger = get_logger(__name__)


class GPIOServoControllerError(Exception):
    """Custom exception for GPIO servo controller errors."""
    pass


class GPIOServoController(ServoControllerInterface):
    """
    Handles GPIO-based servo control system for Raspberry Pi.
    
    This class uses GPIO pins to control servos directly.
    Pin mappings:
    - GPIO 18: Throttle/Left servo 
    - GPIO 19: Steering/Right servo
    
    Args:
        throttle_pin: GPIO pin for throttle servo (default: 18)
        steering_pin: GPIO pin for steering servo (default: 19)
        min_pulse_width: Minimum pulse width in seconds (default: 0.9ms)
        max_pulse_width: Maximum pulse width in seconds (default: 2.1ms)
        
    Raises:
        GPIOServoControllerError: If GPIO system initialization fails
    """
    
    @staticmethod
    def _check_pigpiod_daemon() -> bool:
        """
        Check if pigpiod daemon is running.
        
        Returns:
            True if pigpiod is running, False otherwise
        """
        try:
            # Try to connect to pigpiod on default port 8888
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', 8888))
            sock.close()
            return result == 0
        except Exception:
            return False
    
    @staticmethod
    def _print_pigpiod_warning() -> None:
        """Print helpful warning about pigpiod daemon setup."""
        print("\n" + "="*60)
        print("⚠️  WARNING: pigpiod daemon not running!")
        print("="*60)
        print("GPIO servo control requires the pigpiod daemon.")
        print("Please run the following commands:")
        print()
        print("  sudo pigpiod          # Start the daemon")
        print("  # OR")
        print("  sudo systemctl enable pigpiod")
        print("  sudo systemctl start pigpiod")
        print()
        print("After starting pigpiod, restart this application.")
        print("="*60)
        print()
    
    # Class constants
    def __init__(self, throttle_pin: int = GPIODefaults.THROTTLE_PIN, 
                 steering_pin: int = GPIODefaults.STEERING_PIN,
                 min_pulse_width: float = GPIODefaults.MIN_PULSE_WIDTH,
                 max_pulse_width: float = GPIODefaults.MAX_PULSE_WIDTH) -> None:
        """Initialize the GPIO servo controller."""
        
        if not GPIO_AVAILABLE:
            raise GPIOServoControllerError("GPIO libraries not available. Please install gpiozero and pigpio.")
        
        # Check if pigpiod daemon is running
        if not self._check_pigpiod_daemon():
            self._print_pigpiod_warning()
            raise GPIOServoControllerError(
                "pigpiod daemon not running. Please start pigpiod with 'sudo pigpiod' and try again."
            )
        
        self.throttle_pin = throttle_pin
        self.steering_pin = steering_pin
        self.min_pulse_width = min_pulse_width
        self.max_pulse_width = max_pulse_width
        
        # Initialize servo objects
        self.throttle_servo: Optional[Servo] = None
        self.steering_servo: Optional[Servo] = None
        self.factory: Optional[PiGPIOFactory] = None
        
        try:
            self._initialize_servos()
            logger.info("GPIO servo system initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize GPIO servo system: {e}")
            raise GPIOServoControllerError(f"GPIO initialization failed: {e}")
    
    def _initialize_servos(self) -> None:
        """
        Initialize the servo objects with pigpio factory.
        
        Raises:
            GPIOServoControllerError: If servo initialization fails
        """
        try:
            # Use pigpio factory for better precision
            self.factory = PiGPIOFactory()
            
            # Initialize throttle servo
            self.throttle_servo = Servo(
                self.throttle_pin,
                min_pulse_width=self.min_pulse_width,
                max_pulse_width=self.max_pulse_width,
                pin_factory=self.factory
            )
            
            # Initialize steering servo
            self.steering_servo = Servo(
                self.steering_pin,
                min_pulse_width=self.min_pulse_width,
                max_pulse_width=self.max_pulse_width,
                pin_factory=self.factory
            )
            
            # Set servos to center position
            self.throttle_servo.value = GPIODefaults.SERVO_CENTER_VALUE
            self.steering_servo.value = GPIODefaults.SERVO_CENTER_VALUE
            
            logger.debug(f"Servos initialized on pins {self.throttle_pin} (throttle) and {self.steering_pin} (steering)")
            
        except Exception as e:
            logger.error(f"Failed to initialize servos: {e}")
            raise GPIOServoControllerError(f"Servo initialization failed: {e}")
    
    def set_motors(self, left: int, right: int) -> None:
        """
        Set servo positions based on motor commands.
        
        Args:
            left: Left motor command (-100 to +100) - mapped to throttle
            right: Right motor command (-100 to +100) - mapped to steering
        """
        if not self.throttle_servo or not self.steering_servo:
            logger.error("Servos not initialized")
            return
        
        try:
            # Convert motor commands (-100 to +100) to servo values (-1.0 to +1.0)
            throttle_value = self._motor_command_to_servo_value(left)
            steering_value = self._motor_command_to_servo_value(right)
            
            # Apply servo commands
            self.throttle_servo.value = throttle_value
            self.steering_servo.value = steering_value
            
            logger.debug(f"Servo commands: throttle={throttle_value:.3f}, steering={steering_value:.3f}")
            
        except Exception as e:
            logger.error(f"Failed to set servo positions: {e}")
    
    def _motor_command_to_servo_value(self, command: int) -> float:
        """
        Convert motor command to servo value.
        
        Args:
            command: Motor command (-100 to +100)
            
        Returns:
            Servo value (-1.0 to +1.0)
        """
        # Clamp command to valid range
        command = max(-100, min(100, command))
        
        # Convert to servo range (-1.0 to +1.0)
        return command / 100.0
    
    def stop_motors(self) -> None:
        """Stop both servos by setting them to center position."""
        if self.throttle_servo and self.steering_servo:
            try:
                self.throttle_servo.value = GPIODefaults.SERVO_CENTER_VALUE
                self.steering_servo.value = GPIODefaults.SERVO_CENTER_VALUE
                logger.debug("Motors stopped - servos set to center position")
            except Exception as e:
                logger.error(f"Failed to stop motors: {e}")
    
    def test_servos(self) -> None:
        """Test servo movement by sweeping through range."""
        if not self.throttle_servo or not self.steering_servo:
            logger.error("Servos not initialized")
            return
        
        logger.info("Testing servo movement...")
        
        try:
            # Test sweep from -1.0 to +1.0 and back
            for i in range(-100, 101, 10):
                value = i / 100.0
                self.throttle_servo.value = value
                self.steering_servo.value = value
                logger.debug(f"Test position: {value:.1f}")
                time.sleep(0.1)
            
            # Return to center
            self.throttle_servo.value = GPIODefaults.SERVO_CENTER_VALUE
            self.steering_servo.value = GPIODefaults.SERVO_CENTER_VALUE
            
            logger.info("Servo test completed")
            
        except Exception as e:
            logger.error(f"Servo test failed: {e}")
    
    def cleanup(self) -> None:
        """
        Clean up GPIO resources and stop servos.
        
        This method should be called when shutting down the controller
        to properly release GPIO resources.
        """
        try:
            # Set servos to neutral position and close them
            if self.throttle_servo:
                self.throttle_servo.value = GPIODefaults.SERVO_CENTER_VALUE
                self.throttle_servo.close()
                self.throttle_servo = None
                
            if self.steering_servo:
                self.steering_servo.value = GPIODefaults.SERVO_CENTER_VALUE
                self.steering_servo.close()
                self.steering_servo = None
                
            # Close the factory connection properly
            if self.factory:
                self.factory.close()
                self.factory = None
                
            logger.info("GPIO servo system cleaned up successfully")
            
        except Exception as e:
            logger.error(f"Error during GPIO cleanup: {e}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()
