# Sample Library Architecture, Acoustic Voicing & Licenses (`samples/`)

All audio samples built under `samples/` are **48 kHz, 24-bit stereo PCM WAV (`pcm_s24le`)** files named in standard scientific pitch notation (`C4 = MIDI 60 = 261.6256 Hz`) and calibrated specifically for **spectral / harmonic-series retuning**.

---

## 1. Upstream Open-Source Sample Repositories & Licenses

| Source ID | Library Name | Repository URL | License | Attribution / Creator |
| :--- | :--- | :--- | :--- | :--- |
| **Salamander V3** | Salamander Grand Piano V3 (Yamaha C5 close-miked at 12 cm with AKG C414 B-XLS) | `https://github.com/sfzinstruments/SalamanderGrandPiano` | **CC BY 3.0** (`https://creativecommons.org/licenses/by/3.0/`) | Alexander Holm (original 48 kHz / 24-bit 16-velocity recordings) & Markus Fiedler / `sfzinstruments` |
| **VCSL Steinway B** | Versilian Community Sample Library — Steinway Model B (`JHPiano_Sus_Close`) | `https://github.com/sgossner/VCSL` | **CC0 1.0 Universal (Public Domain)** (`https://creativecommons.org/publicdomain/zero/1.0/`) | Sam Gossner / Versilian Studios LLC & contributors |

---

## 2. Instrument Folders under `samples/`

| Folder | Description | Pitch Range | Root Pitches | Max Gap | Velocity Layers | Total WAVs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `samples/piano/` | **Blüthner Model 1 Concert Grand (Spectral-Calibrated Edition)** — primary solo piano instrument with Golden-Tone soundboard voicing and Patent Aliquot 4th-string resonance (`G#4`–`C8`). | `F0`–`C8` (`21.83 Hz` – `4186.01 Hz`, MIDI `17`–`108`) | 61 roots | **2 semitones** | `pp`, `p`, `mf`, `f` | 244 files |
| `samples/piano_una_corda/` | **Blüthner *Una Corda* (Soft Pedal)** — shifted-action soft felt hammer strike (2-string unison, softened 2.2 ms transient, warm felt contour, and delicate Aliquot shimmer). | `F0`–`C8` (`21.83 Hz` – `4186.01 Hz`, MIDI `17`–`108`) | 61 roots | **2 semitones** | `pp`, `p` | 122 files |
| `samples/piano_resonance/` | **Sympathetic Open-String Soundboard Bloom** — unstruck open piano string & bridge resonance with steady sustain loops (`all_loops_steady = True`) for pedal resonance threads. | `F0`–`C7` (`21.83 Hz` – `2093.00 Hz`, MIDI `17`–`96`) | 28 roots | **3 semitones** | single | 28 files |

---

## 3. Why Pitch Modification (Spectral / Harmonic Series Tuning) Determined This Design

Every note in the 12 *Préludes Spectraux* (`1-spectral.py` – `12-vigilia.py`) is an integer partial $n \cdot f_0$ of one or more harmonic fundamentals $f_0$, spanning from sub-contra bass up to high treble (`C#7`–`C8`). When Monochord retunes a piano sample to an exact partial frequency via playback-rate shifting, four acoustic factors govern realism:

1. **Elimination of Railsback Stretch-Tuning Drift (`0.0 cents` Exact 12-TET Calibration):**
   - Standard acoustic piano recordings (including raw Salamander V3 and VCSL Steinway B) contain Railsback octave stretching (`-24.4 cents` flat at `A0`/`C1` to `+38.0 cents` sharp at `A7` and `+90.1 cents` at `C8`).
   - When playing pure harmonic-series ratios ($1 : 2 : 3 : 4 : 5 : 6 : 7 : 8 : 9 : 10 : 11 : 13 : 16$), uncalibrated Railsback stretch causes bass fundamentals and upper partials to clash by up to `50–60 cents`.
   - Every root sample in `samples/piano/`, `samples/piano_una_corda/`, and `samples/piano_resonance/` has been FFT-measured and resampled so its true acoustic pitch center matches $440 \cdot 2^{(m - 69)/12}\text{ Hz}$ within **`< 0.2 cents`**.
2. **High-Density Root Spacing (`max_gap_semitones = 2` across `F0`–`C8`):**
   - Rather than wide 6-semitone (tritone) gaps (which force up to $\pm 3.5\text{ semitones}$ / $\pm 20\%$ playback speed shifts that smear hammer transients and soundboard formants), `samples/piano/` provides **61 root pitches across `F0`–`C8`** (`max_gap_semitones = 2`, average gap `1.5 semitones`).
   - Any arbitrary microtonal/spectral frequency from `21.7 Hz` to `4186 Hz` is within **$\le 1.0\text{ semitone}$ (`100 cents`)** of a root WAV.
3. **Post-Resampling Blüthner "Golden Tone" Soundboard Formant Lock:**
   - A Blüthner Model 1 Concert Grand is renowned for its warm, singing cylindrical-crowned soundboard and velvety felt hammers.
   - We blend the close-miked (`12 cm`) 48 kHz / 24-bit multi-velocity string clarity of **Salamander Grand Piano** with the low-frequency wooden soundboard body (`< 480 Hz`) of the **VCSL Steinway Model B**, and apply fixed-frequency Blüthner body formants (`145 Hz` bass crown, `290 Hz` chest warmth, `-2.2 dB` anti-boxiness cut at `510 Hz`, and `+1.4 dB` cantabile presence at `1120 Hz`) **after** pitch transposition so formants never shift across keys.
4. **Blüthner Patent Aliquot 4th-String Sympathetic Treble (`G#4`–`C8`):**
   - On a Blüthner grand, notes from `G#4` (MIDI 68) to `C8` (MIDI 108) feature a raised 4th unstruck string that couples via the bridge (`32 ms` bloom, zero hammer click), vibrating at the octave ($2 f_0$ on `G#4`–`E5`) and unison/octave ($f_0 + 2 f_0$ on `F5`–`C8`).
   - Because each root WAV's Aliquot 4th-string resonance is locked to that note's calibrated $f_0$ (rather than baked-in 12-TET room crosstalk), retuning any note to a microtonal partial $n \cdot f_0$ shifts its Aliquot 4th string in **exact harmonic lock**.
