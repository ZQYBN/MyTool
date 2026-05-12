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
    ai_prompt   TEXT DEFAULT '',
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
    "window_width": "500",
    "window_height": "800",
    "always_on_top": "0",
    "default_enter": "1",
    "hotkey": "Ctrl+Shift+F9",
    "auto_start": "0",
}

def get_db() -> sqlite3.Connection:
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
    conn = get_db()
    conn.executescript(SCHEMA)
    conn.commit()
    _seed_default_config(conn)
    _migrate(conn)

def _seed_default_config(conn):
    for key, value in DEFAULT_CONFIG.items():
        conn.execute("INSERT OR IGNORE INTO app_config (key, value) VALUES (?, ?)", (key, value))
    conn.execute("INSERT OR IGNORE INTO ai_config (id, base_url, api_key, model) VALUES (1, 'https://api.deepseek.com', '', 'deepseek-v4-flash')")
    conn.commit()

def get_config(key: str, default: str = "") -> str:
    row = get_db().execute("SELECT value FROM app_config WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default

def _migrate(conn) -> None:
    """Add columns that may be missing from older databases."""
    migrations = [
        "ALTER TABLE templates ADD COLUMN ai_prompt TEXT DEFAULT ''",
    ]
    for sql in migrations:
        try:
            conn.execute(sql)
        except Exception:
            pass  # column already exists
    conn.commit()

def set_config(key: str, value: str) -> None:
    conn = get_db()
    conn.execute("INSERT OR REPLACE INTO app_config (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
