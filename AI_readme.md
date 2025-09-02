# 🤖 Line Following Robot

<div align="center">

![Robot Status](https://img.shields.io/badge/status-ready-brightgreen)
![Python Version](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Code Quality](https://img.shields.io/badge/code%20quality-refactored-success)

**An intelligent line-following robot with audio servo control and real-time visual feedback**

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Configuration](#-configuration) • [Development](#-development)

</div>

---

## 📋 Overview

This project implements a sophisticated line-following robot system that uses computer vision to detect and follow lines in real-time. The robot features dual servo control options (GPIO or audio), comprehensive debug visualization, and a highly configurable control system.

### 🎯 Key Capabilities

- **Real-time line detection** using OpenCV and Hough line transformation
- **Dual servo control**: GPIO pins (default) or audio output for motor control
- **Interactive debug display** with live parameter tuning
- **Robust error handling** and logging system
- **Configurable parameters** for different environments and track types
- **Hardware abstraction** for easy testing and development

---

## ✨ Features

### 🔍 Computer Vision
- **Advanced line detection** with contour and Hough line algorithms
- **ROI (Region of Interest)** processing for improved performance
- **Real-time preprocessing** with blur, threshold, and morphological operations
- **Multiple detection fallback methods** for robust line tracking

### 🎛️ Control System
- **PID-like control** with configurable gains
- **Adaptive steering** based on line deviation
- **Speed control** with throttle management
- **Emergency stop** and safety features

### 🔌 Servo Control Options
- **GPIO servo control** (default): Direct servo control via Raspberry Pi GPIO pins
- **Audio servo control** (legacy): Dual-channel audio output via headphone jack
- **Command-line selection**: Easy switching between control modes
- **Backward compatibility**: Existing configurations continue to work

### 🔊 Audio Servo Interface (Legacy Mode)
- **Dual-channel audio output** (left: throttle, right: steering)
- **High-frequency PWM signals** (320Hz default)
- **Servo position mapping** with configurable limits
- **Real-time audio stream processing**

### 🖥️ Debug & Monitoring
- **Live video display** with overlay information
- **Interactive trackbars** for real-time parameter adjustment
- **Comprehensive logging** system with file and console output
- **Performance metrics** and system status monitoring

### ⚙️ Configuration
- **JSON-based configuration** with live reload
- **Parameter validation** and error checking
- **Default fallback values** for robust operation
- **Easy tuning** through debug interface

---

## 🚀 Installation

### Prerequisites

- **Python 3.8+** (recommended: Python 3.9 or higher)
- **Camera** (USB webcam or Pi camera)
- **Audio output** (3.5mm headphone jack)
- **Servo motors** compatible with audio PWM signals

### System Dependencies

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install python3-pip python3-venv
sudo apt install libopencv-dev python3-opencv
sudo apt install portaudio19-dev python3-pyaudio
```

#### macOS
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install python opencv portaudio
```

#### Windows
```powershell
# Install Python from python.org
# Install Git from git-scm.com
# Additional dependencies will be installed via pip
```

### Python Environment Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "tulák po krasu"
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Linux/Mac
   # OR
   venv\Scripts\activate     # On Windows
   ```

3. **Install Python dependencies**
   ```bash
   pip install --upgrade pip
   pip install opencv-python sounddevice numpy
   pip install typing-extensions  # For older Python versions
   ```

4. **Verify installation**
   ```bash
   python3 src/test_robot_system.py
   ```

   You should see:
   ```
   🎉 ALL TESTS PASSED! Robot system is ready to use.
   ```

---

## 🎮 Usage

## 🎮 Usage

### Quick Start

#### Option 1: GPIO Servo Control (Default)
1. **Connect hardware**
   - Connect USB camera
   - Connect throttle servo to GPIO Pin 18
   - Connect steering servo to GPIO Pin 19
   - Ensure pigpio daemon is running: `sudo pigpiod`

2. **Run the robot**
   ```bash
   python3 src/main.py
   ```

#### Option 2: Audio Servo Control (Legacy)
1. **Connect hardware**
   - Connect USB camera
   - Connect headphone cable to servo controller
   - Ensure servo motors are properly connected

2. **Run the robot**
   ```bash
   python3 src/main.py --audio-servo
   ```

#### Additional Options
To run the robot in headless mode without GUI components:
```bash
python3 src/main.py --no-gui                    # GPIO servo, no GUI
python3 src/main.py --audio-servo --no-gui      # Audio servo, no GUI
```

3. **Use debug interface** (if GUI is enabled)
   - Adjust trackbars for optimal line detection
   - Use keyboard controls in the debug window
   - Monitor real-time performance

### Keyboard Controls

| Key | Action |
|-----|--------|
| `q` | Quit application |
| `r` | Reset to default parameters |
| `s` | Emergency stop (stop all motors) |
| `c` | Save current configuration |
| `ESC` | Emergency quit |

### Servo Control Mapping

#### GPIO Mode (Default)
- **GPIO Pin 18 (Throttle)**: Controls forward/backward movement
- **GPIO Pin 19 (Steering)**: Controls left/right steering

#### Audio Mode (Legacy)
- **Left Channel (Throttle)**: Controls forward/backward movement
- **Right Channel (Steering)**: Controls left/right steering

### Configuration Files

The robot uses `line_following_config.json` for storing parameters:

```json
{
    "base_throttle": 30,        // Base forward speed (0-100)
    "steering_gain": 1.0,       // Steering sensitivity
    "throttle_gain": 1.0,       // Throttle sensitivity
    "threshold_value": 120,     // Line detection threshold
    "hough_threshold": 30,      // Hough line detection sensitivity
    "roi_height": 100,          // Region of interest height
    "camera_index": 0,          // Camera device index
    "frequency": 320            // Audio frequency (Hz)
}
```

---

## ⚙️ Configuration

### Tuning Parameters

#### Line Detection
- **Threshold Value** (80-180): Adjust for line contrast
- **Blur Kernel** (3-15): Reduce noise, must be odd
- **ROI Height** (50-200): Height of detection area
- **Hough Threshold** (20-50): Line detection sensitivity

#### Motor Control
- **Base Throttle** (0-100): Forward speed when line is centered
- **Steering Gain** (0.1-2.0): Steering response sensitivity
- **Throttle Gain** (0.1-2.0): Speed control sensitivity

#### Camera Settings
- **Frame Size**: 640x480 (default) or 320x240 for better performance
- **Camera Index**: 0 (default), try 1-3 for multiple cameras
- **ROI Y Offset**: Vertical position of detection area

### Environment-Specific Settings

#### Bright Indoor Lighting
```json
{
    "threshold_value": 140,
    "blur_kernel": 3,
    "hough_threshold": 35
}
```

#### Outdoor/Variable Lighting
```json
{
    "threshold_value": 100,
    "blur_kernel": 7,
    "hough_threshold": 25
}
```

#### High-Speed Track
```json
{
    "base_throttle": 50,
    "steering_gain": 1.5,
    "throttle_gain": 0.8
}
```

---

## 🔧 Development

### Project Structure

```
📁 Project Root
├── 📁 src/                    # Source code
│   ├── 🐍 main.py            # Application entry point
│   ├── 🐍 line_following_robot.py  # Main robot controller
│   ├── 🐍 camera_handler.py  # Camera management
│   ├── 🐍 line_detector.py   # Line detection algorithms
│   ├── 🐍 motor_controller.py # Motor control logic
│   ├── 🐍 audio_servo.py     # Audio servo interface
│   ├── 🐍 debug_display.py   # Debug visualization
│   ├── 🐍 config_manager.py  # Configuration management
│   └── 🐍 test_robot_system.py # System tests
├── 📁 logs/                   # Log files
├── 📁 tests/                  # Test scripts
├── 📄 line_following_config.json # Configuration file
└── 📄 README.md              # This file
```

### Testing

#### System Test (No Hardware Required)
```bash
python3 src/test_robot_system.py
```

#### Component Tests
```bash
# Test camera
python3 tests/camera_controls.py

# Test motors
python3 tests/motor_test.py
```

#### Manual Testing
```bash
# Test with debug mode
python3 src/main.py --debug

# Test specific camera
python3 src/main.py --camera 1
```

### Code Quality

The codebase follows Python best practices:
- ✅ **Type hints** throughout
- ✅ **Comprehensive logging**
- ✅ **Error handling** with custom exceptions
- ✅ **Modular design** with interfaces
- ✅ **Documentation** with detailed docstrings
- ✅ **Configuration management**
- ✅ **Resource management** with proper cleanup

### Adding New Features

1. **Create feature branch**
   ```bash
   git checkout -b feature/new-feature
   ```

2. **Follow existing patterns**
   - Add type hints
   - Include logging
   - Write tests
   - Update documentation

3. **Test thoroughly**
   ```bash
   python3 src/test_robot_system.py
   ```

---

## 🔍 Troubleshooting

### Common Issues

#### Camera Not Found
```bash
# List available cameras
ls /dev/video*

# Test camera access
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera failed')"
```

#### Audio Issues
```bash
# List audio devices
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Test audio output
python3 -c "import sounddevice as sd; import numpy as np; sd.play(np.sin(2*np.pi*440*np.linspace(0,1,44100)), 44100)"
```

#### Line Detection Problems
- Check lighting conditions
- Adjust threshold value
- Verify line contrast
- Clean camera lens

#### Performance Issues
- Reduce frame size in configuration
- Lower ROI height
- Close other applications
- Check CPU usage

### Debug Mode

Enable verbose logging:
```bash
export PYTHONPATH="/path/to/project/src"
python3 src/main.py --log-level DEBUG
```

View logs:
```bash
tail -f logs/robot.log
```

---

## 📊 Performance

### System Requirements
- **Minimum**: Raspberry Pi 3B+, 1GB RAM
- **Recommended**: Raspberry Pi 4, 4GB RAM, or PC
- **Camera**: 30fps capable USB camera
- **Storage**: 500MB free space

### Optimization Tips
- Use 320x240 resolution for better performance
- Optimize ROI size for your track
- Adjust frame rate if needed
- Monitor CPU usage during operation

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Guidelines
- Follow PEP 8 style guide
- Add type hints to all functions
- Include comprehensive docstrings
- Write tests for new features
- Update documentation

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- OpenCV community for computer vision tools
- SoundDevice developers for audio interface
- Python community for excellent libraries
- Contributors and testers

---

<div align="center">

**Built with ❤️ for robotics education and development**

[⬆ Back to top](#-line-following-robot)

</div>