from PySide6.QtWidgets import QSystemTrayIcon, QApplication
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMenu
from .icons import get as get_icon
from .theme import Color


class TrayIcon:
    def __init__(self, on_show, on_settings, on_quit):
        self._on_show = on_show
        self._on_settings = on_settings
        self._on_quit = on_quit
        self.tray = QSystemTrayIcon()
        self.tray.setIcon(QIcon(get_icon("zap", 32, Color.ACCENT).pixmap(32, 32)))
        self.tray.setToolTip("QuickPrompt")
        self._build_menu()
        self.tray.activated.connect(self._on_activated)
        self.tray.show()

    def _build_menu(self):
        menu = QMenu()
        show_action = menu.addAction("打开主界面")
        show_action.triggered.connect(self._on_show)
        menu.addSeparator()
        settings_action = menu.addAction("设置")
        settings_action.triggered.connect(self._on_settings)
        menu.addSeparator()
        quit_action = menu.addAction("退出")
        quit_action.triggered.connect(self._on_quit)
        self.tray.setContextMenu(menu)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._on_show()

    def show_message(self, title: str, message: str):
        self.tray.showMessage(title, message, QSystemTrayIcon.Information, 3000)
