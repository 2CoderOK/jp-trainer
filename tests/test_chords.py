"""Tests for jptrainer.chords – live chord identification."""

import json

import pytest

from jptrainer.chords import (
    BUILTIN_CHORDS,
    ChordIdentifier,
    describe,
    load_user_chords,
    note_names,
)

C4 = 60


def notes(*names_and_octaves):
    """Helper: midi numbers from semitone offsets above C4."""
    return [C4 + n for n in names_and_octaves]


@pytest.fixture
def ident():
    return ChordIdentifier()


class TestBuiltins:
    def test_about_thirty_chords(self):
        assert 20 <= len(BUILTIN_CHORDS) <= 30

    @pytest.mark.parametrize("suffix", list(BUILTIN_CHORDS))
    def test_every_builtin_found_in_root_position(self, ident, suffix):
        # D root, all tones; spread over octaves as given
        midi = [62 + i for i in BUILTIN_CHORDS[suffix]]
        match = ident.identify(midi)
        assert match is not None
        assert match.root == 2
        # A symmetric or same-notes chord may legitimately get another name,
        # but never a slash chord when the root is in the bass.
        assert match.bass == match.root


class TestIdentify:
    @pytest.mark.parametrize(
        "offsets,expected",
        [
            ((0, 4, 7), "C"),
            ((0, 3, 7), "Cm"),
            ((0, 4, 7, 11), "Cmaj7"),
            ((0, 3, 7, 10), "Cm7"),
            ((0, 4, 7, 10), "C7"),
            ((0, 3, 6, 10), "Cm7b5"),
            ((0, 3, 6, 9), "Cdim7"),
            ((0, 4, 7, 9), "C6"),
            ((9, 12, 16, 19), "Am7"),  # same notes as C6, A in the bass
            ((2, 5, 9, 12, 16), "Dm9"),
            ((7, 11, 17, 21, 28), "G13"),  # G B F A E: 13 without the 5th
            ((0, 4, 10, 14), "C9"),  # no 5th
        ],
    )
    def test_names(self, ident, offsets, expected):
        assert ident.identify(notes(*offsets)).name == expected

    def test_slash_chord_for_inversion(self, ident):
        # E G C = C major, first inversion
        assert ident.identify(notes(4, 7, 12)).name == "C/E"

    def test_order_and_octaves_do_not_matter(self, ident):
        assert ident.identify([48, 76, 67, 59]).name == "Cmaj7"

    def test_fewer_than_three_notes_is_none(self, ident):
        assert ident.identify(notes(0, 4)) is None
        assert ident.identify(notes(0, 12, 24)) is None

    def test_cluster_is_none(self, ident):
        assert ident.identify(notes(0, 1, 2)) is None


class TestDescribe:
    def test_empty_and_single(self, ident):
        assert describe(ident, []) == ("", "")
        assert describe(ident, [60]) == ("", "C")

    @pytest.mark.parametrize(
        "pair,expected",
        [
            ((60, 61), "Minor 2nd"),
            ((60, 64), "Major 3rd"),
            ((60, 66), "Tritone"),
            ((60, 67), "Perfect 5th"),
            ((60, 71), "Major 7th"),
            ((60, 72), "Octave"),
            ((64, 60), "Major 3rd"),  # order doesn't matter
            ((60, 76), "Major 3rd"),  # a 10th is named within the octave
            ((48, 72), "Octave"),  # two octaves
        ],
    )
    def test_interval_by_key_distance(self, ident, pair, expected):
        assert describe(ident, list(pair))[0] == expected

    def test_interval_detail_is_note_names(self, ident):
        assert describe(ident, [60, 67]) == ("Perfect 5th", "C G")

    def test_doubled_interval_named_from_bass(self, ident):
        assert describe(ident, notes(0, 7, 12))[0] == "Perfect 5th"
        assert describe(ident, [48, 60, 72])[0] == "Octave"

    def test_chord_detail_has_notes_and_degrees(self, ident):
        assert describe(ident, notes(0, 3, 7, 10)) == ("Cm7", "C Eb G Bb\nR b3 5 b7")

    def test_degrees_without_fifth(self, ident):
        assert describe(ident, notes(0, 4, 10, 14))[1].endswith("R 3 b7 9")

    def test_degrees_dim7(self, ident):
        assert ident.identify(notes(0, 3, 6, 9)).degrees == "R b3 b5 bb7"

    def test_degrees_inversion_uses_chord_root(self, ident):
        assert describe(ident, notes(4, 7, 12)) == ("C/E", "E G C\nR 3 5")

    def test_unknown(self, ident):
        assert describe(ident, notes(0, 1, 2)) == ("C n.c.", "C C# D")
        assert describe(ident, [62, 61, 72, 60])[0] == "C n.c."  # lowest note named

    def test_note_names_lowest_first(self):
        assert note_names([67, 60, 64, 72]) == "C E G"


class TestUserChords:
    def test_missing_file(self, tmp_path):
        assert load_user_chords(tmp_path / "nope.json") == {}

    def test_load_and_use(self, tmp_path):
        p = tmp_path / "my_chords.json"
        p.write_text(json.dumps({"maj7b5": [0, 4, 6, 11]}), encoding="utf-8")
        ident = ChordIdentifier(load_user_chords(p))
        assert ident.identify(notes(0, 4, 6, 11)).name == "Cmaj7b5"

    def test_root_added_when_missing(self, tmp_path):
        p = tmp_path / "my_chords.json"
        p.write_text(json.dumps({"x": [4, 7]}), encoding="utf-8")
        assert load_user_chords(p) == {"x": [0, 4, 7]}

    def test_user_chord_wins_ties(self, tmp_path):
        ident = ChordIdentifier({"Δ7": [0, 4, 7, 11]})
        assert ident.identify(notes(0, 4, 7, 11)).name == "CΔ7"

    def test_bad_entries_skipped(self, tmp_path):
        p = tmp_path / "my_chords.json"
        p.write_text(
            json.dumps({"ok": [0, 4, 8], "bad": "0 4 7", "empty": [], "flt": [0, 3.5]}),
            encoding="utf-8",
        )
        assert load_user_chords(p) == {"ok": [0, 4, 8]}

    def test_invalid_json(self, tmp_path):
        p = tmp_path / "my_chords.json"
        p.write_text("{not json", encoding="utf-8")
        assert load_user_chords(p) == {}
