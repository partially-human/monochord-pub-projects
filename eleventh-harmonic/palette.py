"""
Shared Musical DNA, Tuning Systems, and Instrument Recipes for
THE ELEVENTH HARMONIC: A 30-Minute Electro-Acoustic & Symphonic Suite in Five Movements.

Used by:
  - mvt1_fault_lines       (00:00 - 06:30 | 6:30 | D2 = 73.42 Hz | 12-TET vs Maqam Rast vs Pythagorean)
  - mvt2_glass_towers      (06:30 - 13:00 | 6:30 | F# / C Tritone | Spectral Stripping & Poly-tempo Drift)
  - mvt3_algorithmic_mirror(13:00 - 18:30 | 5:30 | Shepard-Risset Spiral | Neural Clones & Hard Cutoff)
  - mvt4_the_clearing      (18:30 - 23:30 | 5:00 | C2 = 65.41 Hz | 60 BPM Heartbeat, Formant Vowels & Natural Harmonics)
  - mvt5_symbiosis         (23:30 - 30:00 | 6:30 | C1 = 32.70 Hz | 24-Partial Just Intonation & The 11th Harmonic)
"""

import math
import os
import threading
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from monochord import *
from monochord import bus
from monochord.backend.base import FXNode
from monochord.core.samples import get_sample, get_sample_instrument
from monochord.dsl.context import get_timeline_context, pop_timeline_context, push_timeline_context
from monochord.dsl.fx import _next_fx_id
from monochord.dsl.threads import get_session
from monochord.dsl.time import get_current_clock

# Suite multisample library directory (resolved relative to palette.py)
SAMPLES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "samples"))
SAMPLES_SHARED_DIR = SAMPLES_DIR

# ============================================================================
# 1. FUNDAMENTAL FREQUENCIES & TUNING / HARMONIC SERIES HELPERS
# ============================================================================

# Movement I Home: D2 (73.42 Hz)
D1_HZ = 36.708
D2_HZ = 73.416
D3_HZ = 146.832
D4_HZ = 293.665

# Movement IV & V Home: C1 (32.70 Hz), C2 (65.41 Hz), C3 (130.81 Hz)
C1_HZ = 32.703
C2_HZ = 65.406
C3_HZ = 130.813
C4_HZ = 261.626

# The Keystone: The 11th Harmonic of C1 (359.73 Hz, ~551.3 cents above C4)
ELEVENTH_HARMONIC_C_HZ = C1_HZ * 11.0  # 359.733 Hz (F+4)
ELEVENTH_HARMONIC_D_HZ = D1_HZ * 11.0  # 403.788 Hz (G+4)

# Spatial Staging Constants (Tri-Polar Amphitheater)
PAN_WEST = 0.0        # North: Western Ensemble (spread -0.25 to +0.25)
PAN_ME_OUTER = -0.68  # Southwest: Middle Eastern Ensemble (Movements I-III)
PAN_EAST_OUTER = 0.68 # Southeast: East Asian Ensemble (Movements I-III)
PAN_ME_INNER = -0.22  # Center Clearing proximity (Movements IV-V)
PAN_EAST_INNER = 0.22 # Center Clearing proximity (Movements IV-V)

# Shared Motif Cells (in scale steps or semitone/ratio intervals)
MOTIF_WEST_OSTINATO = [0, 7, 12, 4, 7, 11, 12, 7]  # 12-TET D-major grid cell (F#=400c, C#=1100c)
MOTIF_MAQAM_RAST_CENTS = [0.0, 204.0, 355.0, 498.0, 702.0, 884.0, 1050.0, 1200.0]  # Rast on D (11/9 neutral 3rd = 355c, 7th = 1050c)
MOTIF_PYTHAGOREAN_FIFTHS_CENTS = [0.0, 701.955, 1403.91, 2105.865, 2807.82, 3509.775]  # Pure 3:2 stacks drifting sharp by 23.46c comma

# 24-Partial Natural Harmonic Series Ratios (1..24)
PARTIALS_1_TO_24 = list(range(1, 25))


def to_midi(pitch):
    """Convert a note name ('D4'), MIDI number (62), or float MIDI to float MIDI."""
    if isinstance(pitch, str):
        return float(note_to_midi(pitch))
    return float(pitch)


def to_hz(pitch_or_hz, is_hz=False):
    """Convert pitch (note name or MIDI) or raw Hz to frequency in Hz."""
    if is_hz:
        return float(pitch_or_hz)
    if isinstance(pitch_or_hz, str):
        return float(note_to_hz(pitch_or_hz))
    return float(midi_to_hz(pitch_or_hz))


def cents_to_hz(f0_hz, cents):
    """Return frequency in Hz shifted by `cents` from `f0_hz`."""
    return float(f0_hz) * (2.0 ** (float(cents) / 1200.0))


def cents_to_midi(base_note, cents):
    """Return fractional MIDI pitch shifted by `cents` from `base_note`."""
    return to_midi(base_note) + (float(cents) / 100.0)


def ratio_to_hz(f0_hz, num, den=1.0):
    """Return Just Intonation frequency `f0_hz * (num / den)`."""
    return float(f0_hz) * (float(num) / float(den))


def ratio_to_midi(f0_hz, num, den=1.0):
    """Return fractional MIDI note for Just Intonation ratio `f0_hz * (num / den)`."""
    return float(hz_to_midi(ratio_to_hz(f0_hz, num, den)))


def harmonic_hz(f0_hz, partial_n):
    """Return frequency of the n-th natural harmonic of `f0_hz`."""
    return float(f0_hz) * float(partial_n)


def harmonic_midi(f0_hz, partial_n):
    """Return fractional MIDI note of the n-th natural harmonic of `f0_hz`."""
    return float(hz_to_midi(harmonic_hz(f0_hz, partial_n)))


def maqam_rast_midi(root_hz=D3_HZ, degree=0, octave_offset=0):
    """
    Return fractional MIDI pitch in Maqam Rast from `root_hz`.
    degree 0..7 maps through [0, 204, 355 (11:9 neutral 3rd), 498, 702, 884, 1050 (neutral 7th), 1200] cents.
    """
    oct_shift = (degree // 7) + octave_offset
    idx = degree % 7
    cents = MOTIF_MAQAM_RAST_CENTS[idx] + (oct_shift * 1200.0)
    return float(hz_to_midi(cents_to_hz(root_hz, cents)))


# ============================================================================
# 1B. MULTISAMPLE & NATIVE SYNTH AUTO-FALLBACK ENGINE
# ============================================================================

# Synth-only keyword arguments stripped when routing to `sample_instrument`
_SYNTH_ONLY_KWARGS = (
    "synth",
    "vibrato",
    "vibrato_rate",
    "vibrato_depth",
    "vibrato_delay",
    "vibrato_onset",
    "gritty",
    "body",
    "noise",
    "noise_cutoff",
    "cutoff_peak",
    "cutoff_decay",
    "res",
    "damp",
    "pluck_decay",
    "partials",
    "ratios",
    "partial_decay",
    "inharmonicity",
    "vowel",
    "target_vowel",
    "vowel_dur",
    "brightness",
    "mod_index",
    "mod_ratio",
    "mod_index_peak",
    "mod_decay",
    "detune",
    "pulse_width",
)

# Sample-only keyword arguments stripped when routing to native `play()`
_SAMPLE_ONLY_KWARGS = (
    "loop",
    "loop_crossfade",
    "normalize",
    "velocity",
    "rate",
    "start",
    "finish",
)

# Per-instrument gain calibration scalars for multisample libraries
_INST_GAIN_SCALES = {
    "violin": 1.52,
    "violin_pizz": 1.65,
    "violin_harmonics": 1.65,
    "viola": 1.85,
    "viola_pizz": 1.50,
    "viola_harmonics": 1.50,
    "cello": 1.68,
    "cello_pizz": 1.40,
    "cello_harmonics": 1.40,
    "french_horn": 1.75,
    "bass_trombone": 1.42,
    "oud": 2.28,
    "ney": 2.25,
    "kamancheh": 1.82,
    "kamancheh_rebodied": 1.82,
    "daf": 2.65,
    "guqin": 1.52,
    "sheng": 0.38,
    "shakuhachi": 1.15,
    "taiko": 2.45,
    "singing_bowls": 1.10,
    "choir_vowels": 2.55,
    "choir_aah": 2.55,
    "choir_ooh": 2.55,
    "choir_mm": 2.55,
    "breath": 0.45,
}

# Per-instrument gain calibration scalars for native synthesis fallback
_NATIVE_GAIN_SCALES = {
    "violin": 0.72,
    "violin_pizz": 1.05,
    "violin_harmonics": 0.85,
    "viola": 0.78,
    "viola_pizz": 1.00,
    "viola_harmonics": 0.82,
    "cello": 0.76,
    "cello_pizz": 0.98,
    "cello_harmonics": 0.80,
    "french_horn": 0.85,
    "bass_trombone": 0.80,
    "piano": 0.85,
    "oud": 1.12,
    "ney": 0.82,
    "kamancheh": 0.78,
    "kamancheh_rebodied": 0.82,
    "daf": 1.28,
    "guqin": 1.05,
    "sheng": 0.48,
    "shakuhachi": 0.68,
    "taiko": 1.35,
    "singing_bowls": 0.88,
    "choir_vowels": 0.88,
    "choir_aah": 0.88,
    "choir_ooh": 0.88,
    "choir_mm": 0.82,
    "breath": 0.42,
}

_FOLDER_HAS_WAVS = {}
_FOLDER_RANGES = {}


def _has_sample_folder(folder_path):
    """Return True if `folder_path` contains `.wav` multisamples and `MONOCHORD_NATIVE_ONLY` is not set."""
    if os.environ.get("MONOCHORD_NATIVE_ONLY", "").strip().lower() in ("1", "true", "yes"):
        return False
    cached = _FOLDER_HAS_WAVS.get(folder_path)
    if cached is None:
        cached = bool(
            os.path.isdir(folder_path)
            and any(fname.lower().endswith(".wav") for fname in os.listdir(folder_path))
        )
        _FOLDER_HAS_WAVS[folder_path] = cached
    return cached


def _get_folder_range(folder_path):
    """Return cached (min_root_midi, max_root_midi, sorted_roots_tuple) from WAV filenames."""
    rng = _FOLDER_RANGES.get(folder_path)
    if rng is None:
        roots = []
        if os.path.isdir(folder_path):
            for fname in os.listdir(folder_path):
                if fname.endswith(".wav"):
                    stem = fname[:-4].split("_")[0]
                    if stem and stem[0] in "ABCDEFG":
                        try:
                            roots.append(float(note_to_midi(stem)))
                        except Exception:
                            pass
        roots_tuple = tuple(sorted(set(roots)))
        rng = (roots_tuple[0], roots_tuple[-1], roots_tuple) if roots_tuple else (0.0, 127.0, (60.0,))
        _FOLDER_RANGES[folder_path] = rng
    return rng


def _fold_pitch_to_folder(pitch_val, min_root, max_root, extra_semitones=0.0, roots=None):
    """
    Keep `pitch_val` in its written octave whenever `(pitch_midi + extra_semitones)` lies within
    the instrument's physical range `[min_root - 3.4, max_root + 3.4]`, folding by octaves
    if a note exceeds the outer instrument boundaries, and clamping within ±3.40 semitones
    of the nearest recorded root so pitch shift never exceeds the ±5.0 st guardrail.
    """
    m = to_midi(pitch_val)
    low_lim = min_root - 3.4
    high_lim = max_root + 3.4
    while m + extra_semitones < low_lim and m + 12.0 + extra_semitones <= high_lim:
        m += 12.0
    while m + extra_semitones > high_lim and m - 12.0 + extra_semitones >= low_lim:
        m -= 12.0
    if m + extra_semitones < low_lim:
        m = low_lim - extra_semitones
    elif m + extra_semitones > high_lim:
        m = high_lim - extra_semitones

    if roots:
        eff_m = m + extra_semitones
        nearest_r = min(roots, key=lambda r: (abs(eff_m - r), -r))
        if abs(eff_m - nearest_r) > 3.40:
            for cand in (m - 12.0, m + 12.0):
                if low_lim <= cand + extra_semitones <= high_lim:
                    cand_r = min(roots, key=lambda r: (abs((cand + extra_semitones) - r), -r))
                    if abs((cand + extra_semitones) - cand_r) <= 3.40:
                        m = cand
                        nearest_r = cand_r
                        break
            else:
                if eff_m > nearest_r + 3.40:
                    m = nearest_r + 3.40 - extra_semitones
                elif eff_m < nearest_r - 3.40:
                    m = nearest_r - 3.40 - extra_semitones

    return max(0.0, min(127.0, float(m)))


def _clamp_to_root(midi_val, root_midi, extra_semitones=0.0, max_shift=3.40):
    """Clamp `midi_val` so `(midi_val + extra_semitones) - root_midi` stays within `±max_shift`."""
    eff = float(midi_val) + float(extra_semitones)
    lo = float(root_midi) - max_shift
    hi = float(root_midi) + max_shift
    if eff < lo:
        return lo - float(extra_semitones)
    if eff > hi:
        return hi - float(extra_semitones)
    return float(midi_val)


def _prepare_sample_note(note, folder_path, dur=1.5, detune_cents=0.0, target_note=None, slide=None, slide_dur=None):
    """
    Normalize a single note, chord list, or breakpoint pitch envelope for `sample_instrument`,
    converting `target_note` / `slide` into a 2-point pitch envelope and clamping within ±3.4 st.
    """
    if note is None or (isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
        return None
    min_root, max_root, roots = _get_folder_range(folder_path)
    extra_semi = (float(detune_cents) / 100.0) if isinstance(detune_cents, (int, float)) else 0.0

    # Check if `note` is already a breakpoint envelope `[(beat, pitch), ...]`
    if (
        isinstance(note, (list, tuple))
        and len(note) > 0
        and isinstance(note[0], (list, tuple))
        and len(note[0]) == 2
        and isinstance(note[0][0], (int, float))
    ):
        start_m = _fold_pitch_to_folder(note[0][1], min_root, max_root, extra_semi, roots)
        best_root = min(roots, key=lambda r: (abs(start_m - r), -r)) if roots else start_m
        return [
            (
                float(b),
                start_m if idx == 0 else _clamp_to_root(
                    _fold_pitch_to_folder(p, min_root, max_root, extra_semi, roots),
                    best_root,
                    extra_semi,
                ),
            )
            for idx, (b, p) in enumerate(note)
        ]

    # Convert `target_note` or `slide` into a 2-point pitch envelope
    if (target_note is not None or slide is not None) and not isinstance(note, (list, tuple)):
        start_m = _fold_pitch_to_folder(note, min_root, max_root, extra_semi, roots)
        best_root = min(roots, key=lambda r: (abs(start_m - r), -r)) if roots else start_m
        if target_note is not None:
            delta = to_midi(target_note) - to_midi(note)
            raw_end = start_m + delta
        else:
            raw_end = start_m + float(slide)
        end_m = _clamp_to_root(raw_end, best_root, extra_semi)
        s_dur = float(slide_dur) if slide_dur is not None else max(0.05, float(dur) * 0.75)
        return [(0.0, start_m), (s_dur, end_m)]

    # Chord sequence
    if isinstance(note, (list, tuple)):
        out = []
        for item in note:
            if item is None or (isinstance(item, str) and item.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
                continue
            if isinstance(item, (list, tuple)) and len(item) == 2 and isinstance(item[0], (int, float)):
                out.append((float(item[0]), _fold_pitch_to_folder(item[1], min_root, max_root, extra_semi, roots)))
            else:
                out.append(_fold_pitch_to_folder(item, min_root, max_root, extra_semi, roots))
        return out

    return _fold_pitch_to_folder(note, min_root, max_root, extra_semi, roots)


_WARM_GRIT_FX_CACHE = {}


@contextmanager
def _warm_grit_fx(distort=0.15, mix=0.20):
    """
    Shared subtle analog tape/tube warmth (`fx("distortion", distort=0.15, mix=0.20)`).
    Reuses a single cached `FXNode` per parent bus/graph so per-note calls never create
    duplicate FX buses or trigger `fx('distortion') created per note inside a loop` lint warnings.
    """
    session = get_session()
    backend = session.backend
    curr = get_timeline_context()
    parent_node = curr.fx_stack[-1] if curr.fx_stack else None
    parent_id = parent_node.fx_id if parent_node is not None else None
    key = (id(backend), parent_id, round(float(distort), 3), round(float(mix), 3))
    node = _WARM_GRIT_FX_CACHE.get(key)
    if node is None or getattr(backend, "fx_nodes", {}).get(node.fx_id) is None:
        node = FXNode(
            fx_id=_next_fx_id("distortion"),
            name="distortion",
            params={"distort": float(distort), "mix": float(mix)},
            parent_id=parent_id,
            start_time=0.0,
        )
        node.internal = True
        backend.register_fx(node)
        _WARM_GRIT_FX_CACHE[key] = node
    push_timeline_context(replace(curr, fx_stack=curr.fx_stack + (node,)))
    try:
        yield
    finally:
        pop_timeline_context()


@contextmanager
def _dry_send_override(send=0.0):
    """
    Temporarily lower or zero out `bus_send` on the active timeline context so sub-bass (`send=0.0`)
    and close-mic percussion transients (`send=0.03`) stay dry and punchy at 0.5m without muddying
    the cathedral reverb bus (`hall_bus`).
    """
    curr = get_timeline_context()
    if getattr(curr, "bus_name", None) is not None:
        push_timeline_context(replace(curr, bus_send=float(send)))
        try:
            yield
        finally:
            pop_timeline_context()
    else:
        yield


def _resolve_safe_loop_kwargs(folder_path, prepared_note, dur, kwargs):
    """
    Audit sample region loop steadiness (`loop_duration_s`, `loop_drop_db`, `loop_steady`)
    and total envelope duration so `sample_instrument` only enables `loop=True` (with
    `loop_crossfade=0.065`) when the envelope exceeds the natural sample length AND the loop
    region is steady (`>= 0.51s`, `<= 5.90 dB` drop) across all notes in a chord.
    """
    kwargs.setdefault("loop_crossfade", 0.065)
    try:
        bank = get_sample_instrument(folder_path)
        if (
            isinstance(prepared_note, (list, tuple))
            and len(prepared_note) > 0
            and isinstance(prepared_note[0], (list, tuple))
            and len(prepared_note[0]) == 2
            and isinstance(prepared_note[0][0], (int, float))
        ):
            midi_list = [float(prepared_note[0][1])]
            max_env_m = max(float(pt[1]) for pt in prepared_note)
        elif isinstance(prepared_note, (list, tuple)):
            midi_list = [
                float(item[0][1]) if isinstance(item, (list, tuple)) else float(to_midi(item))
                for item in prepared_note
            ]
            max_env_m = None
        else:
            midi_list = [float(to_midi(prepared_note))]
            max_env_m = None

        clock = get_current_clock()
        cur_b = clock.logical_beats if clock is not None else 0.0
        sec_per_beat = clock.duration_to_seconds(1.0, from_beat=cur_b) if clock is not None else 0.5
        session = get_session()
        cond_clk = getattr(session, "conductor_clock", None)
        if cond_clk is not None:
            sec_per_beat = max(sec_per_beat, cond_clk.duration_to_seconds(1.0, from_beat=cur_b))
        sec_per_beat_safe = max(sec_per_beat, 0.80)

        att_b = float(kwargs.get("attack", 0.0) or 0.0)
        dec_b = float(kwargs.get("decay", 0.0) or 0.0)
        sus_b = kwargs.get("sustain", None)
        if sus_b is None:
            sus_b = max(0.05, float(dur) * 0.65)
        else:
            sus_b = float(sus_b)
        rel_b = float(kwargs.get("release", 0.1) or 0.1)
        env_sec = (att_b + dec_b + sus_b + rel_b) * sec_per_beat
        env_sec_safe = (att_b + dec_b + sus_b + rel_b) * sec_per_beat_safe

        det_c = float(kwargs.get("detune_cents", 0.0) or 0.0)
        vel_arg = kwargs.get("velocity", 0.5)

        min_win_dur = 999.0
        all_steady = True
        any_needs_loop = False

        for ref_m in midi_list:
            best_midi = min(bank.sorted_notes, key=lambda m: (abs(ref_m - m), -m))
            layers = bank.regions_by_midi[best_midi]
            primary_reg, _ = bank.select(ref_m, velocity=vel_arg)
            check_regs = list({primary_reg.filepath: primary_reg, **{r.filepath: r for r in layers}}.values())
            for region in check_regs:
                sample_buf = get_sample(region.filepath)
                top_m = max(ref_m, max_env_m) if max_env_m is not None else ref_m
                rate = max(0.25, 2.0 ** (((top_m + abs(det_c) / 100.0 + 0.08) - region.midi_note) / 12.0))
                win_dur = sample_buf.duration / rate
                if win_dur < min_win_dur:
                    min_win_dur = win_dur
                if env_sec_safe > win_dur * 0.92:
                    any_needs_loop = True
                metrics = sample_buf.get_loop_metrics()
                eff_loop_s = float(metrics.get("loop_duration_s", 0.0)) / rate
                loop_drop_db = max(
                    float(metrics.get("loop_drop_db", 0.0)),
                    float(metrics.get("loop_excursion_db", 0.0)),
                )
                if eff_loop_s < 0.52 or loop_drop_db > 5.85:
                    all_steady = False

        if not kwargs.get("loop", True):
            all_steady = False

        if not any_needs_loop:
            kwargs["loop"] = False
            return

        if all_steady and kwargs.get("loop", True):
            kwargs["loop"] = True
        else:
            kwargs["loop"] = False
            scale = (min_win_dur * 0.88) / max(env_sec_safe, 1e-6)
            if scale < 1.0:
                if "attack" in kwargs:
                    kwargs["attack"] = att_b * scale
                if "decay" in kwargs:
                    kwargs["decay"] = dec_b * scale
                if "sustain" in kwargs:
                    kwargs["sustain"] = sus_b * scale
                if "release" in kwargs:
                    kwargs["release"] = rel_b * scale
    except Exception:
        pass


def _clamp_native_cutoff(val, default_hz, max_hz=8500.0):
    """Clamp numeric or breakpoint `cutoff` values to natural acoustic ceiling `max_hz` (<= 19800 Hz)."""
    if val is None:
        return min(float(max_hz), float(default_hz))
    if isinstance(val, (int, float)):
        v = float(val)
        if v >= 135.0:
            return min(float(max_hz), 19800.0, v)
        return v
    if isinstance(val, (list, tuple)):
        return [(float(b), _clamp_native_cutoff(v, default_hz, max_hz=max_hz)) for (b, v) in val]
    return val


def _is_breakpoint_pitch_env(note):
    """Return True if `note` is a pitch envelope `[(beat, pitch), ...]`."""
    return (
        isinstance(note, (list, tuple))
        and len(note) > 0
        and isinstance(note[0], (list, tuple))
        and len(note[0]) == 2
        and isinstance(note[0][0], (int, float))
    )


def _normalize_native_note(note):
    """Clamp single notes, chords, or breakpoint pitch envelopes safely within MIDI [12..120]."""
    if note is None or (isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
        return None
    if _is_breakpoint_pitch_env(note):
        return [(float(b), max(12.0, min(120.0, to_midi(p)))) for (b, p) in note]
    if isinstance(note, (list, tuple)):
        out = []
        for item in note:
            if item is None or (isinstance(item, str) and item.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
                continue
            if _is_breakpoint_pitch_env(item):
                out.append([(float(b), max(12.0, min(120.0, to_midi(p)))) for (b, p) in item])
            else:
                out.append(max(12.0, min(120.0, to_midi(item))))
        return out if out else None
    return max(12.0, min(120.0, to_midi(note)))


def _play_native_instrument(
    inst_key,
    note,
    dur=1.5,
    amp=0.20,
    pan=0.0,
    detune_cents=0.0,
    amp_scale=None,
    humanize_ms=15.0,
    amp_jitter=0.08,
    target_note=None,
    slide=None,
    slide_dur=None,
    gritty=False,
    **kwargs,
):
    """
    Synthesize an acoustic instrument family using Monochord's native DSP oscillators,
    body resonators, and formant/modal filters when external WAV sample libraries are absent.
    """
    norm_note = _normalize_native_note(note)
    if norm_note is None:
        return

    for k in _SAMPLE_ONLY_KWARGS:
        kwargs.pop(k, None)
    for k in _SYNTH_ONLY_KWARGS:
        kwargs.pop(k, None)

    eff_dur = max(0.06, float(dur))
    raw_cutoff = kwargs.pop("cutoff", None)
    att = kwargs.pop("attack", None)
    att = min(0.08, eff_dur * 0.15) if att is None else float(att)
    dec = kwargs.pop("decay", None)
    dec = 0.0 if dec is None else float(dec)
    sus = kwargs.pop("sustain", None)
    sus = max(0.0, eff_dur * 0.62) if sus is None else max(0.0, float(sus))
    sus_lvl = kwargs.pop("sustain_level", None)
    sus_lvl = 1.0 if sus_lvl is None else float(sus_lvl)
    rel = kwargs.pop("release", None)
    rel = max(0.18, eff_dur * 0.30) if rel is None else float(rel)

    has_pitch_env = _is_breakpoint_pitch_env(norm_note)
    kw = dict(kwargs)
    kw["pan"] = pan
    kw["detune_cents"] = detune_cents

    # Configure per-instrument native synthesis voice & spectral ceiling
    if inst_key == "violin":
        kw.update(synth="saw", body="violin", noise=0.04, noise_cutoff=4600)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 5000.0, max_hz=6400.0)
        if not has_pitch_env and eff_dur >= 0.45:
            kw.update(vibrato_rate=5.3, vibrato_depth=0.09, vibrato_delay=min(0.25, eff_dur * 0.25))
    elif inst_key == "viola":
        kw.update(synth="saw", body="viola", noise=0.045, noise_cutoff=4200)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 4400.0, max_hz=5800.0)
        if not has_pitch_env and eff_dur >= 0.45:
            kw.update(vibrato_rate=5.0, vibrato_depth=0.09, vibrato_delay=min(0.25, eff_dur * 0.25))
    elif inst_key == "cello":
        kw.update(synth="saw", body="cello", noise=0.04, noise_cutoff=3200)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 3600.0, max_hz=4600.0)
        if not has_pitch_env and eff_dur >= 0.50:
            kw.update(vibrato_rate=4.6, vibrato_depth=0.08, vibrato_delay=min(0.28, eff_dur * 0.25))
    elif inst_key in ("violin_pizz", "viola_pizz", "cello_pizz"):
        b_prof = inst_key.split("_")[0]
        p_dec = 0.78 if b_prof == "cello" else (0.62 if b_prof == "viola" else 0.52)
        kw.update(synth="pluck", body=b_prof, damp=0.44, pluck_decay=p_dec)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 4600.0, max_hz=5800.0)
        sus = min(sus, 0.08)
        rel = min(rel, 0.35)
    elif inst_key in ("violin_harmonics", "viola_harmonics", "cello_harmonics"):
        kw.update(synth="additive", partials=(1.0, 0.20, 0.05), partial_decay=2.8)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 6200.0, max_hz=9500.0)
        if not has_pitch_env and eff_dur >= 0.60:
            kw.update(vibrato_rate=4.1, vibrato_depth=0.03, vibrato_delay=0.30)
    elif inst_key == "french_horn":
        kw.update(synth="saw", body="horn", cutoff_peak=3600.0, cutoff_decay=min(0.30, eff_dur * 0.30))
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 2300.0, max_hz=3800.0)
        if not has_pitch_env and eff_dur >= 0.60:
            kw.update(vibrato_rate=4.4, vibrato_depth=0.05, vibrato_delay=0.30)
    elif inst_key == "bass_trombone":
        kw.update(synth="saw", body="horn", cutoff_peak=3400.0, cutoff_decay=min(0.26, eff_dur * 0.28))
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 2100.0, max_hz=3600.0)
    elif inst_key == "piano":
        kw.update(synth="piano", brightness=0.55)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 7200.0, max_hz=10000.0)
    elif inst_key == "oud":
        kw.update(synth="pluck", body="oud", damp=0.30, pluck_decay=1.45, noise=0.04, noise_cutoff=4500)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 4800.0, max_hz=6400.0)
        sus = min(sus, 1.20)
        rel = min(rel, 0.85)
    elif inst_key == "guqin":
        kw.update(synth="pluck", body="guitar", damp=0.24, pluck_decay=2.30, noise=0.035, noise_cutoff=4800)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 5400.0, max_hz=6800.0)
        sus = min(sus, 1.80)
        rel = min(rel, 1.20)
    elif inst_key == "ney":
        kw.update(synth="formant", vowel="u", body="flute", noise=0.10, noise_cutoff=4800)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 5200.0, max_hz=6800.0)
        if not has_pitch_env and eff_dur >= 0.45:
            kw.update(vibrato_rate=4.9, vibrato_depth=0.11, vibrato_delay=min(0.24, eff_dur * 0.25))
    elif inst_key == "shakuhachi":
        kw.update(synth="formant", vowel="o", body="flute", noise=0.11, noise_cutoff=5000)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 5400.0, max_hz=7000.0)
        if not has_pitch_env and eff_dur >= 0.45:
            kw.update(vibrato_rate=4.6, vibrato_depth=0.11, vibrato_delay=min(0.26, eff_dur * 0.25))
    elif inst_key in ("kamancheh", "kamancheh_rebodied"):
        v_char = "e" if inst_key == "kamancheh_rebodied" else "a"
        kw.update(synth="formant", vowel=v_char, body="violin", noise=0.06, noise_cutoff=4500)
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 5200.0, max_hz=7200.0)
        if not has_pitch_env and eff_dur >= 0.50:
            kw.update(vibrato_rate=5.1, vibrato_depth=0.09, vibrato_delay=min(0.24, eff_dur * 0.25))
    elif inst_key == "sheng":
        kw.update(synth="additive", partials=(1.0, 0.55, 0.35, 0.18, 0.08))
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 3600.0, max_hz=8500.0)
    elif inst_key == "singing_bowls":
        kw.update(
            synth="additive",
            partials=(1.0, 0.38, 0.22, 0.12, 0.06),
            ratios=(1.0, 2.71, 4.83, 7.15, 9.82),
            partial_decay=2.2,
        )
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 8500.0, max_hz=12000.0)
    elif inst_key in ("choir_vowels", "choir_aah", "choir_ooh", "choir_mm"):
        v_map = {"choir_aah": "a", "choir_ooh": "o", "choir_mm": "u", "choir_vowels": "o"}
        kw.update(synth="formant", vowel=v_map[inst_key], body="voice")
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 4200.0, max_hz=5600.0)
        if not has_pitch_env and eff_dur >= 0.60:
            kw.update(vibrato_rate=4.5, vibrato_depth=0.07, vibrato_delay=min(0.32, eff_dur * 0.28))
    elif inst_key == "taiko":
        kw.update(
            synth="fm",
            mod_index=1.6,
            mod_ratio=1.41,
            mod_index_peak=4.2,
            mod_decay=0.06,
            noise=0.14,
            noise_cutoff=2800,
        )
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 950.0, max_hz=1400.0)
        if not has_pitch_env and target_note is None and slide is None:
            slide = -7.0
            slide_dur = 0.09
        dec = max(dec, min(0.18, eff_dur * 0.25))
        sus = min(sus, 0.12)
        sus_lvl = min(sus_lvl, 0.32)
        rel = min(rel, 0.38)
    elif inst_key == "daf":
        kw.update(
            synth="fm",
            mod_index=1.3,
            mod_ratio=1.58,
            mod_index_peak=3.6,
            mod_decay=0.04,
            noise=0.20,
            noise_cutoff=5800,
        )
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 5200.0, max_hz=6800.0)
        if not has_pitch_env and target_note is None and slide is None:
            slide = -4.0
            slide_dur = 0.05
        dec = max(dec, min(0.12, eff_dur * 0.22))
        sus = min(sus, 0.10)
        sus_lvl = min(sus_lvl, 0.28)
        rel = min(rel, 0.26)
    elif inst_key == "breath":
        kw.update(synth="pink_noise", body="voice")
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 4800.0, max_hz=6500.0)
    else:
        kw.update(synth="saw", body="violin")
        kw["cutoff"] = _clamp_native_cutoff(raw_cutoff, 4500.0, max_hz=6400.0)

    if not has_pitch_env:
        if target_note is not None:
            kw["target_note"] = max(12.0, min(120.0, to_midi(target_note)))
            kw["slide_dur"] = float(slide_dur) if slide_dur is not None else max(0.05, eff_dur * 0.72)
        elif slide is not None:
            kw["slide"] = float(slide)
            kw["slide_dur"] = float(slide_dur) if slide_dur is not None else max(0.05, eff_dur * 0.72)

    base_native_scale = _NATIVE_GAIN_SCALES.get(inst_key, 0.80)
    if amp_scale is not None:
        ref_sample_scale = _INST_GAIN_SCALES.get(inst_key, 1.35)
        gain_mult = base_native_scale * (float(amp_scale) / max(0.25, ref_sample_scale))
    else:
        gain_mult = base_native_scale

    if inst_key not in ("guqin", "sheng"):
        pan_val = float(pan) if isinstance(pan, (int, float)) else 0.0
        gain_mult /= math.sqrt(1.0 + (1.0 - min(1.0, abs(pan_val))) ** 2)
    if gritty:
        gain_mult *= 1.08

    eff_amp = float(amp) * gain_mult if isinstance(amp, (int, float)) else amp
    kw.update(
        attack=att,
        decay=dec,
        sustain=sus,
        sustain_level=sus_lvl,
        release=rel,
        amp=eff_amp,
    )

    jitter_beats = max(0.0, float(humanize_ms) / 500.0)

    @contextmanager
    def _trigger_tag_ctx():
        if inst_key in ("taiko", "daf"):
            curr = get_timeline_context()
            cur_src = str(curr.source_name or "main")
            if inst_key not in cur_src.lower():
                push_timeline_context(replace(curr, source_name=f"{cur_src}_{inst_key}"))
                try:
                    yield
                finally:
                    pop_timeline_context()
                return
        yield

    with _trigger_tag_ctx():
        if jitter_beats > 0.0 or amp_jitter > 0.0:
            with groove(jitter=jitter_beats, humanize_amp=max(0.0, float(amp_jitter))):
                play(norm_note, **kw)
        else:
            play(norm_note, **kw)


def _sample_instrument_human(
    folder_name,
    note,
    dur=1.5,
    amp=0.20,
    pan=0.0,
    detune_cents=0.0,
    amp_scale=None,
    **kwargs,
):
    """
    Schedule a humanized acoustic instrument via `sample_instrument` when WAV multisamples
    are present in `samples/`, or automatically synthesize a calibrated native DSP voice
    when sample libraries are absent.
    """
    if os.path.isabs(str(folder_name)) or os.sep in str(folder_name):
        folder_path = str(folder_name)
        inst_key = os.path.basename(folder_path.rstrip("/\\"))
    else:
        inst_key = str(folder_name)
        folder_path = os.path.join(SAMPLES_DIR, inst_key)

    humanize_ms = float(kwargs.pop("humanize_ms", 15.0) or 0.0)
    amp_jitter = float(kwargs.pop("amp_jitter", kwargs.pop("velocity_jitter", 0.08)) or 0.0)
    kwargs.pop("strum", None)

    target_note = kwargs.pop("target_note", None)
    slide = kwargs.pop("slide", None)
    slide_dur = kwargs.pop("slide_dur", None)
    gritty = kwargs.pop("gritty", False)

    if not _has_sample_folder(folder_path):
        _play_native_instrument(
            inst_key,
            note,
            dur=dur,
            amp=amp,
            pan=pan,
            detune_cents=detune_cents,
            amp_scale=amp_scale,
            humanize_ms=humanize_ms,
            amp_jitter=amp_jitter,
            target_note=target_note,
            slide=slide,
            slide_dur=slide_dur,
            gritty=gritty,
            **kwargs,
        )
        return

    # Strip synth-only kwargs that callers might pass
    for k in _SYNTH_ONLY_KWARGS:
        kwargs.pop(k, None)

    prepared_note = _prepare_sample_note(
        note,
        folder_path,
        dur=dur,
        detune_cents=detune_cents,
        target_note=target_note,
        slide=slide,
        slide_dur=slide_dur,
    )
    if prepared_note is None:
        return

    gain_mult = float(amp_scale) if amp_scale is not None else _INST_GAIN_SCALES.get(inst_key, 1.35)
    if inst_key not in ("guqin", "sheng"):
        pan_val = float(pan) if isinstance(pan, (int, float)) else 0.0
        gain_mult /= math.sqrt(1.0 + (1.0 - min(1.0, abs(pan_val))) ** 2)
    if gritty:
        gain_mult *= 1.08

    if isinstance(amp, (int, float)):
        eff_amp = float(amp) * gain_mult
        kwargs.setdefault("velocity", max(0.10, min(1.0, (float(amp) - 0.03) * 6.5)))
    else:
        eff_amp = amp

    kwargs.setdefault("pan", pan)
    kwargs.setdefault("detune_cents", detune_cents)
    kwargs.setdefault("loop", True)
    kwargs.setdefault("loop_crossfade", 0.065)
    kwargs.setdefault("normalize", True)
    _resolve_safe_loop_kwargs(folder_path, prepared_note, dur, kwargs)

    jitter_beats = max(0.0, humanize_ms / 500.0)
    if jitter_beats > 0.0 or amp_jitter > 0.0:
        with groove(jitter=jitter_beats, humanize_amp=max(0.0, amp_jitter)):
            sample_instrument(folder_path, prepared_note, amp=eff_amp, **kwargs)
    else:
        sample_instrument(folder_path, prepared_note, amp=eff_amp, **kwargs)


def _play_hybrid_grit_layer(
    note,
    dur=1.5,
    amp=0.18,
    pan=0.0,
    detune_cents=0.0,
    synth_type="formant",
    vowel="a",
    target_vowel=None,
    attack_chiff=0.020,
    cutoff=5200,
    noise_amt=0.14,
    noise_cutoff=4600,
    body_gain=0.18,
    target_note=None,
    slide=None,
    slide_dur=None,
    vibrato_rate=4.8,
    vibrato_depth=0.10,
):
    """
    Close-mic hybrid bow-rosin / breath-chiff / plectrum transient + formant/saw/pluck body layer.
    Provides 2.5–6 kHz spectral bite, tight initial attack (0.01–0.04), and continuous microtonal
    pitch-slide tracking alongside the primary instrument voice.
    """
    if note is None or (isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
        return
    if isinstance(note, (list, tuple)):
        if len(note) > 0 and isinstance(note[0], (list, tuple)) and len(note[0]) == 2:
            base_m = to_midi(note[0][1])
            end_m = to_midi(note[-1][1])
        else:
            return
    else:
        base_m = to_midi(note)
        end_m = None

    det_semi = (float(detune_cents) / 100.0) if isinstance(detune_cents, (int, float)) else 0.0
    f0 = midi_to_hz(base_m + det_semi)
    f_end = None
    if target_note is not None:
        f_end = midi_to_hz(to_midi(target_note) + det_semi)
    elif slide is not None:
        f_end = midi_to_hz(base_m + float(slide) + det_semi)
    elif end_m is not None and abs(end_m - base_m) > 0.01:
        f_end = midi_to_hz(end_m + det_semi)

    eff_dur = max(0.08, float(dur))
    att = max(0.010, min(0.040, float(attack_chiff)))
    dec = min(0.08, eff_dur * 0.18)
    sus = max(0.02, eff_dur * 0.48)
    rel = max(0.04, min(0.22, eff_dur * 0.22))
    base_amp = float(amp) if isinstance(amp, (int, float)) else 0.16

    kw = {
        "synth": synth_type,
        "attack": att,
        "decay": dec,
        "sustain": sus,
        "sustain_level": 0.34,
        "release": rel,
        "cutoff": float(cutoff),
        "noise": float(noise_amt),
        "noise_cutoff": float(noise_cutoff),
        "amp": base_amp * float(body_gain) * 1.15,
        "pan": pan,
    }
    if synth_type == "formant":
        kw["vowel"] = vowel
        if target_vowel:
            kw["target_vowel"] = target_vowel
            kw["vowel_dur"] = eff_dur * 0.65
    if vibrato_depth > 0.0 and eff_dur >= 0.45:
        kw["vibrato_rate"] = vibrato_rate
        kw["vibrato_depth"] = vibrato_depth
        kw["vibrato_delay"] = min(0.25, eff_dur * 0.25)
    if f_end is not None:
        kw["target_hz"] = f_end
        kw["slide_dur"] = float(slide_dur) if slide_dur is not None else max(0.05, eff_dur * 0.72)

    play_hz(f0, **kw)


# ============================================================================
# 2. SHARED ACOUSTIC SPACES (BUSES), SUB WEIGHT & MASTERING
# ============================================================================

def hall_bus(send=0.14):
    """
    Shared Tri-Polar Amphitheater hall reverb for Movements I, II, III, V:
    intimate close-mic dry front (`send=0.14`) with a dark, wide cathedral tail (`damp=0.62`).
    """
    return bus("hall", fx=fx("reverb", room=0.84, damp=0.62, mix=1.0), send=send)


def clearing_bus(send=0.12):
    """Intimate, unamplified natural wooden hall reflection for Movement IV (The Clearing)."""
    return bus("clearing", fx=fx("reverb", room=0.52, damp=0.68, mix=1.0), send=send)


@contextmanager
def modern_master_eq(sub_db=2.5, mud_db=-2.5, air_db=2.0, sub_hz="65hz", air_hz=3500.0):
    """
    3-Band Modern Master EQ Context Manager (`fx("eq", ...)`):
      - Low Shelf (`< 65 Hz`): `+2.5 dB` sub weight reinforcement
      - Mid Band (`320-550 Hz`): `-2.5 dB` mud cut
      - High Shelf (`3.5-10 kHz`): `+2.0 dB` close-mic presence & air boost
    """
    with fx("eq", low_shelf=sub_db, mid_gain=mud_db, high_shelf=air_db, low_freq=sub_hz, high_freq=air_hz):
        yield


@contextmanager
def modern_master_bus(sub_db=2.5, mud_db=-2.5, air_db=2.0, sub_hz="65hz", air_hz=3500.0, **kwargs):
    """
    Modern Master Bus combining 3-band sculptural EQ (`+2.5 dB` sub `< 65 Hz`, `-2.5 dB` mud cut
    `320-550 Hz`, `+2.0 dB` presence/air `3.5-10 kHz`) with subtle master saturation glue.
    Can be nested freely inside or outside `hall_bus()` / `clearing_bus()`.
    """
    with fx("eq", low_shelf=sub_db, mid_gain=mud_db, high_shelf=air_db, low_freq=sub_hz, high_freq=air_hz):
        with fx("distortion", distort=0.06, mix=0.12):
            yield


@contextmanager
def sidechain_bed_bus(trigger="taiko", amount=0.55, duck_db=-12.0, attack=0.015, release=0.35, **kwargs):
    """
    Dynamic Sidechain Bed Bus using `monochord` v0.9.0 folder-matched `fx("sidechain", trigger=...)`.
    Ducks sustained harmonic pads, drones, and string beds whenever `trigger` (e.g. `"taiko"` or `"daf"`)
    strikes, carving clean transient headroom without clobbering the active reverb send bus.
    """
    with fx("sidechain", trigger=trigger, amount=amount, duck_db=duck_db, attack=attack, release=release):
        yield


def play_sub_weight(
    note_or_part="D1",
    dur_or_beat=2.0,
    amp_or_dur=0.22,
    freq=None,
    amp=None,
    pan=0.0,
    harmonic2_ratio=0.22,
    cutoff="125hz",
    **kwargs,
):
    """
    Phase-Locked Mono Sub-Bass Reinforcement (`32-65 Hz`, `pan=0.0`):
    Provides deep physical sub weight (`sine` fundamental in `32-65 Hz` + gentle 2nd-harmonic
    warmth) to anchor D1 (36.71 Hz), F#1 (46.25 Hz), and C1 (32.70 Hz) pedal foundations.

    Supports both standard `palette.py` thread-context calls:
        `play_sub_weight("D1", dur=2.0, amp=0.24)`
        `play_sub_weight(36.708, dur=4.0, amp=0.22)`
    and explicit `(part, beat, dur, freq, amp)` signature:
        `play_sub_weight(part, beat, dur, freq, amp)`
    """
    if freq is not None or (
        not isinstance(note_or_part, (str, int, float))
        and isinstance(dur_or_beat, (int, float))
        and isinstance(amp_or_dur, (int, float))
    ):
        eff_dur = float(amp_or_dur)
        pitch_target = freq if freq is not None else "D1"
        eff_amp = float(amp) if amp is not None else 0.22
    else:
        pitch_target = note_or_part
        eff_dur = float(kwargs.pop("dur", dur_or_beat))
        eff_amp = float(amp if amp is not None else amp_or_dur)

    if isinstance(pitch_target, str):
        f0 = float(note_to_hz(pitch_target))
    elif isinstance(pitch_target, (int, float)):
        val = float(pitch_target)
        if isinstance(pitch_target, int) and 12 <= pitch_target <= 30:
            f0 = float(midi_to_hz(val))
        else:
            f0 = val
    else:
        f0 = D1_HZ

    # Fold into the physical sub-bass octave [31.5 Hz .. 66.0 Hz]
    while f0 > 66.0:
        f0 *= 0.5
    while f0 < 31.0:
        f0 *= 2.0

    att = float(kwargs.pop("attack", min(0.045, eff_dur * 0.12)))
    dec = float(kwargs.pop("decay", min(0.12, eff_dur * 0.15)))
    sus = float(kwargs.pop("sustain", max(0.05, eff_dur * 0.55)))
    rel = float(kwargs.pop("release", max(0.12, min(0.35, eff_dur * 0.22))))

    with _dry_send_override(0.0):
        with _warm_grit_fx(distort=0.12, mix=0.14):
            play_hz(
                f0,
                synth="additive",
                partials=(0.90, max(0.28, float(harmonic2_ratio) * 1.15), 0.10, 0.03),
                attack=att,
                decay=dec,
                sustain=sus,
                release=rel,
                amp=eff_amp * 0.50,
                pan=0.0,
            )


# ============================================================================
# 3. WESTERN ENSEMBLE RECIPES (NORTH VERTEX)
# ============================================================================

def play_fluid_piano(note, dur=1.0, amp=0.22, brightness=0.55, detune_cents=0.0, pan=0.0, **kwargs):
    """
    Electromagnetic Fluid Piano: acoustic piano with optional microtonal retuning (`detune_cents`
    or fractional MIDI from `ratio_to_midi`/`harmonic_midi`). Stays synthetic by design.
    """
    kwargs.setdefault("synth", "piano")
    kwargs.setdefault("brightness", brightness)
    kwargs.setdefault("sustain", max(0.0, dur * 0.45))
    kwargs.setdefault("release", max(0.3, dur * 0.75))
    kwargs.setdefault("detune_cents", detune_cents)
    kwargs.setdefault("amp", amp)
    kwargs.setdefault("pan", pan)
    play(note, **kwargs)


def play_fluid_piano_sustained(note, dur=3.0, amp=0.18, detune_cents=0.0, pan=0.0, **kwargs):
    """
    Electromagnetic Fluid Piano with infinite-sustain actuator glow:
    combines piano hammer attack with a smooth electromagnetic string sustain. Stays synthetic by design.
    """
    kw_piano = dict(kwargs)
    for k in ("partials", "ratios", "inharmonicity", "partial_decay"):
        kw_piano.pop(k, None)
    kw_piano.setdefault("synth", "piano")
    kw_piano.setdefault("brightness", 0.5)
    kw_piano.setdefault("sustain", max(0.0, dur * 0.5))
    kw_piano.setdefault("release", max(0.5, dur * 0.6))
    kw_piano.setdefault("detune_cents", detune_cents)
    kw_piano.setdefault("amp", amp * 0.75)
    kw_piano.setdefault("pan", pan)
    play(note, **kw_piano)

    kw_add = dict(kwargs)
    kw_add.pop("brightness", None)
    kw_add.setdefault("synth", "additive")
    kw_add.setdefault("partials", (1.0, 0.45, 0.2, 0.08))
    kw_add.setdefault("attack", min(1.2, dur * 0.4))
    kw_add.setdefault("sustain", max(0.0, dur * 0.5))
    kw_add.setdefault("release", max(0.8, dur * 0.45))
    kw_add.setdefault("detune_cents", detune_cents)
    kw_add.setdefault("amp", amp * 0.45)
    kw_add.setdefault("pan", pan)
    play(note, **kw_add)


def play_violin(note, dur=1.5, amp=0.18, pan=-0.18, vibrato=True, **kwargs):
    """
    Bowed Western Violin (Vn I / Vn II) — Hybrid Close-Mic + Grit:
    Combines multisampled acoustic violin with a tight bow-rosin chiff transient (`attack=0.016`),
    close-mic upper-formant sheen (`cutoff=5400 Hz`), and subtle analog warmth (`distort=0.15, mix=0.20`).
    """
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", False))
    kwargs.setdefault("attack", min(0.11, dur * 0.16))
    kwargs.setdefault("sustain", max(0.0, dur * 0.68))
    kwargs.setdefault("release", max(0.22, dur * 0.35))
    kwargs.setdefault("cutoff", 5400)
    with _warm_grit_fx(distort=0.16 if gritty else 0.15, mix=0.21 if gritty else 0.20):
        _sample_instrument_human("violin", note, dur=dur, amp=amp, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=dur,
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="formant",
            vowel="e",
            target_vowel="a",
            attack_chiff=0.016,
            cutoff=5200,
            noise_amt=0.12 if gritty else 0.09,
            noise_cutoff=4800,
            body_gain=0.13 if gritty else 0.10,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_rate=5.4,
            vibrato_depth=0.12 if vibrato else 0.0,
        )


def play_viola(note, dur=1.5, amp=0.18, pan=0.12, vibrato=True, **kwargs):
    """
    Bowed Western Viola — Hybrid Close-Mic + Grit:
    Combines multisampled acoustic viola with a tight bow-rosin transient (`attack=0.018`),
    close-mic C-string woody formant (`cutoff=5400 Hz`), and subtle analog warmth (`distort=0.15, mix=0.20`).
    """
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", False))
    kwargs.setdefault("attack", min(0.12, dur * 0.18))
    kwargs.setdefault("sustain", max(0.0, dur * 0.68))
    kwargs.setdefault("release", max(0.25, dur * 0.35))
    kwargs.setdefault("cutoff", 5400)
    with _warm_grit_fx(distort=0.16 if gritty else 0.15, mix=0.21 if gritty else 0.20):
        _sample_instrument_human("viola", note, dur=dur, amp=amp, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=dur,
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="formant",
            vowel="a",
            target_vowel="o",
            attack_chiff=0.018,
            cutoff=5400,
            noise_amt=0.15 if gritty else 0.11,
            noise_cutoff=4600,
            body_gain=0.21 if gritty else 0.16,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_rate=5.0,
            vibrato_depth=0.11 if vibrato else 0.0,
        )


def play_cello(note, dur=2.0, amp=0.22, pan=0.22, vibrato=True, **kwargs):
    """
    Bowed Western Cello — Hybrid Close-Mic + Grit:
    Combines multisampled acoustic cello with a gritty bow-rosin bite (`attack=0.022`),
    chest-cavity formant resonance (`cutoff=4800 Hz`), and analog warmth (`distort=0.15, mix=0.20`).
    """
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", False))
    kwargs.setdefault("attack", min(0.14, dur * 0.18))
    kwargs.setdefault("sustain", max(0.0, dur * 0.68))
    kwargs.setdefault("release", max(0.30, dur * 0.35))
    kwargs.setdefault("cutoff", 4800)
    with _warm_grit_fx(distort=0.17 if gritty else 0.15, mix=0.22 if gritty else 0.20):
        _sample_instrument_human("cello", note, dur=dur, amp=amp, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=dur,
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="formant",
            vowel="o",
            target_vowel="a",
            attack_chiff=0.022,
            cutoff=4800,
            noise_amt=0.16 if gritty else 0.12,
            noise_cutoff=4300,
            body_gain=0.22 if gritty else 0.17,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_rate=4.6,
            vibrato_depth=0.10 if vibrato else 0.0,
        )


def play_pizzicato(note, body_name="violin", dur=0.45, amp=0.14, pan=0.0, snap=False, **kwargs):
    """Plucked Western String Pizzicato (`violin_pizz`, `viola_pizz`, `cello_pizz`)."""
    folder = f"{body_name}_pizz" if body_name in ("violin", "viola", "cello") else "violin_pizz"
    kwargs.setdefault("attack", 0.002)
    kwargs.setdefault("sustain", 0.0)
    kwargs.setdefault("release", 0.22 if not snap else 0.16)
    kwargs.setdefault("loop", False)
    kwargs.setdefault("cutoff", 5600)
    kwargs.setdefault("velocity", "f" if snap else "mf")
    _sample_instrument_human(folder, note, dur=dur, amp=amp * (1.15 if snap else 1.0), pan=pan, **kwargs)


def play_french_horn(note, dur=2.0, amp=0.18, pan=-0.1, **kwargs):
    """Western French Horn backed by multisampled acoustic French horn with warm brass presence."""
    kwargs.setdefault("attack", min(0.14, dur * 0.18))
    kwargs.setdefault("sustain", max(0.0, dur * 0.68))
    kwargs.setdefault("release", max(0.28, dur * 0.35))
    kwargs.setdefault("cutoff", 4800)
    with _warm_grit_fx(distort=0.14, mix=0.18):
        _sample_instrument_human("french_horn", note, dur=dur, amp=amp, pan=pan, **kwargs)


def play_bass_trombone(note, dur=2.5, amp=0.20, pan=0.15, **kwargs):
    """Western Bass Trombone backed by multisampled acoustic bass trombone with brass bite."""
    kwargs.setdefault("attack", min(0.12, dur * 0.18))
    kwargs.setdefault("sustain", max(0.0, dur * 0.70))
    kwargs.setdefault("release", max(0.30, dur * 0.35))
    kwargs.setdefault("cutoff", 4600)
    with _warm_grit_fx(distort=0.15, mix=0.20):
        _sample_instrument_human("bass_trombone", note, dur=dur, amp=amp, pan=pan, **kwargs)


# ============================================================================
# 4. MIDDLE EASTERN ENSEMBLE RECIPES (SOUTHWEST VERTEX)
# ============================================================================

def play_oud(note, dur=1.0, amp=0.24, pan=PAN_ME_OUTER, **kwargs):
    """
    Middle Eastern Fretless Oud — Hybrid Close-Mic + Grit:
    Multisampled plucked lute with un-muffled risha plectrum transient (`cutoff >= 4200 Hz`,
    default `4800 Hz`), tight initial plectrum attack (`attack=0.012`), close-mic plucked string
    bite, and subtle analog warmth (`distort=0.15, mix=0.20`).
    """
    eff_dur = float(dur)
    if isinstance(note, (int, float, str)) and not (isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
        if to_midi(note) >= 79.0:
            eff_dur = min(eff_dur, 1.20)
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", False))
    user_cutoff = kwargs.pop("cutoff", None)
    eff_cutoff = max(4200.0, float(user_cutoff)) if user_cutoff is not None else 4800.0
    kwargs["cutoff"] = eff_cutoff
    kwargs.setdefault("attack", 0.003)
    kwargs.setdefault("sustain", max(0.0, eff_dur * 0.55))
    kwargs.setdefault("release", max(0.35, eff_dur * 0.65))
    kwargs.setdefault("velocity", "mf")
    kwargs.setdefault("loop", False)
    with _warm_grit_fx(distort=0.16 if gritty else 0.15, mix=0.21 if gritty else 0.20):
        _sample_instrument_human("oud", note, dur=eff_dur, amp=amp * 0.95, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=min(eff_dur, 0.85),
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="pluck",
            attack_chiff=0.012,
            cutoff=eff_cutoff,
            noise_amt=0.15 if gritty else 0.12,
            noise_cutoff=4600,
            body_gain=0.20 if gritty else 0.16,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_depth=0.0,
        )


def play_ney(note, dur=1.5, amp=0.20, pan=PAN_ME_OUTER, **kwargs):
    """
    Middle Eastern Ney — Hybrid Close-Mic + Grit:
    Multisampled end-blown reed flute layered with a tight breath-chiff transient (`attack=0.024`),
    un-muffled air edge (`cutoff=5600 Hz`), and subtle analog warmth (`distort=0.15, mix=0.20`).
    """
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", False))
    kwargs.setdefault("attack", min(0.09, dur * 0.15))
    kwargs.setdefault("sustain", max(0.0, dur * 0.68))
    kwargs.setdefault("release", max(0.24, dur * 0.35))
    kwargs.setdefault("cutoff", 5600)
    with _warm_grit_fx(distort=0.16 if gritty else 0.15, mix=0.21 if gritty else 0.20):
        _sample_instrument_human("ney", note, dur=dur, amp=amp, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=dur,
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="formant",
            vowel="u",
            target_vowel="a",
            attack_chiff=0.024,
            cutoff=5600,
            noise_amt=0.18 if gritty else 0.14,
            noise_cutoff=5100,
            body_gain=0.20 if gritty else 0.16,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_rate=4.9,
            vibrato_depth=0.13,
        )


def play_kamancheh(note, dur=1.5, amp=0.20, pan=PAN_ME_OUTER, **kwargs):
    """
    Middle Eastern Kamancheh — Hybrid Close-Mic + Grit:
    Spiked fiddle voice combined with a gritty horsehair bow-rosin transient (`attack=0.018`),
    close-mic vocal formant cry (`cutoff=5500 Hz`), and analog warmth (`distort=0.16, mix=0.21`).
    """
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", True))
    kwargs.setdefault("attack", min(0.11, dur * 0.16))
    kwargs.setdefault("sustain", max(0.0, dur * 0.68))
    kwargs.setdefault("release", max(0.24, dur * 0.35))
    kwargs.setdefault("cutoff", 5500)
    with _warm_grit_fx(distort=0.17 if gritty else 0.15, mix=0.22 if gritty else 0.20):
        _sample_instrument_human("kamancheh", note, dur=dur, amp=amp, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=dur,
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="formant",
            vowel="a",
            target_vowel="i",
            attack_chiff=0.018,
            cutoff=5500,
            noise_amt=0.17 if gritty else 0.13,
            noise_cutoff=4800,
            body_gain=0.24 if gritty else 0.18,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_rate=5.2,
            vibrato_depth=0.14,
        )


_KAMANCHEH_REBODIED_SHARED_DIR = os.path.join(SAMPLES_DIR, "kamancheh_rebodied")
_KAMANCHEH_REBODIED_MVT1_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "mvt1_fault_lines", "samples", "kamancheh_rebodied")
)
_KAM_EQ_CACHE = {}
_KAM_EQ_LOCK = threading.Lock()


def _resolve_kamancheh_rebodied_dir():
    """Locate `kamancheh_rebodied` sample folder if built on disk, else default to `SAMPLES_DIR`."""
    if _has_sample_folder(_KAMANCHEH_REBODIED_SHARED_DIR):
        return _KAMANCHEH_REBODIED_SHARED_DIR
    if _has_sample_folder(_KAMANCHEH_REBODIED_MVT1_DIR):
        return _KAMANCHEH_REBODIED_MVT1_DIR
    return _KAMANCHEH_REBODIED_SHARED_DIR


@contextmanager
def _kamancheh_clean_eq_fx(
    low_shelf=-1.5,
    low_freq=280.0,
    mid_gain=-4.0,
    mid_freq=2020.0,
    mid_q=1.55,
    high_shelf=-3.4,
    high_freq=3000.0,
):
    """Per-voice kamancheh skin-bowl resonance sculpting EQ."""
    session = get_session()
    backend = session.backend
    if backend is None:
        yield
        return
    curr = get_timeline_context()
    parent_node = curr.fx_stack[-1] if curr.fx_stack else None
    parent_id = parent_node.fx_id if parent_node is not None else None
    key = (
        id(session),
        id(backend),
        parent_id,
        round(float(low_shelf), 2),
        round(float(low_freq), 1),
        round(float(mid_gain), 2),
        round(float(mid_freq), 1),
        round(float(mid_q), 2),
        round(float(high_shelf), 2),
        round(float(high_freq), 1),
    )
    with _KAM_EQ_LOCK:
        node = _KAM_EQ_CACHE.get(key)
        fx_map = getattr(backend, "_fx_nodes", None)
        if node is None or (isinstance(fx_map, dict) and fx_map.get(node.fx_id) is None):
            clock = get_current_clock()
            t0 = clock.logical_seconds if clock is not None else 0.0
            node = FXNode(
                fx_id=_next_fx_id("eq"),
                name="eq",
                params={
                    "low_shelf": float(low_shelf),
                    "low_freq": float(low_freq),
                    "mid_gain": float(mid_gain),
                    "mid_freq": float(mid_freq),
                    "mid_q": float(mid_q),
                    "high_shelf": float(high_shelf),
                    "high_freq": float(high_freq),
                    "mix": 1.0,
                    "amp": 1.0,
                },
                parent_id=parent_id,
                start_time=t0,
            )
            node.internal = True
            backend.register_fx(node)
            _KAM_EQ_CACHE[key] = node
    push_timeline_context(replace(curr, fx_stack=curr.fx_stack + (node,)))
    try:
        yield
    finally:
        pop_timeline_context()


def play_kamancheh_rebodied(
    note,
    dur=1.5,
    amp=0.20,
    pan=PAN_ME_OUTER,
    trim=1.0,
    dry_send=0.08,
    oct_max_midi=79.0,
    oct_amp_ratio=0.54,
    oct_pan_ratio=0.65,
    orig_amp=None,
    oct_scale_when_dry=True,
    **kwargs,
):
    """
    Ornamented Persian Kamancheh (`kamancheh_rebodied`):
    Features fretless finger-pad micro-scoops (-8c to -18c), single-bow Persian *tahrir*
    (+1.12 st *tekyeh* flick on sustained notes >= 1.35b), bow-pressure filter contour,
    skin-bowl anti-resonance EQ, and upper-octave bowed overtone sheen.
    """
    if note is None:
        return
    d = float(dur)
    kw_in = dict(kwargs)
    kw = dict(kwargs)
    gritty = bool(kw.pop("gritty", False))
    kw.pop("cutoff", None)
    detune_c = float(kw.get("detune_cents", 0.0) or 0.0)

    target_n = kw.pop("target_note", None)
    slide_v = kw.pop("slide", None)
    slide_d = kw.pop("slide_dur", None)
    m0 = float(to_midi(note))
    m1 = (
        float(to_midi(target_n))
        if target_n is not None
        else (m0 + float(slide_v) if slide_v is not None else None)
    )
    had_slide = (m1 is not None) and (abs(m1 - m0) > 0.02)

    is_short = d <= 0.55
    att = min(0.038, d * 0.15) if is_short else min(0.13, d * 0.20)
    sus = max(0.02, d * (0.64 if is_short else 0.70))
    rel = max(0.15, d * 0.25) if is_short else max(0.24, d * 0.32)

    sd = None
    if had_slide:
        raw_sd = float(slide_d) if slide_d is not None else max(0.06, d * 0.60)
        sd = max(0.04, min(d - 0.04, raw_sd)) if d > 0.10 else max(0.01, d * 0.60)
        if d - sd >= 1.15 and abs(m1 - m0) <= 2.2:
            t_tah = round(sd + (d - sd) * 0.52, 3)
            t_pk = round(min(d - 0.10, t_tah + 0.065), 3)
            t_ret = round(min(d - 0.03, t_tah + 0.140), 3)
            midi_env = [(0.0, m0), (sd, m1), (t_tah, m1), (t_pk, min(95.0, m1 + 1.05)), (t_ret, m1), (d, m1)]
        else:
            midi_env = [(0.0, m0), (sd, m1), (d, m1)]
    elif d >= 1.35:
        t_tah = round(d * 0.68, 3)
        t_pk = round(min(d - 0.10, t_tah + 0.065), 3)
        t_ret = round(min(d - 0.03, t_tah + 0.140), 3)
        midi_env = [(0.0, m0 - 0.18), (0.095, m0), (t_tah, m0), (t_pk, min(95.0, m0 + 1.12)), (t_ret, m0), (d, m0)]
    elif d >= 0.70:
        midi_env = [(0.0, m0 - 0.16), (0.085, m0), (d, m0)]
    elif d >= 0.44:
        midi_env = [(0.0, m0 - 0.08), (0.055, m0), (d, m0)]
    else:
        midi_env = None

    top_cut = max(4600.0, 8800.0 - max(0.0, m0 - 62.0) * 200.0)
    low_start = min(4200.0, top_cut * 0.42)
    if d >= 1.35 and not had_slide:
        t_tah = round(d * 0.68, 3)
        cut_sample = [
            (0.0, low_start),
            (d * 0.36, top_cut),
            (t_tah, top_cut * 0.84),
            (min(d - 0.02, t_tah + 0.070), top_cut * 0.68),
            (d, low_start * 1.20),
        ]
    elif d >= 0.85:
        cut_sample = [(0.0, low_start), (d * 0.38, top_cut), (d, low_start * 1.30)]
    else:
        cut_sample = top_cut

    vel_ref = float(amp) if orig_amp is None else float(orig_amp)
    kw.setdefault("attack", att)
    kw.setdefault("sustain", sus)
    kw.setdefault("release", rel)
    kw["cutoff"] = cut_sample
    kw.setdefault("velocity", "f" if (vel_ref >= 0.11 or (gritty and vel_ref >= 0.095)) else "p")
    kw.setdefault("humanize_ms", 8.0 if is_short else 12.0)

    max_m = max(m0, m1) if had_slide else m0
    use_oct = (max_m <= float(oct_max_midi)) and (d >= 0.35)
    no_oct_boost = 1.12 if (not use_oct and oct_scale_when_dry) else 1.0
    eff_a = float(amp) * float(trim) * no_oct_boost
    f_pan = float(pan)

    dry_ctx = _dry_send_override(dry_send) if (dry_send is not None and "send" not in kw) else nullcontext()
    with dry_ctx:
        with _kamancheh_clean_eq_fx():
            _sample_instrument_human(
                _resolve_kamancheh_rebodied_dir(),
                midi_env if midi_env is not None else note,
                dur=d,
                amp=eff_a,
                amp_scale=1.82,
                pan=f_pan,
                **kw,
            )
        if use_oct:
            ctx_rng = getattr(get_timeline_context(), "rng", None)
            rng_state = ctx_rng.getstate() if ctx_rng is not None else None
            try:
                orig_rel = kw_in.get("release")
                orig_hum = kw_in.get("humanize_ms")
                orig_send = kw_in.get("send")
                orig_loop = kw_in.get("loop")
                oct_kw = {
                    "dur": d if orig_loop is False else d * 0.82,
                    "amp": eff_a * float(oct_amp_ratio),
                    "pan": f_pan * float(oct_pan_ratio),
                    "detune_cents": detune_c,
                    "attack": min(0.055, d * 0.12),
                    "sustain": min(float(kw["sustain"]), d * 0.82) if orig_loop is False else max(0.0, d * 0.52),
                    "release": min(0.20, float(orig_rel)) if orig_rel is not None else 0.20,
                    "cutoff": 19500.0,
                    "velocity": "f",
                    "humanize_ms": min(10.0, float(orig_hum)) if orig_hum is not None else 10.0,
                }
                if orig_loop is False:
                    oct_kw["loop"] = False
                if orig_send is not None:
                    oct_kw["send"] = orig_send
                if had_slide:
                    oct_kw["target_note"] = min(94.0, m1 + 12.0)
                    oct_kw["slide_dur"] = sd
                _sample_instrument_human("kamancheh", min(94.0, m0 + 12.0), **oct_kw)
            finally:
                if ctx_rng is not None and rng_state is not None:
                    ctx_rng.setstate(rng_state)


def play_daf(amp=0.22, low=True, pan=PAN_ME_OUTER, **kwargs):
    """
    Middle Eastern Daf / Frame Drum: multisampled 'dum' (low=True) or 'tak' (low=False) stroke,
    reinforced by normalized close-mic one-shot `sample(..., normalize=True)` transient hits
    with dry close-mic send (`0.03`) so frame drum skin slaps and jingles cut through dense ensembles.
    """
    if isinstance(amp, str):
        note = amp
        amp_val = float(kwargs.pop("amp", 0.22))
    else:
        amp_val = float(amp)
        note = "G2" if low else "D4"
    dur = float(kwargs.pop("dur", 0.48))
    kwargs.setdefault("loop", False)
    kwargs.setdefault("velocity", "f")
    kwargs.setdefault("attack", 0.002)
    kwargs.setdefault("sustain", min(0.24, dur * 0.50))
    kwargs.setdefault("release", min(0.32, dur * 0.55))
    kwargs.setdefault("cutoff", 6800 if low else 7600)
    with _dry_send_override(0.03):
        _sample_instrument_human("daf", note, dur=dur, amp=amp_val * 0.96, pan=pan, **kwargs)
        if low:
            _sample_instrument_human(
                "daf",
                "C3",
                dur=dur * 0.78,
                amp=amp_val * 0.65,
                pan=pan,
                attack=0.001,
                sustain=min(0.16, dur * 0.40),
                release=min(0.22, dur * 0.45),
                cutoff=6400,
                loop=False,
            )
            dum_wav = os.path.join(SAMPLES_DIR, "daf", "dum.wav")
            if os.path.isfile(dum_wav):
                sample(dum_wav, amp=min(0.42, amp_val * 0.66), pan=pan, normalize=True, cutoff=5800, attack=0.001, sustain=0.08, release=0.14)
        else:
            _sample_instrument_human(
                "daf",
                "A4",
                dur=dur * 0.72,
                amp=amp_val * 0.68,
                pan=pan,
                attack=0.001,
                sustain=min(0.14, dur * 0.35),
                release=min(0.18, dur * 0.38),
                cutoff=7200,
                loop=False,
            )
            tak_wav = os.path.join(SAMPLES_DIR, "daf", "tak.wav")
            if os.path.isfile(tak_wav):
                sample(tak_wav, amp=min(0.46, amp_val * 0.70), pan=pan, normalize=True, cutoff=7200, attack=0.001, sustain=0.06, release=0.12)


# ============================================================================
# 5. EAST ASIAN ENSEMBLE RECIPES (SOUTHEAST VERTEX)
# ============================================================================

def play_sheng(notes, dur=3.0, amp=0.10, pan=PAN_EAST_OUTER, **kwargs):
    """36-Pipe Sheng (mouth organ): multisampled free-reed mouth organ for vertical chords and pure 5th stacks."""
    kwargs.setdefault("attack", min(0.35, dur * 0.25))
    kwargs.setdefault("sustain", max(0.0, dur * 0.58))
    kwargs.setdefault("release", max(0.40, dur * 0.35))
    kwargs.setdefault("cutoff", 2600)
    eff_amp = float(amp)
    if isinstance(notes, (list, tuple)) and len(notes) > 1:
        eff_amp = eff_amp / (len(notes) ** 0.65)
    _sample_instrument_human("sheng", notes, dur=dur, amp=eff_amp, pan=pan, **kwargs)


def play_guqin(note, dur=2.0, amp=0.24, pan=PAN_EAST_OUTER, **kwargs):
    """
    Chinese Guqin (7-string silk zither) — Hybrid Close-Mic + Grit:
    Multisampled deep plucked string with un-muffled silk-over-lacquer nail transient
    (`cutoff >= 5500 Hz`, default `5800 Hz`), tight initial pluck (`attack=0.014`),
    and subtle analog warmth (`distort=0.15, mix=0.20`).
    """
    eff_dur = float(dur)
    if isinstance(note, (int, float, str)) and not (isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
        if to_midi(note) >= 80.0:
            eff_dur = min(eff_dur, 1.80)
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", False))
    user_cutoff = kwargs.pop("cutoff", None)
    eff_cutoff = max(5500.0, float(user_cutoff)) if user_cutoff is not None else 5800.0
    kwargs["cutoff"] = eff_cutoff
    kwargs.setdefault("attack", 0.004)
    kwargs.setdefault("sustain", max(0.0, eff_dur * 0.60))
    kwargs.setdefault("release", max(0.55, eff_dur * 0.70))
    kwargs.setdefault("loop", False)
    with _warm_grit_fx(distort=0.16 if gritty else 0.15, mix=0.21 if gritty else 0.20):
        _sample_instrument_human("guqin", note, dur=eff_dur, amp=amp, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=min(eff_dur, 1.10),
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="pluck",
            attack_chiff=0.014,
            cutoff=eff_cutoff,
            noise_amt=0.14 if gritty else 0.11,
            noise_cutoff=5200,
            body_gain=0.19 if gritty else 0.15,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_depth=0.0,
        )


def play_natural_harmonic(f0_hz, node_n=3, dur=2.5, amp=0.18, pan=0.0, **kwargs):
    """
    Pure Natural String Harmonic (for Guqin, Oud, or Cello in Movement IV & V).
    Touches the string at fractional node `1/node_n` to sound `f0_hz * node_n`,
    backed by real acoustic string harmonic multisamples (`cello_harmonics`, `viola_harmonics`, `violin_harmonics`).
    """
    partial_n = kwargs.pop("partial_n", node_n)
    freq = harmonic_hz(f0_hz, partial_n)
    target_midi = hz_to_midi(freq)
    if target_midi < 66.0:
        folder = "cello_harmonics"
    elif target_midi < 78.0:
        folder = "viola_harmonics"
    else:
        folder = "violin_harmonics"
    kwargs.setdefault("attack", min(0.08, dur * 0.12))
    kwargs.setdefault("sustain", max(0.0, dur * 0.55))
    kwargs.setdefault("release", max(0.65, dur * 0.65))
    kwargs.setdefault("cutoff", 6200)
    _sample_instrument_human(folder, target_midi, dur=dur, amp=amp, pan=pan, **kwargs)


def play_shakuhachi(note, dur=2.0, amp=0.20, pan=PAN_EAST_OUTER, **kwargs):
    """
    Japanese Shakuhachi bamboo flute — Hybrid Close-Mic + Grit:
    Multisampled living breath (`ma`) layered with a tight mura-iki bamboo edge chiff
    (`attack=0.025`), un-muffled air cutoff (`5800 Hz`), and subtle analog warmth (`distort=0.15, mix=0.20`).
    """
    detune_c = kwargs.get("detune_cents", 0.0)
    target_n = kwargs.get("target_note", None)
    slide_v = kwargs.get("slide", None)
    slide_d = kwargs.get("slide_dur", None)
    gritty = bool(kwargs.get("gritty", False))
    kwargs.setdefault("attack", min(0.11, dur * 0.16))
    kwargs.setdefault("sustain", max(0.0, dur * 0.65))
    kwargs.setdefault("release", max(0.30, dur * 0.38))
    kwargs.setdefault("cutoff", 5800)
    with _warm_grit_fx(distort=0.16 if gritty else 0.15, mix=0.21 if gritty else 0.20):
        _sample_instrument_human("shakuhachi", note, dur=dur, amp=amp, pan=pan, **kwargs)
        _play_hybrid_grit_layer(
            note,
            dur=dur,
            amp=amp,
            pan=pan,
            detune_cents=detune_c,
            synth_type="formant",
            vowel="o",
            target_vowel="u",
            attack_chiff=0.025,
            cutoff=5800,
            noise_amt=0.18 if gritty else 0.14,
            noise_cutoff=5200,
            body_gain=0.21 if gritty else 0.17,
            target_note=target_n,
            slide=slide_v,
            slide_dur=slide_d,
            vibrato_rate=4.6,
            vibrato_depth=0.14,
        )


def play_taiko(amp=0.26, pan=PAN_EAST_OUTER, **kwargs):
    """
    Japanese Taiko drum: multisampled deep resonant sub-thump for the heartbeat pulse,
    reinforced by `"C3"` drumhead punch and `taiko_rim.wav` wooden bachi transient snap
    with dry close-mic send (`0.03`).
    NOTE: Keeps `sample_instrument(".../taiko", ...)` on the active bus so `fx("sidechain", trigger="taiko")`
    triggers accurately on every Taiko strike.
    """
    if isinstance(amp, str):
        note = amp
        amp_val = float(kwargs.pop("amp", 0.26))
    else:
        amp_val = float(amp)
        note = "C2"
    dur = float(kwargs.pop("dur", 1.1))
    kwargs.setdefault("loop", False)
    kwargs.setdefault("velocity", "f")
    kwargs.setdefault("attack", 0.002)
    kwargs.setdefault("sustain", min(0.28, dur * 0.35))
    kwargs.setdefault("release", min(0.45, dur * 0.50))
    kwargs.setdefault("cutoff", 6400)
    with _dry_send_override(0.03):
        _sample_instrument_human("taiko", note, dur=dur, amp=amp_val * 0.96, pan=pan, **kwargs)
        _sample_instrument_human(
            "taiko",
            "C3",
            dur=dur * 0.65,
            amp=amp_val * 0.72,
            pan=pan,
            attack=0.001,
            sustain=min(0.16, dur * 0.24),
            release=min(0.28, dur * 0.32),
            cutoff=5400,
            loop=False,
        )
        rim_wav = os.path.join(SAMPLES_DIR, "taiko", "taiko_rim.wav")
        if os.path.isfile(rim_wav):
            sample(rim_wav, amp=min(0.23, amp_val * 0.37), pan=pan, normalize=True, cutoff=4800, attack=0.001, sustain=0.04, release=0.10)


def play_bronze_bowl(note_or_hz, dur=4.0, amp=0.14, pan=PAN_EAST_OUTER, **kwargs):
    """
    Tuned Bronze Singing Bowl: backed by real acoustic `singing_bowls` multisamples with long shimmering sustain.
    """
    pitch = hz_to_midi(note_or_hz) if (isinstance(note_or_hz, (int, float)) and note_or_hz > 127) else note_or_hz
    kwargs.setdefault("attack", 0.04)
    kwargs.setdefault("sustain", max(0.0, dur * 0.45))
    kwargs.setdefault("release", max(1.2, dur * 0.75))
    _sample_instrument_human("singing_bowls", pitch, dur=dur, amp=amp, pan=pan, **kwargs)


# ============================================================================
# 6. WORDLESS VOCAL CONSORT, BREATH & KHOOMEI OVERTONE SINGERS (CENTER CLEARING)
# ============================================================================

def _resolve_choir_folder(vowel_str):
    """Map vowel character/string to the matching choir multisample folder."""
    v = str(vowel_str or "o").strip().lower()
    if v in ("a", "aa", "aah", "ah"):
        return "choir_aah"
    if v in ("o", "oo", "ooh", "oh", "u", "uu", "uh"):
        return "choir_ooh"
    if v in ("m", "mm", "mmm", "hum"):
        return "choir_mm"
    return "choir_vowels"


def play_vocal_consort(
    note,
    dur=3.0,
    vowel="o",
    target_vowel=None,
    vowel_dur=None,
    amp=0.12,
    pan=0.0,
    vibrato=True,
    **kwargs,
):
    """
    Wordless Vocal Consort backed by multisampled choir vowels (`choir_ooh`, `choir_aah`,
    `choir_mm`, `choir_vowels`) with optional diphthong crossfade when `target_vowel` is set.
    """
    folder_start = _resolve_choir_folder(vowel)
    folder_end = _resolve_choir_folder(target_vowel) if target_vowel is not None else None
    caller_has_attack = "attack" in kwargs

    if isinstance(note, (int, float, str)) and not (
        isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")
    ):
        note_midi = to_midi(note)
        if note_midi < 43.0:
            f0 = midi_to_hz(note_midi)
            play_hz(
                f0,
                synth="additive",
                partials=(1.0, 0.38, 0.14, 0.05),
                attack=kwargs.get("attack", min(1.2, dur * 0.28)),
                sustain=kwargs.get("sustain", max(0.0, dur * 0.68)),
                release=kwargs.get("release", max(1.2, dur * 0.45)),
                amp=amp * 0.55,
                pan=pan,
            )
            note = note_midi + 12.0
            amp = amp * 0.48
            kwargs.setdefault("attack", min(1.0, dur * 0.25))
            kwargs.setdefault("sustain", max(0.0, dur * 0.72))
            kwargs.setdefault("release", max(1.2, dur * 0.45))

    if folder_end is not None and folder_end != folder_start:
        v_dur = float(vowel_dur) if vowel_dur is not None else dur * 0.70
        kw1 = dict(kwargs)
        kw1.setdefault("attack", min(0.30, dur * 0.22))
        kw1.setdefault("sustain", max(0.0, dur * 0.55))
        kw1.setdefault("release", max(0.45, dur * 0.50))
        _sample_instrument_human(folder_start, note, dur=dur, amp=amp * 0.88, pan=pan, **kw1)

        kw2 = dict(kwargs)
        if not caller_has_attack:
            kw2["attack"] = min(max(0.25, v_dur * 0.65), dur * 0.55)
        kw2.setdefault("sustain", max(0.0, dur * 0.55))
        kw2.setdefault("release", max(0.45, dur * 0.42))
        _sample_instrument_human(folder_end, note, dur=dur, amp=amp * 0.88, pan=pan, **kw2)
    else:
        kwargs.setdefault("attack", min(0.30, dur * 0.22))
        kwargs.setdefault("sustain", max(0.0, dur * 0.62))
        kwargs.setdefault("release", max(0.42, dur * 0.40))
        _sample_instrument_human(folder_start, note, dur=dur, amp=amp, pan=pan, **kwargs)


def play_breath_sample(kind="in", dur=2.5, amp=0.18, pan=0.0, **kwargs):
    """
    Human Breath (`breath/` multisample folder or native filtered pink-noise air contour):
    open high-frequency air presence (`cutoff >= 4800 Hz`, default `5200 Hz`) for natural inhale/exhale phrasing.
    """
    note_kw = kwargs.pop("note", None)
    if note_kw is not None:
        note = note_kw
        is_exhale = False
    else:
        k_str = str(kind).strip().lower() if isinstance(kind, str) else ""
        if k_str in ("out", "exhale", "breath_out", "breath_out.wav") or kind is False:
            note = "D4"
            is_exhale = True
        elif k_str in ("in", "inhale", "breath_in", "breath_in.wav") or kind is True:
            note = "G4"
            is_exhale = False
        elif isinstance(kind, (int, float)) or (isinstance(kind, str) and len(k_str) <= 3):
            note = kind
            is_exhale = str(note).startswith("D")
        else:
            note = "G4"
            is_exhale = False

    user_cutoff = kwargs.pop("cutoff", None)
    eff_cutoff = max(4800.0, float(user_cutoff)) if user_cutoff is not None else 5200.0
    kwargs["cutoff"] = eff_cutoff
    kwargs.setdefault("attack", min(0.22, dur * 0.20))
    kwargs.setdefault("sustain", max(0.0, dur * 0.42))
    kwargs.setdefault("release", max(0.30, dur * 0.35))
    kwargs.setdefault("loop", False)
    _sample_instrument_human("breath", note, dur=dur, amp=amp, pan=pan, **kwargs)


def play_khoomei(
    f0_hz=C2_HZ,
    harmonic_n=11,
    dur=4.0,
    vowel="o",
    target_vowel="i",
    amp=0.14,
    pan=0.0,
    **kwargs,
):
    """
    Tuvan/Mongolian Khoomei Diphonic Overtone Singer:
    Sustains a deep acoustic vocal fundamental at `f0_hz` (backed by choir vowel multisamples)
    while focusing a whistling cavity partial at `f0_hz * harmonic_n`.
    """
    f0_midi = hz_to_midi(f0_hz)
    overtone_hz = harmonic_hz(f0_hz, harmonic_n)
    # 1. Fundamental throat drone backed by acoustic choir multisamples with diphthong crossfade
    kw_throat = dict(kwargs)
    play_vocal_consort(
        f0_midi,
        dur=dur,
        vowel=vowel,
        target_vowel=target_vowel,
        vowel_dur=dur * 0.8,
        amp=amp * 0.88,
        pan=pan,
        **kw_throat,
    )

    # 2. Focused whistling upper harmonic partial in the vocal tract
    kw_over = dict(kwargs)
    for k in ("vowel", "target_vowel", "vowel_dur", "body"):
        kw_over.pop(k, None)
    kw_over.setdefault("synth", "sine")
    kw_over.setdefault("attack", min(0.55, dur * 0.30))
    kw_over.setdefault("sustain", max(0.0, dur * 0.50))
    kw_over.setdefault("release", max(0.55, dur * 0.40))
    kw_over.setdefault("vibrato_rate", 4.2)
    kw_over.setdefault("vibrato_depth", 0.05)
    kw_over.setdefault("vibrato_delay", 0.35)
    kw_over.setdefault("amp", amp * 0.52)
    kw_over.setdefault("pan", pan)
    play_hz(overtone_hz, **kw_over)


# ============================================================================
# 7. THE RESONANT LOOM: SYMPATHETIC CANOPY & DSP ARCHETYPES
# ============================================================================

def play_sympathetic_canopy(note_or_midi, dur=5.0, amp=0.07, pan=0.0, detune_cents=0.0, **kwargs):
    """
    The Sympathetic Canopy (64 Motorized Overhead Strings Driven by Electromagnetic Actuators):
    Glows overhead with pure harmonic partials and slow, breathing phase shimmer.
    Combines modal string resonance with continuous electromagnetic actuator sustain.
    """
    att = kwargs.pop("attack", min(1.6, dur * 0.32))
    sus = kwargs.pop("sustain", max(0.0, dur * 0.65))
    rel = kwargs.pop("release", max(1.8, dur * 0.50))

    kw = dict(kwargs)
    kw.setdefault("synth", "additive")
    kw.setdefault("partials", (1.0, 0.52, 0.26, 0.16, 0.10, 0.05))
    kw.setdefault("inharmonicity", 0.0008)
    kw.setdefault("vibrato_rate", 3.6)
    kw.setdefault("vibrato_depth", 0.03)
    kw.setdefault("vibrato_delay", 0.3)
    play(
        note_or_midi,
        attack=att,
        sustain=sus,
        release=rel,
        detune_cents=detune_cents,
        amp=amp * 1.05,
        pan=pan,
        **kw,
    )


def play_glass_stripped(note, dur=2.0, amp=0.14, strip_level=0.8, pan=0.0, **kwargs):
    """
    Spectral Stripping DSP (Movement II):
    Progressively erases warm 3rd-7th harmonics (`strip_level` 0.0 -> 1.0), turning warm wooden string
    resonance into cold, isolated sinusoidal glass. Stays synthetic by design.
    """
    warmth = max(0.0, 1.0 - float(strip_level))
    partials = (
        1.0,
        0.35 * warmth,
        0.25 * (warmth ** 2),
        0.18 * (warmth ** 2),
        0.12 * (warmth ** 3),
        0.08 * (warmth ** 3),
        0.04 * (warmth ** 3),
        0.06,  # cold glassy high partial
    )
    kwargs.setdefault("synth", "additive")
    kwargs.setdefault("partials", partials)
    kwargs.setdefault("inharmonicity", 0.0006 * float(strip_level))
    kwargs.setdefault("attack", min(0.25, dur * 0.25))
    kwargs.setdefault("sustain", max(0.0, dur * 0.60))
    kwargs.setdefault("release", max(0.3, dur * 0.35))
    kwargs.setdefault("amp", amp)
    kwargs.setdefault("pan", pan)
    play(note, **kwargs)


# ============================================================================
# 8. "THE ELEVENTH SONG" — CORE THEME, TUNING VARIANTS & CHORALE HARMONISATIONS
# ============================================================================
#
# Structure: 8 bars in 4/4 (32.0 beats total), two 4-bar phrases (Antecedent + Consequent).
# Ambitus: Major 9th on C (C4 = 1/1 = 261.626 Hz up to D5 = 9/4 = 588.659 Hz).
# Emotional Climax (Bar 6, beat 20.0): The 11th Harmonic (11/8 ≈ F+4, 359.733 Hz, 551.3c)
# held luminously for 3.0 beats before resolving to G4 (3/2, 702.0c) and descending to C4 (1/1).
#
# Full specification table:
#   (bar, beat, num, den, dur_beats, note_12tet_f, note_12tet_fsharp, rast_degree_or_11th, dynamic_weight)

THEME_ELEVENTH_SPEC = [
    # --- PHRASE 1: ANTECEDENT (Bars 1-4 | Beats 0.0-16.0) ---
    # Bar 1 (4.0 beats): Noble opening ascent from C4 through D4 to E4
    (1,  0.0,  1,  1, 1.5, "C4",  "C4",  0,    0.82),
    (1,  1.5,  9,  8, 0.5, "D4",  "D4",  1,    0.85),
    (1,  2.0,  5,  4, 2.0, "E4",  "E4",  2,    0.90),
    # Bar 2 (4.0 beats): Open fifth arch around G4 and A4
    (2,  4.0,  3,  2, 1.5, "G4",  "G4",  4,    0.94),
    (2,  5.5,  5,  3, 0.5, "A4",  "A4",  5,    0.98),
    (2,  6.0,  3,  2, 2.0, "G4",  "G4",  4,    0.92),
    # Bar 3 (4.0 beats): Lyrical arch reaching the octave C5 and stepping down
    (3,  8.0,  5,  3, 1.5, "A4",  "A4",  5,    1.00),
    (3,  9.5,  2,  1, 0.5, "C5",  "C5",  7,    1.06),
    (3, 10.0, 15,  8, 1.0, "B4",  "B4",  6,    1.00),
    (3, 11.0,  5,  3, 1.0, "A4",  "A4",  5,    0.95),
    # Bar 4 (4.0 beats): Half-cadence repose on G4 (3/2), then E4 pickup
    (4, 12.0,  3,  2, 3.0, "G4",  "G4",  4,    0.88),
    (4, 15.0,  5,  4, 1.0, "E4",  "E4",  2,    0.84),

    # --- PHRASE 2: CONSEQUENT (Bars 5-8 | Beats 16.0-32.0) ---
    # Bar 5 (4.0 beats): Soaring consequent arch touching the upper 9th (D5 = 9/4)
    (5, 16.0,  3,  2, 1.0, "G4",  "G4",  4,    0.96),
    (5, 17.0,  2,  1, 1.5, "C5",  "C5",  7,    1.08),
    (5, 18.5,  9,  4, 0.5, "D5",  "D5",  8,    1.14),
    (5, 19.0,  5,  3, 1.0, "A4",  "A4",  5,    1.08),
    # Bar 6 (4.0 beats): THE CLIMAX — The 11th Harmonic (11/8, 551.3c) resolving to G4 (3/2)
    (6, 20.0, 11,  8, 3.0, "F4",  "F#4", "11", 1.25),
    (6, 23.0,  3,  2, 1.0, "G4",  "G4",  4,    1.06),
    # Bar 7 (4.0 beats): Warm stepwise descent toward the tonic
    (7, 24.0,  5,  4, 1.5, "E4",  "E4",  2,    0.96),
    (7, 25.5,  9,  8, 0.5, "D4",  "D4",  1,    0.90),
    (7, 26.0,  5,  4, 1.0, "E4",  "E4",  2,    0.88),
    (7, 27.0,  9,  8, 1.0, "D4",  "D4",  1,    0.84),
    # Bar 8 (4.0 beats): Final luminous tonic resolution on C4 (1/1)
    (8, 28.0,  1,  1, 4.0, "C4",  "C4",  0,    0.80),
]

# Core Just Intonation tuple list: (num, den, dur_beats) over C4_HZ (261.626 Hz)
THEME_ELEVENTH = [
    (num, den, dur)
    for (_, _, num, den, dur, _, _, _, _) in THEME_ELEVENTH_SPEC
]

# Precomputed Tuning Variants as (pitch_or_midi, dur_beats) lists:
# 1. Just Intonation on C4 (C4_HZ = 261.626 Hz; Bar 6 peak = 11/8 = 359.733 Hz, MIDI 65.513)
THEME_ELEVENTH_JI = [
    (ratio_to_midi(C4_HZ, num, den), dur)
    for (num, den, dur) in THEME_ELEVENTH
]

# 2a. 12-TET on C4 with F4 peak (500c, -51.3c from 11/8)
THEME_ELEVENTH_12TET = [
    (note_f, dur)
    for (_, _, _, _, dur, note_f, _, _, _) in THEME_ELEVENTH_SPEC
]

# 2b. 12-TET on C4 with F#4 peak (600c tritone, +48.7c from 11/8)
THEME_ELEVENTH_12TET_FSHARP = [
    (note_fs, dur)
    for (_, _, _, _, dur, _, note_fs, _, _) in THEME_ELEVENTH_SPEC
]

# 3. Maqam Rast on D4 (D4_HZ = 293.665 Hz; neutral 3rd = 355c, neutral 7th = 1050c,
#    Bar 6 climax = 11th harmonic of D = ELEVENTH_HARMONIC_D_HZ = 403.788 Hz resolving to A4)
THEME_ELEVENTH_RAST = [
    (
        float(hz_to_midi(ELEVENTH_HARMONIC_D_HZ))
        if rast_deg == "11"
        else maqam_rast_midi(D4_HZ, int(rast_deg)),
        dur,
    )
    for (_, _, _, _, dur, _, _, rast_deg, _) in THEME_ELEVENTH_SPEC
]

THEME_ELEVENTH_VERSIONS = {
    "ji": THEME_ELEVENTH_JI,
    "12tet": THEME_ELEVENTH_12TET,
    "12tet_f": THEME_ELEVENTH_12TET,
    "12tet_fsharp": THEME_ELEVENTH_12TET_FSHARP,
    "rast": THEME_ELEVENTH_RAST,
}


# ============================================================================
# 4-PART & 6-PART CHORALE HARMONISATIONS OF "THE ELEVENTH SONG" (8 BARS = 32 BEATS)
# ============================================================================

# 12-TET Bach/Mahler Chorale Harmonisation for Movement II (Glass Towers):
# Format: (soprano, alto, tenor, bass, dur_beats)
# On the Bar 6 climax (beat 20.0), Soprano reaches for F#4 while Tenor holds F3 against
# the C2/C4 pedal — dramatizing the 12-TET grid splitting the 11th harmonic in two.
THEME_CHORALE_12TET = [
    # Bar 1 (4.0 beats)
    ("C4",  "G3",  "E3",  "C3",  1.5),
    ("D4",  "G3",  "B2",  "G2",  0.5),
    ("E4",  "C4",  "G3",  "A2",  2.0),
    # Bar 2 (4.0 beats)
    ("G4",  "D4",  "B3",  "G2",  1.5),
    ("A4",  "C4",  "F3",  "F2",  0.5),
    ("G4",  "C4",  "G3",  "E3",  2.0),
    # Bar 3 (4.0 beats)
    ("A4",  "F4",  "C4",  "F2",  1.5),
    ("C5",  "G4",  "C4",  "E3",  0.5),
    ("B4",  "G4",  "D4",  "G2",  1.0),
    ("A4",  "E4",  "C4",  "A2",  1.0),
    # Bar 4 (4.0 beats)
    ("G4",  "D4",  "B3",  "G2",  3.0),
    ("E4",  "C4",  "G3",  "C3",  1.0),
    # Bar 5 (4.0 beats)
    ("G4",  "E4",  "C4",  "E3",  1.0),
    ("C5",  "E4",  "A3",  "A2",  1.5),
    ("D5",  "G4",  "B3",  "G2",  0.5),
    ("A4",  "E4",  "C4",  "F2",  1.0),
    # Bar 6 (4.0 beats): Climax — F#4 against F3 & C2/C4 tritone/split-4th tension, resolving to G
    ("F#4", "C4",  "F3",  "C2",  3.0),
    ("G4",  "D4",  "B3",  "G2",  1.0),
    # Bar 7 (4.0 beats)
    ("E4",  "C4",  "G3",  "A2",  1.5),
    ("D4",  "A3",  "F3",  "F2",  0.5),
    ("E4",  "C4",  "G3",  "G2",  1.0),
    ("D4",  "B3",  "G3",  "G2",  1.0),
    # Bar 8 (4.0 beats)
    ("C4",  "G3",  "E3",  "C2",  4.0),
]

# 6-Part Western Ensemble Chorale (Vn I, Vn II, Vla, Vc, Horn, Bass Trombone, dur_beats)
# Matches mvt2_glass_towers CHORALE_PHRASES tuple layout directly.
THEME_CHORALE_12TET_6PART = [
    # Bar 1
    ("C4",  "G3",  "E3",  "C3",  "G3",  "C2",  1.5),
    ("D4",  "G3",  "B2",  "G2",  "G3",  "G2",  0.5),
    ("E4",  "C4",  "G3",  "A2",  "C4",  "A2",  2.0),
    # Bar 2
    ("G4",  "D4",  "B3",  "G2",  "D4",  "G2",  1.5),
    ("A4",  "C4",  "F3",  "F2",  "C4",  "F2",  0.5),
    ("G4",  "C4",  "G3",  "E3",  "C4",  "E2",  2.0),
    # Bar 3
    ("A4",  "F4",  "C4",  "F2",  "C4",  "F2",  1.5),
    ("C5",  "G4",  "C4",  "E3",  "G4",  "E2",  0.5),
    ("B4",  "G4",  "D4",  "G2",  "D4",  "G2",  1.0),
    ("A4",  "E4",  "C4",  "A2",  "E4",  "A2",  1.0),
    # Bar 4
    ("G4",  "D4",  "B3",  "G2",  "D4",  "G2",  3.0),
    ("E4",  "C4",  "G3",  "C3",  "G3",  "C2",  1.0),
    # Bar 5
    ("G4",  "E4",  "C4",  "E3",  "C4",  "E2",  1.0),
    ("C5",  "E4",  "A3",  "A2",  "E4",  "A2",  1.5),
    ("D5",  "G4",  "B3",  "G2",  "G4",  "G2",  0.5),
    ("A4",  "E4",  "C4",  "F2",  "C4",  "F2",  1.0),
    # Bar 6: Soprano F#4 vs Horn F4 & Tenor F3 over C2 pedal
    ("F#4", "C4",  "F3",  "C2",  "F4",  "C2",  3.0),
    ("G4",  "D4",  "B3",  "G2",  "D4",  "G2",  1.0),
    # Bar 7
    ("E4",  "C4",  "G3",  "A2",  "C4",  "A2",  1.5),
    ("D4",  "A3",  "F3",  "F2",  "A3",  "F2",  0.5),
    ("E4",  "C4",  "G3",  "G2",  "C4",  "G2",  1.0),
    ("D4",  "B3",  "G3",  "G2",  "G3",  "G2",  1.0),
    # Bar 8
    ("C4",  "G3",  "E3",  "C2",  "G3",  "C2",  4.0),
]

# 4-Part Just Intonation Chorale Harmonisation over C4_HZ for Movement V (Symbiosis):
# Stored as ((sop_num, sop_den), (alt_num, alt_den), (ten_num, ten_den), (bas_num, bas_den), dur_beats)
# relative to C4_HZ (261.626 Hz). On Bar 6 (beat 20.0), locks into pure partials 2 : 6 : 9 : 11 of C1!
THEME_CHORALE_JI_RATIOS = [
    # Bar 1 (4.0 beats)
    ((1, 1),   (3, 4),   (5, 8),   (1, 2),   1.5),
    ((9, 8),   (3, 4),   (15, 32), (3, 8),   0.5),
    ((5, 4),   (1, 1),   (3, 4),   (5, 12),  2.0),
    # Bar 2 (4.0 beats)
    ((3, 2),   (9, 8),   (15, 16), (3, 8),   1.5),
    ((5, 3),   (1, 1),   (2, 3),   (1, 3),   0.5),
    ((3, 2),   (1, 1),   (3, 4),   (5, 8),   2.0),
    # Bar 3 (4.0 beats)
    ((5, 3),   (4, 3),   (1, 1),   (1, 3),   1.5),
    ((2, 1),   (3, 2),   (1, 1),   (5, 8),   0.5),
    ((15, 8),  (3, 2),   (9, 8),   (3, 8),   1.0),
    ((5, 3),   (5, 4),   (1, 1),   (5, 12),  1.0),
    # Bar 4 (4.0 beats)
    ((3, 2),   (9, 8),   (15, 16), (3, 8),   3.0),
    ((5, 4),   (1, 1),   (3, 4),   (1, 2),   1.0),
    # Bar 5 (4.0 beats)
    ((3, 2),   (5, 4),   (1, 1),   (5, 8),   1.0),
    ((2, 1),   (5, 4),   (5, 6),   (5, 12),  1.5),
    ((9, 4),   (3, 2),   (15, 16), (3, 8),   0.5),
    ((5, 3),   (5, 4),   (1, 1),   (1, 3),   1.0),
    # Bar 6 (4.0 beats): THE 11TH HARMONIC LOCK (partials 11 : 9 : 6 : 2 of C1!)
    ((11, 8),  (9, 8),   (3, 4),   (1, 4),   3.0),
    ((3, 2),   (9, 8),   (15, 16), (3, 8),   1.0),
    # Bar 7 (4.0 beats)
    ((5, 4),   (1, 1),   (3, 4),   (5, 12),  1.5),
    ((9, 8),   (5, 6),   (2, 3),   (1, 3),   0.5),
    ((5, 4),   (1, 1),   (3, 4),   (3, 8),   1.0),
    ((9, 8),   (15, 16), (3, 4),   (3, 8),   1.0),
    # Bar 8 (4.0 beats): Pure 1 : 5/8 : 3/4 : 1/1 C triad
    ((1, 1),   (3, 4),   (5, 8),   (1, 4),   4.0),
]

# Precomputed fractional MIDI tuples (soprano_midi, alto_midi, tenor_midi, bass_midi, dur_beats)
THEME_CHORALE_JI = [
    (
        ratio_to_midi(C4_HZ, s[0], s[1]),
        ratio_to_midi(C4_HZ, a[0], a[1]),
        ratio_to_midi(C4_HZ, t[0], t[1]),
        ratio_to_midi(C4_HZ, b[0], b[1]),
        dur,
    )
    for (s, a, t, b, dur) in THEME_CHORALE_JI_RATIOS
]


def get_theme_notes(version="ji", transpose=0.0, sharp_peak=False):
    """
    Return [(midi_pitch, dur_beats), ...] for `THEME_ELEVENTH` in the requested tuning `version`
    ("ji", "12tet", "12tet_f", "12tet_fsharp", or "rast"), shifted by `transpose` semitones.
    """
    key = str(version).lower()
    if key == "12tet" and sharp_peak:
        key = "12tet_fsharp"
    raw = THEME_ELEVENTH_VERSIONS.get(key, THEME_ELEVENTH_JI)
    return [(to_midi(pitch) + float(transpose), float(dur)) for (pitch, dur) in raw]


def play_theme(
    instrument_fn,
    version="ji",
    start_bar=0,
    transpose=0.0,
    dur_scale=1.0,
    amp=0.20,
    pan=0.0,
    sharp_peak=False,
    phrase=None,
    start_note=0,
    end_note=None,
    **kwargs,
):
    """
    Play "The Eleventh Song" (`THEME_ELEVENTH`) on `instrument_fn` with natural phrase-level
    dynamic arch (crescendo into the Bar 6 11th-harmonic climax, gentle decrescendo to Bar 8).

    Args:
        instrument_fn: Palette instrument function, e.g. `play_vocal_consort`, `play_ney`, `play_violin`.
        version: `"ji"` (default), `"12tet"`, `"12tet_f"`, `"12tet_fsharp"`, or `"rast"`.
        start_bar: If > 0, calls `sleep(bars(start_bar))` before starting.
        transpose: Semitone transposition offset (float).
        dur_scale: Multiplier for note durations and inter-onset sleeps (default 1.0).
        amp: Base amplitude (scaled by per-note phrase arch weights 0.80..1.25).
        pan: Stereo pan position (-1.0 to +1.0).
        sharp_peak: If True with `version="12tet"`, uses `"F#4"` instead of `"F4"` for the peak note.
        phrase: Optional `1` (Antecedent, Bars 1-4) or `2` (Consequent, Bars 5-8).
        start_note: Optional start note index slice.
        end_note: Optional end note index slice.
    """
    if start_bar and start_bar > 0:
        sleep(bars(start_bar))

    notes = get_theme_notes(version=version, transpose=transpose, sharp_peak=sharp_peak)
    weights = [w for (_, _, _, _, _, _, _, _, w) in THEME_ELEVENTH_SPEC]
    items = list(zip(notes, weights))

    if phrase == 1:
        items = items[:12]
    elif phrase == 2:
        items = items[12:]
    else:
        items = items[start_note:end_note]

    for (midi_pitch, dur_beats), weight in items:
        scaled_dur = float(dur_beats) * float(dur_scale)
        instrument_fn(
            midi_pitch,
            dur=scaled_dur,
            amp=float(amp) * float(weight),
            pan=pan,
            **kwargs,
        )
        sleep(scaled_dur)


def play_theme_chorale(
    voices_fns=None,
    version="12tet",
    start_bar=0,
    transpose=0.0,
    dur_scale=1.0,
    amp=0.16,
    pans=None,
    phrase=None,
    **kwargs,
):
    """
    Play the 4-part (or 6-part) chorale harmonisation of "The Eleventh Song".

    Args:
        voices_fns: Tuple/list of 4 (SATB) or 6 (Vn1, Vn2, Vla, Vc, Hn, Tbn) instrument functions.
                    Defaults to `(play_violin, play_violin, play_viola, play_cello)`.
        version: `"12tet"` (default, uses `THEME_CHORALE_12TET`) or `"ji"` (uses `THEME_CHORALE_JI`).
        start_bar: If > 0, calls `sleep(bars(start_bar))` before starting.
        transpose: Semitone transposition offset (float).
        dur_scale: Multiplier for chord durations and sleeps (default 1.0).
        amp: Base per-voice amplitude (shaped by phrase arch).
        pans: Optional tuple of pan positions per voice.
        phrase: Optional `1` (Bars 1-4) or `2` (Bars 5-8).
    """
    if start_bar and start_bar > 0:
        sleep(bars(start_bar))

    if voices_fns is None:
        voices_fns = (play_violin, play_violin, play_viola, play_cello)

    n_voices = len(voices_fns)
    if pans is None:
        if n_voices == 6:
            pans = (-0.24, -0.10, 0.10, 0.24, -0.15, 0.18)
        else:
            pans = (-0.22, -0.07, 0.08, 0.22)

    key = str(version).lower()
    if key == "ji":
        chords = THEME_CHORALE_JI
    elif n_voices == 6:
        chords = THEME_CHORALE_12TET_6PART
    else:
        chords = THEME_CHORALE_12TET

    weights = [w for (_, _, _, _, _, _, _, _, w) in THEME_ELEVENTH_SPEC]
    items = list(zip(chords, weights))

    if phrase == 1:
        items = items[:12]
    elif phrase == 2:
        items = items[12:]

    voice_amp_scales = (1.12, 0.90, 0.88, 1.02, 0.82, 0.85)

    for chord_tuple, weight in items:
        dur_beats = chord_tuple[-1]
        pitches = chord_tuple[:-1]
        scaled_dur = float(dur_beats) * float(dur_scale)
        for idx, fn in enumerate(voices_fns):
            if idx >= len(pitches) or pitches[idx] is None:
                continue
            midi_p = to_midi(pitches[idx]) + float(transpose)
            v_amp = float(amp) * float(weight) * voice_amp_scales[idx % len(voice_amp_scales)]
            fn(
                midi_p,
                dur=scaled_dur,
                amp=v_amp,
                pan=pans[idx % len(pans)],
                **kwargs,
            )
        sleep(scaled_dur)



# ============================================================================
# 9. MOVEMENT-SPECIFIC THEMATIC MOTIFS (MVTS I, II, III & OMEN CELL)
# ============================================================================

# --- MOVEMENT I: "THE FRACTURE RIFF" (7/8, 2+2+3 | D Phrygian Dominant / Maqam Hijaz-Rast) ---
# Scale on D: D (0c), Eb (100c / 90c), F# (386c / 400c), G (498c), A (702c), Bb+ (850c neutral 6th), C (1018c)
# Stored as `(midi_pitch, dur_beats, accent_weight)` in a 2-bar 7/8 cycle (7.0 quarter-note beats total;
# each 7/8 bar = 3.5 quarter-note beats subdivided 1.0 + 1.0 + 1.5 = [2+2+3 eighth notes]).
THEME_FRACTURE_7_8_SPEC = [
    # Bar 1 of 7/8 (3.5 beats = 1.0 + 1.0 + 1.5): Aggressive low D3-Eb3-F#3-G3 Hijaz thrust
    (cents_to_midi("D3",    0.0), 0.50, 1.18),  # Beat 0.0 (Group 1: 2 eighths)
    (cents_to_midi("Eb3", -10.0), 0.50, 0.92),
    (cents_to_midi("F#3", -14.0), 0.50, 1.12),  # Beat 1.0 (Group 2: 2 eighths)
    (cents_to_midi("G3",   -2.0), 0.50, 0.96),
    (cents_to_midi("A3",   +2.0), 0.50, 1.22),  # Beat 2.0 (Group 3: 3 eighths)
    (cents_to_midi("Bb3", +50.0), 0.50, 1.04),  # Bb↑ (+50c neutral 6th inflection)
    (cents_to_midi("A3",   +2.0), 0.50, 0.94),
    # Bar 2 of 7/8 (3.5 beats = 1.0 + 1.0 + 1.5): Syncopated C4 peak & jagged descent to D3
    (cents_to_midi("C4",  +18.0), 0.50, 1.24),  # Beat 3.5 (Group 1: 2 eighths)
    (cents_to_midi("Bb3", +50.0), 0.50, 0.96),
    (cents_to_midi("A3",   +2.0), 0.50, 1.14),  # Beat 4.5 (Group 2: 2 eighths)
    (cents_to_midi("G3",   -2.0), 0.50, 0.95),
    (cents_to_midi("F#3", -14.0), 0.50, 1.18),  # Beat 5.5 (Group 3: 3 eighths = 0.5 + 1.0)
    (cents_to_midi("Eb3", -10.0), 0.25, 1.02),
    (cents_to_midi("D3",    0.0), 0.75, 1.20),
]

# Precomputed `(midi_pitch, dur_beats)` list for `THEME_FRACTURE_7_8`
THEME_FRACTURE_7_8 = [(pitch, dur) for (pitch, dur, _) in THEME_FRACTURE_7_8_SPEC]


# --- MOVEMENT II: "GLASS ARPEGGIO ENGINE" (F# Minor / C Tritone Shadow) ---
# Progression: `F#m – Dmaj7 – Bm9 – C#7/G` (16th-note = 0.25 beat interlocking Glass/Reich engine,
# 4 bars of 4/4 = 16.0 beats, 64 sixteenth notes total).
THEME_GLASS_ARPEGGIO_CHORDS = [
    # Bar 1: F#m(add9) with C5 tritone shadow on the 4th beat
    ("F#3", "C#4", "F#4", "A4",  "C#5", "A4",  "F#4", "C#4",
     "F#3", "C#4", "F#4", "A4",  "C5",  "A4",  "F#4", "C#4"),
    # Bar 2: Dmaj7(#11) — luminous D3-A3-C#4-F#4-G#4 glass prism
    ("D3",  "A3",  "C#4", "F#4", "A4",  "F#4", "C#4", "A3",
     "D3",  "A3",  "C#4", "F#4", "G#4", "F#4", "C#4", "A3"),
    # Bar 3: Bm9 — aching B2-F#3-A3-C#4-D4 crystalline suspension
    ("B2",  "F#3", "A3",  "D4",  "F#4", "D4",  "A3",  "F#3",
     "B2",  "F#3", "A3",  "C#4", "F#4", "C#4", "A3",  "F#3"),
    # Bar 4: C#7/G (Tritone bass G2 against C#4-F4-G#4-B4)
    ("G2",  "C#3", "F3",  "B3",  "C#4", "F4",  "B3",  "F3",
     "G2",  "C#3", "G#3", "B3",  "F4",  "C#4", "B3",  "G#3"),
]

# Precomputed `(midi_pitch, dur_beats)` list (64 x 0.25-beat 16th notes = 16.0 beats)
THEME_GLASS_ARPEGGIO = [
    (to_midi(n), 0.25)
    for bar_notes in THEME_GLASS_ARPEGGIO_CHORDS
    for n in bar_notes
]


# --- MOVEMENT III: "MAQAM SABA / BAYATI LAMENT" ---
# Scale on D4 (293.665 Hz):
#   D4 (0c), E-half-flat (+135c = Eb4 + 35c), F4 (-14c), Gb4 (-10c, diminished 4th core of Saba),
#   A4 (+2c), Bb4 (-12c), C4 (-4c).
# Stored as `(midi_pitch, dur_beats, dynamic_weight, target_midi_or_none)` across 4 bars (16.0 beats).
THEME_SABA_LAMENT_SPEC = [
    # Bar 1 (4.0 beats): Weeping Saba entry hovering on the neutral 2nd (E-half-flat) and F4(-14c)
    (cents_to_midi("D4",   0.0), 1.5, 0.90, None),
    (cents_to_midi("Eb4", +35.0), 1.0, 1.02, cents_to_midi("F4", -14.0)),
    (cents_to_midi("F4",  -14.0), 1.5, 1.10, None),
    # Bar 2 (4.0 beats): The aching Saba diminished-fourth cry on Gb4(-10c) collapsing to Eb4(+35c)
    (cents_to_midi("Gb4", -10.0), 2.0, 1.24, cents_to_midi("F4", -14.0)),
    (cents_to_midi("F4",  -14.0), 1.0, 1.06, None),
    (cents_to_midi("Eb4", +35.0), 1.0, 0.96, cents_to_midi("D4", 0.0)),
    # Bar 3 (4.0 beats): Desperate reach to A4(+2c) and Bb4(-12c) before falling through Gb4(-10c)
    (cents_to_midi("A4",   +2.0), 1.0, 1.18, cents_to_midi("Bb4", -12.0)),
    (cents_to_midi("Gb4", -10.0), 1.5, 1.22, None),
    (cents_to_midi("F4",  -14.0), 0.75, 1.04, None),
    (cents_to_midi("Eb4", +35.0), 0.75, 0.98, None),
    # Bar 4 (4.0 beats): Sub-tonic C4(-4c) sigh and hollow resolution on D4
    (cents_to_midi("D4",    0.0), 1.5, 0.94, cents_to_midi("C4", -4.0)),
    (cents_to_midi("Eb4", +35.0), 0.5, 0.88, None),
    (cents_to_midi("D4",    0.0), 2.0, 0.84, None),
]

# Precomputed `(midi_pitch, dur_beats)` list for `THEME_SABA_LAMENT`
THEME_SABA_LAMENT = [(pitch, dur) for (pitch, dur, _, _) in THEME_SABA_LAMENT_SPEC]


# --- 3-NOTE 11TH-HARMONIC OMEN CELL (Foreshadowing Motif for Movements I-III) ---
# Only 3 notes: The 11th Harmonic (11/8 ≈ F+4, 551.3c) -> Perfect 5th (3/2 = G4) -> Root (1/1 = C4)
THEME_ELEVENTH_CELL_3NOTE = [
    (ratio_to_midi(C4_HZ, 11, 8), 2.0),
    (ratio_to_midi(C4_HZ,  3, 2), 1.0),
    (ratio_to_midi(C4_HZ,  1, 1), 3.0),
]


def play_fracture_7_8(instrument_fn, transpose=0.0, dur_scale=1.0, amp=0.22, pan=0.0, **kwargs):
    """Play one 2-bar (7.0-beat) cycle of Movement I's `THEME_FRACTURE_7_8` riff."""
    for pitch, dur, weight in THEME_FRACTURE_7_8_SPEC:
        d = float(dur) * float(dur_scale)
        instrument_fn(float(pitch) + float(transpose), dur=d, amp=float(amp) * float(weight), pan=pan, **kwargs)
        sleep(d)


def play_glass_arpeggio(instrument_fn, bars_count=4, transpose=0.0, dur_scale=1.0, amp=0.16, pan=0.0, **kwargs):
    """Play `bars_count` bars of Movement II's `THEME_GLASS_ARPEGGIO` 16th-note pattern."""
    n_notes = max(1, int(bars_count * 16))
    seq = THEME_GLASS_ARPEGGIO[:n_notes]
    for idx, (pitch, dur) in enumerate(seq):
        d = float(dur) * float(dur_scale)
        accent = 1.15 if (idx % 4 == 0) else (0.96 if (idx % 2 == 0) else 0.84)
        instrument_fn(float(pitch) + float(transpose), dur=d * 1.15, amp=float(amp) * accent, pan=pan, **kwargs)
        sleep(d)


def play_saba_lament(instrument_fn, transpose=0.0, dur_scale=1.0, amp=0.20, pan=PAN_ME_OUTER, **kwargs):
    """Play Movement III's microtonal `THEME_SABA_LAMENT` with authentic weeping pitch slides."""
    for pitch, dur, weight, target_m in THEME_SABA_LAMENT_SPEC:
        d = float(dur) * float(dur_scale)
        kw = dict(kwargs)
        if target_m is not None:
            kw.setdefault("target_note", float(target_m) + float(transpose))
            kw.setdefault("slide_dur", d * 0.68)
        instrument_fn(float(pitch) + float(transpose), dur=d, amp=float(amp) * float(weight), pan=pan, **kw)
        sleep(d)


def play_eleventh_omen_cell(instrument_fn, transpose=0.0, dur_scale=1.0, amp=0.16, pan=0.0, **kwargs):
    """Play the 3-note 11th-Harmonic Omen Cell (`11/8 -> 3/2 -> 1/1`)."""
    weights = (1.18, 1.00, 0.88)
    for (pitch, dur), w in zip(THEME_ELEVENTH_CELL_3NOTE, weights):
        d = float(dur) * float(dur_scale)
        instrument_fn(float(pitch) + float(transpose), dur=d, amp=float(amp) * w, pan=pan, **kwargs)
        sleep(d)
