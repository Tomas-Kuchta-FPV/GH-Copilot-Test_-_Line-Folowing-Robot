"""
Audio Servo Controller Module

This module provides audio-based servo control functionality through the headphone jack.
It generates PWM-like signals via audio channels to control servos.
"""

from typing import Optional, Tuple
import logging
import numpy as np
import sounddevice as sd

from logging_config import get_logger

logger = get_logger(__name__)


class AudioServoControllerError(Exception):
    """Custom exception for audio servo controller errors."""
    pass


class AudioServoController:
    """
    Handles audio-based servo control system via headphone jack.
    
    This class generates PWM-like signals through audio channels to control servos.
    Left channel controls throttle, right channel controls steering.
    
    Enhanced signal integrity features:
    - Conservative scaling of motor commands to prevent issues at extreme values
    - Buffer range checks to ensure proper high/low transitions
    - Minimum duty cycle samples to guarantee proper signal generation
    
    Args:
        frequency: Carrier frequency for servo control (Hz)
        sample_rate: Audio sampling frequency (Hz)
        
    Raises:
        AudioServoControllerError: If audio system initialization fails
    """
    
    # Class constants
    DEFAULT_FREQUENCY = 320
    DEFAULT_SAMPLE_RATE = 40000
    MOTOR_COMMAND_SCALE = 100/17  # Safer scaling (changed from 5)
    MOTOR_COMMAND_LIMIT = 17      # Conservative limit (changed from 20)
    PWM_CENTER_VALUE = 60
    PWM_LEFT_FULL = 40
    PWM_RIGHT_FULL = 80
    AUDIO_MIN_VALUE = -32767
    AUDIO_MAX_VALUE = 32767
    INITIAL_LEFT_VALUE = 200  # Triggers initialization
    INITIAL_RIGHT_VALUE = 100
    MIN_DUTY_SAMPLES = 8      # Minimum samples for high/low transition
    
    def __init__(self, frequency: int = DEFAULT_FREQUENCY, sample_rate: int = DEFAULT_SAMPLE_RATE) -> None:
        """Initialize the audio servo controller."""
        self.frequency = frequency
        self.duration = 1 / self.frequency
        self.sample_rate = sample_rate
        self.prev_left = self.INITIAL_LEFT_VALUE
        self.prev_right = self.INITIAL_RIGHT_VALUE
        self.offset_left = 0
        self.offset_right = 0

        # Initialize audio components
        self.current_signal = np.zeros((int(self.sample_rate * self.duration), 2), dtype=np.int16)
        self.stream: Optional[sd.OutputStream] = None
        
        try:
            self._initialize_audio_stream()
            logger.info("Audio servo system initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize audio servo system: {e}")
            raise AudioServoControllerError(f"Audio initialization failed: {e}")
    
    def _initialize_audio_stream(self) -> None:
        """
        Initialize the audio stream for servo control.
        
        Raises:
            AudioServoControllerError: If stream initialization fails
        """
        def audio_callback(outdata, frames, time_info, status):
            """Audio callback function - called continuously by sounddevice."""
            if status:
                logger.warning(f"Audio callback status: {status}")
            outdata[:] = self.current_signal

        try:
            self.stream = sd.OutputStream(
                samplerate=self.sample_rate,
                channels=2,
                dtype=np.int16,
                callback=audio_callback,
                blocksize=int(self.sample_rate * self.duration)
            )
            self.stream.start()
            logger.debug(f"Audio stream initialized: {self.sample_rate}Hz, blocksize={int(self.sample_rate * self.duration)}")
        except Exception as e:
            logger.error(f"Failed to initialize audio stream: {e}")
            raise AudioServoControllerError(f"Stream initialization failed: {e}")
    
    def set_motors(self, left: int, right: int) -> None:
        """
        Generate servo control signals and update audio output.
        
        Args:
            left: Left motor command (-100 to +100)
            right: Right motor command (-100 to +100)
        """
        # Apply offsets and scale motor commands
        scaled_left = self._scale_motor_command(left + self.offset_left)
        scaled_right = self._scale_motor_command(right + self.offset_right)

        if (scaled_left != self.prev_left) or (scaled_right != self.prev_right):
            try:
                self._generate_servo_signals(scaled_left, scaled_right)
                self.prev_left = scaled_left
                self.prev_right = scaled_right
                logger.debug(f"Motor commands updated: left={scaled_left}, right={scaled_right}")
            except Exception as e:
                logger.error(f"Failed to generate servo signals: {e}")
    
    def _scale_motor_command(self, command: int) -> int:
        """
        Scale and clamp motor command to valid range.
        
        Args:
            command: Raw motor command (-100 to +100)
            
        Returns:
            Scaled and clamped motor command (-17 to +17)
        """
        scaled = int(command / self.MOTOR_COMMAND_SCALE)
        return max(-self.MOTOR_COMMAND_LIMIT, min(self.MOTOR_COMMAND_LIMIT, scaled))
    
    def _generate_servo_signals(self, left: int, right: int) -> None:
        """
        Generate PWM-like signals for servo control.
        
        Args:
            left: Left motor command (scaled value)
            right: Right motor command (scaled value)
        """
        # Calculate duty cycles (pulse width in multiples of 0.025 ms = 25 µs)
        # 40 = full left, 60 = stop, 80 = full right (1ms / 1.5ms / 2ms)
        duty_left = int(self.PWM_CENTER_VALUE + left)
        duty_right = int(self.PWM_CENTER_VALUE - right)

        buffer_size = int(self.sample_rate * self.duration)
        
        # Enhanced bounds checking for signal integrity
        # Need at least MIN_DUTY_SAMPLES samples for proper high/low transitions
        min_duty = self.MIN_DUTY_SAMPLES
        max_duty = buffer_size - self.MIN_DUTY_SAMPLES
        
        # Apply bounds to ensure signal integrity
        duty_left = max(min_duty, min(max_duty, duty_left))
        duty_right = max(min_duty, min(max_duty, duty_right))
        
        # Log if we're approaching limits
        if abs(left) >= (self.MOTOR_COMMAND_LIMIT - 2) or abs(right) >= (self.MOTOR_COMMAND_LIMIT - 2):
            logger.debug(f"Signal integrity check: L={left}→duty={duty_left}, R={right}→duty={duty_right}, buffer={buffer_size}")
        
        # Generate new signal buffer
        new_signal = np.zeros((buffer_size, 2), dtype=np.int16)

        # Generate left channel (index 0)
        new_signal[:duty_left, 0] = self.AUDIO_MIN_VALUE
        new_signal[duty_left:, 0] = self.AUDIO_MAX_VALUE

        # Generate right channel (index 1)
        new_signal[:duty_right, 1] = self.AUDIO_MIN_VALUE
        new_signal[duty_right:, 1] = self.AUDIO_MAX_VALUE

        # Update the current signal
        self.current_signal = new_signal
    
    def update_offsets(self, offset_left: int, offset_right: int) -> None:
        """
        Update offset corrections for audio channels.
        
        Args:
            offset_left: Left channel offset correction
            offset_right: Right channel offset correction
        """
        self.offset_left = offset_left
        self.offset_right = offset_right
        logger.debug(f"Updated audio channel offsets: left={offset_left}, right={offset_right}")
    
    def cleanup(self) -> None:
        """
        Clean up audio resources and stop the stream.
        
        This method should be called when shutting down the controller
        to properly release audio resources.
        """
        try:
            if self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None
                logger.info("Audio servo system cleaned up successfully")
        except Exception as e:
            logger.error(f"Error during audio cleanup: {e}")
    
    def test_signal_integrity(self) -> None:
        """
        Test signal generation around problematic values.
        
        This method runs a series of tests with values near 100% to verify
        that the signal integrity mechanisms are working properly.
        """
        logger.info("=== Signal Integrity Test ===")
        test_values = [90, 95, 98, 99, 100, 101, 102, 105, 110]
        
        buffer_size = int(self.sample_rate * self.duration)
        logger.info(f"Buffer size: {buffer_size} samples at {self.frequency}Hz")
        logger.info("Input → Scaled → Duty → High samples")
        
        for val in test_values:
            # Simulate the scaling and duty calculation
            scaled = int(val / self.MOTOR_COMMAND_SCALE)
            scaled = max(-self.MOTOR_COMMAND_LIMIT, min(self.MOTOR_COMMAND_LIMIT, scaled))
                
            duty = int(self.PWM_CENTER_VALUE + scaled)
            
            # Apply bounds checking
            min_duty = self.MIN_DUTY_SAMPLES
            max_duty = buffer_size - self.MIN_DUTY_SAMPLES
            duty_clamped = max(min_duty, min(max_duty, duty))
            
            high_samples = buffer_size - duty_clamped
            
            status = ""
            if duty != duty_clamped:
                status += " [CLAMPED]"
            if high_samples <= self.MIN_DUTY_SAMPLES:
                status += " ⚠️ LOW-HIGH"
            if duty_clamped <= self.MIN_DUTY_SAMPLES:
                status += " ⚠️ HIGH-LOW"
                
            logger.info(f"{val:3d} → {scaled:3d} → {duty_clamped:3d} → {high_samples:3d}{status}")
        
        logger.info("=== End Signal Integrity Test ===")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensure cleanup."""
        self.cleanup()