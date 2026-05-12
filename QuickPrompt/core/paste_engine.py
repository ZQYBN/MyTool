import time
from typing import Optional
import keyboard
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QClipboard
from .db import get_config
from .template_manager import increment_use_count

def render_content(content: str, slot_values: dict[str, str]) -> str:
    result = content
    for name, value in slot_values.items():
        result = result.replace(f"{{{{{name}}}}}", value)
    return result

def paste(text: str, template_id: Optional[int] = None) -> None:
    app = QApplication.instance()
    if app is None:
        raise RuntimeError("QApplication not initialized")
    clipboard = app.clipboard()
    clipboard.setText(text, QClipboard.Clipboard)
    time.sleep(0.08)
    keyboard.press_and_release("ctrl+v")
    if get_config("default_enter", "1") == "1":
        time.sleep(0.05)
        keyboard.press_and_release("enter")
    if template_id is not None:
        increment_use_count(template_id)
