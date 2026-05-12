"""QuickPrompt design tokens — monochrome, 5 gray layers."""
from PySide6.QtCore import Qt


class Color:
    BG = "#121212"        # 1 — page background
    SURFACE = "#1e1e1e"   # 2 — cards, inputs
    HOVER = "#2a2a2a"     # 3 — hover states
    BORDER = "#3a3a3a"    # 4 — borders, separators
    MUTED = "#666666"     # 5 — secondary text
    TEXT = "#f0f0f0"      # primary text
    ACCENT = "#ffffff"    # selected / active — white on black
    SUCCESS = "#4ade80"   # slot filled indicator
    WARNING = "#fbbf24"   # slot unfilled indicator
    DANGER = "#f87171"    # delete


class Spacing:
    SM = 6
    MD = 12
    LG = 18
    XL = 24


class Radius:
    SM = 4
    LG = 8


class Font:
    FAMILY = "Segoe UI"
    SIZE_SM = 11
    SIZE = 13
    SIZE_LG = 15
    SIZE_XL = 18
    W_NORMAL = 400
    W_MEDIUM = 500
    W_BOLD = 600


class Window:
    W = 500
    H = 800
    MIN_W = 400
    MIN_H = 640


class Hotkey:
    GLOBAL = "Ctrl+Shift+F9"
    AI_FILL = "Alt+Q"


STYLESHEET = f"""
    QWidget {{
        background-color: {Color.BG};
        color: {Color.TEXT};
        font-family: "{Font.FAMILY}";
        font-size: {Font.SIZE}px;
    }}

    QLineEdit {{
        background-color: {Color.SURFACE};
        border: 1px solid {Color.BORDER};
        border-radius: {Radius.SM}px;
        padding: 6px 10px;
        color: {Color.TEXT};
    }}
    QLineEdit:focus {{ border-color: {Color.MUTED}; }}
    QLineEdit::placeholder {{ color: {Color.MUTED}; }}

    QLabel {{
        background: transparent;
    }}

    QTextEdit, QPlainTextEdit {{
        background-color: {Color.SURFACE};
        border: 1px solid {Color.BORDER};
        border-radius: {Radius.SM}px;
        padding: 8px;
        color: {Color.TEXT};
    }}
    QTextEdit:focus, QPlainTextEdit:focus {{ border-color: {Color.MUTED}; }}

    QPushButton {{
        background-color: {Color.SURFACE};
        border: none;
        border-radius: {Radius.SM}px;
        padding: 6px 14px;
        color: {Color.TEXT};
    }}
    QPushButton:hover {{ background-color: {Color.HOVER}; }}
    QPushButton:pressed {{ background-color: {Color.BORDER}; }}

    QPushButton[accent="true"] {{
        background-color: {Color.TEXT};
        color: {Color.BG};
        font-weight: {Font.W_BOLD};
    }}
    QPushButton[accent="true"]:hover {{ background-color: {Color.MUTED}; }}

    QPushButton[danger="true"] {{
        background-color: transparent;
        color: {Color.DANGER};
    }}
    QPushButton[danger="true"]:hover {{
        background-color: {Color.DANGER};
        color: {Color.BG};
    }}

    QListWidget {{
        background-color: transparent;
        border: none;
        outline: none;
    }}
    QListWidget::item {{
        border-radius: {Radius.SM}px;
        padding: 8px 12px;
    }}
    QListWidget::item:hover {{ background-color: {Color.SURFACE}; }}
    QListWidget::item:selected {{ background-color: {Color.HOVER}; }}

    QScrollBar:vertical {{
        background: transparent;
        width: 6px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background-color: {Color.BORDER};
        border-radius: 3px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{ background-color: {Color.MUTED}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }}

    QCheckBox {{
        background: transparent;
        spacing: 8px;
        color: {Color.MUTED};
        font-size: {Font.SIZE_SM}px;
    }}
    QCheckBox::indicator {{
        width: 15px; height: 15px;
        border: 1px solid {Color.BORDER};
        border-radius: 3px;
        background-color: transparent;
    }}
    QCheckBox::indicator:checked {{
        background-color: {Color.TEXT};
        border-color: {Color.TEXT};
    }}

    QSplitter::handle {{
        background-color: {Color.BORDER};
        width: 1px;
    }}

    QMenu {{
        background-color: {Color.SURFACE};
        border: 1px solid {Color.BORDER};
        border-radius: {Radius.SM}px;
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 20px;
        border-radius: 3px;
    }}
    QMenu::item:selected {{ background-color: {Color.HOVER}; }}
    QMenu::separator {{
        height: 1px;
        background-color: {Color.BORDER};
        margin: 4px 8px;
    }}

    QToolTip {{
        background-color: {Color.SURFACE};
        color: {Color.TEXT};
        border: 1px solid {Color.BORDER};
        border-radius: {Radius.SM}px;
        padding: 4px 8px;
        font-size: {Font.SIZE_SM}px;
    }}
"""
