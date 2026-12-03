# Spectral Piano Sample Library (`samples/`)

To keep this repository lightweight, the pre-built WAV sample folders (`piano/`, `piano_una_corda/`, and `piano_resonance/`, ~950 MB total) are omitted from Git.

**Immediate Rendering (No Samples Required):**
All 12 preludes (`1-spectral.py` – `12-vigilia.py`) render out of the box using Monochord's native `piano` and `additive` synthesis engines whenever the `samples/` folders are empty or absent.

---

## Reconstructing the Full Sample Library

The published audio recordings use a spectral-calibrated hybrid concert grand library built from two open-licensed upstream repositories:

1. **Salamander Grand Piano V3** (`CC BY 3.0`) — <https://github.com/sfzinstruments/SalamanderGrandPiano>
2. **Versilian Community Sample Library (VCSL)** (`CC0 1.0`) — <https://github.com/sgossner/VCSL>

To reconstruct `samples/piano/`, `samples/piano_una_corda/`, and `samples/piano_resonance/` locally:

```bash
# 1. Clone the two upstream open-source sample repositories
mkdir -p /tmp/preludes_piano_raw
git clone --depth 1 https://github.com/sfzinstruments/SalamanderGrandPiano /tmp/preludes_piano_raw/salamander
git clone --depth 1 https://github.com/sgossner/VCSL /tmp/preludes_piano_raw/vcsl

# 2. Build the 394 calibrated 48 kHz / 24-bit WAV files into preludes-spectral/samples/
python3 preludes-spectral/samples/build_piano_library.py preludes-spectral/samples

# 3. (Optional) Verify pitch calibration and velocity layers
python3 preludes-spectral/samples/smoke_test.py
```

Once built, `lib/spectral_piano.py` automatically detects `samples/piano/*.wav` and `samples/piano_resonance/*.wav` and switches from native synths to the full multisample library (set `MONOCHORD_NATIVE_ONLY=1` to force native synth rendering even when samples are present).

See [LICENSES.md](./LICENSES.md) for full acoustic voicing notes, upstream licenses, and attribution.
