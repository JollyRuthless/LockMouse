# MouseLocker 🔒

A lightweight Windows system tray app that locks your mouse cursor to the current monitor with a single hotkey. Built for gamers who play in borderless windowed mode across a multi-monitor setup.

## The Problem

When playing games in borderless windowed mode, your mouse can fly off to another monitor mid-game — breaking your focus, clicking on the wrong thing, or minimising your game entirely.

## The Solution

MouseLocker sits quietly in your system tray and lets you instantly lock your cursor to whichever monitor you are on. Press the hotkey again to unlock it.

---

## Features

- **Global hotkey** — works even when a game has focus
- **System tray icon** — green padlock when locked, grey when unlocked
- **Watchdog thread** — re-applies the lock every 50ms so games can't silently clear it
- **Auto elevation** — automatically requests Administrator rights on launch (required to work with elevated game processes)
- **Single instance** — won't let you accidentally run it twice
- **No config files** — everything is in one Python script

---

## Hotkey

| Action | Default Shortcut |
|--------|-----------------|
| Lock cursor to current monitor | `Ctrl + Alt + L` |
| Unlock cursor | `Ctrl + Alt + L` |

To change the hotkey, edit these two lines near the top of `mouse_locker.py`:

```python
HOTKEY_MODIFIERS = {"ctrl", "alt"}
HOTKEY_KEY = "l"
```

---

## Requirements

- Windows 10 or 11
- Python 3.9+
- The following Python packages (installed automatically by `build_exe.bat`):

```
pywin32
pynput
pystray
pillow
pyinstaller
```

---

## Running from Source

1. Clone or download this repo
2. Install dependencies:

```bash
pip install pywin32 pynput pystray pillow
```

3. Run the script:

```bash
python mouse_locker.py
```

A UAC prompt will appear asking for Administrator rights — click Yes. The app will then appear in your system tray.

---

## Building a Standalone EXE

If you want a single `.exe` file that runs on any Windows PC without Python installed:

1. Make sure `build_exe.bat` and `mouse_locker.py` are in the same folder
2. Double-click `build_exe.bat` (**do not** run it as Administrator)
3. Wait for the build to finish
4. Find `MouseLocker.exe` in the `dist` folder

The EXE is fully self-contained — just copy it to any Windows machine and run it. No Python or extra installs needed.

> **Note:** Windows Defender or other antivirus software may flag PyInstaller-built EXEs as suspicious. This is a known false positive with PyInstaller. You may need to add an exception.

---

## Usage

1. Launch `MouseLocker.exe` (or run `mouse_locker.py`)
2. Click **Yes** on the UAC Administrator prompt
3. The padlock icon appears in your system tray
4. Start your game
5. Press `Ctrl + Alt + L` to lock your cursor to the current screen
6. Press `Ctrl + Alt + L` again when you want to unlock

---

## Why Administrator Rights?

Most modern games run as Administrator. Windows prevents lower-privilege processes from sending global hotkeys to — or confining the cursor against — a higher-privilege process. Running MouseLocker as Administrator puts it at the same level as your game so everything works correctly.

---

## Tray Icon

| Icon | Meaning |
|------|---------|
| 🟢 Green padlock | Cursor is **locked** to current monitor |
| ⚫ Grey padlock | Cursor is **unlocked** |

Right-click the tray icon for options, including **Exit**.

---

## License

MIT — free to use, modify, and distribute.

---

## Contributing

Pull requests welcome! Some ideas for future improvements:

- Remember which monitor was locked across restarts
- Per-game profiles
- Configurable hotkey via a settings GUI
- Custom tray icon
