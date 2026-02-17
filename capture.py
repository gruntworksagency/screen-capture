#!/usr/bin/env python3
"""
Screen Capture Tool - Minimalist Design
Supports full screen and region selection capture
"""

import sys
import os
import time
import datetime
import subprocess
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import messagebox, simpledialog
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

# Configuration
SAVE_DIR = Path.home() / "Pictures" / "Screenshots"

def get_timestamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def save_screenshot(image):
    """Save screenshot with timestamp"""
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = get_timestamp()
    filename = f"screenshot_{timestamp}.png"
    filepath = SAVE_DIR / filename
    image.save(filepath, "PNG")
    return filepath

class SimpleCapture:
    """Simplified screen capture - just buttons, no region selection"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Screen Capture")
        self.root.geometry("350x150")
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
        tk.Button(btn_frame, text="Select Region", command=self.capture_region,
                 width=12, height=2).pack(side=tk.LEFT, padx=5)
        
        # Info
        tk.Label(self.root, text=f"Save: {SAVE_DIR}", 
                font=("Arial", 8), fg="gray").pack(pady=5)
        
        self.capturing = False
    
    def capture_full(self):
        """Capture full screen"""
        if self.capturing:
            return
        self.capturing = True
        self.status_var.set("Capturing...")
        self.root.update()
        
        # Minimize and wait
        self.root.iconify()
        time.sleep(0.5)
        
        try:
            screenshot = ImageGrab.grab()
            filepath = save_screenshot(screenshot)
            self.root.deiconify()
            self.status_var.set("Saved!")
            print(f"Screenshot: {filepath}")
            self.root.after(2000, lambda: self.status_var.set("Ready"))
        except Exception as e:
            self.root.deiconify()
            self.status_var.set(f"Error: {e}")
            print(f"Error: {e}")
        
        self.capturing = False
    
    def capture_region(self):
        """Capture region using manual coordinates"""
        if self.capturing:
            return
        self.capturing = True
        
        # Simple approach: ask for coordinates
        self.root.iconify()
        time.sleep(0.3)
        
        # Get screen size
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        
        # Create a simple coordinate dialog
        self.root.deiconify()
        self.root.attributes("-topmost", True)
        
        # Ask user for coordinates
        coord_dialog = tk.Toplevel(self.root)
        coord_dialog.title("Enter Coordinates")
        coord_dialog.geometry("300x200")
        coord_dialog.transient(self.root)
        coord_dialog.grab_set()
        
        tk.Label(coord_dialog, text="Screen size: {}x{}".format(screen_w, screen_h)).pack(pady=5)
        tk.Label(coord_dialog, text="Enter coordinates (x1, y1, x2, y2):").pack()
        
        # Entry fields
        frame = tk.Frame(coord_dialog)
        frame.pack(pady=10)
        
        tk.Label(frame, text="x1:").grid(row=0, column=0)
        x1_entry = tk.Entry(frame, width=6)
        x1_entry.grid(row=0, column=1, padx=2)
        x1_entry.insert(0, "100")
        
        tk.Label(frame, text="y1:").grid(row=0, column=2)
        y1_entry = tk.Entry(frame, width=6)
        y1_entry.grid(row=0, column=3, padx=2)
        y1_entry.insert(0, "100")
        
        tk.Label(frame, text="x2:").grid(row=1, column=0)
        x2_entry = tk.Entry(frame, width=6)
        x2_entry.grid(row=1, column=1, padx=2)
        x2_entry.insert(0, "500")
        
        tk.Label(frame, text="y2:").grid(row=1, column=2)
        y2_entry = tk.Entry(frame, width=6)
        y2_entry.grid(row=1, column=3, padx=2)
        y2_entry.insert(0, "400")
        
        result = [None]
        
        def do_capture():
            try:
                x1 = int(x1_entry.get())
                y1 = int(y1_entry.get())
                x2 = int(x2_entry.get())
                y2 = int(y2_entry.get())
                result[0] = (x1, y1, x2, y2)
                coord_dialog.destroy()
            except:
                pass
        
        def cancel():
            result[0] = None
            coord_dialog.destroy()
        
        btn_frame = tk.Frame(coord_dialog)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Capture", command=do_capture).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", command=cancel).pack(side=tk.LEFT, padx=5)
        
        self.root.wait_window(coord_dialog)
        
        if result[0]:
            x1, y1, x2, y2 = result[0]
            self.status_var.set("Capturing...")
            self.root.update()
            self.root.iconify()
            time.sleep(0.3)
            
            try:
                screenshot = ImageGrab.grab(bbox=(x1, y1, x2, y2))
                filepath = save_screenshot(screenshot)
                self.root.deiconify()
                self.status_var.set("Saved!")
                print(f"Region screenshot: {filepath}")
                self.root.after(2000, lambda: self.status_var.set("Ready"))
            except Exception as e:
                self.root.deiconify()
                self.status_var.set(f"Error: {e}")
                print(f"Error: {e}")
        else:
            self.status_var.set("Cancelled")
            self.root.after(1000, lambda: self.status_var.set("Ready"))
        
        self.capturing = False
    
    def run(self):
        print("Screen Capture Tool")
        print(f"Screenshots saved to: {SAVE_DIR}")
        print("")
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleCapture()
    app.run()
