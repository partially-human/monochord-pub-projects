# Sample Library Licenses & Attribution (`samples/`)

> **Note:** Pre-built `.wav` multisample files (~1.07 GB) are omitted from Git to keep the repository lightweight. All five movements render out of the box using Monochord's native synthesis engines; see [README.md](./README.md) for instructions on reconstructing the sample folders locally.

When constructed for the full sample-based recordings, audio samples in `samples/` are formatted as **48 kHz, 24-bit PCM WAV (`pcm_s24le`)** and named in standard scientific pitch notation (`C4 = MIDI 60 = 261.63 Hz`), verified by FFT / Harmonic Product Spectrum pitch analysis across 26 instrument folders (494 WAV files).

---

## 1. Upstream Source Repositories & Licenses

| Source ID | Library Name | Repository URL | License | Attribution / Maintainer |
| :--- | :--- | :--- | :--- | :--- |
| **VSCO-2-CE** | Versilian Studios Chamber Orchestra 2 — Community Edition | `https://github.com/sgossner/VSCO-2-CE` | **CC0 1.0 Universal (Public Domain)** (`https://creativecommons.org/publicdomain/zero/1.0/`) | Sam Gossner / Versilian Studios LLC (no attribution required; credited for provenance) |
| **VCSL** | Versilian Community Sample Library | `https://github.com/sgossner/VCSL` | **CC0 1.0 Universal (Public Domain)** (`https://creativecommons.org/publicdomain/zero/1.0/`) | Sam Gossner / Versilian Studios LLC & contributors (no attribution required; credited for provenance) |
| **SSO** | Sonatina Symphonic Orchestra | `https://github.com/peastman/sso` | **CC Sampling Plus 1.0** (`https://creativecommons.org/licenses/sampling+/1.0/`) | Mattias Westlund (original SSO compiler) & Peter Eastman (GitHub SFZ/WAV repository maintainer) |

---

## 2. Instrument Folder Inventory & Attribution

| # | Folder | Type | Upstream Source & Path | License | Concert Pitch Range (`C4 = 261.63 Hz`) | Layers / Files |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `violin/` | Native | **VSCO-2-CE** `Strings/Solo Violin/Arco Vib` | CC0 1.0 | `G3`–`A6` | `p`, `f` (28 files) |
| 2 | `violin_pizz/` | Native | **VSCO-2-CE** `Strings/Solo Violin/Pizz` (RR1) | CC0 1.0 | `G3`–`C7` | `p`, `f` (25 files) |
| 3 | `violin_harmonics/` | Native | **SSO** `Sonatina Symphonic Orchestra/Samples-looped/Violin` (`violin-hrm-*`) | CC Sampling+ 1.0 | `G5`–`C#7` | single (7 files) |
| 4a | `viola/` | Native | **VSCO-2-CE** `Strings/Viola Section/susvib` (`+1` octave from `C3=middle C` source labels) | CC0 1.0 | `C3`–`D6` | `p`, `f` (26 files) |
| 4b | `viola_pizz/` | Native | **VSCO-2-CE** `Strings/Viola Section/pizz` (`+1` octave from `C3=middle C` source labels) | CC0 1.0 | `C3`–`B5` | `p`, `f` (22 files) |
| 4c | `viola_harmonics/` | Native | **SSO** `Sonatina Symphonic Orchestra/Samples/Viola` (`viola-hrm-*`) | CC Sampling+ 1.0 | `F#3`–`F#5` | single (8 files) |
| 5 | `cello/` | Native | **VSCO-2-CE** `Strings/Cello Section/susvib` (`+1` octave from `C3=middle C` source labels) | CC0 1.0 | `C2`–`D5` | `p`, `f` (24 files) |
| 6 | `cello_pizz/` | Native | **VSCO-2-CE** `Strings/Cello Section/pizzT` (`+1` octave from `C3=middle C` source labels) | CC0 1.0 | `E2`–`C4` | `p`, `f` (14 files) |
| 7 | `cello_harmonics/` | Native | **SSO** `Sonatina Symphonic Orchestra/Samples/Celli` (`celli-hrm-*`) | CC Sampling+ 1.0 | `C3`–`F#4` | single (5 files) |
| 8 | `french_horn/` | Native | **VSCO-2-CE** `Brass/F Horn/sus` (`+1` octave from `C3=middle C` source labels) | CC0 1.0 | `A#2`–`C6` | `p`, `f` (20 files) |
| 9 | `bass_trombone/` | Native | **SSO** `Samples/Bass Trombone` (`E1`–`G3`, `mf`) + **VSCO-2-CE** `Brass/Tenor Trombone/sus` (`A#1`–`F2`, `p` & `f`) | CC Sampling+ 1.0 & CC0 1.0 | `E1`–`G3` | `p`, `mf`, `f` (14 files) |
| 10 | `piano/` | Native | **VCSL** `Chordophones/Zithers/Grand Piano, Steinway B/Sus` (`vl2_rr1` & `vl4_rr1`) | CC0 1.0 | `F#2`–`C5` | `p`, `f` (6 files) |
| 11 | `oud/` | **Stand-in** | **VCSL** `Chordophones/Composite Chordophones/Strumstick/Finger` (`D3`–`A5`) + `Folk Harp` (`C2`–`C3`, `C6`–`F#6`) | CC0 1.0 | `C2`–`F#6` | `p`, `f` (29 files) |
| 12 | `ney/` | **Stand-in** | **VCSL** `Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/Sustain` (`C3`–`D#6`, `mf`) + **VSCO-2-CE** `Woodwinds/Flute/susNV` (`C4`–`A6`, `p` & `f`) | CC0 1.0 | `C3`–`A6` | `p`, `mf`, `f` (27 files) |
| 13 | `kamancheh/` | **Stand-in** | **SSO** `Sonatina Symphonic Orchestra/Samples/Violin 2` (`violin_arco_non_vib_*` as `p`, `violin_arco_vib_*` as `f`, `+1` octave) | CC Sampling+ 1.0 | `C#4`–`G6` | `p`, `f` (22 files) |
| 14 | `daf/` | Native | **VCSL** `Membranophones/Struck Membranophones/Frame Drum` (`HDrumL_*` for `dum`, `HDrumS_HitMuted_*` for `tak`) | CC0 1.0 | `C2`–`A4` + `dum.wav`, `tak.wav` | `p`, `f` + named hits (14 files) |
| 15 | `guqin/` | **Stand-in** | **VCSL** `Chordophones/Zithers/Dan Tranh/Normal` (Asian plucked zither, `+1` octave + low `C2`, `F2`) | CC0 1.0 | `C2`–`B5` | `p`, `f` (34 files) |
| 16 | `sheng/` | **Stand-in** | **VCSL** `Aerophones/Free Aerophones/Harmonica-Hohner-Super64/Sustains/Normal` (`p`) & `Accented` (`f`, `+1` octave) | CC0 1.0 | `G3`–`G6` | `p`, `f` (20 files) |
| 17 | `shakuhachi/` | **Stand-in** | **VCSL** `Baroque Bass Recorder/SusVib` (`C3`–`G5`, `p`) + `Baroque Tenor Recorder/SusVib` (`C4`–`D#6`, `mf`) + **SSO** `Samples/Alto Flute` (`G3`–`E6`, `f`) | CC0 1.0 & CC Sampling+ 1.0 | `C3`–`E6` | `p`, `mf`, `f` (36 files) |
| 18 | `taiko/` | Native | **VSCO-2-CE** `VSCO 1 Percussion/drums/other/ethnic/giant` (`mallet`, `sticks`, `rimshot`) | CC0 1.0 | `C2`–`C3` (native `C2 = 65.4 Hz`) + `taiko_rim.wav` | `p`, `mf`, `f`, `ff` + named hit (8 files) |
| 19 | `singing_bowls/` | Native | **VCSL** `Idiophones/Struck Idiophones/Hand Bells, Nepalese` + **VSCO-2-CE** `Miscellania Raw/Misc 2/NepaleseBells` + **VCSL** `Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow` | CC0 1.0 | `C3`–`E7` | `p` (rubbed sustain), `f` (struck bell/bowl) (18 files) |
| 20a | `choir_vowels/` | Native | **SSO** `Sonatina Symphonic Orchestra/Samples/Chorus` (`chorus-male-*` `C3`–`F4`, `chorus-female-*` `G4`–`C6`) | CC Sampling+ 1.0 | `C3`–`C6` | `p` (`mm`), `mf` (`ooh`), `f` (`aah`) (39 files) |
| 20b | `choir_aah/` | Native | **SSO** `Sonatina Symphonic Orchestra/Samples/Chorus` (open vowel) | CC Sampling+ 1.0 | `C3`–`C6` | single (19 files) |
| 20c | `choir_ooh/` | Native | **SSO** `Sonatina Symphonic Orchestra/Samples/Chorus` (formant-shaped `ooh` vowel) | CC Sampling+ 1.0 | `C3`–`C6` | single (19 files) |
| 20d | `choir_mm/` | Native | **SSO** `Sonatina Symphonic Orchestra/Samples/Chorus` (formant-shaped closed `mm` hum) | CC Sampling+ 1.0 | `C3`–`F#4` | single (6 files) |
| 21 | `breath/` | **Stand-in** | **VSCO-2-CE** `Keys/Organ/Rode_Blower.wav` (acoustic wind/air recording shaped with vocal inhalation/exhalation formant envelopes) | CC0 1.0 | `D4`–`G4` | `p` (inhale), `f` (exhale) (4 files) |

---

## 3. Detailed Stand-In Notes

Where a direct open-licensed (`CC0` / `CC-BY`) chromatic multisample of a traditional instrument was not available in the upstream public-domain repositories, an acoustically matched open-licensed stand-in from **VCSL**, **VSCO-2-CE**, or **SSO** was selected:

1. **`oud/` (Stand-in: VCSL Fingered Strumstick Lute + Folk Harp Bass/Treble Extension)**
   - **Source**: `https://github.com/sgossner/VCSL/tree/master/Chordophones/Composite%20Chordophones/Strumstick/Finger` (`D3`–`A5`, `vl2` and `vl3`) and `https://github.com/sgossner/VCSL/tree/master/Chordophones/Composite%20Chordophones/Folk%20Harp` (`C2`–`C3` and `C6`–`F#6`).
   - **License**: CC0 1.0 Public Domain.
   - **Rationale**: Finger-plucked acoustic lute-family chordophone with warm, resonant wooden body attack and natural decay across `C2`–`F#6`.

2. **`ney/` (Stand-in: VCSL Wooden Baroque Tenor Recorder Non-Vibrato + VSCO-2-CE Solo Flute Non-Vibrato)**
   - **Source**: `https://github.com/sgossner/VCSL/tree/master/Aerophones/Edge-blown%20Aerophones/Baroque%20Tenor%20Recorder/Sustain` (`mf` layer, `C3`–`D#6`) and `https://github.com/sgossner/VSCO-2-CE/tree/master/Woodwinds/Flute/susNV` (`p` and `f` layers, `C4`–`A6`).
   - **License**: CC0 1.0 Public Domain.
   - **Rationale**: Combines a woody, breathy, non-vibrato edge-blown aerophone (`Baroque Tenor Recorder/Sustain`) with non-vibrato solo concert flute (`susNV`) for soft/loud dynamic layers.

3. **`kamancheh/` (Stand-in: SSO Solo Violin 2 Non-Vibrato & Vibrato)**
   - **Source**: `https://github.com/peastman/sso/tree/master/Sonatina%20Symphonic%20Orchestra/Samples/Violin%202` (`violin_arco_non_vib_*` mapped to `p` and `violin_arco_vib_*` mapped to `f`).
   - **License**: CC Sampling Plus 1.0 (Mattias Westlund).
   - **Rationale**: Intimate solo bowed string with expressive non-vibrato (`p`) and vibrato (`f`) articulations, distinct from the primary `violin/` patch (`VSCO-2-CE Solo Violin`).

4. **`guqin/` (Stand-in: VCSL Đàn tranh Asian Plucked Zither, Extended Down to `C2`)**
   - **Source**: `https://github.com/sgossner/VCSL/tree/master/Chordophones/Zithers/Dan%20Tranh/Normal` (`mf` mapped to `p`, `f` mapped to `f`, plus resampled `C2` and `F2` bass strings).
   - **License**: CC0 1.0 Public Domain.
   - **Rationale**: East Asian long plucked zither with clear pluck transients and long harmonic string resonance across `C2`–`B5`.

5. **`sheng/` (Stand-in: VCSL Hohner Super 64 Free-Reed Aerophone)**
   - **Source**: `https://github.com/sgossner/VCSL/tree/master/Aerophones/Free%20Aerophones/Harmonica-Hohner-Super64/Sustains`.
   - **License**: CC0 1.0 Public Domain.
   - **Rationale**: Acoustic metal free-reed aerophone sharing the exact sound-production mechanism of the sheng, with `Normal` (`p`) and `Accented` (`f`) dynamic layers.

6. **`shakuhachi/` (Stand-in: VCSL Wooden Baroque Bass & Tenor Recorders `SusVib` + SSO Alto Flute)**
   - **Source**: `https://github.com/sgossner/VCSL/tree/master/Aerophones/Edge-blown%20Aerophones/Baroque%20Bass%20Recorder/SusVib` (`p`), `Baroque Tenor Recorder/SusVib` (`mf`), and `https://github.com/peastman/sso/tree/master/Sonatina%20Symphonic%20Orchestra/Samples/Alto%20Flute` (`f`).
   - **License**: CC0 1.0 Public Domain & CC Sampling Plus 1.0.
   - **Rationale**: Combines warm, breathy, low-register wooden edge-blown flutes with expressive vibrato (`C3`–`E6`).

7. **`breath/` (Stand-in: VSCO-2-CE Acoustic Organ Wind Blower Shaped with Vocal Formant Filters)**
   - **Source**: `https://github.com/sgossner/VSCO-2-CE/blob/master/Keys/Organ/Rode_Blower.wav`.
   - **License**: CC0 1.0 Public Domain.
   - **Rationale**: Genuine acoustic wind/air turbulence recording filtered through human inhalation (`D4_p.wav`, `G4_p.wav`) and exhalation (`D4_f.wav`, `G4_f.wav`) vocal-tract formant bands.
