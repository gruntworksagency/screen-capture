# Screen Capture Tool

A minimalist screen capture tool with full-screen and region selection capabilities.

## Features

- **Full Screen Capture**: Press Ctrl+Shift+4 or click "Full Screen" button
- **Region Capture**: Press Ctrl+Shift+5 or click "Region" button
- **Visual Region Selection**: Click and drag to select area with overlay
- **Auto-save**: Screenshots saved with timestamp to `~/Pictures/Screenshots/`
- **Hotkey Support**: Global hotkeys work even when window is not focused
- **Simple UI**: Clean, minimalist interface matching voice-dictation style

## Installation

Double-click `setup.bat` or run:

```bash
setup.bat
```

This creates a virtual environment and installs dependencies.

## Usage

### Run the tool:

```bash
run.bat
```

Or with Python directly:

```bash
python capture.py
```

### Hotkeys:

- **Ctrl+Shift+4**: Capture full screen
- **Ctrl+Shift+5**: Capture selected region

### Region Selection:

1. Press Ctrl+Shift+5 (or click "Region" button)
2. Click and drag to select the area
3. Release to capture
4. Press ESC to cancel

## Requirements

- Windows (tested on Windows 10/11)
- Python 3.8+
- tkinter (usually included with Python)

## File Structure

```
screen-capture/
├── capture.py          # Main application
├── requirements.txt    # Python dependencies
├── setup.bat          # Setup script
├── run.bat            # Run script
└── README.md          # This file
```

## Notes

- Screenshots are saved as PNG files with timestamp: `screenshot_YYYYMMDD_HHMMSS.png`
- Default save location: `C:\Users\[Username]\Pictures\Screenshots`
- The tool creates the directory automatically if it doesn't exist
