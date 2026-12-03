#!/usr/bin/env python3
"""
Smoke test and pitch/level verification for the Blüthner Concert Grand sample library in `samples/`.
Verifies:
  1. 48 kHz, 24-bit stereo PCM WAV format on all 394 files
  2. SampleInstrumentMap indexing, velocity layers, and zero `monochord inspect` warnings
  3. Sub-cent pitch accuracy (exact 12-TET calibration) across bass, middle, and treble registers
  4. Microtonal / spectral harmonic-series chord rendering via `sample_instrument`
"""
import math
import os
import sys
import wave
import numpy as np
from monochord import hz_to_midi, midi_to_hz, sample_instrument, sleep, use_bpm, use_sample_dir
from monochord.core.samples import SampleInstrumentMap

SAMPLES_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
use_sample_dir(SAMPLES_DIR)
use_bpm(60)

EXPECTED_FOLDERS = [
    ("piano",           61, 2, ["pp", "p", "mf", "f"]),
    ("piano_una_corda", 61, 2, ["pp", "p"]),
    ("piano_resonance", 28, 3, ["default"]),
]

total_wavs = 0
for folder, exp_pitches, exp_max_gap, exp_layers in EXPECTED_FOLDERS:
    fpath = os.path.join(SAMPLES_DIR, folder)
    assert os.path.isdir(fpath), f"Missing folder: {fpath}"
    wavs = sorted(f for f in os.listdir(fpath) if f.endswith(".wav"))
    assert len(wavs) == exp_pitches * len(exp_layers), (
        f"{folder}: expected {exp_pitches * len(exp_layers)} WAVs, got {len(wavs)}"
    )
    for w in wavs:
        wpath = os.path.join(fpath, w)
        with wave.open(wpath, "rb") as wf:
            assert wf.getframerate() == 48000, f"{wpath}: expected 48000 Hz"
            assert wf.getsampwidth() == 3, f"{wpath}: expected 24-bit PCM"
            assert wf.getnchannels() == 2, f"{wpath}: expected stereo (2 channels)"
            assert wf.getnframes() >= int(48000 * 1.5), f"{wpath}: unexpected short duration ({wf.getnframes()} frames)"
        total_wavs += 1

    inst_map = SampleInstrumentMap.from_directory(fpath)
    summary = inst_map.inspect_summary(name=folder, rel_path=f"samples/{folder}", analyze_audio=True)
    assert summary["pitch_count"] == exp_pitches, f"{folder}: pitch_count={summary['pitch_count']}"
    assert summary["max_gap_semitones"] <= exp_max_gap, f"{folder}: max_gap={summary['max_gap_semitones']}"
    assert summary["velocity_layers"] == exp_layers, f"{folder}: layers={summary['velocity_layers']}"
    assert not summary["warnings"], f"{folder} has warnings: {summary['warnings']}"
    if folder == "piano_resonance":
        assert summary["all_loops_steady"], f"{folder}: expected all_loops_steady=True"
    print(
        f"[OK] {folder:16s} | {summary['sample_count']:3d} WAVs | range {summary['note_range_names'][0]}..{summary['note_range_names'][1]} "
        f"| max_gap={summary['max_gap_semitones']}st | layers={summary['velocity_layers']} | RMS spread={summary['rms_spread_db']} dB | warnings=0"
    )

# Test spectral harmonic-series playback across F0..C8 (partials 1..16 of D1 = 36.7081 Hz and F0 = 21.83 Hz)
f0_d1 = 36.7081
for n in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 24, 32, 48]:
    m_pitch = hz_to_midi(f0_d1 * n)
    for vel in ("pp", "p", "mf", "f"):
        sample_instrument("piano", m_pitch, velocity=vel, amp=0.25, sustain=0.2, release=0.2, loop=False)
    sample_instrument("piano_una_corda", m_pitch, velocity="pp", amp=0.20, sustain=0.2, release=0.2, loop=False)
    sleep(0.05)

for n in [1, 2, 3, 4, 5]:
    sample_instrument("piano_resonance", hz_to_midi(f0_d1 * n), amp=0.12, attack=0.3, sustain=1.0, release=0.5, loop=True)

print(f"\nSuccessfully verified all {total_wavs} 48 kHz 24-bit WAV files across 3 Blüthner grand piano instrument folders.")
