# -*- coding: utf-8 -*-
"""
MouseLocker - Keep your cursor on the current monitor
Toggle lock/unlock with Ctrl+Alt+L (configurable below)
Runs in the system tray. Right-click tray icon to exit.

Author:   JollyRuthless
GitHub:   https://github.com/JollyRuthless
Created:  2026-05-05
Version:  1.0.0

Requirements:
    pip install pywin32 pynput pystray pillow

Usage:
    python mouse_locker.py
    (Will auto-relaunch as Administrator if not already elevated)
"""

import threading
import ctypes
import ctypes.wintypes
import sys
import os
import time
import subprocess

# -------------------------------------------------------------------
# Hotkey configuration
# Modifiers: "ctrl", "alt", "shift"   Key: any letter/number/f-key
# -------------------------------------------------------------------
HOTKEY_MODIFIERS = {"ctrl", "alt"}
HOTKEY_KEY = "l"
# -------------------------------------------------------------------

# Auto-elevate to Administrator
# Games usually run elevated; ClipCursor and global hotkeys only work
# reliably when MouseLocker runs at the same privilege level.

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def relaunch_as_admin():
    script = sys.argv[0]
    params = " ".join(f'"{a}"' for a in sys.argv[1:])
    ret = ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, f'"{script}" {params}', None, 1
    )
    if ret <= 32:
        ctypes.windll.user32.MessageBoxW(
            0,
            "Could not get Administrator rights.\n"
            "Right-click mouse_locker.py and choose 'Run as administrator'.",
            "MouseLocker - Elevation Failed",
            0x10,
        )
    sys.exit(0)

if not is_admin():
    relaunch_as_admin()

# Imports (only after elevation check)

try:
    import win32api
    import win32con
    import win32gui
except ImportError:
    ctypes.windll.user32.MessageBoxW(
        0, "pywin32 not found.\nRun:  pip install pywin32", "MouseLocker", 0x10)
    sys.exit(1)

try:
    import pystray
    from PIL import Image, ImageDraw
except ImportError:
    ctypes.windll.user32.MessageBoxW(
        0, "pystray / Pillow not found.\nRun:  pip install pystray pillow", "MouseLocker", 0x10)
    sys.exit(1)

# Win32 constants & helpers

user32 = ctypes.windll.user32

MOD_MAP = {
    "alt":   win32con.MOD_ALT,
    "ctrl":  win32con.MOD_CONTROL,
    "shift": win32con.MOD_SHIFT,
}

VK_MAP = {c: ord(c.upper()) for c in "abcdefghijklmnopqrstuvwxyz0123456789"}
for i in range(1, 25):
    VK_MAP[f"f{i}"] = win32con.VK_F1 + i - 1

HOTKEY_ID = 1
MOD_FLAGS = 0
for m in HOTKEY_MODIFIERS:
    MOD_FLAGS |= MOD_MAP.get(m.lower(), 0)
VK_CODE = VK_MAP.get(HOTKEY_KEY.lower(), ord(HOTKEY_KEY.upper()))


class RECT(ctypes.Structure):
    _fields_ = [
        ("left",   ctypes.c_long),
        ("top",    ctypes.c_long),
        ("right",  ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]


def get_monitor_rect_at_cursor():
    pt = win32api.GetCursorPos()
    hmon = user32.MonitorFromPoint(
        ctypes.wintypes.POINT(pt[0], pt[1]),
        2,  # MONITOR_DEFAULTTONEAREST
    )
    info = win32api.GetMonitorInfo(hmon)
    return info["Monitor"]


def clip_cursor(rect):
    rc = RECT(*rect)
    user32.ClipCursor(ctypes.byref(rc))


def unclip_cursor():
    user32.ClipCursor(None)


def show_toast(title, msg):
    try:
        ps = (
            '[Windows.UI.Notifications.ToastNotificationManager,'
            ' Windows.UI.Notifications, ContentType=WindowsRuntime] | Out-Null;'
            '$t = [Windows.UI.Notifications.ToastNotificationManager]::'
            'GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);'
            f'$t.GetElementsByTagName("text")[0].AppendChild($t.CreateTextNode("{title}")) | Out-Null;'
            f'$t.GetElementsByTagName("text")[1].AppendChild($t.CreateTextNode("{msg}")) | Out-Null;'
            '$n = [Windows.UI.Notifications.ToastNotification]::new($t);'
            '[Windows.UI.Notifications.ToastNotificationManager]::'
            'CreateToastNotifier("MouseLocker").Show($n);'
        )
        subprocess.Popen(
            ["powershell", "-WindowStyle", "Hidden", "-Command", ps],
            creationflags=0x08000000,
        )
    except Exception:
        pass


# Tray icon

# When frozen as EXE, PyInstaller extracts bundled files to sys._MEIPASS (a temp folder)
# When running as a plain .py, look in the same folder as the script
if getattr(sys, "frozen", False):
    _BASE = sys._MEIPASS
else:
    _BASE = os.path.dirname(os.path.abspath(__file__))

ICON_PATH = os.path.join(_BASE, "ScreenLock_Icon.png")

def make_icon(locked):
    # Try to load the custom icon file first
    if os.path.exists(ICON_PATH):
        img = Image.open(ICON_PATH).convert("RGBA").resize((64, 64), Image.LANCZOS)
        if not locked:
            # Dim the icon slightly when unlocked so there is a visual difference
            r, g, b, a = img.split()
            r = r.point(lambda x: int(x * 0.45))
            g = g.point(lambda x: int(x * 0.45))
            b = b.point(lambda x: int(x * 0.45))
            img = Image.merge("RGBA", (r, g, b, a))
        return img

    # Fallback: draw a simple padlock if icon file is missing
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    body_col    = (40, 200, 80)  if locked else (160, 160, 160)
    shackle_col = (30, 160, 60) if locked else (120, 120, 120)
    keyhole_col = (20, 100, 40) if locked else (80, 80, 80)
    d.rounded_rectangle([12, 30, 52, 58], radius=6, fill=body_col)
    if locked:
        d.arc([18, 10, 46, 38], start=180, end=0, fill=shackle_col, width=6)
    else:
        d.arc([26, 6, 54, 34], start=180, end=0, fill=shackle_col, width=6)
        d.line([54, 20, 54, 34], fill=shackle_col, width=6)
    d.ellipse([27, 37, 37, 47], fill=keyhole_col)
    d.polygon([(32, 45), (28, 55), (36, 55)], fill=keyhole_col)
    return img


# Core app

class MouseLocker:
    def __init__(self):
        self.locked      = False
        self._lock_rect  = None
        self.icon        = None
        self._stop_event = threading.Event()

    def lock(self):
        self._lock_rect = get_monitor_rect_at_cursor()
        clip_cursor(self._lock_rect)
        self.locked = True
        self._refresh_icon()
        show_toast("MouseLocker", "Cursor LOCKED to current monitor")

    def unlock(self):
        self._lock_rect = None
        unclip_cursor()
        self.locked = False
        self._refresh_icon()
        show_toast("MouseLocker", "Cursor unlocked")

    def toggle(self):
        if self.locked:
            self.unlock()
        else:
            self.lock()

    # Watchdog - re-applies ClipCursor every 50ms while locked.
    # Needed because DirectX / games can silently clear it.
    def _watchdog(self):
        while not self._stop_event.is_set():
            if self.locked and self._lock_rect:
                clip_cursor(self._lock_rect)
            time.sleep(0.05)

    # RegisterHotKey - works even when a full-screen game has focus.
    # pynput hooks cannot reliably intercept keys from elevated game processes.
    def _hotkey_thread(self):
        ok = user32.RegisterHotKey(None, HOTKEY_ID, MOD_FLAGS, VK_CODE)
        if not ok:
            show_toast(
                "MouseLocker - Warning",
                "Could not register hotkey. Try changing HOTKEY_KEY in the script.",
            )
            return

        msg = ctypes.wintypes.MSG()
        while not self._stop_event.is_set():
            if user32.PeekMessageW(
                ctypes.byref(msg), None, 0, 0, win32con.PM_REMOVE
            ):
                if msg.message == win32con.WM_HOTKEY and msg.wParam == HOTKEY_ID:
                    threading.Thread(target=self.toggle, daemon=True).start()
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
            else:
                time.sleep(0.01)

        user32.UnregisterHotKey(None, HOTKEY_ID)

    def _refresh_icon(self):
        if self.icon:
            self.icon.icon  = make_icon(self.locked)
            status          = "LOCKED" if self.locked else "unlocked"
            self.icon.title = f"MouseLocker - {status}  ({self._hotkey_label()})"

    def _hotkey_label(self):
        mods = "+".join(sorted(m.capitalize() for m in HOTKEY_MODIFIERS))
        return f"{mods}+{HOTKEY_KEY.upper()}"

    def _build_tray(self):
        def label(item):
            return "LOCKED - click to unlock" if self.locked else "Unlocked - click to lock"

        menu = pystray.Menu(
            pystray.MenuItem(label, lambda icon, item: self.toggle(), default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit MouseLocker", self._quit),
        )
        self.icon = pystray.Icon(
            "MouseLocker",
            make_icon(False),
            f"MouseLocker - unlocked  ({self._hotkey_label()})",
            menu,
        )

    def _quit(self, icon=None, item=None):
        self._stop_event.set()
        unclip_cursor()
        if self.icon:
            self.icon.stop()

    def run(self):
        self._build_tray()
        threading.Thread(target=self._watchdog,      daemon=True).start()
        threading.Thread(target=self._hotkey_thread, daemon=True).start()
        self.icon.run()  # must be on main thread on Windows


# Entry point

if __name__ == "__main__":
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "MouseLockerSingleInstance")
    if ctypes.windll.kernel32.GetLastError() == 183:
        ctypes.windll.user32.MessageBoxW(
            0,
            "MouseLocker is already running.\nCheck your system tray.",
            "MouseLocker",
            0x40,
        )
        sys.exit(0)

    app = MouseLocker()
    app.run()
