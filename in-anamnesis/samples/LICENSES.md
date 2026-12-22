# Sample Library Licenses & Attribution (`samples/`)

> **Note:** Pre-built `.wav` multisample files (including both the open-licensed instrumental folders and the commercial Soundiron Olympus Symphonic Choir library) are omitted from Git to keep this repository lightweight and respect commercial sample licenses. All seven movements render out of the box using Monochord's native synthesis engines; see [README.md](./README.md) for instructions on reconstructing the sample folders locally.

When constructed for the full sample-based recordings, audio samples in `samples/` are formatted as **48 kHz, 24-bit stereo PCM WAV (`pcm_s24le`)** and named in standard scientific pitch notation (`C4 = MIDI 60 = 261.6256 Hz`), calibrated to **`< 0.2 cents` exact 12-TET (`A4 = 440.000 Hz`)** so microtonal harmonic-series slides (`-13.7 c` 5th partial, `-31.2 c` 7th partial, `+51.3 c` 11th partial, `-21.5 c` syntonic comma) lock into beatless acoustic consonance.

---

## 1. Upstream Source Repositories & Licenses

| Source ID | Library / Dataset Name | Upstream URL | License | Attribution & Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Soundiron Olympus** | *Soundiron Olympus Symphonic Choir* (Mars Symphonic Men's Choir + Venus Symphonic Women's Choir + 8 Soloists) | `https://soundiron.com/products/olympus-symphonic-choir` | **Commercial Licensed Library (Non-Redistributable)** | Soundiron LLC (recorded at Montclair Presbyterian Chapel). Used for the vocal consort and choral impulse responses in the published recording; omitted from this repository (replaced automatically by Monochord's native `formant` vocal engine). |
| **Salamander V3** | *Salamander Grand Piano V3* (48 kHz / 24-bit Yamaha C5, 16 velocity layers) | `https://github.com/sfzinstruments/SalamanderGrandPiano` · `https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html` | **CC BY 3.0** (`https://creativecommons.org/licenses/by/3.0/`) | Alexander Holm (recordings) & `sfzinstruments` / FreePats. Modified: Railsback stretch removed (`< 0.2 c` calibration across `F0–C8`), Blüthner Golden-Tone soundboard voicing & Patent Aliquot 4th-string resonance applied (same build recipe as `preludes-spectral/samples/build_piano_library.py`). |
| **VCSL** | *Versilian Community Sample Library* (`Steinway Model B`, `Pipe Organ`, `Renaissance Organ`, `Tubular Bells 1/2`, `Hand Chimes`, `Vibraphone`, `Timpani 1`, `Bass Drum 1/2`, `Frame Drum`, `Gong 1`, `Suspended Cymbal 1/2`, `Snare Drum, Rope Tension`, `Woodblock`, `Claves`, `Slit Drum`, `Anvil`, `Brake Drum`, `Triangle`, `Hand Bells, Nepalese`, `Wine Glasses/Sustains/Slow`) | `https://github.com/sgossner/VCSL` | **CC0 1.0 Universal (Public Domain)** (`https://creativecommons.org/publicdomain/zero/1.0/`) | Sam Gossner / Versilian Studios LLC & contributors (no attribution required; credited for provenance). |
| **VSCO-2-CE** | *Versilian Studios Chamber Orchestra 2 — Community Edition* (`NepaleseBells`, `Gong`, `Clash` cymbals) | `https://github.com/sgossner/VSCO-2-CE` | **CC0 1.0 Universal (Public Domain)** (`https://creativecommons.org/publicdomain/zero/1.0/`) | Sam Gossner / Versilian Studios LLC (no attribution required; credited for provenance). |
| **JAMBATI** | *JAMBATI Studio Acoustic Archive: Hand-Forged Nepalese Singing Bowls (48 kHz WAV Samples)* | `https://archive.org/details/jambati-studio-acoustic-archive-singing-bowls` | **CC BY 4.0** (`https://creativecommons.org/licenses/by/4.0/`) | JAMBATI / Dmytro Hontarenko (Kathmandu hand-forged bronze bowls). Modified: pitch-calibrated to 12-TET root centres (`A#2–E7`) and split into struck (`_f`) and sustained rim-bloom (`_p`) layers. |
| **Wikimedia Bowls** | *The sound of a singing bowl.wav* (`661.8 Hz E5`), *SingingBowl1.ogg* (struck), *SingingBowl2.ogg* (rubbed/rimmed) | `https://commons.wikimedia.org/wiki/File:The_sound_of_a_singing_bowl.wav` · `File:SingingBowl1.ogg` · `File:SingingBowl2.ogg` | **CC BY 4.0** (`Valera N. Trubin`) & **Public Domain** (`BambooBeast`) | Valera N. Trubin (CC BY 4.0; pitch-calibrated to 48 kHz / 24-bit WAV) & BambooBeast (Public Domain). |

---

## 2. Suite Root `samples/` Inventory

| Folder | Description | Pitch Range | Root Pitches | Layers | Files |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `samples/piano/` | **Blüthner-Voiced Spectral Concert Grand** (`< 0.2 c` Railsback-de-stretched Salamander V3 + VCSL Steinway B, Aliquot treble `G#4–C8`) | `F0–C8` (`MIDI 17–108`) | 61 roots (`max_gap = 2 st`) | `pp`, `p`, `mf`, `f` | 244 WAVs |
| `samples/piano_una_corda/` | **Blüthner *Una Corda* (Soft Pedal)** (softened felt hammer contour + Aliquot shimmer) | `F0–C8` (`MIDI 17–108`) | 61 roots (`max_gap = 2 st`) | `pp`, `p` | 122 WAVs |
| `samples/piano_resonance/` | **Sympathetic Open-String Soundboard Bloom** (steady-looped unstruck string resonance) | `F0–C7` (`MIDI 17–96`) | 28 roots (`max_gap = 3 st`) | single | 28 WAVs |
| `samples/Olympus Symphonic Choir - Samples/` | **Soundiron Olympus Symphonic Choir (Mars + Venus + 8 Soloists)** (commercial library; indexed & pitch-calibrated via `samples/olympus_index.json` and `samples/olympus_maps/`) | `D2–C6` (`MIDI 38–84`, soloists & choir) | Whole-tone (`max_gap = 2 st`) | `p`/`f` attacks, `smpl`-looped sustains, Latin/Slavonic/Gregorian words, syllables, releases, trills, drones, whispers, FX, musical IRs | 41,666 WAVs |
| `samples/singing_bowls/` | **Hand-Forged Nepalese & Tibetan Bronze Singing Bowls** (`_f` = mallet-struck JAMBATI/Tibetan bowls & Nepalese bells; `_p` = rim-rubbed Tibetan & JAMBATI bronze bloom) | `A#2–E7` (`MIDI 46–100`) | 20 roots (`max_gap = 3 st`) | `p` (rubbed), `f` (struck) | 40 WAVs |
| `samples/organ/` | **Pipe & Renaissance Positive Organ** (VCSL `Pipe Organ` Quiet/Loud/Pedal + `Renaissance Organ` 8'/Full, CC0 1.0, scientific pitch `C1–C6` calibrated to `< 0.1 c`, `15.0 s` sustain) | `C1–C6` (`MIDI 24–84`) | 31 roots (`max_gap = 2 st`) | `p` (8' flute), `mf` (positive), `f` (plenum) | 93 WAVs |
| `samples/tubular_bells/` | **Orchestral Tubular Bells & Cathedral Chimes** (VCSL `Tubular Bells 1` & `2`, CC0 1.0, mode-4 strike pitch calibrated to `< 0.2 c` across `C3–F5`) | `C3–F5` (`MIDI 48–77`) | 24 roots | `p`, `mf`, `f` | 72 WAVs |
| `samples/hand_chimes/` | **Liturgical Hand Chimes / Handbells** (VCSL `Hand Chimes`, CC0 1.0, scientific pitch `C3–C7` calibrated to `< 0.2 c`) | `C3–C7` (`MIDI 48–96`) | 25 roots | single | 25 WAVs |
| `samples/vibraphone/` | **Concert Vibraphone** (VCSL `Vibraphone` Soft & Hard Mallets, CC0 1.0, scientific pitch `F3–E6` calibrated) | `F3–E6` (`MIDI 53–88`) | 11 roots | `p`, `mf`, `f` | 33 WAVs |
| `samples/vibraphone_bowed/` | **Bowed Vibraphone** (VCSL `Vibraphone/Bowed`, CC0 1.0, eerie metallic sustain `A3–E6`, calibrated) | `A3–E6` (`MIDI 57–88`) | 6 roots | single | 6 WAVs |
| `samples/timpani/` | **Orchestral Timpani Hits** (VCSL `Timpani 1`, CC0 1.0, kettledrum harmonic-mode pitch-calibrated + soxr-tuned `D2`) | `D2–F#3` (`MIDI 38–54`) | 6 roots (`D2, F#2, B2, C#3, E3, F#3`) | `p`, `mf`, `f` | 18 WAVs |
| `samples/timpani_rolls/` | **Orchestral Timpani Rolls** (VCSL `Timpani 1/Roll`, CC0 1.0, loopable pitch-calibrated rolls + `D2`) | `D2–F#3` (`MIDI 38–54`) | 6 roots (`D2, F#2, B2, C#3, E3, F#3`) | `p`, `f` | 12 WAVs |
| `samples/bass_drum/` | **Concert Bass Drum / Gran Cassa** (VCSL `Bass Drum 1` & `Bass Drum 2`, CC0 1.0 — hits, deep strokes, rolls & crescendos) | Unpitched | — | `pp`–`ff`, rolls, cresc | 12 WAVs |
| `samples/frame_drum/` | **Ancient Frame Drum / Tympanon** (VCSL `Frame Drum`, CC0 1.0 — large & small open, muted & hand strokes) | Unpitched | — | `p`, `f`, muted, hand | 10 WAVs |
| `samples/tam_tam/` | **Orchestral Tam-Tam / Gong** (VCSL `Gong 1` + VSCO-2-CE `Gong`, CC0 1.0 — hits, rolls & scrapes) | Unpitched | — | `pp`–`ff`, rolls, scrapes | 9 WAVs |
| `samples/cymbals/` | **Suspended & Clash Cymbals** (VCSL `Suspended Cymbal 1/2` + VSCO-2-CE `Clash`, CC0 1.0 — hits, bells, swells, rolls, bowed & scrapes) | Unpitched | — | `pp`–`ff`, swells, bowed | 17 WAVs |
| `samples/rope_snare/` | **Historical Rope-Tension Drum / Renaissance Tabor** (VCSL `Snare Drum, Rope Tension`, CC0 1.0 — snare-off tabor, low field drum & high snare) | Unpitched | — | `p`, `mf`, `f` | 9 WAVs |
| `samples/wood_perc/` | **Wooden Idiophones** (VCSL `Woodblock`, `Claves`, `Slit Drum`, CC0 1.0 — crisp wooden clockwork & monad ticks) | Unpitched | — | `pp`–`f` | 12 WAVs |
| `samples/iron_perc/` | **Cold Iron & Metallic Percussion** (VCSL `Anvil`, `Brake Drum` incl. bowed, `Triangle`, CC0 1.0) | Unpitched | — | `p`–`f`, bowed, muted | 12 WAVs |
