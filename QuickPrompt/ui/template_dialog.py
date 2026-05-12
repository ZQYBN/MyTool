from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from core.template_manager import get_template, create_template, update_template
from .theme import Color, Spacing, Font, Radius
from .icons import get as get_icon
from .message_dialog import MessageDialog


class TemplateDialog(QDialog):
    def __init__(self, parent=None, template_id: int | None = None):
        super().__init__(parent)
        self._template_id = template_id
        self._is_edit = template_id is not None
        self.setWindowTitle("编辑模板" if self._is_edit else "新增模板")
        self.setMinimumSize(520, 440)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QDialog {{ background-color: {Color.SURFACE}; border-radius: {Radius.LG}px; }}")
        self._build_ui()
        if self._is_edit:
            self._load_template()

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
        title_text = "编辑模板" if self._is_edit else "新增模板"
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
        body_layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)

        title = QLabel("编辑模板" if self._is_edit else "新增模板")
        title.setStyleSheet(f"font-size: {Font.SIZE_XL}px; font-weight: {Font.W_BOLD}; background: transparent;")
        body_layout.addWidget(title)
        body_layout.addWidget(QLabel("标题"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("模板标题")
        body_layout.addWidget(self.title_input)
        body_layout.addWidget(QLabel("摘要"))
        self.abstract_input = QLineEdit()
        self.abstract_input.setPlaceholderText("简短描述模板用途")
        body_layout.addWidget(self.abstract_input)
        body_layout.addWidget(QLabel("分类"))
        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("可选分类标签")
        body_layout.addWidget(self.category_input)
        body_layout.addWidget(QLabel("正文（用 {{插槽名}} 定义插槽）"))
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("输入提示词正文...\n\n使用 {{slotname}} 定义插槽，例如：\n您好{{对方名称}}，关于{{事项}}的进展...")
        self.content_edit.setMinimumHeight(140)
        body_layout.addWidget(self.content_edit)
        hint = QLabel("用 {{插槽名}} 定义插槽，保存时自动解析")
        hint.setStyleSheet(f"font-size: {Font.SIZE_SM}px; color: {Color.MUTED}; background: transparent;")
        body_layout.addWidget(hint)

        body_layout.addWidget(QLabel("AI 提示词（可选）"))
        self.ai_prompt_edit = QTextEdit()
        self.ai_prompt_edit.setPlaceholderText("补充 AI 填充时的风格、格式等要求...\n例如：请使用正式商务语气，日期格式为 YYYY-MM-DD")
        self.ai_prompt_edit.setMinimumHeight(60)
        self.ai_prompt_edit.setMaximumHeight(120)
        body_layout.addWidget(self.ai_prompt_edit)
        ai_hint = QLabel("用于 AI 智能填充时追加上下文，如风格要求、格式规范等")
        ai_hint.setStyleSheet(f"font-size: {Font.SIZE_SM}px; color: {Color.MUTED}; background: transparent;")
        body_layout.addWidget(ai_hint)

        btn_row = QHBoxLayout()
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
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)
        body_layout.addLayout(btn_row)

        layout.addWidget(body, 1)

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.reject()
            return
        super().keyPressEvent(event)

    def _load_template(self):
        t = get_template(self._template_id)
        if t:
            self.title_input.setText(t["main_title"])
            self.abstract_input.setText(t["abstract"])
            self.category_input.setText(t["category"])
            self.content_edit.setPlainText(t["content"])
            self.ai_prompt_edit.setPlainText(t.get("ai_prompt", ""))

    def _save(self):
        title = self.title_input.text().strip()
        content = self.content_edit.toPlainText().strip()
        if not title:
            MessageDialog.warning(self, "提示", "标题不能为空。")
            return
        if not content:
            MessageDialog.warning(self, "提示", "正文不能为空。")
            return
        abstract = self.abstract_input.text().strip()
        category = self.category_input.text().strip()
        ai_prompt = self.ai_prompt_edit.toPlainText().strip()
        if self._is_edit:
            update_template(self._template_id, title, content, abstract, category, ai_prompt)
        else:
            create_template(title, content, abstract, category, ai_prompt)
        self.accept()

    def get_template_id(self) -> int | None:
        return self._template_id
