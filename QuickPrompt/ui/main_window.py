from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter, QPushButton, QLabel, QCheckBox, QApplication)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeyEvent
from core.db import get_config, set_config
from core.paste_engine import paste, render_content
from .theme import Color, Spacing, Font, Radius, Window
from .icons import get as get_icon
from .template_list import TemplateListWidget
from .slot_editor import SlotEditorWidget
from .preview_panel import PreviewPanel
from .template_dialog import TemplateDialog
from .settings_dialog import SettingsDialog
from .ai_fill_dialog import AiFillDialog


class MainWindow(QMainWindow):
    def __init__(self, hotkey_manager):
        super().__init__()
        self._hotkey_manager = hotkey_manager
        self._template = None
        self._ready = False
        # Explicit background for frameless window on Windows
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QMainWindow {{ background-color: {Color.BG}; }}")
        self._build_ui()
        self._restore_geometry()
        self._setup_connections()

    def _build_ui(self):
        self.setWindowTitle("QuickPrompt")
        is_on_top = get_config("always_on_top") == "1"
        flags = Qt.FramelessWindowHint
        if is_on_top:
            flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setMinimumSize(Window.MIN_W, Window.MIN_H)
        # Enable native resize border on frameless window
        self._add_resize_border()
        central = QWidget()
        central.setObjectName("centralWidget")
        central.setStyleSheet(f"#centralWidget {{ background-color: {Color.BG}; }}")
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(self._build_titlebar())
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)
        splitter = QSplitter(Qt.Horizontal)
        self.template_list = TemplateListWidget()
        splitter.addWidget(self.template_list)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Empty state — shown when no template selected
        self.empty_state = QLabel("请选择条目")
        self.empty_state.setAlignment(Qt.AlignCenter)
        self.empty_state.setStyleSheet(
            f"font-size: {Font.SIZE_LG}px; color: {Color.MUTED}; "
            f"background-color: transparent; padding: 40px;"
        )
        right_layout.addWidget(self.empty_state, 1)

        # Editor + preview — hidden when no template
        self.editor_area = QWidget()
        ea_layout = QVBoxLayout(self.editor_area)
        ea_layout.setContentsMargins(0, 0, 0, 0)
        ea_layout.setSpacing(0)
        self.slot_editor = SlotEditorWidget()
        ea_layout.addWidget(self.slot_editor)
        self.preview_panel = PreviewPanel()
        ea_layout.addWidget(self.preview_panel, 1)
        self.editor_area.setVisible(False)
        right_layout.addWidget(self.editor_area, 1)

        splitter.addWidget(right_panel)
        splitter.setSizes([200, 300])
        body_layout.addWidget(splitter)
        main_layout.addWidget(body, 1)

        # Unified footer
        footer = QWidget()
        footer.setFixedHeight(38)
        footer.setStyleSheet(f"background-color: {Color.SURFACE};")
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(Spacing.MD, 0, Spacing.MD, 0)

        # Left: template actions + checkbox
        for icon_name, tooltip, slot in [
            ("plus", "新增", self._new_template),
            ("copy", "复制", self._duplicate_current_template),
            ("trash", "删除", self._delete_current_template),
        ]:
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name, 16, Color.MUTED))
            btn.setToolTip(tooltip)
            btn.setFixedSize(30, 30)
            btn.setFlat(True)
            btn.setStyleSheet(
                f"QPushButton {{ border: none; border-radius: {Radius.SM}px; background: transparent; }}"
                f"QPushButton:hover {{ background-color: {Color.HOVER}; }}"
            )
            btn.clicked.connect(slot)
            fl.addWidget(btn)

        self.default_enter_cb = QCheckBox("默认Enter")
        self.default_enter_cb.setChecked(get_config("default_enter", "1") == "1")
        self.default_enter_cb.toggled.connect(lambda v: set_config("default_enter", "1" if v else "0"))
        fl.addWidget(self.default_enter_cb)

        self.prompt_btn = QPushButton()
        self.prompt_btn.setIcon(get_icon("edit", 16, Color.MUTED))
        self.prompt_btn.setToolTip("编辑模板")
        self.prompt_btn.setFixedSize(30, 30)
        self.prompt_btn.setFlat(True)
        self.prompt_btn.setVisible(False)
        self.prompt_btn.setStyleSheet(
            f"QPushButton {{ border: none; border-radius: {Radius.SM}px; background: transparent; }}"
            f"QPushButton:hover {{ background-color: {Color.HOVER}; }}"
        )
        self.prompt_btn.clicked.connect(self._edit_prompt)
        fl.addWidget(self.prompt_btn)

        fl.addStretch()

        # Right: AI + paste
        self.ai_fill_btn = QPushButton("AI 填充")
        self.ai_fill_btn.setVisible(False)
        self.ai_fill_btn.setStyleSheet(
            f"QPushButton {{ background-color: {Color.SURFACE}; color: {Color.TEXT}; "
            f"border: 1px solid {Color.BORDER}; border-radius: {Radius.SM}px; padding: 5px 14px; }}"
            f"QPushButton:hover {{ background-color: {Color.HOVER}; }}"
        )
        self.ai_fill_btn.clicked.connect(self._ai_fill_all)
        fl.addWidget(self.ai_fill_btn)

        self.paste_btn = QPushButton("粘贴")
        self.paste_btn.setStyleSheet(
            f"QPushButton {{ background-color: {Color.TEXT}; color: {Color.BG}; "
            f"font-weight: {Font.W_BOLD}; border: none; border-radius: {Radius.SM}px; padding: 5px 14px; }}"
            f"QPushButton:hover {{ background-color: {Color.MUTED}; }}"
        )
        self.paste_btn.clicked.connect(self._do_paste)
        fl.addWidget(self.paste_btn)

        main_layout.addWidget(footer)

    def _build_titlebar(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(36)
        bar.setStyleSheet(
            f"background-color: {Color.SURFACE};"
        )
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(Spacing.MD, 0, Spacing.SM, 0)
        icon_label = QLabel()
        icon_label.setPixmap(get_icon("zap", 16, Color.ACCENT).pixmap(16, 16))
        layout.addWidget(icon_label)
        title = QLabel("QuickPrompt")
        title.setStyleSheet(
            f"font-size: {Font.SIZE}px; font-weight: {Font.W_BOLD}; color: {Color.TEXT}; background: transparent;"
        )
        layout.addWidget(title)
        layout.addStretch()
        _hover = f"QPushButton {{ border: none; border-radius: {Radius.SM}px; background: transparent; }} QPushButton:hover {{ background-color: {Color.HOVER}; }}"
        # Pin button
        pin_on = get_config("always_on_top") == "1"
        self.pin_btn = QPushButton()
        self.pin_btn.setIcon(get_icon("pin", 16, Color.ACCENT if pin_on else Color.MUTED))
        self.pin_btn.setToolTip("取消置顶" if pin_on else "置顶显示")
        self.pin_btn.setFixedSize(28, 28)
        self.pin_btn.setStyleSheet(_hover)
        self.pin_btn.clicked.connect(self._toggle_pin)
        layout.addWidget(self.pin_btn)
        # Settings
        settings_btn = QPushButton()
        settings_btn.setIcon(get_icon("settings", 16, Color.MUTED))
        settings_btn.setFixedSize(28, 28)
        settings_btn.setStyleSheet(_hover)
        settings_btn.clicked.connect(self._show_settings)
        layout.addWidget(settings_btn)
        # Minimize to tray
        min_btn = QPushButton()
        min_btn.setIcon(get_icon("minus", 16, Color.MUTED))
        min_btn.setToolTip("最小化到托盘")
        min_btn.setFixedSize(28, 28)
        min_btn.setStyleSheet(_hover)
        min_btn.clicked.connect(self.hide)
        layout.addWidget(min_btn)
        # Quit
        close_btn = QPushButton()
        close_btn.setIcon(get_icon("x", 16, Color.MUTED))
        close_btn.setToolTip("退出")
        close_btn.setFixedSize(28, 28)
        close_btn.setStyleSheet(_hover)
        close_btn.clicked.connect(lambda: QApplication.instance().quit())
        layout.addWidget(close_btn)
        # Dragging
        bar.mousePressEvent = lambda e: setattr(self, "_drag_pos", e.globalPosition().toPoint())

        def _on_bar_move(event):
            if hasattr(self, "_drag_pos"):
                delta = event.globalPosition().toPoint() - self._drag_pos
                self.move(self.pos() + delta)
                self._drag_pos = event.globalPosition().toPoint()

        bar.mouseMoveEvent = _on_bar_move
        return bar

    def _toggle_pin(self):
        on_top = bool(self.windowFlags() & Qt.WindowStaysOnTopHint)
        if on_top:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint)
            self.pin_btn.setIcon(get_icon("pin", 16, Color.MUTED))
            self.pin_btn.setToolTip("置顶显示")
            set_config("always_on_top", "0")
        else:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
            self.pin_btn.setIcon(get_icon("pin", 16, Color.ACCENT))
            self.pin_btn.setToolTip("取消置顶")
            set_config("always_on_top", "1")
        self.show()

    def _show_settings(self):
        dlg = SettingsDialog(self._hotkey_manager, self)
        dlg.exec_()

    def _setup_connections(self):
        self.template_list.template_selected.connect(self._on_template_selected)
        self.template_list.edit_requested.connect(self._edit_template)
        self.template_list.new_requested.connect(self._new_template)
        self.slot_editor.slot_values_changed.connect(self.preview_panel.update_values)
        self.slot_editor.ai_fill_all_requested.connect(self._ai_fill_all)
        self.slot_editor.paste_triggered.connect(self._do_paste)

    def _on_template_selected(self, template: dict | None):
        self._template = template
        if template:
            self.empty_state.setVisible(False)
            self.editor_area.setVisible(True)
            self.slot_editor.set_template(template)
            self.preview_panel.set_template(template["content"])
            self.ai_fill_btn.setVisible(True)
            self.prompt_btn.setVisible(True)
        else:
            self.empty_state.setVisible(True)
            self.editor_area.setVisible(False)
            self.ai_fill_btn.setVisible(False)
            self.prompt_btn.setVisible(False)

    def _edit_template(self, template_id: int):
        dlg = TemplateDialog(self, template_id=template_id)
        if dlg.exec_():
            self.template_list.refresh()

    def _new_template(self):
        dlg = TemplateDialog(self)
        if dlg.exec_():
            self.template_list.refresh()

    def _ai_fill_all(self):
        if not self._template:
            return
        slot_names = self.slot_editor.get_slot_names()
        dlg = AiFillDialog(
            self,
            template_title=self._template["main_title"],
            template_content=self._template["content"],
            slot_names=slot_names,
            ai_prompt=self._template.get("ai_prompt", ""),
        )
        dlg.fill_completed.connect(self.slot_editor.set_slot_values)
        dlg.exec_()

    def _edit_prompt(self):
        if not self._template:
            return
        dlg = TemplateDialog(self, template_id=self._template["id"])
        if dlg.exec_():
            self.template_list.refresh()

    def _do_paste(self):
        if not self._template:
            return
        values = self.slot_editor.get_slot_values()
        text = render_content(self._template["content"], values)
        self.hide()
        paste(text, template_id=self._template["id"])

    def _restore_geometry(self):
        w = int(get_config("window_width", str(Window.W)))
        h = int(get_config("window_height", str(Window.H)))
        screen = QApplication.primaryScreen().availableGeometry()
        x = (screen.width() - w) // 2
        y = int(screen.height() * 0.2)
        self.setGeometry(x, y, w, h)

    def keyPressEvent(self, event: QKeyEvent):
        key = event.key()
        mods = event.modifiers()

        # ── Global shortcuts (work anywhere in the window) ──
        if key == Qt.Key_Escape:
            self.hide()
            return
        elif key == Qt.Key_N and mods == Qt.ControlModifier:
            self._new_template()
            return
        elif key == Qt.Key_D and mods == Qt.ControlModifier:
            self._duplicate_current_template()
            return
        elif key == Qt.Key_Delete:
            self._delete_current_template()
            return
        elif key == Qt.Key_Q and mods == Qt.AltModifier:
            self._ai_fill_all()
            return
        elif key == Qt.Key_K and mods == Qt.ControlModifier:
            self.template_list.search_input.setFocus()
            self.template_list.search_input.selectAll()
            return
        elif key == Qt.Key_W and mods == Qt.AltModifier:
            # Let the global hotkey handle Alt+W — just pass through
            pass

        super().keyPressEvent(event)

    def _duplicate_current_template(self):
        t = self._template
        if t:
            from core.template_manager import duplicate_template
            duplicate_template(t["id"])
            self.template_list.refresh()

    def _delete_current_template(self):
        t = self._template
        if not t:
            return
        from core.template_manager import delete_template
        from .message_dialog import MessageDialog
        if MessageDialog.question(
            self, "确认删除",
            f"确定要删除模板「{t['main_title']}」吗？",
        ):
            delete_template(t["id"])
            self.template_list.refresh()

    def focusOutEvent(self, event):
        if not self._ready:
            super().focusOutEvent(event)
            return
        from PySide6.QtWidgets import QDialog
        for child in self.findChildren(QDialog):
            if child.isVisible():
                super().focusOutEvent(event)
                return
        QTimer.singleShot(150, lambda: self.hide() if self._ready and not self.isActiveWindow() else None)
        super().focusOutEvent(event)

    def mark_ready(self):
        """Called after the window is fully shown and has focus."""
        self._ready = True

    def _add_resize_border(self):
        """Enable native resize border on frameless window via Win32."""
        import ctypes
        GWL_STYLE = -16
        WS_THICKFRAME = 0x00040000
        try:
            hwnd = int(self.winId())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_STYLE)
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_STYLE, style | WS_THICKFRAME)
        except Exception:
            pass

    def closeEvent(self, event):
        set_config("window_width", str(self.width()))
        set_config("window_height", str(self.height()))
        event.accept()
