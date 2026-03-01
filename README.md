# Mac Screenshots for PC

A Windows screenshot tool that replicates the macOS screenshot experience — area selection with clean crosshairs, a floating thumbnail preview, clipboard integration, and drag-to-app support.

## Features

- **Mac-style area selection** — dimmed overlay with thin crosshair lines and live dimensions display
- **Floating thumbnail preview** — slides in from the bottom-right corner, stays for 4 seconds, then slides away (just like macOS)
- **Drag into apps** — drag the preview bubble or paste (`Ctrl+V`) directly into Claude, Google Docs, Slack, Discord, etc.
- **Auto clipboard** — screenshots are copied to clipboard automatically on capture
- **Screen recording** — record your screen to MP4 with `Ctrl+Shift+R`
- **Runs silently** — use the `.pyw` version for a no-console background tool

## Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+Shift+S` | Take a screenshot |
| `Ctrl+Shift+R` | Start / stop screen recording |
| `Ctrl+Q` | Quit |
| `Escape` | Cancel current selection |

## Preview Bubble Controls

| Action | What it does |
|---|---|
| Click | Copy to clipboard |
| Drag | Move the bubble / prepare file for paste |
| Swipe right | Dismiss immediately |
| Double-click | Open the image file |

## Installation

### Requirements

- Windows 10/11
- Python 3.10+

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Or use the installer
install.bat
```

### Run

```bash
# With console (shows status messages)
python screenshot_tool.py

# Silent mode (no console window)
pythonw screenshot_tool_silent.pyw

# Silent mode with admin (needed for global hotkeys in some apps)
start_admin.vbs
```

Screenshots are saved to `~/Pictures/Screenshots/`.

## How It Works

1. Press `Ctrl+Shift+S` — screen dims with a crosshair overlay
2. Click and drag to select an area — the selected region stays bright while the rest is dimmed
3. Release — screenshot is saved and copied to clipboard
4. A thumbnail slides in from the bottom-right corner
5. Click the thumbnail to re-copy, drag it toward an app, or just let it auto-dismiss after 4 seconds

## Files

| File | Purpose |
|---|---|
| `screenshot_tool.py` | Main tool with console output |
| `screenshot_tool_silent.pyw` | Silent version (no console) |
| `drag_helper.py` | Windows clipboard utilities for file drag/paste |
| `requirements.txt` | Python dependencies |
| `install.bat` | Dependency installer |
| `run.bat` | Quick launcher |
| `start_admin.vbs` | Launch silent mode with admin rights |
| `start_silent.bat` | Launch silent mode without admin |
