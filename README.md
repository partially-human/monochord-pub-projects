# Monochord Compositions

Three complete, multi-movement musical works written in Python for [**Monochord**](https://github.com/partially-human/monochord-daw) — a programmatic composition, microtonal tuning, and DSP synthesis environment.

---

## Projects

### 1. [`eleventh-harmonic/`](./eleventh-harmonic/) — *The Eleventh Harmonic* (~23 min)
**Listen:** [YouTube](https://youtu.be/W4xdPdbZ9-g)

A five-movement suite for a tri-polar ensemble (Western chamber orchestra & electromagnetic piano, Middle Eastern *takht* — oud, ney, kamancheh, daf — and East Asian chamber ensemble — guqin, sheng, shakuhachi, taiko, bronze bowls) exploring the acoustic tension between 12-tone equal temperament, modal microtonality, and the pure 11th overtone (`11/8`, 551.3 cents). Includes the author's vocals in Movement IV; in the sampled render, non-Western parts without public-domain chromatic multisamples are voiced from acoustically matched open-licensed stand-ins reshaped in Monochord (see [`eleventh-harmonic/samples/LICENSES.md`](./eleventh-harmonic/samples/LICENSES.md)).

- **Movement I (`mvt1_fault_lines/song.py`):** *Fault Lines & The Tempered Grid*
- **Movement II (`mvt2_glass_towers/song.py`):** *Glass Towers*
- **Movement III (`mvt3_algorithmic_mirror/song.py`):** *The Algorithmic Mirror*
- **Movement IV (`mvt4_the_clearing/song.py`):** *The Clearing*
- **Movement V (`mvt5_symbiosis/song.py`):** *Symbiosis (24-Partial Just Intonation)*

### 2. [`preludes-spectral/`](./preludes-spectral/) — *Risonanze: Romantic Preludes in Pure Harmonics* (~40 min)
**Listen:** [YouTube](https://youtu.be/7-rWJeCX1EI)

Twelve preludes for solo piano (`1-spectral.py` – `12-vigilia.py`) in a Romantic idiom where every pitch is an exact integer partial ($n \cdot f_0$, including the 7th, 11th, 13th, and 14th partials) of one to four simultaneous harmonic-series fundamentals, rendered on a Railsback-de-stretched (`< 0.2 cents`), spectral-calibrated grand piano library:

`1. Spectral` · `2. Innamorato` · `3. Capriccioso` · `4. Lamento` · `5. Eroica` · `6. Serenità` · `7. Malinconia` · `8. Tempestoso` · `9. Nostalgico` · `10. Lugubre` · `11. Toska` · `12. Vigilia`

### 3. [`in-anamnesis/`](./in-anamnesis/) — *In Anamnesis* (~33 min)
**Listen:** [YouTube](https://www.youtube.com/watch?v=nLxe_timIzo)

A seven-movement spectral-harmonic and contrapuntal suite for six-voice vocal consort, dual antiphonal spectral-calibrated grand pianos, pipe and positive organ, acoustic bell consort, singing bowls, mallets, and orchestral/world percussion — tracing the interplay between 12-tone equal temperament and beatless natural harmonic-series fields (`F_D`, `F_BB`, `F_G`, `F_A`, `F_FS`, `F_EB`, `F_E`, `F_C`).

- **Movement I (`mvt1_logos/song.py`):** *Logos*
- **Movement II (`mvt2_kykeon/song.py`):** *Kykeon*
- **Movement III (`mvt3_lux_aeterna/song.py`):** *Lux Aeterna*
- **Movement IV (`mvt4_clockmakers_cosmos/song.py`):** *Clockmaker's Cosmos*
- **Movement V (`mvt5_unchained_sun/song.py`):** *Unchained Sun*
- **Movement VI (`mvt6_meltdown/song.py`):** *Meltdown*
- **Movement VII (`mvt7_anamnesis/song.py`):** *Anamnesis*

---

## How These Were Made

These works were composed with [**Monochord**](https://github.com/partially-human/monochord-daw): an AI agent (an LLM) wrote the scores as Python scripts under the direction of the project's author, who wrote the briefs, listened to every render (the agent never hears the audio), gave revision notes, and chose the final takes (and sang on *The Eleventh Harmonic*, Movement IV). No generative audio model was used—every sound is either synthesised by Monochord's native Python/NumPy engine or played back from instrument samples. Given the same script and sample library, Monochord renders identical audio byte for byte.

---

## Quick Start (Render Immediately)

Every movement and prelude renders **out of the box** using Monochord's built-in DSP synthesizers and physical/modal resonators — no external sample downloads are required:

```bash
# Check timeline, polyphony, and audio loudness metrics
monochord check --audio eleventh-harmonic/mvt1_fault_lines/song.py

# Render a movement or prelude to WAV
monochord render eleventh-harmonic/mvt1_fault_lines/song.py
monochord render preludes-spectral/3-capriccioso.py
monochord render in-anamnesis/mvt1_logos/song.py
```

---

## Note on Sample Libraries & Published Recordings

To keep this repository lightweight (and respect commercial sample licenses), the multi-gigabyte `.wav` multisample libraries have been omitted from Git, while the compact vocal recordings used in *The Eleventh Harmonic*, Movement IV (`eleventh-harmonic/mvt4_the_clearing/audio/mvt4-vocal*.mp3`) are included.

- **Out-of-the-box behavior:** When `samples/` directories are absent or empty, [`eleventh-harmonic/palette.py`](./eleventh-harmonic/palette.py), [`preludes-spectral/lib/spectral_piano.py`](./preludes-spectral/lib/spectral_piano.py), and [`in-anamnesis/palette.py`](./in-anamnesis/palette.py) automatically synthesize all acoustic parts using Monochord's native oscillators, waveguide plucks, body profiles, and formant/modal resonators.
- **Published recordings & sample reconstruction:** The linked YouTube recordings were rendered using open-licensed, publicly available sample libraries — **VSCO-2-CE** and **VCSL** (Versilian Studios, CC0), **Sonatina Symphonic Orchestra** (Mattias Westlund, CC Sampling Plus 1.0), **Salamander Grand Piano V3** (Alexander Holm, CC BY 3.0, retuned and revoiced), and **JAMBATI / Wikimedia Singing Bowls** (CC BY 4.0 / Public Domain) — plus the commercial **Soundiron Olympus Symphonic Choir** library for the vocals in *In Anamnesis*. If you reconstruct the open-licensed sample folders locally, the scripts automatically detect and use them without any code changes:
  - [`eleventh-harmonic/samples/README.md`](./eleventh-harmonic/samples/README.md) & [`LICENSES.md`](./eleventh-harmonic/samples/LICENSES.md)
  - [`preludes-spectral/samples/README.md`](./preludes-spectral/samples/README.md) & [`LICENSES.md`](./preludes-spectral/samples/LICENSES.md)
  - [`in-anamnesis/samples/README.md`](./in-anamnesis/samples/README.md) & [`LICENSES.md`](./in-anamnesis/samples/LICENSES.md)
