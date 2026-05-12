"""AI intent-based batch fill dialog (Alt+Q)."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QScrollArea, QWidget,
)
from PySide6.QtCore import Qt, Signal, QThread, QObject
from PySide6.QtGui import QKeyEvent
from core.ai_filler import fill_slots_by_intent, has_ai_config
from .theme import Color, Spacing, Font, Radius
from .icons import get as get_icon
from .message_dialog import MessageDialog


class _FillWorker(QObject):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, template_content: str, slot_names: list[str], intent: str, ai_prompt: str):
        super().__init__()
        self._template_content = template_content
        self._slot_names = slot_names
        self._intent = intent
        self._ai_prompt = ai_prompt

    def run(self):
        try:
            result = fill_slots_by_intent(self._template_content, self._slot_names, self._intent, self._ai_prompt)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class AiFillDialog(QDialog):
    fill_completed = Signal(dict)

    def __init__(self, parent, template_title: str, template_content: str, slot_names: list[str], ai_prompt: str = ""):
        super().__init__(parent)
        self._template_title = template_title
        self._template_content = template_content
        self._slot_names = slot_names
        self._ai_prompt = ai_prompt
        self._result: dict[str, str] = {}
        self._thread: QThread | None = None
        self._worker: _FillWorker | None = None
        self.setWindowTitle("AI 智能填充")
        self.setMinimumSize(440, 360)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QDialog {{ background-color: {Color.SURFACE}; border-radius: {Radius.LG}px; }}")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._build_header())
        body = QWidget()
        body.setStyleSheet("background: transparent;")
        body_layout = QVBoxLayout(body)
        body_layout.setSpacing(Spacing.MD)
        body_layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)
        context_parts = [f"模板：{self._template_title}", f"插槽：{'、'.join(self._slot_names)}"]
        if self._ai_prompt:
            summary = self._ai_prompt[:40] + "…" if len(self._ai_prompt) > 40 else self._ai_prompt
            context_parts.append(f"提示词：{summary}")
        context = QLabel("   |   ".join(context_parts))
        context.setStyleSheet(f"font-size: {Font.SIZE_SM}px; color: {Color.MUTED}; background: transparent;")
        context.setWordWrap(True)
        body_layout.addWidget(context)
        self.intent_input = QTextEdit()
        self.intent_input.setPlaceholderText("描述你本次想要的内容，用自然语言即可...")
        self.intent_input.setMinimumHeight(120)
        body_layout.addWidget(self.intent_input)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)
        btn_row.addStretch()
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setStyleSheet(
            f"QPushButton {{ border: none; border-radius: {Radius.SM}px; padding: 6px 14px; "
            f"background: transparent; color: {Color.TEXT}; }}"
            f"QPushButton:hover {{ background-color: {Color.HOVER}; }}"
        )
        self.cancel_btn.clicked.connect(self._on_cancel)
        btn_row.addWidget(self.cancel_btn)
        self.fill_btn = QPushButton("AI 填充")
        self.fill_btn.setIcon(get_icon("bot", 16, Color.BG))
        self.fill_btn.setStyleSheet(
            f"QPushButton {{ background-color: {Color.TEXT}; color: {Color.BG}; "
            f"font-weight: {Font.W_BOLD}; border: none; border-radius: {Radius.SM}px; padding: 6px 14px; }}"
            f"QPushButton:hover {{ background-color: {Color.MUTED}; }}"
        )
        self.fill_btn.clicked.connect(self._fill)
        btn_row.addWidget(self.fill_btn)
        body_layout.addLayout(btn_row)
        layout.addWidget(body, 1)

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
        icon_label.setPixmap(get_icon("bot", 16, Color.ACCENT).pixmap(16, 16))
        hl.addWidget(icon_label)
        title = QLabel("AI 智能填充")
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

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.reject()
            return
        if event.key() == Qt.Key_Q and event.modifiers() == Qt.AltModifier:
            self.reject()
            return
        super().keyPressEvent(event)

    def _fill(self):
        intent = self.intent_input.toPlainText().strip()
        if not intent:
            MessageDialog.warning(self, "提示", "请输入意图描述。")
            return
        if not has_ai_config():
            MessageDialog.warning(self, "提示", "请先在设置中配置 AI。")
            return
        self._set_loading(True)
        self._thread = QThread(self)
        self._worker = _FillWorker(self._template_content, self._slot_names, intent, self._ai_prompt)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_fill_done)
        self._worker.error.connect(self._on_fill_error)
        self._thread.finished.connect(self._thread.deleteLater)
        self._thread.start()

    def _on_fill_done(self, result: dict):
        self._cleanup_thread()
        self._result = result
        self._show_result(result)

    def _on_fill_error(self, msg: str):
        self._cleanup_thread()
        self._set_loading(False)
        MessageDialog.warning(self, "API 错误", f"AI 调用失败: {msg}")

    def _set_loading(self, loading: bool):
        self.intent_input.setEnabled(not loading)
        self.fill_btn.setText("AI 分析中…" if loading else "AI 填充")
        self.fill_btn.setEnabled(not loading)
        self.cancel_btn.setText("取消")

    def _cleanup_thread(self):
        if self._thread:
            self._thread.quit()
            self._thread.wait(2000)
            self._thread = None
            self._worker = None

    def _on_cancel(self):
        if self._thread and self._thread.isRunning():
            self._cleanup_thread()
            self._set_loading(False)
            return
        self.reject()

    def reject(self):
        self._cleanup_thread()
        super().reject()

    def _show_result(self, result: dict[str, str]):
        layout = self.layout()
        if layout.count() > 1:
            old_body = layout.takeAt(1)
            if old_body.widget():
                old_body.widget().hide()
                old_body.widget().setParent(None)
        body = QWidget()
        body.setStyleSheet("background: transparent;")
        body_layout = QVBoxLayout(body)
        body_layout.setSpacing(Spacing.MD)
        body_layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)
        sub_title = QLabel("AI 解析结果")
        sub_title.setStyleSheet(f"font-size: {Font.SIZE_LG}px; font-weight: {Font.W_BOLD}; color: {Color.TEXT}; background: transparent;")
        body_layout.addWidget(sub_title)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        cl = QVBoxLayout(container)
        cl.setSpacing(Spacing.SM)
        for name in self._slot_names:
            value = result.get(name, "")
            row = QHBoxLayout()
            label = QLabel(f"{name}")
            label.setFixedWidth(80)
            label.setStyleSheet(f"font-size:{Font.SIZE}px; color:{Color.MUTED}; background:transparent;")
            row.addWidget(label)
            if value:
                vl = QLabel(value)
                vl.setStyleSheet(f"font-size:{Font.SIZE}px; color:{Color.TEXT}; background:transparent;")
                row.addWidget(vl, 1)
                check = QLabel("v")
                check.setStyleSheet(f"font-size:{Font.SIZE}px; color:{Color.SUCCESS}; background:transparent;")
                row.addWidget(check)
            else:
                vl = QLabel("(留空)")
                vl.setStyleSheet(f"font-size:{Font.SIZE}px; color:{Color.MUTED}; background:transparent;")
                row.addWidget(vl, 1)
                dash = QLabel("-")
                dash.setStyleSheet(f"font-size:{Font.SIZE}px; color:{Color.MUTED}; background:transparent;")
                row.addWidget(dash)
            cl.addLayout(row)
        cl.addStretch()
        scroll.setWidget(container)
        body_layout.addWidget(scroll, 1)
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
        apply_btn = QPushButton("应用")
        apply_btn.setStyleSheet(
            f"QPushButton {{ background-color: {Color.TEXT}; color: {Color.BG}; "
            f"font-weight: {Font.W_BOLD}; border: none; border-radius: {Radius.SM}px; padding: 6px 14px; }}"
            f"QPushButton:hover {{ background-color: {Color.MUTED}; }}"
        )
        apply_btn.clicked.connect(self._apply)
        btn_row.addWidget(apply_btn)
        body_layout.addLayout(btn_row)
        layout.addWidget(body, 1)

    def _apply(self):
        self.fill_completed.emit(self._result)
        self.accept()
