import numpy as np
import sounddevice as sd
import time

frequency = 320           # carrier frequency for servo - 50, 100, 200, 250, 320, 400 Hz
duration = 1 / frequency  # duration of one sample in seconds
sample_rate = 40000       # audio sampling frequency
prev_left = 200           # previous left motor value (200 triggers initialization)
prev_right = 100          # previous right motor value
offset_left = 0           # user offset correction for left audio channel
offset_right = 0          # user offset correction for right audio channel
safe_mode = True          # Use conservative scaling to avoid signal integrity issues
smooth_transitions = False # Add small transition zones to reduce sharp edges

# Global variables for audio callback
current_signal = np.zeros((int(sample_rate * duration), 2), dtype=np.int16)

def audio_callback(outdata, frames, time_info, status):
    """Audio callback function - called continuously by sounddevice"""
    global current_signal
    if status:
        print(status)
    # Output the current signal
    outdata[:] = current_signal

# Initialize audio stream
stream = sd.OutputStream(
    samplerate=sample_rate,
    channels=2,
    dtype=np.int16,
    callback=audio_callback,
    blocksize=int(sample_rate * duration)
)

# Start the audio stream
stream.start()

# For demonstration purposes only
last_time = time.time()
step_counter = 0

def set_motors(left, right):
    """Generate servo control signals and update audio output"""
    global current_signal, prev_left, prev_right, offset_left, offset_right, safe_mode, smooth_transitions

    # Apply user offsets first
    left_with_offset = left + offset_left
    right_with_offset = right + offset_right
    
    # Scale and clamp motor commands with enhanced bounds checking
    if safe_mode:
        # Ultra-conservative scaling: map [-100, 100] to [-12, 12] for maximum signal integrity
        left = int(left_with_offset * 12 / 100)
        right = int(right_with_offset * 12 / 100)
        left = max(-12, min(12, left))
        right = max(-12, min(12, right))
    else:
        # Conservative scaling: map [-100, 100] to [-17, 17] (reduced from 20)
        left = int(left_with_offset * 17 / 100)
        right = int(right_with_offset * 17 / 100)
        left = max(-17, min(17, left))
        right = max(-17, min(17, right))

    if (left != prev_left) or (right != prev_right):
        # Pulse width in multiples of 0.025 ms = 25 µs
        # 40 = full left, 60 = stop, 80 = full right (1ms / 1.5ms / 2ms)
        duty_left = int(60 + left)
        duty_right = int(60 - right)

        buffer_size = int(sample_rate * duration)
        
        # Enhanced bounds checking for signal integrity
        # Need at least 8 samples for proper high/low transitions (increased from 5)
        min_duty = 8
        max_duty = buffer_size - 8
        
        duty_left = max(min_duty, min(max_duty, duty_left))
        duty_right = max(min_duty, min(max_duty, duty_right))
        
        # Debug output for values approaching limits
        threshold = 12 if safe_mode else 15
        if abs(left) >= threshold or abs(right) >= threshold:
            print(f"Signal integrity check: L={left}→duty={duty_left}, R={right}→duty={duty_right}, buffer={buffer_size}")
        
        new_signal = np.zeros((buffer_size, 2), dtype=np.int16)

        # Generate left channel with improved signal integrity
        new_signal = np.zeros((buffer_size, 2), dtype=np.int16)
        
        if smooth_transitions:
            # Add small transition zones to reduce sharp edges
            transition_samples = 2
            
            # Left channel with transitions
            new_signal[:duty_left-transition_samples, 0] = -32767
            for i in range(transition_samples):
                fade = i / transition_samples
                new_signal[duty_left-transition_samples+i, 0] = int(-32767 * (1-fade) + 32767 * fade)
            new_signal[duty_left:, 0] = 32767

            # Right channel with transitions
            new_signal[:duty_right-transition_samples, 1] = -32767
            for i in range(transition_samples):
                fade = i / transition_samples
                new_signal[duty_right-transition_samples+i, 1] = int(-32767 * (1-fade) + 32767 * fade)
            new_signal[duty_right:, 1] = 32767
        else:
            # Sharp transitions (original method)
            new_signal[:duty_left, 0] = -32767
            new_signal[duty_left:, 0] = 32767
            new_signal[:duty_right, 1] = -32767
            new_signal[duty_right:, 1] = 32767

        # Update global signal
        current_signal = new_signal

        # Remember the new values
        prev_left = left
        prev_right = right

# Initialize with no movement
set_motors(0, 0)

def test_signal_integrity():
    """Test signal generation around problematic values"""
    global safe_mode
    print("\n=== Signal Integrity Test ===")
    print(f"Current mode: {'Safe' if safe_mode else 'Normal'}")
    test_values = [90, 95, 98, 99, 100, 101, 102, 105, 110]
    
    buffer_size = int(sample_rate * duration)
    print(f"Buffer size: {buffer_size} samples at {frequency}Hz")
    print("Input → Scaled → Duty → High samples")
    
    for val in test_values:
        # Simulate the scaling and duty calculation for both modes
        if safe_mode:
            scaled = int(val * 12 / 100)  # Updated to match new safe scaling
            scaled = max(-12, min(12, scaled))
        else:
            scaled = int(val * 17 / 100)  # Updated to match new normal scaling
            scaled = max(-17, min(17, scaled))
            
        duty = int(60 + scaled)
        
        # Apply bounds checking like in set_motors (updated to 8 samples)
        min_duty = 8
        max_duty = buffer_size - 8
        duty_clamped = max(min_duty, min(max_duty, duty))
        
        high_samples = buffer_size - duty_clamped
        
        status = ""
        if duty != duty_clamped:
            status += " [CLAMPED]"
        if high_samples <= 8:
            status += " ⚠️ LOW-HIGH"
        if duty_clamped <= 8:
            status += " ⚠️ HIGH-LOW"
            
        print(f"{val:3d} → {scaled:3d} → {duty_clamped:3d} → {high_samples:3d}{status}")
    
    print("=== End Test ===\n")

# Mode selection
def print_menu():
    global safe_mode, smooth_transitions
    print("\n=== Servo Control Menu ===")
    print("1. Sweep mode (-100 to 100)")
    print("2. Manual L/R control")
    print("3. Stop motors")
    print("4. Test signal integrity")
    print("5. Toggle safe mode (currently: {})".format("ON" if safe_mode else "OFF"))
    print("6. Toggle smooth transitions (currently: {})".format("ON" if smooth_transitions else "OFF"))
    print("7. Quit")
    print("Commands for manual mode: l<value>, r<value>, lr<left><right>")
    print("Example: l50, r-30, lr50-30")
    if safe_mode:
        print("Safe mode: Ultra-conservative scaling (±12) for maximum signal integrity")
    else:
        print("Normal mode: Conservative scaling (±17) - better than original ±20")
    if smooth_transitions:
        print("Smooth transitions: Gradual edge transitions (may help with some servos)")
    else:
        print("Sharp transitions: Clean digital edges (standard PWM)")

def get_user_input():
    """Get user input without blocking"""
    import select
    import sys
    
    if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
        return input().strip().lower()
    return None

# Sweep parameters
sweep_min = -100
sweep_max = 100
sweep_step = 5
sweep_delay = 0.1  # seconds between steps
current_value = 0
sweep_direction = 1

# Control variables
mode = "menu"  # "menu", "sweep", "manual"
left_motor = 0
right_motor = 0

print("Starting servo control system...")
print_menu()

try:
    while True:
        user_input = get_user_input()
        
        if user_input:
            if user_input == "1":
                mode = "sweep"
                current_value = 0
                sweep_direction = 1
                print("Switched to sweep mode")
            elif user_input == "2":
                mode = "manual"
                print("Switched to manual mode")
                print("Use: l<value> (left), r<value> (right), lr<left><right> (both)")
            elif user_input == "3":
                set_motors(0, 0)
                print("Motors stopped")
            elif user_input == "4":
                test_signal_integrity()
            elif user_input == "5":
                safe_mode = not safe_mode
                print(f"Safe mode: {'ON' if safe_mode else 'OFF'}")
                # Reinitialize motors with current mode
                set_motors(0, 0)
            elif user_input == "6":
                smooth_transitions = not smooth_transitions
                print(f"Smooth transitions: {'ON' if smooth_transitions else 'OFF'}")
                # Reinitialize motors with current mode
                set_motors(0, 0)
            elif user_input == "7":
                break
            elif user_input == "menu" or user_input == "m":
                print_menu()
            elif mode == "manual":
                # Parse manual commands
                try:
                    if user_input.startswith("lr"):
                        # Parse lr command: lr50-30
                        values = user_input[2:].replace(" ", "")
                        if " " in values:
                            left_str, right_str = values.split()
                        else:
                            # Try to split by common separators
                            for sep in [",", " ", "-"]:
                                if sep in values and values.count(sep) == 1:
                                    parts = values.split(sep)
                                    if len(parts) == 2:
                                        left_str, right_str = parts
                                        break
                            else:
                                # Try to parse as two numbers together
                                if len(values) >= 2:
                                    mid = len(values) // 2
                                    left_str = values[:mid]
                                    right_str = values[mid:]
                                else:
                                    raise ValueError("Invalid format")
                        
                        left_motor = int(left_str)
                        right_motor = int(right_str)
                        set_motors(left_motor, right_motor)
                        print(f"Set motors: L={left_motor}, R={right_motor}")
                    elif user_input.startswith("l"):
                        left_motor = int(user_input[1:])
                        set_motors(left_motor, right_motor)
                        print(f"Set left motor: {left_motor}")
                    elif user_input.startswith("r"):
                        right_motor = int(user_input[1:])
                        set_motors(left_motor, right_motor)
                        print(f"Set right motor: {right_motor}")
                    else:
                        print("Invalid command. Use l<value>, r<value>, or lr<left><right>")
                except ValueError:
                    print("Invalid number format")
        
        # Handle sweep mode
        if mode == "sweep":
            if (time.time() - last_time) > sweep_delay:
                last_time = time.time()
                
                # Set both motors to the same sweep value
                set_motors(current_value, current_value)
                print(f"Sweep position: {current_value}")
                
                # Update sweep position
                current_value += sweep_step * sweep_direction
                
                # Reverse direction at limits
                if current_value >= sweep_max:
                    current_value = sweep_max
                    sweep_direction = -1
                elif current_value <= sweep_min:
                    current_value = sweep_min
                    sweep_direction = 1
        
        # Small delay to prevent excessive CPU usage
        time.sleep(0.01)

except KeyboardInterrupt:
    print("\nStopping...")

finally:
    # Clean shutdown
    stream.stop()
    stream.close()
    print("Audio stream closed.")
