"""Icon provider — qtawesome (Font Awesome Free, SIL OFL)."""
import qtawesome as qta

_MAP = {
    "zap":        "fa5s.bolt",
    "search":     "fa5s.search",
    "pin":        "fa5s.thumbtack",
    "bot":        "fa5s.magic",          # magic wand — cleaner than robot
    "settings":   "fa5s.cog",
    "plus":       "fa5s.plus",
    "copy":       "fa5s.copy",
    "trash":      "fa5s.trash-alt",
    "paste":      "fa5s.paste",
    "x":          "fa5s.times",
    "minus":      "fa5s.minus",
    "check":      "fa5s.check",
    "edit":       "fa5s.edit",
}


def get(name: str, size: int = 16, color: str = "#f0f0f0"):
    fa_name = _MAP.get(name, "fa5s.circle")
    return qta.icon(fa_name, color=color)


def pixmap(name: str, size: int = 16, color: str = "#f0f0f0"):
    return get(name, size, color).pixmap(size, size)
