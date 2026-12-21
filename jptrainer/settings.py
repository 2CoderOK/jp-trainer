"""settings.py – App-wide settings with JSON persistence."""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import List

# User files live in ~/.jptrainer (C:\Users\<name>\.jptrainer on Windows), so they
# are easy to find and survive reinstalling or upgrading the package.
APP_DIR = Path.home() / ".jptrainer"
_SETTINGS_FILE = APP_DIR / "jptrainer.json"

# Before 0.3.0 the file sat next to the package; it is read once and moved over.
_LEGACY_SETTINGS_FILE = Path(__file__).parent.parent / "jptrainer.json"

log = logging.getLogger(__name__)


@dataclass
class AppSettings:
    # ── MIDI ──────────────────────────────────────────────────────────────────
    midi_ports: List[str] = field(default_factory=list)
    """Empty list = use all available ports."""

    # ── Sampler ───────────────────────────────────────────────────────────────
    sampler_enabled: bool = True
    ignore_velocity: bool = True
    sustain: bool = False
    polyphony: int = 32
    samples_path: str = "./piano_samples.zip"

    # ── Display ───────────────────────────────────────────────────────────────
    octaves: int = 4
    """Number of octaves shown on the virtual keyboard (1‑7)."""

    debug: bool = False

    # ── App state (not shown in the Settings dialog) ──────────────────────────
    launch_count: int = 0
    """How many times the app has been started."""

    jpl_tip_shown: bool = False
    """True once the user has closed the JazzPianoLab tip."""


def load_settings() -> AppSettings:
    """Load settings from *jptrainer.json*; return defaults on any failure.

    If only the pre-0.3.0 file exists, it is read and saved to the new place.
    """
    source = _SETTINGS_FILE
    if not source.exists():
        if not _LEGACY_SETTINGS_FILE.exists():
            log.debug("Settings file not found – using defaults (%s)", _SETTINGS_FILE)
            return AppSettings()
        source = _LEGACY_SETTINGS_FILE
    try:
        raw = json.loads(source.read_text(encoding="utf-8"))
        # Only keep recognised fields so old keys don't crash dataclass
        known = {f for f in AppSettings.__dataclass_fields__}
        filtered = {k: v for k, v in raw.items() if k in known}
        loaded = AppSettings(**filtered)
        loaded.octaves = max(1, min(7, loaded.octaves))
        loaded.polyphony = max(1, min(256, loaded.polyphony))
        if source is not _SETTINGS_FILE:
            log.info("Moving settings from %s to %s", source, _SETTINGS_FILE)
            save_settings(loaded)
        return loaded
    except Exception:
        log.exception("Failed to load settings from %s – using defaults", source)
        return AppSettings()


def save_settings(s: AppSettings) -> None:
    """Persist *s* to *jptrainer.json*."""
    try:
        _SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        _SETTINGS_FILE.write_text(json.dumps(asdict(s), indent=2), encoding="utf-8")
        log.debug("Settings saved to %s", _SETTINGS_FILE)
    except Exception:
        log.exception("Failed to save settings to %s", _SETTINGS_FILE)
