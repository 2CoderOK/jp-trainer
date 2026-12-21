"""theme.py – Single source of truth for UI design tokens."""

import sys

# ── Colours ───────────────────────────────────────────────────────────────────
BG = "#0d0f1a"  # window background
SURF = "#161929"  # header / sidebar surface
CARD = "#1e2235"  # content card
BORDER = "#2a2f4a"  # panel border / divider
ACCENT = "#6c63ff"  # primary accent – violet
ACCENT2 = "#00cfaa"  # secondary accent – teal
TEXT = "#e6e8f0"  # primary text
MUTED = "#636880"  # secondary / hint text
HOVER_P = "#7c74ff"  # primary button hover
BTN_TXT = "#ffffff"
KB_BG = "#10081e"  # keyboard canvas background
ENTRY_BG = "#252840"  # text entry field background
ERR = "#ff6b6b"  # error / warning text
PAPER = "#ffffff"  # background behind the notation images
KEY_OK = "#00cfaa"  # key you played that belongs to the answer
KEY_WRONG = "#ff6b6b"  # key you played that doesn't

# ── Typography ────────────────────────────────────────────────────────────────
# Each platform's own UI font (Tk falls back to its default if one is missing).
if sys.platform.startswith("win"):
    FONT = "Segoe UI"
elif sys.platform == "darwin":
    FONT = "Helvetica Neue"
else:
    FONT = "DejaVu Sans"
