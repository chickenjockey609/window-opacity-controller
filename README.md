# Transparent Maker - Window Opacity Controller

A Windows application that allows you to control the opacity/transparency of any running application window.

## Features

- **Window Enumeration**: Lists all visible, non-minimized windows with their titles and process names
- **Search/Filter**: Quickly find windows by title or process name
- **Opacity Control**: Slider (0-100%) and quick-set buttons (100%, 75%, 50%, 25%, 10%, 0%)
- **Click-Through Mode**: Make windows pass mouse clicks through to windows behind them
- **Auto-Refresh**: Automatically update window list every 3 seconds
- **Reset to Original**: Restore window to its original opacity
- **Administrator Support**: Works best when run as Administrator

## Requirements

- Windows 10/11
- Python 3.8+
- psutil package

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Option 1: Run directly with Python
```bash
python transparent_maker.py
```

### Option 2: Use the batch launcher (Windows)
Double-click `run_transparent_maker.bat`

### Option 3: Use the PowerShell launcher
Right-click `run_transparent_maker.ps1` → "Run with PowerShell"

## How to Use

1. **Launch the application** - The window list will populate automatically
2. **Find your target window** - Use the search box to filter by title or process name
3. **Select a window** - Click on any window in the list
4. **Adjust opacity** - Use the slider or quick-set buttons
5. **Apply changes** - Click "Apply Opacity" or double-click the window in the list
6. **Optional: Enable click-through** - Click "Make Click-Through" to allow clicks to pass through the window

## Tips

- **Run as Administrator** for best results - some applications (especially system apps) require admin rights to modify their opacity
- **Click-through mode** makes the window ignore mouse clicks, passing them to windows behind it
- **0% opacity** makes the window completely invisible but still running
- **Auto-refresh** keeps the window list updated as you open/close applications

## Technical Details

This application uses Windows API calls via `ctypes`:
- `EnumWindows` - Enumerate all top-level windows
- `GetWindowLong` / `SetWindowLong` - Modify window extended styles
- `SetLayeredWindowAttributes` - Set window opacity (alpha channel)
- `WS_EX_LAYERED` - Required extended window style for transparency
- `WS_EX_TRANSPARENT` - Makes window click-through
- `LWA_ALPHA` - Flag for alpha-based transparency

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Failed to set opacity" | Run as Administrator |
| Window not in list | Ensure window is visible and not minimized |
| Changes don't persist | Some apps reset opacity on redraw; use auto-refresh |
| Antivirus flags app | This is a false positive; the app uses legitimate Windows APIs |

## License

MIT License - Feel free to use and modify.

## Author

Transparent Maker