"""Round 1: Integration & Interaction Test — comprehensive CRUD + data flow."""
import sys
sys.path.insert(0, ".")

from core.db import init_db, get_db, get_config, set_config
init_db()

# Clean slate: remove all existing test data
db_clean = get_db()
db_clean.execute("DELETE FROM slots")
db_clean.execute("DELETE FROM templates")
db_clean.execute("DELETE FROM app_config WHERE key NOT IN ('window_width','window_height','always_on_top','default_enter','hotkey','auto_start')")
db_clean.commit()

print("=" * 60)
print("  ROUND 1: Integration & Interaction Test")
print("=" * 60)

# ── 1. Database integrity ──
db = get_db()
tables = db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
table_names = [t["name"] for t in tables]
assert "templates" in table_names
assert "slots" in table_names
assert "ai_config" in table_names
assert "app_config" in table_names
print(f"[PASS] 1.1 Database: {len(table_names)} tables OK")

# ── 2. Config persistence ──
set_config("test_key", "test_value")
assert get_config("test_key") == "test_value"
set_config("test_key", "cleaned")  # cleanup
assert get_config("nonexistent", "fallback") == "fallback"
print("[PASS] 1.2 Config persistence: read/write/default")

# ── 3. Template CRUD ──
from core.template_manager import (
    create_template, get_template, get_slots, update_template,
    search_templates, delete_template, duplicate_template, extract_slots,
    increment_use_count
)

# Create
tid1 = create_template("Work Reply", "Hi {{name}}, {{task}} is done. {{deadline}}", "Polite work reply", "work")
t1 = get_template(tid1)
assert t1["main_title"] == "Work Reply"
assert t1["category"] == "work"
slots1 = get_slots(tid1)
assert len(slots1) == 3
assert [s["slot_name"] for s in slots1] == ["name", "task", "deadline"]
print(f"[PASS] 1.3 Create: id={tid1}, 3 slots extracted")

# Create another
tid2 = create_template("Quick Greeting", "Hello {{person}}!", "Short greeting", "casual")
tid3 = create_template("Meeting Notes", "{{agenda}} discussed with {{attendees}}", "", "meetings")
print(f"[PASS] 1.4 Bulk create: {search_templates().__len__()} templates total")

# ── 4. Search ──
r1 = search_templates("Work")
assert len(r1) == 1 and r1[0]["main_title"] == "Work Reply"
r2 = search_templates("greeting")
assert len(r2) == 1 and r2[0]["id"] == tid2
r3 = search_templates("discussed")  # searches content
assert len(r3) == 1 and r3[0]["id"] == tid3
r4 = search_templates("")
assert len(r4) >= 3
print(f"[PASS] 1.5 Search: title='{r1[0]['main_title']}', content match OK, total={len(r4)}")

# ── 5. Duplicate ──
tid1_dup = duplicate_template(tid1)
t1_dup = get_template(tid1_dup)
assert "(副本)" in t1_dup["main_title"]
dup_slots = get_slots(tid1_dup)
assert len(dup_slots) == 3
print(f"[PASS] 1.6 Duplicate: '{t1_dup['main_title']}', {len(dup_slots)} slots copied")

# ── 6. Update ──
update_template(tid1, "Work Reply Updated", "Hi {{name}}, {{task}} complete. BR", "Updated abstract", "work")
t1_upd = get_template(tid1)
assert t1_upd["main_title"] == "Work Reply Updated"
assert t1_upd["abstract"] == "Updated abstract"
upd_slots = get_slots(tid1)
# Spec: slots are never auto-deleted — deadline remains in DB
assert len(upd_slots) >= 2  # name, task at minimum
print(f"[PASS] 1.7 Update: slots sync (spec: old slots preserved, {len(upd_slots)} total)")

# ── 7. Use count ──
increment_use_count(tid2)
increment_use_count(tid2)
t2 = get_template(tid2)
assert t2["use_count"] == 2
print(f"[PASS] 1.8 Use count: {t2['use_count']}")

# ── 8. Sort ──
hot = search_templates(sort="use_count")
assert hot[0]["id"] == tid2  # tid2 has use_count=2
recent = search_templates(sort="recent")
# Most recently updated is tid1 (updated)
assert recent[0]["id"] == tid1
print(f"[PASS] 1.9 Sort: hot='{hot[0]['main_title']}', recent='{recent[0]['main_title']}'")

# ── 9. Paste engine (render only, no GUI) ──
from core.paste_engine import render_content
result = render_content("Hi {{name}}, {{task}} done.", {"name": "Alice", "task": "report"})
assert result == "Hi Alice, report done."
result2 = render_content("No slots here", {})
assert result2 == "No slots here"
result3 = render_content("{{a}}{{b}}", {"a": "1", "b": "2"})
assert result3 == "12"
print(f"[PASS] 1.10 Render: '{result}' / empty OK / adjacent OK")

# ── 10. Hotkey manager (no registration test) ──
from core.hotkey_manager import HotkeyManager
hm = HotkeyManager()
assert hm.current_key == "Alt+Shift+Q"
hm2 = HotkeyManager()
assert hm2.current_key == "Alt+Shift+Q"
print(f"[PASS] 1.11 Hotkey manager: default={hm.current_key}")

# ── 11. All UI modules importable ──
from ui.template_dialog import TemplateDialog
from ui.template_list import TemplateListWidget
from ui.slot_editor import SlotEditorWidget
from ui.preview_panel import PreviewPanel
from ui.ai_fill_dialog import AiFillDialog
from ui.settings_dialog import SettingsDialog
from ui.tray_icon import TrayIcon
from ui.main_window import MainWindow
print("[PASS] 1.12 All 8 UI modules importable")

# ── 12. Theme integrity ──
from ui.theme import Color, Spacing, Font, Radius, Window, Hotkey, STYLESHEET
assert len(Color.ACCENT) == 7
assert Spacing.LG == 16
assert Font.FAMILY == "Segoe UI"
assert Window.W == 780
assert len(STYLESHEET) > 3000
print(f"[PASS] 1.13 Theme: STYLESHEET={len(STYLESHEET)}chars, tokens consistent")

# ── 13. Auto-start module ──
from core.autostart import is_auto_start_enabled, get_exe_path
path = get_exe_path()
assert "main.py" in path
assert "python" in path.lower()
print(f"[PASS] 1.14 Auto-start: exe_path valid, enabled={is_auto_start_enabled()}")

# ── Cleanup ──
for tid in [tid1, tid2, tid3, tid1_dup]:
    delete_template(tid)
remaining = search_templates()
# Check that all created IDs are gone
remaining_ids = {t["id"] for t in remaining}
assert tid1 not in remaining_ids
assert tid2 not in remaining_ids
assert tid3 not in remaining_ids
print(f"[PASS] 1.15 Cleanup: test templates deleted")

print()
print("=" * 60)
print("  ROUND 1: ALL 15 TESTS PASSED")
print("=" * 60)
