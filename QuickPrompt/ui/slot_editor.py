from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea)
from PySide6.QtCore import Qt, Signal, QEvent
import time
from core.template_manager import get_slots
from .theme import Color, Spacing, Font
from .icons import get as get_icon


class SlotEditorWidget(QWidget):
    slot_values_changed = Signal(dict)
    ai_fill_all_requested = Signal()
    paste_triggered = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._slots: list[dict] = []
        self._inputs: dict[str, QLineEdit] = {}
        self._template = None
        self._last_enter_time = 0
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.LG, Spacing.LG, Spacing.LG, Spacing.LG)
        layout.setSpacing(Spacing.MD)
        self.title_label = QLabel()
        self.title_label.setObjectName("title")
        layout.addWidget(self.title_label)
        self.abstract_label = QLabel()
        self.abstract_label.setObjectName("subtitle")
        self.abstract_label.setWordWrap(True)
        layout.addWidget(self.abstract_label)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setMinimumHeight(180)  # fixed 5-row slot area, preview takes rest
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.slot_container = QWidget()
        self.slot_container.setStyleSheet("background: transparent;")
        self.slot_layout = QVBoxLayout(self.slot_container)
        self.slot_layout.setContentsMargins(0, 0, 0, 0)
        self.slot_layout.setSpacing(Spacing.SM)
        self.slot_layout.addStretch()
        self.scroll_area.setWidget(self.slot_container)
        layout.addWidget(self.scroll_area, 1)

    def set_template(self, template: dict | None):
        self._template = template
        if template is None:
            self.title_label.setText("")
            self.abstract_label.setText("")
            self._clear_slots()
            return
        self.title_label.setText(template["main_title"])
        self.abstract_label.setText(template["abstract"] or "")
        self._load_slots(template["id"])

    def _clear_slots(self):
        while self.slot_layout.count() > 1:
            item = self.slot_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._inputs.clear()
        self._slots.clear()

    def _load_slots(self, template_id: int):
        self._clear_slots()
        self._slots = get_slots(template_id)
        if not self._slots:
            return
        for i, slot in enumerate(self._slots):
            row = self._create_slot_row(slot, i)
            self.slot_layout.insertWidget(self.slot_layout.count() - 1, row)

    def _create_slot_row(self, slot: dict, index: int) -> QWidget:
        row = QWidget()
        row.setStyleSheet("background: transparent;")
        hl = QHBoxLayout(row)
        hl.setContentsMargins(0, 0, 0, 0)
        hl.setSpacing(0)
        inp = QLineEdit()
        inp.setPlaceholderText(slot.get("default_value") or slot["slot_name"])
        inp.installEventFilter(self)
        inp.setProperty("slot_index", index)
        inp.textChanged.connect(lambda: self.slot_values_changed.emit(self.get_slot_values()))
        hl.addWidget(inp, 1)
        ai_btn = QPushButton()
        ai_btn.setIcon(get_icon("bot", 16, Color.MUTED))
        ai_btn.setFixedSize(28, 28)
        ai_btn.setFlat(True)
        ai_btn.setToolTip("AI 填充此槽")
        ai_btn.setVisible(False)  # v1: single-slot AI fill not yet implemented
        hl.addWidget(ai_btn)
        self._inputs[slot["slot_name"]] = inp
        return row

    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress and isinstance(obj, QLineEdit):
            if event.key() in (Qt.Key_Return, Qt.Key_Enter):
                now = time.time()
                dt = now - self._last_enter_time
                self._last_enter_time = now
                if dt < 0.3:
                    self.paste_triggered.emit()
                    return True
                idx = obj.property("slot_index")
                if idx is not None and idx < len(self._slots) - 1:
                    self._focus_slot(idx + 1)
                else:
                    self.paste_triggered.emit()
                return True
            elif event.key() == Qt.Key_Tab:
                idx = obj.property("slot_index")
                if idx is not None:
                    if event.modifiers() == Qt.ShiftModifier:
                        if idx > 0:
                            self._focus_slot(idx - 1)
                    elif idx < len(self._slots) - 1:
                        self._focus_slot(idx + 1)
                return True
        return super().eventFilter(obj, event)

    def _focus_slot(self, index: int):
        name = self._slots[index]["slot_name"]
        inp = self._inputs.get(name)
        if inp:
            inp.setFocus()
            inp.selectAll()

    def get_slot_values(self) -> dict[str, str]:
        return {name: inp.text() for name, inp in self._inputs.items()}

    def set_slot_value(self, slot_name: str, value: str):
        inp = self._inputs.get(slot_name)
        if inp:
            inp.setText(value)

    def set_slot_values(self, values: dict[str, str]):
        for name, value in values.items():
            self.set_slot_value(name, value)

    def get_slot_names(self) -> list[str]:
        """Return list of slot names for the current template."""
        return [s["slot_name"] for s in self._slots]

    def focus_first_slot(self):
        if self._slots:
            self._focus_slot(0)
