#!/usr/bin/env python3
"""
Screen Capture Tool - WSL Wrapper
Calls Windows Python for actual screen capture
"""

import subprocess
import sys
import os

# Path to Windows Python (WSL format)
WIN_PYTHON = "/mnt/c/Users/matth/AppData/Local/Programs/Python/Python311/python.exe"
# Script path needs to be Windows format for Windows Python to understand
SCRIPT_PATH_WIN = r"C:\Users\matth\DEV\screen-capture\capture_win.py"

def main():
    # Check if Windows Python exists (use WSL path format for check)
    if not os.path.exists(WIN_PYTHON):
        print("Error: Windows Python not found at expected location")
        print(f"Expected: {WIN_PYTHON}")
        print("Please install Python on Windows from python.org")
        sys.exit(1)
    
    # In WSL, use the /mnt/c/... path directly - WSL can run Windows exes
    win_python_wsl = WIN_PYTHON
    
    # Call Windows Python to run the capture script
    try:
        result = subprocess.run(
            [win_python_wsl, SCRIPT_PATH_WSL],
            capture_output=False,
            text=True
        )
        sys.exit(result.returncode)
    except Exception as e:
        print(f"Error launching screen capture: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
