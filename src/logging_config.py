"""
Logging configuration for the line following robot.
"""
import logging
import sys
import time
from pathlib import Path
from typing import Optional
from datetime import datetime

def setup_logging(log_level: str = "INFO", 
                 log_file: Optional[str] = None,
                 console_output: bool = True) -> logging.Logger:
    """
    Setup logging configuration for the robot system.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
        console_output: Whether to output logs to console
        
    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger("line_following_robot")
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)  # Always log everything to file
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def log_session_start(logger: logging.Logger, session_type: str = "Robot Application") -> None:
    """
    Log the start of a logging session with a clear marker.
    
    Args:
        logger: Logger instance to use
        session_type: Type of session being started (e.g., "Robot Application", "Test Session")
    """
    separator = "=" * 80
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    logger.info(separator)
    logger.info(f"SESSION START: {session_type}")
    logger.info(f"Timestamp: {timestamp}")
    logger.info(f"Session ID: {int(time.time())}")
    logger.info(separator)

def log_session_end(logger: logging.Logger, session_type: str = "Robot Application", 
                   exit_reason: str = "Normal completion") -> None:
    """
    Log the end of a logging session with a clear marker.
    
    Args:
        logger: Logger instance to use
        session_type: Type of session being ended
        exit_reason: Reason for session termination
    """
    separator = "=" * 80
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    logger.info(separator)
    logger.info(f"SESSION END: {session_type}")
    logger.info(f"End Timestamp: {timestamp}")
    logger.info(f"Exit Reason: {exit_reason}")
    logger.info(separator)

def get_logger(name: str = "line_following_robot") -> logging.Logger:
    """Get logger instance"""
    return logging.getLogger(name)

# Default logger setup - relative to project root
default_log_file = "logs/robot.log"
logger = setup_logging(log_file=default_log_file)