# QuickPrompt Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows desktop prompt template manager with SQLite storage, global hotkey activation, slot-based template filling, and AI-powered slot auto-fill.

**Architecture:** Bottom-up. Database layer first, then core business modules, then UI components (simple to complex), finally main entry point and integration. PySide6 for GUI, SQLite via sqlite3 stdlib, `requests` for API calls.

**Tech Stack:** Python 3.x, PySide6, sqlite3 (stdlib), requests, pypinyin, pystray (tray icon), keyboard (global hotkey)

---

## Task 1: Project Setup & Dependencies

**Files:**
- Create: `QuickPrompt/requirements.txt`
- Create: `QuickPrompt/core/__init__.py`
- Create: `QuickPrompt/ui/__init__.py`
- Create: `QuickPrompt/assets/icons/.gitkeep`

- [ ] **Step 1: Create directory structure**

```bash
cd E:\MyTool\QuickPrompt
mkdir -p core ui assets/icons data
```

- [ ] **Step 2: Write requirements.txt**

```python
PySide6>=6.6.0
requests>=2.31.0
pypinyin>=0.49.0
pystray>=0.19.0
keyboard>=0.13.5
pillow>=10.0.0
qtawesome>=1.2.0
```

- [ ] **Step 3: Create Python package init files**

```python
# core/__init__.py
# ui/__init__.py
```

Both files empty.

- [ ] **Step 4: Install dependencies**

```bash
cd E:\MyTool\QuickPrompt
pip install -r requirements.txt
```

Expected: all packages install successfully.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "chore: project setup with dependencies"
```

---

## Task 2: Design Tokens Module

**Files:**
- Create: `QuickPrompt/ui/theme.py`

- [ ] **Step 1: Write theme.py with all design tokens**

```python
"""QuickPrompt design tokens — single source of truth for visual styling."""

class Color:
    BG_PRIMARY = "#1E1E2E"
    BG_SECONDARY = "#252536"
    BG_TERTIARY = "#2D2D44"
    BG_ELEVATED = "#333350"
    BORDER_DEFAULT = "#3A3A55"
    BORDER_FOCUS = "#7C7CFF"
    TEXT_PRIMARY = "#E4E4F0"
    TEXT_SECONDARY = "#A0A0BB"
    TEXT_MUTED = "#6B6B88"
    ACCENT_PRIMARY = "#7C7CFF"
    ACCENT_HOVER = "#9696FF"
    ACCENT_PRESSED = "#6060DD"
    SUCCESS = "#4ADE80"
    SUCCESS_BG = "rgba(74, 222, 128, 0.12)"
    WARNING = "#FBBF24"
    WARNING_BG = "rgba(251, 191, 36, 0.12)"
    DANGER = "#F87171"
    DANGER_HOVER = "#FCA5A5"


class Spacing:
    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    XXL = 32


class Radius:
    SM = 4
    MD = 6
    LG = 10


class Font:
    FAMILY = "Segoe UI"
    SIZE_XS = 11
    SIZE_SM = 12
    SIZE_BASE = 13
    SIZE_LG = 15
    SIZE_XL = 18
    WEIGHT_NORMAL = 400
    WEIGHT_MEDIUM = 500
    WEIGHT_SEMIBOLD = 600
    WEIGHT_BOLD = 700


class Window:
    DEFAULT_WIDTH = 780
    DEFAULT_HEIGHT = 480
    MIN_WIDTH = 560
    MIN_HEIGHT = 360


class Hotkey:
    GLOBAL_TOGGLE = "Alt+Shift+Q"
    AI_FILL = "Alt+Q"


STYLESHEET = """
QWidget {
    background-color: #1E1E2E;
    color: #E4E4F0;
    font-family: "Segoe UI";
    font-size: 13px;
}

QLineEdit {
    background-color: #252536;
    border: 1px solid #3A3A55;
    border-radius: 4px;
    padding: 6px 10px;
    color: #E4E4F0;
    font-size: 13px;
}
QLineEdit:focus {
    border-color: #7C7CFF;
}

QTextEdit, QPlainTextEdit {
    background-color: #252536;
    border: 1px solid #3A3A55;
    border-radius: 4px;
    padding: 8px;
    color: #E4E4F0;
    font-size: 13px;
}
QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #7C7CFF;
}

QPushButton {
    background-color: #252536;
    border: 1px solid #3A3A55;
    border-radius: 4px;
    padding: 6px 14px;
    color: #E4E4F0;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #2D2D44;
    border-color: #7C7CFF;
}
QPushButton:pressed {
    background-color: #333350;
}
QPushButton[accent="true"] {
    background-color: #7C7CFF;
    color: #1E1E2E;
    border: none;
    font-weight: 600;
}
QPushButton[accent="true"]:hover {
    background-color: #9696FF;
}
QPushButton[danger="true"] {
    background-color: transparent;
    border: 1px solid #F87171;
    color: #F87171;
}
QPushButton[danger="true"]:hover {
    background-color: rgba(248, 113, 113, 0.1);
    color: #FCA5A5;
}

QListView, QListWidget {
    background-color: #1E1E2E;
    border: none;
    outline: none;
    color: #E4E4F0;
}
QListView::item, QListWidget::item {
    padding: 8px 12px;
    border-radius: 4px;
}
QListView::item:hover, QListWidget::item:hover {
    background-color: rgba(45, 45, 68, 0.5);
}
QListView::item:selected, QListWidget::item:selected {
    background-color: #2D2D44;
    border-left: 2px solid #7C7CFF;
}

QScrollBar:vertical {
    background-color: #1E1E2E;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background-color: #3A3A55;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background-color: #7C7CFF;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QCheckBox {
    color: #A0A0BB;
    font-size: 12px;
    spacing: 6px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #3A3A55;
    border-radius: 3px;
    background-color: #252536;
}
QCheckBox::indicator:checked {
    background-color: #7C7CFF;
    border-color: #7C7CFF;
}

QLabel#title {
    font-size: 15px;
    font-weight: 600;
    color: #E4E4F0;
}
QLabel#subtitle {
    font-size: 12px;
    color: #A0A0BB;
}
QLabel#muted {
    font-size: 11px;
    color: #6B6B88;
}

QSplitter::handle {
    background-color: #3A3A55;
    width: 1px;
}

QMenu {
    background-color: #333350;
    border: 1px solid #3A3A55;
    border-radius: 6px;
    padding: 4px;
    color: #E4E4F0;
}
QMenu::item {
    padding: 6px 24px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #2D2D44;
}

QToolTip {
    background-color: #333350;
    color: #E4E4F0;
    border: 1px solid #3A3A55;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}
"""
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/theme.py
git commit -m "feat: add design tokens and global stylesheet module"
```

---

## Task 3: Database Layer

**Files:**
- Create: `QuickPrompt/core/db.py`

- [ ] **Step 1: Write db.py with schema and connection management**

```python
"""SQLite database connection, schema creation, and migration."""
import sqlite3
import threading
from pathlib import Path

DB_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DB_DIR / "quickprompt.db"

_local = threading.local()

SCHEMA = """
CREATE TABLE IF NOT EXISTS templates (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    main_title  TEXT NOT NULL,
    abstract    TEXT DEFAULT '',
    content     TEXT NOT NULL,
    category    TEXT DEFAULT '',
    use_count   INTEGER DEFAULT 0,
    created_at  TEXT DEFAULT (datetime('now','localtime')),
    updated_at  TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS slots (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    template_id    INTEGER REFERENCES templates(id) ON DELETE CASCADE,
    slot_name      TEXT NOT NULL,
    default_value  TEXT DEFAULT '',
    ai_enabled     INTEGER DEFAULT 0,
    sort_order     INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS ai_config (
    id        INTEGER PRIMARY KEY AUTOINCREMENT DEFAULT 1,
    base_url  TEXT NOT NULL DEFAULT 'https://api.deepseek.com',
    api_key   TEXT NOT NULL DEFAULT '',
    model     TEXT NOT NULL DEFAULT 'deepseek-v4-flash'
);

CREATE TABLE IF NOT EXISTS app_config (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""

DEFAULT_CONFIG = {
    "window_width": "780",
    "window_height": "480",
    "always_on_top": "0",
    "default_enter": "1",
    "hotkey": "Alt+Shift+Q",
    "auto_start": "0",
}


def get_db() -> sqlite3.Connection:
    """Get a thread-local database connection with WAL mode."""
    conn = getattr(_local, "conn", None)
    if conn is None:
        DB_DIR.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        _local.conn = conn
    return conn


def init_db() -> None:
    """Create tables and seed default config on first run."""
    conn = get_db()
    conn.executescript(SCHEMA)
    conn.commit()
    _seed_default_config(conn)


def _seed_default_config(conn: sqlite3.Connection) -> None:
    for key, value in DEFAULT_CONFIG.items():
        conn.execute(
            "INSERT OR IGNORE INTO app_config (key, value) VALUES (?, ?)",
            (key, value),
        )
    conn.execute(
        "INSERT OR IGNORE INTO ai_config (id, base_url, api_key, model) "
        "VALUES (1, 'https://api.deepseek.com', '', 'deepseek-v4-flash')"
    )
    conn.commit()


def get_config(key: str, default: str = "") -> str:
    row = get_db().execute(
        "SELECT value FROM app_config WHERE key = ?", (key,)
    ).fetchone()
    return row["value"] if row else default


def set_config(key: str, value: str) -> None:
    conn = get_db()
    conn.execute(
        "INSERT OR REPLACE INTO app_config (key, value) VALUES (?, ?)",
        (key, value),
    )
    conn.commit()
```

- [ ] **Step 2: Verify database creation**

```bash
cd E:\MyTool\QuickPrompt
python -c "from core.db import init_db, get_db; init_db(); db = get_db(); print(list(db.execute('SELECT name FROM sqlite_master WHERE type=\"table\" ORDER BY name')))"
```

Expected output includes: `templates`, `slots`, `ai_config`, `app_config`.

- [ ] **Step 3: Verify default config seeded**

```bash
python -c "from core.db import init_db, get_config; init_db(); print(get_config('default_enter'), get_config('window_width'))"
```

Expected: `1 780`

- [ ] **Step 4: Commit**

```bash
git add QuickPrompt/core/db.py
git commit -m "feat: add SQLite database layer with schema and config seeding"
```

---

## Task 4: Template Manager

**Files:**
- Create: `QuickPrompt/core/template_manager.py`

- [ ] **Step 1: Write template_manager.py**

```python
"""Template CRUD, slot sync, and sorted queries."""
import re
from datetime import datetime

from .db import get_db

SLOT_RE = re.compile(r"\{\{(\w+)\}\}")


def extract_slots(content: str) -> list[str]:
    """Extract unique slot names from template content."""
    return list(dict.fromkeys(SLOT_RE.findall(content)))


def create_template(main_title: str, content: str, abstract: str = "",
                    category: str = "") -> int:
    conn = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        "INSERT INTO templates (main_title, abstract, content, category, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (main_title, abstract, content, category, now, now),
    )
    template_id = cur.lastrowid
    _sync_slots(conn, template_id, content)
    conn.commit()
    return template_id


def update_template(template_id: int, main_title: str, content: str,
                    abstract: str = "", category: str = "") -> None:
    conn = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE templates SET main_title=?, abstract=?, content=?, category=?, "
        "updated_at=? WHERE id=?",
        (main_title, abstract, content, category, now, template_id),
    )
    _sync_slots(conn, template_id, content)
    conn.commit()


def _sync_slots(conn, template_id: int, content: str) -> None:
    names = extract_slots(content)
    existing_rows = conn.execute(
        "SELECT slot_name FROM slots WHERE template_id = ?", (template_id,)
    ).fetchall()
    existing_names = {r["slot_name"] for r in existing_rows}
    for i, name in enumerate(names):
        if name not in existing_names:
            conn.execute(
                "INSERT INTO slots (template_id, slot_name, sort_order) VALUES (?, ?, ?)",
                (template_id, name, i),
            )


def delete_template(template_id: int) -> None:
    conn = get_db()
    conn.execute("DELETE FROM templates WHERE id = ?", (template_id,))
    conn.commit()


def duplicate_template(template_id: int) -> int:
    conn = get_db()
    row = conn.execute(
        "SELECT main_title, abstract, content, category FROM templates WHERE id = ?",
        (template_id,),
    ).fetchone()
    if not row:
        raise ValueError(f"Template {template_id} not found")
    new_id = create_template(
        main_title=row["main_title"] + " (副本)",
        abstract=row["abstract"],
        content=row["content"],
        category=row["category"],
    )
    return new_id


def get_template(template_id: int) -> dict | None:
    row = get_db().execute(
        "SELECT * FROM templates WHERE id = ?", (template_id,)
    ).fetchone()
    return dict(row) if row else None


def get_slots(template_id: int) -> list[dict]:
    rows = get_db().execute(
        "SELECT * FROM slots WHERE template_id = ? ORDER BY sort_order",
        (template_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def search_templates(keyword: str = "", sort: str = "use_count") -> list[dict]:
    conn = get_db()
    order = {"use_count": "use_count DESC", "recent": "updated_at DESC",
             "pinyin": "main_title"}[sort]
    if keyword:
        like = f"%{keyword}%"
        rows = conn.execute(
            f"SELECT * FROM templates WHERE main_title LIKE ? OR abstract LIKE ? "
            f"ORDER BY {order}",
            (like, like),
        ).fetchall()
    else:
        rows = conn.execute(
            f"SELECT * FROM templates ORDER BY {order}"
        ).fetchall()
    return [dict(r) for r in rows]


def increment_use_count(template_id: int) -> None:
    conn = get_db()
    conn.execute(
        "UPDATE templates SET use_count = use_count + 1, "
        "updated_at = datetime('now','localtime') WHERE id = ?",
        (template_id,),
    )
    conn.commit()


def get_all_slot_names(templates: list[dict]) -> list[str]:
    """Given a list of template dicts, collect all unique slot names.
    Used by the template list widget."""
    names = set()
    for t in templates:
        names.update(extract_slots(t["content"]))
    return sorted(names)
```

- [ ] **Step 2: Smoke test CRUD operations**

```bash
cd E:\MyTool\QuickPrompt
python -c "
from core.db import init_db
from core.template_manager import create_template, get_template, get_slots, search_templates, delete_template
init_db()
tid = create_template('Test', 'Hello {{name}}, {{action}} please', 'Test template')
t = get_template(tid)
slots = get_slots(tid)
print('Template:', t['main_title'])
print('Slots:', [s['slot_name'] for s in slots])
print('Search:', len(search_templates('Hello')), 'results')
delete_template(tid)
print('OK')
"
```

Expected: prints template info and "OK".

- [ ] **Step 3: Commit**

```bash
git add QuickPrompt/core/template_manager.py
git commit -m "feat: add template manager with CRUD and slot sync"
```

---

## Task 5: Paste Engine

**Files:**
- Create: `QuickPrompt/core/paste_engine.py`

- [ ] **Step 1: Write paste_engine.py**

```python
"""Clipboard + keystroke simulation for pasting."""
import time

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QClipboard
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt

from .db import get_config
from .template_manager import increment_use_count


def render_content(content: str, slot_values: dict[str, str]) -> str:
    """Replace all {{slotname}} placeholders with their values."""
    result = content
    for name, value in slot_values.items():
        result = result.replace(f"{{{{{name}}}}}", value)
    return result


def paste(text: str, template_id: int | None = None) -> None:
    """Write text to clipboard, wait 80ms, then simulate Ctrl+V (+ Enter if enabled)."""
    app = QApplication.instance()
    if app is None:
        raise RuntimeError("QApplication not initialized")

    clipboard = app.clipboard()
    clipboard.setText(text, QClipboard.Clipboard)
    clipboard.setText(text, QClipboard.Selection)  # for some Linux WMs

    time.sleep(0.08)

    QTest.keyClick(app.focusWidget() or app.activeWindow(), Qt.Key_V,
                   Qt.ControlModifier)

    if get_config("default_enter", "1") == "1":
        time.sleep(0.05)
        QTest.keyClick(app.focusWidget() or app.activeWindow(), Qt.Key_Enter)

    if template_id is not None:
        increment_use_count(template_id)
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/core/paste_engine.py
git commit -m "feat: add paste engine with clipboard and keystroke simulation"
```

---

## Task 6: AI Filler

**Files:**
- Create: `QuickPrompt/core/ai_filler.py`

- [ ] **Step 1: Write ai_filler.py**

```python
"""OpenAI-compatible API client for slot filling."""
import json
import re
import requests

from .db import get_db

SYSTEM_PROMPT = (
    "你是一个插槽填充助手。根据模板和用户意图返回 JSON。"
    "只填充与用户意图有明确语义关联的 slot。"
    '无关联的 slot 返回空字符串 ""。'
    "不要推测、不要编造。宁缺毋滥。"
    "Return ONLY valid JSON, no other text."
)

SYSTEM_PROMPT_SINGLE = (
    "You are a slot-filling assistant. Given a prompt template with slots, "
    "return values that match the template's context and tone. "
    "Return ONLY valid JSON, no other text."
)


def _get_client() -> tuple[str, str, str, str]:
    row = get_db().execute("SELECT * FROM ai_config WHERE id = 1").fetchone()
    if not row or not row["api_key"]:
        raise ValueError("AI 未配置：请先在设置中填写 API Key")
    return row["base_url"], row["api_key"], row["model"]


def _call_api(messages: list[dict]) -> dict:
    base_url, api_key, model = _get_client()
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": model,
        "messages": messages,
        "temperature": 0.3,
    }
    resp = requests.post(url, headers=headers, json=body, timeout=30)
    resp.raise_for_status()
    return resp.json()


def _parse_json(text: str) -> dict:
    """Extract and parse JSON from API response, handling markdown code blocks."""
    text = text.strip()
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        text = match.group(0)
    return json.loads(text)


def fill_slots_by_context(template_id: int, template_content: str,
                          slot_names: list[str],
                          already_filled: dict[str, str]) -> dict[str, str]:
    """Single-slot AI fill triggered by bot button next to each input."""
    user_msg = (
        f"Template: {template_content}\n"
        f"Slots to fill: {slot_names}\n"
        f"Already filled: {json.dumps(already_filled, ensure_ascii=False)}\n\n"
        f"Return: {{\"slot_name\": \"filled value\", ...}}"
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT_SINGLE},
        {"role": "user", "content": user_msg},
    ]
    data = _call_api(messages)
    content = data["choices"][0]["message"]["content"]
    return _parse_json(content)


def fill_slots_by_intent(template_content: str, slot_names: list[str],
                         user_intent: str) -> dict[str, str]:
    """Alt+Q batch AI fill by describing intent in natural language."""
    user_msg = (
        f"模板: {template_content}\n"
        f"插槽: {slot_names}\n"
        f"用户意图: {user_intent}"
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ]
    data = _call_api(messages)
    content = data["choices"][0]["message"]["content"]
    return _parse_json(content)


def test_connection(base_url: str, api_key: str, model: str) -> bool:
    """Test API connectivity. Returns True if valid."""
    url = f"{base_url.rstrip('/')}/chat/completions"
    try:
        resp = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": "hi"}],
                "max_tokens": 5,
            },
            timeout=10,
        )
        resp.raise_for_status()
        return True
    except Exception:
        return False


def save_ai_config(base_url: str, api_key: str, model: str) -> None:
    conn = get_db()
    conn.execute(
        "UPDATE ai_config SET base_url=?, api_key=?, model=? WHERE id=1",
        (base_url, api_key, model),
    )
    conn.commit()


def get_ai_config() -> dict:
    row = get_db().execute("SELECT * FROM ai_config WHERE id=1").fetchone()
    return dict(row) if row else {"base_url": "", "api_key": "", "model": ""}


def has_ai_config() -> bool:
    cfg = get_ai_config()
    return bool(cfg["api_key"])
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/core/ai_filler.py
git commit -m "feat: add AI filler with OpenAI API client and intent-based filling"
```

---

## Task 7: Hotkey Manager

**Files:**
- Create: `QuickPrompt/core/hotkey_manager.py`

- [ ] **Step 1: Write hotkey_manager.py**

```python
"""Global hotkey registration using the keyboard library."""
import threading

import keyboard

from .db import get_config, set_config

DEFAULT_HOTKEY = "Alt+Shift+Q"


class HotkeyManager:
    """Manages a single global hotkey. Detects conflicts on registration."""

    def __init__(self) -> None:
        self._callback = None
        self._current_key = get_config("hotkey", DEFAULT_HOTKEY)
        self._registered = False

    def set_callback(self, callback) -> None:
        self._callback = callback

    def register(self) -> bool:
        """Register the current hotkey. Returns False on conflict."""
        if self._registered:
            self.unregister()
        try:
            keyboard.add_hotkey(self._current_key, self._on_trigger,
                               suppress=False)
            self._registered = True
            return True
        except Exception:
            self._registered = False
            return False

    def _on_trigger(self) -> None:
        if self._callback:
            self._callback()

    def unregister(self) -> None:
        if self._registered:
            try:
                keyboard.remove_hotkey(self._current_key)
            except Exception:
                pass
            self._registered = False

    def change_hotkey(self, new_key: str) -> bool:
        """Change to a new hotkey, register it, persist. Returns success."""
        was_registered = self._registered
        old_key = self._current_key
        if was_registered:
            try:
                keyboard.remove_hotkey(old_key)
            except Exception:
                pass
        self._current_key = new_key
        self._registered = False
        success = self.register()
        if success:
            set_config("hotkey", new_key)
        else:
            self._current_key = old_key
            if was_registered:
                self.register()
        return success

    @property
    def current_key(self) -> str:
        return self._current_key
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/core/hotkey_manager.py
git commit -m "feat: add global hotkey manager with conflict detection"
```

---

## Task 8: Icons Module

**Files:**
- Create: `QuickPrompt/ui/icons.py`

- [ ] **Step 1: Write icons.py using qtawesome**

```python
"""Icon provider using qtawesome (Font Awesome Free, SIL OFL license)."""
import qtawesome as qta

# Map our icon names to Font Awesome names
_MAP = {
    "zap": "fa5s.bolt",
    "search": "fa5s.search",
    "pin": "fa5s.thumbtack",
    "bot": "fa5s.robot",
    "settings": "fa5s.cog",
    "plus": "fa5s.plus",
    "copy": "fa5s.copy",
    "trash-2": "fa5s.trash-alt",
    "clipboard-paste": "fa5s.paste",
    "x": "fa5s.times",
    "minus": "fa5s.minus",
    "check": "fa5s.check",
    "edit": "fa5s.edit",
}


def get(name: str, size: int = 16, color: str = "#E4E4F0"):
    """Get a QIcon for the given logical icon name."""
    fa_name = _MAP.get(name, "fa5s.circle")
    return qta.icon(fa_name, color=color)


def pixmap(name: str, size: int = 16, color: str = "#E4E4F0"):
    """Get a QPixmap for the given logical icon name."""
    icon = get(name, size, color)
    return icon.pixmap(size, size)
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/icons.py
git commit -m "feat: add icon provider using qtawesome"
```

---

## Task 9: Settings Dialog

**Files:**
- Create: `QuickPrompt/ui/settings_dialog.py`

- [ ] **Step 1: Write settings_dialog.py**

```python
"""Settings dialog: hotkey, auto-start, default-enter, AI config."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QFrame, QMessageBox,
)
from PySide6.QtCore import Qt

from core.db import get_config, set_config
from core.ai_filler import save_ai_config, get_ai_config, test_connection
from core.hotkey_manager import HotkeyManager
from .theme import Color, Spacing, Font


class SettingsDialog(QDialog):
    def __init__(self, hotkey_manager: HotkeyManager, parent=None):
        super().__init__(parent)
        self._hotkey_manager = hotkey_manager
        self.setWindowTitle("设置")
        self.setFixedSize(420, 420)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {Color.BG_ELEVATED};
                border-radius: 10px;
            }}
        """)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        self._build_ui()
        self._load_values()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(Spacing.LG)
        layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)

        # Header
        title = QLabel("设置")
        title.setStyleSheet(f"font-size: {Font.SIZE_XL}px; font-weight: {Font.WEIGHT_SEMIBOLD};")
        layout.addWidget(title)

        # Hotkey
        hk_label = QLabel("全局快捷键")
        hk_label.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; color: {Color.TEXT_SECONDARY};")
        layout.addWidget(hk_label)
        hk_row = QHBoxLayout()
        self.hotkey_input = QLineEdit()
        self.hotkey_input.setPlaceholderText("例如 Alt+Shift+Q")
        hk_row.addWidget(self.hotkey_input)
        layout.addLayout(hk_row)

        # Checkboxes
        self.auto_start_cb = QCheckBox("开机自启动")
        layout.addWidget(self.auto_start_cb)
        self.default_enter_cb = QCheckBox("粘贴后自动回车")
        layout.addWidget(self.default_enter_cb)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background-color: {Color.BORDER_DEFAULT};")
        layout.addWidget(sep)

        # AI Config
        ai_title = QLabel("AI 配置")
        ai_title.setStyleSheet(f"font-size: {Font.SIZE_LG}px; font-weight: {Font.WEIGHT_SEMIBOLD};")
        layout.addWidget(ai_title)

        self.base_url_input = QLineEdit()
        self.base_url_input.setPlaceholderText("https://api.deepseek.com")
        layout.addWidget(self.base_url_input)

        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("deepseek-v4-flash")
        layout.addWidget(self.model_input)

        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setPlaceholderText("API Key")
        layout.addWidget(self.api_key_input)

        test_btn = QPushButton("测试连接")
        test_btn.setObjectName("test-btn")
        test_btn.clicked.connect(self._test_connection)
        layout.addWidget(test_btn)

        # Bottom buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        save_btn = QPushButton("保存")
        save_btn.setProperty("accent", True)
        save_btn.setStyleSheet("")
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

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
                QMessageBox.warning(self, "热键冲突", f"热键 {new_hk} 已被占用，请更换。")
                return
        set_config("auto_start", "1" if self.auto_start_cb.isChecked() else "0")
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
            QMessageBox.information(self, "连接成功", "API 连接正常。")
        else:
            QMessageBox.warning(self, "连接失败", "无法连接到 API，请检查配置。")
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/settings_dialog.py
git commit -m "feat: add settings dialog with hotkey, AI config, and connection test"
```

---

## Task 10: Template Dialog (Add/Edit)

**Files:**
- Create: `QuickPrompt/ui/template_dialog.py`

- [ ] **Step 1: Write template_dialog.py**

```python
"""Add/Edit template dialog with large content editor."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QMessageBox,
)
from PySide6.QtCore import Qt

from core.template_manager import (
    get_template, create_template, update_template, extract_slots,
)
from .theme import Color, Spacing, Font


class TemplateDialog(QDialog):
    def __init__(self, parent=None, template_id: int | None = None):
        super().__init__(parent)
        self._template_id = template_id
        self._is_edit = template_id is not None
        self.setWindowTitle("编辑模板" if self._is_edit else "新增模板")
        self.setMinimumSize(520, 440)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {Color.BG_ELEVATED};
                border-radius: 10px;
            }}
        """)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        self._build_ui()
        if self._is_edit:
            self._load_template()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(Spacing.MD)
        layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)

        # Title
        title = QLabel("编辑模板" if self._is_edit else "新增模板")
        title.setStyleSheet(f"font-size: {Font.SIZE_XL}px; font-weight: {Font.WEIGHT_SEMIBOLD};")
        layout.addWidget(title)

        # Main title
        layout.addWidget(QLabel("标题"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("模板标题")
        layout.addWidget(self.title_input)

        # Abstract
        layout.addWidget(QLabel("摘要"))
        self.abstract_input = QLineEdit()
        self.abstract_input.setPlaceholderText("简短描述模板用途")
        layout.addWidget(self.abstract_input)

        # Category
        layout.addWidget(QLabel("分类"))
        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("可选分类标签")
        layout.addWidget(self.category_input)

        # Content
        layout.addWidget(QLabel("正文（用 {{插槽名}} 定义插槽）"))
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText(
            "输入提示词正文...\n\n使用 {{slotname}} 定义插槽，例如：\n您好{{对方名称}}，关于{{事项}}的进展..."
        )
        self.content_edit.setMinimumHeight(180)
        layout.addWidget(self.content_edit)

        # Hint
        hint = QLabel("用 {{插槽名}} 定义插槽，保存时自动解析")
        hint.setStyleSheet(f"font-size: {Font.SIZE_XS}px; color: {Color.TEXT_MUTED};")
        layout.addWidget(hint)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        save_btn = QPushButton("保存")
        save_btn.setProperty("accent", True)
        save_btn.setStyleSheet("")
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def _load_template(self):
        t = get_template(self._template_id)
        if t:
            self.title_input.setText(t["main_title"])
            self.abstract_input.setText(t["abstract"])
            self.category_input.setText(t["category"])
            self.content_edit.setPlainText(t["content"])

    def _save(self):
        title = self.title_input.text().strip()
        content = self.content_edit.toPlainText().strip()
        if not title:
            QMessageBox.warning(self, "提示", "标题不能为空。")
            return
        if not content:
            QMessageBox.warning(self, "提示", "正文不能为空。")
            return
        abstract = self.abstract_input.text().strip()
        category = self.category_input.text().strip()
        if self._is_edit:
            update_template(self._template_id, title, content, abstract, category)
        else:
            create_template(title, content, abstract, category)
        self.accept()

    def get_template_id(self) -> int | None:
        return self._template_id
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/template_dialog.py
git commit -m "feat: add template dialog for creating and editing templates"
```

---

## Task 11: Template List (Left Panel)

**Files:**
- Create: `QuickPrompt/ui/template_list.py`

- [ ] **Step 1: Write template_list.py**

```python
"""Template list widget: search, sort, select, keyboard navigation."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget,
    QListWidgetItem, QPushButton, QLabel, QMenu,
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QAction, QFont

from core.template_manager import search_templates, delete_template
from .theme import Color, Spacing, Font
from .icons import get as get_icon


class TemplateListWidget(QWidget):
    template_selected = Signal(dict)
    edit_requested = Signal(int)
    paste_triggered = Signal(dict)
    new_requested = Signal()
    delete_requested = Signal(int)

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

        # Search bar
        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索模板...  Ctrl+K")
        self.search_input.textChanged.connect(lambda: self._debounce.start())
        search_row.addWidget(self.search_input)
        layout.addLayout(search_row)

        # Sort row
        sort_row = QHBoxLayout()
        sort_row.setSpacing(Spacing.MD)
        for key, label in [("use_count", "热度 ↓"), ("recent", "最近"), ("pinyin", "拼音")]:
            btn = QPushButton(label)
            btn.setFlat(True)
            btn.setCheckable(True)
            btn.setChecked(key == self._current_sort)
            btn.setStyleSheet(f"""
                QPushButton {{
                    font-size: {Font.SIZE_SM}px;
                    color: {Color.TEXT_SECONDARY};
                    padding: 2px 8px;
                    border: none;
                    background: transparent;
                }}
                QPushButton:checked {{
                    color: {Color.ACCENT_PRIMARY};
                    font-weight: {Font.WEIGHT_SEMIBOLD};
                }}
                QPushButton:hover {{
                    color: {Color.TEXT_PRIMARY};
                }}
            """)
            btn.clicked.connect(lambda checked, k=key: self._set_sort(k))
            sort_row.addWidget(btn)
        sort_row.addStretch()
        layout.addLayout(sort_row)

        # Template list
        self.list_widget = QListWidget()
        self.list_widget.setAlternatingRowColors(False)
        self.list_widget.setSelectionMode(self.list_widget.SingleSelection)
        self.list_widget.currentItemChanged.connect(self._on_selection_changed)
        self.list_widget.itemDoubleClicked.connect(self._on_double_click)
        self.list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self._context_menu)
        layout.addWidget(self.list_widget, 1)

        # Bottom buttons
        btn_row = QHBoxLayout()
        for icon_name, tooltip, slot in [
            ("plus", "新增模板", self.new_requested),
            ("copy", "复制选中模板", self._duplicate_current),
            ("trash-2", "删除选中模板", self._delete_current),
        ]:
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name, size=16, color=Color.TEXT_SECONDARY))
            btn.setToolTip(tooltip)
            btn.setFixedSize(32, 32)
            btn.setFlat(True)
            btn.clicked.connect(slot)
            btn_row.addWidget(btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

    def _set_sort(self, key: str):
        self._current_sort = key
        for i, btn in enumerate(self.findChildren(QPushButton)):
            if i < 3:
                btn.setChecked(False)
        self.refresh()

    def refresh(self):
        keyword = self.search_input.text().strip()
        self._templates = search_templates(keyword=keyword, sort=self._current_sort)
        self.list_widget.clear()
        for t in self._templates:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, t)
            title_font = QFont(Font.FAMILY, Font.SIZE_BASE, Font.WEIGHT_MEDIUM)
            item.setFont(title_font)
            item.setText(f"{t['main_title']}")
            # Store use_count for display via data role
            self.list_widget.addItem(item)
        if self._templates:
            self.list_widget.setCurrentRow(0)

    def _do_search(self):
        self.refresh()

    def _on_selection_changed(self, current, previous):
        if current is None:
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
            from core.template_manager import duplicate_template
            duplicate_template(t["id"])
            self.refresh()

    def _delete_current(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        t = item.data(Qt.UserRole)
        from PySide6.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除模板「{t['main_title']}」吗？此操作不可撤销。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            delete_template(t["id"])
            self.refresh()

    def current_template(self) -> dict | None:
        item = self.list_widget.currentItem()
        if item:
            return item.data(Qt.UserRole)
        return None

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Delete:
            self._delete_current()
        elif event.key() == Qt.Key_Escape:
            self.window().hide()
        elif event.key() == Qt.Key_N and event.modifiers() == Qt.ControlModifier:
            self.new_requested.emit()
        elif event.key() == Qt.Key_D and event.modifiers() == Qt.ControlModifier:
            self._duplicate_current()
        elif event.key() == Qt.Key_K and event.modifiers() == Qt.ControlModifier:
            self.search_input.setFocus()
        else:
            super().keyPressEvent(event)
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/template_list.py
git commit -m "feat: add template list with search, sort, and keyboard nav"
```

---

## Task 12: Slot Editor (Right Panel, Slot Inputs)

**Files:**
- Create: `QuickPrompt/ui/slot_editor.py`

- [ ] **Step 1: Write slot_editor.py**

```python
"""Slot editor panel: dynamic input fields for each template slot."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea,
)
from PySide6.QtCore import Qt, Signal

from core.template_manager import get_slots
from .theme import Color, Spacing, Font
from .icons import get as get_icon


class SlotEditorWidget(QWidget):
    slot_values_changed = Signal(dict)
    ai_fill_requested = Signal(str)  # slot_name for single fill
    ai_fill_all_requested = Signal()
    paste_triggered = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._slots: list[dict] = []
        self._inputs: dict[str, QLineEdit] = {}
        self._template = None
        self._last_enter_time = 0
        self._current_slot_index = -1
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.LG, Spacing.LG, Spacing.LG, Spacing.LG)
        layout.setSpacing(Spacing.MD)

        # Template info header
        self.title_label = QLabel()
        self.title_label.setObjectName("title")
        layout.addWidget(self.title_label)

        self.abstract_label = QLabel()
        self.abstract_label.setObjectName("subtitle")
        self.abstract_label.setWordWrap(True)
        layout.addWidget(self.abstract_label)

        # Scrollable slot inputs
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet(f"QScrollArea {{ border: none; background: transparent; }}")
        self.slot_container = QWidget()
        self.slot_container.setStyleSheet("background: transparent;")
        self.slot_layout = QVBoxLayout(self.slot_container)
        self.slot_layout.setContentsMargins(0, 0, 0, 0)
        self.slot_layout.setSpacing(Spacing.SM)
        self.slot_layout.addStretch()
        self.scroll_area.setWidget(self.slot_container)
        layout.addWidget(self.scroll_area, 1)

        # AI + Settings row
        action_row = QHBoxLayout()
        ai_all_btn = QPushButton("AI 批量填充  Alt+Q")
        ai_all_btn.setIcon(get_icon("bot", 16, Color.ACCENT_PRIMARY))
        ai_all_btn.clicked.connect(lambda: self.ai_fill_all_requested.emit())
        ai_all_btn.setFlat(True)
        action_row.addWidget(ai_all_btn)
        action_row.addStretch()
        self.paste_btn = QPushButton("粘贴")
        self.paste_btn.setProperty("accent", True)
        self.paste_btn.setStyleSheet("")
        self.paste_btn.clicked.connect(self.paste_triggered.emit)
        action_row.addWidget(self.paste_btn)
        layout.addLayout(action_row)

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
        h_layout = QHBoxLayout(row)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(Spacing.XS)

        label = QLabel(slot["slot_name"])
        label.setFixedWidth(80)
        label.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; color: {Color.TEXT_SECONDARY}; background: transparent;")
        h_layout.addWidget(label)

        input_field = QLineEdit()
        input_field.setPlaceholderText(slot["default_value"] or slot["slot_name"])
        input_field.installEventFilter(self)
        input_field.setProperty("slot_index", index)
        input_field.setProperty("slot_name", slot["slot_name"])
        input_field.textChanged.connect(lambda text, idx=index, sn=slot["slot_name"]: self._on_value_changed())
        h_layout.addWidget(input_field, 1)

        ai_btn = QPushButton()
        ai_btn.setIcon(get_icon("bot", 16, Color.TEXT_MUTED))
        ai_btn.setFixedSize(28, 28)
        ai_btn.setFlat(True)
        ai_btn.setToolTip("AI 填充此槽")
        ai_btn.clicked.connect(lambda checked=False, sn=slot["slot_name"]: self.ai_fill_requested.emit(sn))
        h_layout.addWidget(ai_btn)

        self._inputs[slot["slot_name"]] = input_field
        return row

    def _on_value_changed(self):
        self.slot_values_changed.emit(self.get_slot_values())

    def eventFilter(self, obj, event):
        from PySide6.QtCore import QEvent
        import time
        if event.type() == QEvent.KeyPress and isinstance(obj, QLineEdit):
            if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
                now = time.time()
                dt = now - self._last_enter_time
                self._last_enter_time = now
                if dt < 0.3:
                    # Double Enter -> direct paste
                    self.paste_triggered.emit()
                    return True
                # Single Enter -> advance to next slot or paste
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
                    else:
                        if idx < len(self._slots) - 1:
                            self._focus_slot(idx + 1)
                        else:
                            self.paste_triggered.emit()
                return True
        return super().eventFilter(obj, event)

    def _focus_slot(self, index: int):
        slot_name = self._slots[index]["slot_name"]
        inp = self._inputs.get(slot_name)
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

    def focus_first_slot(self):
        if self._slots:
            self._focus_slot(0)
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/slot_editor.py
git commit -m "feat: add slot editor with Enter state machine and AI trigger"
```

---

## Task 13: Preview Panel

**Files:**
- Create: `QuickPrompt/ui/preview_panel.py`

- [ ] **Step 1: Write preview_panel.py**

```python
"""Preview panel with slot value highlighting."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QFrame
from PySide6.QtCore import Qt, QTimer

from core.template_manager import extract_slots
from core.paste_engine import render_content
from .theme import Color, Spacing, Font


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
        header.setStyleSheet(f"""
            font-size: {Font.SIZE_SM}px;
            font-weight: {Font.WEIGHT_SEMIBOLD};
            color: {Color.TEXT_MUTED};
            text-transform: uppercase;
        """)
        layout.addWidget(header)

        self.preview_edit = QTextEdit()
        self.preview_edit.setReadOnly(True)
        self.preview_edit.setMinimumHeight(80)
        self.preview_edit.setMaximumHeight(160)
        self.preview_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Color.BG_SECONDARY};
                border: 1px solid {Color.BORDER_DEFAULT};
                border-radius: {Radius.MD}px;
                padding: {Spacing.MD}px;
                font-size: {Font.SIZE_BASE}px;
                line-height: 1.5;
            }}
        """)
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
        """Wrap rendered text with highlighted slots using HTML."""
        slots = extract_slots(self._template_content)
        result = text
        for slot in slots:
            value = self._slot_values.get(slot, "")
            if value:
                # Filled slot: green highlight
                replacement = (
                    f'<span style="background-color: rgba(74,222,128,0.15); '
                    f'border-bottom: 1px solid {Color.SUCCESS}; cursor: pointer;" '
                    f'title="{slot}: {value}">{value}</span>'
                )
            else:
                # Unfilled slot: yellow highlight
                placeholder = f"{{{{{slot}}}}}"
                replacement = (
                    f'<span style="background-color: rgba(251,191,36,0.15); '
                    f'border-bottom: 1px dashed {Color.WARNING}; cursor: pointer;" '
                    f'title="{slot}: 未填写，回车可跳过">{placeholder}</span>'
                )
            result = result.replace(
                value if value else f"{{{{{slot}}}}}",
                replacement,
            )
        return (
            f'<p style="color: {Color.TEXT_PRIMARY}; font-size: {Font.SIZE_BASE}px; '
            f'line-height: 1.6; white-space: pre-wrap;">{result}</p>'
        )
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/preview_panel.py
git commit -m "feat: add preview panel with slot value highlighting"
```

---

## Task 14: AI Fill Dialog (Alt+Q)

**Files:**
- Create: `QuickPrompt/ui/ai_fill_dialog.py`

- [ ] **Step 1: Write ai_fill_dialog.py**

```python
"""Alt+Q AI intent-based fill dialog — one-shot batch fill via natural language."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QScrollArea, QWidget, QMessageBox,
)
from PySide6.QtCore import Qt, Signal

from core.ai_filler import fill_slots_by_intent, has_ai_config
from .theme import Color, Spacing, Font
from .icons import get as get_icon


class AiFillDialog(QDialog):
    fill_completed = Signal(dict)

    def __init__(self, parent, template_title: str, template_content: str,
                 slot_names: list[str]):
        super().__init__(parent)
        self._template_title = template_title
        self._template_content = template_content
        self._slot_names = slot_names
        self._result: dict[str, str] = {}
        self.setWindowTitle("AI 智能填充")
        self.setMinimumSize(440, 360)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {Color.BG_ELEVATED};
                border-radius: 10px;
            }}
        """)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(Spacing.MD)
        layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)

        title = QLabel("AI 智能填充")
        title.setStyleSheet(f"font-size: {Font.SIZE_XL}px; font-weight: {Font.WEIGHT_SEMIBOLD};")
        layout.addWidget(title)

        info = QLabel(f"模板: {self._template_title}\n插槽: {self._slot_names}")
        info.setStyleSheet(f"font-size: {Font.SIZE_SM}px; color: {Color.TEXT_SECONDARY};")
        info.setWordWrap(True)
        layout.addWidget(info)

        layout.addWidget(QLabel("请描述你本次想要的内容："))
        self.intent_input = QTextEdit()
        self.intent_input.setPlaceholderText("用自然语言描述大意即可...")
        self.intent_input.setMinimumHeight(100)
        layout.addWidget(self.intent_input)

        hint = QLabel("用自然语言描述大意即可")
        hint.setStyleSheet(f"font-size: {Font.SIZE_XS}px; color: {Color.TEXT_MUTED};")
        layout.addWidget(hint)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        fill_btn = QPushButton("填充")
        fill_btn.setIcon(get_icon("bot", 16, "#1E1E2E"))
        fill_btn.setProperty("accent", True)
        fill_btn.setStyleSheet("")
        fill_btn.clicked.connect(self._fill)
        btn_row.addWidget(fill_btn)
        layout.addLayout(btn_row)

    def _fill(self):
        intent = self.intent_input.toPlainText().strip()
        if not intent:
            QMessageBox.warning(self, "提示", "请输入你的意图描述。")
            return
        if not has_ai_config():
            QMessageBox.warning(self, "提示", "请先在设置中配置 AI。")
            return
        try:
            result = fill_slots_by_intent(
                self._template_content, self._slot_names, intent
            )
        except Exception as e:
            QMessageBox.warning(self, "API 错误", f"AI 调用失败: {e}")
            return
        self._result = result
        self._show_result(result)

    def _show_result(self, result: dict[str, str]):
        # Clear dialog and show results
        layout = self.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        title = QLabel("AI 解析结果:")
        title.setStyleSheet(f"font-size: {Font.SIZE_LG}px; font-weight: {Font.WEIGHT_SEMIBOLD};")
        layout.addWidget(title)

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
            label = QLabel(f"{name}:")
            label.setFixedWidth(80)
            label.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; color: {Color.TEXT_SECONDARY}; background: transparent;")
            row.addWidget(label)
            if value:
                val_label = QLabel(value)
                val_label.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; color: {Color.TEXT_PRIMARY}; background: transparent;")
                row.addWidget(val_label, 1)
                check = QLabel("✓")
                check.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; color: {Color.SUCCESS}; background: transparent;")
                row.addWidget(check)
            else:
                val_label = QLabel("(留空)")
                val_label.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; color: {Color.TEXT_MUTED}; background: transparent; font-style: italic;")
                row.addWidget(val_label, 1)
                dash = QLabel("—")
                dash.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; color: {Color.TEXT_MUTED}; background: transparent;")
                row.addWidget(dash)
            cl.addLayout(row)

        cl.addStretch()
        scroll.setWidget(container)
        layout.addWidget(scroll, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        apply_btn = QPushButton("应用")
        apply_btn.setProperty("accent", True)
        apply_btn.setStyleSheet("")
        apply_btn.clicked.connect(self._apply)
        btn_row.addWidget(apply_btn)
        layout.addLayout(btn_row)

    def _apply(self):
        self.fill_completed.emit(self._result)
        self.accept()
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/ai_fill_dialog.py
git commit -m "feat: add AI intent fill dialog for Alt+Q batch slot filling"
```

---

## Task 15: Main Window (Integration)

**Files:**
- Create: `QuickPrompt/ui/main_window.py`

- [ ] **Step 1: Write main_window.py**

```python
"""Main window: left-right split, titlebar with pin/min/close, all integrations."""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QPushButton, QLabel, QCheckBox, QApplication,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeyEvent

from core.db import get_config, set_config
from core.paste_engine import paste, render_content
from core.template_manager import extract_slots
from .theme import Color, Spacing, Font, Window as WinTheme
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
        self._build_ui()
        self._restore_geometry()
        self._setup_connections()

    def _build_ui(self):
        self.setWindowTitle("QuickPrompt")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                           if get_config("always_on_top") == "1"
                           else Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setMinimumSize(WinTheme.MIN_WIDTH, WinTheme.MIN_HEIGHT)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Custom title bar
        main_layout.addWidget(self._build_titlebar())

        # Content area
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        splitter = QSplitter(Qt.Horizontal)

        # Left: template list
        self.template_list = TemplateListWidget()
        splitter.addWidget(self.template_list)

        # Right: slot editor + preview
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.slot_editor = SlotEditorWidget()
        right_layout.addWidget(self.slot_editor, 2)

        self.preview_panel = PreviewPanel()
        right_layout.addWidget(self.preview_panel, 1)

        # Bottom: default enter + paste
        bottom_row = QHBoxLayout()
        bottom_row.setContentsMargins(Spacing.LG, Spacing.SM, Spacing.LG, Spacing.SM)
        self.default_enter_cb = QCheckBox("默认Enter")
        self.default_enter_cb.setChecked(get_config("default_enter", "1") == "1")
        self.default_enter_cb.toggled.connect(
            lambda v: set_config("default_enter", "1" if v else "0")
        )
        bottom_row.addWidget(self.default_enter_cb)
        bottom_row.addStretch()
        right_layout.addLayout(bottom_row)

        splitter.addWidget(right_panel)
        splitter.setSizes([300, 480])
        body_layout.addWidget(splitter)
        main_layout.addWidget(body, 1)

    def _build_titlebar(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(36)
        bar.setStyleSheet(f"background-color: {Color.BG_SECONDARY}; border-bottom: 1px solid {Color.BORDER_DEFAULT};")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(Spacing.MD, 0, Spacing.XS, 0)

        # App icon + title
        icon_label = QLabel()
        icon_label.setPixmap(get_icon("zap", 16, Color.ACCENT_PRIMARY).pixmap(16, 16))
        layout.addWidget(icon_label)
        title = QLabel("QuickPrompt")
        title.setStyleSheet(f"font-size: {Font.SIZE_BASE}px; font-weight: {Font.WEIGHT_SEMIBOLD}; color: {Color.TEXT_PRIMARY}; background: transparent;")
        layout.addWidget(title)
        layout.addStretch()

        # Pin
        pin_on_top = get_config("always_on_top") == "1"
        self.pin_btn = QPushButton()
        self.pin_btn.setIcon(get_icon("pin", 16, Color.ACCENT_PRIMARY if pin_on_top else Color.TEXT_MUTED))
        self.pin_btn.setToolTip("取消置顶" if pin_on_top else "置顶显示")
        self.pin_btn.setFixedSize(28, 28)
        self.pin_btn.setFlat(True)
        self.pin_btn.clicked.connect(self._toggle_pin)
        layout.addWidget(self.pin_btn)

        # Minimize
        min_btn = QPushButton()
        min_btn.setIcon(get_icon("minus", 16, Color.TEXT_SECONDARY))
        min_btn.setFixedSize(28, 28)
        min_btn.setFlat(True)
        min_btn.clicked.connect(self.hide)
        layout.addWidget(min_btn)

        # Close
        close_btn = QPushButton()
        close_btn.setIcon(get_icon("x", 16, Color.TEXT_SECONDARY))
        close_btn.setFixedSize(28, 28)
        close_btn.setFlat(True)
        close_btn.clicked.connect(self.hide)
        layout.addWidget(close_btn)

        # Enable window dragging
        bar.mousePressEvent = self._titlebar_mouse_press
        bar.mouseMoveEvent = self._titlebar_mouse_move
        return bar

    def _titlebar_mouse_press(self, event):
        self._drag_pos = event.globalPosition().toPoint()

    def _titlebar_mouse_move(self, event):
        if hasattr(self, '_drag_pos'):
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()

    def _toggle_pin(self):
        currently_on_top = self.windowFlags() & Qt.WindowStaysOnTopHint
        if currently_on_top:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint)
            self.pin_btn.setIcon(get_icon("pin", 16, Color.TEXT_MUTED))
            self.pin_btn.setToolTip("置顶显示")
            set_config("always_on_top", "0")
        else:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
            self.pin_btn.setIcon(get_icon("pin", 16, Color.ACCENT_PRIMARY))
            self.pin_btn.setToolTip("取消置顶")
            set_config("always_on_top", "1")
        self.show()

    def _setup_connections(self):
        self.template_list.template_selected.connect(self._on_template_selected)
        self.template_list.edit_requested.connect(self._edit_template)
        self.template_list.new_requested.connect(self._new_template)
        self.slot_editor.slot_values_changed.connect(self.preview_panel.update_values)
        self.slot_editor.ai_fill_all_requested.connect(self._ai_fill_all)
        self.slot_editor.paste_triggered.connect(self._do_paste)

    def _on_template_selected(self, template: dict):
        self._template = template
        self.slot_editor.set_template(template)
        self.preview_panel.set_template(template["content"])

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
        slot_names = [s["slot_name"] for s in self.slot_editor._slots]
        dlg = AiFillDialog(
            self,
            template_title=self._template["main_title"],
            template_content=self._template["content"],
            slot_names=slot_names,
        )
        dlg.fill_completed.connect(self.slot_editor.set_slot_values)
        dlg.exec_()

    def _do_paste(self):
        if not self._template:
            return
        values = self.slot_editor.get_slot_values()
        text = render_content(self._template["content"], values)
        paste(text, template_id=self._template["id"])
        self.hide()

    def _restore_geometry(self):
        w = int(get_config("window_width", str(WinTheme.DEFAULT_WIDTH)))
        h = int(get_config("window_height", str(WinTheme.DEFAULT_HEIGHT)))
        screen = QApplication.primaryScreen().availableGeometry()
        x = (screen.width() - w) // 2
        y = int(screen.height() * 0.2)
        self.setGeometry(x, y, w, h)

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Escape:
            self.hide()
        super().keyPressEvent(event)

    def focusOutEvent(self, event):
        # Auto-hide on focus loss (unless child dialog is open)
        if not self.isActiveWindow():
            QTimer.singleShot(50, lambda: self.hide() if not self.isActiveWindow() else None)
        super().focusOutEvent(event)

    def closeEvent(self, event):
        # Save geometry
        set_config("window_width", str(self.width()))
        set_config("window_height", str(self.height()))
        event.accept()
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/main_window.py
git commit -m "feat: add main window with split layout, custom titlebar, and pin"
```

---

## Task 16: Tray Icon

**Files:**
- Create: `QuickPrompt/ui/tray_icon.py`

- [ ] **Step 1: Write tray_icon.py**

```python
"""System tray icon with context menu."""
from PySide6.QtWidgets import QSystemTrayIcon, QApplication
from PySide6.QtGui import QIcon, QAction, QMenu

from .icons import get as get_icon
from .theme import Color


class TrayIcon:
    def __init__(self, on_show, on_settings, on_quit):
        self._on_show = on_show
        self._on_settings = on_settings
        self._on_quit = on_quit
        self.tray = QSystemTrayIcon()
        self.tray.setIcon(QIcon(get_icon("zap", 32, Color.ACCENT_PRIMARY).pixmap(32, 32)))
        self.tray.setToolTip("QuickPrompt")
        self._build_menu()
        self.tray.activated.connect(self._on_activated)
        self.tray.show()

    def _build_menu(self):
        menu = QMenu()
        show_action = menu.addAction("打开主界面")
        show_action.triggered.connect(self._on_show)
        menu.addSeparator()
        settings_action = menu.addAction("设置")
        settings_action.triggered.connect(self._on_settings)
        menu.addSeparator()
        quit_action = menu.addAction("退出")
        quit_action.triggered.connect(self._on_quit)
        self.tray.setContextMenu(menu)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._on_show()

    def show_message(self, title: str, message: str):
        self.tray.showMessage(title, message, QSystemTrayIcon.Information, 3000)
```

- [ ] **Step 2: Commit**

```bash
git add QuickPrompt/ui/tray_icon.py
git commit -m "feat: add system tray icon with context menu"
```

---

## Task 17: Main Entry Point

**Files:**
- Create: `QuickPrompt/main.py`

- [ ] **Step 1: Write main.py**

```python
"""QuickPrompt application entry point."""
import sys
import signal

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from core.db import init_db
from core.hotkey_manager import HotkeyManager
from ui.main_window import MainWindow
from ui.tray_icon import TrayIcon
from ui.settings_dialog import SettingsDialog
from ui.theme import STYLESHEET


class QuickPromptApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.app.setStyleSheet(STYLESHEET)

        init_db()

        self.hotkey_manager = HotkeyManager()
        self.window = MainWindow(self.hotkey_manager)
        self.tray = TrayIcon(
            on_show=self._toggle_window,
            on_settings=self._show_settings,
            on_quit=self._quit,
        )

        self.hotkey_manager.set_callback(self._toggle_window)
        if not self.hotkey_manager.register():
            self.tray.show_message(
                "QuickPrompt",
                f"热键 {self.hotkey_manager.current_key} 注册失败，请在设置中更换。",
            )

        self.tray.show_message(
            "QuickPrompt",
            f"已就绪，按 {self.hotkey_manager.current_key} 开始使用",
        )

    def _toggle_window(self):
        if self.window.isVisible():
            self.window.hide()
        else:
            self.window.show()
            self.window.activateWindow()
            self.window.raise_()
            self.window.template_list.search_input.setFocus()

    def _show_settings(self):
        dlg = SettingsDialog(self.hotkey_manager, self.window)
        dlg.exec_()

    def _quit(self):
        self.window.close()
        self.app.quit()

    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    QuickPromptApp().run()
```

- [ ] **Step 2: Verify application starts**

```bash
cd E:\MyTool\QuickPrompt
python main.py
```

Expected: Tray icon appears, window opens at 780x480, centered upper. No crashes.

- [ ] **Step 3: Commit**

```bash
git add QuickPrompt/main.py
git commit -m "feat: add main entry point with tray, hotkey, and lifecycle"
```

---

## Task 18: Auto-Start & Polish

**Files:**
- Modify: `QuickPrompt/core/db.py` (add `_set_auto_start`)
- Create: `QuickPrompt/core/autostart.py`

- [ ] **Step 1: Write autostart.py**

```python
"""Windows registry auto-start management."""
import sys
import os
import winreg

KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "QuickPrompt"


def get_exe_path() -> str:
    """Get the path to register. Uses pythonw.exe to run without console."""
    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    if not os.path.exists(pythonw):
        pythonw = sys.executable
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "main.py")
    return f'"{pythonw}" "{script}"'


def is_auto_start_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY_PATH, 0,
                            winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, APP_NAME)
            return True
    except FileNotFoundError:
        return False


def set_auto_start(enable: bool) -> None:
    if enable:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY_PATH, 0,
                            winreg.KEY_WRITE) as key:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, get_exe_path())
    else:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY_PATH, 0,
                                winreg.KEY_WRITE) as key:
                winreg.DeleteValue(key, APP_NAME)
        except FileNotFoundError:
            pass
```

- [ ] **Step 2: Wire auto-start to settings save**

In `settings_dialog.py` `_save()` method, add:

```python
from core.autostart import set_auto_start
# Inside _save():
set_auto_start(self.auto_start_cb.isChecked())
```

- [ ] **Step 3: Commit**

```bash
git add QuickPrompt/core/autostart.py
git add QuickPrompt/ui/settings_dialog.py
git commit -m "feat: add Windows registry auto-start support"
```

---

## Task 19: Final Integration Test

- [ ] **Step 1: Full workflow smoke test**

```bash
cd E:\MyTool\QuickPrompt
python -c "
from core.db import init_db, get_config
from core.template_manager import create_template, get_slots, search_templates
from core.ai_filler import save_ai_config, test_connection
from core.paste_engine import render_content
from core.hotkey_manager import HotkeyManager

# DB init
init_db()
print('[PASS] Database initialized')

# Config
print('[PASS] Default enter:', get_config('default_enter'))
print('[PASS] Window width:', get_config('window_width'))

# Template CRUD
tid = create_template('Test', 'Hello {{name}}, please {{action}}', 'Test abstract')
assert tid > 0
slots = get_slots(tid)
assert len(slots) == 2
assert slots[0]['slot_name'] == 'name'
print('[PASS] Template created with', len(slots), 'slots')

# Slot sync
t = search_templates('Test')[0]
assert t['main_title'] == 'Test'
print('[PASS] Template search works')

# Render
text = render_content('Hello {{name}}', {'name': 'World'})
assert text == 'Hello World'
print('[PASS] Content rendering works')

# AI config save
save_ai_config('https://api.deepseek.com', '', 'deepseek-v4-flash')
print('[PASS] AI config saved')

# Hotkey manager
hm = HotkeyManager()
print('[PASS] Hotkey manager default key:', hm.current_key)

print()
print('All checks passed!')
"
```

- [ ] **Step 2: Commit**

```bash
git commit --allow-empty -m "test: integration smoke test passes"
```

---

## Implementation Order Summary

| # | Task | Depends On |
|---|------|------------|
| 1 | Project setup | — |
| 2 | Design tokens | 1 |
| 3 | Database layer | 1 |
| 4 | Template manager | 3 |
| 5 | Paste engine | 3 |
| 6 | AI filler | 3 |
| 7 | Hotkey manager | 3 |
| 8 | Icons module | 2 |
| 9 | Settings dialog | 2, 3, 7, 8 |
| 10 | Template dialog | 2, 4, 8 |
| 11 | Template list | 2, 4, 8 |
| 12 | Slot editor | 2, 4, 8 |
| 13 | Preview panel | 2, 4, 5 |
| 14 | AI fill dialog | 2, 6, 8 |
| 15 | Main window | 11, 12, 13, 14, 9, 10 |
| 16 | Tray icon | 8 |
| 17 | Main entry | 15, 16 |
| 18 | Auto-start | 17 |
| 19 | Integration test | 18 |
