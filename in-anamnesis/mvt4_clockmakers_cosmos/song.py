"""IN ANAMNESIS — Movement IV: Clockmaker's Cosmos (90 bars, 4/4, sounded in E).
Venetian antiphonal organ, dual pianos, clockwork percussion, and 5 Olympus soloists/choir."""

from __future__ import annotations

import math
import os
import re
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_SUITE_ROOT = next((p for p in _HERE.parents if (p / "palette.py").is_file()), _HERE.parent)
sys.path.insert(0, str(_SUITE_ROOT))
import palette as _palette  # noqa: E402
from palette import *  # noqa: E402,F401,F403
from palette import (  # noqa: E402
    CHOIR_VOICES, SAMPLES_ROOT, _beats_to_seconds_span, _calibrated_olympus_amp,
    _clamp, _get_file_rms_peak, _get_olympus_index, _is_pitch_curve,
    _lookup_bank_note_entry, _normalize_olympus_vowel, _olympus_bank_dir,
    _pin_note_to_region, _select_olympus_bank, get_current_clock, get_sample,
    get_sample_instrument,
)

WAV_PATH, _ = movement_output_paths(__file__)
TOTAL_BEATS = 360.0  # 90 bars in 4/4
set_transposition_schedule(+2.0)  # Sound in E (+2.0 st from notated D)

# --- 1. Harmonic Series Tables (F_D, F_G, F_A, F_BB) ---
D_P5, D_P7, D_P10, D_P11, D_P13, D_P14, D_P15 = partial_midis(F_D, 5, 7, 10, 11, 13, 14, 15)
G_P5, G_P7, G_P10, G_P11 = partial_midis(F_G, 5, 7, 10, 11)
A_P5, A_P7, A_P10, A_P11 = partial_midis(F_A, 5, 7, 10, 11)
BB_P9, BB_P12, BB_P14, _BB_P11 = partial_midis(F_BB, 9, 12, 14, 11)
BB_P22 = _BB_P11 + 12.0


# --- 2. Pitch-Slide, FX & Multi-Voice Scheduler Helpers ---

def _to_midi(pitch: str | int | float) -> float:
    return float(note_to_midi(pitch)) if isinstance(pitch, str) else float(pitch)


def slide_and_return_curve(
    start_pitch: str | float, harmonic_pitch: str | float, end_pitch: str | float,
    hold_start: float, glide_out: float, hold_harm: float, glide_back: float,
    total_beats: float, steps: int = 10,
) -> list[tuple[float, float]]:
    m0, m1, m2 = _to_midi(start_pitch), _to_midi(harmonic_pitch), _to_midi(end_pitch)
    h0, g1, h1, g2 = max(0.0, float(hold_start)), max(0.05, float(glide_out)), max(0.05, float(hold_harm)), max(0.05, float(glide_back))
    tot, n_st = max(h0 + g1 + h1 + g2, float(total_beats)), max(2, int(steps))
    pts: list[tuple[float, float]] = [(0.0, round(m0, 5))]
    if h0 > 1e-4:
        pts.append((round(h0, 4), round(m0, 5)))
    for k in range(1, n_st + 1):
        u = k / n_st
        pts.append((round(h0 + g1 * u, 4), round(m0 + (m1 - m0) * 0.5 * (1.0 - math.cos(math.pi * u)), 5)))
    t_after = h0 + g1 + h1
    pts.append((round(t_after, 4), round(m1, 5)))
    for k in range(1, n_st + 1):
        u = k / n_st
        pts.append((round(t_after + g2 * u, 4), round(m1 + (m2 - m1) * 0.5 * (1.0 - math.cos(math.pi * u)), 5)))
    if tot > t_after + g2 + 1e-4:
        pts.append((round(tot, 4), round(m2, 5)))
    return pts


def one_way_slide(
    start_pitch: str | float, end_pitch: str | float,
    hold_start: float = 0.6, glide_dur: float = 1.8, total_beats: float = 4.0, steps: int = 10,
) -> list[tuple[float, float]]:
    return glide_curve(_to_midi(start_pitch), _to_midi(end_pitch), hold_start, glide_dur, total_beats, steps=steps)


def _split_wide_curve(note: object, dur: float, max_span: float = 1.85) -> list[tuple[object, float]]:
    """Split pitch curves exceeding `max_span` semitones into local sample-pinned sub-curves."""
    dur_f = float(dur)
    if not _is_pitch_curve(note):
        return [(note, dur_f)]
    pts = [(float(t), float(p)) for t, p in note]
    p_all = [p for _, p in pts]
    if max(p_all) - min(p_all) <= max_span or dur_f < 1.2:
        return [(pts, dur_f)]

    def _eval_at(t_q: float) -> float:
        if t_q <= pts[0][0]:
            return pts[0][1]
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if t_q <= t1:
                return v0 + (v1 - v0) * ((t_q - t0) / (t1 - t0) if t1 > t0 else 1.0)
        return pts[-1][1]

    n_grid = max(8, int(round(dur_f / 0.20)))
    grid = [(round(dur_f * k / n_grid, 4), round(_eval_at(dur_f * k / n_grid), 5)) for k in range(n_grid + 1)]
    segments: list[tuple[object, float]] = []
    seg_s = 0
    cur_min = cur_max = grid[0][1]
    for i in range(1, len(grid)):
        t_i, p_i = grid[i]
        t_0 = grid[seg_s][0]
        n_min, n_max = min(cur_min, p_i), max(cur_max, p_i)
        if (n_max - n_min > max_span) and (t_i - t_0 >= 0.60) and (dur_f - t_i >= 0.60):
            segments.append(([(round(t - t_0, 4), p) for t, p in grid[seg_s : i + 1]], round(t_i - t_0, 4)))
            seg_s, cur_min, cur_max = i, p_i, p_i
        else:
            cur_min, cur_max = n_min, n_max
    t_0 = grid[seg_s][0]
    rem = round(dur_f - t_0, 4)
    if rem > 1e-4:
        segments.append(([(round(t - t_0, 4), p) for t, p in grid[seg_s:]], rem))
    return segments if segments else [(pts, dur_f)]


def play_organ_poly(
    start_beat: float, voices: Sequence[tuple[str, float, float, Sequence[tuple]]], send: float = 0.32,
) -> None:
    events: list[tuple[float, int, object, float, str, float, float, dict]] = []
    for v_idx, (v_stop, v_amp, v_pan, line) in enumerate(voices):
        t_cur, v_stag = float(start_beat), 0.010 + v_idx * 0.018
        for item in line:
            note, dur = item[0], float(item[1])
            opts = item[2] if len(item) > 2 and isinstance(item[2], dict) else {}
            if note is not None and not (isinstance(note, str) and note.strip().lower() in ("rest", "r", "none")):
                subs = _split_wide_curve(note, dur, max_span=1.80)
                n_sub = len(subs)
                for s_idx, (s_note, s_dur) in enumerate(subs):
                    s_opts = dict(opts)
                    if n_sub > 1:
                        if s_idx > 0:
                            s_opts.setdefault("attack", 0.14)
                        if s_idx < n_sub - 1:
                            s_opts.setdefault("release", 0.24)
                    events.append((round(t_cur + v_stag, 4), v_idx, s_note, s_dur, v_stop, float(v_amp), float(v_pan), s_opts))
                    t_cur += s_dur
            else:
                t_cur += dur

    events.sort(key=lambda e: (e[0], e[1]))
    for onset, v_idx, note, dur, v_stop, v_amp, v_pan, opts in events:
        goto(onset)
        is_c = _is_pitch_curve(note)
        eff_dur = dur if is_c else max(0.18, dur * float(opts.get("legato", 0.94)))
        det = float(opts.get("detune_cents", (-0.30, +0.25, -0.15, +0.30)[v_idx % 4]))
        amp_arg = opts.get("amp", v_amp)
        if is_c and isinstance(amp_arg, (int, float)) and not opts.get("no_bloom"):
            c_pts = [(float(t), float(p)) for t, p in note]
            p_end = c_pts[-1][1]
            if abs(p_end - round(p_end)) > 0.05 and abs(p_end - c_pts[0][1]) > 0.05:
                t_lock = next((t for t, p in c_pts if abs(p - p_end) < 0.01), c_pts[-1][0])
                a0 = float(amp_arg)
                amp_arg = [
                    (0.0, a0), (round(max(0.1, t_lock - 0.6), 4), a0),
                    (round(t_lock + 0.4, 4), round(a0 * 1.17, 5)),
                    (round(max(t_lock + 0.5, dur), 4), round(a0 * 1.10, 5)),
                ]
        play_organ(
            note, amp=amp_arg, dur=eff_dur, stop=opts.get("stop", v_stop), pan=opts.get("pan", v_pan),
            attack=opts.get("attack"), release=opts.get("release"), detune_cents=det,
            cutoff=opts.get("cutoff"), send=opts.get("send", send), advance=False,
        )


def _san_marco_chapel_bus(
    name: str = "chapel", send: float = 0.32, room: float = 0.84,
    damp: float = 0.48, trim: float = 0.85, amp: float | Sequence[tuple[float, float]] = 1.0,
):
    return bus(
        name, amp=amp, send=send,
        fx=[
            fx("hpf", cutoff="150hz", slope=24),
            fx("eq", low_shelf=0.4, low_freq=180.0, mid_gain=1.6, mid_freq=1550.0, mid_q=0.75, high_shelf=-3.6, high_freq=4200.0),
            fx("reverb", room=room, damp=damp, mix=1.0),
            fx("level", amp=round(trim, 4)),
        ],
    )


@contextmanager
def _distant_piano_fx():
    with piano_tone_fx():
        with fx("lpf", cutoff=5200.0, slope=24):
            with fx("eq", low_shelf=-0.4, low_freq=155.0, mid_gain=0.6, mid_freq=1650.0, mid_q=0.75, high_shelf=-4.6, high_freq=3800.0):
                with fx("level", amp=0.91):
                    yield


@contextmanager
def _wooden_horologium_perc_fx():
    with fx("body", profile="cello", mix=0.22):
        with fx("lpf", cutoff=3600.0, slope=24):
            with fx("eq", low_shelf=0.6, low_freq=190.0, mid_gain=0.9, mid_freq=1050.0, mid_q=0.85, high_shelf=-5.8, high_freq=3700.0):
                yield


CONTINUO_SWELL_ARC = [
    (0.0, 0.65), (24.0, 0.72), (32.0, 0.76), (56.0, 0.85),
    (64.0, 0.84), (96.0, 0.81), (118.0, 0.89), (132.0, 0.93),
    (136.0, 0.72), (158.0, 0.70), (160.0, 0.62), (174.0, 0.64),
    (176.0, 0.72), (184.0, 0.91), (191.0, 0.93), (192.0, 0.66),
    (216.0, 0.76), (224.0, 0.91), (254.0, 0.99), (256.0, 1.00),
    (327.0, 1.00), (328.0, 0.66), (335.0, 0.68), (336.0, 0.90),
    (341.0, 0.72), (344.0, 0.76), (352.0, 0.96), (360.0, 0.97),
]

CHAPEL_SWELL_ARC = [
    (0.0, 0.60), (28.0, 0.70), (32.0, 0.68), (60.0, 0.82),
    (64.0, 0.78), (96.0, 0.74), (120.0, 0.86), (136.0, 0.66),
    (160.0, 0.58), (176.0, 0.70), (184.0, 0.94), (192.0, 0.64),
    (220.0, 0.74), (224.0, 0.92), (256.0, 0.98), (280.0, 1.02),
    (304.0, 1.05), (316.0, 1.04), (327.0, 0.86), (328.0, 0.62),
    (336.0, 0.92), (341.0, 0.70), (344.0, 0.78), (352.0, 1.00),
    (360.0, 1.02),
]

VOCAL_CHAMBER_ARC = [
    (0.0, 0.84), (52.0, 0.92), (64.0, 0.91), (120.0, 0.95),
    (158.0, 0.80), (174.0, 0.82), (176.0, 0.88), (184.0, 0.98),
    (224.0, 0.99), (256.0, 1.00), (327.5, 1.00), (328.0, 0.80),
    (335.5, 0.82), (336.0, 0.96), (341.0, 0.82), (344.0, 0.86),
    (352.0, 1.02), (360.0, 1.02),
]


@contextmanager
def _bronze_horologium_fx():
    with fx("hpf", cutoff="180hz", slope=12):
        with fx("lpf", cutoff=3900.0, slope=24):
            with fx("eq", low_shelf=-0.8, low_freq=220.0, mid_gain=1.5, mid_freq=1650.0, mid_q=0.75, high_shelf=-4.5, high_freq=4100.0):
                yield


@contextmanager
def _san_marco_vocal_fx():
    with fx("eq", low_shelf=0.2, low_freq=185.0, mid_gain=1.7, mid_freq=1750.0, mid_q=0.72, high_shelf=-2.2, high_freq=4600.0):
        with fx("eq", mid_gain=-3.2, mid_freq=5600.0, mid_q=0.90):
            with arc_level(VOCAL_CHAMBER_ARC):
                yield


APOTHEOSIS_ARC = [
    (256.0, 0.85), (278.0, 0.89), (280.0, 0.93), (303.0, 0.96),
    (305.0, 1.02), (312.0, 1.02), (320.0, 0.97), (328.0, 0.91),
]


@contextmanager
def arc_level(points: Sequence[tuple[float, float]]):
    b0 = beat()
    env: list[tuple[float, float]] = []
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 <= b0 < t1 and not env:
            env.append((0.0, round(v0 + (v1 - v0) * ((b0 - t0) / (t1 - t0)), 4)))
    if not env:
        env.append((0.0, points[0][1] if b0 < points[0][0] else points[-1][1]))
    env += [(round(t - b0, 4), v) for t, v in points if t > b0]
    with fx("level", amp=env):
        yield


def play_piano_poly(
    start_beat: float, piano_id: int, voices: Sequence[tuple[float, Sequence[tuple]]],
    una_corda: bool = False, pedal_factor: float = 0.85, cantabile: bool = True,
    secco: bool = False, send: float = 0.31,
) -> None:
    events: list[tuple[float, int, object, float, float, dict]] = []
    base_off = 0.028 if int(piano_id) == 1 else 0.052
    for v_idx, (v_amp, line) in enumerate(voices):
        t_cur, v_stag = float(start_beat), base_off + v_idx * 0.016
        for item in line:
            note, dur = item[0], float(item[1])
            opts = item[2] if len(item) > 2 and isinstance(item[2], dict) else {}
            if note is not None and not (isinstance(note, str) and note.strip().lower() in ("rest", "r", "none")):
                for s_note, s_dur in _split_wide_curve(note, dur, max_span=1.60):
                    events.append((round(t_cur + v_stag, 4), v_idx, s_note, s_dur, float(v_amp), dict(opts)))
                    t_cur += s_dur
            else:
                t_cur += dur

    events.sort(key=lambda e: (e[0], e[1]))
    p_folder = sample_folder("piano_una_corda" if una_corda else "piano") or sample_folder("piano")
    for onset, v_idx, note, dur, v_amp, opts in events:
        goto(onset)
        use_secco = opts.get("secco", secco)
        ped = opts.get("pedal", 0.0 if use_secco else max(0.0, dur * pedal_factor))
        det_c, note_emit = float(opts.get("detune_cents", 0.0)), note
        if _is_pitch_curve(note) and p_folder is not None:
            tr_st = current_transpose_semitones()
            shifted = [(float(t), round(float(p) + tr_st, 5)) for t, p in note]
            pinned, det_c = _pin_note_to_region(p_folder, shifted, det_c, velocity="mf")
            note_emit = [(float(t), round(float(p) - tr_st, 5)) for t, p in pinned]
        play_piano(
            note_emit, amp=float(opts.get("amp", v_amp)) * 0.90, dur=dur, piano_id=piano_id,
            pedal=ped, accent=opts.get("accent", 1.04 if v_idx == 0 else 0.95),
            una_corda=opts.get("una_corda", una_corda), cantabile=opts.get("cantabile", cantabile and v_idx == 0),
            secco=use_secco, pan_offset=opts.get("pan_offset", 0.025 * (1 if v_idx == 0 else -1)),
            detune_cents=det_c, send=opts.get("send", send),
        )


_VOICE_ONSET_OFFSET = {
    "soprano_1": 0.004, "soprano_2": 0.024, "alto": 0.044,
    "tenor": 0.064, "bass_1": 0.084, "basso_profondo": 0.098,
}


def sing_seq(
    voice_name: str, start_beat: float, items: Sequence[tuple],
    default_amp: float = 0.112, default_ensemble: str = "solo",
    default_soloist: str | None = None, default_blend_ratio: float = 0.58,
) -> None:
    goto(round(float(start_beat) + _VOICE_ONSET_OFFSET.get(voice_name, 0.0), 4))
    with _san_marco_vocal_fx():
        for idx, item in enumerate(items):
            note, dur = item[0], float(item[1])
            vowel = item[2] if len(item) > 2 else "a"
            opts = item[3] if len(item) > 3 and isinstance(item[3], dict) else {}
            if note is None or (isinstance(note, str) and note.strip().lower() in ("rest", "r", "none")):
                sing_voice(None, dur, voice=voice_name, advance=True)
                continue
            subs = _split_wide_curve(note, dur, max_span=1.80)
            n_sub = len(subs)
            for s_idx, (s_note, s_dur) in enumerate(subs):
                is_c = _is_pitch_curve(s_note)
                conn = opts.get("connect", False if idx == 0 else None) if s_idx == 0 else True
                straight_opt = True if is_c else bool(opts.get("straight_tone", False))
                vib_opt: object = False if is_c else opts.get("vibrato", False if straight_opt else True)
                sing_voice(
                    s_note, s_dur, voice=voice_name, vowel=vowel,
                    target_vowel=opts.get("target_vowel") if s_idx == n_sub - 1 else None,
                    amp=opts.get("amp", default_amp), legato=opts.get("legato", 0.95),
                    detune_cents=opts.get("detune_cents", 0.0), straight_tone=straight_opt,
                    vibrato=vib_opt, attack=opts.get("attack") if s_idx == 0 else 0.10,
                    release=opts.get("release") if s_idx == n_sub - 1 else 0.22,
                    send=opts.get("send"), connect=conn, tie=(s_idx > 0 or opts.get("tie", False)),
                    ensemble=opts.get("ensemble", default_ensemble),
                    word=opts.get("word") if s_idx == 0 else None,
                    staccato=opts.get("staccato", False) if s_idx == 0 else False,
                    release_syl=opts.get("release_syl") if s_idx == n_sub - 1 else False,
                    release_amp=opts.get("release_amp", 0.20),
                    start_s=opts.get("start_s") if s_idx == 0 else None,
                    soloist=opts.get("soloist", default_soloist),
                    blend_ratio=opts.get("blend_ratio", default_blend_ratio), advance=True,
                )


_SOLO_WAV_F0_TRACK_CACHE: dict[tuple[str, int, int], tuple[np.ndarray, np.ndarray]] = {}


def _get_wav_loop_f0_semi(
    filepath: str, root_midi: float, t_lo_s: float, t_hi_s: float,
) -> tuple[np.ndarray, np.ndarray]:
    key = (filepath, int(round(t_lo_s * 100)), int(round(t_hi_s * 100)))
    if key in _SOLO_WAV_F0_TRACK_CACHE:
        return _SOLO_WAV_F0_TRACK_CACHE[key]
    buf = get_sample(filepath)
    sr = buf.sample_rate
    win, hop = int(0.042 * sr), int(0.008 * sr)
    i0, i1 = max(0, int(max(0.0, t_lo_s - 0.05) * sr)), min(len(buf.left), int((t_hi_s + 0.08) * sr) + win)
    x = 0.5 * (np.asarray(buf.left[i0:i1], dtype=np.float64) + np.asarray(buf.right[i0:i1], dtype=np.float64))
    f0_nom = 440.0 * (2.0 ** ((root_midi - 69.0) / 12.0))
    min_lag, max_lag = max(4, int(sr / (f0_nom * 1.12))), min(win - 2, int(sr / (f0_nom * 0.88)))
    from numpy.lib.stride_tricks import sliding_window_view

    frames = sliding_window_view(x, win)[::hop]
    frames_zm = frames - np.mean(frames, axis=-1, keepdims=True)
    rms = np.sqrt(np.mean(frames_zm * frames_zm, axis=-1))
    n_fft = 1 << (2 * win - 1).bit_length()
    spec = np.fft.rfft(frames_zm * np.hanning(win), n=n_fft, axis=-1)
    ac = np.fft.irfft(spec * np.conj(spec), n=n_fft, axis=-1)[:, :win]
    pk = np.argmax(ac[:, min_lag : max_lag + 1], axis=-1) + min_lag
    idx_ar, pk_safe = np.arange(len(pk)), np.clip(pk, 1, win - 2)
    y0, y1, y2 = ac[idx_ar, pk_safe - 1], ac[idx_ar, pk_safe], ac[idx_ar, pk_safe + 1]
    denom = y0 - 2.0 * y1 + y2
    lag = pk_safe + np.clip(np.where(np.abs(denom) > 1e-12, 0.5 * (y0 - y2) / denom, 0.0), -0.5, 0.5)
    valid = rms >= 0.003
    times = (i0 + idx_ar * hop + 0.5 * win)[valid] / sr
    devs = 12.0 * np.log2((sr / lag[valid]) / f0_nom)
    if len(devs) >= 7:
        med = np.median(sliding_window_view(np.pad(devs, 1, mode="edge"), 3), axis=-1)
        devs = np.convolve(np.pad(med, 2, mode="edge"), np.array([0.12, 0.23, 0.30, 0.23, 0.12], dtype=np.float64), mode="valid")
    _SOLO_WAV_F0_TRACK_CACHE[key] = (times, devs)
    return times, devs


def _make_tenor1_light_item(
    note_name: str, dur: float, vowel: str, onset_beat: float, *,
    damp: float = 0.84, amp: float = 0.112, release: float | None = None,
    release_syl: str | None = None, release_amp: float = 0.20,
    connect: bool = True, seed_idx: int = 0,
) -> tuple:
    if not olympus_available():
        opts: dict = {"amp": amp, "soloist": "tenor_1", "vibrato": 0.14, "connect": connect}
        if release is not None:
            opts["release"] = release
        if release_syl is not None:
            opts["release_syl"], opts["release_amp"] = release_syl, release_amp
        return (note_name, dur, vowel, opts)
    damp = min(0.45, float(damp) * 0.5)
    clk = get_current_clock()
    m_target = float(note_to_midi(note_name))
    tr_st = current_transpose_semitones(onset_beat)
    m_target_tr = m_target + tr_st
    bk = _get_olympus_index()["banks"][f"solo_tenor_1_sus_{_normalize_olympus_vowel(vowel)}"]
    inst_map = get_sample_instrument(_olympus_bank_dir(bk))
    t0_sec = clk.beat_to_seconds(onset_beat) if clk is not None else onset_beat * 0.82
    env_beats = dur * 1.05 + (release if release is not None else 0.30)
    tot_sec = (clk.beat_to_seconds(onset_beat + env_beats) - t0_sec) if clk is not None else env_beats * 0.82
    n_steps = max(8, int(math.ceil(tot_sec / 0.012)))

    def _solve(reg_sel) -> tuple[float, float, float, list[tuple[float, float]]]:
        r_m = float(reg_sel.root_midi)
        ent = _lookup_bank_note_entry(bk, r_m)
        c_c = float(ent["cal_cents"]) if ent else 0.0
        ls, le = float(ent["loop_start_s"]), float(ent["loop_end_s"])
        needed_s = tot_sec * (2.0 ** ((m_target_tr - r_m) / 12.0)) + 0.22
        slack = max(0.0, (le - 0.12) - (ls + 0.12) - needed_s)
        frac = ((seed_idx * 37 + int(r_m) * 13) % 100) / 100.0
        ent_s = round(ls + 0.12 + min(0.65, slack * 0.6) * frac, 4)
        t_arr, d_arr = _get_wav_loop_f0_semi(reg_sel.filepath, r_m, ls, le)
        w_mask = (t_arr >= ent_s) & (t_arr <= ent_s + needed_s)
        loc_mean = float(np.mean(d_arr[w_mask])) if np.any(w_mask) else (-c_c / 100.0)
        det_fix = round(-loc_mean * 100.0 - c_c, 3)
        s_pos, base_semi, step_s = ent_s, (m_target_tr - r_m) + ((c_c + det_fix) / 100.0), tot_sec / n_steps
        curve_pts: list[tuple[float, float]] = []
        for k in range(n_steps + 1):
            t_play = tot_sec * (k / n_steps)
            b_loc = max(0.0, clk.seconds_to_beat(t0_sec + t_play) - onset_beat) if clk is not None else (env_beats * k / n_steps)
            corr = _clamp(-damp * (float(np.interp(s_pos, t_arr, d_arr)) - loc_mean), -0.80, 0.80)
            curve_pts.append((round(b_loc, 4), round(m_target + corr, 5)))
            if k < n_steps:
                s_pos += step_s * (2.0 ** ((base_semi + corr) / 12.0))
        return r_m, ent_s, det_fix, curve_pts

    reg0, _ = inst_map.select(m_target_tr + 0.02)
    root_m, entry_s, det_fix_cents, pts = _solve(reg0)
    reg_chk, _ = inst_map.select(0.5 * (min(p for _, p in pts) + max(p for _, p in pts)) + tr_st)
    if float(reg_chk.root_midi) != root_m:
        _, entry_s, det_fix_cents, pts = _solve(reg_chk)

    opts: dict = {"amp": amp, "soloist": "tenor_1", "start_s": entry_s, "detune_cents": det_fix_cents, "connect": connect}
    if release is not None:
        opts["release"] = release
    if release_syl is not None:
        opts["release_syl"], opts["release_amp"] = release_syl, release_amp
    return (pts, dur, vowel, opts)


# --- 2B. Olympus Choral Ending Engine (True Legato, Mic A+B, RR, Amen) ---

_OLYMPUS_SAMPLES_DIR = Path(SAMPLES_ROOT) / "Olympus Symphonic Choir - Samples" / "Samples"
_OLYMPUS_LEGATO_DIR = _OLYMPUS_SAMPLES_DIR / "legato"
_MIC_B_CACHE: dict[str, str | None] = {}
_F0_CACHE: dict[tuple[str, float, float, float], float] = {}
_WIN_RMS_CACHE: dict[tuple[str, float, float], tuple[float, float]] = {}
_LEGATO_SLUR_CACHE: dict[tuple[str, str, str, int, int], dict | None] = {}
_RR_POOL_CACHE: dict[tuple[str, str, str], list[dict[int, str]]] = {}
_SOLO_AMEN_CACHE: dict[tuple[str, int], dict | None] = {}
_VOICE_RR_SEED = {"soprano_1": 0, "soprano_2": 1, "alto": 2, "tenor": 0, "bass_1": 1, "basso_profondo": 1}


def _resolve_mic_b_path(mic_a_fp: str) -> str | None:
    real_a = os.path.realpath(mic_a_fp)
    if real_a in _MIC_B_CACHE:
        return _MIC_B_CACHE[real_a]
    pa, found = Path(real_a), None
    for i in range(len(pa.parts) - 2, -1, -1):
        if pa.parts[i].lower() == "a":
            parent, sub_rel = Path(*pa.parts[:i]), Path(*pa.parts[i + 1 :])
            stem_base = sub_rel.stem[:-2] if sub_rel.stem.lower().endswith("_a") else sub_rel.stem
            for b_dir_name in ("b", "B"):
                b_dir = parent / b_dir_name
                if not b_dir.is_dir():
                    continue
                for suf in ("_b.wav", "_B.wav"):
                    cand = b_dir / sub_rel.parent / (stem_base + suf)
                    if cand.is_file():
                        found = str(cand)
                        break
                if found:
                    break
            break
    _MIC_B_CACHE[real_a] = found
    return found


def _window_rms_peak(fp: str, t0_s: float = 0.0, t1_s: float = 999.0) -> tuple[float, float]:
    real_fp = os.path.realpath(fp)
    key = (real_fp, round(float(t0_s), 3), round(float(t1_s), 3))
    if key not in _WIN_RMS_CACHE:
        buf = get_sample(real_fp)
        sr = buf.sample_rate
        left, right = np.asarray(buf.left, dtype=np.float32), np.asarray(buf.right, dtype=np.float32)
        i0 = max(0, min(len(left) - 1, int(float(t0_s) * sr)))
        i1 = max(i0 + 1, min(len(left), int(float(t1_s) * sr)))
        rms = float(np.sqrt(0.5 * (np.mean(left[i0:i1] ** 2) + np.mean(right[i0:i1] ** 2))))
        pk = float(max(np.max(np.abs(left[i0:i1])), np.max(np.abs(right[i0:i1]))))
        _WIN_RMS_CACHE[key] = (max(0.003, rms), max(0.012, pk))
    return _WIN_RMS_CACHE[key]


def _harm_peak_midi(chunk: np.ndarray, hann: np.ndarray, n_fft: int, bins_h: list[np.ndarray], m_grid: np.ndarray) -> float:
    mag = np.abs(np.fft.rfft(chunk * hann, n=n_fft))
    sc = np.zeros(len(m_grid), dtype=np.float64)
    for h_i, b_idx in enumerate(bins_h, 1):
        sc += mag[b_idx] / (h_i ** 0.55)
    return float(m_grid[int(np.argmax(sc))])


def _measure_wav_f0(fp: str, expected_midi: float, t0_s: float, t1_s: float, search_st: float = 1.4) -> float:
    real_fp = os.path.realpath(fp)
    key = (real_fp, round(float(expected_midi), 2), round(float(t0_s), 3), round(float(t1_s), 3))
    if key in _F0_CACHE:
        return _F0_CACHE[key]
    buf = get_sample(real_fp)
    sr = buf.sample_rate
    mono = 0.5 * (np.asarray(buf.left, dtype=np.float32) + np.asarray(buf.right, dtype=np.float32))
    i0, i1 = max(0, int(float(t0_s) * sr)), min(len(mono), int(float(t1_s) * sr))
    if i1 - i0 < 2048:
        i0 = max(0, int(0.15 * len(mono)))
        i1 = min(len(mono), max(i0 + 2048, int(0.80 * len(mono))))
    seg = mono[i0:i1]
    if len(seg) < 2048:
        _F0_CACHE[key] = float(expected_midi)
        return float(expected_midi)
    win_len, n_fft = min(len(seg), 8192), 65536
    hop = max(1024, (len(seg) - win_len) // 6) if len(seg) > win_len else len(seg)
    hann, df = np.hanning(win_len).astype(np.float32), sr / float(n_fft)
    m_grid = np.linspace(expected_midi - search_st, expected_midi + search_st, int(round(search_st * 2.0 * 100.0)) + 1)
    f_grid = 440.0 * (2.0 ** ((m_grid - 69.0) / 12.0))
    bins_h = [np.clip(np.rint((f_grid * h) / df).astype(np.int64), 0, n_fft // 2) for h in range(1, (5 if expected_midi < 72.0 else 4) + 1)]
    ests, weights, pos = [], [], 0
    while pos + win_len <= len(seg) and len(ests) < 10:
        chunk = seg[pos : pos + win_len]
        rms_c = float(np.sqrt(np.mean(chunk * chunk)))
        if rms_c > 1e-4:
            ests.append(_harm_peak_midi(chunk, hann, n_fft, bins_h, m_grid))
            weights.append(rms_c)
        if hop <= 0:
            break
        pos += hop
    if not ests:
        res = float(expected_midi)
    else:
        arr, w = np.array(ests, dtype=np.float64), np.array(weights, dtype=np.float64)
        keep = np.abs(arr - float(np.median(arr))) <= 0.60
        if np.any(keep):
            arr, w = arr[keep], w[keep]
        res = float(np.sum(arr * w) / np.sum(w))
    _F0_CACHE[key] = res
    return res


def _locate_olympus_legato_slur(section: str, vowel: str, vel: str, from_midi: float, to_midi: float) -> dict | None:
    if not olympus_available():
        return None
    m_from_i, m_to_i = int(round(float(from_midi))), int(round(float(to_midi)))
    interval = m_to_i - m_from_i
    if section != "men" or interval == 0 or abs(interval) > 12 or not _OLYMPUS_LEGATO_DIR.is_dir():
        return None
    v_norm = _normalize_olympus_vowel(vowel)
    cache_key = (section, v_norm, vel, m_from_i, m_to_i)
    if cache_key in _LEGATO_SLUR_CACHE:
        return _LEGATO_SLUR_CACHE[cache_key]
    k, ascending = abs(interval), interval > 0
    ideal_root = float(from_midi) if ascending else float(to_midi)
    chosen_dir = next((_OLYMPUS_LEGATO_DIR / vc / "f" / "A" for vc in ([v_norm] if v_norm in ("ah", "oh", "oo", "mm") else ["ah"]) if (_OLYMPUS_LEGATO_DIR / vc / "f" / "A").is_dir()), None)
    best_p, best_exp_root, best_dist = None, 41, 999.0
    if chosen_dir is not None:
        for p in sorted(chosen_dir.glob("mc_leg_*_a.wav")):
            exp_root = 41 + 2 * (int(p.stem.split("_")[4]) - 1)
            if get_sample(str(p)).duration >= 2.25 * k + 1.0 and abs(exp_root - ideal_root) < best_dist:
                best_dist, best_p, best_exp_root = abs(exp_root - ideal_root), p, exp_root
    if best_p is None or best_dist > 3.1:
        _LEGATO_SLUR_CACHE[cache_key] = None
        return None
    wav_a, exp_root = str(best_p), best_exp_root
    center_est = 2.42 * (k - 1) + 1.65
    buf = get_sample(wav_a)
    sr, dur_s = buf.sample_rate, buf.duration
    mono = 0.5 * (np.asarray(buf.left, dtype=np.float32) + np.asarray(buf.right, dtype=np.float32))
    actual_root = _measure_wav_f0(wav_a, float(exp_root), 0.35, 0.95, search_st=1.2)
    i0, i1, win, hop, n_fft = max(0, int(max(0.05, center_est - 1.45) * sr)), min(len(mono), int((center_est + 1.55) * sr)), int(0.064 * sr), int(0.020 * sr), 16384
    df, hann = sr / float(n_fft), np.hanning(win).astype(np.float32)
    m_grid = np.linspace(actual_root - 0.8, actual_root + k + 0.8, int((k + 1.6) * 25) + 1)
    f_grid = 440.0 * (2.0 ** ((m_grid - 69.0) / 12.0))
    bins_h = [np.clip(np.rint((f_grid * h) / df).astype(np.int64), 0, n_fft // 2) for h in range(1, (5 if exp_root < 72 else 4) + 1)]
    times = [(pos + 0.5 * win) / sr for pos in range(i0, i1 - win, hop)]
    p_track = [_harm_peak_midi(mono[pos : pos + win], hann, n_fft, bins_h, m_grid) for pos in range(i0, i1 - win, hop)]
    if not times:
        _LEGATO_SLUR_CACHE[cache_key] = None
        return None
    p_arr = np.array(p_track, dtype=np.float64)
    p_smooth = np.convolve(np.pad(p_arr, 5, mode="edge"), (ker := np.hanning(11)) / np.sum(ker), mode="valid") if len(p_arr) >= 11 else p_arr
    mid_thresh, runs, cur_s = actual_root + 0.48 * k, [], None
    for idx_f, val in enumerate(p_smooth):
        if val >= mid_thresh:
            cur_s = idx_f if cur_s is None else cur_s
        elif cur_s is not None:
            runs.append((cur_s, idx_f - 1))
            cur_s = None
    if cur_s is not None:
        runs.append((cur_s, len(p_smooth) - 1))
    if not runs:
        _LEGATO_SLUR_CACHE[cache_key] = None
        return None
    up_s, up_e = max(runs, key=lambda r: r[1] - r[0])
    t_tr, exp_to = (times[up_s], actual_root + k) if ascending else (times[min(len(times) - 1, up_e + 1)], actual_root)
    s_slur, f_slur = max(0.02, t_tr - 0.20), min(dur_s - 0.03, t_tr + 0.46)
    meas_to = _measure_wav_f0(wav_a, exp_to, min(dur_s - 0.25, t_tr + 0.14), min(dur_s - 0.04, t_tr + 0.48), search_st=0.9) if f_slur - s_slur >= 0.36 else -999.0
    if f_slur - s_slur < 0.36 or abs(float(to_midi) - meas_to) > 3.2:
        _LEGATO_SLUR_CACHE[cache_key] = None
        return None
    rms_a, pk_a = _window_rms_peak(wav_a, s_slur, f_slur)
    wav_b = _resolve_mic_b_path(wav_a)
    rms_b, _ = _window_rms_peak(wav_b, s_slur, f_slur) if wav_b else (rms_a, pk_a)
    info = {
        "fp_a": wav_a, "fp_b": wav_b, "root_to": round(meas_to, 4),
        "pre_s": round(t_tr - s_slur, 4), "post_s": round(f_slur - t_tr, 4),
        "s_slur": round(s_slur, 4), "f_slur": round(f_slur, 4), "rms_a": rms_a, "pk_a": pk_a, "rms_b": rms_b,
    }
    _LEGATO_SLUR_CACHE[cache_key] = info
    return info


def _get_vowel_attack_rr_pool(section: str, token: str, vel: str) -> list[dict[int, str]]:
    if not olympus_available():
        return []
    key = (section, token, vel)
    if key in _RR_POOL_CACHE:
        return _RR_POOL_CACHE[key]
    prefix, search_dirs, base = ("mc_" if section == "men" else "vc_"), [], _OLYMPUS_SAMPLES_DIR / "attacks" / token
    for vt in (vel, "f" if vel == "p" else "p"):
        for sub in (f"{vt}/1", vt):
            if (base / sub).is_dir():
                search_dirs.append(base / sub)
                break
        if search_dirs:
            break
    by_rr: dict[int, dict[int, Path]] = {}
    for sdir in search_dirs:
        for root, dirs, files in os.walk(sdir):
            dirs[:] = sorted(d for d in dirs if d.lower() not in ("b", "b1", "b2", "__ni_smpl_add__", "alt"))
            rp = Path(root)
            dir_rr = int(rp.name) if rp.name in ("1", "2", "3", "4") else 1
            for fn in sorted(files):
                fn_l = fn.lower()
                if not fn_l.endswith(".wav") or fn_l.endswith("_b.wav") or not fn_l.startswith(prefix):
                    continue
                stem = re.sub(r"_[ab]$", "", Path(fn).stem.lower())
                m_rr = re.search(r"_r(\d+)$", stem)
                rr = 1
                if m_rr:
                    rr, stem = int(m_rr.group(1)), stem[: m_rr.start()]
                m_idx = re.search(r"_(\d{1,2})$", stem)
                if m_idx:
                    by_rr.setdefault(rr if rr > 1 else dir_rr, {}).setdefault(int(m_idx.group(1)), rp / fn)
    base_m = 41 if section == "men" else 55
    pools = [{base_m + 2 * (i - 1): str(by_rr[rr][i]) for i in sorted(by_rr[rr])} for rr in sorted(by_rr) if len(by_rr[rr]) >= 8]
    _RR_POOL_CACHE[key] = pools
    return pools


def _select_vowel_attack_rr(section: str, token: str, vel: str, target_midi: float, rr_counter: int) -> dict | None:
    pools = _get_vowel_attack_rr_pool(section, token, vel)
    if not pools:
        return None
    midi_map = pools[rr_counter % len(pools)]
    best_nom = min(midi_map, key=lambda m: abs(float(m) - float(target_midi)))
    if abs(float(best_nom) - float(target_midi)) > 3.2:
        return None
    fp_a = midi_map[best_nom]
    dur_s = get_sample(fp_a).duration
    t0, t1 = 0.22, min(dur_s - 0.10, 1.85)
    rms_a, pk_a = _window_rms_peak(fp_a, 0.15, min(dur_s, 2.40))
    f0_m = _measure_wav_f0(fp_a, float(best_nom), t0, t1, search_st=1.4)
    if abs(f0_m - float(best_nom)) > 0.85:
        f0_m = float(best_nom)
    fp_b = _resolve_mic_b_path(fp_a)
    rms_b, _ = _window_rms_peak(fp_b, t0 * 0.5, t1) if fp_b else (rms_a, pk_a)
    return {"fp_a": fp_a, "fp_b": fp_b, "root": round(f0_m, 4), "dur_s": dur_s, "rms_a": rms_a, "pk_a": pk_a, "rms_b": rms_b}


def _get_soloist_amen_slice_info(voice_name: str, target_midi: float) -> dict | None:
    if not olympus_available():
        return None
    key = (voice_name, int(round(float(target_midi))))
    if key in _SOLO_AMEN_CACHE:
        return _SOLO_AMEN_CACHE[key]
    sol_order = {
        "soprano_1": ["soprano_1", "alto_1"], "soprano_2": ["alto_1", "soprano_1"],
        "alto": ["alto_1", "soprano_1"], "tenor": ["tenor_2", "bass"],
        "bass_1": ["bass", "tenor_2"], "basso_profondo": ["bass", "tenor_2"],
    }.get(voice_name, ["alto_1"])
    banks, chosen_ent = _get_olympus_index()["banks"], None
    for sol in sol_order:
        bk = banks.get(f"solo_{sol}_word_amen")
        if not bk or not bk.get("notes"):
            continue
        ent = min(bk["notes"].values(), key=lambda e: abs(float(e["nominal_midi"]) - float(target_midi)))
        if abs(float(ent["f0_midi"]) - float(target_midi)) <= 3.1:
            chosen_ent = ent
            break
    if chosen_ent is None:
        _SOLO_AMEN_CACHE[key] = None
        return None
    fp_a = os.path.join(SAMPLES_ROOT, chosen_ent["rel_wav"])
    buf = get_sample(fp_a)
    sr = buf.sample_rate
    mono = 0.5 * (np.asarray(buf.left, dtype=np.float32) + np.asarray(buf.right, dtype=np.float32))
    hop, win = int(0.02 * sr), int(0.05 * sr)
    t_vals, r_vals = [], []
    for pos in range(int(0.35 * sr), min(len(mono) - win, int(1.50 * sr)), hop):
        t_vals.append(pos / sr)
        r_vals.append(float(np.sqrt(np.mean(mono[pos : pos + win] ** 2))))
    t_m = t_vals[int(np.argmin(r_vals))] if t_vals else 0.75
    fp_b = _resolve_mic_b_path(fp_a)
    ls, le = float(chosen_ent.get("loop_start_s", t_m + 1.1)), float(chosen_ent.get("loop_end_s", buf.duration - 0.04))
    rms_a, pk_a = float(chosen_ent.get("rms", 0.05)), float(chosen_ent.get("peak", 0.25))
    rms_b, _ = _window_rms_peak(fp_b, ls, min(le, ls + 3.0)) if fp_b else (rms_a, pk_a)
    res = {
        "fp_a": fp_a, "fp_b": fp_b, "root": float(chosen_ent["f0_midi"]), "dur_s": float(chosen_ent["dur_s"]),
        "t_m": round(t_m, 4), "ls": ls, "le": le, "rms_a": rms_a, "pk_a": pk_a, "rms_b": rms_b,
    }
    _SOLO_AMEN_CACHE[key] = res
    return res


def _emit_region_with_hall_mic(
    *, fp_a: str, fp_b: str | None, root_midi: float, note_spec, s_amp_a: float,
    rms_a: float, rms_b: float, pan_a: float, hall_mic: float, send_a: float,
    start_arg: str | float, finish_arg: str | None = None, attack: float = 0.05,
    sustain: float = 1.0, release: float = 0.25, loop: bool = False,
    loop_start: float | None = None, loop_end: float | None = None, loop_crossfade: float | None = None,
) -> None:
    energy_trim = 1.0 / math.sqrt(1.0 + (hall_mic ** 2 if (fp_b and hall_mic > 0.0) else 0.0))
    amp_stage = round(float(s_amp_a) * energy_trim, 5)
    att_c, sus_c, rel_c = float(attack), float(sustain), float(release)
    if not loop:
        clk = get_current_clock()
        if clk is not None:
            s_sec = float(str(start_arg)[:-1]) if str(start_arg).endswith("s") else 0.0
            f_sec = float(str(finish_arg)[:-1]) if (finish_arg is not None and str(finish_arg).endswith("s")) else get_sample(fp_a).duration
            peak_m = max(float(p) for _, p in note_spec) if _is_pitch_curve(note_spec) else float(note_spec)
            avail_s = max(0.06, (f_sec - s_sec) / max(0.25, 2.0 ** ((peak_m - float(root_midi)) / 12.0)))
            b0 = clk.logical_beats
            max_b = max(0.06, clk.seconds_to_beat(clk.beat_to_seconds(b0) + avail_s * 0.90) - b0)
            tot_b = att_c + sus_c + rel_c
            if tot_b > max_b:
                sc = max_b / tot_b
                att_c, sus_c = max(0.004, round(att_c * sc, 4)), max(0.02, round(sus_c * sc, 4))
                rel_c = max(0.02, round(max_b - att_c - sus_c, 4))
    kw_a: dict = dict(
        amp=amp_stage, pan=float(pan_a), start=start_arg, attack=att_c, sustain=sus_c,
        release=rel_c, loop=loop, normalize=False, send=float(send_a),
    )
    if finish_arg is not None:
        kw_a["finish"] = finish_arg
    if loop and loop_start is not None and loop_end is not None:
        kw_a["loop_start"], kw_a["loop_end"] = loop_start, loop_end
        if loop_crossfade is not None:
            kw_a["loop_crossfade"] = loop_crossfade
    sample_instrument([{"file": fp_a, "root": float(root_midi)}], note_spec, **kw_a)
    if fp_b and hall_mic > 1e-4:
        b_norm = _clamp(float(rms_a) / max(0.003, float(rms_b)), 0.45, 2.35)
        kw_b = {
            **kw_a,
            "amp": round(amp_stage * float(hall_mic) * b_norm, 5),
            "pan": round(_clamp(float(pan_a) * 0.62, -0.85, 0.85), 4),
            "send": round(float(send_a) * 0.30, 4),
        }
        sample_instrument([{"file": fp_b, "root": float(root_midi)}], note_spec, **kw_b)


def _emit_bank_hall_mic_companion(
    *, voice_name: str, note_spec, dur_beats: float, vowel_name: str, amp_base: float,
    hall_mic: float, pan_a: float, send_a: float, attack_b: float, release_b: float,
) -> None:
    if hall_mic <= 1e-4 or not olympus_available():
        return
    tr_st, is_c = current_transpose_semitones(), _is_pitch_curve(note_spec)
    p_vals = [float(p) + tr_st for _, p in note_spec] if is_c else [float(_to_midi(note_spec)) + tr_st]
    anchor_m = 0.5 * (min(p_vals) + max(p_vals))
    bank = _select_olympus_bank(
        ensemble="choir", voice=voice_name, midi_pitch=anchor_m, end_midi=p_vals[-1],
        vowel=vowel_name, word=None, vibrato=False,
    )
    if bank is None:
        return
    fp_dir, vel_layers = _olympus_bank_dir(bank), bank.get("vel_layers") or []
    vel_norm = _clamp(amp_base / 0.16, 0.22, 0.94)
    vel_sel = "p" if (vel_norm < 0.55 and "p" in vel_layers) else ("f" if "f" in vel_layers else (vel_layers[0] if vel_layers else None))
    reg0, _ = get_sample_instrument(fp_dir).select(anchor_m, velocity=vel_sel)
    fp_b = _resolve_mic_b_path(reg0.filepath)
    if not fp_b:
        return
    entry = _lookup_bank_note_entry(bank, float(reg0.root_midi), vel_label=vel_sel if isinstance(vel_sel, str) else None)
    f0_m = float(entry["f0_midi"]) if entry is not None else float(reg0.root_midi)
    dur_s = float(entry["dur_s"]) if entry is not None else get_sample(fp_b).duration
    ls = entry.get("loop_start_s") if entry is not None else None
    le = entry.get("loop_end_s") if entry is not None else None
    is_solo = str(bank.get("group", "")).startswith("solo_")
    s_amp_a = _calibrated_olympus_amp(entry, fp_dir, anchor_m, vel_sel, amp_base, voice_name, vowel_name, False, is_solo)
    rms_a = float(entry.get("rms", 0.06)) if entry is not None else _get_file_rms_peak(reg0.filepath)[0]
    rms_b, _ = _window_rms_peak(fp_b, float(ls) if ls else 0.2, float(le) if le else min(dur_s, 3.0))
    amp_hall = round(s_amp_a * hall_mic * _clamp(rms_a / max(0.003, rms_b), 0.45, 2.35), 5)

    sus_b = max(0.08, float(dur_beats) - attack_b - release_b * 0.20)
    rel_tail_s = min(1.25, max(0.10, _beats_to_seconds_span(release_b) * 1.15 + 0.05))
    use_loop, l_lo, l_hi, l_xf = False, None, None, None
    if ls is not None and le is not None and (le - ls) > 0.60:
        entry_s = min(le - 0.50, ls + 0.18)
        start_arg: str | float = f"{max(0.0, entry_s):.4f}s"
        use_loop, l_lo, l_xf = True, round(entry_s + 0.04, 4), 0.08
        l_hi = round(max(l_lo + 0.40, min(dur_s, le) - rel_tail_s), 4)
        if l_hi - l_lo < 0.40:
            l_hi = round(max(l_lo + 0.35, min(dur_s, le) - 0.06), 4)
    else:
        start_arg = "0.08s"

    note_emit = [(float(t), round(float(p) + tr_st, 5)) for t, p in note_spec] if is_c else round(float(_to_midi(note_spec)) + tr_st, 5)
    kw_b: dict = dict(
        amp=amp_hall, pan=round(_clamp(float(pan_a) * 0.62, -0.85, 0.85), 4), start=start_arg,
        attack=attack_b, sustain=sus_b, release=release_b, loop=use_loop, normalize=False,
        send=round(float(send_a) * 0.30, 4),
    )
    if use_loop and l_lo is not None and l_hi is not None:
        kw_b["loop_start"], kw_b["loop_end"], kw_b["loop_crossfade"] = l_lo, l_hi, l_xf
    sample_instrument([{"file": fp_b, "root": f0_m}], note_emit, **kw_b)


def sing_ending_seq(
    voice_name: str, start_beat: float, items: Sequence[tuple], *,
    default_amp: float = 0.136, blend_ratio: float = 0.72,
    hall_mic: float = 0.34, default_send: float = 0.28,
) -> None:
    """Section 7 Olympus ending: Mars Men true-legato slurs, Mic A+B, RR attacks, sliced Amen."""
    spec = CHOIR_VOICES.get(voice_name, CHOIR_VOICES["soprano_1"])
    pan_a = float(spec["pan"])
    section = "women" if spec.get("section") == "women" else "men"
    v_off = _VOICE_ONSET_OFFSET.get(voice_name, 0.0)
    rr_counter = _VOICE_RR_SEED.get(voice_name, 0)

    parsed_notes: list[dict] = []
    t_cur = round(float(start_beat) + v_off, 4)
    for idx, item in enumerate(items):
        note, dur = item[0], float(item[1])
        vowel = item[2] if len(item) > 2 else "a"
        opts = dict(item[3]) if len(item) > 3 and isinstance(item[3], dict) else {}
        is_rest = note is None or (isinstance(note, str) and note.strip().lower() in ("rest", "r", "none"))
        is_c = (not is_rest) and _is_pitch_curve(note)
        m_start = 0.0 if is_rest else (float(note[0][1]) if is_c else _to_midi(note))
        m_end = 0.0 if is_rest else (float(note[-1][1]) if is_c else m_start)
        parsed_notes.append({
            "idx": idx, "onset": round(t_cur, 4), "dur": dur, "note": note, "is_rest": is_rest,
            "is_curve": is_c, "m_start": m_start, "m_end": m_end, "vowel": vowel, "opts": opts,
        })
        t_cur += dur

    tr_st = current_transpose_semitones(start_beat)
    slur_for_idx: dict[int, dict] = {}
    for i in range(1, len(parsed_notes)):
        prev_n, cur_n = parsed_notes[i - 1], parsed_notes[i]
        if prev_n["is_rest"] or cur_n["is_rest"] or prev_n["is_curve"] or cur_n["is_curve"]:
            continue
        c_opts = cur_n["opts"]
        if float(prev_n["opts"].get("blend_ratio", blend_ratio)) <= 0.02 or float(c_opts.get("blend_ratio", blend_ratio)) <= 0.02:
            continue
        if not c_opts.get("connect", True) or c_opts.get("amen_men"):
            continue
        diff_st = int(round(cur_n["m_start"] - prev_n["m_end"]))
        if 1 <= abs(diff_st) <= 12 and prev_n["dur"] >= 1.4 and cur_n["dur"] >= 1.4:
            vel_lbl = "f" if float(c_opts.get("amp", default_amp)) >= 0.140 else "p"
            slur = _locate_olympus_legato_slur(section, str(cur_n["vowel"]), vel_lbl, prev_n["m_end"] + tr_st, cur_n["m_start"] + tr_st)
            if slur is not None:
                slur_for_idx[i] = slur

    def _cal_info(inf: dict, m: float, vel, amp: float, vow: str, is_solo: bool) -> float:
        return _calibrated_olympus_amp({"rms": inf["rms_a"], "peak": inf["pk_a"]}, inf["fp_a"], m, vel, amp, voice_name, vow, False, is_solo)

    def _emit_info(inf: dict, root_k: str, m: float, amp: float, hm: float, snd: float, **kw) -> None:
        _emit_region_with_hall_mic(
            fp_a=inf["fp_a"], fp_b=inf["fp_b"], root_midi=inf[root_k], note_spec=float(m),
            s_amp_a=amp, rms_a=inf["rms_a"], rms_b=inf["rms_b"], pan_a=pan_a, hall_mic=hm, send_a=snd, **kw,
        )

    scheduled: list[tuple[float, int, object]] = []
    for i, nd in enumerate(parsed_notes):
        onset, dur = nd["onset"], nd["dur"]
        if nd["is_rest"]:
            scheduled.append((onset, 0, lambda d=dur: sing_voice(None, d, voice=voice_name, advance=False)))
            continue

        opts, vowel, is_c, m_val = nd["opts"], str(nd["vowel"]), nd["is_curve"], nd["m_start"]
        vow_norm, m_tr = _normalize_olympus_vowel(vowel), m_val + tr_st
        raw_amp, b_rat = float(opts.get("amp", default_amp)), float(opts.get("blend_ratio", blend_ratio))
        h_mic = (float(opts.get("hall_mic", hall_mic)) if b_rat > 0.02 else 0.0) if olympus_available() else 0.0
        send_v = float(opts.get("send", default_send))
        e_trim = 1.0 / math.sqrt(1.0 + (h_mic ** 2 if h_mic > 0.0 else 0.0))
        solo_sc, choir_sc = (1.0 - 0.36 * b_rat) * e_trim, (0.76 * b_rat) * e_trim
        conn = opts.get("connect", i > 0 and not parsed_notes[i - 1]["is_rest"])
        has_in, has_out = i in slur_for_idx, (i + 1) in slur_for_idx
        vel_lbl = "f" if raw_amp >= 0.140 else "p"
        if opts.get("amen_ah") or opts.get("amen_men") or opts.get("amen_close"):
            rr_here = _VOICE_RR_SEED.get(voice_name, 0)
        else:
            rr_here, rr_counter = rr_counter, rr_counter + 1

        out_pre = 0.0
        if has_out:
            sl_n = slur_for_idx[i + 1]
            out_pre = min(0.30, dur * 0.18, (sl_n["pre_s"] / max(0.5, 2.0 ** (((parsed_notes[i + 1]["m_start"] + tr_st) - sl_n["root_to"]) / 12.0))) * 1.20)

        in_post = 0.0
        if has_in:
            sl = slur_for_idx[i]
            eff_r = 2.0 ** ((m_tr - sl["root_to"]) / 12.0)
            pre_b = min(0.28, parsed_notes[i - 1]["dur"] * 0.22, (sl["pre_s"] / max(0.5, eff_r)) * 1.15)
            post_b = in_post = min(0.52, dur * 0.34, (sl["post_s"] / max(0.5, eff_r)) * 1.08)
            s_amp_sl = _cal_info(sl, m_tr, vel_lbl, raw_amp * (0.82 * b_rat), vow_norm, False)
            scheduled.append((round(max(start_beat, onset - pre_b), 4), 1, lambda _sl=sl, _m=m_tr, _a=s_amp_sl, _pr=pre_b, _po=post_b, _hm=h_mic, _sn=send_v: _emit_info(
                _sl, "root_to", _m, _a, _hm, _sn, start_arg=f"{_sl['s_slur']:.4f}s", finish_arg=f"{_sl['f_slur']:.4f}s",
                attack=max(0.05, round(_pr * 0.85, 4)), sustain=max(0.08, round(_pr * 0.15 + _po * 0.42, 4)),
                release=max(0.10, round(_po * 0.46, 4)), loop=False,
            )))

        if opts.get("amen_men") or opts.get("amen_close"):
            is_on, is_cl = bool(opts.get("amen_men")), bool(opts.get("amen_close", bool(opts.get("amen_men"))))

            def _fire_men(_m=m_val, _mt=m_tr, _d=dur, _ra=raw_amp, _br=b_rat, _hm=h_mic, _sn=send_v, _on=is_on, _cl=is_cl, _sc=solo_sc) -> None:
                sa = _get_soloist_amen_slice_info(voice_name, _mt)
                if _on and sa is not None:
                    s0 = max(0.02, sa["t_m"] - 0.025)
                    s_a = _cal_info(sa, _mt, None, _ra * (1.0 - 0.34 * _br), "eh", True)
                    if voice_name == "soprano_2" and _cl:
                        _emit_info(sa, "root", _mt, s_a * 0.85, _hm, _sn, start_arg=f"{s0:.4f}s", finish_arg=f"{min(sa['dur_s'] - 0.05, s0 + 0.56):.4f}s", attack=0.025, sustain=0.22, release=0.34, loop=False)
                    else:
                        hold_s, rel_s = (max(1.2, _d - 1.55), 1.25) if _cl else (max(0.4, _d), 0.24)
                        rel_t = min(1.25, max(0.12, _beats_to_seconds_span(rel_s) * 1.15 + 0.05))
                        l_lo = round(max(sa["ls"] + 0.04, s0 + 0.35), 4)
                        l_hi = round(max(l_lo + 0.45, min(sa["dur_s"], sa["le"]) - rel_t), 4)
                        if l_hi - l_lo < 0.45:
                            l_hi = round(max(l_lo + 0.35, min(sa["dur_s"], sa["le"]) - 0.08), 4)
                        _emit_info(sa, "root", _mt, s_a, _hm, _sn, start_arg=f"{s0:.4f}s", attack=0.03, sustain=max(0.20, hold_s - 0.03), release=rel_s, loop=True, loop_start=l_lo, loop_end=l_hi, loop_crossfade=0.08)
                        if not _cl:
                            sing_voice(float(_m), _d, voice=voice_name, vowel="e", amp=0.002, ensemble="solo", connect=False, advance=False)
                else:
                    sing_voice(
                        float(_m), (_d - 0.35) if _cl else _d, voice=voice_name, vowel="e", target_vowel="mm" if _cl else None,
                        amp=_ra * _sc, vibrato=True, straight_tone=False, release=0.58 if _cl else 0.25,
                        release_syl="en" if _cl else False, release_amp=0.18, send=_sn, connect=True, ensemble="solo", advance=False,
                    )

            scheduled.append((onset, 2, _fire_men))
            if voice_name == "soprano_2" and is_on and is_cl:
                scheduled.append((round(onset + 0.14, 4), 2, lambda _m=m_val, _d=dur, _ra=raw_amp, _sn=send_v, _sc=solo_sc: sing_voice(
                    float(_m), max(1.2, _d - 1.69), voice="soprano_2", vowel="e", amp=_ra * _sc, vibrato=True,
                    straight_tone=False, attack=0.24, release=1.25, release_syl=False, soloist="soprano_2", send=_sn, connect=False, ensemble="solo", advance=False,
                )))
            if is_cl and is_on and dur >= 3.2:
                mm_off = max(1.0, dur - 2.35)
                scheduled.append((round(onset + mm_off, 4), 3, lambda _m=m_val, _md=max(1.1, dur - mm_off - 0.35), _ra=raw_amp, _sn=send_v, _sc=solo_sc: sing_voice(
                    float(_m), _md, voice=voice_name, vowel="mm", amp=_ra * _sc * 0.90, vibrato=(voice_name != "tenor"),
                    straight_tone=False, attack=1.05, release=1.35, release_syl="en", release_amp=0.18,
                    soloist="tenor_2" if voice_name == "tenor" else None, send=_sn, connect=True, ensemble="solo", advance=False,
                )))
            if opts.get("picardy_halo"):
                ph_off = float(opts.get("picardy_halo_offset", 0.0))
                ph_dur = max(1.2, dur - ph_off - 0.30)
                ph_send = min(0.48, send_v + 0.14)
                scheduled.append((round(onset + ph_off, 4), 3, lambda _m=m_val, _pd=ph_dur, _ra=raw_amp, _ps=ph_send: (
                    sing_voice(
                        float(_m), _pd, voice=voice_name, vowel="ooh", target_vowel="mm",
                        amp=_ra * 0.42, straight_tone=True, vibrato=False, attack=1.15, release=1.45,
                        send=_ps, connect=False, ensemble="choir", advance=False,
                    ),
                    _emit_bank_hall_mic_companion(
                        voice_name=voice_name, note_spec=float(_m), dur_beats=_pd,
                        vowel_name="oo", amp_base=_ra * 0.44, hall_mic=0.58, pan_a=pan_a,
                        send_a=_ps, attack_b=1.15, release_b=1.45,
                    ),
                )))
            continue

        ctx = (nd["note"], is_c, m_tr, dur, vowel, vow_norm, opts, raw_amp, b_rat, h_mic, send_v, conn, has_in, has_out, in_post, out_pre, vel_lbl, rr_here, solo_sc, choir_sc)

        def _fire_note(_ctx=ctx) -> None:
            _note, _is_c, _mt, _d, _v, _vn, _o, _ra, _br, _hm, _sn, _cn, _hi, _ho, _ip, _op, _vl, _rr, _ssc, _csc = _ctx
            tv, a_ah = _o.get("target_vowel"), bool(_o.get("amen_ah"))
            if a_ah:
                sa = _get_soloist_amen_slice_info(voice_name, _mt)
                if sa is not None and sa["t_m"] >= 0.45:
                    f_ah = round(sa["t_m"] - 0.04, 4)
                    _emit_info(sa, "root", _mt, _cal_info(sa, _mt, None, _ra * (0.85 * (1.0 - 0.36 * _br)), "ah", True), _hm, _sn,
                               start_arg="0.0s", finish_arg=f"{f_ah:.4f}s", attack=0.03, sustain=max(0.08, min(0.32, f_ah * 0.55)), release=0.28, loop=False)
            sing_voice(
                _note, _d, voice=voice_name, vowel=_v, target_vowel=tv, amp=_ra * _ssc, legato=_o.get("legato", 0.96),
                straight_tone=bool(_is_c or _o.get("straight_tone", False)), vibrato=False if _is_c else _o.get("vibrato", True),
                attack=0.32 if a_ah else _o.get("attack"), release=_o.get("release"), send=_sn,
                connect=(False if a_ah else _cn), ensemble="solo", soloist=_o.get("soloist"), release_amp=0.19, advance=False,
            )
            if _br <= 0.02:
                return
            c_dur = max(0.6, _d - _op * 0.52) if _ho else _d
            c_rel = max(0.26, _op * 1.35) if _ho else (_o.get("release") if _o.get("release") is not None else 0.32)
            exp_att = _o.get("choir_attack")
            att_inf = _select_vowel_attack_rr(section, _vn, _vl, _mt, _rr) if (exp_att is None and not _is_c and not _cn and not _hi and _vn in ("ah", "eh", "oh", "oo", "mm")) else None
            if att_inf is not None:
                a_hold = min(0.95, c_dur * 0.42)
                _emit_info(att_inf, "root", _mt, _cal_info(att_inf, _mt, _vl, _ra * (0.72 * _br), _vn, False), _hm, _sn,
                           start_arg="0.0s", finish_arg=f"{min(att_inf['dur_s'] - 0.05, 2.60):.4f}s", attack=0.05,
                           sustain=max(0.12, a_hold), release=min(0.90, max(0.35, c_dur * 0.38)), loop=False)
                c_att = min(0.85, max(0.42, a_hold * 0.85))
            elif exp_att is not None:
                c_att = float(exp_att)
            elif _hi:
                c_att = max(0.34, _ip * 0.82)
            else:
                c_att = _o.get("attack") if _o.get("attack") is not None else 0.18
            sing_voice(
                _note, c_dur, voice=voice_name, vowel=_v, target_vowel=tv, amp=_ra * _csc, legato=_o.get("legato", 0.96),
                straight_tone=True, vibrato=False, attack=c_att, release=c_rel, send=_sn,
                connect=(False if att_inf is not None else _cn), ensemble="choir", advance=False,
            )
            _emit_bank_hall_mic_companion(
                voice_name=voice_name, note_spec=_note, dur_beats=c_dur,
                vowel_name=_vn if tv is None else _normalize_olympus_vowel(str(tv)),
                amp_base=_ra * (0.76 * _br), hall_mic=_hm, pan_a=pan_a, send_a=_sn,
                attack_b=float(c_att), release_b=float(c_rel),
            )

        scheduled.append((onset, 2, _fire_note))

    scheduled.sort(key=lambda ev: (ev[0], ev[1]))
    if beat() < float(start_beat):
        goto(round(float(start_beat), 4))
    with _san_marco_vocal_fx():
        for ev_beat, _, fn in scheduled:
            goto(ev_beat)
            fn()


# --- 3. Shared Exordium Accompaniment Tables (Bars 9-15, Beats 32-60) ---

EXORDIUM_V1_CANTO1 = [
    (None, 18.0), ("A4", 2.0), ("A4", 2.0), ("B4", 1.42, {"pedal": 1.30}), (None, 0.58), ("A4", 2.0), ("D5", 2.0),
]
EXORDIUM_V2_CANTO2 = [
    (None, 14.0), ("D4", 2.0), ("D4", 2.0), ("E4", 2.0), ("D4", 2.0),
    ("G4", 1.65, {"release": 0.12}), (None, 0.35), ("F4", 2.0), ("G4", 2.0),
]
EXORDIUM_V3_ALTO = [
    (None, 8.0), ("B3", 2.0), ("A3", 2.0), ("C4", 2.0), ("A3", 2.0),
    ("B3", 2.0), ("C4", 2.0), ("A3", 2.0), ("D4", 1.65, {"release": 0.12}), (None, 0.35),
    ("D4", 2.0), ("Bb3", 2.0),
]
EXORDIUM_V4_TENOR = [
    ("D4", 3.0), ("F4", 1.0), ("E4", 2.0), ("D4", 2.0), ("G4", 2.0), ("F4", 2.0), ("E4", 2.0), ("F4", 2.0),
    ("G3", 2.0), ("A3", 2.0), ("F3", 2.0), ("G3", 1.42, {"pedal": 1.30}), (None, 0.58), ("A3", 2.0), ("D4", 2.0),
]
EXORDIUM_V5_BASS = [
    (None, 22.0), ("G2", 1.45, {"pedal": 1.30, "release": 0.12, "legato": 1.0}), (None, 0.55), ("F3", 2.0), ("G3", 2.0),
]
EXORDIUM_DIM_NORTH = [
    ("D5", 1.5), ("F5", 0.5), ("A5", 1.0), ("F5", 1.0), ("E5", 1.5), ("C5", 0.5), ("D5", 1.0), ("A4", 1.0),
    ("B4", 1.0), ("D5", 1.0), ("A4", 1.5), ("F4", 0.5), ("A4", 1.0), ("E4", 1.0), ("F4", 1.0), ("A4", 1.0),
    ("B4", 1.5), ("G4", 0.5), ("A4", 1.5), ("E4", 0.5), ("F4", 1.0), ("A4", 1.0), ("B4", 1.0), ("D5", 0.65, {"release": 0.12}), (None, 0.35),
    ("A4", 1.5), ("F4", 0.5), ("Bb4", 1.0), ("G4", 1.0),
]
EXORDIUM_DIM_SOUTH = [
    (None, 2.0), ("F4", 1.5), ("D4", 0.5), ("G4", 1.5), ("E4", 0.5), ("F4", 1.0), ("D4", 1.0),
    ("D4", 2.0), ("D4", 2.0), ("C4", 2.0), ("D4", 2.0),
    ("D4", 1.5), ("B3", 0.5), ("C4", 1.5), ("A3", 0.5), ("D4", 2.0), ("D4", 1.42, {"pedal": 1.30}), (None, 0.58),
    ("F4", 2.0), ("D4", 2.0),
]


# --- 4. Instrumental Threads ---

def organ_thread():
    with arc_level(CONTINUO_SWELL_ARC):
        _organ_thread_body()


def _organ_thread_body():
    # Section 1: Intrada Horologii et Exordium (Bars 1-16, Beats 0-64)
    def _ex_tag(items: Sequence[tuple], extra: dict) -> list[tuple]:
        out: list[tuple] = []
        for it in items:
            if it[0] is None:
                out.append(it)
            else:
                merged = {**(it[2] if len(it) > 2 and isinstance(it[2], dict) else {}), **extra}
                out.append((it[0], it[1], merged))
        return out

    sec1_v1 = [
        (None, 8.0), ("D5", 3.0), ("F5", 1.0), ("E5", 2.0), ("D5", 1.5), ("A4", 0.5),
        (None, 2.0), ("A4", 2.0), ("A4", 1.0), ("F4", 1.0), ("G4", 1.0), ("B4", 1.0),
        ("A4", 1.5), ("F4", 0.5), ("Bb4", 1.0), ("D5", 1.0), ("A4", 3.65, {"release": 0.12}), (None, 0.35),
    ] + EXORDIUM_DIM_NORTH[:8] + _ex_tag(
        EXORDIUM_DIM_NORTH[8:] + [("A4", 3.65, {"release": 0.14}), (None, 0.35)],
        {"amp": 0.072, "cutoff": 3800.0},
    )
    sec1_v2 = [
        (None, 4.0), ("A4", 3.0), ("C5", 1.0), ("B4", 1.5), ("A4", 0.5), ("G4", 1.0), ("A4", 1.0),
        ("A4", 3.0), ("F4", 1.0), ("G4", 1.5), ("D4", 0.5), ("E4", 2.0), ("D4", 3.0), ("G4", 1.0),
        ("F4", 2.0), ("G4", 1.5), ("D4", 0.5), ("E4", 3.65, {"release": 0.12}), (None, 0.35),
    ] + _ex_tag(
        EXORDIUM_V2_CANTO2 + [("E4", 2.0), ("D4", 1.65, {"release": 0.14}), (None, 0.35)],
        {"amp": 0.046, "cutoff": 2500.0},
    )
    sec1_v3 = [
        ("D4", 3.0), ("F4", 1.0), ("E4", 2.0), ("D4", 1.0), ("E4", 1.0), ("F4", 1.5), ("E4", 0.5), ("D4", 1.0), ("C4", 1.0),
        ("C4", 2.0), ("D4", 1.0), ("A3", 1.0), ("B3", 2.0), ("C4", 1.5), ("A3", 0.5), ("A3", 2.0), ("B3", 1.0), ("D4", 1.0),
        ("D4", 3.0), ("Bb3", 1.0), ("D4", 2.0), ("C4", 1.65, {"release": 0.12}), (None, 0.35),
    ] + _ex_tag(
        EXORDIUM_V3_ALTO + [("D4", 1.0), ("C4", 1.0), ("D4", 1.65, {"release": 0.14}), (None, 0.35)],
        {"stop": "flute", "amp": 0.046, "cutoff": 2400.0},
    )
    sec1_v4 = [
        (None, 12.0), ("A2", 2.0), ("D3", 2.0), ("G3", 2.0), ("A3", 2.0), ("F3", 2.0), ("G3", 2.0),
        ("F3", 1.0), ("A3", 1.0), ("G3", 2.0), ("A2", 3.65, {"release": 0.12}), (None, 0.35),
    ] + _ex_tag(
        EXORDIUM_V5_BASS + [("A2", 2.0), ("D3", 1.65, {"release": 0.14}), (None, 0.35)],
        {"amp": 0.082},
    )
    play_organ_poly(0.0, [
        ("positive", 0.098, -0.22, sec1_v1), ("flute", 0.092, +0.18, sec1_v2),
        ("positive", 0.094, -0.08, sec1_v3), ("pedal", 0.092, +0.08, sec1_v4),
    ])

    # Section 2a: Canzona Cori Spezzati — Instrumental (Bars 17-24, Beats 64-96)
    sec2a_canto = [
        ("D5", 1.5), ("E5", 0.5), ("F5", 1.0), ("A5", 1.0), ("G5", 1.0), ("F5", 0.5), ("E5", 0.5), ("F5", 1.0), ("D5", 1.0),
        ("C5", 1.5), ("D5", 0.5), ("E5", 1.0), ("F5", 1.0), ("E5", 1.0), ("D5", 0.5), ("C5", 0.5), ("D5", 2.0),
        ("F5", 1.5), ("G5", 0.5), ("A5", 1.0), ("F5", 1.0), ("G5", 1.0), ("E5", 0.5), ("C5", 0.5), ("D5", 1.0), ("F5", 1.0),
        ("A4", 1.0), ("B4", 0.5), ("C5", 0.5), ("E5", 1.0), ("C5", 1.0), ("D5", 1.5), ("Bb4", 0.5), ("A4", 1.15, {"release": 0.14}), (None, 0.85),
    ]
    sec2a_alto = [
        (None, 2.0), ("A4", 1.5), ("B4", 0.5), ("C5", 1.0), ("D5", 1.0), ("C5", 1.0), ("Bb4", 0.5), ("A4", 0.5), ("G4", 1.0), ("F4", 1.0),
        ("A4", 1.5), ("G4", 0.5), ("F4", 1.0), ("E4", 1.0), ("A4", 1.0), ("B4", 0.5), ("C5", 0.5),
        ("D5", 1.0), ("C5", 1.0), ("A4", 1.5), ("F4", 0.5), ("G4", 1.0), ("E4", 1.0), ("F4", 1.0), ("A4", 1.0),
        ("F4", 2.0), ("E4", 2.0), ("F4", 2.0), ("E4", 1.15, {"release": 0.14}), (None, 0.85),
    ]
    sec2a_tenor = [(None, 28.0), ("D4", 2.0), ("C4", 1.15, {"release": 0.14}), (None, 0.85)]
    sec2a_bass = [
        ("D3", 2.0), ("D3", 1.0), ("F3", 1.0), ("E3", 2.0), ("D3", 2.0), ("A2", 2.0), ("C3", 2.0), ("G2", 2.0), ("Bb2", 2.0),
        ("F2", 2.0), ("F3", 2.0), ("C3", 2.0), ("D3", 2.0), ("D4", 2.0), ("C4", 2.0), ("Bb2", 2.0), ("A2", 1.15, {"release": 0.14}), (None, 0.85),
    ]
    play_organ_poly(64.0, [
        ("positive", 0.112, -0.24, sec2a_canto), ("flute", 0.104, +0.20, sec2a_alto),
        ("flute", 0.096, -0.10, sec2a_tenor), ("principal", 0.106, -0.06, sec2a_bass),
    ])

    # Section 2b: Canzona Antiphonal Exchange & Codetta (Bars 25-34, Beats 96-136)
    _a128 = {"amp": 0.128}
    sec2b_canto = [
        ("F4", 2.0), ("G4", 1.0), ("A4", 2.0), ("C5", 1.0), ("Bb4", 2.0), ("A4", 2.0), ("A4", 2.0), (None, 12.0),
        ("F5", 2.0), ("E5", 2.0), ("D5", 2.0), ("C5", 2.0), ("D5", 1.5), ("E5", 0.5), ("F5", 1.0), ("D5", 1.0), ("E5", 2.0), ("C#5", 1.0), ("D5", 1.0),
    ]
    sec2b_alto = [
        (None, 12.0), ("D4", 2.0, _a128), ("E4", 1.0, _a128), ("F4", 2.0, _a128), ("A4", 1.0, _a128), ("G4", 2.0, _a128), ("F4", 2.0, _a128),
        ("A3", 1.5, {"amp": 0.126, "release": 0.14}), (None, 0.5), ("D4", 2.0), ("C4", 2.0), ("C4", 4.0),
        ("F4", 1.0), ("G4", 0.5), ("A4", 0.5), ("Bb4", 1.0), ("A4", 1.0), ("A4", 1.5), ("G4", 0.5), ("A4", 2.0),
    ]
    sec2b_tenor = [
        ("D4", 2.0), ("E4", 1.0), ("F4", 2.0), ("A4", 1.0), ("G4", 2.0), ("F4", 2.0), ("F4", 2.0),
        ("D3", 2.0, _a128), ("C3", 1.0, _a128), ("Bb2", 2.0, _a128), ("F2", 1.0, _a128), ("C3", 2.0, _a128), ("D3", 2.0, _a128),
        ("A3", 1.5, {"amp": 0.124, "release": 0.14}), (None, 0.5), ("Bb3", 4.0), ("F3", 4.0), ("Bb2", 2.0), ("G2", 2.0), ("A2", 2.0), ("D3", 2.0),
    ]
    play_organ_poly(96.0, [("flute", 0.098, -0.22, sec2b_canto), ("positive", 0.096, +0.20, sec2b_alto), ("pedal", 0.096, 0.0, sec2b_tenor)])

    # Section 3: Horologium Cantus et Diminutiones (Bars 35-46, Beats 136-184)
    sec3a_canto = [
        ("A4", 1.0), ("B4", 0.5), ("C5", 0.5), ("D5", 1.0), ("C5", 0.5), ("B4", 0.5), ("C5", 1.0), ("G4", 1.0), ("E5", 1.0), ("D5", 0.5), ("C5", 0.5),
        ("D5", 1.0), ("C5", 0.5), ("Bb4", 0.5), ("F4", 1.0), ("Bb4", 1.0), ("A4", 1.0), ("G4", 0.5), ("F4", 0.5), ("E4", 1.0), ("A4", 1.0),
        ("D5", 1.0), ("E5", 0.5), ("F5", 0.5), ("E5", 1.0), ("D5", 0.5), ("C5", 0.5), ("B4", 1.0), ("A4", 0.5), ("G4", 0.5), ("A4", 1.0), ("C#5", 1.0),
    ]
    sec3a_alto = [
        ("F4", 2.0), ("E4", 2.0), ("G4", 2.0), ("E4", 1.5), ("F4", 0.5), ("F4", 2.0), ("D4", 2.0),
        ("C#4", 2.0), ("D4", 1.0), ("E4", 1.0), ("F4", 2.0), ("G4", 2.0), ("E4", 2.0), ("E4", 2.0),
    ]
    sec3a_bass = [("D3", 4.0), ("C3", 4.0), ("Bb2", 4.0), ("A2", 4.0), ("D3", 4.0), ("A2", 4.0)]
    play_organ_poly(136.0, [("flute", 0.094, -0.22, sec3a_canto), ("positive", 0.090, +0.18, sec3a_alto), ("pedal", 0.088, -0.05, sec3a_bass)])

    sec3b_high = [("F5", 1.0), ("E5", 0.5), ("D5", 0.5), ("C5", 1.0), ("D5", 1.0), ("G4", 2.0, {"release": 0.30})]
    sec3b_mid = [
        ("A4", 1.5), ("G4", 0.5), ("F4", 1.0), ("A4", 1.0), ("E4", 2.0), ("G4", 1.5), ("E4", 0.5),
        ("F4", 1.5), ("G4", 0.5), ("F4", 1.0), ("D4", 1.0), ("E4", 1.5), ("D4", 0.5), ("C4", 1.35, {"amp": 0.072, "release": 0.16}), (None, 0.65),
    ]
    sec3b_inner = [("D4", 1.5), ("E4", 0.5), ("F4", 2.0), ("C4", 2.0, {"release": 0.30})]
    play_organ_poly(160.0, [("positive", 0.072, -0.22, sec3b_high), ("flute", 0.076, +0.14, sec3b_mid), ("flute", 0.062, -0.04, sec3b_inner)])

    play_organ_poly(176.0, [
        ("positive", 0.084, -0.22, [(None, 4.0), ("A4", 1.5), ("C5", 0.5), ("C5", 1.60, {"release": 0.18}), (None, 0.40)]),
        ("flute", 0.082, +0.16, [("A4", 1.5), ("F4", 0.5), ("D4", 1.0), ("G4", 1.0), ("F4", 2.0), ("E4", 1.60, {"release": 0.18}), (None, 0.40)]),
        ("pedal", 0.080, -0.05, [("D3", 2.0), ("G2", 2.0), ("F2", 2.0), ("C3", 1.60, {"release": 0.18}), (None, 0.40)]),
    ])

    # Section 4: Passio, Suspiratio et Tremor (Bars 47-48, Beats 184-192 — sculpted messa di voce)
    s4_canto = slide_and_return_curve("C5", D_P14, "D5", 0.8, 1.8, 2.0, 1.8, 7.55)
    s4_alto = slide_and_return_curve("G4", D_P11, "F#4", 0.8, 1.8, 2.0, 1.8, 7.55)
    s4_tenor = slide_and_return_curve("C4", D_P7, "A3", 0.8, 1.8, 2.0, 1.8, 7.55)
    goto(184.0)
    with fx("level", amp=[(0.0, 0.72), (2.5, 1.15), (4.7, 1.15), (6.8, 0.86), (7.6, 0.74)]):
        play_organ_poly(184.0, [
            ("positive", 0.092, -0.34, [(s4_canto, 7.55, {"release": 0.16}), (None, 0.45)]),
            ("flute", 0.088, +0.34, [(s4_alto, 7.55, {"release": 0.16}), (None, 0.45)]),
            ("pedal", 0.090, -0.06, [(s4_tenor, 7.55, {"release": 0.16}), (None, 0.45)]),
        ])

    # Section 5a: Organum Obliquum Solo (Bars 49-56, Beats 192-224 — org_solo_* gliding)
    org_solo_c1 = one_way_slide("C5", D_P14, 0.8, 1.6, 4.0)
    org_solo_a1 = one_way_slide("G4", D_P11, 1.0, 1.8, 4.0)
    org_solo_t1 = one_way_slide("C4", D_P7, 0.8, 1.8, 4.0)
    org_solo_c2 = one_way_slide("D5", A_P11, 0.6, 1.8, 4.0)
    org_solo_a2 = one_way_slide("G4", A_P7, 0.6, 1.8, 4.0)
    org_solo_t2 = one_way_slide("C#4", A_P5, 0.6, 1.8, 4.0)
    solo_canto = [
        (None, 2.0), ("D5", 1.5), ("F5", 0.5), ("E5", 1.0), ("D5", 1.0), (org_solo_c1, 4.0),
        ("D5", 1.5), ("C5", 0.5), ("Bb4", 1.0), ("A4", 1.0), ("G4", 1.0), ("E4", 1.0),
        ("F5", 1.5), ("E5", 0.5), ("D5", 1.0), ("Bb4", 1.0), ("C5", 1.5), ("A4", 0.5), ("B4", 1.0), ("C#5", 1.0),
        (org_solo_c2, 4.0), ("D5", 1.5), ("B4", 0.5), ("C#5", 1.65, {"release": 0.12}), (None, 0.35),
    ]
    solo_alto = [
        ("A4", 1.5), ("D5", 0.5), ("C#5", 1.0), ("D5", 1.0), ("F4", 1.0), ("G4", 1.0), (org_solo_a1, 4.0),
        ("F4", 1.0), ("D4", 1.0), ("G4", 1.5), ("F4", 0.5), ("E4", 1.0), ("C#4", 1.0),
        ("A4", 1.0), ("F4", 1.0), ("G4", 1.5), ("D4", 0.5), ("F4", 1.0), ("C4", 1.0), ("E4", 2.0),
        (org_solo_a2, 4.0), ("A4", 1.0), ("E4", 1.0), ("E4", 1.65, {"release": 0.12}), (None, 0.35),
    ]
    solo_tenor = [
        ("F4", 2.0), ("A4", 1.0), ("A4", 1.0), (org_solo_t1, 4.0),
        ("A3", 2.0), ("A3", 1.0), ("D4", 1.0), ("D4", 1.5), ("C4", 0.5), ("Bb3", 1.0), ("A3", 1.0),
        ("D4", 2.0), ("D4", 1.0), ("G3", 1.0), ("A3", 1.5), ("F3", 0.5), ("E3", 1.0), ("A3", 1.0),
        (org_solo_t2, 4.0), ("D4", 2.0), ("C#4", 1.65, {"release": 0.12}), (None, 0.35),
    ]
    solo_bass = [
        (None, 4.0), ("D3", 4.0), ("D3", 2.0), ("F3", 2.0), ("G2", 2.0), ("A2", 2.0),
        ("D3", 2.0), ("G2", 2.0), ("F2", 2.0), ("A2", 2.0), ("A2", 2.0), ("E3", 2.0), ("A2", 2.0), ("A2", 1.65, {"release": 0.12}), (None, 0.35),
    ]
    play_organ_poly(192.0, [
        ("positive", 0.130, -0.28, solo_canto), ("flute", 0.122, +0.24, solo_alto),
        ("principal", 0.120, -0.12, solo_tenor), ("pedal", 0.116, +0.10, solo_bass),
    ])

    # Section 5b: Wave I (Bars 57-64, Beats 224-256 — Wave Ia/Ib one-way slides)
    s5b_org_c1 = one_way_slide("C5", G_P11, 0.6, 1.5, 4.0)
    s5b_org_a1 = one_way_slide("F4", G_P7, 0.6, 1.5, 4.0)
    s5b_org_c2 = one_way_slide("C5", D_P14, 0.6, 1.6, 4.0)
    s5b_org_a2 = one_way_slide("G4", D_P11, 0.6, 1.6, 4.0)
    sec5b_canto = [
        ("A4", 1.0), ("C5", 1.0), ("B4", 1.0), ("C5", 1.0), ("A4", 2.0), ("A4", 2.0), (s5b_org_c1, 4.0),
        ("Bb4", 1.5), ("G4", 0.5), ("A4", 2.0), ("F5", 2.0), ("G5", 2.0), ("E5", 2.0), ("D5", 2.0), (s5b_org_c2, 4.0), ("D5", 1.5), ("Bb4", 0.5), ("A4", 2.0),
    ]
    sec5b_alto = [
        ("F4", 1.0), ("A4", 1.0), ("G4", 1.0), ("A4", 1.0), ("F4", 2.0), ("F4", 2.0), (s5b_org_a1, 4.0),
        ("G4", 2.0), ("E4", 2.0), ("D5", 2.0), ("E5", 2.0), ("C#5", 2.0), ("A4", 2.0), (s5b_org_a2, 4.0), ("F4", 2.0), ("E4", 2.0),
    ]
    sec5b_tenor = [
        ("D4", 4.0), ("D4", 1.0), ("F4", 1.0), ("E4", 1.0), ("D4", 1.0),
        (one_way_slide("C4", G_P5, 0.6, 1.5, 4.0), 4.0), ("D4", 2.0), ("C#4", 2.0),
        ("A4", 2.0), ("C5", 2.0), ("A4", 2.0), ("F4", 2.0),
        (one_way_slide("C4", D_P7, 0.6, 1.6, 4.0), 4.0), ("D4", 2.0), ("C#4", 2.0),
    ]
    goto(224.0)
    with fx("slicer", phase=0.5, wave="sine", mix=0.22):
        with fx("flanger", phase=3.0, depth=0.0014, delay=0.0022, decay=0.22, mix=0.16):
            play_organ_poly(224.0, [("positive", 0.114, -0.24, sec5b_canto), ("flute", 0.108, +0.20, sec5b_alto), ("principal", 0.106, -0.08, sec5b_tenor)])

    # Section 6: Apotheosis (Bars 65-82, Beats 256-328 — W2/W3/W4 gliding; Wave IV 16' pedal + Bar 81 stop taper)
    w2_c1, w2_a1 = one_way_slide("C5", D_P14, 0.6, 1.8, 4.0), one_way_slide("F#4", D_P10, 0.6, 1.8, 4.0)
    w2_c2, w2_a2 = one_way_slide("Eb5", BB_P22, 0.6, 1.8, 4.0), one_way_slide("G4", BB_P14, 0.6, 1.8, 4.0)
    w3_c1, w3_a1 = one_way_slide("C5", G_P11, 0.6, 1.8, 4.0), one_way_slide("Bb4", G_P10, 0.6, 1.8, 4.0)
    w3_c2, w3_a2 = one_way_slide("D5", A_P11, 0.6, 1.8, 4.0), one_way_slide("C#5", A_P10, 0.6, 1.8, 4.0)
    w4_c1, w4_a1 = one_way_slide("C#5", D_P15, 0.6, 1.8, 4.0), one_way_slide("Bb4", D_P13, 0.6, 1.8, 4.0)
    w4_c_ret, w4_a_ret, w4_t_ret = one_way_slide(D_P14, "C5", 0.5, 2.4, 4.0), one_way_slide(D_P11, "G4", 0.5, 2.4, 4.0), one_way_slide(D_P7, "C4", 0.5, 2.4, 4.0)

    _w4a, _w4t = {"amp": 0.106}, {"amp": 0.102}
    sec6_canto = [
        ("D5", 1.5), ("F5", 0.5), ("E5", 1.0), ("D5", 1.0), ("C5", 1.5), ("A4", 0.5), ("B4", 1.0), ("C5", 1.0), (w2_c1, 4.0),
        ("D5", 1.5), ("C5", 0.5), ("Bb4", 1.0), ("D5", 1.0), ("C5", 1.5), ("Bb4", 0.5), ("A4", 1.0), ("D5", 1.0), (w2_c2, 4.0),
        ("G5", 1.5), ("F5", 0.5), ("D5", 1.0), ("Bb4", 1.0), ("C5", 1.5), ("D5", 0.5), ("Eb5", 1.0), ("D5", 1.0), (w3_c1, 4.0),
        ("D5", 1.5), ("F5", 0.5), ("E5", 1.0), ("D5", 1.0), ("C#5", 1.5), ("B4", 0.5), ("C#5", 1.0), ("E5", 1.0), (w3_c2, 4.0),
        ("F5", 1.5), ("E5", 0.5), ("D5", 1.0), ("A5", 1.0), (w4_c1, 4.0),
        ("F5", 1.5), ("E5", 0.5), ("D5", 1.0), ("Bb4", 1.0), ("A4", 1.5), ("D5", 0.5), ("C#5", 2.0), (w4_c_ret, 4.0, {"stop": "positive", "amp": 0.104}),
        ("Bb4", 2.0, {"stop": "principal", "amp": 0.112}), ("C#5", 1.15, {"stop": "principal", "amp": 0.098, "release": 0.15, "send": 0.22}), (None, 0.85),
    ]
    sec6_alto = [
        ("A4", 2.0), ("A4", 1.0), ("F4", 1.0), ("F4", 1.5), ("C4", 0.5), ("E4", 1.0), ("F4", 1.0), (w2_a1, 4.0),
        ("F4", 2.0), ("G4", 2.0), ("F4", 1.5), ("D4", 0.5), ("F4", 2.0), (w2_a2, 4.0),
        ("Bb4", 2.0), ("G4", 2.0), ("G4", 1.5), ("F4", 0.5), ("G4", 2.0), (w3_a1, 4.0),
        ("A4", 2.0), ("G4", 2.0), ("A4", 1.5), ("F4", 0.5), ("A4", 2.0), (w3_a2, 4.0),
        ("A4", 2.0, _w4a), ("F4", 1.0, _w4a), ("A4", 1.0, _w4a), (w4_a1, 4.0, _w4a),
        ("A4", 2.0, _w4a), ("G4", 2.0, _w4a), ("F4", 2.0, _w4a), ("E4", 2.0, _w4a), (w4_a_ret, 4.0, {"stop": "flute", "amp": 0.096}),
        ("G4", 2.0, {"stop": "positive", "amp": 0.104}), ("E4", 1.15, {"stop": "positive", "amp": 0.092, "release": 0.15, "send": 0.22}), (None, 0.85),
    ]
    sec6_tenor = [
        ("F4", 2.0), ("A3", 2.0), ("A3", 2.0), ("G3", 1.0), ("A3", 1.0), (one_way_slide("C4", D_P7, 0.6, 1.8, 4.0), 4.0),
        ("Bb3", 2.0), ("D4", 2.0), ("A3", 2.0), ("Bb3", 2.0), (one_way_slide("C4", BB_P9, 0.6, 1.8, 4.0), 4.0),
        ("D4", 2.0), ("D4", 2.0), ("Eb4", 2.0), ("Bb3", 2.0), (one_way_slide("B3", G_P5, 0.6, 1.8, 4.0), 4.0),
        ("F4", 2.0), ("B3", 2.0), ("D4", 2.0), ("E4", 2.0), (one_way_slide("C#4", A_P5, 0.6, 1.8, 4.0), 4.0),
        ("D4", 2.0, _w4t), ("D4", 2.0, _w4t), (one_way_slide("C4", D_P7, 0.6, 1.8, 4.0), 4.0, _w4t),
        ("D4", 2.0, _w4t), ("D4", 2.0, _w4t), ("D4", 2.0, _w4t), ("A3", 2.0, _w4t), (w4_t_ret, 4.0, {"stop": "flute", "amp": 0.092}),
        ("D4", 2.0, {"amp": 0.100}), ("A3", 1.15, {"amp": 0.088, "release": 0.15, "send": 0.22}), (None, 0.85),
    ]
    sec6_pedal = [
        (None, 48.0),
        ("D2", 2.0, {"amp": 0.116}), ("A1", 2.0, {"amp": 0.112}), ("D2", 4.0, {"amp": 0.124}),
        ("D2", 2.0, {"amp": 0.114}), ("G1", 2.0, {"amp": 0.112}), ("D2", 2.0, {"amp": 0.110}), ("A1", 2.0, {"amp": 0.110}),
        ("D2", 4.0, {"amp": 0.092}),
        ("G1", 2.0, {"amp": 0.094}), ("A1", 1.15, {"amp": 0.086, "release": 0.15, "send": 0.22}), (None, 0.85),
    ]
    with arc_level(APOTHEOSIS_ARC):
        with fx("eq", low_shelf=1.0, low_freq=175.0, mid_gain=0.6, mid_freq=1400.0, mid_q=0.75, high_shelf=-1.8, high_freq=4500.0):
            with fx("eq", mid_gain=-2.6, mid_freq=5500.0, mid_q=0.90):
                play_organ_poly(256.0, [
                    ("full", 0.133, -0.26, sec6_canto), ("principal", 0.124, +0.22, sec6_alto),
                    ("positive", 0.119, -0.10, sec6_tenor), ("pedal", 0.116, 0.0, sec6_pedal),
                ])

    # Section 7: Conclusio et Amen (Bars 83-90, Beats 328-360 — unified 3-beat Picardy suspension)
    s7_nost_c, s7_nost_a = one_way_slide("C5", D_P14, 0.6, 1.6, 4.0), one_way_slide("G4", D_P11, 0.6, 1.6, 4.0)
    play_organ_poly(328.0, [
        ("positive", 0.092, -0.22, [
            ("D5", 2.0, {"amp": 0.076}), ("Bb4", 2.0, {"amp": 0.076}), ("C5", 4.0, {"amp": 0.076}), (s7_nost_c, 4.0),
            ("D5", 1.40, {"amp": 0.084, "release": 0.15, "send": 0.22}), (None, 0.60), ("C#5", 2.0, {"amp": 0.074}),
            ("Bb4", 4.0, {"amp": 0.079}), ("A4", 2.0, {"amp": 0.083}), ("E5", 2.0, {"amp": 0.089}), ("D5", 3.0), ("F#5", 5.0),
        ]),
        ("flute", 0.088, +0.18, [
            ("F4", 2.0, {"amp": 0.074}), ("D4", 2.0, {"amp": 0.074}), ("F4", 2.0, {"amp": 0.074}), ("E4", 2.0, {"amp": 0.074}), (s7_nost_a, 4.0),
            ("F4", 1.40, {"amp": 0.080, "release": 0.15, "send": 0.22}), (None, 0.60), ("E4", 2.0, {"amp": 0.072}),
            ("G4", 4.0, {"amp": 0.077}), ("F4", 2.0, {"amp": 0.081}), ("G4", 2.0, {"amp": 0.086}), ("G4", 3.0), ("F#4", 5.0),
        ]),
        ("positive", 0.086, -0.08, [
            ("A3", 2.0, {"amp": 0.072}), ("Bb3", 2.0, {"amp": 0.072}), ("A3", 2.0, {"amp": 0.072}), ("G3", 2.0, {"amp": 0.072}),
            (one_way_slide("C4", D_P7, 0.6, 1.6, 4.0), 4.0), ("A3", 1.40, {"amp": 0.078, "release": 0.15, "send": 0.22}), (None, 0.60),
            ("A3", 2.0, {"amp": 0.070}), ("D4", 4.0, {"amp": 0.075}), ("C4", 2.0, {"amp": 0.079}), ("C#4", 2.0, {"amp": 0.084}), ("A3", 8.0),
        ]),
        ("pedal", 0.085, +0.06, [
            ("D3", 2.0, {"amp": 0.072}), ("G2", 2.0, {"amp": 0.072}), ("F2", 2.0, {"amp": 0.072}), ("C3", 2.0, {"amp": 0.072}),
            ("D3", 2.0), ("F3", 2.0), ("D3", 1.40, {"amp": 0.078, "release": 0.15, "send": 0.22}), (None, 0.60),
            ("A2", 2.0, {"amp": 0.070}), ("G2", 4.0, {"amp": 0.075}), ("F2", 2.0, {"amp": 0.079}), ("A2", 2.0, {"amp": 0.084}), ("D2", 8.0),
        ]),
    ])


def piano_1_thread():
    with _distant_piano_fx():
        with arc_level(CONTINUO_SWELL_ARC):
            _piano_1_thread_body()


def _piano_1_thread_body():
    if True:
        # Section 1 (Bars 1-16, Beats 0-64 — tacet Bars 11-14, una corda cadence Bars 15-16)
        _p1_uc = {"una_corda": True, "amp": 0.096}
        _p1_uc_lo = {"una_corda": True, "amp": 0.082}
        p1_s1_up = [
            ("D4", 1.5), ("E4", 0.5), ("F4", 1.0), ("D4", 1.0), ("E4", 1.5), ("F4", 0.5), ("G4", 1.0), ("E4", 1.0),
            ("F4", 1.0), ("G4", 0.5), ("A4", 0.5), ("Bb4", 1.0), ("A4", 1.0), ("A4", 2.0), ("F4", 1.0), ("A4", 1.0),
            ("B4", 1.5), ("G4", 0.5), ("A4", 2.0), ("F4", 1.5), ("A4", 0.5), ("B4", 2.0), ("A4", 2.0), ("Bb4", 1.5), ("G4", 0.5),
            ("A4", 3.1, {"pedal": 2.9}), (None, 0.9),
            (None, 24.0), ("A4", 2.0, _p1_uc), ("D5", 2.0, _p1_uc),
            ("E4", 2.0, _p1_uc), ("A4", 1.4, {**_p1_uc, "pedal": 1.3}), (None, 0.6),
        ]
        p1_s1_lo = [
            (None, 4.0), ("A3", 2.0), ("B3", 1.0), ("C#4", 1.0), ("D4", 2.0), ("C4", 2.0),
            ("E4", 2.0), ("F4", 2.0), ("D4", 3.0), ("C4", 1.0), ("D4", 1.0), ("A3", 1.0), ("G3", 2.0), ("A3", 2.0), ("D4", 2.0),
            ("D4", 2.0), ("C4", 1.4, {"pedal": 1.3}), (None, 0.6),
        ] + EXORDIUM_V4_TENOR[:4] + [
            (None, 16.0), ("A3", 2.0, _p1_uc_lo), ("D4", 2.0, _p1_uc_lo),
            ("A3", 1.0, _p1_uc_lo), ("C4", 1.0, _p1_uc_lo), ("D4", 1.4, {**_p1_uc_lo, "pedal": 1.3}), (None, 0.6),
        ]
        play_piano_poly(0.0, 1, [(0.145, p1_s1_up), (0.118, p1_s1_lo)], pedal_factor=0.75)

        # Section 2 (Bars 17-34, Beats 64-136)
        _dry18 = {"pedal": 0.0, "send": 0.18}
        p1_s2_up = [
            ("F5", 1.5), ("G5", 0.5), ("A5", 1.0), ("F5", 1.0), ("E5", 0.5), ("D5", 0.5), ("E5", 0.5), ("F5", 0.5), ("G5", 1.0), ("F5", 1.0),
            (None, 4.0), ("A5", 1.5), ("G5", 0.5), ("F5", 1.0), ("E5", 1.0), ("D5", 0.5), ("C5", 0.5), ("D5", 0.5), ("E5", 0.5),
            ("F5", 1.0), ("C5", 1.0), (None, 4.0), ("F5", 1.0), ("E5", 0.5), ("F5", 0.5), ("G5", 1.0), ("E5", 1.0),
            ("F5", 1.5), ("D5", 0.5), ("C5", 1.4, _dry18), (None, 0.6),
            ("F5", 1.5), ("D5", 0.5), ("E5", 1.0), ("F5", 1.5), ("G5", 0.5), ("A5", 1.0), ("F5", 1.0), ("G5", 2.0), ("F5", 2.0), ("D5", 2.0),
            (None, 12.0), ("F5", 1.5), ("D5", 0.5), ("E5", 1.0), ("C5", 1.0), ("D5", 1.5), ("C5", 0.5), ("A4", 1.0), ("C5", 1.0),
            ("D5", 1.0), ("C5", 0.5), ("Bb4", 0.5), ("A4", 1.0), ("G4", 1.0), ("A4", 1.5), ("G4", 0.5), ("F#4", 2.0),
        ]
        p1_s2_lo = [
            ("D4", 1.5), ("C4", 0.5), ("F4", 1.0), ("D4", 1.0), ("C4", 2.0), ("D4", 2.0), (None, 4.0),
            ("F4", 1.5), ("E4", 0.5), ("D4", 1.0), ("C4", 1.0), ("Bb3", 2.0), ("C4", 2.0), (None, 4.0),
            ("D4", 2.0), ("C4", 2.0), ("Bb3", 2.0), ("A3", 1.4, _dry18), (None, 0.6),
            ("D4", 2.0), ("C4", 1.0), ("F4", 2.0), ("F4", 1.0), ("G4", 2.0), ("F4", 4.0), (None, 12.0),
            ("Bb3", 4.0), ("F3", 4.0), ("Bb3", 2.0), ("D4", 2.0), ("C#4", 2.0), ("D4", 2.0),
        ]
        play_piano_poly(64.0, 1, [(0.158, p1_s2_up), (0.125, p1_s2_lo)], pedal_factor=0.65)

        # Section 3 (Bars 35-46, Beats 136-184)
        p1_s3_up = [
            ("D5", 0.5), ("C5", 0.5), ("D5", 0.5), ("E5", 0.5), ("F5", 1.0), ("D5", 1.0), ("E5", 0.5), ("D5", 0.5), ("E5", 0.5), ("F5", 0.5), ("G5", 1.0), ("E5", 1.0),
            ("F5", 0.5), ("E5", 0.5), ("D5", 0.5), ("C5", 0.5), ("Bb4", 1.0), ("D5", 1.0), ("C#5", 0.5), ("B4", 0.5), ("C#5", 0.5), ("D5", 0.5), ("E5", 1.0), ("C#5", 1.0),
            ("D5", 1.0), ("A4", 0.5), ("B4", 0.5), ("C5", 1.0), ("D5", 1.0), ("E5", 1.0), ("D5", 0.5), ("C5", 0.5), ("B4", 1.0), ("A4", 1.0),
        ]
        p1_s3_lo = [
            ("F4", 2.0), ("A4", 2.0), ("G4", 2.0), ("C4", 2.0), ("D4", 2.0), ("F4", 2.0),
            ("E4", 2.0), ("A3", 2.0), ("F4", 2.0), ("E4", 2.0), ("D4", 2.0), ("C#4", 2.0),
        ]
        play_piano_poly(136.0, 1, [(0.148, p1_s3_up), (0.118, p1_s3_lo)], pedal_factor=0.60)
        play_piano_poly(180.0, 1, [(0.114, [("A4", 1.5), ("C5", 0.5), ("C5", 1.55, {"pedal": 1.40}), (None, 0.45)])], una_corda=True, pedal_factor=0.75)

        # Section 4 (Bars 47-48, Beats 184-192 — sympathetic F_D resonance + tender una corda Picardy arrival)
        goto(184.02)
        play_sympathetic_capture([D_P10, D_P14], beats=6.2, amp=0.072, pan=-0.38, attack=1.8, harmonics=(1, 2), send=0.38, advance=False)
        goto(190.20)
        play_piano_chord(["A4", "D5"], amp=0.112, dur=1.60, piano_id=1, pedal=2.4, roll=0.04, una_corda=True, send=0.34, advance=False)

        # Section 5b (Bars 57-64, Beats 224-256 — oud body + echo, Wave Ia F_G slide)
        p1_s5b_s1 = one_way_slide("C5", G_P11, 0.6, 1.5, 4.0)
        p1_s5b_up = [
            ("A4", 1.0), ("C5", 1.0), ("B4", 1.0), ("C5", 1.0), ("D5", 1.5), ("F5", 0.5), ("E5", 1.0), ("D5", 1.0),
            (p1_s5b_s1, 4.0, {"pedal": 3.6}), ("Bb4", 1.5), ("G4", 0.5), ("A4", 2.0),
            ("F5", 1.5), ("D5", 0.5), ("G5", 1.5), ("E5", 0.5), ("E5", 1.5), ("C#5", 0.5), ("D5", 2.0),
            ("D5", 2.0), ("A4", 2.0), ("D5", 1.5), ("Bb4", 0.5), ("A4", 2.0),
        ]
        goto(224.0)
        with fx("body", profile="oud", mix=0.52):
            with fx("echo", phase=0.375, decay=1.6, mix=0.26):
                with fx("level", amp=0.89):
                    play_piano_poly(224.0, 1, [(0.158, p1_s5b_up)], pedal_factor=0.75)

        # Section 6 (Bars 65-82, Beats 256-328 — Wave IV + Bar 81 secco return)
        _p1_w4_lo = {"amp": 0.108}
        p1_s6_up = [
            ("D5", 1.5), ("F5", 0.5), ("E5", 1.0), ("D5", 1.0), ("C5", 1.5), ("A4", 0.5), ("B4", 1.0), ("C5", 1.0), ("D5", 2.0), ("A4", 2.0),
            ("D5", 1.5), ("C5", 0.5), ("Bb4", 1.0), ("D5", 1.0), ("C5", 1.5), ("Bb4", 0.5), ("A4", 1.0), ("D5", 1.0), ("D5", 2.0), ("A4", 2.0),
            ("G5", 1.5), ("F5", 0.5), ("D5", 1.0), ("Bb4", 1.0), ("C5", 1.5), ("D5", 0.5), ("Eb5", 1.0), ("D5", 1.0), ("D5", 2.0), ("A4", 2.0),
            ("D5", 1.5), ("F5", 0.5), ("E5", 1.0), ("D5", 1.0), ("C#5", 1.5), ("B4", 0.5), ("C#5", 1.0), ("E5", 1.0), ("E5", 2.0), ("A4", 2.0),
            ("F5", 1.5), ("E5", 0.5), ("D5", 1.0), ("A5", 1.0), (one_way_slide("C#5", D_P15, 0.6, 1.8, 4.0), 4.0, {"pedal": 3.6}),
            ("F5", 1.5), ("E5", 0.5), ("D5", 1.0), ("Bb4", 1.0), ("A4", 1.5), ("D5", 0.5), ("C#5", 1.5), ("A4", 0.5),
            (None, 2.5), ("C5", 1.5, {"secco": True, "pedal": 0.0, "amp": 0.165}),
            ("Bb4", 1.5, {"amp": 0.148}), ("D5", 0.5, {"amp": 0.142}), ("C#5", 1.15, {"amp": 0.132, "pedal": 0.0, "send": 0.18}), (None, 0.85),
        ]
        p1_s6_lo = [
            ("A3", 2.0), ("D4", 2.0), ("F4", 2.0), ("E4", 2.0), ("D4", 2.0), ("A3", 2.0),
            ("Bb3", 2.0), ("G3", 2.0), ("F3", 2.0), ("Bb3", 2.0), ("D4", 2.0), ("A3", 2.0),
            ("G3", 2.0), ("Bb3", 2.0), ("Eb4", 2.0), ("D4", 2.0), ("D4", 2.0), ("G3", 2.0),
            ("A3", 2.0), ("B3", 2.0), ("A3", 2.0), ("C#4", 2.0), ("A3", 2.0), ("E3", 2.0),
            ("D4", 2.0, _p1_w4_lo), ("F4", 2.0, _p1_w4_lo), ("D4", 2.0, _p1_w4_lo), ("A3", 2.0, _p1_w4_lo),
            ("D4", 2.0, _p1_w4_lo), ("G3", 2.0, _p1_w4_lo), ("A3", 2.0, _p1_w4_lo), ("A3", 2.0, _p1_w4_lo),
            ("D4", 2.0, _p1_w4_lo), ("A3", 2.0, _p1_w4_lo),
            ("G3", 2.0, {"amp": 0.118}), ("A3", 1.15, {"amp": 0.108, "pedal": 0.0, "send": 0.18}), (None, 0.85),
        ]
        with arc_level(APOTHEOSIS_ARC):
            play_piano_poly(256.0, 1, [(0.175, p1_s6_up), (0.130, p1_s6_lo)], pedal_factor=0.80)

        # Section 7 (Bars 83-90, Beats 328-360)
        p1_s7_up = [
            ("D5", 1.5, {"amp": 0.120}), ("F5", 0.5, {"amp": 0.116}), ("Bb4", 1.5, {"amp": 0.120}), ("G4", 0.5, {"amp": 0.116}),
            ("A4", 1.5, {"amp": 0.120}), ("C5", 0.5, {"amp": 0.116}), ("E5", 1.0, {"amp": 0.120}), ("C5", 1.0, {"amp": 0.116}),
            ("D5", 2.0), ("A4", 2.0), ("D5", 1.40, _dry18), (None, 0.60), ("C#5", 2.0, {"amp": 0.118}),
            ("Bb4", 2.0, {"amp": 0.124}), ("D5", 2.0, {"amp": 0.130}), ("C5", 2.0, {"amp": 0.136}), ("E5", 2.0, {"amp": 0.140}),
            ("D5", 3.0), ("F#5", 5.0),
        ]
        p1_s7_lo = [
            ("F4", 2.0, {"amp": 0.096}), ("D4", 2.0, {"amp": 0.096}), ("F4", 2.0, {"amp": 0.096}), ("E4", 2.0, {"amp": 0.096}),
            ("D4", 2.0), ("A3", 2.0), ("F4", 1.40, _dry18), (None, 0.60), ("E4", 2.0, {"amp": 0.096}),
            ("G4", 4.0, {"amp": 0.100}), ("F4", 2.0, {"amp": 0.106}), ("E4", 2.0, {"amp": 0.110}), ("A4", 8.0),
        ]
        play_piano_poly(328.0, 1, [(0.142, p1_s7_up), (0.112, p1_s7_lo)], una_corda=True, pedal_factor=0.85)


def piano_2_thread():
    with _distant_piano_fx():
        with arc_level(CONTINUO_SWELL_ARC):
            _piano_2_thread_body()


def _piano_2_thread_body():
    if True:
        # Section 1 (Bars 1-16, Beats 0-64 — una corda chamber continuo on Bars 11-16)
        def _p2_uc(items: Sequence[tuple], amp_v: float) -> list[tuple]:
            return [
                it if it[0] is None else (it[0], it[1], {**(it[2] if len(it) > 2 and isinstance(it[2], dict) else {}), "una_corda": True, "amp": amp_v})
                for it in items
            ]

        p2_s1_up = [
            (None, 2.0), ("A4", 1.5), ("B4", 0.5), ("C5", 1.0), ("A4", 1.0), ("B4", 1.5), ("C5", 0.5), ("D5", 1.0), ("B4", 1.0),
            ("C5", 1.5), ("D5", 0.5), ("C5", 1.5), ("A4", 0.5), ("F4", 2.0), ("D4", 2.0), ("C4", 1.5), ("A3", 0.5),
            ("D4", 2.0), ("G4", 1.5), ("D4", 0.5), ("F4", 1.5), ("D4", 0.5), ("G4", 2.0), ("E4", 3.1, {"pedal": 2.9}), (None, 0.9),
        ] + EXORDIUM_DIM_SOUTH[:7] + _p2_uc(
            EXORDIUM_DIM_SOUTH[7:] + [("E4", 2.0), ("D4", 1.4, {"pedal": 1.3}), (None, 0.6)], 0.104,
        )
        p2_s1_lo = [
            (None, 6.0), ("D3", 2.0), ("G3", 2.0), ("C3", 2.0), ("A2", 2.0), ("D3", 2.0), (None, 2.0), ("A2", 2.0),
            ("D3", 2.0), ("G2", 2.0), ("F3", 2.0), ("G3", 2.0), ("A2", 3.1, {"pedal": 2.9}), (None, 0.9),
        ] + _p2_uc(
            EXORDIUM_V5_BASS + [("A2", 2.0), ("D3", 1.4, {"pedal": 1.3}), (None, 0.6)], 0.088,
        )
        play_piano_poly(0.0, 2, [(0.145, p2_s1_up), (0.118, p2_s1_lo)], pedal_factor=0.75)

        # Section 2 (Bars 17-34, Beats 64-136)
        _dry18, _sec = {"pedal": 0.0, "send": 0.18}, {"secco": True, "pedal": 0.0}
        p2_s2_up = [
            (None, 4.0), ("D5", 1.5), ("E5", 0.5), ("F5", 1.0), ("D5", 1.0), ("C5", 0.5), ("B4", 0.5), ("C5", 0.5), ("D5", 0.5), ("E5", 1.0), ("C#5", 1.0),
            (None, 4.0), ("F5", 1.5), ("E5", 0.5), ("C5", 1.0), ("A4", 1.0), ("C5", 0.5), ("D5", 0.5), ("E5", 0.5), ("C5", 0.5), ("D5", 1.0), ("A4", 1.0),
            (None, 4.0), ("Bb4", 1.5), ("G4", 0.5), ("E4", 1.4, _dry18), (None, 0.6),
            (None, 12.0), ("D5", 1.5), ("F5", 0.5), ("E5", 1.0), ("F5", 1.5), ("D5", 0.5), ("A4", 1.0), ("C5", 1.0), ("G4", 2.0), ("F4", 2.0),
            ("E4", 1.5, _sec), (None, 0.5), ("D5", 2.0), ("Bb4", 2.0), ("C5", 2.0), ("F4", 2.0),
            ("F4", 1.0), ("Bb4", 0.5), ("D5", 0.5), ("A4", 0.5), ("G4", 0.5), ("F4", 1.0), ("E4", 1.0), ("D4", 3.0),
        ]
        p2_s2_lo = [
            (None, 4.0), ("Bb3", 2.0), ("A3", 2.0), ("G3", 2.0), ("A3", 2.0), (None, 4.0), ("D4", 2.0), ("A3", 2.0), ("G3", 2.0), ("A3", 2.0),
            (None, 4.0), ("G3", 2.0), ("A2", 1.4, _dry18), (None, 0.6),
            (None, 12.0), ("D3", 2.0), ("C3", 1.0), ("Bb2", 2.0), ("F2", 1.0), ("C3", 2.0), ("D3", 2.0), ("A2", 1.5, _sec), (None, 0.5),
            ("Bb2", 4.0), ("F2", 4.0), ("Bb2", 2.0), ("G2", 2.0), ("A2", 2.0), ("D3", 2.0),
        ]
        play_piano_poly(64.0, 2, [(0.154, p2_s2_up), (0.122, p2_s2_lo)], pedal_factor=0.65)

        # Section 3 (Bars 35-46, Beats 136-184)
        p2_s3_up = [
            (None, 0.5), ("A4", 1.0), ("G4", 1.0), ("F4", 1.0), ("E4", 0.5), (None, 0.5), ("G4", 1.0), ("F4", 1.0), ("E4", 1.0), ("D4", 0.5),
            (None, 0.5), ("F4", 1.0), ("E4", 1.0), ("D4", 1.0), ("C#4", 0.5), ("D4", 1.5), ("E4", 0.5), ("F4", 1.0), ("E4", 1.0),
            ("F4", 1.0), ("G4", 0.5), ("A4", 0.5), ("G4", 1.0), ("F4", 1.0), ("E4", 1.5), ("D4", 0.5), ("E4", 2.0),
        ]
        p2_s3_lo = [
            ("D3", 2.0), ("F3", 2.0), ("C3", 2.0), ("E3", 2.0), ("Bb2", 2.0), ("D3", 2.0),
            ("A2", 2.0), ("C#3", 2.0), ("D3", 2.0), ("F3", 2.0), ("A2", 4.0),
        ]
        play_piano_poly(136.0, 2, [(0.142, p2_s3_up), (0.118, p2_s3_lo)], pedal_factor=0.60)
        play_piano_poly(178.0, 2, [(0.110, [("D4", 2.0), ("F4", 2.0), ("G4", 1.55, {"pedal": 1.40}), (None, 0.45)])], una_corda=True, pedal_factor=0.75)

        # Section 4 (Bars 47-48, Beats 184-192 — sympathetic F_D resonance + tender una corda Picardy arrival)
        goto(184.04)
        play_sympathetic_capture([D_P5, D_P7, D_P11], beats=6.2, amp=0.072, pan=+0.38, attack=1.8, harmonics=(1, 2), send=0.38, advance=False)
        goto(190.22)
        play_piano_chord(["D3", "F#4"], amp=0.108, dur=1.60, piano_id=2, pedal=2.4, roll=0.04, una_corda=True, send=0.34, advance=False)

        # Section 5b (Bars 57-64, Beats 224-256 — viola body + echo, Wave Ia F_G slide)
        p2_s5b_s1 = one_way_slide("F4", G_P7, 0.6, 1.5, 4.0)
        p2_s5b_up = [
            ("F4", 1.0), ("A4", 1.0), ("G4", 1.0), ("A4", 1.0), ("F4", 1.5), ("D4", 0.5), ("A4", 1.0), ("F4", 1.0),
            (p2_s5b_s1, 4.0, {"pedal": 3.6}), ("G4", 2.0), ("E4", 2.0), ("D5", 2.0), ("E5", 2.0), ("C#5", 2.0), ("A4", 2.0),
            ("F4", 2.0), ("A4", 2.0), ("F4", 2.0), ("E4", 2.0),
        ]
        goto(224.0)
        with fx("body", profile="viola", mix=0.52):
            with fx("echo", phase=0.3333, decay=1.6, mix=0.26):
                with fx("level", amp=0.89):
                    play_piano_poly(224.0, 2, [(0.152, p2_s5b_up)], pedal_factor=0.75)

        # Section 6 (Bars 65-82, Beats 256-328 — Wave IV + Bar 81 secco return)
        _p2_w4_lo = {"amp": 0.108}
        p2_s6_up = [
            ("A4", 2.0), ("F4", 2.0), ("F4", 1.5), ("C4", 0.5), ("E4", 1.0), ("F4", 1.0), ("A4", 2.0), ("D4", 2.0),
            ("F4", 2.0), ("G4", 2.0), ("F4", 1.5), ("D4", 0.5), ("F4", 2.0), ("F4", 2.0), ("D4", 2.0),
            ("Bb4", 2.0), ("G4", 2.0), ("G4", 1.5), ("F4", 0.5), ("G4", 2.0), ("G4", 2.0), ("D4", 2.0),
            ("A4", 2.0), ("G4", 2.0), ("A4", 1.5), ("F4", 0.5), ("A4", 2.0), ("A4", 2.0), ("E4", 2.0),
            ("A4", 2.0), ("F4", 1.0), ("A4", 1.0), (one_way_slide("Bb4", D_P13, 0.6, 1.8, 4.0), 4.0, {"pedal": 3.6}),
            ("A4", 2.0), ("G4", 2.0), ("F4", 2.0), ("E4", 2.0),
            (None, 2.5), ("G4", 1.5, {"secco": True, "pedal": 0.0, "amp": 0.158}),
            ("G4", 2.0, {"amp": 0.145}), ("E4", 1.15, {"amp": 0.130, "pedal": 0.0, "send": 0.18}), (None, 0.85),
        ]
        p2_s6_lo = [
            ("D3", 4.0), ("F3", 2.0), ("C3", 2.0), ("D3", 2.0), ("A2", 2.0), ("Bb2", 4.0), ("D3", 2.0), ("Bb2", 2.0), ("Bb2", 2.0), ("F2", 2.0),
            ("G2", 4.0), ("C3", 2.0), ("G2", 2.0), ("G2", 2.0), ("D3", 2.0), ("D3", 2.0), ("E3", 2.0), ("D3", 2.0), ("A2", 2.0), ("A2", 2.0), ("E3", 2.0),
            ("D3", 2.0, _p2_w4_lo), ("A2", 2.0, _p2_w4_lo), ("D3", 2.0, _p2_w4_lo), ("A2", 2.0, _p2_w4_lo),
            ("D3", 2.0, _p2_w4_lo), ("G2", 2.0, _p2_w4_lo), ("D3", 2.0, _p2_w4_lo), ("A2", 2.0, _p2_w4_lo),
            ("D3", 2.0, _p2_w4_lo), ("A2", 2.0, _p2_w4_lo),
            ("G2", 2.0, {"amp": 0.118}), ("A2", 1.15, {"amp": 0.108, "pedal": 0.0, "send": 0.18}), (None, 0.85),
        ]
        with arc_level(APOTHEOSIS_ARC):
            play_piano_poly(256.0, 2, [(0.171, p2_s6_up), (0.130, p2_s6_lo)], pedal_factor=0.80)

        # Section 7 (Bars 83-90, Beats 328-360)
        p2_s7_up = [
            ("A4", 2.0, {"amp": 0.118}), ("G4", 2.0, {"amp": 0.118}), ("F4", 2.0, {"amp": 0.118}), ("G4", 2.0, {"amp": 0.118}),
            ("F4", 2.0), ("D4", 2.0), ("F4", 1.40, _dry18), (None, 0.60), ("A4", 2.0, {"amp": 0.116}),
            ("G4", 4.0, {"amp": 0.122}), ("F4", 2.0, {"amp": 0.130}), ("A4", 2.0, {"amp": 0.135}), ("A4", 3.0), ("D5", 5.0),
        ]
        p2_s7_lo = [
            ("D3", 2.0, {"amp": 0.096}), ("G2", 2.0, {"amp": 0.096}), ("F2", 2.0, {"amp": 0.096}), ("C3", 2.0, {"amp": 0.096}),
            ("D3", 2.0), ("F3", 2.0), ("D3", 1.40, _dry18), (None, 0.60), ("A2", 2.0, {"amp": 0.096}),
            ("G2", 4.0, {"amp": 0.100}), ("F2", 2.0, {"amp": 0.106}), ("A2", 2.0, {"amp": 0.110}), ("D3", 8.0),
        ]
        play_piano_poly(328.0, 2, [(0.138, p2_s7_up), (0.112, p2_s7_lo)], una_corda=True, pedal_factor=0.85)


def spectral_ground_thread():
    goto(0.32)
    play_sub_fundamental(21.5, f0=F_D, amp=0.055, attack=2.5, release=2.5, pan=0.0, advance=True)
    goto(136.32)
    play_sub_fundamental(23.5, f0=F_D, amp=0.058, attack=2.2, release=2.5, pan=0.0, advance=True)
    goto(184.32)
    play_sub_fundamental(6.2, f0=F_D, amp=0.066, attack=1.4, release=1.1, pan=0.0, advance=False)
    play_piano_resonance(F_D, beats=7.20, amp=0.054, attack=1.4, partials=(5, 7, 10, 11, 14), advance=True)
    goto(192.32)
    play_piano_resonance(F_D, beats=9.5, amp=0.045, attack=2.0, partials=(5, 7, 11, 13, 14), piano_id=1, advance=True)
    goto(216.32)
    play_piano_resonance(F_A, beats=3.6, amp=0.044, attack=1.0, partials=(5, 7, 9, 11), piano_id=2, advance=True)
    for b, f0, dur, sub_a, res_a, rel, pan, parts in (
        (232.32, F_G,  3.6, 0.066, 0.052, 1.2, -0.10, (5, 7, 9, 11)),
        (248.32, F_D,  3.6, 0.068, 0.054, 1.2, +0.10, (5, 7, 10, 11, 14)),
        (264.32, F_D,  3.6, 0.070, 0.056, 1.2, -0.15, (5, 7, 10, 11, 14)),
        (276.32, F_BB, 3.6, 0.070, 0.056, 1.2, +0.15, (6, 8, 9, 12, 14)),
        (288.32, F_G,  3.6, 0.072, 0.058, 1.2, -0.18, (5, 7, 9, 10, 11)),
        (300.32, F_A,  3.6, 0.074, 0.060, 1.2, +0.18, (5, 7, 9, 10, 11)),
        (308.32, F_D,  3.8, 0.078, 0.064, 1.4,  0.00, (5, 7, 10, 11, 13, 14, 15)),
        (320.32, F_D,  3.8, 0.076, 0.062, 1.4,  0.00, (5, 7, 10, 11, 14)),
    ):
        goto(b)
        play_sub_fundamental(dur, f0=f0, amp=sub_a, attack=0.9, release=rel, pan=pan, advance=False)
        play_piano_resonance(f0, beats=dur, amp=res_a, attack=0.9, partials=parts, advance=True)
    goto(352.32)
    play_sub_fundamental(7.5, f0=F_D, amp=0.068, attack=1.8, release=3.2, fifth_amp=0.0, pan=0.0, advance=False)
    # Sympathetic major-triad halo blooming on the Picardy resolution (Beat 355)
    goto(355.02)
    play_sympathetic_capture(["D4", "F#4", "A4"], beats=4.8, amp=0.056, pan=0.0, attack=1.1, harmonics=(1, 2), send=0.38, advance=True)


def percussion_thread():
    # Section 1: Escapement (Bars 1-7) & Timpani cadences
    goto(0.0)
    with _wooden_horologium_perc_fx():
        with fx("level", amp=0.90):
            for _ in range(7):
                play_rope_snare(amp=0.13, style="tabor", pan=-0.22, cutoff=3300.0, send=0.20); sleep(1.0)
                play_wood_perc(amp=0.095, style="woodblock", pan=+0.16, cutoff=3100.0, send=0.16); sleep(1.0)
                play_wood_perc(amp=0.088, style="claves_lo", pan=-0.16, cutoff=2900.0, send=0.16); sleep(1.0)
                play_wood_perc(amp=0.095, style="woodblock_lo", pan=+0.18, cutoff=3000.0, send=0.16); sleep(1.0)
    goto(28.02); play_timpani("A2", amp=0.15, dur=2.2, vel="p", pan=-0.16)
    goto(62.02); play_timpani("D2", amp=0.14, dur=1.2, vel="p", pan=-0.16)

    # Section 2: Processional frame drum & tabor (Bars 17-22, 33-34)
    goto(64.0)
    with _wooden_horologium_perc_fx():
        for _ in range(6):
            play_frame_drum(amp=0.15, style="open", size="large", pan=-0.20, cutoff=3400.0, send=0.22); sleep(1.5)
            play_rope_snare(amp=0.125, style="tabor", pan=+0.20, cutoff=3200.0, send=0.20); sleep(0.5)
            play_frame_drum(amp=0.13, style="muted", size="small", pan=-0.18, cutoff=3200.0, send=0.20); sleep(1.0)
            play_wood_perc(amp=0.105, style="slit_lo", pan=+0.14, cutoff=2900.0, send=0.18); sleep(1.0)
    goto(124.02); play_timpani("F2", amp=0.18, dur=3.8, vel="p", pan=-0.16)
    goto(128.0)
    with _wooden_horologium_perc_fx():
        for _ in range(2):
            play_rope_snare(amp=0.135, style="tabor", pan=-0.22, cutoff=3300.0, send=0.20); sleep(2.0)
            play_frame_drum(amp=0.14, style="open", size="large", pan=+0.18, cutoff=3400.0, send=0.22); sleep(2.0)

    # Section 3: Clockwork escapement & wind-down (Bars 35-46)
    goto(136.0)
    with _wooden_horologium_perc_fx():
        with fx("level", amp=0.94):
            for _ in range(6):
                play_wood_perc(amp=0.095, style="woodblock", pan=+0.16, cutoff=3100.0, send=0.15); sleep(2.0)
                play_wood_perc(amp=0.088, style="claves_lo", pan=-0.16, cutoff=2850.0, send=0.15); sleep(1.0)
                play_rope_snare(amp=0.105, style="tabor", pan=-0.20, cutoff=3200.0, send=0.18); sleep(1.0)
        goto(160.0)
        with fx("level", amp=0.74):
            for _ in range(4):
                play_rope_snare(amp=0.12, style="tabor", pan=-0.22, cutoff=3200.0, send=0.20); sleep(1.0)
                play_wood_perc(amp=0.092, style="woodblock", pan=+0.16, cutoff=3000.0, send=0.16); sleep(1.0)
                play_wood_perc(amp=0.085, style="claves_lo", pan=-0.16, cutoff=2850.0, send=0.16); sleep(1.0)
                play_wood_perc(amp=0.092, style="woodblock_lo", pan=+0.18, cutoff=2950.0, send=0.16); sleep(1.0)
        goto(176.0)
        with fx("level", amp=0.86):
            play_rope_snare(amp=0.092, style="tabor", pan=-0.22, cutoff=3100.0, send=0.20); sleep(2.0)
            play_wood_perc(amp=0.070, style="claves_lo", pan=-0.16, cutoff=2800.0, send=0.18); sleep(2.0)
            play_wood_perc(amp=0.054, style="woodblock_lo", pan=+0.18, cutoff=2900.0, send=0.20)

    # Section 4: Swell & bowed brake drum (Bars 47-48)
    goto(184.02); play_cymbal(amp=0.11, style="swell_med", dur=5.5, pan=+0.24, cutoff=3800.0)
    goto(185.02); play_iron_perc(amp=0.09, style="brake_bow_1", dur=5.5, pan=-0.22, cutoff=3400.0, send=0.38)

    # Section 5b: Echoed drum/wood pulse (Bars 57-64)
    goto(224.0)
    with fx("lpf", cutoff=3500.0, slope=24):
        with fx("echo", phase=0.25, decay=1.30, mix=0.30):
            with fx("body", profile="guitar", mix=0.32):
                for bar_i in range(8):
                    if bar_i in (0, 2, 4):
                        play_timpani("D2" if bar_i != 2 else "G2", amp=0.19, dur=3.5, vel="p", pan=-0.16)
                    play_frame_drum(amp=0.14, style="open", size="large", pan=-0.20, cutoff=3400.0); sleep(2.0)
                    play_rope_snare(amp=0.125, style="tabor", pan=+0.20, cutoff=3200.0); sleep(1.0)
                    play_wood_perc(amp=0.095, style="woodblock", pan=+0.14, cutoff=3000.0); sleep(1.0)

    # Section 6 & 7: Apotheosis & Conclusio orchestral percussion
    goto(256.02); play_timpani("D2", amp=0.22, dur=4.0, vel="mf", pan=-0.16)
    goto(268.02); play_tam_tam(amp=0.15, style="hit", vel="p", dur=6.0, pan=+0.18, cutoff=4200.0)
    goto(280.02); play_timpani("G2", amp=0.23, dur=4.0, vel="mf", pan=-0.16)
    goto(288.02); play_iron_perc(amp=0.095, style="brake_bow_2", dur=4.0, pan=+0.24, cutoff=3400.0, send=0.38)
    goto(300.0); play_timpani_roll("A2", dur=4.0, vel="p", amp=[(0.0, 0.10), (4.0, 0.24)], pan=-0.16, advance=False)
    goto(304.02)
    play_bass_drum(amp=0.24, style="deep", vel="mf", dur=5.5, release=2.0, pan=-0.10)
    play_tam_tam(amp=0.20, style="hit", vel="mf", dur=7.0, release=2.8, pan=+0.18, cutoff=4200.0)
    # Bar 81-82 ghostly horologium escapement re-entry as temperament returns (Beats 322-326)
    goto(322.0)
    with _wooden_horologium_perc_fx():
        play_wood_perc(amp=0.072, style="woodblock", pan=+0.18, cutoff=3100.0, send=0.18); sleep(1.0)
        play_wood_perc(amp=0.076, style="claves_lo", pan=-0.18, cutoff=2900.0, send=0.18); sleep(1.0)
        play_wood_perc(amp=0.082, style="woodblock_lo", pan=+0.20, cutoff=3000.0, send=0.18); sleep(1.0)
        play_rope_snare(amp=0.088, style="tabor", pan=-0.22, cutoff=3200.0, send=0.20)
        play_wood_perc(amp=0.070, style="claves_lo", pan=+0.16, cutoff=2850.0, send=0.16); sleep(1.0)
        play_wood_perc(amp=0.062, style="woodblock", pan=+0.18, cutoff=2950.0, send=0.18)
    goto(328.02); play_timpani("D2", amp=0.10, dur=3.0, vel="pp", pan=-0.16)
    goto(352.02)
    play_timpani("D2", amp=0.18, dur=5.0, vel="p", pan=-0.16)
    play_bass_drum(amp=0.15, style="deep", vel="pp", dur=6.5, release=2.8, pan=-0.10)


def horologium_chimes_thread():
    """Venetian astronomical-clock carillon (hand chimes + soft vibraphone) and bowed celestial harmonics."""
    with _bronze_horologium_fx():
        # Section 1a: Intrada quarter-hour chimes marking the 4 ricercar entries & cadence (Bars 1-8)
        for b, note, amp, pan, dur in (
            (0.02, "D5", 0.072, -0.30, 3.6), (4.02, "A4", 0.070, +0.30, 3.6),
            (8.02, "D5", 0.074, -0.28, 3.6), (12.02, "A5", 0.064, +0.28, 3.6),
            (16.02, "F5", 0.062, -0.24, 3.4), (20.02, "D5", 0.064, +0.24, 3.4),
            (24.02, "F5", 0.064, -0.24, 3.4), (28.02, "E5", 0.066, -0.22, 2.8),
            (30.02, "A5", 0.062, +0.22, 2.4), (62.02, "D5", 0.066, 0.00, 3.2),
        ):
            goto(b)
            play_hand_chime(note, amp=amp, dur=dur, pan=pan, cutoff=3400.0, send=0.34)

        # Section 2a: Canzona instrumental antiphonal celesta-warm vibraphone sparkles (Bars 17-24)
        for b, note, amp, pan, dur in (
            (64.02, "D5", 0.090, -0.34, 2.2), (66.02, "F5", 0.086, -0.30, 2.0),
            (68.02, "D5", 0.088, +0.34, 2.2), (70.02, "F5", 0.084, +0.30, 2.0),
            (72.02, "C5", 0.086, -0.34, 2.2), (74.02, "E5", 0.084, -0.30, 2.0),
            (76.02, "D5", 0.086, +0.34, 2.4), (80.02, "F5", 0.090, -0.34, 2.2),
            (82.02, "A5", 0.084, -0.30, 2.0), (84.02, "C5", 0.088, +0.34, 2.2),
            (86.02, "D5", 0.086, +0.30, 2.0), (88.02, "F5", 0.088, -0.34, 2.2),
            (92.02, "D5", 0.084, +0.28, 2.0),
        ):
            goto(b)
            play_vibraphone(note, amp=amp, dur=dur, vel="p", pan=pan, cutoff=3200.0, send=0.32)
        goto(94.02)
        play_hand_chime("A4", amp=0.070, dur=2.2, pan=0.0, cutoff=3400.0, send=0.34)
        goto(124.02)
        play_hand_chime("F5", amp=0.068, dur=3.2, pan=-0.22, cutoff=3400.0, send=0.34)
        goto(134.02)
        play_hand_chime("D5", amp=0.070, dur=2.6, pan=+0.22, cutoff=3400.0, send=0.34)

        # Section 3a: Horologium Venetian astronomical-clock carillon (Bars 35-40, Beats 136-160)
        horo_bars = [
            (136.0, "D5", "A5", "F5", "D5"),
            (140.0, "E5", "G5", "C5", "E5"),
            (144.0, "F5", "D5", "Bb4", "F5"),
            (148.0, "E5", "C#5", "A4", "E5"),
            (152.0, "F5", "A5", "D5", "A4"),
            (156.0, "E5", "A5", "C#5", None),
        ]
        for b0, ch1, vb1, ch2, vb2 in horo_bars:
            goto(b0 + 0.02)
            play_hand_chime(ch1, amp=0.082, dur=2.6, pan=-0.30, cutoff=3500.0, send=0.32)
            play_vibraphone(vb1, amp=0.084, dur=2.2, vel="p", pan=+0.26, cutoff=3200.0, send=0.28)
            goto(b0 + 2.02)
            play_hand_chime(ch2, amp=0.078, dur=2.4, pan=+0.30, cutoff=3500.0, send=0.32)
            if vb2 is not None:
                goto(b0 + 3.02)
                play_vibraphone(vb2, amp=0.080, dur=1.8, vel="p", pan=-0.24, cutoff=3150.0, send=0.28)

        # Section 3b (quiet pendulum whispers under T+B duet) & 3c (decelerating clock-bell tolls)
        for b, note, amp, pan, dur in (
            (160.02, "A5", 0.056, -0.26, 3.4), (168.02, "F5", 0.056, +0.26, 3.4),
            (174.02, "E5", 0.056, 0.00, 2.8),
            (176.02, "D5", 0.086, -0.26, 2.8), (178.02, "G5", 0.078, +0.26, 2.8),
            (180.02, "F5", 0.074, -0.20, 3.2), (182.02, "C5", 0.070, +0.20, 3.0),
        ):
            goto(b)
            play_hand_chime(note, amp=amp, dur=dur, pan=pan, cutoff=3400.0, send=0.34)

        # Section 4: Passio — stereo rubbed bowls & messa di voce bowed harmonic glide (Bars 47-48)
        goto(184.05)
        with fx("level", amp=[(0.0, 0.74), (2.5, 1.18), (4.6, 1.18), (6.8, 0.84)]):
            play_vibraphone(
                slide_and_return_curve("C5", D_P14, "D5", 0.8, 1.8, 2.0, 1.8, 7.2),
                amp=0.118, dur=7.2, bowed=True, pan=-0.46, attack=1.1, release=1.4, cutoff=3400.0, send=0.38,
            )
            play_vibraphone(
                slide_and_return_curve("G4", D_P11, "F#4", 0.8, 1.8, 2.0, 1.8, 7.2),
                amp=0.110, dur=7.2, bowed=True, pan=+0.46, attack=1.1, release=1.4, cutoff=3400.0, send=0.38,
            )
            play_singing_bowl("D4", amp=0.054, dur=7.4, style="rubbed", pan=0.0, send=0.40)
            play_singing_bowl(D_P5, amp=0.050, dur=7.2, style="rubbed", pan=-0.54, send=0.42)
            play_singing_bowl(D_P7, amp=0.050, dur=7.2, style="rubbed", pan=+0.54, send=0.42)

        # Section 5a: Organ solo opening chime & harmonic-series halos (Bars 49-56)
        goto(192.02)
        play_hand_chime("D5", amp=0.064, dur=3.4, pan=0.0, cutoff=3300.0, send=0.36)
        goto(198.05)
        play_vibraphone(one_way_slide("C5", D_P14, 0.8, 1.6, 4.0), amp=0.082, dur=4.0, bowed=True, pan=-0.32, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)
        play_vibraphone(one_way_slide("G4", D_P11, 1.0, 1.8, 4.0), amp=0.076, dur=4.0, bowed=True, pan=+0.32, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)
        goto(216.05)
        play_vibraphone(one_way_slide("D5", A_P11, 0.6, 1.8, 4.0), amp=0.082, dur=4.0, bowed=True, pan=-0.32, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)
        play_vibraphone(one_way_slide("G4", A_P7, 0.6, 1.8, 4.0), amp=0.076, dur=4.0, bowed=True, pan=+0.32, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)

        # Section 5b: Wave I chimes & celestial slides (Bars 57-64)
        goto(224.02); play_hand_chime("A5", amp=0.072, dur=2.6, pan=-0.28, cutoff=3400.0, send=0.32)
        goto(228.02); play_hand_chime("D5", amp=0.072, dur=2.6, pan=+0.28, cutoff=3400.0, send=0.32)
        goto(232.05); play_vibraphone(one_way_slide("C5", G_P11, 0.6, 1.5, 3.8), amp=0.078, dur=3.8, bowed=True, pan=-0.28, attack=0.8, release=1.1, cutoff=3300.0, send=0.34)
        goto(248.05); play_vibraphone(one_way_slide("C5", D_P14, 0.6, 1.6, 3.8), amp=0.080, dur=3.8, bowed=True, pan=+0.28, attack=0.8, release=1.1, cutoff=3300.0, send=0.34)

        # Section 6: Apotheosis Wave hour-bells & Wave IV Harmonices Mundi bowed celestial glides
        goto(256.0)
        with arc_level(APOTHEOSIS_ARC):
            goto(256.02); play_hand_chime(["D5", "A5"], amp=0.076, dur=3.8, pan=-0.26, cutoff=3400.0, send=0.34)
            goto(280.02); play_hand_chime(["G5", "D6"], amp=0.078, dur=3.8, pan=+0.26, cutoff=3400.0, send=0.34)
            goto(304.02); play_hand_chime(["F5", "D6"], amp=0.080, dur=4.0, pan=0.00, cutoff=3400.0, send=0.34)
            # Beatless JI cathedral bells at Wave IV zenith (Bar 78, Beat 308)
            goto(308.02)
            play_spectral_bell(f0=F_D, partial_p=8.0, amp=0.135, dur=6.0, pan=-0.22, send=0.38)
            play_large_bell(f0=F_D, partial_p=4.0, tuning="pure", amp=0.125, dur=6.5, pan=+0.22, send=0.36)
            goto(308.05)
            play_vibraphone(one_way_slide("C#5", D_P15, 0.6, 1.8, 4.0), amp=0.078, dur=4.0, bowed=True, pan=-0.34, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)
            play_vibraphone(one_way_slide("Bb4", D_P13, 0.6, 1.8, 4.0), amp=0.074, dur=4.0, bowed=True, pan=+0.34, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)
            goto(320.05)
            play_vibraphone(one_way_slide(D_P14, "C5", 0.5, 2.4, 4.0), amp=0.082, dur=4.0, bowed=True, pan=-0.32, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)
            play_vibraphone(one_way_slide(D_P11, "G4", 0.5, 2.4, 4.0), amp=0.078, dur=4.0, bowed=True, pan=+0.32, attack=0.9, release=1.2, cutoff=3300.0, send=0.36)
            # Crisp cold steel chime & muted triangle locking the Bar 81 return to 12-TET
            goto(322.52)
            play_cold_chime("C5", amp=0.110, dur=3.2, pan=+0.28, send=0.30)
            play_iron_perc(amp=0.075, style="triangle_muted", pan=-0.34, cutoff=3800.0, send=0.22)

        # Section 7: Nostalgic F_D bowed halo & final Picardy Amen horological bell (Bars 85, 89-90)
        goto(336.05)
        play_vibraphone(one_way_slide("C5", D_P14, 0.6, 1.6, 4.0), amp=0.088, dur=4.0, bowed=True, pan=-0.28, attack=0.8, release=1.1, cutoff=3300.0, send=0.36)
        play_vibraphone(one_way_slide("G4", D_P11, 0.6, 1.6, 4.0), amp=0.082, dur=4.0, bowed=True, pan=+0.28, attack=0.8, release=1.1, cutoff=3300.0, send=0.36)
        goto(352.02)
        play_hand_chime(["D5", "A5"], amp=0.086, dur=7.2, pan=-0.18, cutoff=3400.0, send=0.36)
        play_singing_bowl("D4", amp=0.068, dur=7.6, style="rubbed", pan=+0.14, send=0.38)
        goto(355.02)
        play_hand_chime("F#5", amp=0.084, dur=5.2, pan=+0.22, cutoff=3400.0, send=0.36)


# --- 5. Choir Threads (5x Olympus Soloists + Symphonic Choir Blend) ---

_V_S4 = [(0.0, "ooh"), (2.6, "o"), (5.2, "a")]
_S4_VOCAL_SWELL = [(184.0, 0.72), (186.4, 1.18), (188.6, 1.18), (190.6, 0.86), (191.6, 0.72)]
_V_W1A = [(0.0, "ooh"), (1.3, "o"), (2.3, "a")]
_V_W1B = [(0.0, "ooh"), (1.5, "o"), (2.7, "a")]
_V_W2 = [(0.0, "ooh"), (1.4, "o"), (2.4, "a")]
_V_W3 = [(0.0, "ooh"), (1.5, "o"), (2.6, "a")]
_V_RET = [(0.0, "a"), (1.5, "o"), (2.7, "e")]
_ST = {"straight_tone": True}
_CN = {"connect": True}
_NC = {"connect": False}


def choir_sop1_thread():
    # Section 1 (Bar 13.3, Beat 50)
    _v08 = {"vibrato": (0.0, 0.08)}
    sing_seq("soprano_1", 50.0, [
        ("A4", 2.0, "o", _v08), ("A4", 2.0, "a", _v08), ("B4", 1.60, "ooh", {"vibrato": (0.0, 0.08), "release": 0.14}), (None, 0.40, "rest"),
        ("A4", 2.0, "ooh", {"connect": False, "vibrato": (0.0, 0.08)}), ("D5", 2.0, "e", _v08),
        ("D5", 3.55, "a", {"target_vowel": "ooh", "vibrato": (0.0, 0.08), "release": 0.16}), (None, 0.45, "rest"),
    ], default_amp=0.132, default_soloist="soprano_2")

    # Section 2 (Bar 25, Beat 96)
    sing_seq("soprano_1", 96.0, [
        ("F4", 2.0, "e", {"amp": 0.148, "connect": False, "straight_tone": True}),
        ("G4", 1.0, "o", {"amp": 0.152, "staccato": "vo", "straight_tone": True}),
        ("A4", 2.0, "a", {"amp": 0.144, "word": "raduisya", "start_s": 1.18, "straight_tone": True}),
        ("C5", 1.0, "e", {"amp": 0.144, "staccato": "eh", "straight_tone": True}),
        ("Bb4", 2.0, "i", {"amp": 0.152, "connect": False, "straight_tone": True}),
        ("A4", 2.0, "e", {"amp": 0.150, "connect": True, "release_syl": "ees", "release_amp": 0.18, "straight_tone": True}),
        (None, 14.0, "rest"),
        ("F5", 2.0, "a", {"amp": 0.150, "connect": False, "straight_tone": True}),
        ("E5", 2.0, "a", {"amp": 0.150, "connect": True, "straight_tone": True}),
        ("D5", 2.0, "e", {"amp": 0.150, "connect": True, "straight_tone": True}),
        ("C5", 2.0, "o", {"amp": 0.150, "connect": True, "straight_tone": True}),
        ("Bb4", 1.8, "a", {"amp": 0.148, "connect": True, "release": 0.9, "straight_tone": True}),
    ], default_amp=0.126, default_soloist="soprano_2")

    # Section 3 & 4 (Bars 46-48, Beats 180-192 — messa di voce + symphonic choir bloom)
    sing_seq("soprano_1", 180.0, [
        ("C5", 3.60, "o", {"target_vowel": "ooh", "connect": False, "attack": 0.22, "release": 0.20, "vibrato": (0.0, 0.08)}), (None, 0.40, "rest"),
    ], default_amp=0.112, default_soloist="soprano_1")
    s4_s1_glide = slide_and_return_curve("C5", D_P14, "D5", 0.8, 1.8, 2.0, 1.8, 7.45)
    with arc_level(_S4_VOCAL_SWELL):
        sing_seq("soprano_1", 184.0, [
            (s4_s1_glide, 7.45, _V_S4, {"connect": False, "release": 0.16, "send": 0.22}), (None, 0.55, "rest"),
        ], default_amp=0.114, default_ensemble="blend", default_soloist="soprano_1", default_blend_ratio=0.42)

    # Section 5b (Bars 57-64, Beats 224-256 — Wave I gliding)
    s5b_s1_g1 = one_way_slide("C5", G_P11, 0.6, 1.5, 3.6)
    s5b_s1_g2 = one_way_slide("C5", D_P14, 0.6, 1.6, 4.0)
    sing_seq("soprano_1", 224.0, [
        ("A4", 1.0, "a", {"amp": 0.156, "ensemble": "solo", "staccato": "ah"}),
        ("C5", 1.0, "e", {"amp": 0.156, "ensemble": "solo", "staccato": "eh"}),
        ("B4", 1.0, "ooh", {"amp": 0.156, "ensemble": "solo", "staccato": "oo"}),
        ("C5", 1.0, "o", {"amp": 0.158, "ensemble": "solo", "staccato": "vo"}),
        (None, 4.0, "rest"), (s5b_s1_g1, 3.6, _V_W1A, {"release": 0.14}), (None, 0.4, "rest"),
        ("Bb4", 2.0, "e", _NC), ("A4", 1.8, "a", {"connect": True, "release_syl": "en", "release_amp": 0.17}), (None, 0.2, "rest"),
        ("F5", 2.0, "a", {"word": "gloria", "start_s": 1.38}), ("G5", 2.0, "e", _CN), ("E5", 2.0, "ooh", _CN),
        ("D5", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "ees", "release_amp": 0.17}), (None, 0.4, "rest"),
        (s5b_s1_g2, 4.0, _V_W1B, _NC), ("D5", 2.0, "e", _CN),
        ("A4", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "en", "release_amp": 0.18}), (None, 0.4, "rest"),
    ], default_amp=0.156, default_ensemble="blend", default_soloist="soprano_1", default_blend_ratio=0.76)

    # Section 6 (Bars 65-82, Beats 256-328 — W2/W3/W4 gliding)
    w2_s1_a = one_way_slide("C5", D_P14, 0.6, 1.8, 3.6)
    w2_s1_b = one_way_slide("Eb5", BB_P22, 0.6, 1.8, 3.6)
    w3_s1_a = one_way_slide("C5", G_P11, 0.6, 1.8, 3.8)
    w3_s1_b = one_way_slide("D5", A_P11, 0.6, 1.8, 3.8)
    w4_s1_a = one_way_slide("C#5", D_P15, 0.6, 1.8, 3.6)
    w4_s1_ret = one_way_slide(D_P14, "C5", 0.5, 2.4, 3.8)
    with arc_level(APOTHEOSIS_ARC):
        sing_seq("soprano_1", 256.0, [
            # Wave II (Beats 256-280)
            ("D5", 2.0, "a", {"amp": 0.144, "word": "kyria", "start_s": 1.35}), ("D5", 2.0, "o", {"amp": 0.136, "connect": True, "release": 0.14}),
            ("C5", 2.0, "a", {"amp": 0.126, "attack": 0.38, "connect": True}), ("C5", 2.0, "e", {"amp": 0.148, "connect": True}),
            (w2_s1_a, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            ("D5", 2.0, "ih", {"amp": 0.146, "release_syl": False}), ("Bb4", 2.0, "e", {"amp": 0.142, "connect": True, "release": 0.14}),
            ("C5", 2.0, "o", {"amp": 0.132, "attack": 0.38, "connect": True}), ("D5", 2.0, "a", {"amp": 0.148, "connect": True}),
            (w2_s1_b, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            # Wave III (Beats 280-304)
            ("G5", 2.0, "a", {"amp": 0.136, "attack": 0.24, "word": "gloria", "start_s": 1.38}), ("D5", 2.0, "e", {"amp": 0.142, "connect": True, "release": 0.14}),
            ("C5", 2.0, "o", {"amp": 0.132, "attack": 0.38, "connect": True}), ("D5", 2.0, "a", {"amp": 0.148, "connect": True}),
            (w3_s1_a, 3.8, _V_W3, _CN), (None, 0.2, "rest"),
            ("D5", 2.0, "a", {"amp": 0.144, "word": "kyria", "start_s": 1.35}), ("E5", 2.0, "e", {"amp": 0.142, "connect": True, "release": 0.14}),
            ("C#5", 2.0, "o", {"amp": 0.134, "attack": 0.38, "connect": True}), ("E5", 2.0, "a", {"amp": 0.148, "connect": True}),
            (w3_s1_b, 3.8, _V_W3, _CN), (None, 0.2, "rest"),
            # Wave IV (Beats 304-328)
            ("F5", 2.0, "a", {"amp": 0.122, "attack": 0.30, "word": "gloria", "start_s": 1.38}), ("D5", 2.0, "e", {"amp": 0.144, "connect": True}),
            (w4_s1_a, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            ("F5", 2.0, "a", {"amp": 0.136, "attack": 0.24, "connect": False}), ("D5", 2.0, "o", {"amp": 0.144, "connect": True, "release": 0.14}),
            ("A4", 2.0, "a", {"amp": 0.136, "attack": 0.38, "connect": True}),
            ("C#5", 1.6, "e", {"amp": 0.144, "connect": True, "release": 0.14, "release_syl": "ees", "release_amp": 0.17}), (None, 0.4, "rest"),
            (w4_s1_ret, 3.8, _V_RET, _NC), (None, 0.2, "rest"),
            ("Bb4", 2.0, "o", {"amp": 0.142, "connect": False}),
            ("C#5", 1.15, "a", {"amp": 0.132, "connect": True, "release": 0.18, "release_syl": "in", "release_amp": 0.15, "send": 0.22}), (None, 0.85, "rest"),
        ], default_amp=0.160, default_ensemble="blend", default_soloist="soprano_1", default_blend_ratio=0.90)

    # Section 7 (Bars 83-90, Beats 328-360 — unified 3-beat Picardy suspension + Picardy halo bloom)
    s7_s1_nost = one_way_slide("C5", D_P14, 0.6, 1.6, 4.0)
    sing_ending_seq("soprano_1", 328.0, [
        (None, 8.0, "rest"),
        (s7_s1_nost, 4.0, "ooh", {"target_vowel": "a", "connect": False}),
        ("D5", 1.40, "e", {"connect": False, "legato": 0.88, "release": 0.16, "amp": 0.136, "blend_ratio": 0.65, "send": 0.22, "soloist": "soprano_1"}),
        (None, 0.60, "rest"), (None, 2.0, "rest"), (None, 6.0, "rest"),
        ("E5", 1.92, "a", {"amen_ah": True, "connect": False, "attack": 0.34, "release": 0.16, "amp": 0.130, "blend_ratio": 0.0, "soloist": "soprano_1"}), (None, 0.08, "rest"),
        ("D5", 3.0, "e", {"amen_men": True, "amen_close": False, "amp": 0.128, "blend_ratio": 0.0, "soloist": "soprano_1"}),
        ("F#5", 4.8, "e", {"amen_men": False, "amen_close": True, "connect": True, "amp": 0.130, "blend_ratio": 0.0, "soloist": "soprano_1", "picardy_halo": True}),
    ], default_amp=0.150, blend_ratio=0.72, hall_mic=0.34)


def choir_sop2_thread():
    # Section 1 (Bar 12.3, Beat 46)
    sing_seq("soprano_2", 46.0, [
        ("D4", 1.15, "o", {"release": 0.16, "straight_tone": True}), (None, 0.85, "rest"),
        ("D4", 2.0, "a", {"connect": False, "vibrato": (0.0, 0.08)}), ("E4", 2.0, "ooh", _ST), ("D4", 2.0, "ooh", _ST),
        ("G4", 1.60, "e", {"release": 0.14, "straight_tone": True}), (None, 0.40, "rest"),
        ("F4", 2.0, "i", {"connect": False, "straight_tone": True}), ("G4", 2.0, "ooh", _ST),
        ("A4", 3.55, "a", {"target_vowel": "ooh", "release": 0.16, "straight_tone": True}), (None, 0.45, "rest"),
    ], default_amp=0.130, default_soloist="soprano_2")

    # Section 2 (Bar 31, Beat 120)
    _cst = {"connect": True, "straight_tone": True}
    sing_seq("soprano_2", 120.0, [
        ("A4", 2.0, "a", {"word": "raduisya", "start_s": 1.18, "straight_tone": True}),
        ("Bb4", 2.0, "e", _cst), ("A4", 2.0, "o", _cst), ("G4", 2.0, "ooh", _cst),
        ("F4", 1.8, "a", {"connect": True, "release": 0.9, "straight_tone": True}),
    ], default_amp=0.124, default_soloist="soprano_2")

    # Section 3 & 4 (Bars 45.3-48, Beats 178-192 — messa di voce + symphonic choir bloom)
    sing_seq("soprano_2", 178.0, [
        ("G4", 2.0, "o", {"connect": False, "attack": 0.20, "straight_tone": True}),
        ("A4", 2.0, "o", {"connect": True, "amp": 0.112, "straight_tone": True}),
        ("G4", 1.60, "ooh", {"connect": True, "amp": 0.112, "release": 0.20, "straight_tone": True}), (None, 0.40, "rest"),
    ], default_amp=0.108, default_soloist="soprano_2")
    s4_s2_glide = slide_and_return_curve("G4", D_P11, "F#4", 0.8, 1.8, 2.0, 1.8, 7.45)
    with arc_level(_S4_VOCAL_SWELL):
        sing_seq("soprano_2", 184.0, [
            (s4_s2_glide, 7.45, _V_S4, {"connect": False, "release": 0.16, "send": 0.22}), (None, 0.55, "rest"),
        ], default_amp=0.112, default_ensemble="blend", default_soloist="soprano_2", default_blend_ratio=0.42)

    # Section 5b (Bars 57-64, Beats 224-256 — Wave I gliding)
    s5b_s2_g1 = one_way_slide("F4", G_P7, 0.6, 1.5, 3.6)
    s5b_s2_g2 = one_way_slide("G4", D_P11, 0.6, 1.6, 4.0)
    sing_seq("soprano_2", 224.0, [
        ("F4", 1.0, "a", {"amp": 0.150, "ensemble": "solo", "staccato": "la"}),
        ("A4", 1.0, "e", {"amp": 0.150, "ensemble": "solo", "staccato": "eh"}),
        ("G4", 1.0, "ooh", {"amp": 0.150, "ensemble": "solo", "staccato": "oo"}),
        ("A4", 1.0, "a", {"amp": 0.152, "ensemble": "solo", "staccato": "sah"}),
        ("F4", 2.0, "a", {"ensemble": "solo", "connect": False}),
        ("F4", 1.6, "e", {"ensemble": "solo", "connect": True, "release": 0.14, "release_syl": "ihk", "release_amp": 0.16}), (None, 0.4, "rest"),
        (s5b_s2_g1, 3.6, _V_W1A, {"release": 0.14}), (None, 0.4, "rest"),
        ("G4", 2.0, "e", _NC), ("E4", 1.8, "a", _CN), (None, 0.2, "rest"),
        ("D5", 2.0, "a", {"word": "raduisya", "start_s": 1.20}), ("E5", 2.0, "e", _CN), ("C#5", 2.0, "ooh", _CN),
        ("A4", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "ihk", "release_amp": 0.16}), (None, 0.4, "rest"),
        (s5b_s2_g2, 4.0, _V_W1B, _NC), ("F4", 2.0, "e", _CN),
        ("E4", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "en", "release_amp": 0.17}), (None, 0.4, "rest"),
    ], default_amp=0.150, default_ensemble="blend", default_soloist="soprano_2", default_blend_ratio=0.76)

    # Section 6 (Bars 65-82, Beats 256-328 — W2/W3/W4 gliding)
    w2_s2_a = one_way_slide("F#4", D_P10, 0.6, 1.8, 3.6)
    w2_s2_b = one_way_slide("G4", BB_P14, 0.6, 1.8, 3.6)
    w3_s2_a = one_way_slide("Bb4", G_P10, 0.6, 1.8, 3.8)
    w3_s2_b = one_way_slide("C#5", A_P10, 0.6, 1.8, 3.8)
    w4_s2_a = one_way_slide("Bb4", D_P13, 0.6, 1.8, 3.6)
    w4_s2_ret = one_way_slide(D_P11, "G4", 0.5, 2.4, 3.8)
    with arc_level(APOTHEOSIS_ARC):
        sing_seq("soprano_2", 256.0, [
            # Wave II (Beats 256-280)
            ("A4", 2.0, "o", {"amp": 0.140, "word": "devo", "start_s": 0.72}), ("F4", 2.0, "e", {"amp": 0.132, "connect": True, "release": 0.14}),
            ("F4", 2.0, "a", {"amp": 0.122, "attack": 0.38, "connect": True}), ("E4", 2.0, "o", {"amp": 0.144, "connect": True}),
            (w2_s2_a, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            ("F4", 2.0, "a", {"amp": 0.142, "word": "rodila", "start_s": 1.35}), ("G4", 2.0, "e", {"amp": 0.138, "connect": True, "release": 0.14}),
            ("F4", 2.0, "o", {"amp": 0.128, "attack": 0.38, "connect": True}), ("F4", 2.0, "a", {"amp": 0.144, "connect": True}),
            (w2_s2_b, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            # Wave III (Beats 280-304)
            ("Bb4", 2.0, "a", {"amp": 0.132, "attack": 0.24, "word": "raduisya", "start_s": 1.20}), ("G4", 2.0, "e", {"amp": 0.138, "connect": True, "release": 0.14}),
            ("G4", 2.0, "o", {"amp": 0.128, "attack": 0.38, "connect": True}), ("G4", 2.0, "a", {"amp": 0.144, "connect": True}),
            (w3_s2_a, 3.8, _V_W3, _CN), (None, 0.2, "rest"),
            ("A4", 2.0, "o", {"amp": 0.140, "word": "devo", "start_s": 0.72}), ("G4", 2.0, "e", {"amp": 0.138, "connect": True, "release": 0.14}),
            ("A4", 2.0, "a", {"amp": 0.130, "attack": 0.38, "connect": True}), ("A4", 2.0, "e", {"amp": 0.144, "connect": True}),
            (w3_s2_b, 3.8, _V_W3, _CN), (None, 0.2, "rest"),
            # Wave IV (Beats 304-328)
            ("A4", 2.0, "a", {"amp": 0.118, "attack": 0.30, "word": "raduisya", "start_s": 1.20}), ("A4", 2.0, "e", {"amp": 0.140, "connect": True}),
            (w4_s2_a, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            ("A4", 2.0, "a", {"amp": 0.132, "attack": 0.24, "connect": False}), ("G4", 2.0, "o", {"amp": 0.140, "connect": True, "release": 0.14}),
            ("F4", 2.0, "a", {"amp": 0.132, "attack": 0.38, "connect": True}),
            ("E4", 1.6, "e", {"amp": 0.140, "connect": True, "release": 0.14, "release_syl": "ihk", "release_amp": 0.16}), (None, 0.4, "rest"),
            (w4_s2_ret, 3.8, _V_RET, _NC), (None, 0.2, "rest"),
            ("G4", 2.0, "o", {"amp": 0.138, "connect": False}),
            ("E4", 1.15, "a", {"amp": 0.128, "connect": True, "release": 0.18, "release_syl": "ihk", "release_amp": 0.15, "send": 0.22}), (None, 0.85, "rest"),
        ], default_amp=0.154, default_ensemble="blend", default_soloist="soprano_2", default_blend_ratio=0.90)

    # Section 7 (Bars 83-90, Beats 328-360 — A4->D5 suspension + Picardy halo bloom)
    s7_s2_nost = one_way_slide("G4", D_P11, 0.6, 1.6, 4.0)
    sing_ending_seq("soprano_2", 328.0, [
        (None, 8.0, "rest"),
        (s7_s2_nost, 4.0, "ooh", {"target_vowel": "a", "connect": False}),
        ("F4", 1.40, "a", {"connect": False, "legato": 0.88, "release": 0.16, "amp": 0.132, "blend_ratio": 0.65, "send": 0.22, "soloist": "soprano_2"}),
        (None, 0.60, "rest"), (None, 2.0, "rest"), (None, 2.0, "rest"),
        ("G4", 2.0, "a", {"amen_ah": True, "connect": False, "attack": 0.36, "choir_attack": 0.62, "amp": 0.136, "blend_ratio": 0.38, "hall_mic": 0.26, "soloist": "soprano_2"}),
        ("A4", 2.0, "a", {"connect": True, "amp": 0.126, "blend_ratio": 0.0, "soloist": "soprano_2"}),
        ("G4", 1.92, "a", {"connect": True, "release": 0.16, "amp": 0.128, "blend_ratio": 0.0, "soloist": "soprano_2"}), (None, 0.08, "rest"),
        ("A4", 3.0, "e", {"amen_men": True, "amen_close": False, "amp": 0.126, "blend_ratio": 0.0, "soloist": "soprano_2"}),
        ("D5", 4.8, "e", {"amen_men": False, "amen_close": True, "connect": True, "amp": 0.128, "blend_ratio": 0.0, "soloist": "soprano_2", "picardy_halo": True}),
    ], default_amp=0.146, blend_ratio=0.72, hall_mic=0.34)


def choir_alto_thread():
    # Section 1 (Bar 11, Beat 40)
    _nc_st = {"connect": False, "straight_tone": True}
    sing_seq("alto", 40.0, [
        ("B3", 2.0, "o", _ST), ("A3", 2.0, "a", _ST), ("C4", 2.0, "ooh", _ST),
        ("A3", 1.15, "ooh", {"release": 0.16, "straight_tone": True}), (None, 0.85, "rest"),
        ("B3", 2.0, "e", _nc_st), ("C4", 2.0, "i", _ST), ("A3", 2.0, "ooh", _ST),
        ("D4", 1.60, "a", {"release": 0.14, "straight_tone": True}), (None, 0.40, "rest"),
        ("D4", 2.0, "ooh", _nc_st), ("Bb3", 2.0, "e", _ST), ("D4", 1.0, "a", _ST),
        ("C4", 1.0, "a", {"connect": True, "amp": 0.122, "straight_tone": True}),
        ("D4", 1.55, "ooh", {"connect": True, "release": 0.16, "straight_tone": True}), (None, 0.45, "rest"),
    ], default_amp=0.130, default_soloist="alto_1")

    # Section 2 (Bar 31, Beat 120)
    sing_seq("alto", 120.0, [
        ("D4", 2.0, "a", _NC), ("C4", 2.0, "e", _CN),
        ("C4", 4.0, "e", {"word": "benedicte", "release_syl": False}),
        ("D4", 1.8, "a", {"connect": True, "release": 0.9, "release_syl": "in", "release_amp": 0.17}),
    ], default_amp=0.122, default_soloist="alto_1")

    # Section 3 & 4 (Bars 45-48, Beats 176-192 — messa di voce + symphonic choir bloom)
    sing_seq("alto", 176.0, [
        ("D4", 2.0, "o", {"connect": False, "attack": 0.20, "straight_tone": True}),
        ("D4", 2.0, "o", {"tie": True, "amp": 0.110, "straight_tone": True}),
        ("F4", 2.0, "o", {"connect": True, "amp": 0.112, "straight_tone": True}),
        ("E4", 1.60, "ooh", {"connect": True, "amp": 0.112, "release": 0.20, "straight_tone": True}), (None, 0.40, "rest"),
    ], default_amp=0.108, default_soloist="alto_1")
    s4_alt_glide = slide_and_return_curve("F4", D_P10, "D4", 0.8, 1.8, 2.0, 1.8, 7.45)
    with arc_level(_S4_VOCAL_SWELL):
        sing_seq("alto", 184.0, [
            (s4_alt_glide, 7.45, _V_S4, {"connect": False, "release": 0.16, "send": 0.22}), (None, 0.55, "rest"),
        ], default_amp=0.112, default_ensemble="blend", default_soloist="alto_1", default_blend_ratio=0.42)

    # Section 5b (Bars 57-64, Beats 224-256 — Wave I gliding)
    s5b_alt_g1 = one_way_slide("C4", G_P5, 0.6, 1.5, 3.6)
    s5b_alt_g2 = one_way_slide("F4", D_P10, 0.6, 1.6, 4.0)
    _alt_stac = [
        item
        for p, v, a, st in (("D4", "a", 0.122, "ah"), ("F4", "e", 0.124, "eh"), ("E4", "ooh", 0.120, "oo"), ("F4", "o", 0.122, "oh"))
        for item in ((p, 0.45, v, {"amp": a, "ensemble": "solo", "staccato": st, "attack": 0.010, "legato": 0.52, "release": 0.20}), (None, 0.55, "rest"))
    ]
    sing_seq("alto", 224.0 - 0.036, _alt_stac, default_amp=0.122, default_ensemble="solo", default_soloist="alto_1")
    sing_seq("alto", 228.0, [
        ("D4", 2.0, "a", {"ensemble": "solo", "connect": False}),
        ("D4", 1.6, "e", {"ensemble": "solo", "connect": True, "release": 0.14, "release_syl": "oos", "release_amp": 0.17}), (None, 0.4, "rest"),
        (s5b_alt_g1, 3.6, _V_W1A, {"release": 0.14}), (None, 0.4, "rest"),
        ("D4", 2.0, "e", _NC), ("C#4", 1.8, "a", {"connect": True, "release_syl": "in", "release_amp": 0.17}), (None, 0.2, "rest"),
        ("A4", 2.0, "a", {"word": "gloria", "start_s": 1.45}), ("C5", 2.0, "e", _CN), ("A4", 2.0, "ooh", _CN),
        ("F4", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "oos", "release_amp": 0.17}), (None, 0.4, "rest"),
        (s5b_alt_g2, 4.0, _V_W1B, _NC), ("D4", 2.0, "e", _CN),
        ("C#4", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "en", "release_amp": 0.17}), (None, 0.4, "rest"),
    ], default_amp=0.148, default_ensemble="blend", default_soloist="alto_1", default_blend_ratio=0.76)

    # Section 6 (Bars 65-82, Beats 256-328 — W2/W3/W4 gliding)
    w2_alt_a = one_way_slide("G4", D_P11, 0.6, 1.8, 3.6)
    w2_alt_b = one_way_slide("F4", BB_P12, 0.6, 1.8, 3.6)
    w3_alt_a = one_way_slide("F4", G_P7, 0.6, 1.8, 3.8)
    w3_alt_b = one_way_slide("G4", A_P7, 0.6, 1.8, 3.8)
    w4_alt_a = one_way_slide("G4", D_P11, 0.6, 1.8, 3.6)
    w4_alt_ret = one_way_slide(D_P10, "F4", 0.5, 2.4, 3.8)
    with arc_level(APOTHEOSIS_ARC):
        sing_seq("alto", 256.0, [
            # Wave II (Beats 256-280)
            ("F4", 2.0, "a", {"amp": 0.138, "word": "kyria", "start_s": 1.38}), ("D4", 2.0, "e", {"amp": 0.130, "connect": True, "release": 0.14}),
            ("C4", 2.0, "o", {"amp": 0.120, "attack": 0.38, "connect": True}), ("C4", 2.0, "e", {"amp": 0.142, "connect": True}),
            (w2_alt_a, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            ("D4", 2.0, "ih", {"amp": 0.140, "release_syl": False}), ("D4", 2.0, "e", {"amp": 0.136, "connect": True, "release": 0.14}),
            ("C4", 2.0, "a", {"amp": 0.126, "attack": 0.38, "connect": True}), ("D4", 2.0, "o", {"amp": 0.142, "connect": True}),
            (w2_alt_b, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            # Wave III (Beats 280-304)
            ("D4", 2.0, "a", {"amp": 0.130, "attack": 0.24, "word": "gloria", "start_s": 1.38}), ("Bb3", 2.0, "e", {"amp": 0.136, "connect": True, "release": 0.14}),
            ("C4", 2.0, "o", {"amp": 0.126, "attack": 0.38, "connect": True}), ("D4", 2.0, "a", {"amp": 0.142, "connect": True}),
            (w3_alt_a, 3.8, _V_W3, _CN), (None, 0.2, "rest"),
            ("F4", 2.0, "e", {"amp": 0.138, "word": "benedicte", "start_s": 1.75}), ("E4", 2.0, "a", {"amp": 0.136, "connect": True, "release": 0.14}),
            ("F4", 2.0, "o", {"amp": 0.128, "attack": 0.38, "connect": True}), ("E4", 2.0, "e", {"amp": 0.142, "connect": True}),
            (w3_alt_b, 3.8, _V_W3, _CN), (None, 0.2, "rest"),
            # Wave IV (Beats 304-328)
            ("F4", 2.0, "a", {"amp": 0.116, "attack": 0.30, "word": "gloria", "start_s": 1.45}), ("D4", 2.0, "e", {"amp": 0.138, "connect": True}),
            (w4_alt_a, 3.6, _V_W2, {"connect": True, "release": 0.14}), (None, 0.4, "rest"),
            ("D4", 2.0, "a", {"amp": 0.130, "attack": 0.24, "connect": False}), ("D4", 2.0, "o", {"amp": 0.138, "connect": True, "release": 0.14}),
            ("D4", 2.0, "a", {"amp": 0.130, "attack": 0.38, "connect": True}),
            ("C#4", 1.6, "e", {"amp": 0.138, "connect": True, "release": 0.14, "release_syl": "in", "release_amp": 0.16}), (None, 0.4, "rest"),
            (w4_alt_ret, 3.8, _V_RET, _NC), (None, 0.2, "rest"),
            ("D4", 2.0, "o", {"amp": 0.136, "connect": False}),
            ("C#4", 1.15, "a", {"amp": 0.126, "connect": True, "release": 0.18, "release_syl": "in", "release_amp": 0.15, "send": 0.22}), (None, 0.85, "rest"),
        ], default_amp=0.150, default_ensemble="blend", default_soloist="alto_1", default_blend_ratio=0.90)

    # Section 7 (Bars 83-90, Beats 328-360 — Picardy F#4 halo bloom)
    s7_alt_nost = one_way_slide("F4", D_P10, 0.6, 1.6, 4.0)
    sing_ending_seq("alto", 328.0, [
        ("F4", 2.0, "a", {"connect": False, "amp": 0.124, "blend_ratio": 0.0, "soloist": "alto_1"}),
        ("D4", 2.0, "o", {"connect": True, "amp": 0.124, "blend_ratio": 0.0, "soloist": "alto_1"}),
        ("F4", 2.0, "o", {"connect": True, "amp": 0.124, "blend_ratio": 0.0, "soloist": "alto_1"}),
        ("E4", 1.8, "ooh", {"connect": True, "release": 0.18, "amp": 0.122, "blend_ratio": 0.0, "soloist": "alto_1"}), (None, 0.2, "rest"),
        (s7_alt_nost, 4.0, "ooh", {"target_vowel": "a", "connect": False}),
        ("D4", 1.40, "a", {"connect": False, "legato": 0.88, "release": 0.16, "amp": 0.130, "blend_ratio": 0.65, "send": 0.22, "soloist": "alto_1"}), (None, 0.60, "rest"),
        ("C#4", 1.72, "a", {"connect": False, "release": 0.18, "amp": 0.122, "blend_ratio": 0.0, "soloist": "alto_1"}), (None, 0.28, "rest"),
        ("D4", 4.0, "a", {"amen_ah": True, "connect": False, "choir_attack": 1.35, "amp": 0.128, "blend_ratio": 0.22, "hall_mic": 0.22, "soloist": "alto_1"}),
        ("C4", 2.0, "a", {"connect": True, "amp": 0.126, "blend_ratio": 0.0, "soloist": "alto_1"}),
        ("C#4", 1.92, "a", {"connect": True, "release": 0.16, "amp": 0.128, "blend_ratio": 0.0, "soloist": "alto_1"}), (None, 0.08, "rest"),
        ("G4", 3.0, "e", {"amen_men": True, "amen_close": False, "amp": 0.130, "blend_ratio": 0.0, "soloist": "alto_1"}),
        ("F#4", 4.8, "e", {"amen_men": False, "amen_close": True, "connect": True, "amp": 0.126, "blend_ratio": 0.0, "soloist": "alto_1", "picardy_halo": True}),
    ], default_amp=0.144, blend_ratio=0.72, hall_mic=0.34)


def choir_tenor_thread():
    # Section 1 (Bar 9, Beat 32)
    _ten_off = _VOICE_ONSET_OFFSET["tenor"]
    _sec1_specs = [
        ("D4", 1.15, "ooh", 0.82, 0.16, True), (None, 0.85, "rest", 0.0, None, False),
        ("G4", 2.0, "e", 0.82, None, False), ("F4", 2.0, "i", 0.82, None, True), ("E4", 2.0, "ooh", 0.82, None, True),
        ("F4", 1.15, "ooh", 0.83, 0.16, True), (None, 0.85, "rest", 0.0, None, False),
        ("G3", 2.0, "a", 0.86, None, False), ("A3", 2.0, "o", 0.86, None, True), ("F3", 2.0, "a", 0.86, None, True),
        ("G3", 1.60, "ooh", 0.86, 0.14, True), (None, 0.40, "rest", 0.0, None, False),
        ("A3", 2.0, "a", 0.86, None, False), ("D4", 2.0, "ooh", 0.86, None, True), ("E4", 2.0, "ooh", 0.86, None, True), ("A3", 1.55, "ooh", 0.86, 0.16, True),
    ]
    _sec1_tail, _ten_cur_b = [], 38.0 + _ten_off
    for _t_idx, (_t_n, _t_d, _t_v, _t_dmp, _t_rel, _t_conn) in enumerate(_sec1_specs):
        _t_amp = 0.132 if _t_idx >= 2 else 0.112
        _sec1_tail.append((None, _t_d, _t_v) if _t_n is None else _make_tenor1_light_item(_t_n, _t_d, _t_v, _ten_cur_b, damp=_t_dmp, amp=_t_amp, release=_t_rel, connect=_t_conn, seed_idx=_t_idx))
        _ten_cur_b += _t_d
    sing_seq("tenor", 32.0, [
        ("D4", 3.0, "o", {"amp": 0.122, "word": "devo"}), ("F4", 1.0, "a", {"amp": 0.122, "connect": True}), ("E4", 2.0, "o", {"amp": 0.122, "connect": True}),
        *_sec1_tail, (None, 0.45, "rest"),
    ], default_amp=0.112, default_soloist="tenor_1")

    # Section 2 (Bar 25, Beat 96)
    sing_seq("tenor", 96.0, [
        ("D4", 2.0, "e", {"amp": 0.106, "connect": False}), ("E4", 1.0, "a", {"amp": 0.105, "connect": True}),
        ("F4", 2.0, "o", {"amp": 0.108, "word": "devo", "start_s": 1.18}), ("A4", 1.0, "a", {"amp": 0.106, "connect": True}),
        ("G4", 2.0, "e", {"amp": 0.104, "connect": False}),
        _make_tenor1_light_item("F4", 2.0, "a", 104.0 + _ten_off, damp=0.92, amp=0.106, release_syl="odt", release_amp=0.18, connect=True, seed_idx=14),
        (None, 14.0, "rest"), ("D4", 2.0, "a", _NC), ("C4", 2.0, "o", _CN),
        ("F4", 4.0, "o", {"word": "devo"}), ("F4", 1.8, "a", {"tie": True, "release": 0.9, "release_syl": "odt", "release_amp": 0.17}),
    ], default_amp=0.124, default_soloist="tenor_1")

    # Section 3 & 4 (Bars 41-48, Beats 160-192 — messa di voce + symphonic choir bloom)
    sing_seq("tenor", 160.0, [
        ("F3", 4.0, "o", {"word": "gospodt", "release_syl": False}), ("E3", 4.0, "a", {"connect": True, "release_syl": "odt", "release_amp": 0.17}),
        ("D3", 4.0, "o", {"word": "devo"}), ("E3", 3.35, "a", {"connect": True, "release": 0.16}), (None, 0.65, "rest"),
    ], default_amp=0.122, default_soloist="tenor_1")
    _sec3c_ten = [
        _make_tenor1_light_item("F3", 2.0, "o", 176.0 + _ten_off, damp=0.86, amp=0.114, connect=False, seed_idx=16),
        _make_tenor1_light_item("Bb3", 2.0, "o", 178.0 + _ten_off, damp=0.86, amp=0.115, connect=True, seed_idx=17),
        _make_tenor1_light_item("C4", 2.0, "o", 180.0 + _ten_off, damp=0.86, amp=0.116, connect=True, seed_idx=18),
        _make_tenor1_light_item("C4", 1.60, "ooh", 182.0 + _ten_off, damp=0.88, amp=0.116, release=0.20, connect=True, seed_idx=19),
        (None, 0.40, "rest"),
    ]
    _sec3c_ten[3][3]["tie"] = True
    sing_seq("tenor", 176.0, _sec3c_ten, default_amp=0.115, default_soloist="tenor_1")
    s4_ten_glide = slide_and_return_curve("C4", D_P7, "A3", 0.8, 1.8, 2.0, 1.8, 7.45)
    with arc_level(_S4_VOCAL_SWELL):
        sing_seq("tenor", 184.0, [
            (s4_ten_glide, 7.45, _V_S4, {"connect": False, "release": 0.16, "send": 0.22}), (None, 0.55, "rest"),
        ], default_amp=0.114, default_ensemble="blend", default_blend_ratio=0.42)

    # Section 5b (Bars 58-64, Beats 228-256 — Wave I gliding)
    _palette._SOLO_STAC_RR_COUNTER += 4
    _s5b_b58 = []
    for _n, _d, _v, _on, _c, _r, _sd in (
        ("D4", 1.0, "a", 228.0 + _ten_off, False, None, 20), ("F4", 1.0, "e", 229.0 + _ten_off, True, None, 21),
        ("E4", 1.0, "ooh", 230.0 + _ten_off, True, None, 22), ("D4", 0.75, "o", 231.0 + _ten_off, True, 0.16, 23),
    ):
        _it = _make_tenor1_light_item(_n, _d, _v, _on, damp=0.84, amp=0.148, release=_r, connect=_c, seed_idx=_sd)
        _it[3]["ensemble"] = "solo"
        _s5b_b58.append(_it)
    s5b_ten_g1 = one_way_slide("C4", G_P5, 0.6, 1.5, 3.6)
    s5b_ten_g2 = one_way_slide("C4", D_P7, 0.6, 1.6, 4.0)
    sing_seq("tenor", 228.0, [
        *_s5b_b58, (None, 0.25, "rest"), (s5b_ten_g1, 3.6, _V_W1A, {"release": 0.14}), (None, 0.4, "rest"),
        ("Bb3", 2.0, "e", _NC), ("A3", 1.8, "a", {"connect": True, "release_syl": "odt", "release_amp": 0.17}), (None, 0.2, "rest"),
        ("F4", 2.0, "o", {"word": "devo", "start_s": 1.18}), ("G4", 2.0, "e", _CN), ("E4", 2.0, "ooh", _CN),
        ("D4", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "odt", "release_amp": 0.17}), (None, 0.4, "rest"),
        (s5b_ten_g2, 4.0, _V_W1B, _NC), ("A3", 2.0, "e", _CN),
        ("A3", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "en", "release_amp": 0.17}), (None, 0.4, "rest"),
    ], default_amp=0.152, default_ensemble="blend", default_soloist="tenor_1", default_blend_ratio=0.76)

    # Section 6 (Bars 65-82, Beats 256-328 — W2/W3/W4 gliding)
    w2_ten_a = one_way_slide("C4", D_P7, 0.6, 1.8, 3.6)
    w2_ten_b = one_way_slide("C4", BB_P9, 0.6, 1.8, 3.6)
    w3_ten_a = one_way_slide("B3", G_P5, 0.6, 1.8, 3.8)
    w3_ten_b = one_way_slide("C#4", A_P5, 0.6, 1.8, 3.8)
    w4_ten_a = one_way_slide("C4", D_P7, 0.6, 1.8, 3.6)
    w4_ten_ret = one_way_slide(D_P7, "C4", 0.5, 2.4, 3.8)
    _t2_r = {"connect": True, "release": 0.14, "soloist": "tenor_2"}
    _t2_c = {"connect": True, "soloist": "tenor_2"}
    with arc_level(APOTHEOSIS_ARC):
        sing_seq("tenor", 256.0, [
            # Wave II (Beats 256-280)
            ("A3", 2.0, "o", {"amp": 0.140, "word": "devo", "start_s": 1.18}), ("A3", 2.0, "e", {"amp": 0.132, "connect": True, "release": 0.14}),
            ("A3", 2.0, "a", {"amp": 0.122, "attack": 0.38, "connect": True}), ("G3", 2.0, "o", {"amp": 0.144, "connect": True}),
            (w2_ten_a, 3.6, _V_W2, _t2_r), (None, 0.4, "rest"),
            ("Bb3", 2.0, "o", {"amp": 0.142, "word": "gospodt", "start_s": 1.08, "release_syl": False}), ("G3", 2.0, "e", {"amp": 0.138, "connect": True, "release": 0.14}),
            ("A3", 2.0, "a", {"amp": 0.128, "attack": 0.38, "connect": True}), ("Bb3", 2.0, "e", {"amp": 0.144, "connect": True}),
            (w2_ten_b, 3.6, _V_W2, _t2_r), (None, 0.4, "rest"),
            # Wave III (Beats 280-304)
            ("Bb3", 2.0, "a", {"amp": 0.132, "attack": 0.24, "word": "raduisya", "start_s": 1.45}), ("G3", 2.0, "e", {"amp": 0.138, "connect": True, "release": 0.14}),
            ("G3", 2.0, "o", {"amp": 0.128, "attack": 0.38, "connect": True}), ("Bb3", 2.0, "a", {"amp": 0.144, "connect": True}),
            (w3_ten_a, 3.8, _V_W3, _t2_c), (None, 0.2, "rest"),
            ("A3", 2.0, "i", {"amp": 0.140, "word": "nashikh", "start_s": 1.18, "release_syl": False}), ("B3", 2.0, "e", {"amp": 0.138, "connect": True, "release": 0.14}),
            ("A3", 2.0, "a", {"amp": 0.130, "attack": 0.38, "connect": True}), ("A3", 2.0, "e", {"amp": 0.144, "connect": True}),
            (w3_ten_b, 3.8, _V_W3, _t2_c), (None, 0.2, "rest"),
            # Wave IV (Beats 304-328)
            ("A3", 2.0, "o", {"amp": 0.118, "attack": 0.30, "word": "devo", "start_s": 1.18}), ("A3", 2.0, "e", {"amp": 0.140, "connect": True}),
            (w4_ten_a, 3.6, _V_W2, _t2_r), (None, 0.4, "rest"),
            ("A3", 2.0, "a", {"amp": 0.132, "attack": 0.24, "connect": False}), ("Bb3", 2.0, "o", {"amp": 0.140, "connect": True, "release": 0.14}),
            ("A3", 2.0, "a", {"amp": 0.132, "attack": 0.38, "connect": True}),
            ("A3", 1.6, "e", {"amp": 0.140, "connect": True, "release": 0.14, "release_syl": "odt", "release_amp": 0.16}), (None, 0.4, "rest"),
            (w4_ten_ret, 3.8, _V_RET, {"connect": False, "soloist": "tenor_2"}), (None, 0.2, "rest"),
            ("Bb3", 2.0, "o", {"amp": 0.138, "connect": False}),
            ("A3", 1.15, "a", {"amp": 0.128, "connect": True, "release": 0.18, "release_syl": "en", "release_amp": 0.15, "send": 0.22}), (None, 0.85, "rest"),
        ], default_amp=0.152, default_ensemble="blend", default_soloist="tenor_1", default_blend_ratio=0.90)

    # Section 7 (Bars 83-90, Beats 328-360 — Picardy halo bloom on A3)
    s7_ten_nost = one_way_slide("C4", D_P7, 0.6, 1.6, 4.0)
    sing_ending_seq("tenor", 328.0, [
        ("A3", 2.0, "a", {"connect": False, "amp": 0.125, "blend_ratio": 0.0, "soloist": "tenor_2", "vibrato": False}),
        ("Bb3", 2.0, "o", {"connect": True, "amp": 0.125, "blend_ratio": 0.0, "soloist": "tenor_2", "vibrato": False}),
        ("A3", 2.0, "a", {"connect": True, "amp": 0.125, "blend_ratio": 0.0, "soloist": "tenor_2", "vibrato": False}),
        ("G3", 1.8, "ooh", {"connect": True, "release": 0.18, "amp": 0.123, "blend_ratio": 0.0, "soloist": "tenor_2", "vibrato": False}), (None, 0.2, "rest"),
        (s7_ten_nost, 4.0, "ooh", {"target_vowel": "a", "connect": False}),
        ("A3", 1.40, "e", {"connect": False, "legato": 0.88, "release": 0.16, "amp": 0.132, "blend_ratio": 0.65, "send": 0.22, "soloist": "tenor_2", "vibrato": False}), (None, 0.60, "rest"),
        ("A3", 1.72, "a", {"connect": False, "release": 0.18, "amp": 0.123, "blend_ratio": 0.0, "soloist": "tenor_2", "vibrato": False}), (None, 0.28, "rest"),
        ("Bb3", 4.0, "a", {"amen_ah": True, "connect": False, "choir_attack": 1.35, "amp": 0.129, "blend_ratio": 0.22, "hall_mic": 0.22, "soloist": "tenor_2", "vibrato": False}),
        ("C4", 2.0, "a", {"connect": True, "amp": 0.127, "blend_ratio": 0.0, "soloist": "tenor_2", "vibrato": False}),
        ("A3", 1.92, "a", {"connect": True, "release": 0.16, "amp": 0.129, "blend_ratio": 0.0, "soloist": "tenor_2", "vibrato": False}), (None, 0.08, "rest"),
        ("A3", 7.8, "e", {"amen_men": True, "amen_close": True, "amp": 0.126, "blend_ratio": 0.0, "soloist": "tenor_2", "picardy_halo": True, "picardy_halo_offset": 3.0}),
    ], default_amp=0.146, blend_ratio=0.72, hall_mic=0.34)


def choir_bass_thread():
    # Section 1 (Bar 14.3, Beat 54)
    sing_seq("bass_1", 54.0, [
        ("G2", 1.60, "o", {"release": 0.14, "straight_tone": True}), (None, 0.40, "rest"),
        ("F3", 2.0, "a", {"connect": False, "straight_tone": True}), ("G3", 2.0, "ooh", _ST), ("A2", 2.0, "e", _ST),
        ("D3", 1.55, "a", {"release": 0.16, "straight_tone": True}), (None, 0.45, "rest"),
    ], default_amp=0.134, default_soloist="bass")

    # Section 2 (Bar 31, Beat 120)
    sing_seq("bass_1", 120.0, [
        ("Bb2", 4.0, "ooh", {"word": "adoramus", "release_syl": False}), ("F2", 4.0, "e", {"word": "benedicte"}),
        ("Bb2", 1.8, "a", {"connect": True, "release": 0.9, "release_syl": "oos", "release_amp": 0.18}),
    ], default_amp=0.125, default_soloist="bass")

    # Section 3 & 4 (Bars 41-48, Beats 160-192 — messa di voce + symphonic choir bloom)
    sing_seq("bass_1", 160.0, [
        ("D3", 4.0, "ooh", {"word": "dominum", "release_syl": False}), ("C3", 4.0, "a", {"connect": True, "release_syl": "oom", "release_amp": 0.18}),
        ("Bb2", 4.0, "o", {"word": "oratsio"}), ("A2", 3.35, "a", {"connect": True, "release": 0.16}), (None, 0.65, "rest"),
    ], default_amp=0.124, default_soloist="bass")
    sing_seq("bass_1", 176.0, [
        ("D3", 2.0, "o", {"connect": False, "attack": 0.18, "straight_tone": True}),
        ("G2", 2.0, "o", {"connect": True, "amp": 0.118, "straight_tone": True}),
        ("F2", 2.0, "o", {"connect": True, "amp": 0.118, "straight_tone": True}),
        ("C3", 1.60, "ooh", {"connect": True, "amp": 0.116, "release": 0.20, "straight_tone": True}), (None, 0.40, "rest"),
    ], default_amp=0.116, default_soloist="bass")
    s4_bass_glide = slide_and_return_curve("F3", D_P5, "D3", 0.8, 1.8, 2.0, 1.8, 7.45)
    with arc_level(_S4_VOCAL_SWELL):
        sing_seq("bass_1", 184.0, [
            (s4_bass_glide, 7.45, _V_S4, {"connect": False, "release": 0.16, "send": 0.22}), (None, 0.55, "rest"),
        ], default_amp=0.115, default_ensemble="blend", default_soloist="bass", default_blend_ratio=0.42)

    # Section 5b (Bars 58-64, Beats 228-256 — Wave Ia gliding)
    s5b_bass_g1 = one_way_slide("Bb2", G_P5 - 12.0, 0.6, 1.5, 3.6)
    sing_seq("bass_1", 228.0, [
        ("D3", 1.0, "a", {"ensemble": "solo", "staccato": "la"}), ("D3", 1.0, "e", {"ensemble": "solo", "staccato": "eh"}),
        ("A2", 1.0, "ooh", {"ensemble": "solo", "staccato": "oo"}), ("D3", 0.6, "ooh", {"ensemble": "solo", "staccato": "oos", "release": 0.14}), (None, 0.4, "rest"),
        (s5b_bass_g1, 3.6, _V_W1A, {"release": 0.14}), (None, 0.4, "rest"),
        ("G2", 2.0, "e", _NC), ("A2", 1.8, "a", {"connect": True, "release_syl": "oos", "release_amp": 0.17}), (None, 0.2, "rest"),
        ("D3", 2.0, "o", {"word": "devo", "start_s": 0.65}), ("C3", 2.0, "e", _CN), ("A2", 2.0, "ooh", _CN),
        ("D3", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "oos", "release_amp": 0.17}), (None, 0.4, "rest"),
        ("D3", 2.0, "ooh", {"connect": False, "straight_tone": True}), ("A2", 2.0, "a", {"connect": True, "straight_tone": True}),
        ("Bb2", 2.0, "e", _CN), ("A2", 1.6, "a", {"connect": True, "release": 0.14, "release_syl": "en", "release_amp": 0.18}), (None, 0.4, "rest"),
    ], default_amp=0.154, default_ensemble="blend", default_soloist="bass", default_blend_ratio=0.76)

    # Section 6 (Bars 65-82, Beats 256-328 — W4 return gliding)
    w4_bass_ret = one_way_slide(D_P5, "F3", 0.5, 2.4, 3.8)
    _cst, _tst = {"connect": True, "straight_tone": True}, {"tie": True, "straight_tone": True}
    with arc_level(APOTHEOSIS_ARC):
        sing_seq("bass_1", 256.0, [
            # Wave II (Beats 256-280)
            ("D3", 2.0, "ooh", {"amp": 0.142, "word": "adoramus", "start_s": 1.15, "release_syl": False}), ("D3", 2.0, "e", {"amp": 0.134, "connect": True, "release": 0.14}),
            ("F3", 2.0, "a", {"amp": 0.124, "attack": 0.38, "connect": True}), ("C3", 2.0, "o", {"amp": 0.146, "connect": True}),
            ("D3", 2.0, "ooh", _cst), ("A2", 1.6, "a", {"connect": True, "straight_tone": True, "release": 0.14, "release_syl": "oos", "release_amp": 0.17}), (None, 0.4, "rest"),
            ("Bb2", 2.0, "o", {"amp": 0.144, "word": "devo", "start_s": 0.65}), ("G2", 2.0, "e", {"amp": 0.140, "connect": True, "release": 0.14}),
            ("F2", 2.0, "a", {"amp": 0.130, "attack": 0.38, "connect": True}), ("Bb2", 2.0, "o", {"amp": 0.146, "connect": True}),
            ("Bb2", 2.0, "ooh", _tst), ("F2", 1.6, "a", {"connect": True, "straight_tone": True, "release": 0.14, "release_syl": "oom", "release_amp": 0.17}), (None, 0.4, "rest"),
            # Wave III (Beats 280-304)
            ("G2", 2.0, "ooh", {"amp": 0.134, "attack": 0.24, "word": "adoramus", "start_s": 1.15, "release_syl": False}), ("G2", 2.0, "e", {"amp": 0.140, "connect": True, "release": 0.14}),
            ("C3", 2.0, "a", {"amp": 0.130, "attack": 0.38, "connect": True}), ("G2", 2.0, "o", {"amp": 0.146, "connect": True}),
            ("G2", 2.0, "ooh", _tst), ("D3", 1.8, "a", _cst), (None, 0.2, "rest"),
            ("D3", 2.0, "e", {"amp": 0.142, "word": "benedicte", "start_s": 1.75}), ("E3", 2.0, "a", {"amp": 0.140, "connect": True, "release": 0.14}),
            ("D3", 2.0, "o", {"amp": 0.132, "attack": 0.38, "connect": True}), ("A2", 2.0, "e", {"amp": 0.146, "connect": True}),
            ("A2", 2.0, "ooh", _tst), ("E3", 1.8, "a", _cst), (None, 0.2, "rest"),
            # Wave IV (Beats 304-328)
            ("D3", 2.0, "o", {"amp": 0.120, "attack": 0.30, "word": "devo", "start_s": 0.65}), ("A2", 2.0, "e", {"amp": 0.142, "connect": True}),
            ("D3", 2.0, "ooh", _cst), ("A2", 1.6, "a", {"connect": True, "straight_tone": True, "release": 0.14, "release_syl": "oos", "release_amp": 0.17}), (None, 0.4, "rest"),
            ("D3", 2.0, "a", {"amp": 0.134, "attack": 0.24, "connect": False}), ("G2", 2.0, "o", {"amp": 0.142, "connect": True, "release": 0.14}),
            ("D3", 2.0, "a", {"amp": 0.134, "attack": 0.38, "connect": True}),
            ("A2", 1.6, "e", {"amp": 0.142, "connect": True, "release": 0.14, "release_syl": "oom", "release_amp": 0.17}), (None, 0.4, "rest"),
            (w4_bass_ret, 3.8, _V_RET, _NC), (None, 0.2, "rest"),
            ("G2", 2.0, "o", {"amp": 0.140, "connect": False}),
            ("A2", 1.15, "a", {"amp": 0.130, "connect": True, "release": 0.18, "release_syl": "en", "release_amp": 0.15, "send": 0.22}), (None, 0.85, "rest"),
        ], default_amp=0.154, default_ensemble="blend", default_soloist="bass", default_blend_ratio=0.90)

    # Section 7 (Bars 83-90, Beats 328-360 — Picardy halo bloom on D2)
    sing_ending_seq("basso_profondo", 328.0, [
        (None, 8.0, "rest"),
        ("D3", 2.0, "ooh", {"connect": False, "soloist": "bass", "straight_tone": True, "vibrato": False}),
        ("F3", 2.0, "a", {"soloist": "bass", "straight_tone": True, "vibrato": False}),
        ("D3", 1.40, "a", {"legato": 0.88, "release": 0.16, "amp": 0.136, "blend_ratio": 0.65, "send": 0.22, "soloist": "bass"}),
        (None, 0.60, "rest"), (None, 2.0, "rest"), (None, 4.0, "rest"),
        ("F2", 2.0, "a", {"amen_ah": True, "connect": False, "attack": 0.38, "amp": 0.128, "blend_ratio": 0.0, "soloist": "bass"}),
        ("A2", 1.92, "a", {"connect": True, "release": 0.16, "amp": 0.130, "blend_ratio": 0.0, "soloist": "bass"}), (None, 0.08, "rest"),
        ("D2", 7.8, "e", {"amen_men": True, "amen_close": True, "amp": 0.130, "blend_ratio": 0.0, "soloist": "bass", "picardy_halo": True, "picardy_halo_offset": 3.0}),
    ], default_amp=0.152, blend_ratio=0.72, hall_mic=0.34)


# --- 6. Track Execution & Formal Sections ---

with run_track(WAV_PATH, midi=None, gain_db=7.3, length=TOTAL_BEATS, tail="keep", play_after=False):
    use_time_signature(4, 4)
    use_random_seed(404)
    with tempo_map([
        (0.0, 72.0), (32.0, 73.0), (64.0, 76.0), (136.0, 74.0), (176.0, 72.0),
        (184.0, 70.0), (192.0, 72.0), (224.0, 76.0), (256.0, 77.0), (280.0, 78.0),
        (304.0, 76.0), (328.0, 72.0), (344.0, 68.0), (TOTAL_BEATS, 60.0),
    ], curve="cosine"):
        with _san_marco_chapel_bus(name="chapel", send=0.32, room=0.84, damp=0.48, trim=0.85, amp=CHAPEL_SWELL_ARC):
            for _name, _fn in (
                ("organ", organ_thread), ("piano_1", piano_1_thread), ("piano_2", piano_2_thread),
                ("spectral_ground", spectral_ground_thread), ("percussion", percussion_thread),
                ("horologium_chimes", horologium_chimes_thread),
                ("choir_soprano_1", choir_sop1_thread), ("choir_soprano_2", choir_sop2_thread),
                ("choir_alto", choir_alto_thread), ("choir_tenor", choir_tenor_thread), ("choir_bass", choir_bass_thread),
            ):
                in_thread(_fn, name=_name)

            for _sec, _bars in (
                ("intrada_horologii_et_exordium", 16), ("canzona_cori_spezzati", 18),
                ("horologium_cantus_et_diminutiones", 12), ("passio_suspiratio_et_tremor", 2),
                ("organum_obliquum_solo_et_mutatio", 16), ("apotheosis_harmonices_mundi", 18),
                ("conclusio_et_amen_in_temperamento", 8),
            ):
                with section(_sec, bars=_bars):
                    sleep(_bars * 4.0)
