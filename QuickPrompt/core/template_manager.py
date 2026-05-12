import re
from datetime import datetime
from .db import get_db

SLOT_RE = re.compile(r"\{\{(\w+)\}\}")

def extract_slots(content: str) -> list[str]:
    return list(dict.fromkeys(SLOT_RE.findall(content)))

def create_template(main_title: str, content: str, abstract: str = "", category: str = "", ai_prompt: str = "") -> int:
    conn = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        "INSERT INTO templates (main_title, abstract, content, category, ai_prompt, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (main_title, abstract, content, category, ai_prompt, now, now),
    )
    template_id = cur.lastrowid
    _sync_slots(conn, template_id, content)
    conn.commit()
    return template_id

def update_template(template_id: int, main_title: str, content: str, abstract: str = "", category: str = "", ai_prompt: str = "") -> None:
    conn = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE templates SET main_title=?, abstract=?, content=?, category=?, ai_prompt=?, updated_at=? WHERE id=?",
        (main_title, abstract, content, category, ai_prompt, now, template_id),
    )
    _sync_slots(conn, template_id, content)
    conn.commit()

def _sync_slots(conn, template_id: int, content: str) -> None:
    names = extract_slots(content)
    existing_rows = conn.execute("SELECT slot_name FROM slots WHERE template_id = ?", (template_id,)).fetchall()
    existing_names = {r["slot_name"] for r in existing_rows}
    for i, name in enumerate(names):
        if name not in existing_names:
            conn.execute("INSERT INTO slots (template_id, slot_name, sort_order) VALUES (?, ?, ?)", (template_id, name, i))

def delete_template(template_id: int) -> None:
    conn = get_db()
    conn.execute("DELETE FROM templates WHERE id = ?", (template_id,))
    conn.commit()

def duplicate_template(template_id: int) -> int:
    conn = get_db()
    row = conn.execute("SELECT main_title, abstract, content, category FROM templates WHERE id = ?", (template_id,)).fetchone()
    if not row:
        raise ValueError(f"Template {template_id} not found")
    return create_template(row["main_title"] + " (副本)", row["content"], row["abstract"], row["category"])

def get_template(template_id: int) -> dict | None:
    row = get_db().execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
    return dict(row) if row else None

def get_slots(template_id: int) -> list[dict]:
    rows = get_db().execute("SELECT * FROM slots WHERE template_id = ? ORDER BY sort_order", (template_id,)).fetchall()
    return [dict(r) for r in rows]

def search_templates(keyword: str = "", sort: str = "use_count") -> list[dict]:
    conn = get_db()
    order = {"use_count": "use_count DESC", "recent": "updated_at DESC", "pinyin": "main_title"}[sort]
    if keyword:
        like = f"%{keyword}%"
        rows = conn.execute(f"SELECT * FROM templates WHERE main_title LIKE ? OR abstract LIKE ? OR content LIKE ? ORDER BY {order}", (like, like, like)).fetchall()
    else:
        rows = conn.execute(f"SELECT * FROM templates ORDER BY {order}").fetchall()
    return [dict(r) for r in rows]

def update_template_prompt(template_id: int, ai_prompt: str) -> None:
    conn = get_db()
    conn.execute("UPDATE templates SET ai_prompt=?, updated_at=datetime('now','localtime') WHERE id=?", (ai_prompt, template_id))
    conn.commit()

def increment_use_count(template_id: int) -> None:
    conn = get_db()
    conn.execute("UPDATE templates SET use_count = use_count + 1, updated_at = datetime('now','localtime') WHERE id = ?", (template_id,))
    conn.commit()
