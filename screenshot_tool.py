import os
import sys
import tkinter as tk
from tkinter import Canvas
from PIL import Image, ImageGrab, ImageTk, ImageDraw
import keyboard
from datetime import datetime
import threading
import io
import cv2
import numpy as np
from mss import mss

try:
    import win32clipboard
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False


class SelectionOverlay:
    def __init__(self, callback):
        self.callback = callback
        self.root = tk.Toplevel()
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.15)
        self.root.config(cursor='cross')
        
        # Capture the screen first
        self.screenshot = ImageGrab.grab()
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Create canvas
        self.canvas = Canvas(self.root, width=screen_width, height=screen_height,
                           bg='gray', highlightthickness=0)
        self.canvas.pack()
        
        # Selection rectangle
        self.start_x = None
        self.start_y = None
        self.rect = None
        
        # Bind events
        self.canvas.bind('<Button-1>', self.on_press)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.root.bind('<Escape>', lambda e: self.cancel())
    
    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='#FF0000', width=10, dash=(10, 10)
        )
    
    def on_drag(self, event):
        if self.rect:
            self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)
    
    def on_release(self, event):
        if self.start_x is None:
            return
        
        end_x = event.x
        end_y = event.y
        
        # Get coordinates (handle drag in any direction)
        x1 = min(self.start_x, end_x)
        y1 = min(self.start_y, end_y)
        x2 = max(self.start_x, end_x)
        y2 = max(self.start_y, end_y)
        
        # Crop the screenshot
        if x2 - x1 > 5 and y2 - y1 > 5:  # Minimum size
            cropped = self.screenshot.crop((x1, y1, x2, y2))
            self.root.destroy()
            self.callback(cropped)
        else:
            self.cancel()
    
    def cancel(self):
        self.root.destroy()


class ScreenshotPreview:
    def __init__(self, image_path, image):
        self.root = tk.Toplevel()
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.95)
        
        self.image_path = image_path
        self.original_image = image
        
        # Calculate preview size
        max_size = 300
        width, height = image.size
        if width > height:
            new_width = min(width, max_size)
            new_height = int(height * (new_width / width))
        else:
            new_height = min(height, max_size)
            new_width = int(width * (new_height / height))
        
        # Create rounded corners
        self.preview_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.preview_image = self.add_rounded_corners(self.preview_image, radius=20)
        self.photo = ImageTk.PhotoImage(self.preview_image)
        
        # Position in lower right corner
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = screen_width - new_width - 20
        y = screen_height - new_height - 60
        
        self.root.geometry(f'{new_width}x{new_height}+{x}+{y}')
        
        # Make window transparent where the image has transparency
        self.root.wm_attributes('-transparentcolor', 'black')
        
        # Create canvas
        self.canvas = Canvas(self.root, width=new_width, height=new_height, 
                           highlightthickness=0, bg='black')
        self.canvas.pack()
        self.canvas.create_image(0, 0, anchor='nw', image=self.photo)
        
        # Dragging variables
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.window_start_x = 0
        self.is_dragging_window = False
        
        # Bind events for window dragging and clipboard
        self.canvas.bind('<Button-1>', self.on_click)
        self.canvas.bind('<B1-Motion>', self.on_motion)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.canvas.bind('<Double-Button-1>', self.open_image)
        self.canvas.bind('<Button-3>', self.open_folder)  # Right-click opens folder
        self.root.bind('<Escape>', lambda e: self.close())
        
        # Auto-close after 5 seconds
        self.root.after(5000, self.close)
    
    def add_rounded_corners(self, image, radius):
        """Add rounded corners to the image"""
        # Create a mask for rounded corners
        mask = Image.new('L', image.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([(0, 0), image.size], radius=radius, fill=255)
        
        # Apply the mask
        output = Image.new('RGBA', image.size, (0, 0, 0, 0))
        output.paste(image.convert('RGBA'), (0, 0))
        output.putalpha(mask)
        return output
    
    def copy_to_clipboard(self):
        """Copy image to clipboard for pasting into Google Docs, etc."""
        if not HAS_CLIPBOARD:
            print("Clipboard support not available - install pywin32")
            return
        
        try:
            # Convert image to BMP format in memory
            output = io.BytesIO()
            self.original_image.convert('RGB').save(output, 'BMP')
            data = output.getvalue()[14:]  # Remove BMP header
            output.close()
            
            # Copy to clipboard
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
            print("Image copied to clipboard! Press Ctrl+V to paste.")
        except Exception as e:
            print(f"Failed to copy to clipboard: {e}")
    
    def on_click(self, event):
        self.drag_start_x = event.x
        self.drag_start_y = event.y
        self.window_start_x = self.root.winfo_x()
        self.is_dragging_window = False
        self.click_time = event.time
    
    def on_motion(self, event):
        # Drag the window
        new_x = self.root.winfo_x() + (event.x - self.drag_start_x)
        new_y = self.root.winfo_y() + (event.y - self.drag_start_y)
        self.root.geometry(f'+{new_x}+{new_y}')
        self.is_dragging_window = True
        
        # Check if dragging right for swipe-to-dismiss
        drag_distance = new_x - self.window_start_x
        if drag_distance > 150:  # Dragged 150px to the right
            self.swipe_dismiss()
    
    def on_release(self, event):
        # If we didn't drag, it's a click - copy to clipboard
        if not self.is_dragging_window and HAS_CLIPBOARD:
            self.copy_to_clipboard()
            # Visual feedback - green flash
            self.canvas.itemconfig(1, outline='green', width=4)
            self.root.after(200, lambda: self.canvas.itemconfig(1, outline='', width=0) if self.root.winfo_exists() else None)
        self.is_dragging_window = False
    
    def swipe_dismiss(self):
        """Animate the preview sliding off screen to the right"""
        current_x = self.root.winfo_x()
        screen_width = self.root.winfo_screenwidth()
        
        # Animate sliding off
        def slide_step(x):
            if x < screen_width:
                self.root.geometry(f'+{x}+{self.root.winfo_y()}')
                self.root.after(10, lambda: slide_step(x + 30))
            else:
                self.close()
        
        slide_step(current_x)
        print("Preview dismissed!")
    
    def open_image(self, event):
        os.startfile(self.image_path)
        self.close()
    
    def open_folder(self, event):
        """Right-click opens folder with file selected - ready to drag!"""
        # Open Explorer with the file selected
        os.system(f'explorer /select,"{self.image_path}"')
        print(f"Opened folder - you can now drag the file from Explorer!")
        # Don't close - user might want to drag the file
    
    def close(self):
        self.root.destroy()


class RecordingIndicator:
    def __init__(self):
        self.root = tk.Toplevel()
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.9)
        
        # Position in top right
        screen_width = self.root.winfo_screenwidth()
        x = screen_width - 200
        y = 20
        
        self.root.geometry(f'180x60+{x}+{y}')
        
        # Create canvas with red background
        self.canvas = Canvas(self.root, width=180, height=60, 
                           highlightthickness=0, bg='#FF0000')
        self.canvas.pack()
        
        # Add text
        self.canvas.create_text(90, 20, text="● RECORDING", 
                              fill='white', font=('Arial', 14, 'bold'))
        self.time_text = self.canvas.create_text(90, 40, text="00:00", 
                                                 fill='white', font=('Arial', 12))
        
        self.start_time = datetime.now()
        self.update_time()
    
    def update_time(self):
        if self.root.winfo_exists():
            elapsed = (datetime.now() - self.start_time).total_seconds()
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            self.canvas.itemconfig(self.time_text, text=f"{minutes:02d}:{seconds:02d}")
            self.root.after(1000, self.update_time)
    
    def close(self):
        self.root.destroy()


class ScreenshotTool:
    def __init__(self):
        # Create screenshots folder
        pictures_folder = os.path.join(os.path.expanduser('~'), 'Pictures')
        self.screenshots_folder = os.path.join(pictures_folder, 'Screenshots')
        
        if not os.path.exists(self.screenshots_folder):
            os.makedirs(self.screenshots_folder)
        
        self.root = tk.Tk()
        self.root.withdraw()
        
        # Recording state
        self.is_recording = False
        self.recording_thread = None
        self.recording_indicator = None
        self.video_writer = None
        
        print(f"Screenshot tool started!")
        print(f"Screenshots will be saved to: {self.screenshots_folder}")
        print(f"Press Ctrl+S to take a screenshot")
        print(f"Press Ctrl+Shift+R to start/stop recording")
        print(f"Press Ctrl+Q to quit")
        print(f"")
        print(f"Preview controls:")
        print(f"  - Click once: Copy to clipboard (paste with Ctrl+V)")
        print(f"  - Right-click: Open folder (drag file from Explorer)")
        print(f"  - Double-click: Open image")
        print(f"  - Drag: Move preview around")
        
        # Register hotkeys
        keyboard.add_hotkey('ctrl+s', self.take_screenshot)
        keyboard.add_hotkey('ctrl+shift+r', self.toggle_recording)
        keyboard.add_hotkey('ctrl+q', self.quit_app)
    
    def take_screenshot(self):
        threading.Timer(0.1, self._show_selection).start()
    
    def _show_selection(self):
        self.root.after(0, lambda: SelectionOverlay(self._save_screenshot))
    
    def _save_screenshot(self, image):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"Screenshot_{timestamp}.png"
        filepath = os.path.join(self.screenshots_folder, filename)
        
        image.save(filepath)
        print(f"Screenshot saved: {filename}")
        self.root.after(0, lambda: ScreenshotPreview(filepath, image))
    
    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        print("Starting screen recording...")
        self.is_recording = True
        
        # Show indicator
        self.root.after(0, lambda: self._show_indicator())
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self._record_screen, daemon=True)
        self.recording_thread.start()
    
    def _show_indicator(self):
        self.recording_indicator = RecordingIndicator()
    
    def _record_screen(self):
        # Setup video writer
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"Recording_{timestamp}.mp4"
        filepath = os.path.join(self.screenshots_folder, filename)
        
        print(f"Recording to: {filename}")
        
        # Get screen dimensions
        with mss() as sct:
            monitor = sct.monitors[1]
            width = monitor["width"]
            height = monitor["height"]
        
        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(filepath, fourcc, 30.0, (width, height))
        
        # Record frames
        with mss() as sct:
            while self.is_recording:
                # Capture screen
                img = sct.grab(monitor)
                frame = np.array(img)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                
                # Write frame
                self.video_writer.write(frame)
        
        # Release writer
        self.video_writer.release()
        print(f"Recording saved: {filename}")
    
    def stop_recording(self):
        print("Stopping screen recording...")
        self.is_recording = False
        
        # Close indicator
        if self.recording_indicator:
            self.recording_indicator.close()
            self.recording_indicator = None
        
        # Wait for thread to finish
        if self.recording_thread:
            self.recording_thread.join(timeout=2)
    
    def quit_app(self):
        print("\nShutting down screenshot tool...")
        # Stop recording if active
        if self.is_recording:
            self.stop_recording()
        self.root.quit()
        sys.exit(0)
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    try:
        app = ScreenshotTool()
        app.run()
    except KeyboardInterrupt:
        print("\nShutting down screenshot tool...")
        sys.exit(0)
