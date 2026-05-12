from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit
from PySide6.QtCore import QTimer
from core.template_manager import extract_slots
from core.paste_engine import render_content
from .theme import Color, Spacing, Font, Radius


class PreviewPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._template_content = ""
        self._slot_values: dict[str, str] = {}
        self._build_ui()
        self._debounce = QTimer()
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(100)
        self._debounce.timeout.connect(self.refresh)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.LG, 0, Spacing.LG, Spacing.LG)
        layout.setSpacing(Spacing.SM)
        header = QLabel("预览")
        header.setStyleSheet(
            f"font-size:{Font.SIZE_SM}px; font-weight:{Font.W_BOLD}; color:{Color.MUTED};"
        )
        layout.addWidget(header)
        self.preview_edit = QTextEdit()
        self.preview_edit.setReadOnly(True)
        self.preview_edit.setMinimumHeight(60)
        self.preview_edit.setStyleSheet(
            f"QTextEdit {{ background-color:{Color.SURFACE}; border:1px solid {Color.BORDER}; border-radius:{Radius.SM}px; padding:{Spacing.MD}px; font-size:{Font.SIZE}px; }}"
        )
        layout.addWidget(self.preview_edit)

    def set_template(self, content: str):
        self._template_content = content
        self._slot_values = {}
        self._debounce.start()

    def update_values(self, values: dict[str, str]):
        self._slot_values = values
        self._debounce.start()

    def refresh(self):
        if not self._template_content:
            self.preview_edit.setHtml("")
            return
        rendered = render_content(self._template_content, self._slot_values)
        html = self._build_html(rendered)
        self.preview_edit.setHtml(html)

    def _build_html(self, text: str) -> str:
        slots = extract_slots(self._template_content)
        # Start from original template with {{placeholders}} to avoid
        # duplicate-value collisions in rendered text
        result = self._template_content
        for slot in slots:
            value = self._slot_values.get(slot, "")
            placeholder = f"{{{{{slot}}}}}"
            if value:
                replacement = (
                    f'<span style="background-color:rgba(74,222,128,0.15); '
                    f'border-bottom:1px solid {Color.SUCCESS}; cursor:pointer;" '
                    f'title="{slot}: {value}">{value}</span>'
                )
            else:
                replacement = (
                    f'<span style="background-color:rgba(251,191,36,0.15); '
                    f'border-bottom:1px dashed {Color.WARNING}; cursor:pointer;" '
                    f'title="{slot}: 未填写，回车可跳过">{placeholder}</span>'
                )
            result = result.replace(placeholder, replacement)
        return (
            f'<p style="color:{Color.TEXT}; font-size:{Font.SIZE}px; '
            f'line-height:1.6; white-space:pre-wrap;">{result}</p>'
        )
