# Suite Sample Library (`samples/`)

To keep this repository lightweight and respect commercial sample licenses, the pre-built `.wav` multisample folders are omitted from Git.

**Immediate Rendering (No Samples Required):**
All seven movements (`mvt1_logos/song.py` – `mvt7_anamnesis/song.py`) render immediately out of the box using Monochord's native DSP synthesizers (`piano`, `additive`/modal resonators, `formant` vocal engine, `fm`, and noise percussion) whenever the `samples/` folders are empty or absent.

---

## Reconstructing the Open-Licensed Instrumental Samples

The published recording uses calibrated 48 kHz / 24-bit PCM WAV multisamples compiled from open-licensed repositories for the pianos, pipe/positive organ, bells, mallets, singing bowls, and orchestral/world percussion, alongside the commercial **Soundiron Olympus Symphonic Choir** library for the vocal consort (not redistributable):

1. **Salamander Grand Piano V3** (`CC BY 3.0`) — <https://github.com/sfzinstruments/SalamanderGrandPiano>
2. **Versilian Community Sample Library (VCSL)** (`CC0 1.0`) — <https://github.com/sgossner/VCSL>
3. **Versilian Studios Chamber Orchestra 2 — Community Edition (VSCO-2-CE)** (`CC0 1.0`) — <https://github.com/sgossner/VSCO-2-CE>
4. **JAMBATI Studio Acoustic Archive: Hand-Forged Nepalese Singing Bowls** (`CC BY 4.0`) — <https://archive.org/details/jambati-studio-acoustic-archive-singing-bowls>
5. **Wikimedia Commons Singing Bowls** (`CC BY 4.0` / Public Domain) — see [LICENSES.md](./LICENSES.md)

### Rebuilding the Spectral Concert Grand Library

The dual antiphonal Blüthner-voiced pianos (`piano/`, `piano_una_corda/`, `piano_resonance/`) use the exact same spectral-calibrated build recipe as [`preludes-spectral/samples/build_piano_library.py`](../../preludes-spectral/samples/build_piano_library.py):

```bash
mkdir -p /tmp/preludes_piano_raw
git clone --depth 1 https://github.com/sfzinstruments/SalamanderGrandPiano /tmp/preludes_piano_raw/salamander
git clone --depth 1 https://github.com/sgossner/VCSL /tmp/preludes_piano_raw/vcsl
python3 preludes-spectral/samples/build_piano_library.py in-anamnesis/samples
```

### Other Instrumental Folders

`palette.py` automatically detects and uses any populated folder under `in-anamnesis/samples/` formatted as **48 kHz, 24-bit stereo PCM WAV (`pcm_s24le`)** in standard scientific pitch notation (`C4 = MIDI 60 = 261.6256 Hz`), while seamlessly falling back to native synthesis for any omitted folder:

- Pitched multisamples: `organ/`, `tubular_bells/`, `hand_chimes/`, `vibraphone/`, `vibraphone_bowed/`, `singing_bowls/`, `timpani/`, `timpani_rolls/`
- Unpitched orchestral/world percussion: `bass_drum/`, `frame_drum/`, `tam_tam/`, `cymbals/`, `rope_snare/`, `wood_perc/`, `iron_perc/`

See [LICENSES.md](./LICENSES.md) for the complete folder inventory, pitch ranges, layers, and attribution.

> **Tip:** Even when local `samples/` folders are present, set `MONOCHORD_NATIVE_ONLY=1` in your environment to force pure native-synth rendering for A/B comparison.
