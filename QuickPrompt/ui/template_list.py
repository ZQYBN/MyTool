from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QLabel,
    QMenu,
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtWidgets import QAbstractItemView
from PySide6.QtGui import QFont
from core.template_manager import search_templates, delete_template, duplicate_template
from .theme import Color, Spacing, Font
from .icons import get as get_icon


class TemplateListWidget(QWidget):
    template_selected = Signal(object)  # object allows None; checked in _on_template_selected
    edit_requested = Signal(int)
    new_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._templates: list[dict] = []
        self._current_sort = "use_count"
        self._build_ui()
        self._debounce = QTimer()
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(150)
        self._debounce.timeout.connect(self._do_search)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.LG, Spacing.LG, Spacing.LG, Spacing.LG)
        layout.setSpacing(Spacing.SM)

        # Search row
        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索模板...  Ctrl+K")
        self.search_input.textChanged.connect(lambda: self._debounce.start())
        search_row.addWidget(self.search_input)
        layout.addLayout(search_row)

        # Sort row
        sort_row = QHBoxLayout()
        sort_row.setSpacing(Spacing.MD)
        self._sort_buttons: dict[str, QPushButton] = {}
        for key, label in [
            ("use_count", "热度 ↓"),
            ("recent", "最近"),
            ("pinyin", "拼音"),
        ]:
            btn = QPushButton(label)
            btn.setFlat(True)
            btn.setCheckable(True)
            btn.setChecked(key == self._current_sort)
            btn.setStyleSheet(
                f"QPushButton {{ font-size:{Font.SIZE_SM}px; color:{Color.MUTED}; padding:2px 8px; border:none; background:transparent; }}"
                f"QPushButton:checked {{ color:{Color.ACCENT}; font-weight:{Font.W_BOLD}; }}"
                f"QPushButton:hover {{ color:{Color.TEXT}; }}"
            )
            btn.clicked.connect(lambda checked, k=key: self._set_sort(k))
            self._sort_buttons[key] = btn
            sort_row.addWidget(btn)
        sort_row.addStretch()
        layout.addLayout(sort_row)

        # Template list
        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QAbstractItemView.SingleSelection)
        self.list_widget.currentItemChanged.connect(self._on_selection_changed)
        self.list_widget.itemDoubleClicked.connect(self._on_double_click)
        self.list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self._context_menu)
        layout.addWidget(self.list_widget, 1)


    def _set_sort(self, key: str):
        self._current_sort = key
        for k, btn in self._sort_buttons.items():
            btn.setChecked(k == key)
        self.refresh()

    def refresh(self):
        keyword = self.search_input.text().strip()
        self._templates = search_templates(keyword=keyword, sort=self._current_sort)
        self.list_widget.clear()
        for t in self._templates:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, t)
            item.setText(t["main_title"])
            self.list_widget.addItem(item)
        if self._templates:
            self.list_widget.setCurrentRow(0)

    def _do_search(self):
        self.refresh()

    def _on_selection_changed(self, current, previous):
        if current is None:
            self.template_selected.emit(None)
            return
        t = current.data(Qt.UserRole)
        if t:
            self.template_selected.emit(t)

    def _on_double_click(self, item):
        t = item.data(Qt.UserRole)
        if t:
            self.edit_requested.emit(t["id"])

    def _context_menu(self, pos):
        item = self.list_widget.itemAt(pos)
        if not item:
            return
        t = item.data(Qt.UserRole)
        menu = QMenu(self)
        edit_action = menu.addAction("编辑")
        copy_action = menu.addAction("复制")
        delete_action = menu.addAction("删除")
        action = menu.exec(self.list_widget.mapToGlobal(pos))
        if action == edit_action:
            self.edit_requested.emit(t["id"])
        elif action == copy_action:
            self._duplicate_current()
        elif action == delete_action:
            self._delete_current()

    def _duplicate_current(self):
        item = self.list_widget.currentItem()
        if item:
            t = item.data(Qt.UserRole)
            duplicate_template(t["id"])
            self.refresh()

    def _delete_current(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        t = item.data(Qt.UserRole)
        from .message_dialog import MessageDialog
        if MessageDialog.question(
            self,
            "确认删除",
            f"确定要删除模板「{t['main_title']}」吗？此操作不可撤销。",
        ):
            delete_template(t["id"])
            self.refresh()

    def current_template(self) -> dict | None:
        item = self.list_widget.currentItem()
        return item.data(Qt.UserRole) if item else None

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Delete:
            self._delete_current()
        elif event.key() == Qt.Key_N and event.modifiers() == Qt.ControlModifier:
            self.new_requested.emit()
        elif event.key() == Qt.Key_D and event.modifiers() == Qt.ControlModifier:
            self._duplicate_current()
        elif event.key() == Qt.Key_K and event.modifiers() == Qt.ControlModifier:
            self.search_input.setFocus()
        else:
            super().keyPressEvent(event)
