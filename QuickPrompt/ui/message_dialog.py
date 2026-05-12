"""Custom message dialog — replaces QMessageBox with frameless styled version."""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from .theme import Color, Spacing, Font, Radius
from .icons import get as get_icon


class MessageDialog(QDialog):
    """Frameless message dialog with icon, message text, and action buttons."""

    def __init__(self, parent=None, icon_name: str = "", title: str = "", message: str = "",
                 buttons: list[str] | None = None):
        super().__init__(parent)
        self._icon_name = icon_name
        self._title = title
        self._message = message
        self._buttons = buttons or ["确定"]
        self._result = False
        self.setWindowTitle(title)
        self.setMinimumWidth(360)
        self.setMaximumWidth(480)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QDialog {{ background-color: {Color.SURFACE}; border-radius: {Radius.LG}px; }}")
        self._build_ui()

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
        if self._icon_name:
            icon_color = Color.ACCENT
            if self._icon_name == "check":
                icon_color = Color.SUCCESS
            elif self._icon_name == "x":
                icon_color = Color.WARNING
            icon_label = QLabel()
            icon_label.setPixmap(get_icon(self._icon_name, 16, icon_color).pixmap(16, 16))
            hl.addWidget(icon_label)
        title_label = QLabel(self._title)
        title_label.setStyleSheet(f"font-size: {Font.SIZE}px; font-weight: {Font.W_BOLD}; color: {Color.TEXT}; background: transparent;")
        hl.addWidget(title_label)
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
        body_layout.setSpacing(Spacing.LG)
        body_layout.setContentsMargins(Spacing.XL, Spacing.LG, Spacing.XL, Spacing.LG)

        msg = QLabel(self._message)
        msg.setWordWrap(True)
        msg.setStyleSheet(f"font-size: {Font.SIZE}px; color: {Color.TEXT}; background: transparent; line-height: 1.5;")
        body_layout.addWidget(msg)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)
        btn_row.addStretch()
        for i, text in enumerate(self._buttons):
            btn = QPushButton(text)
            if i == len(self._buttons) - 1:
                # Last button is primary
                btn.setStyleSheet(
                    f"QPushButton {{ background-color: {Color.TEXT}; color: {Color.BG}; "
                    f"font-weight: {Font.W_BOLD}; border: none; border-radius: {Radius.SM}px; padding: 6px 14px; }}"
                    f"QPushButton:hover {{ background-color: {Color.MUTED}; }}"
                )
                btn.clicked.connect(self._on_primary)
            else:
                btn.setStyleSheet(
                    f"QPushButton {{ border: none; border-radius: {Radius.SM}px; padding: 6px 14px; "
                    f"background: transparent; color: {Color.TEXT}; }}"
                    f"QPushButton:hover {{ background-color: {Color.HOVER}; }}"
                )
                btn.clicked.connect(self.reject)
            btn_row.addWidget(btn)
        body_layout.addLayout(btn_row)

        layout.addWidget(body, 1)

    def _on_primary(self):
        self._result = True
        self.accept()

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.reject()
            return
        super().keyPressEvent(event)

    @staticmethod
    def information(parent, title: str, message: str) -> None:
        dlg = MessageDialog(parent, icon_name="check", title=title, message=message, buttons=["确定"])
        dlg.exec_()

    @staticmethod
    def warning(parent, title: str, message: str) -> None:
        dlg = MessageDialog(parent, icon_name="x", title=title, message=message, buttons=["确定"])
        dlg.exec_()

    @staticmethod
    def question(parent, title: str, message: str) -> bool:
        dlg = MessageDialog(parent, title=title, message=message, buttons=["否", "是"])
        dlg.exec_()
        return dlg._result
