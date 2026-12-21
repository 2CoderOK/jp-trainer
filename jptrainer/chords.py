"""chords.py – Identify the chord being played from the notes held down.

Built-in chords cover the ~30 most common ones. Users can add their own in
*my_chords.json* in the app folder (~/.jptrainer), for example::

    {
      "maj7b5": [0, 4, 6, 11],
      "7alt":   [0, 4, 10, 13, 15, 20]
    }

Each value lists the notes as semitones above the root (0 = root, 4 = major
third, 7 = fifth, 10 = minor seventh, 14 = ninth…). A name that matches a
built-in chord replaces it.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .settings import APP_DIR
from .theory import SCALES

log = logging.getLogger(__name__)

USER_CHORDS_FILE = APP_DIR / "my_chords.json"

NOTE_NAMES: List[str] = [SCALES[i] for i in range(12)]

# Name suffix → semitones above the root. Order matters only for ties:
# earlier entries win when two chords fit the same notes equally well.
BUILTIN_CHORDS: Dict[str, List[int]] = {
    # Triads
    "": [0, 4, 7],
    "m": [0, 3, 7],
    "dim": [0, 3, 6],
    "aug": [0, 4, 8],
    "sus2": [0, 2, 7],
    "sus4": [0, 5, 7],
    # Seventh chords
    "maj7": [0, 4, 7, 11],
    "m7": [0, 3, 7, 10],
    "7": [0, 4, 7, 10],
    "m7b5": [0, 3, 6, 10],
    "dim7": [0, 3, 6, 9],
    "m(maj7)": [0, 3, 7, 11],
    "7sus4": [0, 5, 7, 10],
    "7b5": [0, 4, 6, 10],
    "7#5": [0, 4, 8, 10],
    "maj7#5": [0, 4, 8, 11],
    # Sixth chords
    "6": [0, 4, 7, 9],
    "m6": [0, 3, 7, 9],
    "6/9": [0, 4, 7, 9, 14],
    # Added notes
    "add9": [0, 4, 7, 14],
    "m(add9)": [0, 3, 7, 14],
    # Extended and altered
    "maj9": [0, 4, 7, 11, 14],
    "m9": [0, 3, 7, 10, 14],
    "9": [0, 4, 7, 10, 14],
    "7b9": [0, 4, 7, 10, 13],
    "7#9": [0, 4, 7, 10, 15],
    "7#11": [0, 4, 7, 10, 18],
    "maj7#11": [0, 4, 7, 11, 18],
    "m11": [0, 3, 7, 10, 14, 17],
    "13": [0, 4, 7, 10, 14, 21],
}

INTERVAL_NAMES: List[str] = [
    "Unison",
    "Minor 2nd",
    "Major 2nd",
    "Minor 3rd",
    "Major 3rd",
    "Perfect 4th",
    "Tritone",
    "Perfect 5th",
    "Minor 6th",
    "Major 6th",
    "Minor 7th",
    "Major 7th",
    "Octave",
]

# Semitones above the root → degree label shown under the chord name.
DEGREE_LABELS: Dict[int, str] = {
    0: "R", 1: "b9", 2: "2", 3: "b3", 4: "3", 5: "4", 6: "b5", 7: "5", 8: "#5",
    9: "6", 10: "b7", 11: "7", 13: "b9", 14: "9", 15: "#9", 17: "11", 18: "#11",
    20: "b13", 21: "13",
}

_FIFTH = 7


@dataclass(frozen=True)
class ChordMatch:
    root: int  # pitch class 0-11
    suffix: str
    bass: int  # pitch class of the lowest note
    no_fifth: bool = False
    intervals: tuple = ()  # the chord's semitones above the root, as defined

    @property
    def degrees(self) -> str:
        """Chord tones from the root, e.g. 'R b3 5 b7' (5 left out if not played)."""
        ivs = [i for i in self.intervals if not (self.no_fifth and i == _FIFTH)]
        is_dim7 = {3, 6, 9} <= set(ivs) and 10 not in ivs
        labels = []
        for i in ivs:
            if i == 9 and is_dim7:
                labels.append("bb7")
            else:
                labels.append(DEGREE_LABELS.get(i, str(i)))
        return " ".join(labels)

    @property
    def name(self) -> str:
        text = NOTE_NAMES[self.root] + self.suffix
        if self.bass != self.root:
            text += "/" + NOTE_NAMES[self.bass]
        return text


def load_user_chords(path: Path = USER_CHORDS_FILE) -> Dict[str, List[int]]:
    """Read *my_chords.json*; skip entries that aren't a list of whole numbers."""
    if not path.exists():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        log.exception("Failed to read user chords from %s", path)
        return {}
    if not isinstance(raw, dict):
        log.warning("%s must contain an object of name: [semitones]", path)
        return {}
    chords: Dict[str, List[int]] = {}
    for name, intervals in raw.items():
        ok = (
            isinstance(name, str)
            and isinstance(intervals, list)
            and intervals
            and all(isinstance(i, int) and not isinstance(i, bool) for i in intervals)
        )
        if not ok:
            log.warning("Skipping user chord %r: expected a list of semitones", name)
            continue
        chords[name] = sorted(set([0] + [int(i) for i in intervals]))
    if chords:
        log.info("Loaded %d user chord(s) from %s", len(chords), path)
    return chords


class ChordIdentifier:
    """Names the chord formed by a set of MIDI notes."""

    def __init__(self, extra: Optional[Dict[str, List[int]]] = None) -> None:
        extra = extra or {}
        # User chords first, so they win ties; same name replaces the built-in.
        merged: Dict[str, List[int]] = dict(extra)
        for name, intervals in BUILTIN_CHORDS.items():
            merged.setdefault(name, intervals)
        self._shapes = [
            (name, frozenset(i % 12 for i in intervals), tuple(intervals))
            for name, intervals in merged.items()
        ]

    def identify(self, midi_notes: Iterable[int]) -> Optional[ChordMatch]:
        """Return the best chord for the notes, or None if nothing fits.

        Prefers, in order: all chord tones with the root in the bass; the same
        without the 5th (common in jazz voicings); a slash chord; a slash chord
        without the 5th.
        """
        notes = sorted(set(midi_notes))
        pcs = frozenset(n % 12 for n in notes)
        if len(pcs) < 3:
            return None
        bass = notes[0] % 12

        best: Optional[tuple] = None
        for order, (suffix, shape, intervals) in enumerate(self._shapes):
            variants = [(shape, False)]
            if _FIFTH in shape and len(shape) >= 4:
                variants.append((shape - {_FIFTH}, True))
            for variant, no_fifth in variants:
                if len(variant) != len(pcs):
                    continue
                for root in pcs:
                    if frozenset((root + i) % 12 for i in variant) != pcs:
                        continue
                    rank = (root != bass) * 2 + no_fifth
                    key = (rank, order)
                    if best is None or key < best[0]:
                        best = (key, ChordMatch(root, suffix, bass, no_fifth, intervals))
        return best[1] if best else None


def note_names(midi_notes: Sequence[int]) -> str:
    """Names of the distinct notes, lowest first, e.g. 'C E G B'."""
    seen: List[int] = []
    for n in sorted(midi_notes):
        if n % 12 not in seen:
            seen.append(n % 12)
    return " ".join(NOTE_NAMES[pc] for pc in seen)


def interval_name(low: int, high: int) -> str:
    """Name of the interval between two keys; wider than an octave counts as within one."""
    d = abs(high - low)
    if d > 12:
        d %= 12
        if d == 0:
            d = 12
    return INTERVAL_NAMES[d]


def describe(identifier: ChordIdentifier, midi_notes: Sequence[int]) -> Tuple[str, str]:
    """(headline, detail) for the UI.

    Two keys → interval name and the two notes. Three or more → chord name,
    and under it the notes and the chord's degrees, e.g. ('Cm7', 'C Eb G Bb\nR b3 5 b7').
    """
    notes = sorted(set(midi_notes))
    names = note_names(notes)
    if len(notes) < 2:
        return "", names
    if len(notes) == 2:
        return interval_name(notes[0], notes[1]), names
    pcs = {n % 12 for n in notes}
    if len(pcs) == 1:
        return "Octave", names
    if len(pcs) == 2:
        # e.g. C3 C4 G4: the interval above the bass note
        bass = notes[0] % 12
        other = next(pc for pc in pcs if pc != bass)
        return INTERVAL_NAMES[(other - bass) % 12], names
    match = identifier.identify(notes)
    if match is None:
        # Unknown chord: lowest note + "n.c." (no chord)
        return f"{NOTE_NAMES[notes[0] % 12]} n.c.", names
    return match.name, f"{names}\n{match.degrees}"
