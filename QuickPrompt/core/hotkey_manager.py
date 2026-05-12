"""Global hotkey via Windows RegisterHotKey API — no admin rights needed."""
import ctypes
import traceback
from ctypes import wintypes
from PySide6.QtCore import QAbstractNativeEventFilter
from PySide6.QtWidgets import QApplication

from .db import get_config, set_config

DEFAULT_HOTKEY = "Ctrl+Shift+F9"

# Windows constants
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
WM_HOTKEY = 0x0312

VK_MAP = {
    "Q": 0x51, "W": 0x57, "E": 0x45, "R": 0x52, "T": 0x54, "Y": 0x59,
    "U": 0x55, "I": 0x49, "O": 0x4F, "P": 0x50, "A": 0x41, "S": 0x53,
    "D": 0x44, "F": 0x46, "G": 0x47, "H": 0x48, "J": 0x4A, "K": 0x4B,
    "L": 0x4C, "Z": 0x5A, "X": 0x58, "C": 0x43, "V": 0x56, "B": 0x42,
    "N": 0x4E, "M": 0x4D,
    "0": 0x30, "1": 0x31, "2": 0x32, "3": 0x33, "4": 0x34,
    "5": 0x35, "6": 0x36, "7": 0x37, "8": 0x38, "9": 0x39,
    "F1": 0x70, "F2": 0x71, "F3": 0x72, "F4": 0x73,
    "F5": 0x74, "F6": 0x75, "F7": 0x76, "F8": 0x77,
    "F9": 0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
    "SPACE": 0x20, "TAB": 0x09, "ENTER": 0x0D,
}

MOD_MAP = {"ALT": MOD_ALT, "CTRL": MOD_CONTROL, "SHIFT": MOD_SHIFT, "WIN": MOD_WIN}


def _parse_hotkey(key_str: str) -> tuple[int, int]:
    parts = [p.strip().upper() for p in key_str.split("+")]
    mods = 0
    vk = 0
    for p in parts:
        if p in MOD_MAP:
            mods |= MOD_MAP[p]
        elif p in VK_MAP:
            vk = VK_MAP[p]
        else:
            return 0, 0
    return mods, vk


class MSG(ctypes.Structure):
    """Windows MSG — no manual padding, ctypes handles alignment."""
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt_x", wintypes.LONG),
        ("pt_y", wintypes.LONG),
    ]


class HotkeyManager(QAbstractNativeEventFilter):
    """Global hotkey via RegisterHotKey(NULL) + thread-level WM_HOTKEY."""

    def __init__(self) -> None:
        super().__init__()
        self._callback = None
        self._current_key = get_config("hotkey", DEFAULT_HOTKEY)
        self._hotkey_id = 1
        self._registered = False

    def set_callback(self, callback) -> None:
        self._callback = callback

    def register(self) -> bool:
        app = QApplication.instance()
        if app is None:
            return False
        app.installNativeEventFilter(self)
        return self._do_register(self._current_key)

    def _do_register(self, key_str: str) -> bool:
        self._unregister_internal()
        mods, vk = _parse_hotkey(key_str)
        if vk == 0:
            print(f"[Hotkey] Parse failed for: {key_str}")
            return False

        user32 = ctypes.windll.user32
        # Use NULL HWND — posts WM_HOTKEY to thread message queue, not window
        result = user32.RegisterHotKey(None, self._hotkey_id, mods, vk)
        err = ctypes.GetLastError()

        with open("hotkey_debug.log", "a") as f:
            f.write(f"RegisterHotKey(NULL, id={self._hotkey_id}, mods=0x{mods:04X}, vk=0x{vk:02X}) => {result}, GetLastError={err}\n")

        if result != 0:
            self._registered = True
            self._current_key = key_str
            return True
        return False

    def _unregister_internal(self) -> None:
        if self._registered:
            ctypes.windll.user32.UnregisterHotKey(None, self._hotkey_id)
            self._registered = False

    def unregister(self) -> None:
        self._unregister_internal()
        app = QApplication.instance()
        if app is not None:
            app.removeNativeEventFilter(self)

    def change_hotkey(self, new_key: str) -> bool:
        old_key = self._current_key
        was_registered = self._registered
        if was_registered:
            self._unregister_internal()
        if self._do_register(new_key):
            set_config("hotkey", new_key)
            return True
        else:
            if was_registered:
                self._do_register(old_key)
            return False

    def nativeEventFilter(self, event_type, message):
        """Intercept WM_HOTKEY from thread message queue."""
        if message is None or message == 0:
            return False, 0
        try:
            # Use from_address instead of ctypes.cast — more stable with PySide6
            msg = MSG.from_address(int(message))
            if msg.message == WM_HOTKEY:
                with open("hotkey_debug.log", "a") as f:
                    f.write(f"WM_HOTKEY received: wParam={msg.wParam}, expected_id={self._hotkey_id}\n")
                if msg.wParam == self._hotkey_id:
                    with open("hotkey_debug.log", "a") as f:
                        f.write("MATCH — firing callback\n")
                    if self._callback:
                        self._callback()
                    return True, 0
        except Exception:
            with open("hotkey_debug.log", "a") as f:
                traceback.print_exc(file=f)
        return False, 0

    @property
    def current_key(self) -> str:
        return self._current_key
