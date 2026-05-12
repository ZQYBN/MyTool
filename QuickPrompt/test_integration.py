"""QuickPrompt integration smoke test."""
import sys
sys.path.insert(0, ".")

# ===== DB =====
from core.db import init_db, get_config, set_config
init_db()
print("[PASS] DB init")

# ===== Config =====
assert get_config("default_enter") == "1"
assert get_config("window_width") == "780"
print("[PASS] Config: default_enter=1, window_width=780")

# ===== Template Manager =====
from core.template_manager import (
    create_template, get_template, get_slots,
    search_templates, delete_template, duplicate_template, extract_slots,
)

tid = create_template("Test", "Hello {{name}}, please {{action}}", "Abstract", "work")
assert tid > 0
t = get_template(tid)
assert t["main_title"] == "Test"

slots = get_slots(tid)
assert len(slots) == 2
assert slots[0]["slot_name"] == "name"
assert slots[1]["slot_name"] == "action"
print(f"[PASS] Template CRUD: {len(slots)} slots")

# Search
results = search_templates("Hello")
assert len(results) == 1
all_results = search_templates()
assert len(all_results) >= 1
print(f"[PASS] Search: {len(all_results)} total, {len(results)} matching")

# Duplicate
tid2 = duplicate_template(tid)
t2 = get_template(tid2)
assert "(副本)" in t2["main_title"]
assert len(get_slots(tid2)) == 2
print("[PASS] Duplicate: copies template + slots")

# Cleanup
delete_template(tid)
delete_template(tid2)
results = search_templates("Hello")
assert len(results) == 0
print("[PASS] Cleanup: templates deleted")

# ===== Paste Engine =====
from core.paste_engine import render_content
result = render_content("Hello {{name}}, {{action}}", {"name": "World", "action": "reply"})
assert result == "Hello World, reply"
print(f"[PASS] Render: {result}")

# ===== AI Filler =====
from core.ai_filler import has_ai_config, get_ai_config, save_ai_config, _parse_json
cfg = get_ai_config()
assert cfg["model"] == "deepseek-v4-flash"
save_ai_config("https://api.deepseek.com", "", "deepseek-v4-flash")
assert not has_ai_config()
parsed = _parse_json('```json\n{"key": "val"}\n```')
assert parsed == {"key": "val"}
print(f"[PASS] AI filler: model={cfg['model']}, JSON parser OK")

# ===== Hotkey Manager =====
from core.hotkey_manager import HotkeyManager
hm = HotkeyManager()
assert hm.current_key == "Alt+Shift+Q"
print(f"[PASS] Hotkey: default={hm.current_key}")

# ===== Auto-start =====
from core.autostart import is_auto_start_enabled
status = is_auto_start_enabled()
print(f"[PASS] Auto-start: enabled={status}")

# ===== Icons =====
from ui.icons import get as get_icon
icon = get_icon("zap", 16)
assert icon is not None
print("[PASS] Icons: zap icon loaded")

# ===== Theme =====
from ui.theme import Color, Spacing, Font, Radius, Window, Hotkey, STYLESHEET
assert Color.ACCENT == "#7C7CFF"
assert Font.SIZE == 13
assert Window.W == 780
assert Hotkey.GLOBAL == "Alt+Shift+Q"
assert len(STYLESHEET) > 1000
print(f"[PASS] Theme: {Color.ACCENT}, {Font.FAMILY}, STYLESHEET={len(STYLESHEET)}chars")

# ===== All UI imports =====
from ui.template_dialog import TemplateDialog
from ui.template_list import TemplateListWidget
from ui.slot_editor import SlotEditorWidget
from ui.preview_panel import PreviewPanel
from ui.ai_fill_dialog import AiFillDialog
from ui.settings_dialog import SettingsDialog
from ui.tray_icon import TrayIcon
print("[PASS] All 7 UI modules imported")

# ===== Slot extraction =====
assert extract_slots("Hello {{name}}") == ["name"]
assert extract_slots("No slots here") == []
assert extract_slots("{{a}} and {{b}} and {{a}}") == ["a", "b"]
print("[PASS] Slot extraction: dedup, empty case")

# ===== Main window import =====
from core.hotkey_manager import HotkeyManager
hm2 = HotkeyManager()
from ui.main_window import MainWindow
print("[PASS] MainWindow import with hotkey manager")

# ===== Main entry import =====
import main
print("[PASS] main.py module imported")

print()
print("=" * 50)
print("  ALL INTEGRATION TESTS PASSED")
print("=" * 50)
