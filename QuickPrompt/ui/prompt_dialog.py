"""Prompt editor dialog — quick edit per-template AI prompt from footer."""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from .theme import Color, Spacing, Font, Radius
from .icons import get as get_icon


class PromptDialog(QDialog):
    def __init__(self, parent=None, template_title: str = "", ai_prompt: str = ""):
        super().__init__(parent)
        self._template_title = template_title
        self._ai_prompt = ai_prompt
        self.setWindowTitle("编辑 AI 提示词")
        self.setMinimumSize(480, 340)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QDialog {{ background-color: {Color.SURFACE}; border-radius: {Radius.LG}px; }}")
        self._build_ui()
        self.prompt_edit.setPlainText(ai_prompt)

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
        icon_label.setPixmap(get_icon("edit", 16, Color.ACCENT).pixmap(16, 16))
        hl.addWidget(icon_label)
        title_text = f"编辑 AI 提示词 — {self._template_title}" if self._template_title else "编辑 AI 提示词"
        title = QLabel(title_text)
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
        body_layout.setSpacing(Spacing.MD)
        body_layout.setContentsMargins(Spacing.XL, Spacing.LG, Spacing.XL, Spacing.XL)

        hint = QLabel("补充 AI 填充时的风格、格式等要求，将在 AI 填充时自动追加到请求中")
        hint.setStyleSheet(f"font-size: {Font.SIZE_SM}px; color: {Color.MUTED}; background: transparent;")
        hint.setWordWrap(True)
        body_layout.addWidget(hint)

        self.prompt_edit = QTextEdit()
        self.prompt_edit.setPlaceholderText("例如：请使用正式商务语气，日期格式为 YYYY-MM-DD，回复需简洁不超过200字")
        self.prompt_edit.setMinimumHeight(160)
        body_layout.addWidget(self.prompt_edit, 1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(
            f"QPushButton {{ border: none; border-radius: {Radius.SM}px; padding: 6px 14px; "
            f"background: transparent; color: {Color.TEXT}; }}"
            f"QPushButton:hover {{ background-color: {Color.HOVER}; }}"
        )
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        save_btn = QPushButton("保存")
        save_btn.setStyleSheet(
            f"QPushButton {{ background-color: {Color.TEXT}; color: {Color.BG}; "
            f"font-weight: {Font.W_BOLD}; border: none; border-radius: {Radius.SM}px; padding: 6px 14px; }}"
            f"QPushButton:hover {{ background-color: {Color.MUTED}; }}"
        )
        save_btn.clicked.connect(self.accept)
        btn_row.addWidget(save_btn)
        body_layout.addLayout(btn_row)

        layout.addWidget(body, 1)

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.reject()
            return
        super().keyPressEvent(event)

    def get_prompt(self) -> str:
        return self.prompt_edit.toPlainText().strip()
