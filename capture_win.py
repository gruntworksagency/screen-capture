#!/usr/bin/env python3
"""
Screen Capture Tool - Windows Native Version
Supports full screen and region selection with click-and-drag
"""

import sys
import os
import time
import datetime
from pathlib import Path
from io import BytesIO

try:
    import tkinter as tk
    from tkinter import messagebox
    HAS_TKINTER = True
except ImportError:
    HAS_TKINTER = False
    print("Error: tkinter is required")
    sys.exit(1)

try:
    from PIL import ImageGrab, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("Error: Pillow is required. Run: pip install pillow")
    sys.exit(1)

try:
    import keyboard
    HAS_KEYBOARD = True
except ImportError:
    HAS_KEYBOARD = False

try:
    import win32clipboard
    import win32con
    from io import BytesIO
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    print("Note: pywin32 not installed. Clipboard support disabled.")

# Configuration
SAVE_DIR = Path.home() / "Pictures" / "Screenshots"
HOTKEY_FULL = "ctrl+shift+4"
HOTKEY_REGION = "ctrl+shift+5"


def copy_image_to_clipboard(image):
    """Copy PIL Image to Windows clipboard"""
    if not HAS_WIN32:
        return False
    
    try:
        # Convert PIL image to BMP format for clipboard
        output = BytesIO()
        image.convert("RGB").save(output, "BMP")
        data = output.getvalue()[14:]  # Remove BMP header
        output.close()
        
        # Open clipboard and set data
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32con.CF_DIB, data)
        win32clipboard.CloseClipboard()
        return True
    except Exception as e:
        print(f"Clipboard error: {e}")
        return False

class RegionSelector:
    """Full-screen overlay for selecting a screen region"""
    
    def __init__(self):
        self.root = tk.Toplevel()
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.2)
        self.root.configure(bg='gray')
        self.root.overrideredirect(True)
        
        self.canvas = tk.Canvas(self.root, highlightthickness=0, bg='gray')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.start_x = 0
        self.start_y = 0
        self.rect = None
        self.region = None
        self.selecting = False
        
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.root.bind("<Escape>", lambda e: self.cancel())
        
        # Instructions
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.canvas.create_text(
            screen_w // 2,
            screen_h // 2,
            text="Click and drag to select region\nPress ESC to cancel",
            font=("Arial", 24, "bold"),
            fill="white",
            tags="instructions"
        )
        
        self.root.update()
    
    def on_press(self, event):
        self.selecting = True
        self.start_x = event.x
        self.start_y = event.y
        self.canvas.delete("instructions")
        if self.rect:
            self.canvas.delete(self.rect)
    
    def on_drag(self, event):
        if not self.selecting:
            return
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, event.x, event.y,
            outline="red", width=3
        )
    
    def on_release(self, event):
        if not self.selecting:
            return
        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)
        
        if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:
            self.region = (x1, y1, x2, y2)
        self.root.destroy()
    
    def cancel(self):
        self.region = None
        self.root.destroy()
    
    def get_region(self):
        self.root.wait_window()
        return self.region


class ScreenCapture:
    """Main screen capture application"""
    
    def __init__(self):
        self.setup_dirs()
        self.trigger_full = False
        self.trigger_region = False
        
        # Main UI
        self.root = tk.Tk()
        self.root.title("Screen Capture")
        self.root.geometry("350x200")
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)
        
        # Status
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status_var, 
                font=("Arial", 12, "bold"), fg="green").pack(pady=10)
        
        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Full Screen", command=self.capture_full,
                 width=12, height=2).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Region", command=self.capture_region,
                 width=12, height=2).pack(side=tk.LEFT, padx=5)
        
        # Info
        self.info_label = tk.Label(self.root, text="", font=("Arial", 8), fg="gray")
        self.info_label.pack(pady=5)
        
        # Register hotkeys
        self.has_hotkeys = False
        if HAS_KEYBOARD:
            try:
                keyboard.add_hotkey(HOTKEY_FULL, self.trigger_full_screen)
                keyboard.add_hotkey(HOTKEY_REGION, self.trigger_region_capture)
                self.has_hotkeys = True
                self.info_label.config(text=f"Hotkeys: {HOTKEY_FULL}, {HOTKEY_REGION}")
            except Exception as e:
                print(f"Hotkeys not available: {e}")
                self.info_label.config(text="Hotkeys not available")
        
        self.capturing = False
    
    def setup_dirs(self):
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
    
    def trigger_full_screen(self):
        self.trigger_full = True
    
    def trigger_region_capture(self):
        self.trigger_region = True
    
    def capture_full(self):
        if self.capturing:
            return
        self.capturing = True
        self.status_var.set("Capturing...")
        self.root.update()
        
        # Hide window
        self.root.withdraw()
        time.sleep(0.3)
        
        try:
            screenshot = ImageGrab.grab()
            filepath = self.save_screenshot(screenshot)
            self.root.deiconify()
            self.status_var.set("Saved!")
            self.info_label.config(text=f"Saved: {filepath.name}")
            print(f"Screenshot saved: {filepath}")
            self.root.after(2000, lambda: self.status_var.set("Ready"))
        except Exception as e:
            self.root.deiconify()
            self.status_var.set(f"Error: {e}")
            print(f"Error: {e}")
        
        self.capturing = False
    
    def capture_region(self):
        if self.capturing:
            return
        self.capturing = True
        
        # Hide main window
        self.root.withdraw()
        time.sleep(0.2)
        
        try:
            selector = RegionSelector()
            region = selector.get_region()
            
            if region:
                self.status_var.set("Capturing...")
                time.sleep(0.2)
                screenshot = ImageGrab.grab(bbox=region)
                filepath = self.save_screenshot(screenshot)
                self.root.deiconify()
                self.status_var.set("Saved!")
                self.info_label.config(text=f"Saved: {filepath.name}")
                print(f"Region screenshot saved: {filepath}")
                self.root.after(2000, lambda: self.status_var.set("Ready"))
            else:
                self.root.deiconify()
                self.status_var.set("Cancelled")
                self.root.after(1000, lambda: self.status_var.set("Ready"))
        except Exception as e:
            self.root.deiconify()
            self.status_var.set(f"Error: {e}")
            print(f"Error: {e}")
        
        self.capturing = False
    
    def save_screenshot(self, image):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        filepath = SAVE_DIR / filename
        image.save(filepath, "PNG")
        # Also copy to clipboard
        if copy_image_to_clipboard(image):
            print("Image copied to clipboard")
        return filepath
    
    def check_triggers(self):
        if self.trigger_full:
            self.trigger_full = False
            self.capture_full()
        if self.trigger_region:
            self.trigger_region = False
            self.capture_region()
        self.root.after(100, self.check_triggers)
    
    def run(self):
        print("Screen Capture Tool")
        print(f"Save location: {SAVE_DIR}")
        print("")
        
        self.check_triggers()
        self.root.mainloop()


if __name__ == "__main__":
    app = ScreenCapture()
    app.run()
