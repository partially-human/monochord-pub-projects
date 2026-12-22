"""Shared instrument, tuning, and acoustic-space palette for IN ANAMNESIS.

Provides calibrated recorded sample-instrument wrappers with automatic native
Monochord DSP synthesis fallbacks whenever `samples/` folders are absent (or
`MONOCHORD_NATIVE_ONLY=1` is set), suite fundamentals and harmonic-series
tuning helpers, dual antiphonal pianos, piano bells and peals, acoustic bell
consort, vocal consort engine, pipe/positive organ, singing bowls, mallets,
orchestral/world percussion, and hall reverb send buses.

Usage inside a movement script (`mvtN_*/song.py`):

    from monochord import *
    from palette import *
"""

from __future__ import annotations

from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import re
from typing import Any, Sequence

import numpy as np
from monochord import *  # noqa: F401,F403
from monochord.core.samples import get_sample, get_sample_instrument
from monochord.dsl.api import get_current_clock


# ============================================================================
# 1. SAMPLE LIBRARY PATHS, SUITE FUNDAMENTALS & TUNING HELPERS
# ============================================================================

SUITE_ROOT = os.path.dirname(os.path.abspath(__file__))
SAMPLES_ROOT = os.path.join(SUITE_ROOT, "samples")

SAMPLE_PATHS = {
    "piano": os.path.join(SAMPLES_ROOT, "piano"),
    "piano_una_corda": os.path.join(SAMPLES_ROOT, "piano_una_corda"),
    "piano_resonance": os.path.join(SAMPLES_ROOT, "piano_resonance"),
    # Soundiron Olympus Symphonic Choir (Mars + Venus + 7 pitched soloists)
    "olympus_index": os.path.join(SAMPLES_ROOT, "olympus_index.json"),
    "singing_bowls": os.path.join(SAMPLES_ROOT, "singing_bowls"),
    # Acoustic orchestral & world percussion consort (CC0 1.0 VCSL + VSCO-2-CE)
    "timpani": os.path.join(SAMPLES_ROOT, "timpani"),
    "timpani_rolls": os.path.join(SAMPLES_ROOT, "timpani_rolls"),
    "bass_drum": os.path.join(SAMPLES_ROOT, "bass_drum"),
    "frame_drum": os.path.join(SAMPLES_ROOT, "frame_drum"),
    "tam_tam": os.path.join(SAMPLES_ROOT, "tam_tam"),
    "cymbals": os.path.join(SAMPLES_ROOT, "cymbals"),
    "rope_snare": os.path.join(SAMPLES_ROOT, "rope_snare"),
    "wood_perc": os.path.join(SAMPLES_ROOT, "wood_perc"),
    "iron_perc": os.path.join(SAMPLES_ROOT, "iron_perc"),
    "organ": os.path.join(SAMPLES_ROOT, "organ"),
    "tubular_bells": os.path.join(SAMPLES_ROOT, "tubular_bells"),
    "hand_chimes": os.path.join(SAMPLES_ROOT, "hand_chimes"),
    "vibraphone": os.path.join(SAMPLES_ROOT, "vibraphone"),
    "vibraphone_bowed": os.path.join(SAMPLES_ROOT, "vibraphone_bowed"),
}

_SAMPLE_AVAIL_CACHE: dict[str, bool] = {}
_SAMPLE_STATS_CACHE: dict[str, tuple[float, float]] = {}
_OLYMPUS_AVAIL_CACHE: bool | None = None


def _native_only() -> bool:
    return os.environ.get("MONOCHORD_NATIVE_ONLY", "").strip().lower() in ("1", "true", "yes")


def olympus_available() -> bool:
    """Return True if the Olympus vocal sample library and index are available locally."""
    global _OLYMPUS_AVAIL_CACHE
    if _native_only():
        return False
    if _OLYMPUS_AVAIL_CACHE is None:
        idx_ok = os.path.isfile(SAMPLE_PATHS["olympus_index"])
        raw_ok = os.path.isdir(
            os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples")
        )
        maps_ok = os.path.isdir(os.path.join(SAMPLES_ROOT, "olympus_maps"))
        _OLYMPUS_AVAIL_CACHE = bool(idx_ok and raw_ok and maps_ok)
    return _OLYMPUS_AVAIL_CACHE

# Shared suite fundamental frequencies (anchored on D1 = 36.7081 Hz)
_REF_D1_HZ = 440.0 * (2.0 ** ((26.0 - 69.0) / 12.0))  # 36.7081 Hz (D1)
F_D = _REF_D1_HZ                        # 36.7081 Hz (D1, home fundamental)
F_EB = F_D * (16.0 / 15.0)              # 39.1553 Hz (16/15 just minor second)
F_E = F_D * (9.0 / 8.0)                 # 41.2966 Hz (9/8 just major second)
F_F = F_D * (6.0 / 5.0)                 # 44.0497 Hz (6/5 just minor third)
F_FS = F_D * (5.0 / 4.0)                # 45.8851 Hz (5/4 just major third)
F_G = F_D * (4.0 / 3.0)                 # 48.9441 Hz (4/3 just fourth)
F_A = F_D * (3.0 / 2.0)                 # 55.0621 Hz (3/2 just fifth)
F_BB = F_D * (4.0 / 5.0)                # 29.3665 Hz (4/5 sub-major third, Bb0)
F_C = F_D * (7.0 / 4.0)                 # 64.2392 Hz (7/4 septimal harmonic seventh)


def sample_folder(key: str) -> str | None:
    """Return the resolved absolute sample folder path for `key`, or `None` if unavailable."""
    if _native_only():
        return None
    path = SAMPLE_PATHS.get(key) or os.path.join(SAMPLES_ROOT, str(key))
    if key not in _SAMPLE_AVAIL_CACHE:
        ok = os.path.isdir(path) and any(
            fn.lower().endswith(".wav") for fn in os.listdir(path)
        )
        _SAMPLE_AVAIL_CACHE[key] = ok
    return path if _SAMPLE_AVAIL_CACHE[key] else None


def movement_output_paths(script_file: str) -> tuple[str, str]:
    """Return `(render/song.wav, render/song.mid)` paths relative to a movement script."""
    base = os.path.dirname(os.path.abspath(script_file))
    return (
        os.path.join(base, "render", "song.wav"),
        os.path.join(base, "render", "song.mid"),
    )


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _hz_to_midi(hz: float) -> float:
    return 69.0 + 12.0 * math.log2(float(hz) / 440.0)


def _midi_to_hz(midi: float | str) -> float:
    m = float(note_to_midi(midi)) if isinstance(midi, str) else float(midi)
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def _partial_midi(n: float, f0_hz: float) -> float:
    return _hz_to_midi(float(f0_hz) * float(n))


def partial_midi(n: float, f0_hz: float = F_D) -> float:
    """Exact fractional MIDI pitch of partial `n` over `f0_hz`."""
    return _partial_midi(n, f0_hz)


def _nearest_12tet(midi_val: float) -> int:
    return int(round(float(midi_val)))


def _resolve_f0_hz(f0: float | str) -> float:
    """Resolve `f0` given in Hz (`float`/`int`), note name (`'D1'`, `'G1'`), or pitch class (`'D'`, `'F#'`)."""
    if isinstance(f0, (int, float)):
        return float(f0)
    s = str(f0).strip()
    if any(ch.isdigit() for ch in s):
        return _midi_to_hz(note_to_midi(s))
    for suffix in ("minor", "major", "min", "maj", "m"):
        if s.lower().endswith(suffix) and len(s) > len(suffix):
            s = s[: -len(suffix)].strip()
            break
    if s.lower() == "fs":
        s = "F#"
    return _midi_to_hz(note_to_midi(f"{s}1"))


def _is_pitch_curve(note) -> bool:
    return (
        isinstance(note, (list, tuple))
        and len(note) > 0
        and isinstance(note[0], (list, tuple))
        and len(note[0]) == 2
    )


def _parse_pitch_spec(note) -> tuple[bool, float, object]:
    """Return `(is_curve, initial_midi, normalized_note)`."""
    if _is_pitch_curve(note):
        pts = [
            (
                float(t),
                float(note_to_midi(p)) if isinstance(p, str) else float(p),
            )
            for t, p in note
        ]
        return True, pts[0][1], pts
    m = float(note_to_midi(note)) if isinstance(note, str) else float(note)
    return False, m, m


def _shift_pitch_spec(is_curve: bool, base_m: float, norm, semitones: float):
    if is_curve:
        return [(t, round(p + semitones, 5)) for t, p in norm]
    return round(base_m + semitones, 5)


_TRANSPOSE_SCHEDULE: list[tuple[float, float]] = []


def set_transposition_schedule(
    schedule: float | Sequence[tuple[float, float]] | None,
) -> None:
    """Configure movement-level or beat-scheduled transposition in semitones.

    Accepts `None` / `0.0` (disabled), a constant semitone `float` (e.g. `-2.0` or `+1.0`),
    or `(start_beat, semitones)` pairs (e.g. `[(0.0, -2.0), (264.0, -3.0)]`).
    """
    global _TRANSPOSE_SCHEDULE
    if schedule is None:
        _TRANSPOSE_SCHEDULE = []
    elif isinstance(schedule, (int, float)):
        val = float(schedule)
        _TRANSPOSE_SCHEDULE = [] if abs(val) < 1e-9 else [(0.0, val)]
    else:
        _TRANSPOSE_SCHEDULE = sorted((float(b), float(st)) for b, st in schedule)


def current_transpose_semitones(at_beat: float | None = None) -> float:
    """Return the active semitone transposition at `at_beat` (or current logical beat)."""
    if not _TRANSPOSE_SCHEDULE:
        return 0.0
    if at_beat is None:
        clk = get_current_clock()
        b = float(clk.logical_beats) if clk is not None else 0.0
    else:
        b = float(at_beat)
    cur = 0.0
    for b0, st in _TRANSPOSE_SCHEDULE:
        if b + 1e-5 >= b0:
            cur = st
        else:
            break
    return cur


def _apply_active_transpose(is_curve: bool, base_m: float, norm):
    st = current_transpose_semitones()
    if abs(st) < 1e-9:
        return base_m, norm
    if is_curve:
        pts = [(t, round(float(p) + st, 5)) for t, p in norm]
        return pts[0][1], pts
    m_s = round(float(base_m) + st, 5)
    return m_s, m_s


def _fold_note_to_range(is_curve: bool, base_m: float, norm, lo: float, hi: float):
    shift = 0.0
    m = base_m
    while m < lo:
        m += 12.0
        shift += 12.0
    while m > hi:
        m -= 12.0
        shift -= 12.0
    if abs(shift) < 1e-6:
        return base_m, norm
    if is_curve:
        pts = [(t, round(p + shift, 5)) for t, p in norm]
        return pts[0][1], pts
    return m, m


def _eval_piecewise_pts(pts: Sequence[tuple[float, float]], t: float) -> float:
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 + 1e-9 else 1.0
            return v0 + (v1 - v0) * u
    return pts[-1][1]


def glide_curve(
    start_midi: float,
    end_midi: float,
    hold_beats: float,
    glide_beats: float,
    total_beats: float,
    steps: int = 12,
) -> list[tuple[float, float]]:
    """Smooth raised-cosine pitch trajectory relative to note onset (`0.0`)."""
    m0 = float(start_midi)
    m1 = float(end_midi)
    h = max(0.0, float(hold_beats))
    g = max(0.05, float(glide_beats))
    tot = max(h + g, float(total_beats))
    pts = [(0.0, round(m0, 5))]
    if h > 1e-4:
        pts.append((round(h, 4), round(m0, 5)))
    n_st = max(2, int(steps))
    for k in range(1, n_st + 1):
        u = k / n_st
        s = 0.5 * (1.0 - math.cos(math.pi * u))
        pts.append((round(h + g * u, 4), round(m0 + (m1 - m0) * s, 5)))
    if tot > h + g + 1e-4:
        pts.append((round(tot, 4), round(m1, 5)))
    return pts


def partial_midis(f0_hz: float, *ns: float) -> tuple[float, ...]:
    """Return a tuple of harmonic-series MIDI floats for partials `ns` over `f0_hz`."""
    return tuple(partial_midi(n, f0_hz) for n in ns)


def goto(target_beat: float) -> None:
    """Advance thread clock to exact movement `target_beat`."""
    cur = beat()
    target = float(target_beat)
    if cur > target + 1e-4:
        raise ValueError(f"Non-chronological goto: current beat {cur:.4f} > target {target:.4f}")
    dt = target - cur
    if dt > 1e-6:
        sleep(dt)


def pure_hold(curve):
    """Flatten a slide curve to its destination (pure JI partial), preserving total duration."""
    if not _is_pitch_curve(curve):
        return curve
    pts = list(curve)
    end_p = round(float(pts[-1][1]), 5)
    end_t = max(float(t) for t, _ in pts)
    return [(0.0, end_p), (round(max(end_t, 0.05), 4), end_p)]


def tempered_hold(curve):
    """Flatten a slide curve to its starting pitch (12-TET tempered pitch), preserving total duration."""
    if not _is_pitch_curve(curve):
        return curve
    pts = list(curve)
    start_p = round(float(pts[0][1]), 5)
    end_t = max(float(t) for t, _ in pts)
    return [(0.0, start_p), (round(max(end_t, 0.05), 4), start_p)]


def selective_slides(glide_fn, keep_windows: Sequence[tuple[float, float]]):
    """Wrap `glide_curve` so only slides triggered inside `keep_windows` glide;
    all other slides enter directly on their pure destination partial (`pure_hold`)."""
    wins = [(float(lo), float(hi)) for lo, hi in keep_windows]

    def _wrapped(*args, **kwargs):
        curve = glide_fn(*args, **kwargs)
        b = beat()
        if any(lo <= b <= hi for lo, hi in wins):
            return curve
        return pure_hold(curve)

    return _wrapped


# ============================================================================
# 2. SHARED SAMPLE CALIBRATION, REGION PINNING & ENVELOPE HELPERS
# ============================================================================


def _beats_to_seconds_span(dur_beats: float) -> float:
    clock = get_current_clock()
    if clock is None:
        return float(dur_beats) * 0.75
    b0 = clock.logical_beats
    return max(0.05, clock.beat_to_seconds(b0 + float(dur_beats)) - clock.beat_to_seconds(b0))


def _seconds_to_beats_span(dur_sec: float) -> float:
    clock = get_current_clock()
    if clock is None:
        return max(0.05, float(dur_sec) / 0.75)
    b0 = clock.logical_beats
    t0 = clock.beat_to_seconds(b0)
    return max(0.05, clock.seconds_to_beat(t0 + float(dur_sec)) - b0)


def _get_file_rms_peak(fp: str) -> tuple[float, float]:
    """Compute and cache active-body stereo RMS and true peak of `fp`."""
    if fp not in _SAMPLE_STATS_CACHE:
        buf = get_sample(fp)
        left = np.asarray(buf.left, dtype=np.float32)
        right = np.asarray(buf.right, dtype=np.float32)
        sr = buf.sample_rate
        i0 = min(len(left) - 1, int(0.15 * sr)) if buf.duration >= 1.2 else 0
        i1 = min(len(left), max(i0 + 1, int(4.50 * sr)))
        rms = float(np.sqrt(0.5 * (np.mean(left[i0:i1] ** 2) + np.mean(right[i0:i1] ** 2))))
        peak = float(max(np.max(np.abs(left)), np.max(np.abs(right))))
        _SAMPLE_STATS_CACHE[fp] = (max(0.005, rms), max(0.015, peak))
    return _SAMPLE_STATS_CACHE[fp]


def _get_sample_rms_peak(folder_path: str, midi_pitch: float, velocity=None) -> tuple[float, float]:
    """Compute and cache active-body stereo RMS and peak of the selected WAV."""
    inst_map = get_sample_instrument(folder_path)
    region, _ = inst_map.select(float(midi_pitch), velocity=velocity)
    return _get_file_rms_peak(region.filepath)


def _pin_note_to_region(
    folder_path: str,
    norm_note,
    detune_cents: float = 0.0,
    velocity=None,
) -> tuple[object, float]:
    """Pin `norm_note` (MIDI float or pitch curve) to a single sample region's `root_midi`
    and fold the pitch offset into `detune_cents` so `sample_instrument` never crossfades
    two adjacent pitch regions."""
    is_c = _is_pitch_curve(norm_note)
    if is_c:
        p_vals = [float(p) for _, p in norm_note]
        anchor_m = 0.5 * (min(p_vals) + max(p_vals))
        seg_m = float(norm_note[0][1])
    else:
        anchor_m = float(norm_note)
        seg_m = anchor_m
    reg0, _ = get_sample_instrument(folder_path).select(anchor_m, velocity=velocity)
    pin_m = float(reg0.root_midi)
    shift_m = pin_m - seg_m
    det_pinned = round(float(detune_cents) + (seg_m - pin_m) * 100.0, 4)
    if is_c:
        return [(t, round(float(p) + shift_m, 5)) for t, p in norm_note], det_pinned
    return pin_m, det_pinned


def _pinned_start_peak(pin_norm) -> tuple[float, float]:
    if _is_pitch_curve(pin_norm):
        return float(pin_norm[0][1]), max(float(p) for _, p in pin_norm)
    m = float(pin_norm)
    return m, m


def _cap_sample_envelope(
    folder_path: str,
    midi_pitch: float,
    vel_layer,
    detune: float,
    atk: float,
    sus: float,
    rel: float,
    peak_midi: float | None = None,
    start_frac: float = 0.0,
) -> tuple[float, float, float]:
    """Cap `(atk, sus, rel)` in beats so the envelope never outlasts the selected sample buffer
    (from `start_frac` onward)."""
    clock = get_current_clock()
    if clock is None:
        return atk, sus, rel
    inst_map = get_sample_instrument(folder_path)
    region, semi = inst_map.select(float(midi_pitch), velocity=vel_layer)
    worst_semi = semi
    if peak_midi is not None and float(peak_midi) > float(midi_pitch):
        worst_semi = max(semi, float(peak_midi) - float(region.root_midi))
    eff_rate = 2.0 ** ((worst_semi + detune / 100.0) / 12.0)
    win_sec = get_sample(region.filepath).duration * max(0.05, 1.0 - float(start_frac)) / max(0.05, eff_rate)
    b0 = clock.logical_beats
    t0 = clock.beat_to_seconds(b0)
    max_end_beat = clock.seconds_to_beat(t0 + win_sec * 0.92)
    max_env_beats = max(0.08, max_end_beat - b0)
    total = atk + sus + rel
    if total > max_env_beats:
        scale = max_env_beats / total
        atk = max(0.002, atk * scale)
        sus = max(0.02, sus * scale)
        rel = max(0.02, max_env_beats - atk - sus)
    return atk, sus, rel


def _clamp_pan_spec(pan, limit: float = 0.95):
    if _is_pitch_curve(pan):
        return [(float(t), round(_clamp(float(p), -limit, limit), 4)) for t, p in pan]
    return _clamp(float(pan), -limit, limit)


def _offset_pan_spec(pan, delta: float, limit: float = 0.95):
    if _is_pitch_curve(pan):
        return [(float(t), round(_clamp(float(p) + delta, -limit, limit), 4)) for t, p in pan]
    return round(_clamp(float(pan) + delta, -limit, limit), 4)


def _scale_amp_spec(amp, gain: float, hi: float, lo_scalar: float = 0.004):
    if isinstance(amp, (list, tuple)):
        return [(float(t), _clamp(float(v) * gain, 0.0, hi)) for t, v in amp]
    return _clamp(float(amp) * gain, lo_scalar, hi)


def _scale_mix_spec(mix, scale: float, hi: float = 1.0):
    if isinstance(mix, (list, tuple)):
        return [(float(t), round(_clamp(float(v) * scale, 0.0, hi), 4)) for t, v in mix]
    return round(_clamp(float(mix) * scale, 0.0, hi), 4)


@contextmanager
def convolve_fx(
    ir_path: str | None,
    *,
    mix: float | Sequence[tuple[float, float]] = 0.35,
    fallback: str = "vowel",
    vowel: str = "a",
    room: float = 0.88,
    damp: float = 0.24,
):
    """Apply convolution with `ir_path` when present locally, else a matched native FX fallback."""
    if not _native_only() and ir_path and os.path.isfile(ir_path):
        with fx("convolve", ir=ir_path, mix=mix):
            yield
        return
    fb = str(fallback).strip().lower()
    if fb == "vowel":
        with fx("vowel", vowel=vowel, mix=_scale_mix_spec(mix, 0.45, hi=0.42), amp=0.94):
            yield
    elif fb == "reverb":
        with fx("reverb", room=room, damp=damp, mix=_scale_mix_spec(mix, 0.52, hi=0.46)):
            yield
    else:
        yield


def _pick_vel3(amp: float, vel: str | None) -> str:
    if vel is not None:
        v = str(vel).strip().lower()
        if v in ("pp", "p", "mp"):
            return "p"
        if v in ("mf",):
            return "mf"
        return "f"
    a = float(amp)
    if a < 0.17:
        return "p"
    if a < 0.30:
        return "mf"
    return "f"


def _pick_vel5(amp: float, vel: str | None) -> str:
    if vel is not None:
        v = str(vel).strip().lower()
        if v in ("pp", "ppp"):
            return "pp"
        if v in ("p", "mp"):
            return "p"
        if v in ("mf",):
            return "mf"
        if v in ("f",):
            return "f"
        return "ff"
    a = float(amp)
    if a < 0.12:
        return "pp"
    if a < 0.20:
        return "p"
    if a < 0.30:
        return "mf"
    if a < 0.42:
        return "f"
    return "ff"


# ============================================================================
# 3. DUAL ANTIPHONAL PIANOS, PIANO BELLS & OPEN-STRING RESONANCE
# ============================================================================

PIANO_I_PAN = -0.28
PIANO_II_PAN = +0.28

_PIANO_LAYER_RMS = {
    "pp": 0.543,
    "p": 0.741,
    "mf": 1.000,
    "f": 1.318,
}
_UNA_CORDA_LAYER_RMS = {
    "pp": 0.473,
    "p": 0.646,
}


def _cap_piano_envelope(
    folder_path: str,
    midi_pitch: float,
    vel_layer: str,
    detune: float,
    atk: float,
    sus: float,
    rel: float,
) -> tuple[float, float]:
    """Cap `(sus, rel)` in beats so the envelope never outlasts the sample buffer."""
    clock = get_current_clock()
    if clock is None:
        return sus, rel
    inst_map = get_sample_instrument(folder_path)
    region, semi = inst_map.select(float(midi_pitch), velocity=vel_layer)
    eff_rate = 2.0 ** ((semi + detune / 100.0) / 12.0)
    win_sec = get_sample(region.filepath).duration / eff_rate
    b0 = clock.logical_beats
    t0 = clock.beat_to_seconds(b0)
    max_end_beat = clock.seconds_to_beat(t0 + win_sec * 0.94)
    max_env_beats = max(0.06, max_end_beat - b0)
    if atk + sus + rel > max_env_beats:
        avail = max(0.04, max_env_beats - atk)
        sus_ratio = _clamp(sus / max(1e-6, sus + rel), 0.72, 0.86)
        sus = avail * sus_ratio
        rel = max(0.02, avail - sus)
    return sus, rel


def play_piano(
    note,
    amp: float = 0.20,
    dur: float = 1.0,
    piano_id: int = 1,
    pedal: float | bool = 0.0,
    accent: float = 1.0,
    una_corda: bool = False,
    cantabile: bool = False,
    secco: bool = False,
    pan: float | None = None,
    pan_offset: float = 0.0,
    rich: bool = True,
    attack: float | None = None,
    detune_cents: float = 0.0,
    send: float | None = None,
) -> None:
    """Strike a single note on Piano I (`pan=-0.28`) or Piano II (`pan=+0.28`). Does NOT advance time."""
    if note is None:
        return

    is_curve, base_midi, norm_note = _parse_pitch_spec(note)
    base_midi, norm_note = _apply_active_transpose(is_curve, base_midi, norm_note)
    clamped_midi = _clamp(base_midi, 17.0, 108.0)
    if is_curve:
        note_arg = [(t, _clamp(p, 17.0, 108.0)) for t, p in norm_note]
    else:
        note_arg = clamped_midi

    f = _midi_to_hz(clamped_midi)
    oct_pos = math.log2(max(f, 24.0) / _REF_D1_HZ)

    if pan is not None:
        eff_pan = _clamp(float(pan) + float(pan_offset), -0.95, 0.95)
    else:
        center = PIANO_I_PAN if int(piano_id) == 1 else PIANO_II_PAN
        spread = _clamp((-0.07 + 0.025 * oct_pos) * (0.35 if f < 220.0 else 0.70), -0.09, 0.09)
        eff_pan = _clamp(center + spread + float(pan_offset), -0.95, 0.95)

    if f < 110.0:
        reg = 0.72
    elif f < 240.0:
        reg = 0.82
    elif f < 520.0:
        reg = 1.06 if cantabile else 1.02
    else:
        reg = (1.22 if cantabile else 1.16) * ((520.0 / f) ** 0.05)

    raw_v = _clamp(float(amp) * float(accent), 0.012, 0.95)
    vel = _clamp(raw_v ** 1.08, 0.007, 0.95)
    sensitive = una_corda or (raw_v < 0.14 and accent < 0.95)
    bite = _clamp(float(accent) ** 1.35, 0.65, 1.85)
    touch = raw_v * (bite ** 0.45)

    if secco or pedal is False:
        eff_pedal = 0.0
    elif pedal is True:
        eff_pedal = max(float(dur) * 1.45, 3.0)
    else:
        eff_pedal = max(0.0, float(pedal))

    atk = float(attack) if attack is not None else (0.0008 if secco else (0.0032 if una_corda else 0.0020))
    ring_scale = _clamp(1.05 - 0.03 * max(0.0, oct_pos - 2.5), 0.88, 1.05)

    if eff_pedal > 0.0:
        hold = max(float(dur) * 1.18, eff_pedal * ring_scale)
        max_rel = 1.45 if f < 160.0 else (1.20 if f < 520.0 else 0.95)
        rel = _clamp(hold * 0.30, 0.30, max_rel)
        min_sus = min(float(dur) * 0.96, max(0.06, eff_pedal - atk - 0.18))
        sus = max(min_sus, hold - atk - rel)
        default_send = 0.25 if (cantabile or sensitive) else 0.21
    else:
        sus = max(0.03, float(dur) * (0.48 if secco else 0.56))
        rel = _clamp(float(dur) * 0.35, 0.07, 0.24 if secco else 0.28)
        default_send = 0.06 if secco else 0.10

    eff_send = default_send if send is None else float(send)
    micro_det = (
        float(detune_cents)
        + (0.0 if rich else -0.35)
        + (-0.55 if int(piano_id) == 1 else +0.65)
    )

    folder_key = "piano_una_corda" if una_corda else "piano"
    folder_path = sample_folder(folder_key)
    if folder_path is None and una_corda:
        folder_path = sample_folder("piano")
        folder_key = "piano"

    cut = _clamp(6200.0 + f * (14.0 + 22.0 * raw_v * bite), 6600.0, 14500.0)
    if una_corda:
        cut = _clamp(cut * 0.82, 5200.0, 11500.0)
    elif secco:
        cut = _clamp(cut * 0.92, 6000.0, 14000.0)

    depth_trim = 1.0 if secco else 0.95

    if folder_path is None:
        clock = get_current_clock()
        if clock is not None:
            natural_win_sec = _clamp(5.2 - 0.55 * max(0.0, oct_pos), 1.8, 5.2)
            b0 = clock.logical_beats
            t0 = clock.beat_to_seconds(b0)
            max_env_beats = max(0.08, clock.seconds_to_beat(t0 + natural_win_sec) - b0)
            if atk + sus + rel > max_env_beats:
                avail = max(0.05, max_env_beats - atk)
                sus_ratio = _clamp(sus / max(1e-6, sus + rel), 0.70, 0.85)
                sus = avail * sus_ratio
                rel = max(0.03, avail - sus)
        brightness = _clamp((0.20 if una_corda else 0.34) + 0.48 * _clamp(touch, 0.0, 0.85), 0.12, 0.86)
        native_amp = _clamp(
            vel * reg * depth_trim * (0.28 if una_corda else 0.34) * (1.06 if cantabile else 1.0),
            0.002,
            0.95,
        )
        play(
            note_arg,
            synth="piano",
            brightness=brightness,
            amp=native_amp,
            pan=eff_pan,
            attack=max(0.001, atk),
            decay=0.0,
            sustain=sus,
            sustain_level=1.0,
            release=rel,
            cutoff=min(cut, 19800.0),
            detune_cents=micro_det,
            send=eff_send,
        )
        return

    if folder_key == "piano_una_corda":
        vel_layer = "pp" if touch < 0.145 else "p"
        layer_rms = _UNA_CORDA_LAYER_RMS[vel_layer]
    else:
        if touch < 0.130:
            vel_layer = "pp"
        elif touch < 0.195:
            vel_layer = "p"
        elif touch < 0.275:
            vel_layer = "mf"
        else:
            vel_layer = "f"
        layer_rms = _PIANO_LAYER_RMS[vel_layer]

    eff_amp = _clamp(
        (vel * reg * depth_trim * (1.42 if una_corda else 1.65) * (1.08 if cantabile else 1.0)) / layer_rms,
        0.002,
        1.95,
    )
    sus, rel = _cap_piano_envelope(folder_path, clamped_midi, vel_layer, micro_det, atk, sus, rel)

    sample_instrument(
        folder_path,
        note_arg,
        amp=eff_amp,
        pan=eff_pan,
        velocity=vel_layer,
        attack=atk,
        decay=0.0,
        sustain=sus,
        sustain_level=1.0,
        release=rel,
        cutoff=cut,
        detune_cents=micro_det,
        send=eff_send,
        loop=False,
        normalize=False,
    )


def play_piano_chord(
    notes: Sequence,
    amp: float = 0.22,
    dur: float = 1.0,
    piano_id: int = 1,
    pedal: float | bool = 0.0,
    roll: float = 0.0,
    accent: float = 1.0,
    una_corda: bool = False,
    secco: bool = False,
    top_voicing: float = 1.36,
    bass_voicing: float = 1.15,
    cantabile_top: bool = True,
    hold_dur: float | None = None,
    pan: float | None = None,
    attack: float | None = None,
    send: float | None = None,
    advance: bool = True,
) -> None:
    """Play a voiced piano chord (outer voices projected, inner voices translucent)."""
    parsed = [_parse_pitch_spec(n) for n in notes if n is not None]
    parsed.sort(key=lambda item: item[1])
    n = len(parsed)
    if n == 0:
        if advance:
            sleep(dur)
        return

    per = float(amp) / (n ** 0.58)
    max_roll = min(float(roll), float(dur) * 0.42) if (n > 1 and roll > 0.0) else 0.0
    step = max_roll / (n - 1) if (n > 1 and max_roll > 0.0) else 0.0
    eff_dur = float(dur) if hold_dur is None else float(hold_dur)

    el = 0.0
    for i, (_, _, norm_note) in enumerate(parsed):
        is_top = i == n - 1 and n > 1
        if is_top:
            w, acc = float(top_voicing), float(accent) * 1.08
        elif i == 0 and n > 2:
            w, acc = float(bass_voicing), float(accent) * 1.03
        elif i == 0 and n == 2 and cantabile_top:
            w, acc = 0.96, float(accent) * 1.02
        else:
            w, acc = 0.78, max(0.85, float(accent) * 0.92)

        if pedal is True:
            rem_ped: float | bool = True
        elif pedal is False or pedal <= 0.0:
            rem_ped = 0.0
        else:
            rem_ped = max(0.0, float(pedal) - el)

        play_piano(
            norm_note,
            amp=per * w,
            dur=max(0.05, eff_dur - el),
            piano_id=piano_id,
            pedal=rem_ped,
            accent=acc,
            una_corda=una_corda,
            secco=secco,
            cantabile=(cantabile_top and (is_top or n <= 2)),
            pan=pan,
            rich=(n <= 4),
            attack=attack,
            send=send,
        )
        if step > 0.0 and i < n - 1:
            sleep(step)
            el += step

    if advance:
        rem = float(dur) - el
        if rem > 1e-6:
            sleep(rem)


def _bell_chord_midis(
    f0_hz: float,
    partial_p: float,
    tuning: str = "pure",
    register: str = "mid",
    tritone: bool = False,
) -> list[float]:
    """Construct a piano-bell partial chord for stroke `partial_p`."""
    reg = str(register).strip().lower()
    if reg in ("great", "low", "bourdon"):
        mults = (0.25, 0.5, 1.0)
    elif reg in ("high", "distant", "small"):
        mults = (1.0, 2.0, 3.0)
    else:
        mults = (0.5, 1.0, 1.5)

    t_mode = str(tuning).strip().lower()
    if t_mode in ("12tet", "tempered", "iron"):
        center_m = float(_nearest_12tet(_partial_midi(partial_p, f0_hz)))
        if tritone:
            reg_shift = -12.0 if reg in ("great", "low", "bourdon") else 0.0
            base_m = _clamp(center_m + reg_shift, 34.0, 86.0)
            notes = [base_m - 12.0, base_m, base_m + 6.0, base_m + 12.0]
        else:
            notes = [float(_nearest_12tet(_partial_midi(partial_p * m, f0_hz))) for m in mults]
    else:
        notes = [_partial_midi(partial_p * m, f0_hz) for m in mults]

    return [_clamp(x, 21.0, 103.0) for x in notes]


def play_piano_bell(
    f0: float | str = _REF_D1_HZ,
    partial_p: float = 8.0,
    amp: float = 0.36,
    dur: float = 3.0,
    pedal: float | bool = 6.5,
    tuning: str = "pure",
    register: str = "mid",
    tritone: bool = False,
    una_corda: bool = False,
    piano_id: int = 1,
    roll: float = 0.018,
    accent: float = 1.38,
    pan: float | None = None,
    send: float | None = None,
    advance: bool = False,
) -> None:
    """Strike a single piano-bell partial chord (`p/2, p, 3p/2` or `p/4, p/2, p`).

    Does NOT advance time by default (`advance=False`).
    """
    root_hz = _resolve_f0_hz(f0)
    notes = _bell_chord_midis(
        root_hz, partial_p=float(partial_p), tuning=tuning, register=register, tritone=tritone
    )
    eff_acc = 1.05 if una_corda else float(accent)
    play_piano_chord(
        notes,
        amp=amp,
        dur=dur,
        piano_id=piano_id,
        pedal=pedal,
        roll=roll,
        accent=eff_acc,
        una_corda=una_corda,
        top_voicing=1.26,
        bass_voicing=1.20,
        cantabile_top=not tritone,
        pan=pan,
        send=send,
        advance=advance,
    )


def play_piano_peal(
    f0: float | str = _REF_D1_HZ,
    cells: Sequence[tuple[float, float]] = ((16.0, 2.0), (12.0, 2.0), (14.0, 2.0), (8.0, 2.0)),
    amp: float = 0.36,
    aug: float = 1.0,
    tuning: str = "pure",
    register: str = "mid",
    tritone: bool = False,
    una_corda: bool = False,
    piano_id: int = 1,
    swing: bool = False,
    swing_delay: float = 1.0,
    swing_octave: float = 2.0,
    swing_amp_scale: float = 0.76,
    pedal: bool | float = True,
    roll: float = 0.018,
    accent: float = 1.38,
    pan: float | None = None,
    send: float | None = None,
    advance: bool = True,
) -> None:
    """Multi-stroke piano-bell peal across one or both pianos.

    Each stroke in `cells` `(partial_p, beats)` sounds a pedalled piano-bell partial chord.
    When `swing=True`, the opposite piano answers `swing_delay` beats later at `f0 * swing_octave`.
    Advances time by total peal length (`+ swing_delay` if `swing=True`) when `advance=True`.
    """
    root_hz = _resolve_f0_hz(f0)
    cell_list = [(float(p), float(d) * float(aug)) for p, d in cells]
    if not cell_list:
        return

    tot_primary = sum(d for _, d in cell_list)
    answer_pid = 2 if int(piano_id) == 1 else 1
    events: list[tuple[float, int, list[float], float, float, float]] = []

    t_cur = 0.0
    for idx, (p, dur_i) in enumerate(cell_list):
        rem = max(dur_i, tot_primary - t_cur)
        if pedal is False or pedal == 0.0:
            ped_i = 0.0
        elif pedal is True:
            ped_i = min(dur_i * 2.6, rem) + 0.65
        else:
            ped_i = float(pedal)
        a_i = float(amp) * (1.08 if idx == 0 else 1.0)
        ns_1 = _bell_chord_midis(root_hz, p, tuning=tuning, register=register, tritone=tritone)
        events.append((t_cur, int(piano_id), ns_1, a_i, dur_i, ped_i))

        if swing:
            ns_2 = _bell_chord_midis(
                root_hz * float(swing_octave),
                p,
                tuning=tuning,
                register=register,
                tritone=tritone,
            )
            events.append(
                (
                    t_cur + float(swing_delay),
                    answer_pid,
                    ns_2,
                    a_i * float(swing_amp_scale),
                    dur_i,
                    ped_i,
                )
            )
        t_cur += dur_i

    events.sort(key=lambda item: (item[0], item[1]))
    total_span = tot_primary + (float(swing_delay) if swing else 0.0)

    if not advance and len(events) > 1:
        raise ValueError(
            "play_piano_peal(..., advance=False) cannot schedule multi-stroke peals "
            "(strokes 2..N would be dropped); pass advance=True or use play_piano_bell()."
        )

    elapsed = 0.0
    for onset, pid, ns, a_i, dur_i, ped_i in events:
        dt = onset - elapsed
        if dt > 1e-6:
            sleep(dt)
            elapsed += dt
        n_len = len(ns)
        per = a_i / (n_len ** 0.68)
        eff_acc = 1.05 if una_corda else float(accent)
        max_roll = min(float(roll), dur_i * 0.35) if (n_len > 1 and roll > 0.0) else 0.0
        r_step = max_roll / (n_len - 1) if (n_len > 1 and max_roll > 0.0) else 0.0
        for j, m_note in enumerate(sorted(ns)):
            is_top = j == n_len - 1 and n_len > 1
            w = 1.25 if is_top else (1.18 if j == 0 and n_len > 2 else 0.82)
            play_piano(
                m_note,
                amp=per * w,
                dur=dur_i,
                piano_id=pid,
                pedal=ped_i,
                accent=eff_acc * (1.06 if is_top else 1.0),
                una_corda=una_corda,
                cantabile=(not tritone and is_top),
                pan=pan,
                rich=(n_len <= 4),
                send=send,
            )
            if r_step > 0.0 and j < n_len - 1:
                sleep(r_step)
                elapsed += r_step

    if advance:
        rem_end = total_span - elapsed
        if rem_end > 1e-6:
            sleep(rem_end)


def play_piano_resonance(
    fundamentals,
    beats: float,
    amp: float = 0.055,
    attack: float = 0.55,
    partials: Sequence[int] | None = None,
    piano_id: int | None = None,
    pan: float | None = None,
    send: float | None = None,
    advance: bool = True,
) -> None:
    """Sympathetic open-string soundboard resonance bloom over `beats`."""
    f_scale = 2.0 ** (current_transpose_semitones() / 12.0)
    f_list = (
        [_resolve_f0_hz(x) * f_scale for x in fundamentals]
        if isinstance(fundamentals, (list, tuple))
        else [_resolve_f0_hz(fundamentals) * f_scale]
    )
    dur_beats = float(beats)
    is_quiet = float(amp) <= 0.054

    if partials is not None:
        p_tuple = tuple(partials)
        max_rf = 1350.0 if is_quiet else 2400.0
    elif is_quiet:
        p_tuple = (3, 4, 5, 6, 8) if len(f_list) == 1 else (3, 4, 6, 8)
        max_rf = 1350.0
    else:
        p_tuple = (3, 4, 5, 6, 7, 8, 10, 12, 16) if len(f_list) == 1 else (3, 4, 5, 6, 8, 10, 12)
        max_rf = 2400.0

    res_freqs = []
    for f0 in f_list:
        for p_idx in p_tuple:
            rf = float(f0) * float(p_idx)
            if 95.0 <= rf <= max_rf:
                res_freqs.append((p_idx, rf))

    if not res_freqs:
        if advance:
            sleep(dur_beats)
        return
    res_freqs.sort(key=lambda item: item[1])

    folder_path = sample_folder("piano_resonance")

    dyn_factor = _clamp((float(amp) - 0.032) / 0.034, 0.16, 1.15)
    eff_amp = float(amp) * (dyn_factor ** 1.35)
    per_v = (eff_amp * 4.0) / (len(res_freqs) ** 0.65)

    center_pan = 0.0
    if pan is not None:
        center_pan = float(pan)
    elif piano_id == 1:
        center_pan = PIANO_I_PAN
    elif piano_id == 2:
        center_pan = PIANO_II_PAN

    lead_in = min(0.06, dur_beats * 0.02) if advance else 0.0
    stagger_span = 0.44
    max_step = 0.30 if is_quiet else 0.24
    step = min(max_step, (dur_beats * stagger_span) / max(1, len(res_freqs))) if advance else 0.0
    el = 0.0
    if lead_in > 0.0:
        sleep(lead_in)
        el += lead_in

    eff_send = (0.34 if is_quiet else 0.44) if send is None else float(send)
    dyn_norm = _clamp(dyn_factor, 0.0, 1.0)

    for idx, (p_idx, rf) in enumerate(res_freqs):
        oct_p = math.log2(max(rf, 24.0) / _REF_D1_HZ)
        rem = max(0.24, dur_beats - el)
        atk = min(max(1.10, dur_beats * 0.34, float(attack) * 2.1 + 0.12 * idx), rem * 0.50)
        dec = rem * 0.12
        sus = rem * 0.24
        rel = max(0.14, rem - atk - dec - sus - 0.02)
        w_i = 1.06 if 4 <= p_idx <= 12 else (0.76 if p_idx < 4 else 0.90)
        p_pan = _clamp(center_pan + (-0.10 + 0.04 * oct_p) * (0.25 if rf < 220.0 else 0.55), -0.92, 0.92)
        cutoff_hz = _clamp(rf * (3.8 + 3.7 * dyn_norm), 260.0, 1600.0 + 3600.0 * dyn_norm)
        m_pitch = _clamp(_hz_to_midi(rf), 17.0, 96.0)

        if folder_path is not None:
            sample_instrument(
                folder_path,
                m_pitch,
                amp=_clamp(per_v * w_i, 0.002, 1.2),
                pan=p_pan,
                start=round(0.04 + 0.07 * (idx % 9), 3),
                attack=atk,
                decay=dec,
                sustain=sus,
                sustain_level=0.85,
                release=rel,
                cutoff=cutoff_hz,
                send=eff_send,
                loop=True,
                normalize=False,
            )
        else:
            play_hz(
                rf,
                synth="additive",
                partials=(1.0, 0.32, 0.10),
                partial_decay=(0.35, 0.85, 1.45),
                amp=_clamp(per_v * w_i * 0.18, 0.001, 0.45),
                pan=p_pan,
                attack=atk,
                decay=dec,
                sustain=sus,
                sustain_level=0.85,
                release=rel,
                cutoff=min(cutoff_hz, 19800.0),
                send=eff_send,
            )
        if step > 0.0 and idx < len(res_freqs) - 1:
            sleep(step)
            el += step

    if advance:
        rem_sleep = dur_beats - el
        if rem_sleep > 1e-6:
            sleep(rem_sleep)


def play_sympathetic_capture(
    notes: Sequence,
    beats: float,
    amp: float = 0.06,
    pan: float = PIANO_I_PAN,
    attack: float = 0.75,
    harmonics: Sequence[int] = (1, 2),
    send: float = 0.25,
    advance: bool = False,
) -> None:
    """Sympathetic open-string piano resonance excited by specific `notes` and `harmonics`."""
    items = [n for n in notes if n is not None]
    if not items:
        if advance:
            sleep(beats)
        return

    folder_path = sample_folder("piano_resonance")

    dur_beats = float(beats)
    per_v = float(amp) * 3.2 / max(1.0, (len(items) * len(harmonics)) ** 0.65)
    atk = min(float(attack), dur_beats * 0.45)
    rel = max(0.35, dur_beats * 0.35)
    sus = max(0.10, dur_beats - atk - rel * 0.5)

    for note_item in items:
        is_curve, base_m, norm = _parse_pitch_spec(note_item)
        base_m, norm = _apply_active_transpose(is_curve, base_m, norm)
        for h_idx, mult in enumerate(harmonics):
            shift = 12.0 * math.log2(float(mult))
            if base_m + shift > 96.0:
                continue
            if is_curve:
                n_arg = [(t, _clamp(p + shift, 17.0, 96.0)) for t, p in norm]
            else:
                n_arg = _clamp(base_m + shift, 17.0, 96.0)
            w = 1.0 / (float(mult) ** 0.65)
            f = _midi_to_hz(base_m + shift)
            if folder_path is not None:
                sample_instrument(
                    folder_path,
                    n_arg,
                    amp=_clamp(per_v * w, 0.002, 1.0),
                    pan=_clamp(float(pan) + 0.03 * h_idx, -0.95, 0.95),
                    start=round(0.31 + 0.08 * (h_idx % 6), 3),
                    attack=atk,
                    sustain=sus,
                    release=rel,
                    cutoff=_clamp(f * 4.5, 400.0, 4800.0),
                    send=float(send),
                    loop=True,
                    normalize=False,
                )
            else:
                play(
                    n_arg,
                    synth="additive",
                    partials=(1.0, 0.28, 0.08),
                    partial_decay=(0.40, 0.90, 1.50),
                    amp=_clamp(per_v * w * 0.18, 0.001, 0.40),
                    pan=_clamp(float(pan) + 0.03 * h_idx, -0.95, 0.95),
                    attack=atk,
                    sustain=sus,
                    release=rel,
                    cutoff=_clamp(f * 4.5, 400.0, 4800.0),
                    send=float(send),
                )
    if advance:
        sleep(dur_beats)


def play_sub_fundamental(
    dur: float,
    note: float | str | list = 26.0,
    f0: float | str | None = None,
    amp: float = 0.095,
    attack: float = 1.6,
    release: float = 2.4,
    pan: float = 0.0,
    fifth_amp: float = 0.0,
    send: float | None = 0.06,
    advance: bool = True,
) -> None:
    """Sustained ground built from looped low open piano-string resonance (`samples/piano_resonance/`).

    Accepts `f0` (Hz or key name) or `note` (MIDI, name, or pitch curve), layering the
    fundamental, its upper octave, and an optional just fifth (`+19.020` semitones).
    Advances time by `dur` when `advance=True` (default).
    """
    pitch_spec = _hz_to_midi(_resolve_f0_hz(f0)) if f0 is not None else note
    is_curve, base_m, norm = _parse_pitch_spec(pitch_spec)
    base_m, norm = _apply_active_transpose(is_curve, base_m, norm)
    dur_f = float(dur)
    folder_path = sample_folder("piano_resonance")
    atk = min(float(attack), dur_f * 0.45)
    rel = float(release)
    sus = max(0.10, dur_f - atk)
    layers = [(0.0, 1.0), (12.0, 0.55)]
    if fifth_amp > 0.0:
        layers.append((19.01955, min(0.8, float(fifth_amp) / max(1e-4, float(amp)))))
    for idx_l, (semis, w) in enumerate(layers):
        spec = _shift_pitch_spec(is_curve, base_m, norm, semis)
        if is_curve:
            spec = [(t, _clamp(p, 17.0, 96.0)) for t, p in spec]
        else:
            spec = _clamp(spec, 17.0, 96.0)
        if folder_path is not None:
            kw = dict(
                amp=_clamp(float(amp) * 0.58 * w, 0.002, 1.0),
                pan=float(pan),
                start=round(0.17 + 0.11 * idx_l, 3),
                attack=atk,
                sustain=sus,
                release=rel,
                cutoff=900.0 if semis == 0.0 else 1600.0,
                loop=True,
                normalize=True,
            )
            if send is not None:
                kw["send"] = float(send)
            sample_instrument(folder_path, spec, **kw)
        else:
            kw = dict(
                synth="additive",
                partials=(1.0, 0.30, 0.08),
                partial_decay=0.18,
                amp=_clamp(float(amp) * 0.54 * w, 0.002, 0.52),
                pan=float(pan),
                attack=atk,
                sustain=sus,
                release=rel,
                cutoff=380.0 if semis == 0.0 else 720.0,
            )
            if send is not None:
                kw["send"] = float(send)
            play(spec, **kw)
    if advance:
        sleep(dur_f)


# ============================================================================
# 4. ACOUSTIC BELL CONSORT (LARGE, CHURCH, TUBULAR & SMALL BELLS)
# ============================================================================

_ACOUSTIC_BELL_GAIN = 1.9  # Calibrated so bells sit ~6 dB under the choir


def _resolve_bell_pitch_items(
    note,
    f0: float | str | None,
    partial_p: float | None,
    default_partial: float,
    tuning: str = "pure",
) -> list[tuple[bool, float, object]]:
    """Resolve `note` (MIDI, note name, pitch curve, chord, or key name) or `(f0, partial_p)`."""
    t_mode = str(tuning).strip().lower()

    def _from_f0_partial(root_val: float | str, p_val: float) -> tuple[bool, float, object]:
        r_hz = _resolve_f0_hz(root_val)
        m_exact = _partial_midi(float(p_val), r_hz)
        if t_mode in ("12tet", "tempered", "iron", "tritone", "cold", "steel"):
            m_out = float(_nearest_12tet(m_exact))
        else:
            m_out = m_exact
        return False, m_out, m_out

    if note is None:
        root_use = _REF_D1_HZ if f0 is None else f0
        p_use = default_partial if partial_p is None else float(partial_p)
        return [_from_f0_partial(root_use, p_use)]

    if partial_p is not None and f0 is None and isinstance(note, (int, float, str)):
        return [_from_f0_partial(note, float(partial_p))]

    if isinstance(note, str) and not any(ch.isdigit() for ch in note):
        s_low = note.strip().lower()
        if s_low in ("rest", "r", "none"):
            return []
        p_use = default_partial if partial_p is None else float(partial_p)
        return [_from_f0_partial(note, p_use)]

    if isinstance(note, (list, tuple)) and not _is_pitch_curve(note):
        return [_parse_pitch_spec(n) for n in note if n is not None]

    return [_parse_pitch_spec(note)]


def _acoustic_bell(
    items,
    *,
    layout: str,
    amp: float,
    dur: float,
    tuning: str,
    pan: float,
    detune_cents: float,
    roll: float,
    send: float | None,
    advance: bool,
) -> None:
    """Layer recorded instruments to form large, church, tubular, or small bells.

    Each stroke combines a pedalled piano partial-chord with recorded tubular bells +
    struck singing bowl (large/church), recorded tubular bells + vibraphone (tubular),
    or recorded hand chimes + vibraphone (small).
    """
    t_mode = str(tuning).strip().lower()
    if t_mode == "major":
        tierce = 3.8631
    elif t_mode == "minor":
        tierce = 3.1564
    elif t_mode in ("pure", "spectral", "harmonic", "church"):
        tierce = 7.0196
    elif t_mode in ("iron", "tritone"):
        tierce = 6.0
    else:
        tierce = None

    if layout == "large":
        offsets = [-12.0, 0.0] + ([tierce] if tierce is not None else []) + [12.0]
        piano_gain, colour = 0.62, "bowl"
    elif layout == "church":
        offsets = [-12.0, 0.0] + ([tierce] if tierce is not None else []) + [12.0]
        piano_gain, colour = 0.56, "bowl"
    elif layout == "tubular":
        offsets = [0.0] + ([tierce] if tierce == 6.0 else []) + [12.0]
        piano_gain, colour = 0.42, "vibe"
    else:  # small / handbell / carillon
        offsets = [12.0]
        piano_gain, colour = 0.30, "vibe"

    dur_f = max(0.4, float(dur))
    n_items = len(items)
    step = (min(float(roll), dur_f * 0.35) / (n_items - 1)) if (n_items > 1 and roll > 0.0) else 0.0
    piano_id = 1 if float(pan) < 0.0 else 2
    det = float(detune_cents)
    per_item = float(amp) * _ACOUSTIC_BELL_GAIN / (n_items ** 0.6)
    per_note = per_item * piano_gain / (len(offsets) ** 0.55)

    el = 0.0
    tb_folder = sample_folder("tubular_bells")
    hc_folder = sample_folder("hand_chimes")
    for idx, (is_curve, base_m, norm) in enumerate(items):
        for k, off in enumerate(offsets):
            spec = _shift_pitch_spec(is_curve, base_m, norm, off)
            w = 1.0 if off == 0.0 else (0.70 if off < 0.0 else (0.52 if off == tierce else 0.60))
            play_piano(
                spec,
                amp=_clamp(per_note * w * 0.72, 0.004, 0.85),
                dur=dur_f,
                piano_id=piano_id,
                pedal=dur_f,
                accent=1.25 if off == 0.0 else 1.0,
                pan=_clamp(float(pan) + 0.06 * (k - len(offsets) / 2.0), -0.95, 0.95),
                detune_cents=det + (1.35 if layout in ("large", "church") else -1.25),
                send=send,
            )
        # Layer recorded tubular bells (large/church/tubular) or hand chimes (small)
        tr_st = current_transpose_semitones()
        if layout in ("large", "church", "tubular") and tb_folder is not None:
            tb_shift = (-12.0 if layout == "large" else 0.0) + tr_st
            _, tb_norm = _fold_note_to_range(
                is_curve,
                base_m + tb_shift,
                _shift_pitch_spec(is_curve, base_m, norm, tb_shift),
                48.0,
                77.0,
            )
            tb_vel = _pick_vel3(per_item, None)
            pin_tb, pin_det = _pin_note_to_region(tb_folder, tb_norm, det, velocity=tb_vel)
            pin_tb_m, pin_tb_pk = _pinned_start_peak(pin_tb)
            atk_tb, sus_tb, rel_tb = _cap_sample_envelope(
                tb_folder, pin_tb_m, tb_vel, pin_det, 0.002, dur_f * 0.65, max(0.4, dur_f * 0.55),
                peak_midi=pin_tb_pk,
            )
            tb_gain = 0.42 if layout == "large" else (0.48 if layout == "church" else 0.58)
            sample_instrument(
                tb_folder,
                pin_tb,
                amp=_clamp(per_item * tb_gain, 0.004, 0.85),
                pan=float(pan),
                velocity=tb_vel,
                detune_cents=pin_det,
                attack=atk_tb,
                sustain=sus_tb,
                release=rel_tb,
                loop=False,
                normalize=False,
                send=0.32 if send is None else float(send),
            )
        elif layout in ("large", "church", "tubular"):
            tb_shift = (-12.0 if layout == "large" else 0.0) + tr_st
            _, tb_norm = _fold_note_to_range(
                is_curve,
                base_m + tb_shift,
                _shift_pitch_spec(is_curve, base_m, norm, tb_shift),
                36.0 if layout == "large" else 48.0,
                77.0,
            )
            if layout in ("large", "church"):
                t_ratio = (
                    1.1892
                    if t_mode == "minor"
                    else (1.2599 if t_mode == "major" else (1.4142 if t_mode in ("iron", "tritone") else 1.50))
                )
                b_partials = (0.72, 1.0, 0.44, 0.34, 0.22, 0.11)
                b_ratios = (0.5, 1.0, t_ratio, 1.50, 2.0, 2.756)
                b_decay = (0.45, 0.65, 1.05, 1.15, 1.55, 2.25)
                b_gain = 0.13 if layout == "large" else 0.15
            else:
                b_partials = (1.0, 0.55, 0.36, 0.16)
                b_ratios = (1.0, 1.498, 2.0, 2.756)
                b_decay = (0.65, 1.10, 1.65, 2.40)
                b_gain = 0.17
            play(
                tb_norm,
                synth="additive",
                partials=b_partials,
                ratios=b_ratios,
                partial_decay=b_decay,
                amp=_clamp(per_item * b_gain, 0.003, 0.42),
                pan=float(pan),
                detune_cents=det,
                attack=0.002,
                sustain=dur_f * 0.45,
                release=max(0.45, dur_f * 0.65),
                cutoff=6800.0 if layout == "tubular" else 5200.0,
                send=0.32 if send is None else float(send),
            )
        elif layout not in ("large", "church", "tubular") and hc_folder is not None:
            _, hc_norm = _fold_note_to_range(
                is_curve,
                base_m + tr_st,
                _shift_pitch_spec(is_curve, base_m, norm, tr_st),
                48.0,
                96.0,
            )
            pin_hc, pin_det = _pin_note_to_region(hc_folder, hc_norm, det, velocity=None)
            pin_hc_m, pin_hc_pk = _pinned_start_peak(pin_hc)
            atk_hc, sus_hc, rel_hc = _cap_sample_envelope(
                hc_folder, pin_hc_m, None, pin_det, 0.002, dur_f * 0.65, max(0.35, dur_f * 0.55),
                peak_midi=pin_hc_pk,
            )
            sample_instrument(
                hc_folder,
                pin_hc,
                amp=_clamp(per_item * 0.55, 0.004, 0.85),
                pan=float(pan),
                detune_cents=pin_det,
                attack=atk_hc,
                sustain=sus_hc,
                release=rel_hc,
                loop=False,
                normalize=False,
                send=0.30 if send is None else float(send),
            )
        else:
            _, hc_norm = _fold_note_to_range(
                is_curve,
                base_m + tr_st,
                _shift_pitch_spec(is_curve, base_m, norm, tr_st),
                48.0,
                96.0,
            )
            play(
                hc_norm,
                synth="additive",
                partials=(1.0, 0.32, 0.12, 0.04),
                ratios=(1.0, 2.756, 5.404, 8.933),
                partial_decay=(0.70, 1.50, 2.60, 3.80),
                amp=_clamp(per_item * 0.17, 0.003, 0.40),
                pan=float(pan),
                detune_cents=det,
                attack=0.002,
                sustain=dur_f * 0.42,
                release=max(0.35, dur_f * 0.58),
                cutoff=8800.0,
                send=0.30 if send is None else float(send),
            )
        if colour == "bowl":
            _, bowl_norm = _fold_note_to_range(
                is_curve,
                base_m + 12.0,
                _shift_pitch_spec(is_curve, base_m, norm, 12.0),
                48.0,
                78.0,
            )
            play_singing_bowl(
                bowl_norm,
                amp=_clamp(per_item * 0.22, 0.003, 0.55),
                dur=dur_f,
                style="struck",
                pan=float(pan),
                detune_cents=det,
                send=0.34 if send is None else float(send),
            )
        else:
            play_vibraphone(
                norm,
                amp=_clamp(per_item * (0.34 if layout == "tubular" else 0.45), 0.004, 0.75),
                dur=dur_f,
                pan=float(pan),
                detune_cents=det,
                send=0.30 if send is None else float(send),
            )
        if step > 0.0 and idx < n_items - 1:
            sleep(step)
            el += step

    if advance:
        rem = dur_f - el
        if rem > 1e-6:
            sleep(rem)


def _bell_entry(
    layout: str,
    default_partial: float,
    note,
    f0,
    partial_p,
    amp: float,
    dur: float,
    tuning: str,
    pan: float,
    detune_cents: float,
    roll: float,
    send,
    advance: bool,
) -> None:
    items = _resolve_bell_pitch_items(note, f0, partial_p, default_partial=default_partial, tuning=tuning)
    if not items:
        if advance:
            sleep(dur)
        return
    _acoustic_bell(
        items,
        layout=layout,
        amp=amp,
        dur=dur,
        tuning=tuning,
        pan=pan,
        detune_cents=detune_cents,
        roll=roll,
        send=send,
        advance=advance,
    )


def play_large_bell(
    note=None,
    *,
    f0=None,
    partial_p=None,
    amp: float = 0.34,
    dur: float = 8.0,
    tuning: str = "minor",
    pan: float = 0.0,
    detune_cents: float = 0.0,
    roll: float = 0.02,
    send=None,
    advance: bool = False,
) -> None:
    """Great bourdon bell: tubular bell + low pedalled piano strings + struck bowl. Does NOT advance by default."""
    _bell_entry("large", 4.0, note, f0, partial_p, amp, dur, tuning, pan, detune_cents, roll, send, advance)


def play_church_bell(
    note=None,
    *,
    f0=None,
    partial_p=None,
    amp: float = 0.32,
    dur: float = 6.0,
    tuning: str = "minor",
    pan: float = 0.0,
    detune_cents: float = 0.0,
    roll: float = 0.018,
    send=None,
    advance: bool = False,
) -> None:
    """Church bell: tubular bell + pedalled piano partial-chords + struck bowl. Does NOT advance by default."""
    _bell_entry("church", 8.0, note, f0, partial_p, amp, dur, tuning, pan, detune_cents, roll, send, advance)


def play_tubular_bell(
    note=None,
    *,
    f0=None,
    partial_p=None,
    amp: float = 0.30,
    dur: float = 5.0,
    tuning: str = "standard",
    pan: float = 0.0,
    detune_cents: float = 0.0,
    roll: float = 0.015,
    send=None,
    advance: bool = False,
) -> None:
    """Orchestral tubular bell: tubular bells + piano octave (and tritone for 'iron') + vibraphone. Does NOT advance by default."""
    _bell_entry("tubular", 8.0, note, f0, partial_p, amp, dur, tuning, pan, detune_cents, roll, send, advance)


def play_small_bell(
    note=None,
    *,
    f0=None,
    partial_p=None,
    amp: float = 0.28,
    dur: float = 3.6,
    tuning: str = "handbell",
    pan: float = 0.0,
    detune_cents: float = 0.0,
    roll: float = 0.012,
    send=None,
    advance: bool = False,
) -> None:
    """Handbell / carillon: liturgical hand chimes + struck vibraphone + high piano octave. Does NOT advance by default."""
    _bell_entry("small", 16.0, note, f0, partial_p, amp, dur, tuning, pan, detune_cents, roll, send, advance)


def play_bell(
    note=None,
    kind: str = "church",
    *,
    f0: float | str | None = None,
    partial_p: float | None = None,
    amp: float = 0.32,
    dur: float | None = None,
    tuning: str | None = None,
    pan: float = 0.0,
    detune_cents: float = 0.0,
    roll: float = 0.018,
    send: float | None = None,
    advance: bool = False,
) -> None:
    """Unified bell dispatcher for `'large'`, `'church'`, `'tubular'`, and `'small'` bells.

    Does NOT advance time by default (`advance=False`).
    """
    k = str(kind).strip().lower()
    common = dict(
        f0=f0,
        partial_p=partial_p,
        amp=amp,
        pan=pan,
        detune_cents=detune_cents,
        roll=roll,
        send=send,
        advance=advance,
    )
    if k in ("large", "bourdon", "great", "low"):
        play_large_bell(note, dur=8.0 if dur is None else dur, tuning="minor" if tuning is None else tuning, **common)
    elif k in ("tubular", "chime", "chimes", "orchestral", "cold", "steel"):
        eff_tuning = ("cold" if k in ("cold", "steel") else "standard") if tuning is None else tuning
        play_tubular_bell(
            note,
            dur=(3.2 if k in ("cold", "steel") else 5.0) if dur is None else dur,
            tuning=eff_tuning,
            **common,
        )
    elif k in ("small", "handbell", "carillon", "aegean", "epicycle", "high", "distant"):
        eff_tuning = ("carillon" if k == "carillon" else "handbell") if tuning is None else tuning
        play_small_bell(note, dur=3.6 if dur is None else dur, tuning=eff_tuning, **common)
    else:
        eff_tuning = (
            "pure"
            if k == "spectral"
            else ("iron" if k in ("iron", "tower", "tritone") else "minor")
        ) if tuning is None else tuning
        play_church_bell(note, dur=6.0 if dur is None else dur, tuning=eff_tuning, **common)


def play_spectral_bell(note=None, **kwargs) -> None:
    """Beatless harmonic-series cathedral bell (`play_church_bell(..., tuning='pure')`)."""
    kwargs.setdefault("tuning", "pure")
    play_church_bell(note, **kwargs)


def play_iron_tower_bell(note=None, **kwargs) -> None:
    """Cast-iron tower bell with tritone clang (`play_church_bell(..., tuning='iron')`)."""
    kwargs.setdefault("tuning", "iron")
    play_church_bell(note, **kwargs)


def play_cold_chime(note=None, **kwargs) -> None:
    """Crisp, short-damped steel chime (`play_tubular_bell(..., tuning='cold')`)."""
    kwargs.setdefault("tuning", "cold")
    kwargs.setdefault("dur", 3.0)
    play_tubular_bell(note, **kwargs)


# ============================================================================
# 5. SOUNDIRON OLYMPUS VOCAL ENGINE (7 SOLOISTS + MARS/VENUS SYMPHONIC CHOIR)
# ============================================================================

CHOIR_VOICES = {
    "soprano_1": {"pan": -0.42, "default_amp": 0.110, "section": "women", "seed": 7, "micro_det": +0.55},
    "tenor": {"pan": -0.22, "default_amp": 0.106, "section": "men", "seed": 23, "micro_det": -0.45},
    "soprano_2": {"pan": +0.42, "default_amp": 0.108, "section": "women", "seed": 49, "micro_det": -0.60},
    "bass_1": {"pan": +0.22, "default_amp": 0.106, "section": "men", "seed": 71, "micro_det": +0.65},
    "alto": {"pan": -0.06, "default_amp": 0.108, "section": "women", "seed": 37, "micro_det": +0.35},
    "basso_profondo": {"pan": +0.04, "default_amp": 0.110, "section": "men", "seed": 89, "micro_det": -0.30},
    "solo": {"pan": 0.00, "default_amp": 0.120, "section": "auto", "seed": 13, "micro_det": 0.0},
}

_OLYMPUS_INDEX_CACHE: dict | None = None
_DEFAULT_VOCAL_ENSEMBLE: str = "solo"

_WORD_DEFAULT_RELEASES: dict[str, str] = {
    "amen": "en",
    "adoramus": "oos",
    "crucifixus": "oos",
    "sanctus": "oos",
    "dominum": "oom",
    "semperchristum": "oom",
    "semperchristum_mm": "mm",
    "semperchristum_oo": "oom",
    "origin": "in",
    "salvatoris": "ees",
    "gospodt": "odt",
    "nashikh": "ihk",
    "yesidush": "oosh",
}

_WORD_ALIASES: dict[str, str] = {
    "kyrie": "kyria",
    "benedicti": "benedicte",
    "dienomine": "deinomine",
    "sempercristum": "semperchristum",
    "djevo": "devo",
    "gospod": "gospodt",
    "maria": "mariye",
    "rodilla": "rodila",
    "s'toboyu": "stoboyu",
    "yako_spasa": "yakospasa",
    "yako spasa": "yakospasa",
}

_LATIN_WORDS = frozenset({
    "adoramus", "amen", "benedicte", "crucifixus", "deinomine", "dominum",
    "excrux", "exora", "gloria", "kyria", "oratsio", "origin", "salvatoris",
    "sanctus", "semperchristum", "semperchristum_mm", "semperchristum_oo",
})
_SLAVONIC_WORDS = frozenset({
    "blagoslovena", "bogoroditse", "devo", "drago", "gospodt", "mariye",
    "nashikh", "raduisya", "rodila", "stoboyu", "tvoyego", "yakospasa", "yesidush",
})


def _get_olympus_index() -> dict:
    """Lazily load and cache `samples/olympus_index.json`."""
    global _OLYMPUS_INDEX_CACHE
    if _OLYMPUS_INDEX_CACHE is None:
        idx_path = SAMPLE_PATHS["olympus_index"]
        if not os.path.isfile(idx_path):
            raise FileNotFoundError(f"Olympus index not found at {idx_path}.")
        with open(idx_path, "r", encoding="utf-8") as f:
            _OLYMPUS_INDEX_CACHE = json.load(f)
    return _OLYMPUS_INDEX_CACHE


def _olympus_bank_dir(bank: dict) -> str:
    return os.path.join(SAMPLES_ROOT, bank["dir"])


def use_vocal_ensemble(mode: str = "solo") -> str:
    """Set default Olympus vocal ensemble (`'solo'`, `'choir'`, or `'blend'`)."""
    global _DEFAULT_VOCAL_ENSEMBLE
    m = str(mode).strip().lower()
    if m not in ("solo", "choir", "blend"):
        raise ValueError(f"ensemble must be 'solo', 'choir', or 'blend', got {mode!r}")
    prev = _DEFAULT_VOCAL_ENSEMBLE
    _DEFAULT_VOCAL_ENSEMBLE = m
    return prev


def _normalize_olympus_vowel(vowel: str | None) -> str:
    v = str(vowel).strip().lower() if vowel is not None else "ah"
    if v in ("mm", "m", "hum"):
        return "mm"
    if v in ("u", "uu", "oo", "ooh"):
        return "oo"
    if v in ("o", "oh"):
        return "oh"
    if v in ("e", "eh"):
        return "eh"
    if v in ("i", "ii", "ee", "vowels"):
        return "ee"
    if v in ("ih",):
        return "ih"
    return "ah"


def _normalize_olympus_word(word: str) -> str:
    w = str(word).strip().lower().replace("-", "_")
    return _WORD_ALIASES.get(w, w)


def _bank_stretch(bank: dict, midi_pitch: float, end_midi: float | None = None) -> float:
    notes = bank.get("notes", {})
    if not notes:
        return 999.0
    midis = [float(n["nominal_midi"]) for n in notes.values()]
    s0 = min(abs(float(midi_pitch) - m) for m in midis)
    if end_midi is not None:
        s1 = min(abs(float(end_midi) - m) for m in midis)
        return max(s0, s1)
    return s0


def _lookup_bank_note_entry(bank: dict, root_midi: float, vel_label: str | None = None) -> dict | None:
    notes = bank.get("notes", {})
    m_int = int(round(float(root_midi)))
    if vel_label:
        cand = notes.get(f"{m_int}_{vel_label}")
        if cand is not None:
            return cand
    cand = notes.get(str(m_int))
    if cand is not None:
        return cand
    for v in ("f", "p"):
        cand = notes.get(f"{m_int}_{v}")
        if cand is not None:
            return cand
    best = None
    best_d = 999.0
    for n in notes.values():
        d = abs(float(n["nominal_midi"]) - float(root_midi))
        if d < best_d:
            best_d = d
            best = n
    return best


def _soloist_priority_for_voice(
    voice: str,
    midi_pitch: float,
    *,
    explicit_soloist: str | None = None,
    word: str | None = None,
    vibrato: bool = True,
) -> list[str]:
    if explicit_soloist:
        s = str(explicit_soloist).strip().lower()
        if not vibrato:
            return [s, "soprano_2", "alto_1", "tenor_2", "bass"]
        return [s, "soprano_1", "alto_1", "tenor_1", "tenor_2", "bass"]

    is_latin = bool(word and (word in _LATIN_WORDS or word.startswith("long_")))
    is_slav = bool(word and word in _SLAVONIC_WORDS)
    v = str(voice).strip().lower()

    if not vibrato:
        # Route strictly to straight-tone Olympus soloists (soprano_2, alto_1, tenor_2, bass)
        if v == "soprano_1":
            if is_latin and midi_pitch <= 78.5:
                return ["alto_1", "soprano_2"]
            return ["soprano_2", "alto_1"]
        if v == "soprano_2":
            if is_latin and midi_pitch <= 78.5:
                return ["alto_1", "soprano_2"]
            return ["soprano_2", "alto_1"] if midi_pitch >= 58.5 else ["alto_1", "soprano_2"]
        if v == "alto":
            return ["alto_1", "soprano_2", "tenor_2"]
        if v == "tenor":
            return ["tenor_2", "bass", "alto_1"] if midi_pitch <= 63.3 else ["alto_1", "tenor_2", "bass"]
        if v in ("bass_1", "basso_profondo"):
            return ["bass", "tenor_2", "alto_1"]
        if midi_pitch >= 67.0:
            return ["alto_1", "soprano_2"] if (is_latin and midi_pitch <= 78.5) else ["soprano_2", "alto_1"]
        if midi_pitch >= 56.0:
            return ["alto_1", "soprano_2", "tenor_2"]
        if midi_pitch >= 46.0:
            return ["tenor_2", "bass", "alto_1"]
        return ["bass", "tenor_2"]

    if v == "soprano_1":
        if is_slav:
            return ["soprano_2", "alto_2", "soprano_1"]
        return ["soprano_1", "soprano_2", "alto_1"]
    if v == "soprano_2":
        if is_latin:
            # Distinct soloist from soprano_1 whenever Alto 1 covers the pitch (<= F#5), else Soprano 1
            return ["alto_1", "soprano_1"] if midi_pitch <= 78.5 else ["soprano_1", "alto_1"]
        return ["soprano_2", "soprano_1", "alto_1"] if midi_pitch >= 58.5 else ["alto_1", "soprano_1", "soprano_2"]
    if v == "alto":
        if is_slav:
            return ["alto_2", "soprano_2", "tenor_1"]
        return ["alto_1", "alto_2", "tenor_1", "soprano_1"]
    if v == "tenor":
        if is_latin:
            return ["tenor_2", "bass", "alto_1"] if midi_pitch <= 63.0 else ["alto_1", "tenor_2"]
        if is_slav:
            return ["tenor_1", "bass", "alto_2"]
        # Pure vowels: Tenor 1 spans D#3..A4 (51..69), Tenor 2 spans B2..C#4 (47..61)
        return ["tenor_1", "tenor_2", "bass"] if midi_pitch >= 50.0 else ["tenor_2", "bass", "tenor_1"]
    if v in ("bass_1", "basso_profondo"):
        return ["bass", "tenor_2", "tenor_1"]
    # Auto ("solo" voice)
    if midi_pitch >= 67.0:
        return ["soprano_2", "soprano_1", "alto_1"] if is_slav else ["soprano_1", "alto_1", "soprano_2"]
    if midi_pitch >= 56.0:
        return ["alto_2", "alto_1", "tenor_1"] if is_slav else ["alto_1", "soprano_1", "tenor_1"]
    if midi_pitch >= 49.0:
        return ["tenor_1", "tenor_2", "bass"] if not is_latin else ["tenor_2", "bass", "tenor_1"]
    return ["bass", "tenor_2"]


def _choir_sections_for_voice(voice: str, midi_pitch: float) -> list[str]:
    sec = str(CHOIR_VOICES.get(voice, {}).get("section", "auto"))
    if sec == "men":
        return ["men", "women"] if midi_pitch <= 68.5 else ["women", "men"]
    if sec == "women":
        return ["women", "men"] if midi_pitch >= 53.5 else ["men", "women"]
    return ["women", "men"] if midi_pitch >= 60.0 else ["men", "women"]


_BASS_VIB_SUSTAIN_BANKS: dict[str, str] = {
    "ah": "solo_bass_word_raduisya",
    "oh": "solo_bass_word_devo",
    "eh": "solo_bass_word_mariye",
    "ee": "solo_bass_word_nashikh",
    "ih": "solo_bass_word_nashikh",
    "oo": "solo_bass_word_stoboyu",
}

_OLYMPUS_RAW_SOLOISTS_ROOT = os.path.join(
    SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "soloists"
)
_SOLO_STAC_SPECS: dict[str, tuple[str, int, int]] = {
    # soloist_key -> (rel_staccato_dir, default_base_midi, slav_12_base_midi)
    "bass": ("bass/staccato", 39, 38),
    "tenor_1": ("tenor 1/staccato/1", 51, 51),
    "tenor_2": ("tenor 2/staccato", 47, 47),
    "alto_1": ("alto 1 latin/staccato", 55, 55),
    "alto_2": ("alto 2 slavonic/staccato", 58, 58),
    "soprano_1": ("soprano 1 latin/staccato", 58, 58),
    "soprano_2": ("soprano 2 slavonic/staccato", 60, 60),
}
_SOLO_STAC_SYL_ALIASES: dict[str, tuple[str, ...]] = {
    "a": ("ah", "ah 1"),
    "ah": ("ah", "ah 1"),
    "e": ("eh", "eh 1"),
    "eh": ("eh", "eh 1"),
    "i": ("ee", "ih"),
    "ee": ("ee", "ih"),
    "ih": ("ih", "ee"),
    "o": ("oh",),
    "oh": ("oh",),
    "u": ("oo",),
    "oo": ("oo",),
    "ooh": ("oo",),
    "voh": ("vo", "oh"),
    "vo": ("vo", "oh"),
    "la": ("la", "lah", "law"),
    "lah": ("lah", "la", "law"),
}
_SOLO_STAC_CACHE: dict[tuple[str, str], list[list[dict]] | None] = {}
_SOLO_STAC_STATS_CACHE: dict[str, tuple[float, float]] = {}
_SOLO_STAC_RR_COUNTER: int = 0


def _stac_idx_rr(fname: str) -> tuple[int | None, int]:
    stem = re.sub(r"_[ab]$", "", Path(fname).stem.lower())
    m_rr = re.search(r"_r(\d+)$", stem)
    rr = 1
    if m_rr:
        rr = int(m_rr.group(1))
        stem = stem[: m_rr.start()]
    else:
        m_vrr = re.search(r"_(\d{2})_0?([1-4])$", stem)
        if m_vrr:
            return int(m_vrr.group(1)), int(m_vrr.group(2))
    if re.search(r"_(\d{2})_2$", stem):
        return None, 99
    m_idx = re.search(r"_(\d{1,2})$", stem)
    return (int(m_idx.group(1)), rr) if m_idx else (None, rr)


def _get_stac_rms_peak(fp: str) -> tuple[float, float]:
    """Measure active short-syllable RMS (35..360 ms) and peak of a soloist staccato WAV."""
    if fp not in _SOLO_STAC_STATS_CACHE:
        buf = get_sample(fp)
        left = np.asarray(buf.left, dtype=np.float32)
        right = np.asarray(buf.right, dtype=np.float32)
        sr = buf.sample_rate
        i0 = min(len(left) - 1, int(0.035 * sr))
        i1 = min(len(left), max(i0 + 1, int(0.360 * sr)))
        rms = float(np.sqrt(0.5 * (np.mean(left[i0:i1] ** 2) + np.mean(right[i0:i1] ** 2))))
        peak = float(max(np.max(np.abs(left)), np.max(np.abs(right))))
        _SOLO_STAC_STATS_CACHE[fp] = (max(0.008, rms), max(0.02, peak))
    return _SOLO_STAC_STATS_CACHE[fp]


def _get_soloist_staccato_rr_banks(soloist_key: str, syl_raw: str) -> list[list[dict]] | None:
    """Lazily build cached inline sample-region lists (grouped by round-robin)
    for `soloist_key` and staccato syllable `syl_raw`."""
    spec = _SOLO_STAC_SPECS.get(soloist_key)
    if spec is None or not os.path.isdir(_OLYMPUS_RAW_SOLOISTS_ROOT):
        return None
    syl_norm = str(syl_raw).strip().lower()
    cache_key = (soloist_key, syl_norm)
    if cache_key in _SOLO_STAC_CACHE:
        return _SOLO_STAC_CACHE[cache_key]

    rel_dir, base_def, base_slav12 = spec
    stac_root = os.path.join(_OLYMPUS_RAW_SOLOISTS_ROOT, rel_dir)
    if not os.path.isdir(stac_root):
        _SOLO_STAC_CACHE[cache_key] = None
        return None

    try_names = _SOLO_STAC_SYL_ALIASES.get(syl_norm, (syl_norm,))
    entries = {e.lower(): e for e in os.listdir(stac_root)}
    chosen_sub = None
    for cand in try_names:
        if cand in entries:
            chosen_sub = os.path.join(stac_root, entries[cand])
            break
    if chosen_sub is None or not os.path.isdir(chosen_sub):
        _SOLO_STAC_CACHE[cache_key] = None
        return None

    # Collect Mic A files grouped by (vel_tag, effective_rr) -> {idx: abs_path}
    by_vel_rr: dict[tuple[str, int], dict[int, str]] = {}
    for root, dirs, files in os.walk(chosen_sub):
        dirs[:] = sorted(
            d for d in dirs if d.lower() not in ("b", "b1", "b2", "__ni_smpl_add__", "alt")
        )
        rel_parts = [p.lower() for p in Path(root).relative_to(chosen_sub).parts]
        vel_tag = "f" if "f" in rel_parts else ("p" if "p" in rel_parts else "")
        dir_rr = next((int(p) for p in reversed(rel_parts) if p in ("1", "2", "3", "4")), 1)
        for fn in sorted(files):
            fn_l = fn.lower()
            if not fn_l.endswith(".wav") or fn_l.endswith("_b.wav") or "_alt_" in fn_l:
                continue
            idx, file_rr = _stac_idx_rr(fn)
            if idx is None or file_rr == 99:
                continue
            eff_rr = file_rr if file_rr > 1 else dir_rr
            by_vel_rr.setdefault((vel_tag, eff_rr), {})[idx] = os.path.join(root, fn)

    if not by_vel_rr:
        _SOLO_STAC_CACHE[cache_key] = None
        return None

    vels = sorted({v for v, _ in by_vel_rr})
    max_rr = max(r for _, r in by_vel_rr)
    rr_lists: list[list[dict]] = []
    for rr in range(1, max_rr + 1):
        regions: list[dict] = []
        for v in vels:
            # Wrap to available RRs for this velocity layer (e.g. p has 2 RRs while f has 3)
            avail_rrs = sorted(r for (vt, r) in by_vel_rr if vt == v)
            if not avail_rrs:
                continue
            pick_rr = avail_rrs[(rr - 1) % len(avail_rrs)]
            idx_map = by_vel_rr[(v, pick_rr)]
            base_m = base_slav12 if (soloist_key == "bass" and len(idx_map) >= 12) else base_def
            for idx, fp in sorted(idx_map.items()):
                reg: dict = {"file": fp, "root": float(base_m + 2 * (idx - 1))}
                if v:
                    reg["velocity"] = v
                regions.append(reg)
        if regions:
            rr_lists.append(regions)

    _SOLO_STAC_CACHE[cache_key] = rr_lists if rr_lists else None
    return _SOLO_STAC_CACHE[cache_key]


def _select_olympus_bank(
    *,
    ensemble: str,
    voice: str,
    midi_pitch: float,
    end_midi: float | None = None,
    vowel: str = "ah",
    word: str | None = None,
    syllable: str | None = None,
    prefer_attack: bool = False,
    explicit_soloist: str | None = None,
    vibrato: bool = True,
) -> dict | None:
    """Resolve the best-matching Olympus bank dict from `samples/olympus_index.json`."""
    banks = _get_olympus_index()["banks"]
    candidates: list[str] = []

    if word:
        w = _normalize_olympus_word(word)
        w_list = [w]
        if w == "semperchristum":
            w_list.extend(["semperchristum_mm", "semperchristum_oo"])
        if ensemble == "solo":
            for sol in _soloist_priority_for_voice(
                voice, midi_pitch, explicit_soloist=explicit_soloist, word=w, vibrato=vibrato
            ):
                for wk in w_list:
                    candidates.append(f"solo_{sol}_word_{wk}")
        for sec in _choir_sections_for_voice(voice, midi_pitch):
            for wk in w_list:
                candidates.append(f"choir_{sec}_word_{wk}")
    elif syllable:
        syl = str(syllable).strip().lower()
        for sec in _choir_sections_for_voice(voice, midi_pitch):
            candidates.append(f"choir_{sec}_syl_{syl}")
            candidates.append(f"choir_{sec}_att_{syl}")
        # Allow fallback if syllable only exists in opposite choir section
        for sec in ("men", "women"):
            candidates.append(f"choir_{sec}_syl_{syl}")
            candidates.append(f"choir_{sec}_att_{syl}")
    else:
        vow = _normalize_olympus_vowel(vowel)
        vow_fallbacks = {
            "mm": ("mm", "oo", "oh", "ah"),
            "oo": ("oo", "oh", "mm", "ah"),
            "oh": ("oh", "oo", "ah", "eh"),
            "eh": ("eh", "ee", "ah", "oh"),
            "ee": ("ee", "ih", "eh", "ah"),
            "ih": ("ih", "ee", "eh", "ah"),
            "ah": ("ah", "oh", "eh", "oo"),
        }.get(vow, ("ah", "oh", "eh", "oo"))

        if ensemble == "solo":
            sols = _soloist_priority_for_voice(voice, midi_pitch, explicit_soloist=explicit_soloist, vibrato=vibrato)
            for v_try in vow_fallbacks:
                for sol in sols:
                    if vibrato and sol == "bass":
                        vib_bk = _BASS_VIB_SUSTAIN_BANKS.get(v_try)
                        if vib_bk and vib_bk in banks:
                            candidates.append(vib_bk)
                    candidates.append(f"solo_{sol}_sus_{v_try}")
        secs = _choir_sections_for_voice(voice, midi_pitch)
        for v_try in vow_fallbacks:
            for sec in secs:
                if prefer_attack:
                    candidates.append(f"choir_{sec}_att_{v_try}")
                    candidates.append(f"choir_{sec}_sus_{v_try}")
                else:
                    candidates.append(f"choir_{sec}_sus_{v_try}")
                    candidates.append(f"choir_{sec}_att_{v_try}")

    # Pick first candidate whose stretch <= 2.3 st (leaving headroom for cal_cents & portamento)
    best_bank = None
    best_sh = 999.0
    seen: set[str] = set()
    exp_prefix = f"solo_{str(explicit_soloist).strip().lower()}_" if explicit_soloist else None
    for bkey in candidates:
        if bkey in seen:
            continue
        seen.add(bkey)
        bank = banks.get(bkey)
        if bank is None:
            continue
        sh = _bank_stretch(bank, midi_pitch, end_midi=end_midi)
        max_ok = 2.65 if (exp_prefix and bkey.startswith(exp_prefix)) else 2.3
        if sh <= max_ok:
            return bank
        if sh < best_sh:
            best_sh = sh
            best_bank = bank
    return best_bank


def _select_olympus_release_bank(bank: dict, release_syl: str, midi_pitch: float) -> dict | None:
    banks = _get_olympus_index()["banks"]
    syl = str(release_syl).strip().lower()
    grp = bank.get("group", "")
    cands: list[str] = []
    if grp.startswith("solo_"):
        sol = grp[5:]
        cands.append(f"solo_{sol}_rel_{syl}")
        if sol in ("soprano_2", "alto_2"):
            cands.append(f"solo_soprano_1_rel_{syl}")
            cands.append(f"solo_alto_1_rel_{syl}")
        if sol == "tenor_1":
            cands.append(f"solo_tenor_2_rel_{syl}")
            cands.append(f"solo_bass_rel_{syl}")
    sec = "women" if (grp.endswith("women") or "soprano" in grp or "alto" in grp) else "men"
    cands.append(f"choir_{sec}_rel_{syl}")
    cands.append(f"choir_{'men' if sec == 'women' else 'women'}_rel_{syl}")
    for c in cands:
        rb = banks.get(c)
        if rb is not None and _bank_stretch(rb, midi_pitch) <= 3.5:
            return rb
    for c in cands:
        rb = banks.get(c)
        if rb is not None:
            return rb
    return None


def _calibrated_olympus_amp(
    entry: dict | None,
    folder_path: str,
    base_midi: float,
    vel_arg,
    base_amp: float,
    voice: str,
    vowel: str,
    guarded: bool,
    is_solo: bool,
) -> float:
    if entry is not None:
        s_rms = max(0.005, float(entry.get("rms", 0.08)))
        s_peak = max(0.015, float(entry.get("peak", 0.30)))
    else:
        s_rms, s_peak = _get_sample_rms_peak(folder_path, base_midi, vel_arg)

    vow = _normalize_olympus_vowel(vowel)
    vowel_scale = (
        0.84
        if vow == "mm"
        else (0.92 if vow in ("oo", "oh") else (0.96 if vow in ("eh", "ee", "ih") else 1.00))
    )
    # Soloists have higher crest factor and brighter intimacy than massed choir
    ens_scale = 0.92 if is_solo else 1.00
    norm_gain = (0.148 * vowel_scale * ens_scale) / s_rms
    voice_trim = 0.88 if guarded else (0.95 if voice == "basso_profondo" else 1.0)
    s_amp = base_amp * voice_trim * 1.48 * norm_gain
    max_safe = (base_amp * voice_trim * 2.35) / s_peak
    return _clamp(min(s_amp, max_safe), 0.002, 1.35)


def _curve_glide_end_beat(norm_note, is_curve: bool) -> float:
    """Return the beat where pitch motion ends in a breakpoint pitch curve (or `0.0`)."""
    if not is_curve or not isinstance(norm_note, (list, tuple)) or len(norm_note) < 2:
        return 0.0
    t_end = 0.0
    prev_p = float(norm_note[0][1])
    for t, p in norm_note[1:]:
        p_f = float(p)
        if abs(p_f - prev_p) > 1e-4:
            t_end = float(t)
        prev_p = p_f
    return t_end


def _extract_vowel_stages(
    vowel: str | list | tuple,
    target_vowel: str | None,
    sounding: float,
    glide_end_beat: float = 0.0,
) -> list[tuple[float, str]]:
    raw: list[tuple[float, str]] = []
    if isinstance(vowel, (list, tuple)) and len(vowel) > 0:
        for t, v in vowel:
            raw.append((_clamp(float(t), 0.0, sounding * 0.92), _normalize_olympus_vowel(v)))
    else:
        t0 = _normalize_olympus_vowel(str(vowel))
        raw.append((0.0, t0))
        if target_vowel is not None:
            t1 = _normalize_olympus_vowel(str(target_vowel))
            if t1 != t0:
                if glide_end_beat > 0.0 and glide_end_beat + 0.35 <= sounding * 0.84:
                    t_morph = round(_clamp(glide_end_beat + 0.35, sounding * 0.48, sounding * 0.82), 3)
                else:
                    t_morph = round(sounding * 0.48, 3)
                raw.append((t_morph, t1))

    dedup: list[tuple[float, str]] = []
    for t, tier in raw:
        if not dedup or dedup[-1][1] != tier:
            dedup.append((t, tier))
    return dedup if dedup else [(0.0, "ah")]


# --- Legato memory -----------------------------------------------------------
_LEGATO_STATE: dict[tuple[int, str, str], tuple[float, float]] = {}
_LEGATO_TOL_EARLY = 0.06
_LEGATO_TOL_LATE = 0.12 + 1e-6
_LEGATO_XFADE_SEC = 0.10


def _legato_key(voice: str) -> tuple[int, str, str]:
    clk = get_current_clock()
    clk_id = id(clk) if clk is not None else 0
    try:
        from monochord.dsl.context import get_timeline_context

        src = get_timeline_context().source_name or "main"
    except Exception:
        src = "main"
    return (clk_id, str(src), str(voice))


def _parse_seconds_opt(val: float | str | None) -> float | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return max(0.0, float(val))
    s = str(val).strip().lower()
    if s.endswith("ms"):
        return max(0.0, float(s[:-2].strip()) / 1000.0)
    if s.endswith("s"):
        return max(0.0, float(s[:-1].strip()))
    return max(0.0, float(s))


def _emit_soloist_staccato_layer(
    *,
    voice: str,
    stac_syl: str,
    explicit_soloist: str | None,
    vibrato: bool,
    note_in,
    anchor_midi: float,
    seg_midi: float,
    eff_det: float,
    vel_norm: float,
    base_amp: float,
    vowel_name: str,
    eff_pan: float,
    att_b: float,
    sus_b: float,
    rel_b: float,
    s_send: float | None,
    amp_scale: float = 1.0,
) -> bool:
    """Emit a calibrated Olympus soloist staccato syllable via inline region lists.
    Returns `True` if a matching soloist staccato bank within pitch range was emitted."""
    global _SOLO_STAC_RR_COUNTER
    sols = _soloist_priority_for_voice(
        voice, anchor_midi, explicit_soloist=explicit_soloist, vibrato=vibrato
    )
    chosen_regions: list[dict] | None = None
    for sol in sols:
        rr_lists = _get_soloist_staccato_rr_banks(sol, stac_syl)
        if not rr_lists:
            continue
        min_d = min(abs(float(r["root"]) - anchor_midi) for r in rr_lists[0])
        if min_d <= 2.6:
            chosen_regions = rr_lists[_SOLO_STAC_RR_COUNTER % len(rr_lists)]
            _SOLO_STAC_RR_COUNTER += 1
            break
    if chosen_regions is None:
        return False

    vels_present = {r.get("velocity") for r in chosen_regions if r.get("velocity")}
    if vels_present:
        vel_sel: object = (
            "p"
            if (vel_norm < 0.52 and "p" in vels_present)
            else ("f" if "f" in vels_present else sorted(vels_present)[0])
        )
    else:
        vel_sel = None

    inst_map = get_sample_instrument(chosen_regions)
    reg0, _ = inst_map.select(anchor_midi, velocity=vel_sel)
    root_m = float(reg0.root_midi)
    start_m = float(note_in[0][1]) if _is_pitch_curve(note_in) else float(note_in)
    shift_m = root_m - start_m
    det_emit = round(eff_det + (start_m - root_m) * 100.0, 4)
    if _is_pitch_curve(note_in):
        note_emit: object = [(t, round(float(p) + shift_m, 5)) for t, p in note_in]
    else:
        note_emit = root_m

    s_rms, s_peak = _get_stac_rms_peak(reg0.filepath)
    stac_entry = {"rms": s_rms, "peak": s_peak}
    s_amp = _calibrated_olympus_amp(
        stac_entry, reg0.filepath, anchor_midi, vel_sel, base_amp * amp_scale, voice, vowel_name, False, True
    )
    seg_peak = max(float(p) for _, p in note_in) if _is_pitch_curve(note_in) else seg_midi
    att_c = min(att_b, 0.025)
    sus_c = max(0.06, sus_b + max(0.0, att_b - att_c))
    rel_c = max(0.18, rel_b)
    att_c, sus_c, rel_c = _cap_sample_envelope(
        chosen_regions, root_m, vel_sel, det_emit, att_c, sus_c, rel_c, peak_midi=seg_peak, start_frac=0.0
    )
    si_kwargs: dict = dict(
        amp=s_amp,
        pan=eff_pan,
        detune_cents=det_emit,
        start="0.0s",
        attack=att_c,
        sustain=sus_c,
        release=rel_c,
        loop=False,
        normalize=False,
    )
    if vel_sel is not None:
        si_kwargs["velocity"] = vel_sel
    if s_send is not None:
        si_kwargs["send"] = s_send
    sample_instrument(chosen_regions, note_emit, **si_kwargs)
    return True


def _olympus_loop_hi(
    dur_s: float,
    le: float,
    l_lo: float,
    rel_c: float,
    eff_rate: float,
    release_syl: str | None,
) -> float:
    rel_tail_s = (
        0.04
        if release_syl
        else min(1.10, max(0.06, _beats_to_seconds_span(rel_c) * eff_rate + 0.04))
    )
    l_hi = min(dur_s - rel_tail_s, le - rel_tail_s)
    if l_hi - l_lo < 0.45:
        l_hi = min(dur_s - 0.04, le - 0.04)
    return l_hi


def _emit_olympus_layer(
    *,
    bank: dict,
    note_in,
    anchor_midi: float,
    seg_midi: float,
    eff_det: float,
    vel_norm: float,
    base_amp: float,
    voice: str,
    vowel_name: str,
    eff_pan: float,
    att_b: float,
    sus_b: float,
    rel_b: float,
    s_send: float | None,
    h_idx: int,
    apply_lean: bool,
    lean_lo: float,
    lean_b: float,
    play_from_start: bool,
    release_syl: str | None = None,
    release_amp: float = 0.24,
    start_s: float | None = None,
    finish_s: float | None = None,
    amp_env_override: list[tuple[float, float]] | None = None,
    amp_scale: float = 1.0,
) -> None:
    """Emit one calibrated Olympus `sample_instrument` event with `cal_cents` & `smpl` loop support."""
    fp = _olympus_bank_dir(bank)
    vel_layers = bank.get("vel_layers") or []
    if vel_layers:
        vel_sel: object = (
            "p"
            if (vel_norm < 0.55 and "p" in vel_layers)
            else ("f" if "f" in vel_layers else vel_layers[0])
        )
    else:
        vel_sel = None

    inst_map = get_sample_instrument(fp)
    reg0, _ = inst_map.select(anchor_midi, velocity=vel_sel)
    root_m = float(reg0.root_midi)
    entry = _lookup_bank_note_entry(bank, root_m, vel_label=vel_sel if isinstance(vel_sel, str) else None)
    cal_c = float(entry["cal_cents"]) if entry is not None else 0.0

    # Pin to the chosen region so microtones & pitch slides never split across adjacent regions
    start_m = float(note_in[0][1]) if _is_pitch_curve(note_in) else float(note_in)
    shift_m = root_m - start_m
    det_emit = round(eff_det + cal_c + (start_m - root_m) * 100.0, 4)
    if _is_pitch_curve(note_in):
        note_emit: object = [(t, round(float(p) + shift_m, 5)) for t, p in note_in]
    else:
        note_emit = root_m
    sel_m = root_m

    is_solo = str(bank.get("group", "")).startswith("solo_")
    s_amp = _calibrated_olympus_amp(
        entry, fp, anchor_midi, vel_sel, base_amp * amp_scale, voice, vowel_name, False, is_solo
    )

    dur_s = float(entry["dur_s"]) if entry is not None else get_sample(reg0.filepath).duration
    ls = entry.get("loop_start_s") if entry is not None else None
    le = entry.get("loop_end_s") if entry is not None else None

    seg_peak = max(float(p) for _, p in note_in) if _is_pitch_curve(note_in) else seg_midi
    worst_semi = max(abs(seg_midi - root_m), abs(seg_peak - root_m))
    eff_rate = 2.0 ** ((worst_semi + abs(cal_c) / 100.0) / 12.0)
    total_env_sec = _beats_to_seconds_span(att_b + sus_b + rel_b)

    use_loop = False
    loop_start_arg: float | None = None
    loop_end_arg: float | None = None
    loop_xfade_arg: float | None = None
    finish_arg: str | None = None

    if start_s is not None or finish_s is not None:
        # Frame-accurate syllable/phrase slice (`start="Ns"`, `finish="Ns"`)
        s_sec = _clamp(0.0 if start_s is None else float(start_s), 0.0, max(0.0, dur_s - 0.12))
        start_arg: float | str = f"{s_sec:.4f}s"
        start_frac_num = _clamp(s_sec / max(0.1, dur_s), 0.0, 0.92)
        att_c = min(att_b, 0.045) if s_sec <= 0.05 else att_b
        sus_c = max(0.06, sus_b + max(0.0, att_b - att_c))
        rel_c = rel_b
        if finish_s is not None:
            f_sec = _clamp(float(finish_s), s_sec + 0.08, dur_s)
            finish_arg = f"{f_sec:.4f}s"
            avail_slice_s = max(0.08, (f_sec - s_sec) / max(0.05, eff_rate))
            clk = get_current_clock()
            if clk is not None:
                b0 = clk.logical_beats
                t0 = clk.beat_to_seconds(b0)
                max_b = max(0.08, clk.seconds_to_beat(t0 + avail_slice_s * 0.94) - b0)
                tot_b = att_c + sus_c + rel_c
                if tot_b > max_b:
                    sc = max_b / tot_b
                    att_c = max(0.004, att_c * sc)
                    sus_c = max(0.02, sus_c * sc)
                    rel_c = max(0.02, max_b - att_c - sus_c)
        elif ls is not None and le is not None and (le - max(ls, s_sec)) > 0.55:
            avail_s = max(0.20, (le - s_sec) / max(0.5, eff_rate))
            if total_env_sec > avail_s * 0.88:
                use_loop = True
                l_lo = max(ls + 0.04, s_sec + 0.04)
                l_hi = _olympus_loop_hi(dur_s, le, l_lo, rel_c, eff_rate, release_syl)
                loop_start_arg = round(l_lo, 4)
                loop_end_arg = round(max(l_lo + 0.35, l_hi), 4)
                loop_xfade_arg = round(min(0.08, (loop_end_arg - loop_start_arg) * 0.18), 4)
            else:
                att_c, sus_c, rel_c = _cap_sample_envelope(
                    fp, sel_m, vel_sel, det_emit, att_c, sus_c, rel_c, peak_midi=seg_peak, start_frac=start_frac_num
                )
        else:
            att_c, sus_c, rel_c = _cap_sample_envelope(
                fp, sel_m, vel_sel, det_emit, att_c, sus_c, rel_c, peak_midi=seg_peak, start_frac=start_frac_num
            )
    elif play_from_start:
        # Word or marcato syllable: play from t=0 so consonants articulate cleanly
        start_arg = "0.0s"
        att_c = min(att_b, 0.035)
        sus_c = max(0.08, sus_b + max(0.0, att_b - att_c))
        rel_c = rel_b
        if ls is not None and le is not None and (le - ls) > 0.55:
            # Enable sustain loop when word holds near or past the sample end
            if total_env_sec > (le * 0.88 / max(0.5, eff_rate)):
                use_loop = True
                l_lo = min(le - 0.45, ls + 0.04)
                l_hi = _olympus_loop_hi(dur_s, le, l_lo, rel_c, eff_rate, release_syl)
                loop_start_arg = round(l_lo, 4)
                loop_end_arg = round(max(loop_start_arg + 0.35, l_hi), 4)
                loop_xfade_arg = round(min(0.08, (loop_end_arg - loop_start_arg) * 0.18), 4)
            else:
                att_c, sus_c, rel_c = _cap_sample_envelope(
                    fp, sel_m, vel_sel, det_emit, att_c, sus_c, rel_c, peak_midi=seg_peak, start_frac=0.0
                )
        else:
            att_c, sus_c, rel_c = _cap_sample_envelope(
                fp, sel_m, vel_sel, det_emit, att_c, sus_c, rel_c, peak_midi=seg_peak, start_frac=0.0
            )
    elif ls is not None and le is not None and (le - ls) > 0.55:
        # Pure vowel sustain inside a `poly slow` sample: jump straight into the pure vowel loop tail
        max_off = min(0.85, max(0.06, (le - ls - 0.80) * 0.35))
        entry_offset = 0.08 + max_off * (h_idx / 100.0)
        entry_s = max(0.0, min(le - 0.45, ls + entry_offset))
        start_arg = f"{entry_s:.4f}s"
        start_frac_num = _clamp(entry_s / max(0.1, dur_s), 0.0, 0.88)
        avail_s = max(0.20, (le - entry_s) / max(0.5, eff_rate))
        att_c, sus_c, rel_c = att_b, sus_b, rel_b
        if total_env_sec > avail_s * 0.88:
            # Seamless sustain loop inside the pure vowel tail, reserving post-loop vowel for release
            use_loop = True
            l_lo = entry_s + 0.04
            l_hi = _olympus_loop_hi(dur_s, le, l_lo, rel_c, eff_rate, release_syl)
            if l_hi - l_lo >= 0.45:
                loop_start_arg = round(l_lo, 4)
                loop_end_arg = round(l_hi, 4)
                loop_xfade_arg = round(min(0.09, (l_hi - l_lo) * 0.20), 4)
            else:
                use_loop = False
                att_c, sus_c, rel_c = _cap_sample_envelope(
                    fp, sel_m, vel_sel, det_emit, att_b, sus_b, rel_b, peak_midi=seg_peak, start_frac=start_frac_num
                )
    else:
        # Unlooped pure-vowel attack (choir `att_*`, ~3.5-4.5 s)
        start_frac_num = round((0.12 if apply_lean else 0.008) + 0.025 * (h_idx / 100.0), 5)
        start_arg = start_frac_num
        att_c, sus_c, rel_c = _cap_sample_envelope(
            fp, sel_m, vel_sel, det_emit, att_b, sus_b, rel_b, peak_midi=seg_peak, start_frac=start_frac_num
        )

    eff_sound = max(0.12, att_c + sus_c + rel_c * 0.40)
    if amp_env_override is not None:
        amp_arg: object = [(t, round(v * s_amp, 5)) for t, v in amp_env_override]
    elif play_from_start or (start_s is not None and float(start_s) <= 0.05):
        amp_arg = s_amp
    elif apply_lean:
        amp_arg = [
            (0.0, round(s_amp * lean_lo, 5)),
            (round(min(lean_b, eff_sound * 0.4), 3), round(s_amp * 1.00, 5)),
            (round(max(eff_sound * 0.88, lean_b + 0.02), 3), round(s_amp * 0.95, 5)),
        ]
    else:
        amp_arg = [
            (0.0, round(s_amp * 0.92, 5)),
            (round(eff_sound * 0.45, 3), round(s_amp * 1.00, 5)),
            (round(eff_sound * 0.88, 3), round(s_amp * 0.94, 5)),
        ]

    si_kwargs: dict = dict(
        amp=amp_arg,
        pan=eff_pan,
        detune_cents=det_emit,
        start=start_arg,
        attack=att_c,
        sustain=sus_c,
        release=rel_c,
        loop=use_loop,
        normalize=False,
    )
    if finish_arg is not None:
        si_kwargs["finish"] = finish_arg
    if vel_sel is not None:
        si_kwargs["velocity"] = vel_sel
    if use_loop and loop_start_arg is not None and loop_end_arg is not None:
        si_kwargs["loop_start"] = loop_start_arg
        si_kwargs["loop_end"] = loop_end_arg
        si_kwargs["loop_crossfade"] = loop_xfade_arg
    if s_send is not None:
        si_kwargs["send"] = s_send

    # Optional pitched consonant/vowel release via `release_folder`
    if release_syl:
        rel_bank = _select_olympus_release_bank(bank, release_syl, anchor_midi)
        if rel_bank is not None:
            si_kwargs["release_folder"] = _olympus_bank_dir(rel_bank)
            si_kwargs["release_amp"] = round(float(release_amp), 4)

    sample_instrument(fp, note_emit, **si_kwargs)


_VOICE_VIBRATO_HZ = {
    "soprano_1": 5.65,
    "soprano_2": 5.45,
    "alto": 5.25,
    "tenor": 5.05,
    "bass_1": 4.85,
    "basso_profondo": 4.65,
    "solo": 5.35,
}
_MAX_SUBTLE_VIBRATO_SEMI = 0.42  # depth=1.0 -> +/-42 cents (84c p-p)


def _parse_vibrato_spec(
    vibrato: object,
    straight_tone: bool,
    sounding_beats: float,
) -> tuple[bool, list[tuple[float, float]] | None]:
    """Return `(use_vibrato_soloist, mod_depth_curve)` for `sing_voice`."""
    if isinstance(vibrato, str):
        v_s = vibrato.strip().lower()
        if v_s in ("none", "false", "off", "straight", "0"):
            return False, None
        if v_s in ("slight", "subtle", "light", "gentle", "low"):
            return False, [(0.0, 0.0), (sounding_beats * 0.35, 0.0), (sounding_beats, 0.14)]
        return (not straight_tone), None
    if isinstance(vibrato, bool):
        if straight_tone or not vibrato:
            return False, None
        return True, None
    if isinstance(vibrato, (int, float)):
        v = _clamp(float(vibrato), 0.0, 1.0)
        if v <= 1e-4:
            return False, None
        if v >= 0.999 and not straight_tone:
            return True, None
        return False, [(0.0, v), (sounding_beats, v)]
    if isinstance(vibrato, (list, tuple)) and len(vibrato) > 0:
        if len(vibrato) == 2 and not isinstance(vibrato[0], (list, tuple)):
            v0 = _clamp(float(vibrato[0]), 0.0, 1.0)
            v1 = _clamp(float(vibrato[1]), 0.0, 1.0)
            if max(v0, v1) <= 1e-4:
                return False, None
            return False, [(0.0, v0), (sounding_beats, v1)]
        pts = [(max(0.0, float(t)), _clamp(float(v), 0.0, 1.0)) for t, v in vibrato]
        if max((v for _, v in pts), default=0.0) <= 1e-4:
            return False, None
        return False, pts
    return (not straight_tone), None


def _modulate_note_with_vibrato(
    norm_note,
    is_curve: bool,
    depth_pts: Sequence[tuple[float, float]],
    total_beats: float,
    voice: str,
    v_seed: int,
    cont: bool,
) -> list[tuple[float, float]]:
    """Superimpose smooth vocal vibrato onto scalar or curve `norm_note`."""
    clk = get_current_clock()
    b_now = float(clk.logical_beats) if clk is not None else 0.0
    t0_sec = clk.beat_to_seconds(b_now) if clk is not None else 0.0
    tot_sec = _beats_to_seconds_span(total_beats)
    rate_hz = _VOICE_VIBRATO_HZ.get(voice, 5.35)
    phase0 = (v_seed * 0.73) % (2.0 * math.pi)
    onset_ramp_s = 0.06 if cont else min(0.28, tot_sec * 0.30)
    n_steps = max(8, int(math.ceil(tot_sec / 0.022)))
    out: list[tuple[float, float]] = []
    for k in range(n_steps + 1):
        b_loc = total_beats * (k / n_steps)
        if clk is not None:
            dt_s = clk.beat_to_seconds(b_now + b_loc) - t0_sec
            abs_s = t0_sec + dt_s
        else:
            dt_s = tot_sec * (k / n_steps)
            abs_s = dt_s
        base_p = _eval_piecewise_pts(norm_note, b_loc) if is_curve else float(norm_note)
        d_val = _eval_piecewise_pts(depth_pts, b_loc)
        ramp = (
            1.0
            if (onset_ramp_s <= 1e-4 or dt_s >= onset_ramp_s)
            else 0.5 * (1.0 - math.cos(math.pi * dt_s / onset_ramp_s))
        )
        dv = d_val * ramp * _MAX_SUBTLE_VIBRATO_SEMI * math.sin(2.0 * math.pi * rate_hz * abs_s + phase0)
        out.append((round(b_loc, 4), round(base_p + dv, 5)))
    return out


_NATIVE_VOWEL_MAP: dict[str, str] = {
    "ah": "a", "eh": "e", "ee": "i", "ih": "i", "oh": "o", "oo": "u", "mm": "u",
}
_NATIVE_WORD_VOWELS: dict[str, tuple[str, str | None]] = {
    "amen": ("a", "e"),
    "gloria": ("o", "a"),
    "kyria": ("i", "a"),
    "adoramus": ("a", "u"),
    "dominum": ("o", "u"),
    "sanctus": ("a", "u"),
    "crucifixus": ("u", "i"),
    "benedicte": ("e", "i"),
    "oratsio": ("o", None),
    "origin": ("o", "i"),
    "exora": ("e", "a"),
    "excrux": ("e", "u"),
    "deinomine": ("e", None),
    "salvatoris": ("a", "i"),
    "semperchristum": ("e", "u"),
    "semperchristum_mm": ("e", "u"),
    "semperchristum_oo": ("e", "u"),
    "devo": ("e", "o"),
    "gospodt": ("o", None),
    "bogoroditse": ("o", "e"),
    "mariye": ("a", "e"),
    "nashikh": ("a", "i"),
    "raduisya": ("a", None),
    "rodila": ("o", "a"),
    "stoboyu": ("o", "u"),
    "tvoyego": ("o", None),
    "yakospasa": ("a", None),
    "yesidush": ("e", "u"),
    "blagoslovena": ("a", None),
    "drago": ("a", "o"),
}
_NATIVE_SYL_VOWEL: dict[str, str] = {
    "ah": "a", "kay": "a", "sah": "a", "lah": "a", "la": "a", "yah": "a", "nah": "a", "hay": "a", "aw": "a", "ay": "a", "sya": "a",
    "eh": "e", "tse": "e", "men": "e", "en": "e", "yeh": "e", "day": "e",
    "ee": "i", "ees": "i", "ih": "i", "ihk": "i", "ikh": "i", "ree": "i", "rees": "i", "tee": "i", "ti": "i", "shikh": "i", "sin": "i", "in": "i", "i": "i",
    "oh": "o", "voh": "o", "vo": "o", "goh": "o", "doh": "o", "bog": "o", "odt": "o", "spodt": "o", "syo": "o",
    "oo": "u", "oom": "u", "oos": "u", "oosh": "u", "doom": "u", "crux": "u", "soos": "u", "soosh": "u", "toos": "u", "toom": "u", "moos": "u", "xoos": "u", "yoo": "u", "woo": "u", "woos": "u", "oox": "u", "ux": "u", "mm": "u",
}


def _emit_native_vocal(
    *,
    note_in,
    is_curve: bool,
    voice: str,
    ens: str,
    blend_ratio: float,
    vowel: str | list | tuple,
    target_vowel: str | None,
    word: str | None,
    syllable: str | None,
    stac_syl: str | None,
    base_amp: float,
    eff_pan: float,
    eff_det: float,
    att_b: float,
    sus_b: float,
    rel_b: float,
    sounding: float,
    s_send: float | None,
    use_vib_soloist: bool,
    glide_end_b: float,
) -> None:
    """Synthesize a consort solo/choir vocal event using Monochord's native `formant` engine."""
    is_short = bool(stac_syl or syllable)
    start_hum = False
    end_hum = False
    v1: str | None = None
    v_dur = max(0.15, sounding * 0.55)

    if stac_syl is not None:
        v0 = _NATIVE_SYL_VOWEL.get(stac_syl, _NATIVE_VOWEL_MAP.get(_normalize_olympus_vowel(stac_syl), "a"))
        start_hum = stac_syl == "mm"
    elif syllable is not None:
        s_low = str(syllable).strip().lower()
        v0 = _NATIVE_SYL_VOWEL.get(s_low, _NATIVE_VOWEL_MAP.get(_normalize_olympus_vowel(s_low), "a"))
        start_hum = s_low == "mm"
    elif word is not None:
        w_norm = _normalize_olympus_word(word)
        v0, v1 = _NATIVE_WORD_VOWELS.get(w_norm, ("a", None))
        v_dur = max(0.20, min(sounding * 0.65, 2.2))
    else:
        stages = _extract_vowel_stages(vowel, target_vowel, sounding, glide_end_beat=glide_end_b)
        v0_raw = stages[0][1]
        v_end_raw = stages[-1][1]
        start_hum = v0_raw == "mm"
        end_hum = v_end_raw == "mm"
        v0 = _NATIVE_VOWEL_MAP.get(v0_raw, "a")
        if len(stages) >= 2:
            v1_cand = _NATIVE_VOWEL_MAP.get(v_end_raw, v0)
            if v1_cand != v0:
                v1 = v1_cand
                t_span = max(0.20, stages[-1][0] - stages[0][0])
                v_dur = _clamp(t_span * 1.15, 0.20, max(0.25, sounding * 0.85))

    is_low = voice in ("basso_profondo", "bass_1")
    open_cut = 2800.0 if is_low else (3500.0 if voice == "tenor" else 4400.0)
    hum_cut = 920.0 if is_low else 1250.0
    if start_hum and end_hum:
        cut_arg: object = hum_cut
    elif start_hum:
        cut_arg = [(0.0, hum_cut), (round(max(0.18, sounding * 0.42), 3), open_cut)]
    elif end_hum:
        cut_arg = [(0.0, open_cut), (round(max(0.18, sounding * 0.65), 3), hum_cut)]
    else:
        cut_arg = open_cut

    att_n = min(att_b, 0.014 if stac_syl else (0.022 if syllable else att_b))
    sus_n = max(0.05, sus_b + max(0.0, att_b - att_n))
    rel_n = min(rel_b, 0.24) if stac_syl else rel_b
    hum_trim = 0.78 if (start_hum and end_hum) else 1.0
    voice_trim = 0.92 if voice == "basso_profondo" else 1.0
    n_amp = _clamp(base_amp * 0.39 * hum_trim * voice_trim, 0.002, 0.45)

    if ens == "choir":
        voices_emit = [(-5.5, -0.055, 0.56), (+5.5, +0.055, 0.56)]
    elif ens == "blend":
        b_r = _clamp(float(blend_ratio), 0.0, 1.0)
        voices_emit = [
            (0.0, 0.0, 0.62 * (1.0 - 0.25 * b_r)),
            (-6.0, -0.06, 0.36 * b_r),
            (+6.0, +0.06, 0.36 * b_r),
        ]
    else:
        voices_emit = [(0.0, 0.0, 0.92)]

    base_noise = 0.055 if is_short else (0.024 if ens != "solo" else 0.016)
    vib_rate = _VOICE_VIBRATO_HZ.get(voice, 5.25)

    for idx_v, (det_off, pan_off, g_w) in enumerate(voices_emit):
        if g_w <= 1e-4:
            continue
        kw: dict = dict(
            synth="formant",
            vowel=v0,
            body="voice",
            amp=_clamp(n_amp * g_w, 0.001, 0.85),
            pan=_offset_pan_spec(eff_pan, pan_off, 0.95),
            detune_cents=round(eff_det + det_off, 4),
            attack=att_n,
            sustain=sus_n,
            release=rel_n,
            cutoff=cut_arg,
            noise=base_noise,
            noise_cutoff=3400.0 if is_low else 4200.0,
        )
        if v1 is not None:
            kw["target_vowel"] = v1
            kw["vowel_dur"] = v_dur
        if use_vib_soloist and not is_curve and not is_short and (att_n + sus_n) >= 0.40:
            kw["vibrato_rate"] = vib_rate + 0.14 * (idx_v - 0.5)
            kw["vibrato_depth"] = 0.075 if ens == "solo" else 0.055
            kw["vibrato_delay"] = min(0.28, sounding * 0.26)
        if s_send is not None:
            kw["send"] = s_send
        play(note_in, **kw)


def play_vocal_whisper(
    filepath: str | None = None,
    *,
    amp: float = 0.12,
    pan: float = 0.0,
    attack: float = 0.8,
    sustain: float = 4.0,
    release: float = 1.5,
    cutoff: float | str | None = 3800.0,
    send: float | None = 0.36,
    loop: bool = False,
    normalize: bool = True,
) -> None:
    """Play a whispered choral sample when present locally, else synthesize breathy vocal whispers."""
    if not _native_only() and filepath and os.path.isfile(filepath):
        kw: dict = dict(
            amp=amp, pan=pan, attack=attack, sustain=sustain, release=release,
            loop=loop, normalize=normalize,
        )
        if cutoff is not None:
            kw["cutoff"] = cutoff
        if send is not None:
            kw["send"] = float(send)
        sample(filepath, **kw)
        return
    kw_n: dict = dict(
        synth="pink_noise",
        body="voice",
        amp=_clamp(float(amp) * 0.24, 0.002, 0.18),
        pan=pan,
        attack=attack,
        sustain=sustain,
        release=release,
        cutoff=cutoff if cutoff is not None else 3600.0,
    )
    if send is not None:
        kw_n["send"] = float(send)
    play(64.0, **kw_n)


def play_vocal_trill(
    filepath: str | None = None,
    *,
    note: float | str,
    root: float | None = None,
    pitch: float = 0.0,
    interval_st: float = 1.0,
    vowel: str = "a",
    amp=0.16,
    pan=0.0,
    attack: float = 0.5,
    sustain: float = 3.0,
    release: float = 0.8,
    cutoff=5200.0,
    send: float | None = 0.35,
    loop: bool = False,
    normalize: bool = False,
) -> None:
    """Play a recorded choral trill when present locally, else synthesize an oscillating formant trill."""
    if not _native_only() and filepath and os.path.isfile(filepath):
        if root is not None:
            kw: dict = dict(
                amp=amp, pan=pan, attack=attack, sustain=sustain, release=release,
                loop=loop, normalize=normalize,
            )
            if cutoff is not None:
                kw["cutoff"] = cutoff
            if send is not None:
                kw["send"] = float(send)
            sample_instrument([{"file": filepath, "root": float(root)}], note, **kw)
        else:
            kw_s: dict = dict(
                amp=amp, pan=pan, pitch=pitch, attack=attack, sustain=sustain, release=release,
                loop=loop, normalize=normalize,
            )
            if send is not None:
                kw_s["send"] = float(send)
            sample(filepath, **kw_s)
        return

    _, raw_m, _ = _parse_pitch_spec(note)
    m0 = _clamp(raw_m + current_transpose_semitones(), 48.0, 88.0)
    tot_b = max(0.30, float(attack) + float(sustain) + float(release))
    tot_sec = _beats_to_seconds_span(tot_b)
    n_steps = max(10, int(math.ceil(tot_sec / 0.025)))
    trill_hz = 6.2
    pts: list[tuple[float, float]] = []
    for k in range(n_steps + 1):
        u = k / n_steps
        b_loc = tot_b * u
        t_s = tot_sec * u
        ramp = 1.0 if t_s >= 0.25 else (t_s / 0.25)
        osc = 0.5 * (1.0 - math.cos(2.0 * math.pi * trill_hz * t_s))
        pts.append((round(b_loc, 4), round(m0 + float(interval_st) * ramp * osc, 5)))

    vow_c = _NATIVE_VOWEL_MAP.get(_normalize_olympus_vowel(vowel), "a")
    amp_n = _scale_amp_spec(amp, 0.26, 0.42, lo_scalar=0.002)
    for det_off, pan_off in ((-5.5, -0.05), (+5.5, +0.05)):
        kw_n: dict = dict(
            synth="formant",
            vowel=vow_c,
            body="voice",
            amp=amp_n,
            pan=_offset_pan_spec(pan, pan_off, 0.95),
            detune_cents=det_off,
            attack=attack,
            sustain=sustain,
            release=release,
            noise=0.025,
            noise_cutoff=4400.0,
        )
        if cutoff is not None:
            kw_n["cutoff"] = cutoff
        if send is not None:
            kw_n["send"] = float(send)
        play(pts, **kw_n)


def sing_voice(
    note,
    dur: float,
    voice: str = "soprano_1",
    vowel: str | list = "a",
    target_vowel: str | None = None,
    amp: float | None = None,
    pan: float | None = None,
    legato: float = 0.94,
    detune_cents: float = 0.0,
    vibrato: bool | float | Sequence = True,
    straight_tone: bool = False,
    attack: float | None = None,
    release: float | None = None,
    send: float | None = None,
    advance: bool = True,
    connect: bool | None = None,
    tie: bool = False,
    ensemble: str | None = None,
    word: str | None = None,
    syllable: str | None = None,
    staccato: bool | str = False,
    release_syl: str | bool | None = None,
    release_amp: float = 0.24,
    start_s: float | str | None = None,
    finish_s: float | str | None = None,
    soloist: str | None = None,
    blend_ratio: float = 0.55,
) -> None:
    """Sing a vocal note or microtonal pitch curve using Soundiron Olympus Symphonic Choir.

    - `ensemble`: `'solo'` (default — routes consort parts across the 7 Olympus soloists),
      `'choir'` (Mars Men + Venus Women symphonic choir), or `'blend'` (soloist + choir).
    - `vibrato`: `True` (natural expressive soloist vibrato), `False` (straight-tone
      soloists), or a float `0.0..1.0` / `(start, end)` / `[(beat, depth), ...]` for subtle
      or progressive vibrato on straight-tone soloists.
    - `vowel` / `target_vowel`: pure vowels (`'a'`/`'ah'`, `'e'`/`'eh'`, `'i'`/`'ee'`,
      `'ih'`, `'o'`/`'oh'`, `'u'`/`'oo'`/`'ooh'`, `'mm'`) with seamless `smpl` looping
      and `< 1 cent` vibrato-averaged calibration (`olympus_index.json`).
    - `word`: full sung Olympus word (Latin, Church Slavonic, or `'origin'`, e.g. `'amen'`,
      `'gloria'`, `'kyria'`, `'dominum'`, `'adoramus'`, `'benedicte'`, `'crucifixus'`,
      `'sanctus'`, `'semperchristum'`, `'bogoroditse'`, `'devo'`, `'stoboyu'`).
    - `syllable`: marcato attack syllable (`'kay'`, `'sah'`, `'tse'`, `'men'`, `'lah'`,
      `'voh'`, `'rees'`, ...) for custom syllable chains.
    - `staccato`: `True` or staccato syllable (`'ah'`, `'oh'`, `'vo'`, `'sah'`, `'tse'`, ...)
      using Olympus soloist `staccato/` inline region lists with round-robin cycling.
    - `start_s` / `finish_s`: optional frame-accurate seconds/ms slice offsets into a word/vowel.
    - `release_syl`: pitched consonant/vowel release at note-off (`'en'`, `'oos'`, `'oom'`,
      `'in'`, `'ees'`, `'odt'`, ...). Auto-inferred for words in `_WORD_DEFAULT_RELEASES`
      unless `release_syl=False` or `tie=True`.
    """
    lkey = _legato_key(voice)
    if note is None or (isinstance(note, str) and note.strip().lower() in ("rest", "r", "none")):
        _LEGATO_STATE.pop(lkey, None)
        if advance:
            sleep(dur)
        return

    ens = str(ensemble or _DEFAULT_VOCAL_ENSEMBLE).strip().lower()
    if ens not in ("solo", "choir", "blend"):
        ens = "solo"

    spec = CHOIR_VOICES.get(voice, CHOIR_VOICES["soprano_1"])
    base_amp = float(spec["default_amp"]) if amp is None else float(amp)
    eff_pan = float(spec["pan"]) if pan is None else float(pan)
    dur_f = float(dur)
    legato_f = _clamp(float(legato), 0.25, 1.05)
    legato_mode = legato_f >= 0.9
    sounding = max(0.12, dur_f * (max(1.0, legato_f) if legato_mode else legato_f))
    use_vib_soloist, mod_vib_pts = _parse_vibrato_spec(vibrato, straight_tone, sounding)
    parsed_start_s = _parse_seconds_opt(start_s)
    parsed_finish_s = _parse_seconds_opt(finish_s)
    stac_syl: str | None = None
    if isinstance(staccato, str) and staccato.strip():
        stac_syl = staccato.strip().lower()
    elif staccato is True:
        stac_syl = (syllable or (vowel if isinstance(vowel, str) else "ah")).strip().lower()

    is_curve, raw_base_midi, raw_norm_note = _parse_pitch_spec(note)
    raw_base_midi, raw_norm_note = _apply_active_transpose(is_curve, raw_base_midi, raw_norm_note)
    base_midi, norm_note = _fold_note_to_range(is_curve, raw_base_midi, raw_norm_note, 38.0, 86.0)
    end_midi = norm_note[-1][1] if is_curve else base_midi

    voice_micro = (
        float(spec.get("micro_det", 0.0))
        if (not is_curve and not straight_tone and abs(float(detune_cents)) < 1e-6)
        else 0.0
    )
    eff_det = round(float(detune_cents) + voice_micro, 4)

    # --- legato continuation detection ---------------------------------------
    _clk = get_current_clock()
    now_b = float(_clk.logical_beats) if _clk is not None else 0.0
    prev = _LEGATO_STATE.get(lkey)
    if tie:
        connect = True
    if word or syllable or stac_syl:
        # Sung words, marcato syllables, and staccatos start fresh from consonant/glottal onset
        connect = False
    if connect is None:
        cont = bool(
            legato_mode
            and prev is not None
            and (prev[0] - _LEGATO_TOL_EARLY) <= now_b <= (prev[0] + _LEGATO_TOL_LATE)
        )
    else:
        cont = bool(connect) and prev is not None
    prev_end_midi = float(prev[1]) if prev is not None else None
    _LEGATO_STATE[lkey] = (now_b + dur_f, float(end_midi))

    diff_m = (float(base_midi) - prev_end_midi) if prev_end_midi is not None else 0.0
    repeated = bool(cont and prev_end_midi is not None and abs(diff_m) < 0.05)
    lean_lo = 0.98 if (tie or connect is True) else (0.78 if repeated else 0.93)
    lean_b = min(_seconds_to_beats_span(0.16 if repeated else 0.12), dur_f * 0.4)

    is_portamento = False
    if cont and not is_curve and not straight_tone and not tie and not word and not syllable and not stac_syl and prev_end_midi is not None:
        interval = diff_m
        max_porta = 4.5 if voice in ("basso_profondo", "bass_1") else 7.5
        dur_sec_est = _beats_to_seconds_span(dur_f)
        if 0.05 <= abs(interval) < 0.30:
            g_b = min(_seconds_to_beats_span(0.055), dur_f * 0.25)
            if g_b >= 0.015:
                is_portamento = True
                is_curve = True
                norm_note = [(0.0, round(prev_end_midi, 5)), (round(g_b, 4), round(float(base_midi), 5))]
        elif 0.30 <= abs(interval) <= max_porta:
            # Scale portamento to note duration so brisk moving notes stay agile & un-scooped,
            # while sustained notes keep <= 1.35 st expressive legato.
            if dur_sec_est < 0.42:
                max_span = 0.35
                g_sec = 0.042
            elif dur_sec_est < 0.85:
                max_span = 0.65
                g_sec = _clamp(0.045 + 0.010 * abs(interval), 0.045, 0.065)
            else:
                max_span = 1.35
                g_sec = _clamp(0.05 + 0.014 * min(abs(interval), 1.35), 0.055, 0.09)
            span = math.copysign(min(abs(interval), max_span), interval)
            g_b = min(_seconds_to_beats_span(g_sec), dur_f * 0.28)
            if g_b >= 0.02:
                is_portamento = True
                is_curve = True
                norm_note = [(0.0, round(float(base_midi) - span, 5)), (round(g_b, 4), round(float(base_midi), 5))]

    vel_norm = _clamp(base_amp / 0.16, 0.22, 0.94)
    explicit_curve = bool(is_curve and not is_portamento)
    glide_end_b = _curve_glide_end_beat(norm_note, explicit_curve)
    curve_min_midi = min(float(p) for _, p in norm_note) if explicit_curve else float(base_midi)
    curve_peak_midi = max(float(p) for _, p in norm_note) if explicit_curve else float(base_midi)
    anchor_midi = float(base_midi) if is_portamento else (0.5 * (curve_min_midi + curve_peak_midi))

    if cont:
        xf_b = min(_seconds_to_beats_span(_LEGATO_XFADE_SEC), dur_f * 0.25)
        att_b = float(attack) if (attack is not None and float(attack) >= 0.35) else max(0.03, xf_b)
    else:
        att_b = float(attack) if attack is not None else _clamp(dur_f * 0.08, 0.10, 0.34)
    if legato_mode:
        rel_default = _clamp(_seconds_to_beats_span(_clamp(_beats_to_seconds_span(dur_f) * 0.12, 0.14, 0.50)), 0.12, 0.65)
        rel_b = float(release) if release is not None else rel_default
        sus_b = max(0.08, sounding - att_b - rel_b * 0.15)
    else:
        rel_b = float(release) if release is not None else _clamp(dur_f * 0.14, 0.20, 0.65)
        sus_b = max(0.08, sounding - att_b - rel_b * 0.40)

    s_send = None if send is None else float(send)
    v_seed = int(spec.get("seed", 0))
    h_idx = int(round(v_seed * 17 + base_midi * 13 + now_b * 29.0 + (eff_pan + 1.0) * 53)) % 100
    if mod_vib_pts is not None:
        norm_note = _modulate_note_with_vibrato(
            norm_note,
            is_curve,
            mod_vib_pts,
            att_b + sus_b + rel_b,
            voice,
            v_seed,
            cont,
        )
        is_curve = True

    if not olympus_available():
        _emit_native_vocal(
            note_in=norm_note,
            is_curve=is_curve,
            voice=voice,
            ens=ens,
            blend_ratio=blend_ratio,
            vowel=vowel,
            target_vowel=target_vowel,
            word=word,
            syllable=syllable,
            stac_syl=stac_syl,
            base_amp=base_amp,
            eff_pan=eff_pan,
            eff_det=eff_det,
            att_b=att_b,
            sus_b=sus_b,
            rel_b=rel_b,
            sounding=sounding,
            s_send=s_send,
            use_vib_soloist=use_vib_soloist,
            glide_end_b=glide_end_b,
        )
        if advance:
            sleep(dur_f)
        return

    # Resolve consonant release syllable
    eff_rel_syl: str | None = None
    if release_syl is False or release_syl == "":
        eff_rel_syl = None
    elif isinstance(release_syl, str):
        eff_rel_syl = release_syl.strip().lower()
    elif word and not tie:
        eff_rel_syl = _WORD_DEFAULT_RELEASES.get(_normalize_olympus_word(word))

    layer_specs: list[tuple[str, float]] = (
        [("solo", 1.0 - 0.35 * blend_ratio), ("choir", 0.72 * blend_ratio)]
        if ens == "blend"
        else [(ens, 1.0)]
    )

    common_emit = dict(
        note_in=norm_note,
        anchor_midi=anchor_midi,
        seg_midi=float(base_midi),
        eff_det=eff_det,
        vel_norm=vel_norm,
        base_amp=base_amp,
        voice=voice,
        eff_pan=eff_pan,
        s_send=s_send,
        h_idx=h_idx,
        lean_lo=lean_lo,
        lean_b=lean_b,
        release_amp=release_amp,
    )

    if stac_syl is not None:
        vow_label = _normalize_olympus_vowel(vowel if isinstance(vowel, str) else "ah")
        for l_ens, l_scale in layer_specs:
            if l_ens == "solo":
                emitted = _emit_soloist_staccato_layer(
                    voice=voice,
                    stac_syl=stac_syl,
                    explicit_soloist=soloist,
                    vibrato=use_vib_soloist,
                    note_in=norm_note,
                    anchor_midi=anchor_midi,
                    seg_midi=float(base_midi),
                    eff_det=eff_det,
                    vel_norm=vel_norm,
                    base_amp=base_amp,
                    vowel_name=vow_label,
                    eff_pan=eff_pan,
                    att_b=att_b,
                    sus_b=sus_b,
                    rel_b=rel_b,
                    s_send=s_send,
                    amp_scale=l_scale,
                )
                if emitted:
                    continue
            bank = _select_olympus_bank(
                ensemble=l_ens,
                voice=voice,
                midi_pitch=anchor_midi,
                end_midi=end_midi,
                vowel=vow_label,
                syllable=stac_syl,
                explicit_soloist=soloist,
                vibrato=use_vib_soloist,
            )
            if bank is None:
                continue
            _emit_olympus_layer(
                bank=bank,
                vowel_name=vow_label,
                att_b=att_b,
                sus_b=sus_b,
                rel_b=rel_b,
                apply_lean=False,
                play_from_start=True,
                release_syl=eff_rel_syl,
                start_s=parsed_start_s,
                finish_s=parsed_finish_s,
                amp_scale=l_scale,
                **common_emit,
            )
    elif word or syllable:
        vow_label = _normalize_olympus_vowel(vowel if isinstance(vowel, str) else "ah")
        for l_ens, l_scale in layer_specs:
            bank = _select_olympus_bank(
                ensemble=l_ens,
                voice=voice,
                midi_pitch=anchor_midi,
                end_midi=end_midi,
                vowel=vow_label,
                word=word,
                syllable=syllable,
                explicit_soloist=soloist,
                vibrato=use_vib_soloist,
            )
            if bank is None:
                continue
            _emit_olympus_layer(
                bank=bank,
                vowel_name=vow_label,
                att_b=att_b,
                sus_b=sus_b,
                rel_b=rel_b,
                apply_lean=False,
                play_from_start=(parsed_start_s is None),
                release_syl=eff_rel_syl,
                start_s=parsed_start_s,
                finish_s=parsed_finish_s,
                amp_scale=l_scale,
                **common_emit,
            )
    else:
        stages = _extract_vowel_stages(vowel, target_vowel, sounding, glide_end_beat=glide_end_b)
        total_env_sec = _beats_to_seconds_span(att_b + sus_b + rel_b)
        prefer_att = bool(use_vib_soloist and (not cont) and (total_env_sec <= 2.9) and (len(stages) == 1) and not explicit_curve)

        for l_ens, l_scale in layer_specs:
            resolved_stages: list[tuple[float, str, dict]] = []
            for t_st, vow_name in stages:
                bank = _select_olympus_bank(
                    ensemble=l_ens,
                    voice=voice,
                    midi_pitch=anchor_midi,
                    end_midi=end_midi,
                    vowel=vow_name,
                    prefer_attack=(prefer_att and l_ens == "choir"),
                    explicit_soloist=soloist,
                    vibrato=use_vib_soloist,
                )
                if bank is None:
                    continue
                if not resolved_stages or resolved_stages[-1][2]["bank_key"] != bank["bank_key"]:
                    resolved_stages.append((t_st, vow_name, bank))
            if not resolved_stages:
                continue

            if len(resolved_stages) == 1:
                _, vow_name, bank = resolved_stages[0]
                _emit_olympus_layer(
                    bank=bank,
                    vowel_name=vow_name,
                    att_b=att_b,
                    sus_b=sus_b,
                    rel_b=rel_b,
                    apply_lean=cont,
                    play_from_start=False,
                    release_syl=eff_rel_syl,
                    start_s=parsed_start_s,
                    finish_s=parsed_finish_s,
                    amp_scale=l_scale,
                    **common_emit,
                )
            else:
                # Complementary vowel-morph crossfade across looped Olympus sustain banks
                n_st = len(resolved_stages)
                eff_end = max(0.25, att_b + sus_b + rel_b * 0.55)
                trans_windows: list[tuple[float, float, float]] = []
                for m in range(n_st - 1):
                    t_prev = resolved_stages[m][0]
                    t_tr = _clamp(resolved_stages[m + 1][0], t_prev + 0.08, eff_end - 0.08)
                    t_after = resolved_stages[m + 2][0] if m + 2 < n_st else eff_end
                    span_left = max(0.08, t_tr - t_prev)
                    span_right = max(0.08, t_after - t_tr)
                    xf = _clamp(min(span_left, span_right) * 0.45, 0.16, 1.15)
                    t_a = max(0.02, t_tr - 0.5 * xf)
                    t_b = min(eff_end - 0.02, max(t_a + 0.06, t_tr + 0.5 * xf))
                    trans_windows.append((round(t_a, 3), round(0.5 * (t_a + t_b), 3), round(t_b, 3)))

                for idx_s, (_, vow_name, bank) in enumerate(resolved_stages):
                    pts_norm: list[tuple[float, float]] = []
                    if idx_s == 0:
                        if cont:
                            pts_norm.append((0.0, lean_lo))
                            t_lean = round(min(lean_b, trans_windows[0][0] * 0.8), 3)
                            if t_lean > 0.015:
                                pts_norm.append((t_lean, 0.98))
                        else:
                            pts_norm.append((0.0, 0.92))
                    else:
                        t_a, t_mid, t_b = trans_windows[idx_s - 1]
                        pts_norm.append((0.0, 0.0))
                        if t_a > 1e-4:
                            pts_norm.append((t_a, 0.0))
                        pts_norm.append((t_mid, 0.48))
                        pts_norm.append((t_b, 0.96))

                    if idx_s < n_st - 1:
                        t_a_out, t_mid_out, t_b_out = trans_windows[idx_s]
                        if t_a_out > pts_norm[-1][0] + 0.02:
                            pts_norm.append((t_a_out, 0.96))
                        pts_norm.append((max(pts_norm[-1][0] + 0.02, t_mid_out), 0.48))
                        pts_norm.append((max(pts_norm[-1][0] + 0.02, t_b_out), 0.0))
                    else:
                        t_end_pt = max(pts_norm[-1][0] + 0.05, round(eff_end * 0.90, 3))
                        pts_norm.append((t_end_pt, 0.94))

                    _emit_olympus_layer(
                        bank=bank,
                        vowel_name=vow_name,
                        att_b=att_b if idx_s == 0 else 0.015,
                        sus_b=sus_b if idx_s == 0 else (sus_b + max(0.0, att_b - 0.015)),
                        rel_b=rel_b,
                        apply_lean=False,
                        play_from_start=False,
                        release_syl=(eff_rel_syl if idx_s == n_st - 1 else None),
                        amp_env_override=pts_norm,
                        amp_scale=l_scale,
                        **common_emit,
                    )

    if advance:
        sleep(dur_f)


def sing_phrase(
    voice: str,
    items: Sequence[tuple],
    *,
    amp: float | None = None,
    ensemble: str | None = None,
    legato: float = 0.95,
    send: float | None = None,
) -> None:
    """Sing a melodic phrase of `(note, dur, text_or_vowel[, opts])` tuples.

    If `text_or_vowel` starts with `'w:'` it sings an Olympus word (e.g. `'w:amen'`),
    `'s:'` sings a marcato syllable (`'s:kay'`), `'stac:'` sings a soloist staccato
    syllable (`'stac:vo'`), otherwise it sings a pure vowel (`'a'`, `'e'`, `'ooh'`, `'mm'`).
    """
    for idx, item in enumerate(items):
        note = item[0]
        dur = float(item[1])
        tok = item[2] if len(item) > 2 else "a"
        opts = dict(item[3]) if len(item) > 3 and isinstance(item[3], dict) else {}
        kw = dict(
            voice=voice,
            amp=opts.pop("amp", amp),
            ensemble=opts.pop("ensemble", ensemble),
            legato=opts.pop("legato", legato),
            send=opts.pop("send", send),
            advance=True,
        )
        if isinstance(tok, str) and tok.startswith("w:"):
            kw["word"] = tok[2:]
        elif isinstance(tok, str) and tok.startswith("s:"):
            kw["syllable"] = tok[2:]
        elif isinstance(tok, str) and tok.startswith("stac:"):
            kw["staccato"] = tok[5:]
        else:
            kw["vowel"] = tok
        if idx == 0 and "connect" not in opts:
            kw["connect"] = False
        kw.update(opts)
        sing_voice(note, dur, **kw)


# ============================================================================
# 6. PIPE & POSITIVE ORGAN
# ============================================================================


def play_organ(
    note,
    amp: float | Sequence[tuple[float, float]] = 0.14,
    dur: float = 4.0,
    stop: str = "principal",
    vel: str | None = None,
    pan: float | Sequence[tuple[float, float]] = 0.0,
    attack: float | None = None,
    release: float | None = None,
    detune_cents: float = 0.0,
    cutoff: float | str | Sequence[tuple[float, Any]] | None = None,
    start: float | None = None,
    send: float | None = 0.34,
    advance: bool = False,
) -> None:
    """Play a recorded Pipe / Positive Organ (`samples/organ/`, `C1-C6`, MIDI `24-84`).

    `stop`:
      - `'flute'` / `'gedackt'` / `'soft'` / `'hydraulis'`: stopped wood 8' flute stop (`vel='p'`)
      - `'positive'` / `'principal'` / `'chamber'` / `'renaissance'`: 8'+4' positive organ (`vel='mf'`)
      - `'full'` / `'cathedral'` / `'plenum'` / `'tutti'`: open diapason + plenum (`vel='f'`)
      - `'pedal'` / `'bourdon'`: 16'/32' pedal pipe (`vel='p'`/`'f'`, warm low-pass)

    Calibrated per-pipe via `_get_sample_rms_peak` against the same `0.148` RMS reference as the
    vocal consort. Accepts single notes, chords (list/tuple), or breakpoint curves on `note`,
    `amp`, `pan`, and `cutoff`, and pins pitches to a single pipe via `_pin_note_to_region`.
    Does NOT advance time by default.
    """
    if note is None:
        if advance:
            sleep(dur)
        return
    if isinstance(note, (list, tuple)) and not _is_pitch_curve(note):
        play_organ_chord(
            note,
            dur=dur,
            amp=amp,
            stop=stop,
            vel=vel,
            pan=pan,
            attack=attack,
            release=release,
            detune_cents=detune_cents,
            cutoff=cutoff,
            start=start,
            send=send,
            advance=advance,
        )
        return
    folder = sample_folder("organ")

    amp_is_curve = _is_pitch_curve(amp)
    amp_peak = max((float(v) for _, v in amp), default=0.14) if amp_is_curve else float(amp)

    st = str(stop).strip().lower()
    is_pedal = st in ("pedal", "bourdon", "sub")
    if vel is not None:
        vel_lbl = _pick_vel3(amp_peak, vel)
    elif st in ("flute", "gedackt", "soft", "hydraulis", "sanctuary", "window"):
        vel_lbl = "p"
    elif st in ("full", "cathedral", "plenum", "tutti", "grand"):
        vel_lbl = "f"
    elif is_pedal:
        vel_lbl = "p" if amp_peak < 0.14 else "f"
    else:
        vel_lbl = "mf"

    eff_cutoff = cutoff
    if eff_cutoff is None:
        if is_pedal:
            eff_cutoff = 1600.0
        elif vel_lbl == "p":
            eff_cutoff = 3600.0
        elif vel_lbl == "mf":
            eff_cutoff = 5400.0
        else:
            eff_cutoff = 7600.0

    dur_f = max(0.20, float(dur))
    is_curve, raw_m, raw_norm = _parse_pitch_spec(note)
    raw_m, raw_norm = _apply_active_transpose(is_curve, raw_m, raw_norm)

    if folder is None:
        lo_m = 17.0 if is_pedal else 24.0
        _, norm = _fold_note_to_range(is_curve, raw_m, raw_norm, lo_m, 96.0)
        atk_n = (
            float(attack)
            if attack is not None
            else (0.020 if dur_f <= 0.65 else (0.12 if vel_lbl == "p" else 0.06))
        )
        rel_n = float(release) if release is not None else (0.45 if dur_f >= 2.5 else (0.14 if dur_f <= 0.65 else 0.25))
        sus_n = max(0.06, dur_f - atk_n * 0.75)
        if is_pedal:
            o_partials = (1.0, 0.36, 0.14, 0.05)
            o_noise, o_ncut, o_scale = 0.008, 900.0, 0.34
        elif vel_lbl == "p":
            o_partials = (1.0, 0.14, 0.24, 0.05, 0.06)
            o_noise, o_ncut, o_scale = 0.014, 2400.0, 0.30
        elif vel_lbl == "mf":
            o_partials = (1.0, 0.72, 0.42, 0.34, 0.20, 0.14, 0.08)
            o_noise, o_ncut, o_scale = 0.012, 3600.0, 0.33
        else:
            o_partials = (1.0, 0.85, 0.62, 0.54, 0.38, 0.28, 0.20, 0.14, 0.09)
            o_noise, o_ncut, o_scale = 0.012, 4800.0, 0.35
        if amp_is_curve:
            amp_n = [(float(t), round(_clamp(float(v) * o_scale, 0.001, 0.85), 5)) for t, v in amp]
        else:
            amp_n = _clamp(amp_peak * o_scale, 0.002, 0.85)
        kw_o: dict = dict(
            synth="additive",
            partials=o_partials,
            amp=amp_n,
            pan=_clamp_pan_spec(pan, 0.95),
            detune_cents=float(detune_cents),
            attack=atk_n,
            sustain=sus_n,
            release=rel_n,
            cutoff=eff_cutoff,
            noise=o_noise,
            noise_cutoff=o_ncut,
        )
        if send is not None:
            kw_o["send"] = float(send)
        play(norm, **kw_o)
        if advance:
            sleep(dur_f)
        return

    _, norm = _fold_note_to_range(is_curve, raw_m, raw_norm, 24.0, 84.0)
    pin_norm, pin_det = _pin_note_to_region(folder, norm, float(detune_cents), velocity=vel_lbl)
    pin_m, pin_peak = _pinned_start_peak(pin_norm)

    # Fast staccato/toccata notes bypass the sluggish 150-400 ms pipe-speech ramp.
    start_f = (
        _clamp(float(start), 0.0, 0.45)
        if start is not None
        else (0.0035 if (dur_f <= 0.65 and attack is None and not is_curve) else 0.0)
    )
    atk_0 = (
        float(attack)
        if attack is not None
        else (0.025 if dur_f <= 0.65 else (0.14 if vel_lbl == "p" else 0.08))
    )
    rel_0 = float(release) if release is not None else (0.45 if dur_f >= 2.5 else (0.14 if dur_f <= 0.65 else 0.25))
    sus_0 = max(0.06, dur_f - atk_0 * 0.75)
    atk, sus, rel = _cap_sample_envelope(
        folder, pin_m, vel_lbl, pin_det, atk_0, sus_0, rel_0, peak_midi=pin_peak, start_frac=start_f
    )

    s_rms, s_peak = _get_sample_rms_peak(folder, pin_m, vel_lbl)
    norm_gain = 0.148 / s_rms
    stop_mult = (
        1.18
        if is_pedal
        else (1.02 if vel_lbl == "p" else (1.22 if vel_lbl == "mf" else 1.48))
    )
    gain = min(stop_mult * norm_gain, 2.35 / s_peak)
    if amp_is_curve:
        amp_out = [(float(t), round(_clamp(float(v) * gain, 0.002, 1.75), 5)) for t, v in amp]
    else:
        amp_out = _clamp(amp_peak * gain, 0.003, 1.75)
    pan_out = _clamp_pan_spec(pan, 0.95)
    kw = dict(
        amp=amp_out,
        pan=pan_out,
        velocity=vel_lbl,
        detune_cents=pin_det,
        attack=atk,
        sustain=sus,
        release=rel,
        loop=False,
        normalize=False,
        cutoff=eff_cutoff,
    )
    if start_f > 0.0:
        kw["start"] = start_f
    if send is not None:
        kw["send"] = float(send)
    sample_instrument(folder, pin_norm, **kw)
    if advance:
        sleep(dur_f)


def play_organ_chord(
    notes,
    dur: float = 4.0,
    amp: float | Sequence[tuple[float, float]] = 0.16,
    stop: str = "principal",
    vel: str | None = None,
    pan: float | Sequence[tuple[float, float]] = 0.0,
    spread: float = 0.22,
    stagger: float = 0.010,
    attack: float | None = None,
    release: float | None = None,
    detune_cents: float = 0.0,
    cutoff: float | str | Sequence[tuple[float, Any]] | None = None,
    start: float | None = None,
    send: float | None = 0.34,
    advance: bool = False,
) -> None:
    """Play a multi-voice pipe/positive organ chord with windchest stereo spread & tracker stagger."""
    raw_items = [x for x in (notes or []) if x is not None]
    # Deduplicate exact-same scalar pitches so identical pipe WAVs never double-stack at 0c.
    items = []
    seen_pitches: set[float] = set()
    for x in raw_items:
        if isinstance(x, (int, float)):
            k = round(float(x), 4)
            if k in seen_pitches:
                continue
            seen_pitches.add(k)
        items.append(x)
    dur_f = max(0.20, float(dur))
    if not items:
        if advance:
            sleep(dur_f)
        return
    n_v = len(items)
    amp_is_curve = _is_pitch_curve(amp)
    pan_is_curve = _is_pitch_curve(pan)
    scale_v = 1.0 / (n_v ** 0.44)
    step = min(float(stagger), 0.025) if (n_v > 1 and stagger > 0.0 and advance) else 0.0
    elapsed = 0.0
    for idx, n in enumerate(items):
        pos = (idx / (n_v - 1) - 0.5) * 2.0 if n_v > 1 else 0.0
        if pan_is_curve:
            v_pan = [(float(t), round(_clamp(float(p) + pos * float(spread), -0.90, 0.90), 4)) for t, p in pan]
        else:
            v_pan = _clamp(float(pan) + pos * float(spread), -0.90, 0.90)
        # Subtle rank detune (+/-0.25-0.35c) for gentle multi-pipe chorus breadth
        if n_v > 2:
            rank_det = float(detune_cents) + 0.35 * ((idx % 3) - 1)
        elif n_v == 2:
            rank_det = float(detune_cents) + (-0.25 if idx == 0 else +0.25)
        else:
            rank_det = float(detune_cents)
        voice_wt = 1.06 if idx in (0, n_v - 1) else 0.95
        if amp_is_curve:
            v_amp = [(float(t), float(v) * scale_v * voice_wt) for t, v in amp]
        else:
            v_amp = float(amp) * scale_v * voice_wt
        rem_dur = max(0.20, dur_f - elapsed)
        play_organ(
            n,
            amp=v_amp,
            dur=rem_dur,
            stop=stop,
            vel=vel,
            pan=v_pan,
            attack=attack,
            release=release,
            detune_cents=rank_det,
            cutoff=cutoff,
            start=start,
            send=send,
            advance=False,
        )
        if step > 0.0 and idx < n_v - 1:
            sleep(step)
            elapsed += step
    if advance:
        rem = dur_f - elapsed
        if rem > 1e-6:
            sleep(rem)


# ============================================================================
# 7. SINGING BOWLS & MALLETS (HAND CHIMES, VIBRAPHONE)
# ============================================================================


def play_singing_bowl(
    note,
    amp: float = 0.14,
    dur: float = 6.0,
    style: str = "rubbed",
    pan: float = 0.0,
    attack: float | None = None,
    release: float | None = None,
    detune_cents: float = 0.0,
    send: float | None = 0.34,
) -> None:
    """Recorded singing bowl (`samples/singing_bowls/`, `style='rubbed'` or `'struck'`).

    Does NOT advance time.
    """
    if note is None:
        return
    folder_path = sample_folder("singing_bowls")

    is_curve, raw_m, raw_norm = _parse_pitch_spec(note)
    raw_m, raw_norm = _apply_active_transpose(is_curve, raw_m, raw_norm)
    is_rubbed = style.strip().lower() in ("rubbed", "bowed", "p")
    vel_lbl = "p" if is_rubbed else "f"
    dur_sec_est = _beats_to_seconds_span(float(dur))
    hi_struck = 78.5 if dur_sec_est > 4.2 else 88.0
    lo_m, hi_m = (52.0, 85.0) if is_rubbed else (46.0, hi_struck)
    base_m, norm = _fold_note_to_range(is_curve, raw_m, raw_norm, lo_m, hi_m)

    atk_0 = float(attack) if attack is not None else (1.4 if is_rubbed else 0.012)
    rel_0 = float(release) if release is not None else (2.8 if is_rubbed else 4.0)
    sus_0 = max(0.15, float(dur) - atk_0 - rel_0 * 0.4)

    if folder_path is None:
        kw_b: dict = dict(
            synth="additive",
            partials=(1.0, 0.36, 0.18, 0.09, 0.04) if is_rubbed else (1.0, 0.44, 0.24, 0.13, 0.06),
            ratios=(1.0, 2.756, 5.404, 8.933, 13.34),
            partial_decay=0.35 if is_rubbed else 1.85,
            amp=_clamp(float(amp) * (0.48 if is_rubbed else 0.56), 0.002, 0.55),
            pan=float(pan),
            attack=atk_0,
            sustain=sus_0,
            release=rel_0,
            detune_cents=float(detune_cents),
            cutoff=6200.0 if is_rubbed else 8800.0,
        )
        if send is not None:
            kw_b["send"] = float(send)
        play(norm, **kw_b)
        return

    atk, sus, rel = _cap_sample_envelope(
        folder_path, base_m, vel_lbl, float(detune_cents), atk_0, sus_0, rel_0
    )

    kwargs = dict(
        amp=_clamp(float(amp) * 1.25, 0.002, 1.15),
        pan=float(pan),
        velocity=vel_lbl,
        attack=atk,
        sustain=sus,
        release=rel,
        detune_cents=float(detune_cents),
        loop=False,
        normalize=True,
    )
    if send is not None:
        kwargs["send"] = float(send)
    sample_instrument(folder_path, norm, **kwargs)


def play_hand_chime(
    note,
    amp: float = 0.18,
    dur: float = 3.5,
    pan: float | Sequence[tuple[float, float]] = +0.16,
    detune_cents: float = 0.0,
    cutoff: float | str | Sequence[tuple[float, Any]] | None = None,
    send: float | None = 0.30,
    advance: bool = False,
) -> None:
    """Play a recorded liturgical Hand Chime (`samples/hand_chimes/`, `C3-C7`, MIDI `48-96`)."""
    if note is None:
        if advance:
            sleep(dur)
        return
    folder = sample_folder("hand_chimes")
    items = (
        [x for x in note if x is not None]
        if (isinstance(note, (list, tuple)) and not _is_pitch_curve(note))
        else [note]
    )
    dur_f = max(0.25, float(dur))
    if not items:
        if advance:
            sleep(dur_f)
        return
    per_amp = (_clamp(float(amp), 0.004, 1.0) * 1.45) / (len(items) ** 0.55)
    pan_out = _clamp_pan_spec(pan, 0.95)
    for item in items:
        is_curve, raw_m, raw_norm = _parse_pitch_spec(item)
        raw_m, raw_norm = _apply_active_transpose(is_curve, raw_m, raw_norm)
        _, norm = _fold_note_to_range(is_curve, raw_m, raw_norm, 48.0, 96.0)
        if folder is None:
            kw_hc: dict = dict(
                synth="additive",
                partials=(1.0, 0.30, 0.10, 0.03),
                ratios=(1.0, 2.756, 5.404, 8.933),
                partial_decay=(0.65, 1.40, 2.40, 3.60),
                amp=_clamp(per_amp * 0.25, 0.002, 0.52),
                pan=pan_out,
                detune_cents=float(detune_cents),
                attack=0.002,
                sustain=dur_f * 0.45,
                release=max(0.35, dur_f * 0.55),
                cutoff=cutoff if cutoff is not None else 9200.0,
            )
            if send is not None:
                kw_hc["send"] = float(send)
            play(norm, **kw_hc)
            continue
        pin_norm, pin_det = _pin_note_to_region(folder, norm, float(detune_cents), velocity=None)
        pin_m, pin_peak = _pinned_start_peak(pin_norm)
        s_rms, _ = _get_sample_rms_peak(folder, pin_m, None)
        chime_comp = _clamp((0.072 / s_rms) ** 0.60, 0.75, 2.2)
        atk, sus, rel = _cap_sample_envelope(
            folder, pin_m, None, pin_det, 0.002, dur_f * 0.65, max(0.35, dur_f * 0.55),
            peak_midi=pin_peak,
        )
        kw = dict(
            amp=_clamp(per_amp * chime_comp, 0.003, 1.55),
            pan=pan_out,
            detune_cents=pin_det,
            attack=atk,
            sustain=sus,
            release=rel,
            loop=False,
            normalize=False,
        )
        if cutoff is not None:
            kw["cutoff"] = cutoff
        if send is not None:
            kw["send"] = float(send)
        sample_instrument(folder, pin_norm, **kw)
    if advance:
        sleep(dur_f)


def play_vibraphone(
    note,
    amp: float = 0.20,
    dur: float = 3.5,
    vel: str | None = None,
    bowed: bool = False,
    pan: float = +0.18,
    attack: float | None = None,
    release: float | None = None,
    detune_cents: float = 0.0,
    cutoff: float | str | None = None,
    send: float | None = 0.30,
    advance: bool = False,
) -> None:
    """Concert Vibraphone (MIDI `48-88`, `C3-E6`, struck) or Bowed Vibraphone (`bowed=True`, MIDI `53-88`, `F3-E6`).

    Supports fractional microtones, chords, and breakpoint pitch curves `[(beat, midi), ...]`.
    Pins pitches & curves to a single sample region via `_pin_note_to_region`.
    Does NOT advance time by default (`advance=False`).
    """
    if note is None:
        if advance:
            sleep(dur)
        return
    folder_key = "vibraphone_bowed" if bowed else "vibraphone"
    folder = sample_folder(folder_key)
    items = (
        [x for x in note if x is not None]
        if (isinstance(note, (list, tuple)) and not _is_pitch_curve(note))
        else [note]
    )
    if not items:
        if advance:
            sleep(dur)
        return
    vel_lbl = None if bowed else _pick_vel3(amp, vel)
    per_amp = _clamp(float(amp), 0.005, 1.2) / (len(items) ** 0.55)
    dur_f = max(0.25, float(dur))
    lo_m, hi_m = (53.0, 88.0) if bowed else (48.0, 88.0)
    for item in items:
        is_curve, raw_m, raw_norm = _parse_pitch_spec(item)
        raw_m, raw_norm = _apply_active_transpose(is_curve, raw_m, raw_norm)
        _, norm = _fold_note_to_range(is_curve, raw_m, raw_norm, lo_m, hi_m)
        atk_0 = float(attack) if attack is not None else (min(0.95, dur_f * 0.32) if bowed else 0.002)
        rel_0 = float(release) if release is not None else (max(0.8, dur_f * 0.45) if bowed else max(0.5, dur_f * 0.55))
        sus_0 = max(0.08, dur_f - atk_0 * (0.8 if bowed else 0.2))
        if folder is None:
            kw_v: dict = dict(
                synth="additive",
                partials=(1.0, 0.16, 0.03) if bowed else (1.0, 0.24, 0.04),
                ratios=(1.0, 4.0, 10.0),
                partial_decay=0.18 if bowed else (0.55, 1.90, 3.80),
                amp=_clamp(per_amp * (0.34 if bowed else 0.42), 0.002, 0.58),
                pan=float(pan),
                detune_cents=float(detune_cents),
                attack=atk_0,
                sustain=sus_0 * (1.0 if bowed else 0.65),
                release=rel_0,
                cutoff=cutoff if cutoff is not None else (5400.0 if bowed else 7800.0),
            )
            if send is not None:
                kw_v["send"] = float(send)
            play(norm, **kw_v)
            continue
        pin_norm, pin_det = _pin_note_to_region(folder, norm, float(detune_cents), velocity=vel_lbl)
        pin_m, pin_peak = _pinned_start_peak(pin_norm)
        s_rms, s_peak = _get_sample_rms_peak(folder, pin_m, vel_lbl)
        if bowed:
            vibe_gain = min(0.095 / s_rms, 1.85 / s_peak)
        else:
            target_rms = {"p": 0.038, "mf": 0.056, "f": 0.076}[vel_lbl]
            vibe_gain = min(1.35 * ((target_rms / s_rms) ** 0.78), 2.15 / s_peak)
        atk, sus, rel = _cap_sample_envelope(
            folder, pin_m, vel_lbl, pin_det, atk_0, sus_0, rel_0, peak_midi=pin_peak
        )
        kw = dict(
            amp=_clamp(per_amp * vibe_gain, 0.003, 1.85),
            pan=float(pan),
            detune_cents=pin_det,
            attack=atk,
            sustain=sus,
            release=rel,
            loop=False,
            normalize=False,
        )
        if vel_lbl is not None:
            kw["velocity"] = vel_lbl
        if cutoff is not None:
            kw["cutoff"] = cutoff
        if send is not None:
            kw["send"] = float(send)
        sample_instrument(folder, pin_norm, **kw)
    if advance:
        sleep(dur_f)


# ============================================================================
# 8. ACOUSTIC ORCHESTRAL & WORLD PERCUSSION CONSORT (CC0 1.0 SAMPLES)
# ============================================================================

_MISSING_PERC: set[tuple[str, str]] = set()


def _perc_file(folder_key: str, filename: str) -> str | None:
    folder = sample_folder(folder_key)
    if folder is None:
        return None
    fp = os.path.join(folder, filename)
    if os.path.isfile(fp):
        return fp
    if (folder_key, filename) not in _MISSING_PERC:
        _MISSING_PERC.add((folder_key, filename))
        print(f"[palette] WARNING: missing percussion sample {folder_key}/{filename} (stroke skipped)")
    return None


def _perc_calibrated_gain(fp: str, vel_tier: str = "mf", base_gain: float = 1.35) -> float:
    """Calibrate percussion WAV gain so quiet/distant recordings (`p`/`mf`) speak audibly
    while preserving natural dynamic hierarchy (`pp < p < mf < f < ff`)."""
    _, pk = _get_file_rms_peak(fp)
    target_pk = {
        "pp": 0.26,
        "p": 0.40,
        "mp": 0.52,
        "mf": 0.62,
        "f": 0.80,
        "ff": 0.95,
    }.get(str(vel_tier).strip().lower(), 0.58)
    # Blend raw recording level with peak-referenced calibration so soft files stay audible
    pk_comp = (target_pk / max(0.015, pk)) ** 0.72
    return _clamp(base_gain * pk_comp, 0.35, 8.5)


def _play_perc_oneshot(
    folder_key: str,
    filename: str,
    *,
    amp: float,
    vel_tier: str,
    base_gain: float,
    amp_hi: float,
    pan: float,
    pitch: float,
    cutoff: float | str | None,
    send: float | None,
    advance: bool,
    dur: float,
) -> None:
    fp = _perc_file(folder_key, filename)
    if fp is not None:
        gain = _perc_calibrated_gain(fp, vel_tier, base_gain=base_gain)
        kw = dict(amp=_clamp(float(amp) * gain, 0.004, amp_hi), pan=float(pan), pitch=float(pitch))
        if cutoff is not None:
            kw["cutoff"] = cutoff
        if send is not None:
            kw["send"] = float(send)
        sample(fp, **kw)
    if advance:
        sleep(float(dur))


def play_timpani(
    note,
    amp: float = 0.36,
    dur: float = 3.0,
    vel: str | None = None,
    pan: float = -0.16,
    detune_cents: float = 0.0,
    cutoff: float | str | None = None,
    send: float | None = 0.22,
    advance: bool = False,
) -> None:
    """Strike a pitch-calibrated orchestral timpani (`C2-Bb3`, MIDI `36-58`).

    Does NOT advance time by default (`advance=False`).
    """
    if note is None:
        if advance:
            sleep(dur)
        return
    folder = sample_folder("timpani")
    is_curve, raw_m, raw_norm = _parse_pitch_spec(note)
    raw_m, raw_norm = _apply_active_transpose(is_curve, raw_m, raw_norm)
    base_m, norm = _fold_note_to_range(is_curve, raw_m, raw_norm, 36.0, 58.0)
    vel_lbl = _pick_vel3(amp, vel)
    dur_f = max(0.3, float(dur))
    if folder is None:
        kw_t: dict = dict(
            synth="fm",
            mod_index=1.1,
            mod_ratio=1.50,
            mod_index_peak=3.8 if vel_lbl == "f" else (2.8 if vel_lbl == "mf" else 2.0),
            mod_decay=0.05,
            noise=0.08,
            noise_cutoff=1400.0,
            amp=_clamp(float(amp) * 0.62, 0.004, 0.75),
            pan=float(pan),
            detune_cents=float(detune_cents),
            attack=0.002,
            decay=min(0.35, dur_f * 0.32),
            sustain=dur_f * 0.35,
            sustain_level=0.30,
            release=max(0.30, dur_f * 0.45),
            cutoff=cutoff if cutoff is not None else (950.0 if vel_lbl == "f" else 720.0),
        )
        if not is_curve:
            kw_t["slide"] = -1.2
            kw_t["slide_dur"] = 0.06
        if send is not None:
            kw_t["send"] = float(send)
        play(norm, **kw_t)
        if advance:
            sleep(dur_f)
        return
    atk = 0.002
    sus = dur_f * 0.72
    rel = max(0.25, dur_f * 0.55)
    atk, sus, rel = _cap_sample_envelope(folder, base_m, vel_lbl, float(detune_cents), atk, sus, rel)
    _, s_pk = _get_sample_rms_peak(folder, base_m, vel_lbl)
    target_pk = {"p": 0.42, "mf": 0.65, "f": 0.85}[vel_lbl]
    timp_gain = _clamp(1.45 * ((target_pk / max(0.02, s_pk)) ** 0.68), 0.85, 5.5)
    kw = dict(
        amp=_clamp(float(amp) * timp_gain, 0.005, 1.85),
        pan=float(pan),
        velocity=vel_lbl,
        detune_cents=float(detune_cents),
        attack=atk,
        sustain=sus,
        release=rel,
        loop=False,
        normalize=False,
    )
    if cutoff is not None:
        kw["cutoff"] = cutoff
    if send is not None:
        kw["send"] = float(send)
    sample_instrument(folder, norm, **kw)
    if advance:
        sleep(dur_f)


def play_timpani_roll(
    note,
    dur: float = 4.0,
    amp=0.26,
    vel: str | None = None,
    pan: float = -0.16,
    attack: float = 0.35,
    release: float = 0.75,
    detune_cents: float = 0.0,
    cutoff: float | str | None = None,
    send: float | None = 0.24,
    advance: bool = True,
) -> None:
    """Sustained pitch-calibrated timpani roll (`C2-Bb3`, MIDI `36-58`, looped for `dur` beats).

    `amp` may be a float or a breakpoint list `[(beat, amp), ...]` for crescendos/swells.
    Advances time by `dur` by default (`advance=True`).
    """
    dur_f = max(0.25, float(dur))
    if note is None:
        if advance:
            sleep(dur_f)
        return
    folder = sample_folder("timpani_rolls")
    is_curve, raw_m, raw_norm = _parse_pitch_spec(note)
    raw_m, raw_norm = _apply_active_transpose(is_curve, raw_m, raw_norm)
    base_m, norm = _fold_note_to_range(is_curve, raw_m, raw_norm, 36.0, 58.0)

    if isinstance(amp, (list, tuple)):
        peak_a = max(float(v) for _, v in amp) if amp else 0.25
    else:
        peak_a = float(amp)

    vel_lbl = "f" if (vel in ("f", "ff") or (vel is None and peak_a >= 0.26)) else "p"
    atk = min(float(attack), dur_f * 0.45)
    rel = float(release)
    sus = max(0.08, dur_f - atk)
    if folder is None:
        kw_tr: dict = dict(
            synth="fm",
            mod_index=1.05 if vel_lbl == "f" else 0.78,
            mod_ratio=1.50,
            noise=0.09,
            noise_cutoff=900.0,
            amp=_scale_amp_spec(amp, 0.50, 0.65, lo_scalar=0.003),
            pan=float(pan),
            detune_cents=float(detune_cents),
            attack=atk,
            sustain=sus,
            release=rel,
            cutoff=cutoff if cutoff is not None else (640.0 if vel_lbl == "f" else 480.0),
        )
        if send is not None:
            kw_tr["send"] = float(send)
        play(norm, **kw_tr)
        if advance:
            sleep(dur_f)
        return
    s_rms, _ = _get_sample_rms_peak(folder, base_m, vel_lbl)
    target_rms = 0.055 if vel_lbl == "f" else 0.036
    roll_gain = _clamp(1.45 * ((target_rms / max(0.008, s_rms)) ** 0.70), 0.90, 4.5)
    amp_arg = _scale_amp_spec(amp, roll_gain, 1.75)
    kw = dict(
        amp=amp_arg,
        pan=float(pan),
        velocity=vel_lbl,
        detune_cents=float(detune_cents),
        attack=atk,
        sustain=sus,
        release=rel,
        loop=True,
        loop_crossfade=0.14,
        normalize=False,
    )
    if cutoff is not None:
        kw["cutoff"] = cutoff
    if send is not None:
        kw["send"] = float(send)
    sample_instrument(folder, norm, **kw)
    if advance:
        sleep(dur_f)


def play_bass_drum(
    amp=0.38,
    style: str = "hit",
    vel: str | None = None,
    dur: float | None = None,
    pan: float = -0.10,
    pitch: float = 0.0,
    attack: float | None = None,
    release: float | None = None,
    cutoff: float | str | None = None,
    send: float | None = 0.22,
    advance: bool = False,
) -> None:
    """Orchestral Concert Bass Drum / Gran Cassa (`samples/bass_drum/`).

    `style`: `'hit'` (`pp`/`p`/`mf`/`f`/`ff`), `'deep'` (`mf`/`ff`), `'roll'` (`pp`/`mf`/`ff`, looped),
    `'cresc_short'`, or `'cresc_med'`.
    Does NOT advance time by default (`advance=False`).
    """
    st = str(style).strip().lower()
    peak_a = max(float(v) for _, v in amp) if isinstance(amp, (list, tuple)) else float(amp)
    if st == "deep":
        fn = "deep_ff.wav" if (vel in ("f", "ff") or (vel is None and peak_a >= 0.34)) else "deep_mf.wav"
        is_roll = False
    elif st == "roll":
        v = _pick_vel3(peak_a, vel)
        fn = {"p": "roll_pp.wav", "mf": "roll_mf.wav", "f": "roll_ff.wav"}[v]
        is_roll = True
    elif st in ("cresc_short", "cresc_med"):
        fn = f"{st}.wav"
        is_roll = False
    else:
        v5 = _pick_vel5(peak_a, vel)
        fn = f"hit_{v5}.wav"
        is_roll = False

    fp = _perc_file("bass_drum", fn)
    if fp is None:
        d_f = float(dur) if dur is not None else (3.0 if st == "cresc_med" else (1.8 if st == "cresc_short" else 1.6))
        if is_roll or st in ("cresc_short", "cresc_med"):
            atk_n = float(attack) if attack is not None else (d_f * 0.75 if st.startswith("cresc") else min(0.45, d_f * 0.30))
            rel_n = float(release) if release is not None else 0.75
            kw_bd: dict = dict(
                synth="fm",
                mod_index=1.25,
                mod_ratio=1.41,
                noise=0.10,
                noise_cutoff=520.0,
                amp=_scale_amp_spec(amp, 0.50, 0.68, lo_scalar=0.003),
                pan=float(pan),
                attack=atk_n,
                sustain=max(0.08, d_f - atk_n),
                release=rel_n,
                cutoff=cutoff if cutoff is not None else 280.0,
            )
        else:
            kw_bd = dict(
                synth="fm",
                mod_index=1.45,
                mod_ratio=1.41,
                mod_index_peak=4.4,
                mod_decay=0.06,
                slide=-8.0,
                slide_dur=0.09,
                noise=0.12,
                noise_cutoff=700.0,
                amp=_scale_amp_spec(amp, 0.65, 0.80, lo_scalar=0.003),
                pan=float(pan),
                attack=float(attack) if attack is not None else 0.003,
                decay=0.22,
                sustain=0.16 if dur is None else min(0.65, float(dur) * 0.35),
                sustain_level=0.26,
                release=float(release) if release is not None else 0.55,
                cutoff=cutoff if cutoff is not None else (280.0 if st == "deep" else 380.0),
            )
        if send is not None:
            kw_bd["send"] = float(send)
        play(29.0 + float(pitch) if st == "deep" else 32.0 + float(pitch), **kw_bd)
        if advance and dur is not None:
            sleep(float(dur))
        return

    gain = 1.45 if is_roll else 1.35
    amp_arg = _scale_amp_spec(amp, gain, 1.8)
    kw = dict(amp=amp_arg, pan=float(pan), pitch=float(pitch), loop=is_roll)
    if is_roll:
        d_f = float(dur) if dur is not None else 4.0
        atk = float(attack) if attack is not None else min(0.45, d_f * 0.3)
        rel = float(release) if release is not None else 0.9
        kw.update(attack=atk, sustain=max(0.08, d_f - atk), release=rel, loop_crossfade=0.14)
    else:
        if attack is not None:
            kw["attack"] = float(attack)
        if dur is not None:
            kw["sustain"] = max(0.08, float(dur))
            kw["release"] = float(release) if release is not None else 0.8
        elif release is not None:
            kw["release"] = float(release)
        elif st not in ("cresc_short", "cresc_med"):
            # Hand-damped gran cassa decay (~4.2 s) instead of 12.5 s unbounded rumble
            kw["sustain"] = round(_seconds_to_beats_span(2.2), 3)
            kw["release"] = round(_seconds_to_beats_span(2.0), 3)
    if cutoff is not None:
        kw["cutoff"] = cutoff
    if send is not None:
        kw["send"] = float(send)
    sample(fp, **kw)
    if advance and dur is not None:
        sleep(float(dur))


def play_frame_drum(
    amp: float = 0.28,
    style: str = "open",
    size: str = "large",
    vel: str | None = None,
    pan: float = -0.20,
    pitch: float = 0.0,
    cutoff: float | str | None = None,
    send: float | None = 0.20,
    advance: bool = False,
    dur: float = 1.0,
) -> None:
    """Frame Drum / Tympanon (`samples/frame_drum/`).

    `size`: `'large'` or `'small'`. `style`: `'open'`, `'muted'`, or `'hand'`.
    Does NOT advance time by default (`advance=False`).
    """
    sz = "small" if str(size).strip().lower() in ("small", "s", "hi", "high") else "large"
    st = str(style).strip().lower()
    is_loud = (vel in ("mf", "f", "ff")) or (vel is None and float(amp) >= 0.26)
    v_lbl = "f" if is_loud else "p"
    if st in ("hand", "slap", "palm"):
        fn = f"{sz}_hand.wav"
    elif st in ("muted", "mute", "m", "damp"):
        fn = f"{sz}_muted_{v_lbl}.wav"
    else:
        fn = f"{sz}_{v_lbl}.wav"

    fp = _perc_file("frame_drum", fn)
    if fp is not None:
        _play_perc_oneshot(
            "frame_drum", fn, amp=amp, vel_tier=v_lbl, base_gain=1.45, amp_hi=1.8,
            pan=pan, pitch=pitch, cutoff=cutoff, send=send, advance=advance, dur=dur,
        )
        return
    base_m = (53.0 if sz == "small" else 44.0) + float(pitch)
    is_muted = st in ("muted", "mute", "m", "damp")
    is_hand = st in ("hand", "slap", "palm")
    kw_fd: dict = dict(
        synth="fm",
        mod_index=1.3 if is_hand else 1.0,
        mod_ratio=1.58,
        mod_index_peak=3.8 if is_hand else 3.0,
        mod_decay=0.035,
        slide=-4.0 if not is_muted else -2.0,
        slide_dur=0.05,
        noise=0.24 if is_hand else (0.14 if is_muted else 0.16),
        noise_cutoff=4600.0 if is_hand else 3200.0,
        amp=_clamp(float(amp) * 0.58, 0.003, 0.68),
        pan=float(pan),
        attack=0.002,
        decay=0.09 if is_muted else 0.16,
        sustain=0.04 if is_muted else 0.10,
        sustain_level=0.18 if is_muted else 0.28,
        release=0.12 if is_muted else 0.30,
        cutoff=cutoff if cutoff is not None else (2400.0 if is_muted else 4200.0),
    )
    if send is not None:
        kw_fd["send"] = float(send)
    play(base_m, **kw_fd)
    if advance:
        sleep(float(dur))


def play_tam_tam(
    amp=0.30,
    style: str = "hit",
    vel: str | None = None,
    dur: float | None = None,
    pan: float = +0.18,
    pitch: float = 0.0,
    attack: float | None = None,
    release: float | None = None,
    cutoff: float | str | None = None,
    send: float | None = 0.34,
    advance: bool = False,
) -> None:
    """Orchestral Tam-Tam / Dark Bronze Gong (`samples/tam_tam/`).

    `style`: `'hit'` (`pp`/`p`/`mf`/`f`/`ff`), `'roll_med'`, `'roll_long'`, `'scrape_1'`, `'scrape_2'`.
    Does NOT advance time by default (`advance=False`).
    """
    st = str(style).strip().lower()
    peak_a = max(float(v) for _, v in amp) if isinstance(amp, (list, tuple)) else float(amp)
    if st in ("roll_med", "roll_long", "scrape_1", "scrape_2"):
        fn = f"{st}.wav"
    elif st == "roll":
        fn = "roll_long.wav" if (dur is not None and float(dur) >= 6.0) else "roll_med.wav"
    elif st == "scrape":
        fn = "scrape_1.wav"
    else:
        v5 = _pick_vel5(peak_a, vel)
        fn = f"hit_{v5}.wav"

    fp = _perc_file("tam_tam", fn)
    if fp is not None:
        amp_arg = _scale_amp_spec(amp, 1.35, 1.8)
        kw = dict(amp=amp_arg, pan=float(pan), pitch=float(pitch))
        if attack is not None:
            kw["attack"] = float(attack)
        if dur is not None:
            kw["sustain"] = max(0.10, float(dur))
            kw["release"] = float(release) if release is not None else 2.5
        elif release is not None:
            kw["release"] = float(release)
        elif st not in ("roll_med", "roll_long"):
            # Hand-damped bronze decay (~7.5 s) instead of 31-34 s unbounded tail
            kw["sustain"] = round(_seconds_to_beats_span(4.2), 3)
            kw["release"] = round(_seconds_to_beats_span(3.3), 3)
        if cutoff is not None:
            kw["cutoff"] = cutoff
        if send is not None:
            kw["send"] = float(send)
        sample(fp, **kw)
    else:
        is_roll_tt = st in ("roll", "roll_med", "roll_long")
        is_scrape_tt = st in ("scrape", "scrape_1", "scrape_2")
        d_f = float(dur) if dur is not None else (5.0 if is_roll_tt else 3.8)
        atk_tt = float(attack) if attack is not None else (min(1.4, d_f * 0.40) if is_roll_tt else (0.25 if is_scrape_tt else 0.04))
        rel_tt = float(release) if release is not None else (2.0 if is_roll_tt else 2.8)
        kw_tt: dict = dict(
            synth="fm",
            mod_index=6.2 if is_scrape_tt else 4.8,
            mod_ratio=1.4142 if not is_scrape_tt else 2.732,
            noise=0.22,
            noise_cutoff=3400.0 if not is_scrape_tt else 5600.0,
            amp=_scale_amp_spec(amp, 0.36, 0.52, lo_scalar=0.002),
            pan=float(pan),
            attack=atk_tt,
            sustain=max(0.10, d_f - atk_tt * 0.5),
            release=rel_tt,
            cutoff=cutoff if cutoff is not None else (4800.0 if is_scrape_tt else 2800.0),
        )
        if send is not None:
            kw_tt["send"] = float(send)
        play((56.0 if is_scrape_tt else 38.0) + float(pitch), **kw_tt)
    if advance and dur is not None:
        sleep(float(dur))


def play_cymbal(
    amp=0.22,
    style: str = "susp",
    vel: str | None = None,
    dur: float | None = None,
    pan: float = +0.24,
    pitch: float = 0.0,
    attack: float | None = None,
    release: float | None = None,
    cutoff: float | str | None = None,
    send: float | None = 0.30,
    advance: bool = False,
) -> None:
    """Orchestral Suspended & Clash Cymbals (`samples/cymbals/`).

    `style`: `'susp'` (`pp`/`mp`/`f`/`ff`), `'bell'` (`pp`/`mf`), `'swell_short'`/`'swell_med'`/`'swell_long'`,
    `'roll'` (looped), `'bow_1'`/`'bow_2'`/`'bow_3'`, `'scrape'`, `'clash'` (`mp`/`ff`).
    Does NOT advance time by default (`advance=False`).
    """
    st = str(style).strip().lower()
    peak_a = max(float(v) for _, v in amp) if isinstance(amp, (list, tuple)) else float(amp)
    is_roll = False
    if st in ("swell_short", "swell_med", "swell_long", "bow_1", "bow_2", "bow_3", "scrape"):
        fn = f"{st}.wav"
    elif st == "bow":
        fn = "bow_2.wav"
    elif st == "swell":
        fn = "swell_long.wav" if (dur is not None and float(dur) >= 6.0) else "swell_med.wav"
    elif st == "bell":
        fn = "bell_mf.wav" if (vel in ("mf", "f", "ff") or (vel is None and peak_a >= 0.22)) else "bell_pp.wav"
    elif st == "clash":
        fn = "clash_ff.wav" if (vel in ("f", "ff") or (vel is None and peak_a >= 0.28)) else "clash_mp.wav"
    elif st == "roll":
        fn = "roll_f.wav" if (vel in ("f", "ff") or (vel is None and peak_a >= 0.26)) else "roll_mp.wav"
        is_roll = True
    else:
        v5 = _pick_vel5(peak_a, vel)
        fn = {"pp": "susp_pp.wav", "p": "susp_mp.wav", "mf": "susp_mp.wav", "f": "susp_f.wav", "ff": "susp_ff.wav"}[v5]

    fp = _perc_file("cymbals", fn)
    if fp is not None:
        cym_tier = _pick_vel5(peak_a, vel)
        cym_gain = _perc_calibrated_gain(fp, cym_tier, base_gain=1.35)
        amp_arg = _scale_amp_spec(amp, cym_gain, 1.7)
        kw = dict(amp=amp_arg, pan=float(pan), pitch=float(pitch), loop=is_roll)
        if is_roll:
            d_f = float(dur) if dur is not None else 4.0
            atk = float(attack) if attack is not None else min(0.5, d_f * 0.35)
            rel = float(release) if release is not None else 1.4
            kw.update(attack=atk, sustain=max(0.10, d_f - atk), release=rel, loop_crossfade=0.16)
        else:
            if attack is not None:
                kw["attack"] = float(attack)
            if dur is not None:
                kw["sustain"] = max(0.10, float(dur))
                kw["release"] = float(release) if release is not None else 1.5
            elif release is not None:
                kw["release"] = float(release)
            elif st in ("clash", "susp"):
                kw["sustain"] = round(_seconds_to_beats_span(3.0), 3)
                kw["release"] = round(_seconds_to_beats_span(2.4), 3)
        if cutoff is not None:
            kw["cutoff"] = cutoff
        if send is not None:
            kw["send"] = float(send)
        sample(fp, **kw)
    else:
        is_bow = st in ("bow", "bow_1", "bow_2", "bow_3")
        is_swell = st in ("swell", "swell_short", "swell_med", "swell_long")
        is_bell = st == "bell"
        d_f = float(dur) if dur is not None else (4.0 if (is_roll or is_swell or is_bow) else 2.2)
        if is_bow or is_bell:
            atk_c = float(attack) if attack is not None else (min(1.4, d_f * 0.42) if is_bow else 0.002)
            rel_c = float(release) if release is not None else (1.8 if is_bow else 1.4)
            kw_cy: dict = dict(
                synth="additive",
                partials=(1.0, 0.48, 0.28, 0.16, 0.08),
                ratios=(1.0, 2.756, 5.404, 8.933, 13.34),
                partial_decay=0.25 if is_bow else 1.6,
                amp=_scale_amp_spec(amp, 0.30, 0.42, lo_scalar=0.002),
                pan=float(pan),
                attack=atk_c,
                sustain=max(0.08, d_f - atk_c * 0.6),
                release=rel_c,
                cutoff=cutoff if cutoff is not None else 9500.0,
            )
            if send is not None:
                kw_cy["send"] = float(send)
            play((82.0 if is_bow else 79.0) + float(pitch), **kw_cy)
        else:
            atk_c = float(attack) if attack is not None else (min(2.2, d_f * 0.72) if is_swell else (min(0.6, d_f * 0.35) if is_roll else 0.005))
            rel_c = float(release) if release is not None else (1.6 if (is_roll or is_swell) else 1.8)
            kw_cy = dict(
                synth="fm",
                mod_index=8.5,
                mod_ratio=3.1416,
                noise=0.55,
                noise_cutoff=7800.0,
                amp=_scale_amp_spec(amp, 0.26, 0.40, lo_scalar=0.002),
                pan=float(pan),
                attack=atk_c,
                sustain=max(0.06, d_f - atk_c * 0.7),
                release=rel_c,
                cutoff=cutoff if cutoff is not None else 8200.0,
            )
            if send is not None:
                kw_cy["send"] = float(send)
            play(74.0 + float(pitch), **kw_cy)
    if advance and dur is not None:
        sleep(float(dur))


def play_rope_snare(
    amp: float = 0.22,
    style: str = "tabor",
    vel: str | None = None,
    pan: float = -0.24,
    pitch: float = 0.0,
    cutoff: float | str | None = None,
    send: float | None = 0.18,
    advance: bool = False,
    dur: float = 1.0,
) -> None:
    """Rope-Tension Drum (`samples/rope_snare/`).

    `style`: `'tabor'` (no snares), `'field'` (low dark snare), or `'snare'` (crisp high rope snare).
    Does NOT advance time by default (`advance=False`).
    """
    st = str(style).strip().lower()
    prefix = "field" if st in ("field", "low", "military") else ("snare" if st in ("snare", "hi", "high") else "tabor")
    v3 = _pick_vel3(amp, vel)
    fn = f"{prefix}_{v3}.wav"
    if _perc_file("rope_snare", fn) is not None:
        _play_perc_oneshot(
            "rope_snare", fn, amp=amp, vel_tier=v3, base_gain=1.40, amp_hi=1.8,
            pan=pan, pitch=pitch, cutoff=cutoff, send=send, advance=advance, dur=dur,
        )
        return
    base_m = (57.0 if prefix == "snare" else (48.0 if prefix == "field" else 46.0)) + float(pitch)
    kw_rs: dict = dict(
        synth="fm",
        mod_index=1.6,
        mod_ratio=1.68,
        mod_index_peak=3.8,
        mod_decay=0.03,
        slide=-3.0,
        slide_dur=0.04,
        noise=0.52 if prefix == "snare" else (0.34 if prefix == "field" else 0.14),
        noise_cutoff=6200.0 if prefix == "snare" else (4200.0 if prefix == "field" else 2800.0),
        amp=_clamp(float(amp) * 0.50, 0.003, 0.62),
        pan=float(pan),
        attack=0.002,
        decay=0.10,
        sustain=0.04,
        sustain_level=0.18,
        release=0.18 if prefix == "snare" else 0.24,
        cutoff=cutoff if cutoff is not None else (5800.0 if prefix == "snare" else 3400.0),
    )
    if send is not None:
        kw_rs["send"] = float(send)
    play(base_m, **kw_rs)
    if advance:
        sleep(float(dur))


def play_wood_perc(
    amp: float = 0.18,
    style: str = "woodblock",
    vel: str | None = None,
    pan: float = +0.14,
    pitch: float = 0.0,
    cutoff: float | str | None = None,
    send: float | None = 0.14,
    advance: bool = False,
    dur: float = 1.0,
) -> None:
    """Wooden Idiophones (`samples/wood_perc/`).

    `style`: `'woodblock'`, `'woodblock_lo'`, `'claves_hi'`, `'claves_lo'`, `'slit_lo'`, `'slit_hi'`.
    Does NOT advance time by default (`advance=False`).
    """
    st = str(style).strip().lower()
    v3 = _pick_vel3(amp, vel)
    if st == "woodblock_lo":
        fn = "woodblock_lo_mp.wav"
    elif st in ("claves_hi", "claves_lo", "slit_lo", "slit_hi"):
        fn = f"{st}_{'f' if v3 == 'f' else 'p'}.wav"
    elif st == "claves":
        fn = f"claves_hi_{'f' if v3 == 'f' else 'p'}.wav"
    elif st == "slit":
        fn = f"slit_lo_{'f' if v3 == 'f' else 'p'}.wav"
    else:
        fn = {"p": "woodblock_pp.wav", "mf": "woodblock_mp.wav", "f": "woodblock_f.wav"}[v3]

    if _perc_file("wood_perc", fn) is not None:
        _play_perc_oneshot(
            "wood_perc", fn, amp=amp, vel_tier=v3, base_gain=1.35, amp_hi=1.7,
            pan=pan, pitch=pitch, cutoff=cutoff, send=send, advance=advance, dur=dur,
        )
        return
    wp_pitch = {
        "woodblock": 80.0,
        "woodblock_lo": 73.0,
        "claves": 86.0,
        "claves_hi": 88.0,
        "claves_lo": 82.0,
        "slit": 62.0,
        "slit_lo": 58.0,
        "slit_hi": 67.0,
    }.get(st, 78.0) + float(pitch)
    is_slit = st.startswith("slit")
    kw_wp: dict = dict(
        synth="additive",
        partials=(1.0, 0.42, 0.16),
        ratios=(1.0, 2.32, 4.18) if not is_slit else (1.0, 2.04, 3.85),
        partial_decay=3.5 if is_slit else 6.5,
        noise=0.14,
        noise_cutoff=4800.0,
        amp=_clamp(float(amp) * 0.48, 0.002, 0.55),
        pan=float(pan),
        attack=0.001,
        decay=0.09 if is_slit else 0.035,
        sustain=0.02 if is_slit else 0.01,
        sustain_level=0.10,
        release=0.14 if is_slit else 0.05,
        cutoff=cutoff if cutoff is not None else (3200.0 if is_slit else 5600.0),
    )
    if send is not None:
        kw_wp["send"] = float(send)
    play(wp_pitch, **kw_wp)
    if advance:
        sleep(float(dur))


def play_iron_perc(
    amp=0.22,
    style: str = "anvil",
    vel: str | None = None,
    dur: float | None = None,
    pan: float = +0.22,
    pitch: float = 0.0,
    attack: float | None = None,
    release: float | None = None,
    cutoff: float | str | None = None,
    send: float | None = 0.24,
    advance: bool = False,
) -> None:
    """Iron & Metallic Idiophones (`samples/iron_perc/`).

    `style`: `'anvil'` (`p`/`mf`/`f`), `'anvil_dark'`, `'brake'` (`p`/`f`), `'brake_yarn'`,
    `'brake_bow_1'`, `'brake_bow_2'`, `'triangle'` (`p`/`f`), `'triangle_muted'`.
    Does NOT advance time by default (`advance=False`).
    """
    st = str(style).strip().lower()
    peak_a = max(float(v) for _, v in amp) if isinstance(amp, (list, tuple)) else float(amp)
    v3 = _pick_vel3(peak_a, vel)
    if st == "anvil_dark":
        fn = "anvil_dark_mf.wav"
    elif st in ("brake_yarn", "brake_bow_1", "brake_bow_2", "triangle_muted"):
        fn = f"{st}.wav"
    elif st == "brake_bow":
        fn = "brake_bow_1.wav"
    elif st == "brake":
        fn = f"brake_{'f' if v3 == 'f' else 'p'}.wav"
    elif st == "triangle":
        fn = f"triangle_{'f' if v3 == 'f' else 'p'}.wav"
    else:
        fn = f"anvil_{v3}.wav"

    fp = _perc_file("iron_perc", fn)
    if fp is not None:
        soft_iron = fn in ("triangle_p.wav", "triangle_f.wav", "triangle_muted.wav", "anvil_p.wav")
        iron_gain = 0.72 if soft_iron else _perc_calibrated_gain(fp, v3, base_gain=1.35)
        amp_arg = _scale_amp_spec(amp, iron_gain, 1.7)
        kw = dict(amp=amp_arg, pan=float(pan), pitch=float(pitch), normalize=soft_iron)
        if attack is not None:
            kw["attack"] = float(attack)
        if dur is not None:
            kw["sustain"] = max(0.08, float(dur))
            kw["release"] = float(release) if release is not None else 1.0
        elif release is not None:
            kw["release"] = float(release)
        if cutoff is not None:
            kw["cutoff"] = cutoff
        if send is not None:
            kw["send"] = float(send)
        sample(fp, **kw)
    else:
        is_bow_ir = st in ("brake_bow", "brake_bow_1", "brake_bow_2")
        is_tri = st in ("triangle", "triangle_muted")
        is_muted_tri = st == "triangle_muted"
        ir_pitch = (91.0 if is_tri else (69.0 if st == "anvil_dark" else (74.0 if st.startswith("brake") else 78.0))) + float(pitch)
        d_f = float(dur) if dur is not None else (3.5 if is_bow_ir else (0.35 if is_muted_tri else 1.4))
        atk_ir = float(attack) if attack is not None else (min(1.1, d_f * 0.38) if is_bow_ir else 0.001)
        rel_ir = float(release) if release is not None else (1.4 if is_bow_ir else (0.14 if is_muted_tri else 0.95))
        kw_ir: dict = dict(
            synth="additive",
            partials=(1.0, 0.58, 0.38, 0.22, 0.12),
            ratios=(1.0, 2.756, 4.91, 7.64, 11.2),
            partial_decay=0.22 if is_bow_ir else (5.0 if is_muted_tri else 1.9),
            amp=_scale_amp_spec(amp, 0.32 if not is_tri else 0.26, 0.48, lo_scalar=0.002),
            pan=float(pan),
            attack=atk_ir,
            sustain=max(0.03, d_f * (0.65 if is_bow_ir else 0.25)),
            release=rel_ir,
            cutoff=cutoff if cutoff is not None else (9800.0 if is_tri else 7200.0),
        )
        if send is not None:
            kw_ir["send"] = float(send)
        play(ir_pitch, **kw_ir)
    if advance and dur is not None:
        sleep(float(dur))


# ============================================================================
# 9. ACOUSTIC SPACE BUSES & PIANO VOICING EQ
# ============================================================================


@contextmanager
def piano_tone_fx():
    """Blüthner Model 1 hall-perspective EQ voicing."""
    with fx(
        "eq",
        low_shelf=-0.4,
        low_freq=140.0,
        mid_gain=-0.6,
        mid_freq=2200.0,
        mid_q=0.75,
        high_shelf=-0.8,
        high_freq=7500.0,
    ):
        yield


def _reverb_send_bus(
    name: str,
    *,
    amp,
    send: float,
    room: float,
    damp: float,
    trim: float,
    hpf_cutoff: str,
    eq_params: dict[str, float],
):
    return bus(
        name,
        amp=amp,
        fx=[
            fx("hpf", cutoff=hpf_cutoff, slope=24),
            fx("eq", **eq_params),
            fx("reverb", room=room, damp=damp, mix=1.0),
            fx("level", amp=round(trim, 4)),
        ],
        send=send,
    )


def temple_bus(
    name: str = "temple",
    send: float = 0.32,
    room: float = 0.84,
    damp: float = 0.34,
    trim: float = 0.86,
    amp=1.0,
):
    """Open marble temple acoustic send bus (`RT60 ~ 2.4 s`, warm stone)."""
    return _reverb_send_bus(
        name,
        amp=amp,
        send=send,
        room=room,
        damp=damp,
        trim=trim,
        hpf_cutoff="155hz",
        eq_params=dict(low_shelf=-1.0, low_freq=200.0, mid_gain=0.8, mid_freq=1150.0, high_shelf=0.6, high_freq=6000.0),
    )


def catacomb_bus(
    name: str = "catacomb",
    send: float = 0.30,
    room: float = 0.76,
    damp: float = 0.48,
    trim: float = 0.84,
    amp=1.0,
):
    """Intimate subterranean stone chamber send bus."""
    return _reverb_send_bus(
        name,
        amp=amp,
        send=send,
        room=room,
        damp=damp,
        trim=trim,
        hpf_cutoff="165hz",
        eq_params=dict(low_shelf=-1.5, low_freq=220.0, mid_gain=0.8, mid_freq=900.0, high_shelf=-2.0, high_freq=4500.0),
    )


def cathedral_bus(
    name: str = "cathedral",
    send: float = 0.36,
    room: float = 0.94,
    damp: float = 0.26,
    trim: float = 0.88,
    amp=1.0,
):
    """Vast stone nave / cathedral vault send bus (`RT60 ~ 3.8 s`)."""
    return _reverb_send_bus(
        name,
        amp=amp,
        send=send,
        room=room,
        damp=damp,
        trim=trim,
        hpf_cutoff="160hz",
        eq_params=dict(low_shelf=-1.6, low_freq=200.0, mid_gain=0.9, mid_freq=1400.0, high_shelf=1.2, high_freq=6200.0),
    )


def chapel_bus(
    name: str = "chapel",
    send: float = 0.32,
    room: float = 0.83,
    damp: float = 0.33,
    trim: float = 0.86,
    amp=1.0,
):
    """Luminous stone/wood chapel send bus (`RT60 ~ 2.2 s`, polyphonic clarity)."""
    return _reverb_send_bus(
        name,
        amp=amp,
        send=send,
        room=room,
        damp=damp,
        trim=trim,
        hpf_cutoff="165hz",
        eq_params=dict(low_shelf=-1.1, low_freq=200.0, mid_gain=0.9, mid_freq=1350.0, high_shelf=0.7, high_freq=6400.0),
    )


def concert_hall_bus(
    name: str = "concert_hall",
    send: float = 0.34,
    room: float = 0.88,
    damp: float = 0.26,
    trim: float = 0.86,
    amp=1.0,
):
    """Large concert hall send bus."""
    return _reverb_send_bus(
        name,
        amp=amp,
        send=send,
        room=room,
        damp=damp,
        trim=trim,
        hpf_cutoff="175hz",
        eq_params=dict(low_shelf=-1.4, low_freq=200.0, mid_gain=0.8, mid_freq=1600.0, high_shelf=0.7, high_freq=6800.0),
    )


def sanctuary_bus(
    name: str = "sanctuary",
    send: float = 0.34,
    room: float = 0.90,
    damp: float = 0.30,
    trim: float = 0.88,
    amp=1.0,
):
    """Warm wooden sanctuary / hall send bus."""
    return _reverb_send_bus(
        name,
        amp=amp,
        send=send,
        room=room,
        damp=damp,
        trim=trim,
        hpf_cutoff="155hz",
        eq_params=dict(low_shelf=-0.8, low_freq=180.0, mid_gain=1.0, mid_freq=1200.0, high_shelf=1.0, high_freq=7000.0),
    )
