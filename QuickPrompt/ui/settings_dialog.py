from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QCheckBox, QFrame, QSizePolicy, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from core.db import get_config, set_config
from core.autostart import set_auto_start
from core.ai_filler import save_ai_config, get_ai_config, test_connection
from .theme import Color, Spacing, Font, Radius
from .icons import get as get_icon
from .message_dialog import MessageDialog


class SettingsDialog(QDialog):
    def __init__(self, hotkey_manager, parent=None):
        super().__init__(parent)
        self._hotkey_manager = hotkey_manager
        self.setWindowTitle("设置")
        self.setMinimumWidth(460)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QDialog {{ background-color: {Color.SURFACE}; border-radius: {Radius.LG}px; }}")
        self._build_ui()
        self._load_values()

    def _section_header(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(
            f"font-size: {Font.SIZE_SM}px; font-weight: {Font.W_BOLD}; "
            f"color: {Color.MUTED}; margin-top: {Spacing.SM}px; background: transparent;"
        )
        return label

    def _field_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(
            f"font-size: {Font.SIZE}px; color: {Color.MUTED}; "
            f"margin-top: {Spacing.SM}px; background: transparent;"
        )
        return label

    def _build_header(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(36)
        bar.setStyleSheet(
            f"background-color: {Color.SURFACE}; "
            f"border-top-left-radius: {Radius.LG}px; "
            f"border-top-right-radius: {Radius.LG}px; "
        )
        hl = QHBoxLayout(bar)
        hl.setContentsMargins(Spacing.LG, 0, Spacing.SM, 0)
        icon_label = QLabel()
        icon_label.setPixmap(get_icon("settings", 16, Color.ACCENT).pixmap(16, 16))
        hl.addWidget(icon_label)
        title = QLabel("设置")
        title.setStyleSheet(f"font-size: {Font.SIZE}px; font-weight: {Font.W_BOLD}; color: {Color.TEXT}; background: transparent;")
        hl.addWidget(title)
        hl.addStretch()
        _hover = f"QPushButton {{ border: none; border-radius: {Radius.SM}px; background: transparent; }} QPushButton:hover {{ background-color: {Color.HOVER}; }}"
        close_btn = QPushButton()
        close_btn.setIcon(get_icon("x", 16, Color.MUTED))
        close_btn.setFixedSize(28, 28)
        close_btn.setStyleSheet(_hover)
        close_btn.clicked.connect(self.reject)
        hl.addWidget(close_btn)
        bar.mousePressEvent = lambda e: setattr(self, "_drag_pos", e.globalPosition().toPoint())
        bar.mouseMoveEvent = lambda e: (self.move(self.pos() + e.globalPosition().toPoint() - self._drag_pos), setattr(self, "_drag_pos", e.globalPosition().toPoint()),) if hasattr(self, "_drag_pos") else None
        return bar

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_header())

        body = QWidget()
        body.setStyleSheet("background: transparent;")
        body_layout = QVBoxLayout(body)
        body_layout.setSpacing(Spacing.SM)
        body_layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)

        title = QLabel("设置")
        title.setStyleSheet(f"font-size: {Font.SIZE_XL}px; font-weight: {Font.W_BOLD}; background: transparent;")
        body_layout.addWidget(title)

        body_layout.addWidget(self._section_header("通用"))
        body_layout.addWidget(self._field_label("全局快捷键"))
        self.hotkey_input = QLineEdit()
        self.hotkey_input.setPlaceholderText("例如 Alt+Shift+Q")
        body_layout.addWidget(self.hotkey_input)

        self.auto_start_cb = QCheckBox("开机自启动")
        body_layout.addWidget(self.auto_start_cb)
        self.default_enter_cb = QCheckBox("粘贴后自动回车")
        body_layout.addWidget(self.default_enter_cb)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background-color: {Color.BORDER}; margin: {Spacing.SM}px 0;")
        body_layout.addWidget(sep)

        body_layout.addWidget(self._section_header("AI 配置"))
        body_layout.addWidget(self._field_label("Base URL"))
        self.base_url_input = QLineEdit()
        self.base_url_input.setPlaceholderText("https://api.deepseek.com")
        body_layout.addWidget(self.base_url_input)
        body_layout.addWidget(self._field_label("Model"))
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("deepseek-v4-flash")
        body_layout.addWidget(self.model_input)
        body_layout.addWidget(self._field_label("API Key"))
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setPlaceholderText("sk-...")
        body_layout.addWidget(self.api_key_input)

        body_layout.addSpacing(Spacing.MD)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)
        _btn = f"QPushButton {{ border: none; border-radius: {Radius.SM}px; padding: 6px 14px; background: transparent; color: {Color.TEXT}; }} QPushButton:hover {{ background-color: {Color.HOVER}; }}"
        test_btn = QPushButton("测试连接")
        test_btn.setStyleSheet(_btn)
        test_btn.clicked.connect(self._test_connection)
        btn_row.addWidget(test_btn)
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(_btn)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        save_btn = QPushButton("保存")
        save_btn.setStyleSheet(
            f"QPushButton {{ background-color: {Color.TEXT}; color: {Color.BG}; "
            f"font-weight: {Font.W_BOLD}; border: none; border-radius: {Radius.SM}px; padding: 6px 14px; }}"
            f"QPushButton:hover {{ background-color: {Color.MUTED}; }}"
        )
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)
        body_layout.addLayout(btn_row)

        layout.addWidget(body, 1)

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.reject()
            return
        super().keyPressEvent(event)

    def _load_values(self):
        self.hotkey_input.setText(self._hotkey_manager.current_key)
        self.auto_start_cb.setChecked(get_config("auto_start") == "1")
        self.default_enter_cb.setChecked(get_config("default_enter", "1") == "1")
        cfg = get_ai_config()
        self.base_url_input.setText(cfg["base_url"])
        self.model_input.setText(cfg["model"])
        self.api_key_input.setText(cfg["api_key"])

    def _save(self):
        new_hk = self.hotkey_input.text().strip()
        if new_hk and new_hk != self._hotkey_manager.current_key:
            if not self._hotkey_manager.change_hotkey(new_hk):
                MessageDialog.warning(self, "热键冲突", f"热键 {new_hk} 已被占用，请更换。")
                return
        set_config("auto_start", "1" if self.auto_start_cb.isChecked() else "0")
        set_auto_start(self.auto_start_cb.isChecked())
        set_config("default_enter", "1" if self.default_enter_cb.isChecked() else "0")
        save_ai_config(
            base_url=self.base_url_input.text().strip(),
            api_key=self.api_key_input.text().strip(),
            model=self.model_input.text().strip(),
        )
        self.accept()

    def _test_connection(self):
        ok = test_connection(
            base_url=self.base_url_input.text().strip(),
            api_key=self.api_key_input.text().strip(),
            model=self.model_input.text().strip(),
        )
        if ok:
            MessageDialog.information(self, "连接成功", "API 连接正常。")
        else:
            MessageDialog.warning(self, "连接失败", "无法连接到 API，请检查配置。")
