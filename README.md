# Windows Screenshot Tool (Mac-style)

A lightweight Windows screenshot utility with Mac-style drag-to-select and preview functionality.

## Features

- **Ctrl+S** - Take a screenshot (drag to select area)
- **Ctrl+Q** - Quit the application
- Drag to select any area of your screen
- Screenshots automatically save to `Pictures\Screenshots` folder
- Preview appears in lower right corner (auto-closes after 5 seconds)
- Draggable preview window
- Double-click preview to open the image
- Press ESC to cancel selection
- **Runs silently in the background** - no Command Prompt window!

## Quick Start (Easiest Way)

1. **First time only**: Double-click `install.bat` to install dependencies

2. **To run the tool**: Double-click `start_admin.vbs`
   - Click "Yes" when Windows asks for admin permission
   - The tool runs silently in the background (no black window!)
   - Press **Ctrl+S** to start taking screenshots
   - Press **Ctrl+Q** to quit when done

## Installation Details

Make sure you have Python installed (3.7 or higher)

1. Install dependencies (one-time):
   ```
   pip install -r requirements.txt
   ```
   OR just double-click `install.bat`

## Usage Options

### Option 1: Silent Background (Recommended)
- Double-click `start_admin.vbs`
- Runs without any console window
- Requires admin permission for global hotkeys

### Option 2: With Command Prompt (For Debugging)
- Right-click `run.bat` → Run as administrator
- Shows messages in Command Prompt window
- Useful to see if screenshots are being saved

## How It Works

1. Press **Ctrl+S** anywhere on your system
2. Your screen dims with a dark overlay and cursor changes to a crosshair
3. **Click and drag** to select the area you want to capture
4. Release to capture (or press **ESC** to cancel)
5. A preview thumbnail appears in the lower right corner
6. You can drag the preview around or double-click to open the full image
7. Preview auto-closes after 5 seconds
8. All screenshots are saved with timestamps in `Pictures\Screenshots`

## Running on Startup (Optional)

To have the tool start automatically when Windows boots:

1. Press `Windows Key + R`
2. Type: `shell:startup` and press Enter
3. Right-click in the folder → New → Shortcut
4. Browse to `C:\dev\screenshot-tool\start_admin.vbs`
5. Name it "Screenshot Tool" and click Finish

Now the tool will start automatically every time you log in!

## Troubleshooting

**Hotkeys not working?**
- Make sure you ran `start_admin.vbs` (not just `start_silent.bat`)
- The keyboard library requires admin permissions for global hotkeys
- Try closing and restarting the tool

**Preview not showing?**
- Check if the screenshot was saved in `Pictures\Screenshots`
- The preview auto-closes after 5 seconds
- Make sure you dragged an area (not just clicked)

**How do I know if it's running?**
- Press **Ctrl+S** - if the screen dims, it's running!
- Check Task Manager → Details → look for `pythonw.exe`
- If using `run.bat`, you'll see the Command Prompt window

**Want to stop it?**
- Press **Ctrl+Q** while it's running
- OR open Task Manager, find `pythonw.exe`, and End Task

## Files Explained

- `screenshot_tool.py` - Main script (shows console output)
- `screenshot_tool_silent.pyw` - Silent version (no console)
- `start_admin.vbs` - Launches silently with admin rights ⭐ **Use this one!**
- `start_silent.bat` - Alternative silent launcher
- `run.bat` - Runs with console window (for debugging)
- `install.bat` - Installs Python dependencies

## Customization

Edit `screenshot_tool_silent.pyw` to customize:
- Preview size: Line 58 (`max_size = 300`)
- Auto-close delay: Line 83 (`self.root.after(5000, self.close)`)
- Hotkeys: Lines 157-158
- Screenshot location: Lines 147-148

## Notes

- Screenshots are named with timestamp: `Screenshot_2024-01-15_14-30-25.png`
- Preview shows scaled version (max 300px), original full-resolution is always saved
- Red outline shows your selection area as you drag
- Minimum selection size is 5x5 pixels
