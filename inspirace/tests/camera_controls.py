import cv2
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import threading
import numpy as np

# Isn't needed but thx claude

class CameraControlApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Camera Controls")
        self.root.geometry("1000x600")
        
        # Camera parameters
        self.cap = None
        self.camera_running = False
        
        # Image adjustment parameters
        self.exposure = 0
        self.brightness = 0
        self.contrast = 1.0
        self.white_balance_temp = 5000
        self.white_point = 255
        self.black_point = 0
        self.saturation = 1.0
        self.gamma = 1.0
        
        self.setup_ui()
        self.initialize_camera()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left side - Camera feed
        self.camera_frame = ttk.Frame(main_frame)
        self.camera_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.camera_label = ttk.Label(self.camera_frame, text="Camera Feed")
        self.camera_label.pack()
        
        # Right side - Controls
        controls_frame = ttk.Frame(main_frame, width=300)
        controls_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        controls_frame.pack_propagate(False)
        
        # Controls title
        ttk.Label(controls_frame, text="Camera Controls", font=("Arial", 14, "bold")).pack(pady=(0, 10))
        
        # Camera selection
        camera_frame = ttk.LabelFrame(controls_frame, text="Camera", padding=10)
        camera_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(camera_frame, text="Start Camera", command=self.start_camera).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(camera_frame, text="Stop Camera", command=self.stop_camera).pack(side=tk.LEFT)
        
        # Exposure controls
        exposure_frame = ttk.LabelFrame(controls_frame, text="Exposure", padding=10)
        exposure_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.exposure_var = tk.IntVar(value=self.exposure)
        ttk.Label(exposure_frame, text="Exposure:").pack(anchor=tk.W)
        self.exposure_scale = ttk.Scale(exposure_frame, from_=-10, to=10, variable=self.exposure_var, 
                                       orient=tk.HORIZONTAL, command=self.update_exposure)
        self.exposure_scale.pack(fill=tk.X)
        self.exposure_label = ttk.Label(exposure_frame, text=f"Value: {self.exposure}")
        self.exposure_label.pack(anchor=tk.W)
        
        # Brightness controls
        brightness_frame = ttk.LabelFrame(controls_frame, text="Brightness", padding=10)
        brightness_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.brightness_var = tk.IntVar(value=self.brightness)
        ttk.Label(brightness_frame, text="Brightness:").pack(anchor=tk.W)
        self.brightness_scale = ttk.Scale(brightness_frame, from_=-100, to=100, variable=self.brightness_var,
                                         orient=tk.HORIZONTAL, command=self.update_brightness)
        self.brightness_scale.pack(fill=tk.X)
        self.brightness_label = ttk.Label(brightness_frame, text=f"Value: {self.brightness}")
        self.brightness_label.pack(anchor=tk.W)
        
        # Contrast controls
        contrast_frame = ttk.LabelFrame(controls_frame, text="Contrast", padding=10)
        contrast_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.contrast_var = tk.DoubleVar(value=self.contrast)
        ttk.Label(contrast_frame, text="Contrast:").pack(anchor=tk.W)
        self.contrast_scale = ttk.Scale(contrast_frame, from_=0.1, to=3.0, variable=self.contrast_var,
                                       orient=tk.HORIZONTAL, command=self.update_contrast)
        self.contrast_scale.pack(fill=tk.X)
        self.contrast_label = ttk.Label(contrast_frame, text=f"Value: {self.contrast:.2f}")
        self.contrast_label.pack(anchor=tk.W)
        
        # White Balance controls
        wb_frame = ttk.LabelFrame(controls_frame, text="White Balance", padding=10)
        wb_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.wb_var = tk.IntVar(value=self.white_balance_temp)
        ttk.Label(wb_frame, text="Temperature (K):").pack(anchor=tk.W)
        self.wb_scale = ttk.Scale(wb_frame, from_=2000, to=10000, variable=self.wb_var,
                                 orient=tk.HORIZONTAL, command=self.update_white_balance)
        self.wb_scale.pack(fill=tk.X)
        self.wb_label = ttk.Label(wb_frame, text=f"Value: {self.white_balance_temp}K")
        self.wb_label.pack(anchor=tk.W)
        
        # White/Black Point controls
        levels_frame = ttk.LabelFrame(controls_frame, text="Levels", padding=10)
        levels_frame.pack(fill=tk.X, pady=(0, 10))
        
        # White Point
        self.white_point_var = tk.IntVar(value=self.white_point)
        ttk.Label(levels_frame, text="White Point:").pack(anchor=tk.W)
        self.white_point_scale = ttk.Scale(levels_frame, from_=128, to=255, variable=self.white_point_var,
                                          orient=tk.HORIZONTAL, command=self.update_white_point)
        self.white_point_scale.pack(fill=tk.X)
        self.white_point_label = ttk.Label(levels_frame, text=f"Value: {self.white_point}")
        self.white_point_label.pack(anchor=tk.W)
        
        # Black Point
        self.black_point_var = tk.IntVar(value=self.black_point)
        ttk.Label(levels_frame, text="Black Point:").pack(anchor=tk.W)
        self.black_point_scale = ttk.Scale(levels_frame, from_=0, to=127, variable=self.black_point_var,
                                          orient=tk.HORIZONTAL, command=self.update_black_point)
        self.black_point_scale.pack(fill=tk.X)
        self.black_point_label = ttk.Label(levels_frame, text=f"Value: {self.black_point}")
        self.black_point_label.pack(anchor=tk.W)
        
        # Additional controls
        extra_frame = ttk.LabelFrame(controls_frame, text="Additional", padding=10)
        extra_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Saturation
        self.saturation_var = tk.DoubleVar(value=self.saturation)
        ttk.Label(extra_frame, text="Saturation:").pack(anchor=tk.W)
        self.saturation_scale = ttk.Scale(extra_frame, from_=0.0, to=2.0, variable=self.saturation_var,
                                         orient=tk.HORIZONTAL, command=self.update_saturation)
        self.saturation_scale.pack(fill=tk.X)
        self.saturation_label = ttk.Label(extra_frame, text=f"Value: {self.saturation:.2f}")
        self.saturation_label.pack(anchor=tk.W)
        
        # Reset button
        ttk.Button(controls_frame, text="Reset All", command=self.reset_all).pack(pady=10)
        
    def initialize_camera(self):
        try:
            self.cap = cv2.VideoCapture(0)
            if self.cap.isOpened():
                # Set camera properties if supported
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        except Exception as e:
            print(f"Error initializing camera: {e}")
    
    def start_camera(self):
        if not self.camera_running and self.cap and self.cap.isOpened():
            self.camera_running = True
            self.camera_thread = threading.Thread(target=self.update_frame)
            self.camera_thread.daemon = True
            self.camera_thread.start()
    
    def stop_camera(self):
        self.camera_running = False
    
    def update_frame(self):
        while self.camera_running:
            ret, frame = self.cap.read()
            if ret:
                # Apply image adjustments
                frame = self.apply_adjustments(frame)
                
                # Convert frame to RGB for display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Resize frame to fit display
                height, width = frame_rgb.shape[:2]
                max_width, max_height = 640, 480
                scale = min(max_width/width, max_height/height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                
                frame_resized = cv2.resize(frame_rgb, (new_width, new_height))
                
                # Convert to PIL Image and then to PhotoImage
                pil_image = Image.fromarray(frame_resized)
                photo = ImageTk.PhotoImage(pil_image)
                
                # Update the label
                self.camera_label.configure(image=photo)
                self.camera_label.image = photo
                
            # Small delay to prevent excessive CPU usage
            self.root.after(30)
    
    def apply_adjustments(self, frame):
        # Convert to float for processing
        frame_float = frame.astype(np.float32)
        
        # Apply brightness
        frame_float += self.brightness
        
        # Apply contrast
        frame_float = (frame_float - 128) * self.contrast + 128
        
        # Apply white balance (simple temperature adjustment)
        if self.white_balance_temp != 5000:
            # Simplified white balance adjustment
            temp_factor = self.white_balance_temp / 5000.0
            if temp_factor > 1:  # Warmer
                frame_float[:, :, 2] *= temp_factor  # Increase red
                frame_float[:, :, 0] /= temp_factor  # Decrease blue
            else:  # Cooler
                frame_float[:, :, 0] /= temp_factor  # Increase blue
                frame_float[:, :, 2] *= temp_factor  # Decrease red
        
        # Apply levels (white and black point)
        frame_float = np.clip((frame_float - self.black_point) * (255 / (self.white_point - self.black_point)), 0, 255)
        
        # Apply saturation
        if self.saturation != 1.0:
            hsv = cv2.cvtColor(frame_float.astype(np.uint8), cv2.COLOR_BGR2HSV)
            hsv[:, :, 1] = np.clip(hsv[:, :, 1] * self.saturation, 0, 255)
            frame_float = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR).astype(np.float32)
        
        # Clamp values and convert back to uint8
        frame_processed = np.clip(frame_float, 0, 255).astype(np.uint8)
        
        return frame_processed
    
    def update_exposure(self, value):
        self.exposure = int(float(value))
        self.exposure_label.config(text=f"Value: {self.exposure}")
        # Apply exposure to camera if supported
        if self.cap and self.cap.isOpened():
            try:
                self.cap.set(cv2.CAP_PROP_EXPOSURE, self.exposure)
            except:
                pass  # Not all cameras support exposure control
    
    def update_brightness(self, value):
        self.brightness = int(float(value))
        self.brightness_label.config(text=f"Value: {self.brightness}")
    
    def update_contrast(self, value):
        self.contrast = float(value)
        self.contrast_label.config(text=f"Value: {self.contrast:.2f}")
    
    def update_white_balance(self, value):
        self.white_balance_temp = int(float(value))
        self.wb_label.config(text=f"Value: {self.white_balance_temp}K")
    
    def update_white_point(self, value):
        self.white_point = int(float(value))
        self.white_point_label.config(text=f"Value: {self.white_point}")
    
    def update_black_point(self, value):
        self.black_point = int(float(value))
        self.black_point_label.config(text=f"Value: {self.black_point}")
    
    def update_saturation(self, value):
        self.saturation = float(value)
        self.saturation_label.config(text=f"Value: {self.saturation:.2f}")
    
    def reset_all(self):
        # Reset all values to defaults
        self.exposure_var.set(0)
        self.brightness_var.set(0)
        self.contrast_var.set(1.0)
        self.wb_var.set(5000)
        self.white_point_var.set(255)
        self.black_point_var.set(0)
        self.saturation_var.set(1.0)
        
        # Update labels
        self.update_exposure(0)
        self.update_brightness(0)
        self.update_contrast(1.0)
        self.update_white_balance(5000)
        self.update_white_point(255)
        self.update_black_point(0)
        self.update_saturation(1.0)
    
    def __del__(self):
        if self.cap:
            self.cap.release()

if __name__ == "__main__":
    root = tk.Tk()
    app = CameraControlApp(root)
    
    def on_closing():
        app.stop_camera()
        if app.cap:
            app.cap.release()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()