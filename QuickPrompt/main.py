"""QuickPrompt — prompt template manager with global hotkey activation."""
import sys
import signal
import traceback
import ctypes
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QAbstractNativeEventFilter
from core.hotkey_manager import MSG
from core.db import init_db
from core.hotkey_manager import HotkeyManager
from ui.main_window import MainWindow
from ui.tray_icon import TrayIcon
from ui.theme import STYLESHEET

MUTEX_NAME = "QuickPrompt_SingleInstance"
WM_SHOW_QUICKPROMPT = None  # Registered window message ID


def _get_show_message_id() -> int:
    """Register (once) a custom Windows message to wake the existing instance."""
    global WM_SHOW_QUICKPROMPT
    if WM_SHOW_QUICKPROMPT is None:
        WM_SHOW_QUICKPROMPT = ctypes.windll.user32.RegisterWindowMessageW("QuickPrompt_ShowWindow")
    return WM_SHOW_QUICKPROMPT


def _wake_existing_instance() -> None:
    """Send a custom message to the existing QuickPrompt window."""
    msg_id = _get_show_message_id()
    # HWND_BROADCAST = 0xFFFF — broadcast to all top-level windows
    ctypes.windll.user32.PostMessageW(0xFFFF, msg_id, 0, 0)


def check_single_instance() -> bool:
    """Return True if first instance, False if another is already running."""
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateMutexW(None, True, MUTEX_NAME)
    err = kernel32.GetLastError()
    if err == 183:  # ERROR_ALREADY_EXISTS
        _wake_existing_instance()
        return False
    return True


class _WakeFilter(QAbstractNativeEventFilter):
    """Listens for the custom WM_SHOW message from other instances."""
    def __init__(self, toggle_callback):
        super().__init__()
        self._toggle = toggle_callback

    def nativeEventFilter(self, event_type, message):
        if message is None or message == 0:
            return False, 0
        try:
            msg = MSG.from_address(int(message))
            if msg.message == _get_show_message_id():
                self._toggle()
                return True, 0
        except Exception:
            pass
        return False, 0


class QuickPromptApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.app.setStyleSheet(STYLESHEET)
        init_db()

        self.hotkey_manager = HotkeyManager()
        self.window = MainWindow(self.hotkey_manager)

        self.tray = TrayIcon(
            on_show=self._toggle_window,
            on_settings=self._show_settings,
            on_quit=self._quit,
        )

        self.hotkey_manager.set_callback(self._toggle_window)
        if not self.hotkey_manager.register():
            self.tray.show_message(
                "QuickPrompt",
                f"Hotkey {self.hotkey_manager.current_key} conflict — change in Settings.",
            )

        # Listen for wake-up messages from duplicate instances
        self._wake_filter = _WakeFilter(self._toggle_window)
        self.app.installNativeEventFilter(self._wake_filter)

        self.window.show()
        QTimer.singleShot(500, self.window.mark_ready)

    def _toggle_window(self):
        if self.window.isVisible():
            from PySide6.QtWidgets import QDialog
            for child in self.window.findChildren(QDialog):
                if child.isVisible():
                    child.reject()
            self.window.hide()
        else:
            self.window._ready = False
            self.window.show()
            self.window.activateWindow()
            self.window.raise_()
            self.window.template_list.search_input.setFocus()
            QTimer.singleShot(300, self.window.mark_ready)

    def _show_settings(self):
        from ui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(self.hotkey_manager, self.window)
        dlg.exec_()

    def _quit(self):
        if self.tray:
            self.tray.tray.hide()
        self.window.close()
        self.app.quit()

    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    if not check_single_instance():
        sys.exit(0)
    try:
        QuickPromptApp().run()
    except Exception:
        traceback.print_exc()
        with open("crash.log", "w") as f:
            traceback.print_exc(file=f)
        sys.exit(1)
