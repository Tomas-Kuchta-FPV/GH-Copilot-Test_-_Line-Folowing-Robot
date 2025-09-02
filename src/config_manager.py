"""
Configuration Manager Module

This module handles loading and saving of robot configuration settings
with proper error handling and validation.
"""

import json
import os
from typing import Dict, Any
from pathlib import Path
from logging_config import get_logger
from exceptions import ConfigurationLoadError, ConfigurationSaveError
from interfaces import ConfigManagerInterface
from constants import (
    CameraDefaults, ProcessingDefaults, LineDetectionDefaults,
    MotorDefaults, AudioDefaults
)

class ConfigManager(ConfigManagerInterface):
    """
    Handles loading and saving of robot configuration settings.
    
    This class manages persistent storage of robot configuration parameters
    with default values and validation.
    
    Attributes:
        config_file: Path to configuration file
        default_config: Default configuration values
    """
    
    def __init__(self, config_file_path: str) -> None:
        """
        Initialize configuration manager.
        
        Args:
            config_file_path: Path to configuration file
        """
        self.logger = get_logger(__name__)
        self.config_file = Path(config_file_path)
        self.default_config = self._create_default_config()
        
        self.logger.info(f"ConfigManager initialized with file: {config_file_path}")
    
    def _create_default_config(self) -> Dict[str, Any]:
        """Create default configuration dictionary."""
        return {
            # Camera settings
            "camera_index": 0,
            "frame_width": CameraDefaults.WIDTH,
            "frame_height": CameraDefaults.HEIGHT,
            "roi_height": CameraDefaults.ROI_HEIGHT,
            "roi_y_offset": CameraDefaults.ROI_Y_OFFSET,
            
            # Image processing settings
            "center_tolerance": ProcessingDefaults.CENTER_TOLERANCE,
            "blur_kernel": ProcessingDefaults.BLUR_KERNEL,
            "threshold_value": ProcessingDefaults.THRESHOLD,
            
            # Line detection settings
            "min_line_length": LineDetectionDefaults.MIN_LINE_LENGTH,
            "max_line_gap": LineDetectionDefaults.MAX_LINE_GAP,
            "hough_threshold": LineDetectionDefaults.HOUGH_THRESHOLD,
            
            # Motor control settings
            "steering_gain": MotorDefaults.STEERING_GAIN,
            "throttle_gain": MotorDefaults.THROTTLE_GAIN,
            "base_throttle": MotorDefaults.BASE_THROTTLE,
            
            # Audio servo settings
            "frequency": AudioDefaults.FREQUENCY,
            "offset_left": AudioDefaults.OFFSET_LEFT,
            "offset_right": AudioDefaults.OFFSET_RIGHT
        }
    
    def load_config(self) -> Dict[str, Any]:
        """
        Load settings from configuration file.
        
        Returns:
            Configuration dictionary with loaded or default values
            
        Raises:
            ConfigurationLoadError: If configuration cannot be loaded and defaults fail
        """
        try:
            if self.config_file.exists():
                config = self._load_from_file()
                self.logger.info(f"Configuration loaded from {self.config_file}")
                return {**self.default_config, **config}  # Merge with defaults
            else:
                # Create default config file
                self.save_config(self.default_config)
                self.logger.info(f"Created default configuration file: {self.config_file}")
                return self.default_config.copy()
                
        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
            self.logger.info("Using default settings")
            
            # Return defaults as fallback
            return self.default_config.copy()
    
    def _load_from_file(self) -> Dict[str, Any]:
        """Load configuration from file with validation."""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Validate configuration
            self._validate_config(config)
            return config
            
        except json.JSONDecodeError as e:
            raise ConfigurationLoadError(f"Invalid JSON in config file: {e}")
        except Exception as e:
            raise ConfigurationLoadError(f"Failed to read config file: {e}")
    
    def _validate_config(self, config: Dict[str, Any]) -> None:
        """
        Validate configuration values.
        
        Args:
            config: Configuration dictionary to validate
            
        Raises:
            ConfigurationLoadError: If configuration contains invalid values
        """
        # Basic type checking for critical parameters
        required_int_params = [
            "camera_index", "frame_width", "frame_height", "roi_height",
            "blur_kernel", "threshold_value", "base_throttle", "frequency"
        ]
        
        for param in required_int_params:
            if param in config and not isinstance(config[param], int):
                raise ConfigurationLoadError(f"Parameter '{param}' must be an integer")
        
        # Range validation for critical parameters
        if "threshold_value" in config:
            if not 0 <= config["threshold_value"] <= 255:
                raise ConfigurationLoadError("threshold_value must be between 0 and 255")
    
    def save_config(self, config_dict: Dict[str, Any]) -> None:
        """
        Save current settings to configuration file.
        
        Args:
            config_dict: Configuration dictionary to save
            
        Raises:
            ConfigurationSaveError: If configuration cannot be saved
        """
        try:
            # Create directory if it doesn't exist
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Validate before saving
            self._validate_config(config_dict)
            
            # Write to file with proper formatting
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=4, sort_keys=True)
            
            self.logger.info(f"Configuration saved to {self.config_file}")
            
        except Exception as e:
            error_msg = f"Error saving configuration: {e}"
            self.logger.error(error_msg)
            raise ConfigurationSaveError(error_msg)