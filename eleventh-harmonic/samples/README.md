# Orchestral & World Sample Library (`samples/`)

To keep this repository lightweight, the pre-built `.wav` multisample folders (~1.07 GB across 26 instrument directories) are omitted from Git.

**Immediate Rendering (No Samples Required):**
All five movements (`mvt1_fault_lines/song.py` – `mvt5_symbiosis/song.py`) render immediately out of the box using Monochord's native DSP oscillators, acoustic body resonators, and formant/modal synthesis (`palette.py`) whenever the `samples/` folders are empty or absent. Only the two compact vocal recordings in `mvt4_the_clearing/audio/` (`mvt4-vocal.mp3` and `mvt4-vocal-2.mp3`) are bundled directly in the repository.

---

## Reconstructing the Sample Library

The published audio recordings use chromatic multisamples compiled from three open-licensed upstream sample repositories:

1. **Versilian Studios Chamber Orchestra 2 — Community Edition (VSCO-2-CE)** (`CC0 1.0`) — <https://github.com/sgossner/VSCO-2-CE>
2. **Versilian Community Sample Library (VCSL)** (`CC0 1.0`) — <https://github.com/sgossner/VCSL>
3. **Sonatina Symphonic Orchestra (SSO)** (`CC Sampling Plus 1.0`) — <https://github.com/peastman/sso>

### Directory Structure & Naming Convention

To reconstruct the sample library so `palette.py` automatically switches from native synths to multisamples:

1. Clone the three upstream repositories above.
2. Convert each selected instrument's regions to **48 kHz, 24-bit PCM WAV (`pcm_s24le`)** using `ffmpeg` and place them under `eleventh-harmonic/samples/<folder>/` following Monochord's `sample_instrument` naming convention:
   - `<Pitch>_<vel>.wav` (for example `C4_p.wav`, `C4_mf.wav`, `C4_f.wav`) or `<Pitch>.wav` for single-layer instruments (`C4 = MIDI 60 = 261.63 Hz`).
   - Note that **VSCO-2-CE** string/brass source filenames label middle C as `C3`; shift pitch labels `+1` octave (`C3` -> `C4`) so all folders share concert pitch (`C4 = 261.63 Hz`).
   - For `daf/`, also include `dum.wav` (low frame-drum center stroke) and `tak.wav` (muted rim stroke); for `taiko/`, include `taiko_rim.wav`.
3. **(Optional) Rebodied Kamancheh (`mvt1_fault_lines/samples/kamancheh_rebodied/`):**
   - `play_kamancheh_rebodied` looks for `mvt1_fault_lines/samples/kamancheh_rebodied/` (constructed by convolving `samples/kamancheh/` with a spike-fiddle resonator body curve and gentle 2 kHz nasal notch), and automatically falls back to `samples/kamancheh/` or native formant/body synthesis if absent.

See [LICENSES.md](./LICENSES.md) for the exact folder-by-folder upstream path table, pitch ranges, dynamic layers, and attribution details.

> **Tip:** Even after building `samples/`, you can set `MONOCHORD_NATIVE_ONLY=1` in your environment to force pure native-synth rendering for A/B comparison.
