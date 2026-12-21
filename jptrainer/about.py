"""about.py – About dialog and links to the author's related projects."""

from __future__ import annotations

import os
import subprocess
import sys
import tkinter as tk
import webbrowser
from importlib.metadata import PackageNotFoundError, version

from .settings import APP_DIR
from .theme import ACCENT, ACCENT2, BG, BORDER, CARD, FONT, MUTED, TEXT

GITHUB_URL = "https://github.com/2CoderOK/jp-trainer"

# The utm_campaign tells which button in the app sent the visit.
_JPL_URL = "https://jazzpianolab.app/?utm_source=jptrainer&utm_medium=app&utm_campaign={}"
JPL_ABOUT_URL = _JPL_URL.format("about")
JPL_TIP_URL = _JPL_URL.format("tip")

JPL_PITCH = (
    "JazzPianoLab is the full desktop app by the same author: guided courses, "
    "ear training, practice drills, advanced chord identification, "
    "VST3 instruments and a MIDI recorder."
)

# Number of app starts before the one-time JazzPianoLab tip appears.
TIP_AFTER_LAUNCHES = 2


def app_version() -> str:
    try:
        return version("jptrainer")
    except PackageNotFoundError:
        return "dev"


def open_url(url: str) -> None:
    webbrowser.open(url, new=2)


def open_folder(path) -> None:
    """Open *path* in the system file manager, creating it if needed."""
    path.mkdir(parents=True, exist_ok=True)
    if sys.platform.startswith("win"):
        os.startfile(path)  # noqa: S606
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def _link(parent, text: str, url: str, *, bg: str = CARD) -> tk.Label:
    lbl = tk.Label(
        parent,
        text=text,
        bg=bg,
        fg=ACCENT2,
        font=(FONT, 10, "underline"),
        cursor="hand2",
    )
    lbl.bind("<Button-1>", lambda _e: open_url(url))
    return lbl


class AboutDialog(tk.Toplevel):
    """Small modal window: version, licence, GitHub and the author's other app."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self.title("About")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        card = tk.Frame(self, bg=CARD, padx=24, pady=20)
        card.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(
            card, text="Jazz Piano Trainer", bg=CARD, fg=TEXT, font=(FONT, 14, "bold")
        ).pack(anchor="w")
        tk.Label(
            card,
            text=f"Version {app_version()} · MIT licence · by CoderOK",
            bg=CARD,
            fg=MUTED,
            font=(FONT, 9),
        ).pack(anchor="w", pady=(2, 8))
        tk.Label(
            card,
            text=(
                "Practise jazz modes and chords on your MIDI keyboard, "
                "and see the name of every chord and interval you play."
            ),
            bg=CARD,
            fg=TEXT,
            font=(FONT, 10),
            wraplength=360,
            justify="left",
        ).pack(anchor="w", pady=(0, 8))
        _link(card, "Source code on GitHub", GITHUB_URL).pack(anchor="w")
        folder = tk.Label(
            card,
            text="Open settings folder",
            bg=CARD,
            fg=ACCENT2,
            font=(FONT, 10, "underline"),
            cursor="hand2",
        )
        folder.pack(anchor="w", pady=(4, 0))
        folder.bind("<Button-1>", lambda _e: open_folder(APP_DIR))
        tk.Label(
            card, text=f"{APP_DIR}\nSettings (jptrainer.json) and your chords (my_chords.json)",
            bg=CARD, fg=MUTED, font=(FONT, 8), justify="left", wraplength=360,
        ).pack(anchor="w")

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", pady=16)

        tk.Label(
            card, text="MORE FROM THE AUTHOR", bg=CARD, fg=MUTED, font=(FONT, 8, "bold")
        ).pack(anchor="w")
        tk.Label(
            card,
            text=JPL_PITCH,
            bg=CARD,
            fg=TEXT,
            font=(FONT, 10),
            wraplength=360,
            justify="left",
        ).pack(anchor="w", pady=(6, 8))
        _link(card, "jazzpianolab.app ↗", JPL_ABOUT_URL).pack(anchor="w")

        tk.Button(
            card,
            text="Close",
            command=self.destroy,
            bg=ACCENT,
            fg="#ffffff",
            activebackground=ACCENT,
            relief="flat",
            bd=0,
            padx=18,
            pady=6,
            font=(FONT, 10, "bold"),
            cursor="hand2",
        ).pack(anchor="e", pady=(18, 0))

        self.bind("<Escape>", lambda _e: self.destroy())
        self.update_idletasks()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        dw, dh = self.winfo_reqwidth(), self.winfo_reqheight()
        self.geometry(f"+{px + max(0, (pw - dw) // 2)}+{py + max(0, (ph - dh) // 2)}")
