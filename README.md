# Jazz Piano Trainer

> 🎹 **Want more than modes and chords?** [**JazzPianoLab**](https://jazzpianolab.app/s/4p7ZtR) is the full desktop app by the same author: guided courses, ear training, practice drills and advanced chord identification. **[Get it at jazzpianolab.app →](https://jazzpianolab.app/s/4p7ZtR)**

A desktop application to help you learn jazz piano **modes** and **chords** using your MIDI keyboard.  
Press **NEXT** to get a question, play the notes on your keyboard, and the app reveals the answer automatically once you hit all the right keys.  
Or just play: the app names every **chord** and **interval** you play, live, with its notes and degrees.

[<img alt="Jazz Piano Trainer preview" src="https://raw.githubusercontent.com/2CoderOK/jp-trainer/main/assets/jptrainer_preview.png" />](https://www.youtube.com/watch?v=WCQai649s_Q)

> Watch the walkthrough video: <https://www.youtube.com/watch?v=WCQai649s_Q>

---

## Features

- **Modes & Chords** — randomised questions covering all 12 keys, 7 modes, and a curated set of jazz chords
- **Chord identification** — play anything and the app names it live: 30 common chords (triads, 7ths, 6ths, 9ths, 11ths, 13ths, altered dominants), inversions as slash chords, with the notes and chord degrees (e.g. *R b3 5 b7*) underneath. Add your own chords in `my_chords.json`
- **Interval identification** — play two keys to see the interval, from *Minor 2nd* to *Octave*
- **MIDI input** — connect one or more MIDI keyboards; correct notes light up teal, wrong notes coral on the virtual keyboard
- **Virtual piano keyboard** — resizable, scrollable, supports 1–7 octaves
- **Built-in sampler** — plays back audio samples for each note via [piano-sampler](https://github.com/2coderok/piano-sampler); can be disabled
- **Persistent settings** — MIDI ports, sampler options, and display preferences saved to `jptrainer.json` in your `.jptrainer` folder

---

## Dependencies

| Package | Purpose |
|---|---|
| [piano-sampler](https://github.com/2coderok/piano-sampler) | Audio sample playback engine (sister project) |
| [mido](https://mido.readthedocs.io/) + [python-rtmidi](https://spotlightkid.github.io/python-rtmidi/) | MIDI input handling |
| [pygame](https://www.pygame.org/) | Audio mixing |
| [Pillow](https://python-pillow.org/) | Image loading and keyboard scaling |
| tkinter (stdlib) | GUI framework |

---

## Installation

### With uv (recommended)

```bash
uv tool install jptrainer
jptrainer
```

### With pip

```bash
pip install jptrainer
jptrainer
```

---

## Usage

1. Launch the app — the virtual keyboard and dark-themed UI open automatically.
2. Open **⚙ Settings** (gear icon, top-right of the header) to:
   - Select which MIDI input port(s) to use
   - Configure the sampler (enable/disable, velocity, sustain, polyphony, sample path)
   - Set how many octaves to display (1–7)
3. Choose **MODES** or **CHORDS** from the mode selector in the header.
4. Click **▶ NEXT** — a question appears (e.g. *"G Dorian"*).
5. Play the required notes on your MIDI keyboard.  Correct notes light up **teal**, wrong ones **coral**; the answer reveals itself when all notes are played. After 10 seconds the answer is shown automatically.
6. Click **↺ REPLAY** to hear the audio example again.
7. Any time, play freely: **YOU'RE PLAYING** under the question shows the chord name (e.g. *Dm9*, *C/E*), its notes and degrees, or the interval when you play two keys.

---

## Settings file

Settings are saved to `jptrainer.json` in a `.jptrainer` folder in your home folder:

- Windows: `C:\Users\<you>\.jptrainer\jptrainer.json`
- macOS: `/Users/<you>/.jptrainer/jptrainer.json`
- Linux: `/home/<you>/.jptrainer/jptrainer.json`

The **ⓘ About** window has an **Open settings folder** link. Settings from versions before 0.3.0 are moved there automatically.

```json
{
  "midi_ports": ["Your MIDI Device"],
  "sampler_enabled": true,
  "ignore_velocity": true,
  "sustain": false,
  "polyphony": 32,
  "samples_path": "./piano_samples.zip",
  "octaves": 4,
  "debug": false
}
```

---

## Adding your own chords

The identifier knows 30 common chords; anything else shows the lowest note and *n.c.* (no chord), e.g. *C n.c.*. To teach it more, create `my_chords.json` in the same `.jptrainer` folder (ⓘ About → **Open settings folder**) and restart the app:

```json
{
  "maj7b5": [0, 4, 6, 11],
  "9#11":   [0, 4, 7, 10, 14, 18],
  "7alt":   [0, 4, 10, 13, 15, 20]
}
```

- The key is the name shown after the root (`"9#11"` → *C9#11*).
- The list is the chord's notes in semitones above the root: 0 root, 3 minor 3rd, 4 major 3rd, 7 5th, 10 minor 7th, 11 major 7th, 14 9th, 17 11th, 18 #11, 21 13th.
- A name that already exists (e.g. `"maj7"`) replaces the built-in one.
- Chords are also recognised without their 5th, and in any inversion.

---

## Related projects

- **[piano-sampler](https://github.com/2coderok/piano-sampler)** — the simple piano sampler used by this app
- **[JazzPianoLab](https://jazzpianolab.app/s/4p7ZtR)** — the full jazz piano learning app by the same author (see below)

---

## Next step: JazzPianoLab

[<img width="700px" alt="JazzPianoLab: courses, ear training, practice drills and chord library" src="https://jazzpianolab.app/static/assets/img/illustrations/jpl_image_5.jpg" />](https://jazzpianolab.app/s/4p7ZtR)

Jazz Piano Trainer covers the basics: modes and chords. **[JazzPianoLab](https://jazzpianolab.app/s/4p7ZtR)** is my larger desktop app (C++ / JUCE 8) and picks up where this one stops:

- 📚 **Courses and bootcamps** — guided lessons you play along with on your MIDI keyboard
- 👂 **Ear training and interactive practice** — drills that listen to what you play
- ⚡ **Advanced chord identification** — names complex jazz voicings with editable chord profiles
- 🎼 **Chord library** — browse voicings and hear them
- 🎹 **VST3 instruments** and a **built-in MIDI recorder**

**[⬇ Download JazzPianoLab →](https://jazzpianolab.app/s/4p7ZtR)**

This MIT project stays here and keeps working; JazzPianoLab is where new features go.
