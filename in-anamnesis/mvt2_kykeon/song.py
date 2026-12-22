"""IN ANAMNESIS — Movement II: Kykeon (83 bars / 498 beats in 6/4, ~04:28).
Eleusinian rhythmic motor across 7 harmonic-series fundamentals: dual pianos, mallets/organ, percussion & 6-voice Olympus choir."""

from __future__ import annotations

from contextlib import contextmanager
import functools
import math
import os
from pathlib import Path
import re
import sys
from typing import Sequence

import numpy as np

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "palette.py").is_file())))
import palette as _palette_mod  # noqa: E402
from palette import *  # noqa: E402,F401,F403
from palette import (  # noqa: E402
    CHOIR_VOICES, SAMPLES_ROOT, _calibrated_olympus_amp, _cap_sample_envelope, _clamp,
    _fold_note_to_range, _get_soloist_staccato_rr_banks, _get_stac_rms_peak, _is_pitch_curve,
    _parse_pitch_spec, _seconds_to_beats_span, get_sample, get_sample_instrument,
)

WAV_PATH, _ = movement_output_paths(__file__)
BAR_LEN, TOTAL_BARS = 6.0, 83
TOTAL_BEATS = TOTAL_BARS * BAR_LEN

# ============================================================================
# 1. HARMONIC SERIES PARTIAL TABLES (7 FUNDAMENTALS) & MIX TRIMS
# ============================================================================

D_P1, D_P2, D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9, D_P10, D_P11, D_P12, D_P13, D_P14, D_P15, D_P16, D_P18, D_P20, D_P22, D_P24 = partial_midis(
    F_D, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24)
EB_P1, EB_P2, EB_P3, EB_P4, EB_P5, EB_P6, EB_P7, EB_P8, EB_P9, EB_P10, EB_P11, EB_P12, EB_P14, EB_P15, EB_P16, EB_P18, EB_P20 = partial_midis(
    F_EB, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 18, 20)
G_P1, G_P2, G_P3, G_P4, G_P5, G_P6, G_P7, G_P8, G_P9, G_P10, G_P11, G_P12, G_P14, G_P15, G_P16, G_P18, G_P20 = partial_midis(
    F_G, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 18, 20)
C_SUB, C_P1, C_P2, C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P9, C_P10, C_P11, C_P12, C_P14, C_P15, C_P16, C_P18, C_P20 = partial_midis(
    F_C, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 18, 20)
A_SUB, A_P1, A_P2, A_P3, A_P4, A_P5, A_P6, A_P7, A_P8, A_P9, A_P10, A_P11, A_P12, A_P14, A_P15, A_P16, A_P18, A_P20 = partial_midis(
    F_A, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 18, 20)
BB_P1, BB_P2, BB_P3, BB_P4, BB_P5, BB_P6, BB_P8, BB_P9, BB_P10, BB_P11, BB_P12, BB_P14, BB_P15, BB_P16, BB_P18, BB_P20, BB_P22, BB_P24 = partial_midis(
    F_BB, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 14, 15, 16, 18, 20, 22, 24)
FS_P1, FS_P2, FS_P3, FS_P4, FS_P5, FS_P6, FS_P7, FS_P8, FS_P9, FS_P10, FS_P11, FS_P12, FS_P14, FS_P15, FS_P16, FS_P18 = partial_midis(
    F_FS, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 18)


def _p(f0: float, x):
    """Map partial numbers (or nested lists/tuples of them, keeping None) over `f0` to MIDI floats."""
    if x is None:
        return None
    return type(x)(_p(f0, v) for v in x) if isinstance(x, (list, tuple)) else partial_midi(x, f0)

SUB_TRIM, BELL_TRIM = 1.50, 0.78
_palette_sub_fundamental, _palette_timpani, _palette_bass_drum = play_sub_fundamental, play_timpani, play_bass_drum


def play_sub_fundamental(*args, amp: float = 0.090, **kwargs) -> None:
    _palette_sub_fundamental(*args, amp=amp * SUB_TRIM, **kwargs)


def sub_ground(*args, amp: float = 0.072, **kwargs) -> None:
    _palette_sub_fundamental(*args, amp=amp * 0.85, **kwargs)


def play_timpani(note, amp: float = 0.36, **kwargs) -> None:
    _palette_timpani(note, amp=amp * 0.78, **kwargs)


def play_bass_drum(amp=0.38, **kwargs) -> None:
    amp_s = [(t, v * 0.86) for t, v in amp] if isinstance(amp, (list, tuple)) else float(amp) * 0.86
    _palette_bass_drum(amp=amp_s, **kwargs)


# ============================================================================
# 2. OLYMPUS STACCATO & SHARP RHYTHMIC CHOIR ENGINE
# ============================================================================

_STAC_CATALOG: dict | None = None
_STAC_STATS_CACHE: dict[str, tuple[float, float, float]] = {}
_STAC_RR_COUNTER: dict[tuple[str, str], int] = {}
_VENUS_15_D5 = frozenset({"eh", "tse"})
_STAC_SYL_FALLBACKS = {("men", "day"): ("doh", "ah"), ("women", "ees"): ("rees", "ees", "ee")}


def _get_stac_catalog() -> dict:
    """Lazily scan `Samples/staccato/` into `{syl: {sec: {vel: {midi: [rr_paths]}}}}`."""
    global _STAC_CATALOG
    if _STAC_CATALOG is not None:
        return _STAC_CATALOG
    stac_root = Path(SAMPLES_ROOT) / "Olympus Symphonic Choir - Samples" / "Samples" / "staccato"
    cat: dict = {}
    if not stac_root.is_dir():
        _STAC_CATALOG = cat
        return cat
    for sdir in sorted(stac_root.iterdir()):
        if not sdir.is_dir():
            continue
        syl = sdir.name.lower()
        raw_sec: dict[str, dict[str, dict[int, dict[int, str]]]] = {"men": {}, "women": {}}
        for r, ds, fs in os.walk(sdir):
            ds[:] = [d for d in ds if d.lower() not in ("b", "b1", "b2", "__ni_smpl_add__", "alt")]
            is_p_dir = "p" in [p.lower() for p in Path(r).relative_to(sdir).parts]
            for fn in sorted(fs):
                fl = fn.lower()
                if not fl.endswith(".wav") or fl.endswith("_b.wav") or "_alt_" in fl:
                    continue
                sec = "men" if fl.startswith("mc_") else ("women" if fl.startswith("vc_") else None)
                if not sec:
                    continue
                vel = "p" if (is_p_dir or "_p_" in fl) else "f"
                st = re.sub(r"_[ab]$", "", Path(fl).stem)
                m_rr = re.search(r"_r(\d+)$", st)
                if m_rr:
                    rr = int(m_rr.group(1))
                    mi = re.search(r"_(\d{1,2})$", st[: m_rr.start()])
                    idx = int(mi.group(1)) if mi else None
                else:
                    mv = re.search(r"_(\d{2})_0?([1-4])$", st)
                    if mv:
                        idx, rr = int(mv.group(1)), int(mv.group(2))
                    else:
                        mi = re.search(r"_(\d{1,2})$", st)
                        idx, rr = (int(mi.group(1)), 1) if mi else (None, 1)
                if idx is not None:
                    raw_sec[sec].setdefault(vel, {}).setdefault(idx, {})[rr] = str(Path(r) / fn)
        cat[syl] = {"men": {}, "women": {}}
        for sec in ("men", "women"):
            for vel, idx_map in raw_sec[sec].items():
                if not idx_map:
                    continue
                max_i = max(idx_map.keys())
                m_map: dict[int, list[str]] = {}
                for idx, rr_dict in idx_map.items():
                    if sec == "men":
                        m = 41 + 2 * (idx - 1)
                    elif max_i >= 15 and syl in _VENUS_15_D5:
                        m = (55 + 2 * (idx - 1)) if idx <= 10 else (74 if idx == 11 else 75 + 2 * (idx - 12))
                    else:
                        m = 55 + 2 * (idx - 1)
                    m_map[m] = [rr_dict[k] for k in sorted(rr_dict.keys())]
                cat[syl][sec][vel] = m_map
    _STAC_CATALOG = cat
    return cat


def _get_stac_stats(fp: str) -> tuple[float, float, float]:
    """Return cached `(burst_rms, peak, dur_s)` over the 25..340 ms staccato body."""
    if fp not in _STAC_STATS_CACHE:
        buf = get_sample(fp)
        left, right, sr = np.asarray(buf.left, dtype=np.float32), np.asarray(buf.right, dtype=np.float32), buf.sample_rate
        i0 = min(len(left) - 1, int(0.025 * sr))
        i1 = min(len(left), max(i0 + 1, int(0.340 * sr)))
        rms = float(np.sqrt(0.5 * (np.mean(left[i0:i1] ** 2) + np.mean(right[i0:i1] ** 2))))
        peak = float(max(np.max(np.abs(left)), np.max(np.abs(right))))
        _STAC_STATS_CACHE[fp] = (max(0.006, rms), max(0.015, peak), float(buf.duration))
    return _STAC_STATS_CACHE[fp]


def sing_staccato(
    note, dur: float, *, voice: str = "soprano_1", syllable: str = "kay",
    amp: float = 0.132, send: float | None = 0.22, vel: str = "f", advance: bool = True,
) -> None:
    """Fire a round-robin Olympus `Samples/staccato/` syllable."""
    dur_f = float(dur)
    if not olympus_available():
        sing_voice(
            note, dur_f, voice=voice, staccato=syllable, amp=amp, legato=0.68,
            attack=0.004, send=send, connect=False, ensemble="choir", advance=advance,
        )
        return
    is_curve, raw_m, _ = _parse_pitch_spec(note)
    spec = CHOIR_VOICES.get(voice, CHOIR_VOICES["soprano_1"])
    eff_pan = float(spec["pan"])
    if spec.get("section") != "women":
        _, target_m = _fold_note_to_range(is_curve, raw_m, raw_m, 39.0, 69.0)
        sec_order = ["men", "women"] if target_m <= 68.5 else ["women", "men"]
    else:
        _, target_m = _fold_note_to_range(is_curve, raw_m, raw_m, 53.0, 83.5)
        sec_order = ["women", "men"] if target_m >= 53.5 else ["men", "women"]

    cat, syl_in = _get_stac_catalog(), str(syllable).strip().lower()
    chosen_map, chosen_syl = None, syl_in
    for sec in sec_order:
        for ts in _STAC_SYL_FALLBACKS.get((sec, syl_in), (syl_in, "ah")):
            s_entry = cat.get(ts, {}).get(sec, {})
            v_map = s_entry.get(vel) or s_entry.get("f") or s_entry.get("p") if s_entry else None
            if v_map:
                chosen_map, chosen_syl = v_map, ts
                break
        if chosen_map is not None:
            break
    if chosen_map is None:
        sing_voice(
            note, dur_f, voice=voice, staccato=syllable, amp=amp, legato=0.68,
            attack=0.004, send=send, connect=False, ensemble="choir", advance=advance,
        )
        return

    nearest_m = min(chosen_map.keys(), key=lambda m_k: abs(float(target_m) - float(m_k)))
    rr_list, rr_key = chosen_map[nearest_m], (voice, chosen_syl)
    rr_idx = _STAC_RR_COUNTER.get(rr_key, int(spec.get("seed", 0)))
    _STAC_RR_COUNTER[rr_key] = rr_idx + 1
    wav_fp = rr_list[rr_idx % len(rr_list)]

    b_rms, b_peak, wav_dur_s = _get_stac_stats(wav_fp)
    v_trim = 0.93 if voice == "basso_profondo" else 1.0
    s_amp = _clamp(min(float(amp) * v_trim * 1.48 * (0.112 / b_rms), (float(amp) * v_trim * 2.45) / b_peak), 0.004, 1.45)
    pitch_st = _clamp(float(target_m) - float(nearest_m) + float(spec.get("micro_det", 0.0)) / 100.0, -3.2, 3.2)
    max_beats = max(0.25, _seconds_to_beats_span((wav_dur_s / (2.0 ** (max(0.0, pitch_st) / 12.0))) * 0.92))
    atk_b = 0.003
    sus_b = _clamp(dur_f * 0.72, 0.20, min(1.05, max_beats * 0.56))
    rel_b = _clamp(dur_f * 0.55, 0.22, min(0.85, max_beats - atk_b - sus_b))
    sample(wav_fp, amp=s_amp, pan=eff_pan, pitch=round(pitch_st, 4), attack=atk_b, sustain=sus_b, release=rel_b, send=send, loop=False, normalize=False)
    if advance:
        sleep(dur_f)


_VOICE_STAGGER = {"soprano_1": 0.002, "soprano_2": 0.024, "alto": 0.046, "tenor": 0.068, "bass_1": 0.090, "basso_profondo": 0.112}
_MARCATO_WOMEN_MAP = {"rees": "ees"}
_MARCATO_MEN_MAP = {"day": "sah"}

_SYL_NUCLEUS_VOWEL = {
    "oh": "oh", "voh": "oh", "vo": "oh", "bog": "oh",
    "eh": "eh", "men": "eh", "en": "eh", "yeh": "eh", "tse": "eh",
    "ees": "ee", "ree": "ee", "rees": "ee", "ee": "ee", "ikh": "ee", "tee": "ee",
    "oom": "oo", "oos": "oo", "doom": "oo", "crux": "oo", "toos": "oo", "soos": "oo", "toom": "oo", "moos": "oo", "xoos": "oo",
}

_BASS_STAC = (
    "bass",
    {"voh": "vo", "kay": "tse", "men": "nah", "day": "nah", "rees": "oos", "ees": "oos", "doom": "bog", "crux": "tse"},
    frozenset({"ah", "bog", "eh", "nah", "oh", "oos", "sah", "tse", "vo"}),
)
_SOLOIST_STAC_TABLES: dict[str, tuple[str, dict[str, str], frozenset[str]]] = {
    "basso_profondo": _BASS_STAC,
    "bass_1": _BASS_STAC,
    "tenor": ("tenor_1", {"voh": "vo", "kay": "ikh", "men": "nah", "day": "nah", "rees": "ikh", "ees": "ikh", "doom": "bog", "crux": "tse"}, frozenset({"ah", "bog", "eh", "ikh", "nah", "oh", "sah", "tse", "vo"})),
    "alto": ("alto_1", {"men": "moos", "day": "toom", "doom": "toom", "oom": "toom", "ees": "toos", "ree": "toos", "crux": "xoos", "sah": "ah", "voh": "oh"}, frozenset({"ah", "eh", "moos", "oh", "toom", "toos", "xoos"})),
    "soprano_2": ("soprano_2", {"men": "la", "day": "la", "kay": "sah", "ree": "yeh", "ees": "ee", "voh": "oh"}, frozenset({"ee", "eh", "la", "oh", "sah", "yeh"})),
    "soprano_1": ("soprano_1", {"ees": "soos", "ree": "ee", "tse": "soos", "oos": "soos", "kay": "ah", "men": "eh", "day": "eh", "lah": "eh", "voh": "oh"}, frozenset({"ah", "ee", "eh", "oh", "soos"})),
}


def _resolve_soloist_stac(voice_name: str, raw_syl: str) -> tuple[str, str]:
    """Map `(voice_name, raw_syl)` onto each Olympus soloist's recorded `staccato/` bank."""
    s = str(raw_syl).strip().lower()
    if voice_name == "alto":
        if s == "lah":
            return "alto_2", "lah"
        if s in ("tee", "kay", "tse"):
            return "alto_2", "tee"
    sol_name, syl_map, valid = _SOLOIST_STAC_TABLES.get(voice_name, _SOLOIST_STAC_TABLES["soprano_1"])
    cand = syl_map.get(s, s)
    return sol_name, (cand if cand in valid else "ah")


_SOLO_STAC_TIMING_CACHE: dict[str, tuple[float, float, float]] = {}


def _get_solo_stac_timing(fp: str) -> tuple[float, float, float]:
    """Return cached `(cons_onset_s, vowel_pcenter_s, dur_s)` from 10 ms RMS envelope."""
    if fp not in _SOLO_STAC_TIMING_CACHE:
        buf = get_sample(fp)
        sr = buf.sample_rate
        mono = np.sqrt(0.5 * (np.asarray(buf.left, dtype=np.float32) ** 2 + np.asarray(buf.right, dtype=np.float32) ** 2))
        win = max(1, int(0.010 * sr))
        env = np.convolve(mono, np.ones(win, dtype=np.float32) / win, mode="same")
        pk = float(np.max(env)) if len(env) else 0.0
        if pk < 1e-6:
            _SOLO_STAC_TIMING_CACHE[fp] = (0.0, 0.0, float(buf.duration))
        else:
            cons_s = int(np.argmax(env > 0.025 * pk)) / sr
            p_s = int(np.argmax(env > 0.35 * pk)) / sr
            _SOLO_STAC_TIMING_CACHE[fp] = (cons_s, max(cons_s, p_s), float(buf.duration))
    return _SOLO_STAC_TIMING_CACHE[fp]


def _emit_quantized_solo_stac(
    note, dur: float, *, voice: str, stac_syl: str, soloist: str, amp: float,
    legato: float, send: float | None, quantize: float, nom_beat: float, min_beat: float,
) -> None:
    """Emit a P-center-aligned Olympus soloist staccato note (Bars 5–8)."""
    rr_lists = _get_soloist_staccato_rr_banks(soloist, stac_syl) if olympus_available() else None
    if not rr_lists:
        goto(round(max(float(min_beat), float(nom_beat)), 4))
        sing_voice(
            note, dur, voice=voice, staccato=stac_syl, amp=amp, legato=legato,
            attack=0.005, send=send, connect=False, ensemble="solo", advance=False,
        )
        return
    _, raw_m, raw_norm = _parse_pitch_spec(note)
    base_m, norm_note = _fold_note_to_range(False, raw_m, raw_norm, 38.0, 86.0)
    anchor_m = float(base_m)
    chosen_regions = rr_lists[_palette_mod._SOLO_STAC_RR_COUNTER % len(rr_lists)]
    _palette_mod._SOLO_STAC_RR_COUNTER += 1

    vel_norm = _clamp(float(amp) / 0.16, 0.22, 0.94)
    vels_present = {r.get("velocity") for r in chosen_regions if r.get("velocity")}
    vel_sel: object = (
        ("p" if (vel_norm < 0.52 and "p" in vels_present) else ("f" if "f" in vels_present else sorted(vels_present)[0]))
        if vels_present else None
    )
    reg0, semi = get_sample_instrument(chosen_regions).select(anchor_m, velocity=vel_sel)
    cons_s, p_s, dur_s = _get_solo_stac_timing(reg0.filepath)
    play_rate = max(0.25, 2.0 ** (float(semi) / 12.0))

    q = _clamp(float(quantize), 0.0, 1.0)
    max_cons_out_s = 0.042 + 0.038 * (1.0 - q)
    trim_target_s = max(0.0, cons_s - 0.004 * play_rate, p_s - max_cons_out_s * play_rate)
    trim_s = _clamp(trim_target_s * (0.45 + 0.55 * q), 0.0, max(0.0, dur_s * 0.42))
    lead_s = min(0.024, 0.55 * q * max(0.0, max(0.0, (p_s - trim_s) / play_rate) - 0.024))
    lead_b = _seconds_to_beats_span(lead_s) if lead_s > 1e-4 else 0.0
    goto(round(max(float(min_beat), float(nom_beat) - lead_b), 4))

    spec = CHOIR_VOICES.get(voice, CHOIR_VOICES["soprano_1"])
    root_m = float(reg0.root_midi)
    det_emit = round(float(spec.get("micro_det", 0.0)) + (float(norm_note) - root_m) * 100.0, 4)
    s_rms, s_peak = _get_stac_rms_peak(reg0.filepath)
    s_amp = _calibrated_olympus_amp({"rms": s_rms, "peak": s_peak}, reg0.filepath, anchor_m, vel_sel, float(amp), voice, "ah", False, True)
    sounding = max(0.12, float(dur) * _clamp(float(legato), 0.25, 0.90))
    att_c = 0.005 if trim_s > 0.006 else 0.004
    rel_c = _clamp(float(dur) * 0.14, 0.20, 0.65)
    sus_c = max(0.06, sounding - att_c - rel_c * 0.40)
    att_c, sus_c, rel_c = _cap_sample_envelope(
        chosen_regions, root_m, vel_sel, det_emit, att_c, sus_c, rel_c,
        peak_midi=float(base_m), start_frac=_clamp(trim_s / max(0.1, dur_s), 0.0, 0.85),
    )
    si_kwargs: dict = dict(amp=s_amp, pan=float(spec["pan"]), detune_cents=det_emit, start=f"{trim_s:.4f}s", attack=att_c, sustain=sus_c, release=rel_c, loop=False, normalize=False)
    if vel_sel is not None:
        si_kwargs["velocity"] = vel_sel
    if send is not None:
        si_kwargs["send"] = send
    sample_instrument(chosen_regions, root_m, **si_kwargs)


def choir_line(
    voice_name: str, start_beat: float, items: Sequence[tuple],
    default_amp: float = 0.118, quantize: float = 0.0, default_ensemble: str = "choir",
) -> None:
    """Schedule an Olympus soloist/blend/choir vocal line (`stac:`, `s:`, `w:`, vowel/morph)."""
    q_amt = _clamp(float(quantize), 0.0, 1.0)
    stagger = _VOICE_STAGGER.get(voice_name, 0.0) * (1.0 - 0.58 * q_amt)
    is_women = voice_name in ("soprano_1", "soprano_2", "alto")
    sop_boost = 1.12 if voice_name in ("soprano_1", "soprano_2") else 1.0
    snd_v = 0.26
    nom_cur = round(float(start_beat) + stagger, 4)
    if q_amt <= 0.0:
        goto(nom_cur)
    prev_rest = True
    for idx, item in enumerate(items):
        note, dur = item[0], float(item[1])
        raw_tok = item[2] if len(item) > 2 and item[2] is not None else "a"
        opts = dict(item[3]) if len(item) > 3 and isinstance(item[3], dict) else {}
        item_nom, nom_cur = nom_cur, round(nom_cur + dur, 4)

        if note is None or (isinstance(note, str) and note.strip().lower() in ("rest", "r", "none")):
            prev_rest = True
            if q_amt > 0.0:
                goto(item_nom)
                sing_voice(None, dur, voice=voice_name, advance=False)
            else:
                sing_voice(None, dur, voice=voice_name, advance=True)
            continue

        amp_v = float(opts.pop("amp", default_amp)) * 1.24 * sop_boost
        ens = str(opts.pop("ensemble", default_ensemble)).strip().lower()
        is_c, raw_m, norm_m = _parse_pitch_spec(note)
        peak_m = max(float(p) for _, p in norm_m) if is_c else float(raw_m)

        if isinstance(raw_tok, str) and raw_tok.startswith("stac:"):
            st_syl, vel_l, prev_rest = raw_tok[5:], opts.pop("vel", "f"), False
            if ens == "solo":
                sol_k, sol_syl = _resolve_soloist_stac(voice_name, st_syl)
                v_scale, eff_sol = (0.84 if vel_l == "p" else 1.05), opts.pop("soloist", sol_k)
                if q_amt > 0.0:
                    _emit_quantized_solo_stac(
                        note, dur, voice=voice_name, stac_syl=sol_syl, soloist=eff_sol,
                        amp=amp_v * v_scale, legato=0.68, send=snd_v, quantize=q_amt, nom_beat=item_nom, min_beat=beat() + 0.002,
                    )
                else:
                    sing_voice(note, dur, voice=voice_name, staccato=sol_syl, soloist=eff_sol, amp=amp_v * v_scale, legato=0.68, attack=0.004, send=snd_v, connect=False, ensemble="solo", advance=True)
            else:
                sing_staccato(note, dur, voice=voice_name, syllable=st_syl, amp=amp_v, send=snd_v, vel=vel_l, advance=True)
            continue

        rel_syl = opts.pop("release_syl", None)
        word_arg, syl_arg, vow_arg, t_vow = None, None, "a", None
        if isinstance(raw_tok, (list, tuple)):
            vow_arg = list(raw_tok)
        else:
            tok = str(raw_tok).strip()
            if tok.startswith("w:"):
                word_arg = tok[2:]
            elif tok.startswith("s:"):
                raw_s = tok[2:].strip().lower()
                syl_arg = _MARCATO_WOMEN_MAP.get(raw_s, raw_s) if is_women else _MARCATO_MEN_MAP.get(raw_s, raw_s)
            elif "->" in tok:
                p0, p1 = tok.split("->", 1)
                vow_arg, t_vow = p0.strip(), p1.strip()
            else:
                vow_arg = tok

        is_marcato = syl_arg is not None
        conn = opts.pop("connect", False if (idx == 0 or prev_rest or is_marcato) else None)
        prev_rest = False
        leg_v = opts.pop("legato", 0.84 if is_marcato else 0.95)
        atk_v = opts.pop("attack", 0.004 if is_marcato else None)
        st_tone = opts.pop("straight_tone", is_c)
        vib_v = opts.pop("vibrato", (not is_c) and (not is_marcato or dur >= 2.8))
        if voice_name == "tenor" and "soloist" not in opts and word_arg is None and peak_m > 61.4:
            opts["soloist"] = "tenor_1"

        if is_marcato and ens in ("solo", "blend"):
            nuc_vow = _SYL_NUCLEUS_VOWEL.get(syl_arg, "ah")
            sol_k, sol_stac = _resolve_soloist_stac(voice_name, syl_arg)
            sol_choice = opts.pop("soloist", sol_k if voice_name in ("alto", "soprano_1", "soprano_2") or (voice_name == "tenor" and peak_m > 61.4) else None)
            if ens == "solo":
                if q_amt > 0.0:
                    if sol_stac not in ("ah", "eh", "oh", "oo", "ee", "ih"):
                        _emit_quantized_solo_stac(
                            note, min(dur * 0.28, 0.30), voice=voice_name, stac_syl=sol_stac, soloist=sol_k,
                            amp=amp_v * 0.42, legato=0.52, send=snd_v, quantize=q_amt, nom_beat=item_nom, min_beat=beat() + 0.002,
                        )
                    else:
                        _palette_mod._SOLO_STAC_RR_COUNTER += 1
                    goto(max(beat(), item_nom))
                    sing_voice(
                        note, dur, voice=voice_name, vowel=nuc_vow, soloist=sol_choice, amp=amp_v * 0.96, legato=leg_v,
                        attack=0.022 if sol_stac in ("ah", "eh", "oh", "oo", "ee", "ih") else 0.048,
                        straight_tone=False, vibrato=True, send=snd_v, connect=False, ensemble="solo", release_syl=rel_syl, advance=False, **opts,
                    )
                else:
                    sing_voice(note, min(dur * 0.42, 0.50), voice=voice_name, staccato=sol_stac, soloist=sol_k, amp=amp_v * 0.46, legato=0.65, attack=0.004, send=snd_v, connect=False, ensemble="solo", advance=False)
                    sing_voice(note, dur, voice=voice_name, vowel=nuc_vow, soloist=sol_choice, amp=amp_v * 0.95, legato=leg_v, attack=0.045, straight_tone=False, vibrato=True, send=snd_v, connect=False, ensemble="solo", release_syl=rel_syl, advance=True, **opts)
            else:
                if q_amt > 0.0:
                    goto(item_nom)
                b_ratio = float(opts.pop("blend_ratio", 0.55))
                sing_voice(note, dur, voice=voice_name, amp=amp_v * (0.38 + 0.38 * b_ratio), legato=leg_v, attack=atk_v, straight_tone=st_tone, vibrato=vib_v, send=snd_v, connect=False, ensemble="choir", syllable=syl_arg, release_syl=rel_syl, advance=False)
                sing_voice(note, dur, voice=voice_name, vowel=nuc_vow, soloist=sol_choice, amp=amp_v * (0.82 - 0.28 * b_ratio), legato=max(0.88, leg_v), attack=0.045, straight_tone=False, vibrato=True, send=snd_v, connect=False, ensemble="solo", release_syl=rel_syl, advance=(q_amt <= 0.0), **opts)
            continue

        sing_voice(note, dur, voice=voice_name, vowel=vow_arg, target_vowel=t_vow, amp=amp_v, legato=leg_v, attack=atk_v, straight_tone=st_tone, vibrato=vib_v, send=snd_v, connect=conn, ensemble=ens, word=word_arg, syllable=syl_arg, release_syl=rel_syl, advance=True, **opts)
    if q_amt > 0.0:
        goto(nom_cur)


def _so(rel=None, **kw):
    return {"ensemble": "solo", **({"release_syl": rel} if rel is not None else {}), **kw}


def _bl(rel=None, **kw):
    return {"ensemble": "blend", **({"release_syl": rel} if rel is not None else {}), **kw}


def _ch(rel=None, **kw):
    return {"ensemble": "choir", **({"release_syl": rel} if rel is not None else {}), **kw}


def _hum(amp: float):
    return {"amp": amp, "ensemble": "blend", "blend_ratio": 0.65, "straight_tone": True, "vibrato": False, "attack": 1.1, "release": 2.4}


def _phold(p0, p1, hold: float, glide: float, total: float, steps: int = 14):
    return pure_hold(glide_curve(p0, p1, hold_beats=hold, glide_beats=glide, total_beats=total, steps=steps))


VOW_PHRYG = [(0.0, "ah"), (2.1, "oh"), (3.8, "oo")]
VOW_S3 = [(0.0, "oo"), (3.4, "oh"), (6.4, "ah")]
VOW_WEDGE = [(0.0, "eh"), (3.4, "oh"), (6.5, "ah")]
OPT_LEG = _bl(legato=0.96)
OPT_PHRYG = _bl(connect=True, legato=0.96, release=0.6)
OPT_S3 = _bl(release=0.45)
OPT_WEDGE = _bl(release=0.42)
OPT_GLORIA = _ch(release=0.45)


# ============================================================================
# 3. INSTRUMENTAL PHRASE ENGINES & VOICING FX
# ============================================================================

def _peal(bar0: int, off: float, f0: float, cells, amp: float, piano_id: int, *, reg: str = "mid", pedal: float = 2.7, roll: float = 0.018, accent: float = 1.38) -> None:
    goto(bars(bar0) + off)
    play_piano_peal(f0=f0, cells=cells, amp=amp, tuning="pure", register=reg, piano_id=piano_id, pedal=pedal, roll=roll, accent=accent, advance=True)


def piano1_spectral_bar(
    bar_i: int, bass_oct: Sequence[float] | None, seq: Sequence[float], *, f0: float | None = None,
    bass_amp: float = 0.27, run_amp: float = 0.21, accent: float = 1.22, pedal_max: float = 2.6, step: float = 0.5,
) -> None:
    """Assertive Piano I low bass strike + crisp spectral cascade in 6/4."""
    if f0 is not None:
        bass_oct, seq = _p(f0, bass_oct), _p(f0, seq)
    if bass_oct is not None:
        goto(bars(bar_i - 1) + 0.022)
        play_piano_chord(bass_oct, amp=min(bass_amp, 0.28), dur=1.9, piano_id=1, pedal=min(4.8, pedal_max * 1.85), roll=0.022, accent=accent * 1.02, advance=False)
    for k, m_n in enumerate(seq):
        off = 0.055 if (k == 0 and bass_oct is not None) else (0.022 if k == 0 else k * step)
        goto(bars(bar_i - 1) + off)
        is_acc = (k % 3 == 0) if abs(step - 0.5) < 1e-4 else (k % 4 == 0)
        play_piano(m_n, amp=run_amp + (0.045 if is_acc else 0.0), dur=step * 0.95, piano_id=1, pedal=max(0.45, min(pedal_max, 5.4 - k * step)), accent=accent if is_acc else max(1.04, accent - 0.10))


def piano2_contrary_bar(
    bar_i: int, f0_cur: float, p_seq: Sequence[float], *,
    run_amp: float = 0.21, accent: float = 1.22, pedal_max: float = 2.5, step: float = 0.5,
) -> None:
    """Assertive Piano II high contrary-motion spectral arpeggio torrent."""
    for k, pn in enumerate(p_seq):
        goto(bars(bar_i - 1) + k * step + 0.028)
        is_acc = k in (0, 6) if len(p_seq) == 12 else (k % 4 == 0)
        play_piano(partial_midi(pn, f0_cur), amp=run_amp + (0.050 if is_acc else 0.015 * (k % 3 == 0)), dur=step * 0.95, piano_id=2, pedal=max(0.45, min(pedal_max, 5.4 - k * step)), accent=accent if is_acc else max(1.05, accent - 0.09))


TORCH_PANS = (-0.58, -0.22, +0.22, +0.58, +0.22, -0.22)


def mallet_pillar_bar(
    bar_i: int, pil_pair: tuple[Sequence[float], Sequence[float]] | None, ch_seq: Sequence[float],
    v_seq: Sequence[float | Sequence[float]], t_idx: int, *, f0: float | None = None, stop: str = "principal",
    org_amp: float = 0.128, ch_amp: float = 0.112, vib_amp: float = 0.24,
    sub_echo: Sequence[float] | None = None, org_tri: Sequence[Sequence[float]] | None = None, short_last: bool = False,
) -> int:
    """4-against-6 rotating torchlight chimes + vibraphone (+ optional 0.75b echo & 2+2+2 organ)."""
    if f0 is not None:
        pil_pair, ch_seq, v_seq, sub_echo, org_tri = _p(f0, pil_pair), _p(f0, ch_seq), _p(f0, v_seq), _p(f0, sub_echo), _p(f0, org_tri)
    events: list[tuple[float, str, object]] = []
    if org_tri is not None:
        for j_tri, ch_org in enumerate(org_tri):
            events.append((j_tri * 2.0 + 0.018, "org_tri", ch_org))
    for k_step in range(4):
        off_b = k_step * 1.5 + (0.038 if k_step == 0 else 0.020)
        if pil_pair is not None and org_tri is None and k_step in (0, 2):
            events.append((off_b, "pil", pil_pair[0] if k_step == 0 else pil_pair[1]))
        is_last = short_last and k_step == 3
        events.append((off_b + 0.012, "chime", (k_step, is_last, t_idx)))
        t_idx += 1
        events.append((off_b + 0.028, "vib", (k_step, is_last)))
        if sub_echo is not None and k_step < len(sub_echo) and sub_echo[k_step] is not None and not is_last:
            events.append((k_step * 1.5 + 0.77, "echo", (k_step, sub_echo[k_step])))
    events.sort(key=lambda x: x[0])
    for ev_off, ev_kind, payload in events:
        goto(bars(bar_i - 1) + ev_off)
        if ev_kind == "org_tri":
            play_organ_chord(payload, amp=org_amp, dur=1.75, release=0.20, stop=stop, pan=-0.16, stagger=0.0, cutoff=_organ_cutoff(stop))
        elif ev_kind == "pil":
            play_organ_chord(payload, amp=org_amp, dur=2.55, release=0.22, stop=stop, pan=-0.18, stagger=0.0, cutoff=_organ_cutoff(stop))
        elif ev_kind == "chime":
            k_s, is_l, ti = payload
            play_hand_chime(ch_seq[k_s], amp=ch_amp if k_s in (0, 2) else ch_amp * 0.85, dur=1.05 if is_l else 1.30, pan=TORCH_PANS[ti % 6])
        elif ev_kind == "vib":
            k_s, is_l = payload
            play_vibraphone(v_seq[k_s], amp=vib_amp, dur=0.95 if is_l else 1.55, release=0.35 if is_l else 0.58, pan=+0.24 if (k_s % 2 == 0) else -0.18)
        elif ev_kind == "echo":
            k_s, ech_n = payload
            play_vibraphone(ech_n, amp=vib_amp * 0.78, dur=0.72, release=0.30, pan=-0.26 if (k_s % 2 == 0) else +0.30)
    return t_idx


def _hum_bi(tag: str, bar_i: int, idx: int, salt: int = 0) -> float:
    """Deterministic local bipolar hash in `[-1.0, +1.0]`."""
    h = (bar_i * 73856093) ^ (idx * 19349663) ^ (salt * 83492791)
    for ch in tag:
        h = ((h * 16777619) ^ ord(ch)) & 0xFFFFFFFF
    h = ((h >> 16) ^ h) * 0x45D9F3B & 0xFFFFFFFF
    h = ((h >> 16) ^ h) & 0xFFFFFFFF
    return (h / 2147483647.5) - 1.0


def piano_bravura_bar(
    bar_i: int, piano_id: int, seq: Sequence[float | Sequence[float] | None], *, f0: float | None = None,
    anchors: Sequence[tuple[float, Sequence[float]]] | None = None, step: float = 0.25,
    offsets: Sequence[float] | None = None, start_off: float = 0.0, bass_amp: float = 0.28,
    run_amp: float = 0.20, accent: float = 1.26, acc_indices: Sequence[int] | None = None,
    pedal_max: float = 1.45, secco_unaccented: bool = False, p_off_override: float | None = None,
    anc_grace: float = 0.032, humanize: float = 0.0,
) -> None:
    """Virtuosic Piano I/II toccata, dyad, triplet, or 16th-note cascade engine."""
    if f0 is not None:
        seq = _p(f0, seq)
        anchors = [(t, _p(f0, ch)) for t, ch in anchors] if anchors else anchors
    h_amt = _clamp(float(humanize), 0.0, 1.5)
    p_tag = f"p{int(piano_id)}"
    p_off = float(p_off_override) if p_off_override is not None else (0.016 if int(piano_id) == 1 else 0.040)
    anchor_map = {round(float(a_t), 3): a_ch for a_t, a_ch in (anchors or ())}

    flat_pitches = []
    if h_amt > 0.0:
        for it in seq:
            if it is not None:
                flat_pitches.append(sum(float(x) for x in it) / max(1, len(it)) if isinstance(it, (list, tuple)) else float(it))
    p_lo = min(flat_pitches) if flat_pitches else 60.0
    p_span = max(6.0, max(flat_pitches) - p_lo) if flat_pitches else 12.0

    events: list[tuple[float, str, object]] = []
    anc_sched: dict[float, float] = {}
    for a_idx, (a_t, a_ch) in enumerate(sorted(anchor_map.items())):
        a_jit = (0.008 * h_amt * _hum_bi(p_tag, bar_i, a_idx, 11)) if h_amt > 0.0 else 0.0
        a_ev_t = max(0.002, a_t + p_off + a_jit)
        anc_sched[a_t] = a_ev_t
        events.append((a_ev_t, "anchor", (a_idx, a_ch)))

    acc_set, n_tot = (set(acc_indices) if acc_indices is not None else None), len(seq)
    for k, item in enumerate(seq):
        if item is None:
            continue
        if offsets is not None:
            t_nom = round(float(offsets[k]), 4)
            step_k = (float(offsets[k + 1]) - float(offsets[k])) if (k + 1 < len(offsets)) else (BAR_LEN - float(offsets[k]))
        else:
            t_nom, step_k = round(float(start_off) + k * float(step), 4), float(step)
        near_anc = [anc_sched[a_t] for a_t in anchor_map if abs(t_nom - a_t) < 0.02]
        has_anc = bool(near_anc)
        ev_t = t_nom + p_off + (float(anc_grace) if has_anc else 0.0)
        is_acc = (k in acc_set) if acc_set is not None else (k % (4 if n_tot >= 20 else 3) == 0)
        if h_amt > 0.0:
            agogic = 0.007 * math.sin(2.0 * math.pi * (t_nom / BAR_LEN) + (0.4 if int(piano_id) == 1 else 2.1))
            jit = 0.0135 * _hum_bi(p_tag, bar_i, k, 23) * (0.65 if (k == 0 or has_anc) else 1.0)
            ev_t = _clamp(max((max(near_anc) + 0.026) if has_anc else 0.003, ev_t + h_amt * (agogic + jit)), 0.003, BAR_LEN - 0.024)
        events.append((ev_t, "run", (k, t_nom, item, is_acc, step_k)))

    events.sort(key=lambda x: (x[0], 0 if x[1] == "anchor" else 1))
    for ev_t, kind, payload in events:
        if ev_t >= BAR_LEN - 0.02:
            continue
        goto(bars(bar_i - 1) + ev_t)
        if kind == "anchor":
            a_idx, a_ch = payload
            b_scale = (1.0 + 0.04 * h_amt * _hum_bi(p_tag, bar_i, a_idx, 31)) if h_amt > 0.0 else 1.0
            a_roll = (0.016 + 0.006 * h_amt * _hum_bi(p_tag, bar_i, a_idx, 37)) if h_amt > 0.0 else 0.014
            play_piano_chord(a_ch, amp=min(bass_amp * b_scale, 0.30), dur=1.75, piano_id=piano_id, pedal=min(3.8, max(1.9, pedal_max * 1.9)), roll=max(0.008, a_roll), accent=accent * (1.04 + (0.03 * h_amt * _hum_bi(p_tag, bar_i, a_idx, 41) if h_amt > 0.0 else 0.0)), advance=False)
        else:
            k, t_nom, item, is_acc, step_k = payload
            a_cur = run_amp + (0.048 if is_acc else 0.0)
            acc_cur = accent if is_acc else max(1.04, accent - 0.12)
            dyad_roll, dur_mul = 0.010, 0.92
            if h_amt > 0.0:
                p_mid = sum(float(x) for x in item) / max(1, len(item)) if isinstance(item, (list, tuple)) else float(item)
                arch = ((p_mid - p_lo) / p_span) - 0.5
                is_16th_off = abs((t_nom * 2.0) - round(t_nom * 2.0)) > 0.18
                metric_w = -0.042 if (is_16th_off and not is_acc) else (0.018 if is_acc else 0.0)
                a_cur *= 1.0 + h_amt * (0.085 * arch + metric_w + 0.048 * _hum_bi(p_tag, bar_i, k, 53))
                acc_cur += h_amt * (0.045 * _hum_bi(p_tag, bar_i, k, 59) - (0.03 if is_16th_off and not is_acc else 0.0))
                dyad_roll = max(0.006, 0.012 + 0.005 * h_amt * _hum_bi(p_tag, bar_i, k, 61))
                dur_mul = 0.92 + 0.06 * h_amt * _hum_bi(p_tag, bar_i, k, 67)
            ped_cur = 0.0 if (secco_unaccented and not is_acc) else max(0.38, min(pedal_max, 5.55 - t_nom))
            if isinstance(item, (list, tuple)):
                play_piano_chord(item, amp=min(a_cur * 0.90, 0.235), dur=max(0.18, step_k * dur_mul), piano_id=piano_id, pedal=ped_cur, secco=(secco_unaccented and not is_acc), roll=dyad_roll, accent=acc_cur, advance=False)
            else:
                play_piano(item, amp=a_cur, dur=max(0.18, step_k * dur_mul), piano_id=piano_id, pedal=ped_cur, secco=(secco_unaccented and not is_acc), accent=acc_cur)


def mallet_virtuoso_bar(
    bar_i: int, org_events: Sequence[tuple[float, Sequence[float], float]],
    ch_events: Sequence[tuple[float, float | Sequence[float]]],
    vib_events: Sequence[tuple[float, float | Sequence[float]]], t_idx: int, *, f0: float | None = None,
    stop: str = "principal", org_amp: float = 0.130, ch_amp: float = 0.116, vib_amp: float = 0.26,
    bowed_halo: tuple[float, float | Sequence[float], float] | None = None,
    org_off: float = 0.062, ch_off: float = 0.086, vib_off: float = 0.110, humanize: float = 0.0,
) -> int:
    """Polyrhythmic organ + rotating hand-chime + vibraphone filigree engine."""
    if f0 is not None:
        org_events = [(t, _p(f0, ch), d) for t, ch, d in org_events]
        ch_events = [(t, _p(f0, n)) for t, n in ch_events]
        vib_events = [(t, _p(f0, n)) for t, n in vib_events]
        if bowed_halo is not None:
            bowed_halo = (bowed_halo[0], _p(f0, bowed_halo[1]), bowed_halo[2])
    h_amt = _clamp(float(humanize), 0.0, 1.5)
    evs: list[tuple[float, str, object]] = []
    for idx_o, (o_off, o_ch, o_dur) in enumerate(org_events):
        o_jit = (0.010 * h_amt * _hum_bi("org", bar_i, idx_o, 13)) if h_amt > 0.0 else 0.0
        evs.append((max(0.002, float(o_off) + float(org_off) + (0.006 * h_amt if float(o_off) == 0.0 else 0.0) + o_jit), "org", (idx_o, o_ch, float(o_dur))))
    for idx_c, (c_off, c_n) in enumerate(ch_events):
        c_jit = (0.015 * h_amt * _hum_bi("chm", bar_i, idx_c, 17)) if h_amt > 0.0 else 0.0
        evs.append((max(0.004, float(c_off) + float(ch_off) + c_jit), "chime", (idx_c, c_n, t_idx)))
        t_idx += 1
    for idx_v, (v_off, v_n) in enumerate(vib_events):
        v_jit = (0.014 * h_amt * _hum_bi("vib", bar_i, idx_v, 29)) if h_amt > 0.0 else 0.0
        v_t = max(0.005, float(v_off) + float(vib_off) + v_jit)
        if h_amt > 0.0 and isinstance(v_n, (list, tuple)) and len(v_n) == 2 and not _is_pitch_curve(v_n):
            spread_b = 0.008 + 0.005 * abs(_hum_bi("vsp", bar_i, idx_v, 33))
            n_lo, n_hi = (v_n[0], v_n[1]) if float(v_n[0]) <= float(v_n[1]) else (v_n[1], v_n[0])
            lead_hi = _hum_bi("vld", bar_i, idx_v, 39) > 0.25
            evs.append((v_t, "vib_single", (idx_v, n_hi if lead_hi else n_lo, 0.75 if lead_hi else 0.67)))
            evs.append((min(BAR_LEN - 0.024, v_t + spread_b * h_amt), "vib_single", (idx_v, n_lo if lead_hi else n_hi, 0.67 if lead_hi else 0.75)))
        else:
            evs.append((v_t, "vib", (idx_v, v_n)))
    if bowed_halo is not None:
        evs.append((float(bowed_halo[0]) + 0.132, "bow", (bowed_halo[1], float(bowed_halo[2]))))

    evs.sort(key=lambda x: x[0])
    for ev_off, kind, payload in evs:
        if ev_off >= BAR_LEN - 0.02:
            continue
        goto(bars(bar_i - 1) + ev_off)
        if kind == "org":
            idx_o, o_ch, o_dur = payload
            o_s = (1.0 + 0.04 * h_amt * _hum_bi("org", bar_i, idx_o, 43)) if h_amt > 0.0 else 1.0
            d_s = (1.0 + 0.03 * h_amt * _hum_bi("org", bar_i, idx_o, 47)) if h_amt > 0.0 else 1.0
            play_organ_chord(o_ch, amp=org_amp * o_s, dur=o_dur * d_s, release=0.20, stop=stop, pan=-0.18, stagger=0.0, cutoff=_organ_cutoff(stop))
        elif kind == "chime":
            idx_c, c_n, ti = payload
            base_c = ch_amp * (0.93 + 0.05 * math.cos(idx_c * 1.1) + 0.06 * h_amt * _hum_bi("chm", bar_i, idx_c, 51)) if h_amt > 0.0 else (ch_amp if (idx_c % 2 == 0) else ch_amp * 0.86)
            c_dur = 1.15 + (0.10 * h_amt * _hum_bi("chm", bar_i, idx_c, 57) if h_amt > 0.0 else 0.0)
            play_hand_chime(c_n, amp=base_c, dur=c_dur, pan=TORCH_PANS[ti % 6])
        elif kind == "vib":
            idx_v, v_n = payload
            base_v = vib_amp * (0.92 + 0.05 * math.cos(idx_v * 0.9) + 0.06 * h_amt * _hum_bi("vib", bar_i, idx_v, 63)) if h_amt > 0.0 else (vib_amp if (idx_v % 2 == 0) else vib_amp * 0.84)
            v_dur = 0.95 + (0.09 * h_amt * _hum_bi("vib", bar_i, idx_v, 71) if h_amt > 0.0 else 0.0)
            play_vibraphone(v_n, amp=base_v, dur=v_dur, release=0.38, pan=+0.26 if (idx_v % 2 == 0) else -0.22)
        elif kind == "vib_single":
            idx_v, single_n, wt_dyad = payload
            phr_v = 0.93 + 0.05 * math.cos(idx_v * 0.9) + 0.055 * h_amt * _hum_bi("vib", bar_i, idx_v, 63)
            v_dur = 0.95 + 0.09 * h_amt * _hum_bi("vib", bar_i, idx_v, 71)
            play_vibraphone(single_n, amp=vib_amp * wt_dyad * phr_v, dur=v_dur, release=0.38, pan=(+0.26 if (idx_v % 2 == 0) else -0.22) + (0.04 if wt_dyad > 0.70 else -0.04))
        elif kind == "bow":
            play_vibraphone(payload[0], amp=vib_amp * 0.62, dur=payload[1], bowed=True, pan=+0.14)
    return t_idx


def _organ_cutoff(stop: str) -> float:
    st = str(stop).strip().lower()
    if st in ("full", "cathedral", "plenum", "tutti", "grand"):
        return 18000.0
    if st in ("flute", "gedackt", "soft"):
        return 8500.0
    return 14500.0


@contextmanager
def kykeon_piano_fx():
    with fx("eq", low_shelf=-0.6, low_freq=140.0, mid_gain=-3.2, mid_freq=380.0, mid_q=0.9, high_shelf=5.8, high_freq=4400.0):
        with fx("eq", mid_gain=2.6, mid_freq=3000.0, mid_q=0.85, high_shelf=3.4, high_freq=9500.0):
            yield


def eq_voiced(*stages: dict):
    def deco(fn):
        @functools.wraps(fn)
        def wrapped():
            def _run(i: int):
                if i >= len(stages):
                    fn()
                else:
                    with fx("eq", **stages[i]):
                        _run(i + 1)
            _run(0)
        return wrapped
    return deco


choir_diction = eq_voiced(
    dict(mid_gain=-2.0, mid_freq=360.0, mid_q=1.0, high_shelf=5.4, high_freq=4800.0),
    dict(mid_gain=2.6, mid_freq=2700.0, mid_q=0.85, high_shelf=5.0, high_freq=10500.0),
)
mallet_sparkle = eq_voiced(
    dict(mid_gain=-2.8, mid_freq=340.0, mid_q=1.0, high_shelf=5.5, high_freq=4500.0),
    dict(mid_gain=2.4, mid_freq=3200.0, mid_q=0.85, high_shelf=4.0, high_freq=10000.0),
)
drum_slap = eq_voiced(
    dict(low_shelf=-0.8, low_freq=115.0, mid_gain=-1.8, mid_freq=330.0, mid_q=1.0, high_shelf=5.6, high_freq=4800.0),
    dict(mid_gain=2.8, mid_freq=2800.0, mid_q=0.9, high_shelf=5.0, high_freq=10500.0),
)
metals_clarity = eq_voiced(
    dict(low_shelf=-0.8, low_freq=130.0, mid_gain=-1.6, mid_freq=420.0, mid_q=1.0, high_shelf=6.0, high_freq=4800.0),
    dict(mid_gain=2.5, mid_freq=3400.0, mid_q=0.85, high_shelf=5.5, high_freq=10500.0),
)
bells_shimmer = eq_voiced(
    dict(mid_gain=-1.4, mid_freq=360.0, mid_q=1.0, high_shelf=4.5, high_freq=5000.0),
    dict(high_shelf=3.0, high_freq=10500.0),
)


# ============================================================================
# 4. INSTRUMENT & VOCAL THREADS
# ============================================================================

@kykeon_piano_fx()
def thread_piano_1() -> None:
    # Section 1: Initiatio Pulsus (Bars 1–20)
    for bar_i, bass_o, seq in [
        (1, [D_P2, D_P4], [D_P3, D_P4, D_P6, D_P7, D_P8, D_P6]),
        (2, None, [D_P4, D_P6, D_P7, D_P8, D_P10, D_P8]),
        (3, [D_P2, D_P4], [D_P3, D_P4, D_P6, D_P8, D_P10, D_P7]),
        (4, [D_P2, D_P3], [D_P4, D_P6, D_P7, D_P9, D_P10, D_P12]),
    ]:
        if bass_o:
            goto(bars(bar_i - 1) + 0.022)
            play_piano_chord(bass_o, amp=0.24, dur=2.2, piano_id=1, pedal=2.8, roll=0.018, accent=1.20, advance=False)
        for k, m_n in enumerate(seq):
            goto(bars(bar_i - 1) + (0.055 if (k == 0 and bass_o) else (0.022 if k == 0 else float(k))))
            play_piano(m_n, amp=0.21 + 0.04 * (k in (0, 3)), dur=0.88, piano_id=1, pedal=1.8, accent=1.18 if k in (0, 3) else 1.08)

    ost_s1_d = [([D_P2, D_P4, D_P6], 1.5), ([D_P3, D_P6, D_P8], 1.5), ([D_P4, D_P7], 1.0), ([D_P6, D_P9], 1.0), ([D_P8, D_P10], 1.0)]
    for bar0, sp_bar, sp_seq in [
        (4, 6, [D_P3, D_P4, D_P6, D_P7, D_P8, D_P9, D_P10, D_P12, D_P10, D_P8, D_P7, D_P6]),
        (6, 8, [D_P4, D_P6, D_P7, D_P8, D_P10, D_P11, D_P12, D_P14, D_P12, D_P10, D_P8, D_P7]),
    ]:
        goto(bars(bar0) + 0.022)
        for ch_n, ch_d in ost_s1_d:
            play_piano_chord(ch_n, amp=0.25, dur=ch_d, piano_id=1, pedal=1.35, roll=0.014, accent=1.22, advance=True)
        piano1_spectral_bar(sp_bar, [D_P2, D_P4], sp_seq, bass_amp=0.25, run_amp=0.195, accent=1.18, pedal_max=2.1)

    for bar_i, bass_o, seq in [
        (9, [EB_P1, EB_P2], [EB_P2, EB_P3, EB_P4, EB_P6, EB_P7, EB_P8, EB_P10, EB_P11, EB_P12, EB_P10, EB_P8, EB_P6]),
        (10, [EB_P2, EB_P3], [EB_P3, EB_P4, EB_P6, EB_P7, EB_P8, EB_P10, EB_P11, EB_P12, EB_P14, EB_P12, EB_P10, EB_P7]),
        (11, [EB_P1, EB_P2], [EB_P4, EB_P6, EB_P7, EB_P8, EB_P11, EB_P12, D_P12, D_P10, D_P8, D_P7, D_P6, D_P4]),
        (12, [D_P1, D_P2], [D_P3, D_P4, D_P6, D_P7, D_P8, D_P10, D_P12, D_P14, D_P12, D_P10, D_P8, D_P6]),
    ]:
        piano1_spectral_bar(bar_i, bass_o, seq, bass_amp=0.26, run_amp=0.20, accent=1.22, pedal_max=2.2)

    for bar_i, ch_set in [
        (13, [([D_P2, D_P4], 1.5), ([D_P3, D_P6], 1.5), ([D_P4, D_P8], 1.0), ([D_P6, D_P10], 1.0), ([D_P7, D_P12], 1.0)]),
        (14, [([D_P2, D_P5], 1.5), ([D_P4, D_P7], 1.5), ([D_P6, D_P9], 1.0), ([D_P7, D_P10], 1.0), ([D_P8, D_P12], 1.0)]),
        (15, [([G_P1, G_P2], 1.5), ([G_P2, G_P4], 1.5), ([G_P3, G_P6], 1.0), ([G_P4, G_P7], 1.0), ([G_P5, G_P8], 1.0)]),
        (16, [([G_P2, G_P4], 1.5), ([G_P3, G_P6], 1.5), ([G_P4, G_P8], 1.0), ([G_P6, G_P9], 1.0), ([G_P7, G_P10], 1.0)]),
    ]:
        goto(bars(bar_i - 1) + 0.022)
        for ch_n, ch_d in ch_set:
            play_piano_chord(ch_n, amp=0.26, dur=ch_d, piano_id=1, pedal=1.4, roll=0.015, accent=1.24, advance=True)

    _peal(16, 0.022, F_A, ((12.0, 2.0), (14.0, 2.0), (16.0, 2.0), (12.0, 2.0), (10.0, 2.0), (8.0, 1.9)), 0.28, 1, pedal=2.8, accent=1.32)
    for bar_i, seq in [
        (19, [A_P2, A_P3, A_P4, A_P5, A_P6, A_P7, A_P8, A_P10, A_P9, A_P8, A_P6, A_P4]),
        (20, [A_P2, A_P4, A_P5, A_P6, A_P7, A_P8, A_P10, A_P12, A_P10, A_P8, A_P7, A_P5]),
    ]:
        piano1_spectral_bar(bar_i, [A_P1, A_P2], seq, bass_amp=0.27, run_amp=0.205, accent=1.24, pedal_max=2.2)

    # Section 2: Machina Kykeon (Bars 21–28; Bars 21–24 humanized)
    hum_p1 = dict(p_off_override=0.010, anc_grace=0.016, humanize=1.0)
    piano_bravura_bar(
        21, 1,
        [[D_P4, D_P8], D_P6, D_P7, D_P10, [D_P8, D_P12], D_P11, D_P14, D_P16, D_P14, D_P12, [D_P10, D_P14], D_P8, D_P7, D_P6,
         FS_P3, FS_P4, FS_P6, FS_P7, [FS_P8, FS_P12], FS_P10, FS_P11, FS_P12, FS_P14, FS_P16],
        anchors=[(0.0, [D_P1, D_P2]), (3.5, [FS_P1, FS_P2])], step=0.25, bass_amp=0.27, run_amp=0.195, accent=1.28,
        acc_indices=(0, 4, 10, 14, 18, 22), pedal_max=1.35, **hum_p1,
    )
    piano_bravura_bar(
        22, 1,
        [EB_P3, EB_P4, EB_P6, EB_P7, [EB_P8, EB_P11], EB_P12, EB_P14, EB_P11, EB_P8,
         BB_P4, BB_P5, BB_P6, BB_P8, [BB_P10, BB_P14], BB_P12, BB_P15, BB_P18, BB_P15],
        anchors=[(0.0, [EB_P1, EB_P2]), (3.0, [BB_P1, BB_P2])],
        offsets=(0.00, 0.25, 0.50, 0.75, 1.00, 1.50, 2.00, 2.25, 2.50, 3.00, 3.25, 3.50, 3.75, 4.00, 4.50, 5.00, 5.25, 5.50),
        bass_amp=0.28, run_amp=0.20, accent=1.28, acc_indices=(0, 4, 6, 9, 13, 15), pedal_max=1.45, **hum_p1,
    )
    _peal(22, 0.012, F_BB, ((16.0, 1.52), (12.0, 1.42)), 0.285, 1, reg="great", pedal=2.4, roll=0.021, accent=1.34)
    piano_bravura_bar(
        23, 1, [C_P2, C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P11, [C_P10, C_P12], C_P14, C_P16, C_P12],
        anchors=[(3.0, [C_SUB, C_P1])], step=0.25, start_off=3.0, bass_amp=0.285, run_amp=0.20, accent=1.30,
        acc_indices=(0, 4, 8, 10), pedal_max=1.35, **hum_p1,
    )
    piano_bravura_bar(
        24, 1,
        [FS_P3, FS_P4, FS_P6, FS_P8, [FS_P10, FS_P12], FS_P14, FS_P12, FS_P10, FS_P8, FS_P6,
         A_P2, A_P3, A_P4, A_P5, A_P6, A_P7, [A_P8, A_P12], A_P10, A_P11, A_P12, [A_P10, A_P14], A_P12, A_P14, [A_P12, A_P16]],
        anchors=[(0.0, [FS_P1, FS_P2]), (2.5, [A_SUB, A_P1])], step=0.25, bass_amp=0.29, run_amp=0.205, accent=1.32,
        acc_indices=(0, 4, 10, 16, 20, 23), pedal_max=1.40, **hum_p1,
    )
    piano_bravura_bar(
        25, 1,
        [G_P2, G_P3, G_P4, G_P6, G_P7, G_P8, [G_P8, G_P12], G_P10, G_P9, G_P8, G_P7, G_P6,
         G_P4, G_P6, G_P7, G_P8, [G_P10, G_P14], G_P12, G_P11, G_P10, G_P8, None, G_P6, None],
        anchors=[(0.0, [G_P1, G_P2]), (3.0, [G_P2, G_P3])], step=0.25, bass_amp=0.265, run_amp=0.195, accent=1.25,
        acc_indices=(0, 6, 12, 16, 20), pedal_max=1.55,
    )
    for bar_i, bass_o, seq in [
        (26, [G_P2, G_P3], [G_P3, G_P4, G_P6, G_P7, G_P8, G_P9, G_P10, G_P12, G_P11, G_P10, G_P8, G_P6]),
        (27, [BB_P2, BB_P4], [BB_P4, BB_P6, BB_P8, BB_P9, BB_P10, BB_P11, BB_P12, BB_P15, BB_P14, BB_P12, BB_P10, BB_P8]),
    ]:
        piano1_spectral_bar(bar_i, bass_o, seq, bass_amp=0.26, run_amp=0.205, accent=1.24, pedal_max=2.3)
    # Bar 28: half-bar run over sustained bass octave
    goto(bars(27) + 0.022)
    play_piano_chord([D_P1, D_P2], amp=0.26, dur=5.65, piano_id=1, pedal=5.75, roll=0.022, accent=1.24 * 1.02, advance=False)
    for k, m_n in enumerate([D_P3, D_P4, D_P6, D_P7, D_P8, D_P10]):
        goto(bars(27) + (0.055 if k == 0 else k * 0.5))
        is_acc = k % 3 == 0
        play_piano(m_n, amp=0.205 + (0.045 if is_acc else 0.0), dur=0.5 * 0.95, piano_id=1, pedal=max(0.35, min(2.3, 2.7 - k * 0.5)), accent=1.24 if is_acc else 1.14)

    # Section 3: Ekstasis Threshold (Bars 29–48)
    ekstasis_p1 = [
        (29, [D_P1, D_P2], [D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9, D_P10, D_P9, D_P8, D_P7, D_P6]),
        (30, [D_P2, D_P3], [D_P4, D_P5, D_P6, D_P7, D_P8, D_P9, D_P10, D_P12, D_P10, D_P9, D_P8, D_P6]),
        (31, [D_P1, D_P2], [D_P4, D_P6, D_P7, D_P8, D_P10, D_P11, D_P12, D_P14, D_P12, D_P11, D_P10, D_P8]),
        (32, [D_P2, D_P4], [D_P5, D_P6, D_P7, D_P8, D_P10, D_P11, D_P12, D_P15, D_P14, D_P12, D_P10, D_P8]),
        (33, [G_P1, G_P2], [G_P2, G_P3, G_P4, G_P6, G_P7, G_P8, G_P10, G_P11, G_P12, G_P10, G_P8, G_P6]),
        (34, [D_P1, D_P2], [D_P4, D_P6, D_P7, D_P8, D_P10, D_P11, D_P13, D_P14, D_P12, D_P11, D_P9, D_P7]),
        (35, [BB_P2, BB_P4], [BB_P4, BB_P6, BB_P8, BB_P9, BB_P10, BB_P11, BB_P12, BB_P14, BB_P12, BB_P10, BB_P9, BB_P8]),
        (36, [BB_P3, BB_P4], [BB_P5, BB_P6, BB_P8, BB_P10, BB_P11, BB_P12, BB_P15, BB_P14, BB_P12, BB_P11, BB_P10, BB_P8]),
        (37, [BB_P2, BB_P3], [BB_P4, BB_P5, BB_P6, BB_P8, BB_P10, BB_P11, BB_P12, BB_P16, BB_P15, BB_P12, BB_P10, BB_P8]),
        (38, [BB_P3, BB_P5], [BB_P6, BB_P8, BB_P9, BB_P10, BB_P11, BB_P12, BB_P14, BB_P16, BB_P15, BB_P12, BB_P11, BB_P9]),
        (39, [BB_P2, BB_P4], [BB_P4, BB_P6, BB_P8, BB_P10, BB_P11, BB_P12, BB_P15, BB_P18, BB_P16, BB_P14, BB_P12, BB_P10]),
        (40, [BB_P3, BB_P4], [BB_P5, BB_P8, BB_P10, BB_P11, BB_P12, BB_P14, C_P6, C_P7, C_P8, C_P7, C_P6, C_P4]),
        (41, [C_P1, C_P2], [C_P2, C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P7, C_P6, C_P5, C_P4, C_P3]),
        (42, [C_P1, C_P2], [C_P2, C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P9, C_P8, C_P7, C_P6, C_P4]),
        (43, [C_P1, C_P2], [C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P9, C_P10, C_P9, C_P8, C_P7, C_P5]),
        (44, [C_P1, C_P3], [C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P10, C_P11, C_P10, C_P8, C_P7, C_P6]),
        (45, [C_P1, C_P2], [C_P2, C_P4, C_P5, C_P6, C_P7, C_P8, C_P9, C_P10, C_P11, C_P10, C_P8, C_P6]),
        (46, [C_P1, C_P2], [C_P3, C_P4, C_P6, C_P7, C_P8, C_P9, C_P10, C_P12, C_P11, C_P10, C_P8, C_P7]),
        (47, [C_P1, C_P2], [C_P2, C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P9, C_P10, C_P9, C_P8, C_P6]),
        (48, [C_P1, C_P2], [C_P3, C_P4, C_P5, C_P6, C_P7, C_P8, C_P9, C_P10, C_P12, C_P10, C_P8, C_P7]),
    ]
    for idx_e, (bar_i, bass_o, seq) in enumerate(ekstasis_p1):
        if 35 <= bar_i <= 38:
            # Persephone subterranean clearing: una corda pulse + open-string F_BB bloom
            goto(bars(bar_i - 1) + 0.022)
            play_piano_chord(bass_o, amp=0.180, dur=2.6, piano_id=1, pedal=3.6, una_corda=True, roll=0.024, accent=0.98, advance=False)
            if bar_i in (35, 37):
                play_piano_resonance(F_BB, 11.4, amp=0.062, attack=0.65, piano_id=1, advance=False)
            for k_u, m_u in enumerate(seq[::2]):
                goto(bars(bar_i - 1) + (0.060 if k_u == 0 else float(k_u)))
                play_piano(m_u, amp=0.160 + (0.022 if k_u in (0, 3) else 0.0), dur=0.95, piano_id=1, pedal=2.4, una_corda=True, accent=0.98)
            continue
        prog = idx_e / 19.0
        piano1_spectral_bar(bar_i, bass_o, seq, bass_amp=0.25 + 0.05 * prog, run_amp=0.195 + 0.035 * prog, accent=1.18 + 0.12 * prog, pedal_max=2.5)

    # Section 4: The Blinding Abyss (Bars 49–70)
    # Stage A (Bars 49–52)
    _peal(48, 0.018, F_C * 0.5, ((8.0, 4.0), (12.0, 1.94)), 0.285, 1, reg="great", pedal=3.8, roll=0.024, accent=1.34)
    _peal(49, 0.018, F_C * 0.5, ((12.0, 2.0), (14.0, 2.0), (16.0, 1.94)), 0.29, 1, reg="great", pedal=2.7, roll=0.022, accent=1.34)
    _peal(50, 0.018, F_EB, ((8.0, 1.5), (11.0, 1.5), (12.0, 1.5), (16.0, 1.44)), 0.295, 1, reg="great", pedal=2.1, roll=0.020, accent=1.34)
    piano_bravura_bar(
        52, 1, [[G_P4, G_P8], [G_P6, G_P9], [G_P7, G_P10], [G_P8, G_P12], G_P10, [G_P11, G_P14], G_P12, [G_P12, G_P16]],
        anchors=[(0.0, [G_P1, G_P2]), (3.0, [G_P2, G_P3])], offsets=(0.00, 1.50, 2.50, 3.00, 4.00, 4.50, 5.00, 5.50),
        bass_amp=0.285, run_amp=0.215, accent=1.30, acc_indices=(0, 1, 3, 5, 7), pedal_max=1.85,
    )
    # Stage B (Bars 53–58)
    _peal(52, 0.018, F_A, ((16.0, 1.5), (12.0, 1.5), (14.0, 1.5), (10.0, 1.44)), 0.29, 1, reg="great", pedal=2.1, roll=0.022, accent=1.34)
    piano_bravura_bar(
        54, 1,
        [BB_P4, BB_P6, BB_P8, [BB_P9, BB_P12], BB_P10, BB_P11, [BB_P10, BB_P15], BB_P12, BB_P10,
         BB_P5, BB_P6, BB_P8, [BB_P10, BB_P14], BB_P11, BB_P12, [BB_P12, BB_P16], BB_P15, [BB_P14, BB_P18]],
        anchors=[(0.0, [BB_P1, BB_P2]), (3.0, [BB_P2, BB_P4])], step=1.0 / 3.0, bass_amp=0.28, run_amp=0.198, accent=1.28,
        acc_indices=(0, 3, 6, 9, 12, 15, 17), pedal_max=1.55,
    )
    for bar_i, bass_o, seq24 in [
        (55, [FS_P2, FS_P3], [FS_P3, FS_P4, FS_P5, FS_P6, FS_P7, FS_P8, FS_P9, FS_P10, FS_P11, FS_P12, FS_P14, FS_P16,
                              FS_P14, FS_P12, FS_P11, FS_P10, FS_P9, FS_P8, FS_P7, FS_P6, FS_P8, FS_P10, FS_P12, FS_P8]),
        (56, [D_P1, D_P2], [D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9, D_P10, D_P11, D_P12, D_P14, D_P16,
                            D_P15, D_P14, D_P12, D_P11, D_P10, D_P8, D_P7, D_P6, D_P8, D_P10, D_P12, D_P14]),
    ]:
        piano1_spectral_bar(bar_i, bass_o, seq24, bass_amp=0.275, run_amp=0.198, accent=1.26, pedal_max=1.6, step=0.25)
    _peal(56, 0.022, F_C * 0.5, ((8.0, 2.0), (14.0, 2.0), (12.0, 1.95)), 0.285, 1, reg="great", pedal=2.5, roll=0.024, accent=1.32)
    _peal(57, 0.022, F_EB, ((8.0, 2.0), (12.0, 2.0), (10.0, 1.75)), 0.285, 1, reg="great", pedal=1.85, roll=0.024, accent=1.32)
    # Stage C (Bars 59–64)
    for bar_i, anc_57, seq24 in [
        (59, [(0.0, [G_P1, G_P2]), (2.5, [EB_P1, EB_P2])], [
            G_P2, G_P3, G_P4, G_P6, [G_P7, G_P10], G_P8, G_P10, G_P11, G_P12, G_P14,
            EB_P2, EB_P4, EB_P6, EB_P7, [EB_P8, EB_P11], EB_P10, EB_P12, EB_P14, [EB_P12, EB_P16], EB_P14, EB_P12, EB_P10, EB_P8, EB_P6]),
        (60, [(0.0, [BB_P1, BB_P2]), (2.5, [A_SUB, A_P1])], [
            BB_P3, BB_P4, BB_P6, BB_P8, [BB_P10, BB_P14], BB_P11, BB_P12, BB_P15, BB_P16, BB_P18,
            A_P2, A_P4, A_P5, A_P7, [A_P8, A_P12], A_P10, A_P11, A_P12, [A_P12, A_P16], A_P15, A_P14, A_P12, A_P10, A_P8]),
    ]:
        piano_bravura_bar(bar_i, 1, seq24, anchors=anc_57, step=0.25, bass_amp=0.275, run_amp=0.188, accent=1.30, acc_indices=(0, 4, 10, 14, 18, 21), pedal_max=1.30, secco_unaccented=True)
    for bar_i, anc_rep, seq24 in [
        (61, [(0.0, [G_P1, G_P2]), (3.0, [G_P2, G_P3])], [
            G_P2, G_P3, G_P4, G_P6, G_P7, G_P8, [G_P8, G_P12], G_P10, G_P9, G_P8, G_P7, G_P6,
            G_P4, G_P6, G_P7, G_P8, [G_P10, G_P14], G_P12, G_P11, G_P10, G_P8, G_P10, G_P12, G_P8]),
        (62, [(0.0, [G_P1, G_P3]), (3.0, [G_P2, G_P4])], [
            G_P3, G_P4, G_P6, G_P7, [G_P8, G_P12], G_P9, G_P10, G_P11, G_P12, G_P14, G_P12, G_P10,
            G_P4, G_P6, G_P7, G_P8, [G_P10, G_P14], G_P12, G_P14, [G_P12, G_P16], G_P14, G_P12, G_P10, G_P7]),
        (63, [(0.0, [BB_P1, BB_P2]), (3.0, [BB_P2, BB_P4])], [
            BB_P3, BB_P4, BB_P6, BB_P8, [BB_P9, BB_P12], BB_P10, BB_P11, BB_P12, BB_P15, BB_P14, BB_P12, BB_P10,
            BB_P4, BB_P6, BB_P8, BB_P10, [BB_P11, BB_P15], BB_P12, BB_P15, BB_P16, [BB_P15, BB_P18], BB_P16, BB_P14, BB_P12]),
        (64, [(0.0, [D_P1, D_P2]), (3.0, [D_P2, D_P7])], [
            D_P3, D_P4, D_P6, D_P7, [D_P8, D_P12], D_P10, D_P11, D_P12, D_P14, D_P12, D_P10, D_P8,
            D_P4, D_P7, D_P8, D_P10, [D_P11, D_P14], D_P12, D_P14, D_P16, [D_P14, D_P18], D_P16, D_P14, [D_P12, D_P16]]),
    ]:
        piano_bravura_bar(bar_i, 1, seq24, anchors=anc_rep, step=0.25, bass_amp=0.228, run_amp=0.158, accent=1.24, acc_indices=(0, 4, 8, 12, 16, 20), pedal_max=1.50)
    # Stage D (Bars 65–70)
    piano_bravura_bar(
        65, 1,
        [C_P2, C_P3, C_P4, C_P5, [C_P6, C_P10], C_P7, C_P8, C_P10, [C_P11, C_P14], C_P12, C_P14, C_P16,
         [C_P14, C_P18], C_P16, C_P14, C_P12, [C_P10, C_P14], C_P11, C_P8, C_P7, C_P8, C_P10, C_P12, [C_P12, C_P16]],
        anchors=[(0.0, [C_SUB, C_P1]), (3.0, [C_P1, C_P2])], step=0.25, bass_amp=0.255, run_amp=0.18, accent=1.28,
        acc_indices=(0, 4, 8, 12, 16, 20, 23), pedal_max=1.35,
    )
    _peal(65, 0.016, F_C * 0.5, ((16.0, 1.5), (12.0, 1.5), (14.0, 1.5), (16.0, 1.42)), 0.232, 1, reg="great", pedal=2.3, roll=0.022, accent=1.26)
    piano_bravura_bar(
        67, 1,
        [EB_P2, EB_P3, EB_P4, EB_P6, [EB_P7, EB_P10], EB_P8, EB_P10, EB_P11, [EB_P12, EB_P16], EB_P14, EB_P16, EB_P18,
         [EB_P14, EB_P18], EB_P16, EB_P14, EB_P12, [EB_P10, EB_P14], EB_P11, EB_P8, EB_P7, EB_P8, EB_P11, EB_P14, [EB_P12, EB_P16]],
        anchors=[(0.0, [EB_P1, EB_P2]), (3.0, [EB_P2, EB_P3])], step=0.25, bass_amp=0.235, run_amp=0.160, accent=1.24,
        acc_indices=(0, 4, 8, 12, 16, 20, 23), pedal_max=1.35,
    )
    _peal(67, 0.016, F_EB, ((16.0, 1.5), (11.0, 1.5), (14.0, 1.5), (16.0, 1.42)), 0.232, 1, reg="great", pedal=2.3, roll=0.022, accent=1.26)
    for bar_i, anc_d, seq24 in [
        (69, [(0.0, [G_P1, G_P2]), (3.0, [G_P1, G_P3])], [
            G_P2, G_P3, G_P4, G_P6, [G_P7, G_P10], G_P8, G_P10, G_P11, [G_P12, G_P16], G_P14, G_P16, G_P18,
            G_P16, G_P14, [G_P11, G_P15], G_P12, G_P10, G_P8, G_P10, G_P12, [G_P12, G_P16], G_P14, G_P16, [G_P14, G_P18]]),
        (70, [(0.0, [A_SUB, A_P1]), (3.0, [A_P1, A_P2])], [
            A_P2, A_P3, A_P4, A_P6, [A_P7, A_P10], A_P8, A_P10, A_P11, [A_P12, A_P16], A_P14, A_P15, A_P16,
            A_P12, A_P14, [A_P14, A_P18], A_P16, A_P15, A_P14, [A_P12, A_P16], A_P14, A_P16, [A_P15, A_P18], A_P18, [A_P16, A_P20]]),
    ]:
        piano_bravura_bar(bar_i, 1, seq24, anchors=anc_d, step=0.25, bass_amp=0.230, run_amp=0.158, accent=1.24, acc_indices=(0, 4, 8, 12, 14, 18, 21, 23), pedal_max=1.35)

    # Section 5: Epopteia Finale (Bars 71–83)
    _peal(70, 0.016, F_D, ((16.0, 1.5), (12.0, 1.5), (14.0, 1.5), (8.0, 1.44)), 0.295, 1, reg="great", pedal=2.8, accent=1.40)
    piano_bravura_bar(
        72, 1,
        [D_P3, D_P4, D_P6, D_P7, [D_P8, D_P12], D_P9, D_P10, D_P11, [D_P12, D_P16], D_P14, D_P16, D_P18,
         G_P2, G_P3, G_P4, G_P6, [G_P8, G_P12], G_P10, G_P11, G_P12, [G_P12, G_P16], G_P14, G_P12, G_P8],
        anchors=[(0.0, [D_P1, D_P2]), (3.0, [G_P1, G_P2])], step=0.25, bass_amp=0.285, run_amp=0.205, accent=1.30, acc_indices=(0, 4, 8, 12, 16, 20), pedal_max=1.45,
    )
    piano_bravura_bar(
        73, 1,
        [EB_P2, EB_P4, EB_P6, EB_P7, [EB_P8, EB_P11], EB_P10, EB_P12, EB_P14, EB_P11, EB_P8,
         A_P2, A_P3, A_P5, A_P6, [A_P8, A_P12], A_P10, A_P11, A_P12, [A_P12, A_P16], A_P14, A_P16, [A_P14, A_P18], A_P16, A_P12],
        anchors=[(0.0, [EB_P1, EB_P2]), (2.5, [A_SUB, A_P1])], step=0.25, bass_amp=0.29, run_amp=0.205, accent=1.30, acc_indices=(0, 4, 10, 12, 16, 20), pedal_max=1.45,
    )
    _peal(73, 0.016, F_D, ((16.0, 2.0), (12.0, 2.0), (14.0, 2.0), (10.0, 2.0), (12.0, 2.0), (8.0, 2.0), (16.0, 2.0), (14.0, 2.0), (12.0, 1.92)), 0.285, 1, pedal=3.2, accent=1.30)
    piano_bravura_bar(
        77, 1,
        [BB_P4, BB_P5, BB_P6, BB_P8, [BB_P10, BB_P14], BB_P11, BB_P12, BB_P15, BB_P16, BB_P18, BB_P15, BB_P12,
         D_P3, D_P4, D_P6, D_P7, [D_P8, D_P12], D_P10, D_P12, D_P14, [D_P12, D_P16], D_P14, D_P16, D_P18],
        anchors=[(0.0, [BB_P2, BB_P4]), (3.0, [D_P1, D_P2])], step=0.25, bass_amp=0.275, run_amp=0.20, accent=1.26, acc_indices=(0, 4, 8, 12, 16, 20), pedal_max=1.50,
    )
    piano_bravura_bar(
        78, 1,
        [D_P4, D_P6, D_P7, D_P8, [D_P10, D_P14], D_P12, D_P14, D_P16, D_P12,
         D_P4, D_P6, D_P8, D_P9, [D_P10, D_P16], D_P14, D_P12, D_P10, D_P8],
        anchors=[(0.0, [D_P2, D_P4]), (3.0, [D_P3, D_P6])], step=1.0 / 3.0, bass_amp=0.24, run_amp=0.19, accent=1.20, acc_indices=(0, 4, 9, 13), pedal_max=1.65,
    )
    piano_bravura_bar(
        79, 1,
        [D_P4, D_P6, D_P8, D_P9, D_P10, D_P11, [D_P12, D_P16], D_P14, D_P16, D_P18, D_P16, D_P14,
         D_P6, D_P7, D_P8, D_P10, D_P12, D_P14, [D_P12, D_P16], D_P14, D_P12, D_P10, D_P8, D_P6],
        anchors=[(0.0, [D_P2, D_P4])], step=0.25, bass_amp=0.23, run_amp=0.185, accent=1.18, acc_indices=(0, 6, 12, 18), pedal_max=1.60,
    )
    piano_bravura_bar(
        80, 1,
        [BB_P5, BB_P6, BB_P8, BB_P10, BB_P11, BB_P12, BB_P15, BB_P16, BB_P15,
         BB_P6, BB_P8, BB_P10, BB_P11, BB_P12, BB_P14, BB_P15, BB_P12, BB_P10],
        anchors=[(0.0, [BB_P3, BB_P5])], step=1.0 / 3.0, bass_amp=0.22, run_amp=0.18, accent=1.16, acc_indices=(0, 6, 9, 15), pedal_max=1.75,
    )
    piano1_spectral_bar(81, [D_P2, D_P4], [D_P4, D_P6, D_P8, D_P10, D_P12, D_P16], bass_amp=0.205, run_amp=0.17, accent=1.15, pedal_max=2.3, step=1.0)
    goto(bars(81) + 0.022)
    play_piano_bell(f0=F_D, partial_p=8.0, amp=0.28, dur=7.5, pedal=9.6, tuning="pure", register="great", piano_id=1, accent=1.34)


@kykeon_piano_fx()
def thread_piano_2() -> None:
    # Section 1: Initiatio Pulsus (Bars 1–20)
    for bar_i, seq in [
        (1, [D_P12, D_P10, D_P8, D_P7, D_P8, D_P10]),
        (2, [D_P14, D_P12, D_P10, D_P8, D_P9, D_P12]),
        (3, [D_P16, D_P14, D_P12, D_P10, D_P8, D_P12]),
        (4, [D_P16, D_P12, D_P14, D_P10, D_P12, D_P16]),
    ]:
        for k, m_n in enumerate(seq):
            goto(bars(bar_i - 1) + k * 1.0 + 0.525)
            play_piano(m_n, amp=0.205 + 0.035 * (k in (0, 3)), dur=0.82, piano_id=2, pedal=1.6, accent=1.18 if k in (0, 3) else 1.08)

    hock_s1 = [(D_P12, 1.5), (D_P14, 1.5), (D_P16, 1.0), (D_P14, 1.0), (D_P12, 0.25)]
    for bar_c, p_seq, bar0_h in [
        (5, [12, 8, 10, 12, 11, 12, 14, 10, 8, 12, 10, 9], 5),
        (7, [14, 10, 12, 14, 11, 14, 16, 12, 10, 14, 12, 10], 7),
    ]:
        piano2_contrary_bar(bar_c, F_D, p_seq, run_amp=0.20, accent=1.20, pedal_max=2.1)
        goto(bars(bar0_h) + 0.75)
        for hn, hd in hock_s1:
            play_piano(hn, amp=0.22, dur=max(0.4, hd * 0.9), piano_id=2, pedal=1.5, accent=1.22)
            sleep(hd)

    _peal(8, 0.08, F_EB, ((16.0, 3.0), (12.0, 3.0), (14.0, 3.0), (8.0, 2.85)), 0.27, 2, pedal=2.7, roll=0.025, accent=1.30)
    piano2_contrary_bar(11, F_EB, [16, 12, 11, 8, 10, 12, 16, 14, 12, 10, 8, 7], run_amp=0.21, accent=1.22)
    piano2_contrary_bar(12, F_D, [16, 12, 14, 10, 12, 8, 16, 14, 12, 10, 12, 16], run_amp=0.21, accent=1.24)

    for bar_i, f_cur, p_seq in [
        (13, F_D, [12, 10, 8, 12, 14, 10, 16, 12, 14, 10, 12, 8]),
        (14, F_D, [14, 12, 10, 14, 16, 12, 14, 11, 12, 16, 14, 12]),
        (15, F_G, [12, 8, 10, 12, 11, 12, 14, 10, 8, 12, 14, 10]),
        (16, F_G, [14, 10, 12, 14, 11, 14, 16, 12, 10, 16, 14, 12]),
    ]:
        piano2_contrary_bar(bar_i, f_cur, p_seq, run_amp=0.205, accent=1.22, pedal_max=2.1)

    _peal(16, 1.028, F_A * 2.0, ((12.0, 2.0), (14.0, 2.0), (16.0, 2.0), (12.0, 2.0), (10.0, 2.0), (8.0, 0.9)), 0.26, 2, pedal=2.6, accent=1.30)
    for bar_i, p_seq in [
        (19, [12, 8, 10, 12, 11, 12, 16, 12, 10, 14, 12, 9]),
        (20, [16, 12, 14, 16, 11, 14, 16, 12, 14, 16, 12, 10]),
    ]:
        piano2_contrary_bar(bar_i, F_A, p_seq, run_amp=0.21, accent=1.24)

    # Section 2: Machina Kykeon (Bars 21–28; Bars 21–24 humanized)
    hum_p2 = dict(p_off_override=0.024, humanize=1.0)
    _peal(20, 0.024, F_D * 2.0, ((16.0, 1.02), (12.0, 1.48), (14.0, 0.94)), 0.275, 2, pedal=2.0, roll=0.020, accent=1.34)
    piano_bravura_bar(21, 2, [FS_P18, FS_P16, FS_P15, FS_P14, [FS_P12, FS_P16], FS_P11, FS_P10, FS_P9, FS_P8, FS_P12], step=0.25, start_off=3.5, run_amp=0.205, accent=1.28, acc_indices=(0, 4, 8), pedal_max=1.35, **hum_p2)
    piano_bravura_bar(
        22, 2,
        [EB_P18, EB_P16, EB_P14, EB_P12, [EB_P11, EB_P16], EB_P10, EB_P8, EB_P11, EB_P12, EB_P14, EB_P16, EB_P12,
         BB_P22, BB_P20, BB_P18, BB_P16, [BB_P15, BB_P20], BB_P14, BB_P12, BB_P11, BB_P15, BB_P16, BB_P20, BB_P24],
        step=0.25, run_amp=0.20, accent=1.28, acc_indices=(0, 4, 8, 12, 16, 20), pedal_max=1.30, **hum_p2,
    )
    piano_bravura_bar(23, 2, [BB_P20, BB_P18, BB_P16, BB_P15, BB_P12, BB_P11, [BB_P10, BB_P16], BB_P12, BB_P15, BB_P16, BB_P20, BB_P22], step=0.25, start_off=0.0, run_amp=0.205, accent=1.28, acc_indices=(0, 3, 6, 9), pedal_max=1.35, **hum_p2)
    _peal(22, 3.028, F_C, ((16.0, 1.03), (14.0, 0.98), (12.0, 0.92)), 0.28, 2, pedal=2.1, roll=0.019, accent=1.34)
    piano_bravura_bar(
        24, 2,
        [[FS_P12, FS_P16], FS_P14, FS_P12, FS_P11, FS_P10, FS_P12, FS_P14, FS_P16, FS_P18, FS_P15,
         [A_P12, A_P16], A_P15, A_P14, A_P12, A_P11, A_P10, [A_P11, A_P14], A_P12, A_P14, A_P16, A_P18, A_P16, A_P18, [A_P16, A_P20]],
        step=0.25, run_amp=0.205, accent=1.30, acc_indices=(0, 4, 10, 16, 20, 23), pedal_max=1.35, **hum_p2,
    )
    piano_bravura_bar(
        25, 2,
        [[G_P12, G_P16], None, G_P14, G_P12, G_P11, G_P10, G_P12, G_P14, [G_P12, G_P18], G_P16, G_P14, G_P12,
         G_P16, G_P14, G_P12, G_P11, G_P12, G_P14, [G_P12, G_P16], None, G_P14, None, G_P12, None],
        step=0.25, run_amp=0.20, accent=1.26, acc_indices=(0, 6, 8, 12, 18), pedal_max=1.50,
    )
    piano2_contrary_bar(26, F_G, [16, 12, 14, 10, 12, 11, 16, 14, 12, 10, 12, 16], run_amp=0.205, accent=1.24)
    _peal(26, 0.08, F_BB, ((16.0, 3.0), (15.0, 3.0)), 0.27, 2, pedal=2.8, accent=1.30)
    _peal(27, 0.08, F_BB, ((12.0, 5.65),), 0.27 * (1.0 / 1.08), 2, pedal=5.75, accent=1.30)

    # Section 3: Ekstasis Threshold (Bars 29–48)
    for bar_i, f_cur, p_seq in [
        (29, F_D, [12, 8, 10, 12, 11, 12, 14, 8, 10, 14, 12, 9]),
        (30, F_D, [14, 9, 10, 12, 11, 14, 16, 10, 12, 16, 14, 10]),
        (31, F_D, [14, 10, 12, 14, 11, 14, 16, 10, 12, 16, 14, 11]),
        (32, F_D, [16, 12, 14, 16, 11, 13, 16, 12, 14, 16, 13, 11]),
        (33, F_G, [12, 8, 10, 12, 11, 12, 16, 10, 11, 14, 12, 9]),
        (34, F_D, [16, 11, 12, 14, 13, 14, 16, 12, 11, 16, 14, 12]),
        (35, F_BB, [15, 10, 12, 15, 11, 12, 16, 10, 11, 15, 12, 10]),
        (36, F_BB, [16, 12, 15, 16, 11, 14, 16, 12, 15, 20, 16, 12]),
        (37, F_BB, [20, 15, 16, 12, 14, 11, 16, 12, 15, 20, 16, 15]),
        (38, F_BB, [18, 15, 16, 12, 11, 15, 20, 16, 14, 18, 16, 12]),
    ]:
        if 35 <= bar_i <= 38:
            for k_u, pn in enumerate(p_seq[::3]):
                goto(bars(bar_i - 1) + k_u * 1.5 + 0.528)
                play_piano(partial_midi(pn, f_cur), amp=0.158, dur=1.35, piano_id=2, pedal=2.6, una_corda=True, accent=0.98)
            continue
        piano2_contrary_bar(bar_i, f_cur, p_seq, run_amp=0.205, accent=1.22, pedal_max=2.4)
    _peal(38, 0.08, F_BB, ((16.0, 3.0), (15.0, 3.0), (20.0, 3.0), (12.0, 2.85)), 0.28, 2, pedal=2.7, roll=0.025, accent=1.32)
    _peal(40, 0.08, F_C * 0.5, ((12.0, 3.0), (14.0, 3.0), (16.0, 3.0), (12.0, 2.85)), 0.28, 2, pedal=2.7, roll=0.028, accent=1.34)
    for bar_i, p_seq in [(43, [10, 8, 9, 10, 11, 12, 10, 8, 11, 12, 10, 9]), (44, [12, 8, 10, 12, 11, 12, 14, 9, 11, 14, 12, 10])]:
        piano2_contrary_bar(bar_i, F_C, p_seq, run_amp=0.215, accent=1.24)
    _peal(44, 0.08, F_C * 0.5, ((14.0, 3.0), (12.0, 3.0), (16.0, 3.0), (10.0, 2.85)), 0.30, 2, pedal=2.75, roll=0.028, accent=1.36)
    for bar_i, p_seq in [(47, [10, 8, 9, 10, 11, 12, 10, 8, 11, 12, 10, 9]), (48, [12, 8, 10, 12, 11, 12, 14, 8, 11, 14, 12, 10])]:
        piano2_contrary_bar(bar_i, F_C, p_seq, run_amp=0.225, accent=1.28)

    # Section 4: The Blinding Abyss (Bars 49–70)
    # Stage A (Bars 49–52)
    _peal(48, 2.028, F_C * 0.5, ((16.0, 3.0), (14.0, 0.92)), 0.28, 2, pedal=2.8, roll=0.024, accent=1.32)
    _peal(49, 1.028, F_C, ((8.0, 2.0), (10.0, 2.0), (12.0, 0.92)), 0.28, 2, pedal=2.5, roll=0.022, accent=1.32)
    _peal(50, 0.768, F_EB, ((12.0, 1.5), (14.0, 1.5), (16.0, 1.5), (11.0, 0.68)), 0.285, 2, pedal=1.9, roll=0.020, accent=1.32)
    piano_bravura_bar(
        52, 2, [[G_P10, G_P14], [G_P11, G_P15], [G_P12, G_P16], G_P14, [G_P14, G_P18], G_P16, [G_P16, G_P20]],
        offsets=(0.75, 2.00, 3.50, 4.25, 4.75, 5.25, 5.75), run_amp=0.215, accent=1.30, acc_indices=(0, 1, 2, 4, 6), pedal_max=1.75, p_off_override=0.038,
    )
    # Stage B (Bars 53–58)
    piano_bravura_bar(
        53, 2,
        [[A_P12, A_P16], A_P14, A_P11, [A_P10, A_P14], A_P12, A_P15, A_P16,
         [A_P14, A_P18], A_P16, A_P12, [A_P11, A_P16], A_P14, A_P18, [A_P16, A_P20]],
        offsets=(0.00, 0.50, 1.00, 1.50, 2.00, 2.50, 2.75, 3.00, 3.50, 4.00, 4.50, 5.00, 5.50, 5.75),
        run_amp=0.21, accent=1.30, acc_indices=(0, 3, 7, 10, 13), pedal_max=1.75,
    )
    _peal(53, 0.08, F_BB, ((20.0, 1.5), (15.0, 1.42)), 0.29, 2, pedal=2.3, roll=0.022, accent=1.34)
    piano_bravura_bar(
        54, 2, [[BB_P16, BB_P20], BB_P18, BB_P15, [BB_P14, BB_P18], BB_P16, BB_P18, [BB_P16, BB_P22], BB_P20, [BB_P18, BB_P24]],
        step=1.0 / 3.0, start_off=3.0, run_amp=0.205, accent=1.30, acc_indices=(0, 3, 6, 8), pedal_max=1.50,
    )
    _peal(54, 0.08, F_FS, ((16.0, 3.0), (12.0, 3.0)), 0.305, 2, pedal=2.8, accent=1.38)
    _peal(55, 0.08, F_D, ((14.0, 3.0), (16.0, 2.85)), 0.305, 2, reg="high", pedal=2.8, accent=1.38)
    piano2_contrary_bar(57, F_C, [12, 11, 10, 9, 8, 7, 8, 9, 10, 11, 12, 14, 12, 10, 8, 11, 12, 14, 16, 14, 12, 11, 10, 8], run_amp=0.20, accent=1.28, pedal_max=1.55, step=0.25)
    piano2_contrary_bar(58, F_EB, [16, 14, 12, 11, 10, 8, 7, 8, 10, 11, 12, 16, 14, 12, 10, 11, 10, 11, 12, 14, 15, 16, 18, 20], run_amp=0.205, accent=1.30, pedal_max=1.35, step=0.25)
    # Stage C (Bars 59–64)
    for bar_i, seq24 in [
        (59, [[G_P14, G_P20], G_P18, G_P16, G_P14, G_P12, G_P11, G_P12, G_P14, G_P16, G_P18,
              [EB_P14, EB_P20], EB_P18, EB_P16, EB_P14, [EB_P11, EB_P15], EB_P12, EB_P10, EB_P11, EB_P12, EB_P14, EB_P16, EB_P18, EB_P20, EB_P16]),
        (60, [[BB_P18, BB_P24], BB_P22, BB_P20, BB_P18, BB_P16, BB_P15, BB_P14, BB_P15, BB_P18, BB_P20,
              [A_P14, A_P20], A_P18, A_P16, A_P15, [A_P12, A_P16], A_P14, A_P11, A_P12, A_P14, A_P15, A_P16, A_P18, [A_P16, A_P20], A_P18]),
    ]:
        piano_bravura_bar(bar_i, 2, seq24, step=0.25, run_amp=0.19, accent=1.30, acc_indices=(0, 5, 10, 14, 19, 22), pedal_max=1.30, secco_unaccented=True)
    piano_bravura_bar(
        61, 2,
        [[G_P12, G_P16], G_P15, G_P14, G_P12, G_P11, G_P10, G_P12, G_P14, [G_P12, G_P18], G_P16, G_P14, G_P12,
         G_P16, G_P14, G_P12, G_P11, G_P12, G_P14, [G_P12, G_P16], G_P15, G_P14, G_P12, G_P14, [G_P12, G_P18]],
        step=0.25, run_amp=0.156, accent=1.23, acc_indices=(0, 6, 8, 12, 18, 23), pedal_max=1.45,
    )
    piano_bravura_bar(
        62, 2,
        [[G_P14, G_P18], G_P16, G_P14, G_P12, G_P11, G_P10, [G_P11, G_P14], G_P12, G_P14, G_P16, G_P18, G_P16,
         [G_P14, G_P20], G_P18, G_P16, G_P14, [G_P11, G_P15], G_P12, G_P14, G_P16, G_P18, G_P16, G_P14, G_P12],
        step=0.25, run_amp=0.158, accent=1.24, acc_indices=(0, 6, 12, 16, 20), pedal_max=1.45,
    )
    _peal(62, 0.08, F_BB, ((16.0, 1.5), (15.0, 1.42)), 0.232, 2, pedal=2.4, accent=1.27)
    piano_bravura_bar(63, 2, [[BB_P18, BB_P24], BB_P22, BB_P20, BB_P18, BB_P16, BB_P15, [BB_P14, BB_P18], BB_P15, BB_P16, BB_P18, BB_P20, BB_P22], step=0.25, start_off=3.0, run_amp=0.160, accent=1.24, acc_indices=(0, 6, 10), pedal_max=1.40)
    piano_bravura_bar(
        64, 2,
        [[D_P16, D_P20], D_P18, D_P16, D_P14, D_P12, D_P11, [D_P12, D_P16], D_P14, D_P16, D_P18, D_P20, D_P16,
         [D_P14, D_P20], D_P18, D_P16, D_P14, [D_P12, D_P16], D_P14, D_P16, D_P18, [D_P16, D_P22], D_P20, D_P18, [D_P14, D_P20]],
        step=0.25, run_amp=0.160, accent=1.25, acc_indices=(0, 6, 12, 16, 20, 23), pedal_max=1.40,
    )
    # Stage D (Bars 65–70)
    _peal(64, 0.08, F_C, ((16.0, 1.5), (12.0, 1.5), (14.0, 1.5), (16.0, 1.40)), 0.285, 2, pedal=2.3, roll=0.024, accent=1.32)
    piano_bravura_bar(
        66, 2,
        [[C_P14, C_P20], C_P18, C_P16, C_P15, C_P14, C_P12, [C_P11, C_P15], C_P12, C_P14, C_P16, C_P18, C_P20,
         [C_P16, C_P20], C_P18, C_P16, C_P14, [C_P12, C_P16], C_P11, C_P12, C_P14, C_P15, C_P16, C_P18, [C_P16, C_P20]],
        step=0.25, run_amp=0.164, accent=1.26, acc_indices=(0, 6, 11, 12, 16, 20, 23), pedal_max=1.35,
    )
    _peal(66, 0.08, F_EB, ((16.0, 1.5), (12.0, 1.5), (14.0, 1.5), (16.0, 1.40)), 0.255, 2, pedal=2.3, roll=0.024, accent=1.28)
    piano_bravura_bar(
        68, 2,
        [[EB_P14, EB_P20], EB_P18, EB_P16, EB_P15, EB_P14, EB_P12, [EB_P11, EB_P16], EB_P12, EB_P14, EB_P16, EB_P18, EB_P20,
         [EB_P16, EB_P20], EB_P18, EB_P16, EB_P14, [EB_P12, EB_P16], EB_P11, EB_P12, EB_P14, EB_P15, EB_P16, EB_P18, [EB_P16, EB_P20]],
        step=0.25, run_amp=0.164, accent=1.26, acc_indices=(0, 6, 11, 12, 16, 20, 23), pedal_max=1.35,
    )
    for bar_i, seq24 in [
        (69, [[G_P16, G_P20], G_P18, G_P16, G_P15, G_P14, G_P12, [G_P11, G_P16], G_P14, G_P12, G_P14, G_P16, G_P18,
              [G_P14, G_P20], G_P18, G_P16, G_P14, [G_P12, G_P16], G_P15, G_P16, G_P18, [G_P15, G_P20], G_P18, G_P20, [G_P16, G_P20]]),
        (70, [[A_P16, A_P20], A_P18, A_P16, A_P15, A_P14, A_P12, [A_P11, A_P16], A_P14, A_P15, A_P16, A_P18, A_P20,
              [A_P15, A_P20], A_P18, A_P16, A_P15, [A_P14, A_P18], A_P16, A_P18, A_P20, [A_P16, A_P20], A_P18, [A_P16, A_P20], [A_P16, A_P20]]),
    ]:
        piano_bravura_bar(bar_i, 2, seq24, step=0.25, run_amp=0.158, accent=1.24, acc_indices=(0, 6, 11, 12, 16, 20, 22, 23), pedal_max=1.35)

    # Section 5: Epopteia Finale (Bars 71–83)
    _peal(70, 0.76, F_D * 2.0, ((16.0, 1.5), (12.0, 1.5), (14.0, 1.5), (16.0, 0.70)), 0.30, 2, pedal=2.6, accent=1.36)
    piano_bravura_bar(
        72, 2,
        [[D_P16, D_P24], D_P22, D_P20, D_P18, D_P16, D_P14, [D_P14, D_P20], D_P18, D_P16,
         [G_P14, G_P20], G_P18, G_P16, G_P14, G_P12, G_P11, G_P14, G_P16, [G_P16, G_P20]],
        step=1.0 / 3.0, run_amp=0.205, accent=1.28, acc_indices=(0, 3, 6, 9, 12, 17), pedal_max=1.45,
    )
    piano_bravura_bar(
        73, 2,
        [[EB_P14, EB_P20], EB_P18, EB_P16, EB_P14, EB_P12, EB_P11, EB_P12, EB_P14, EB_P16, EB_P18,
         [A_P14, A_P20], A_P18, A_P16, A_P15, [A_P12, A_P16], A_P14, A_P15, A_P16, A_P18, A_P20, [A_P16, A_P20], A_P18, A_P20, [A_P16, A_P20]],
        step=0.25, run_amp=0.21, accent=1.32, acc_indices=(0, 5, 10, 14, 18, 20, 23), pedal_max=1.40,
    )
    for bar_i, seq18 in [
        (74, [D_P20, D_P18, D_P16, D_P14, D_P12, D_P14, D_P16, D_P18, D_P20, D_P22, D_P20, D_P18, D_P16, D_P14, D_P16, D_P18, D_P20, D_P24]),
        (75, [D_P24, D_P22, D_P20, D_P18, D_P16, D_P14, D_P16, D_P18, D_P20, D_P24, D_P22, D_P20, D_P18, D_P16, D_P18, D_P20, D_P22, [D_P20, D_P24]]),
    ]:
        piano_bravura_bar(bar_i, 2, seq18, step=1.0 / 3.0, run_amp=0.185, accent=1.18, acc_indices=(0, 6, 9, 14, 17), pedal_max=1.60)
    _peal(75, 0.68, F_D * 2.0, ((16.0, 1.75), (14.0, 1.75), (12.0, 1.70)), 0.27, 2, pedal=3.0, accent=1.28)
    piano_bravura_bar(
        77, 2,
        [[BB_P18, BB_P24], BB_P22, BB_P20, BB_P18, BB_P16, BB_P15, BB_P14, BB_P15, BB_P16, BB_P18, BB_P20, BB_P22,
         [D_P16, D_P24], D_P22, D_P20, D_P18, D_P16, D_P14, [D_P16, D_P20], D_P18, D_P20, D_P22, D_P24, [D_P20, D_P24]],
        step=0.25, run_amp=0.195, accent=1.24, acc_indices=(0, 6, 11, 12, 18, 23), pedal_max=1.50,
    )
    piano_bravura_bar(
        78, 2,
        [D_P20, D_P18, D_P16, D_P14, D_P12, D_P14, D_P16, D_P18, D_P20, D_P18, D_P16, D_P14,
         D_P18, D_P16, D_P14, D_P12, D_P14, D_P16, D_P18, D_P20, D_P18, D_P16, D_P14, D_P12],
        step=0.25, run_amp=0.18, accent=1.18, acc_indices=(0, 6, 12, 18), pedal_max=1.50,
    )
    for bar_i, f_cur, p_seq, r_a in [
        (79, F_D, [20, 16, 18, 14, 16, 12, 20, 18, 16, 14, 16, 18], 0.18),
        (80, F_BB, [24, 20, 18, 15, 16, 12, 20, 18, 16, 15, 16, 20], 0.175),
    ]:
        piano2_contrary_bar(bar_i, f_cur, p_seq, run_amp=r_a, accent=1.16, pedal_max=1.9)
    for k, m_n in enumerate([D_P18, D_P16, D_P14, D_P12, D_P14, D_P16]):
        goto(bars(80) + k * 1.0 + 0.528)
        play_piano(m_n, amp=0.165, dur=0.9, piano_id=2, pedal=2.4, accent=1.12)
    goto(bars(81) + 0.058)
    play_piano_bell(f0=F_D * 2.0, partial_p=8.0, amp=0.22, dur=7.2, pedal=9.4, tuning="pure", register="mid", piano_id=2, accent=1.25)


@mallet_sparkle
def thread_mallets() -> None:
    t_idx = 0
    # Section 1: Initiatio Pulsus (Bars 1–20; bar 14 tacet)
    s1_echo = {
        9: [EB_P10, EB_P12, EB_P14, EB_P11], 10: [EB_P10, EB_P12, EB_P14, EB_P11],
        17: [A_P10, A_P12, A_P14, A_P12], 18: [A_P12, A_P14, A_P16, A_P12], 20: [A_P10, A_P11, A_P12, A_P14],
    }
    for bar_i, pils, ch_s, v_s in [
        (1, ([D_P2, D_P4, D_P6], [D_P3, D_P5, D_P8]), [D_P8, D_P10, D_P12, D_P14], [D_P6, D_P8, D_P9, D_P10]),
        (2, None, [D_P9, D_P10, D_P12, D_P16], [D_P7, D_P8, D_P10, D_P12]),
        (3, ([D_P2, D_P4, D_P7], [D_P3, D_P6, D_P9]), [D_P8, D_P10, D_P11, D_P12], [D_P6, D_P8, D_P10, D_P12]),
        (4, None, [D_P10, D_P12, D_P14, D_P16], [D_P8, D_P9, D_P10, D_P12]),
        (5, ([D_P2, D_P4, D_P6], [D_P3, D_P6, D_P8]), [D_P8, D_P10, D_P12, D_P14], [D_P6, D_P8, D_P10, D_P12]),
        (6, None, [D_P10, D_P11, D_P12, D_P14], [D_P7, D_P8, D_P10, D_P11]),
        (7, ([D_P2, D_P5, D_P8], [D_P3, D_P6, D_P10]), [D_P8, D_P10, D_P12, D_P16], [D_P8, D_P9, D_P10, D_P12]),
        (8, None, [D_P10, D_P12, D_P14, D_P16], [D_P8, D_P10, D_P11, D_P14]),
        (9, ([EB_P2, EB_P4, EB_P6], [EB_P3, EB_P6, EB_P8]), [EB_P8, EB_P10, EB_P11, EB_P12], [EB_P6, EB_P8, EB_P10, EB_P12]),
        (10, ([EB_P2, EB_P4, EB_P7], [EB_P3, EB_P7, EB_P10]), [EB_P10, EB_P11, EB_P12, EB_P16], [EB_P7, EB_P8, EB_P11, EB_P12]),
        (11, ([EB_P2, EB_P4, EB_P8], [D_P2, D_P4, D_P8]), [EB_P11, EB_P12, D_P12, D_P10], [EB_P8, EB_P10, D_P10, D_P8]),
        (12, ([D_P2, D_P4, D_P6], [D_P3, D_P5, D_P8]), [D_P8, D_P10, D_P12, D_P16], [D_P6, D_P8, D_P10, D_P12]),
        (13, ([D_P2, D_P4, D_P6], [D_P3, D_P6, D_P8]), [D_P8, D_P10, D_P12, D_P14], [D_P6, D_P8, D_P9, D_P10]),
        (15, ([G_P2, G_P4, G_P6], [G_P3, G_P5, G_P8]), [G_P8, G_P9, G_P10, G_P12], [G_P6, G_P7, G_P8, G_P10]),
        (16, ([G_P2, G_P4, G_P7], [G_P3, G_P6, G_P9]), [G_P9, G_P10, G_P11, G_P14], [G_P7, G_P8, G_P10, G_P12]),
        (17, ([A_P2, A_P4, A_P6], [A_P3, A_P5, A_P8]), [A_P8, A_P10, A_P11, A_P12], [[A_P6, A_P8], [A_P7, A_P10], [A_P8, A_P11], [A_P10, A_P12]]),
        (18, ([A_P2, A_P4, A_P7], [A_P3, A_P6, A_P9]), [A_P9, A_P10, A_P12, A_P14], [[A_P7, A_P10], [A_P8, A_P11], [A_P9, A_P12], [A_P10, A_P14]]),
        (19, ([A_P2, A_P4, A_P7], [A_P3, A_P6, A_P9]), [A_P9, A_P10, A_P11, A_P14], [A_P7, A_P8, A_P10, A_P12]),
        (20, ([A_P2, A_P5, A_P8], [A_P3, A_P6, A_P10]), [A_P10, A_P12, A_P14, A_P16], [A_P8, A_P9, A_P10, A_P12]),
    ]:
        t_idx = mallet_pillar_bar(
            bar_i, pils, ch_s, v_s, t_idx, stop="positive" if bar_i < 15 else "principal",
            org_amp=0.115 if bar_i < 15 else 0.124, ch_amp=0.110 if bar_i in (17, 18) else 0.102,
            vib_amp=0.25 if bar_i in (17, 18) else 0.22, sub_echo=s1_echo.get(bar_i),
        )
        if bar_i == 18:
            t_idx -= 4

    # Section 2: Machina Kykeon (Bars 21–28; Bars 21–24 humanized)
    hum_m = dict(org_off=0.012, ch_off=0.028, vib_off=0.040, humanize=1.0)
    for bar_i, o_ev, c_ev, v_ev, st_n, oa, ca, va in [
        (21, [(0.0, [D_P2, D_P4, D_P6], 2.35), (2.5, [D_P3, D_P6, D_P9], 0.90), (3.5, [FS_P2, FS_P4, FS_P6], 2.30)],
             [(0.0, D_P8), (1.0, D_P11), (2.5, D_P12), (3.5, FS_P8), (4.5, FS_P11), (5.5, FS_P14)],
             [(0.0, [D_P6, D_P10]), (1.0, D_P12), (1.5, [D_P8, D_P11]), (2.0, D_P14), (2.5, D_P16), (3.5, [FS_P6, FS_P10]), (4.5, [FS_P8, FS_P12]), (5.5, [FS_P10, FS_P14])],
             "principal", 0.126, 0.114, 0.255),
        (22, [(0.0, [EB_P2, EB_P4, EB_P7], 1.85), (2.0, [EB_P3, EB_P6, EB_P10], 0.90), (3.0, [BB_P2, BB_P4, BB_P8], 1.85), (5.0, [BB_P3, BB_P6, BB_P10], 0.90)],
             [(0.0, EB_P8), (1.0, EB_P11), (2.0, EB_P14), (3.0, BB_P8), (4.0, BB_P11), (5.0, BB_P15)],
             [(0.0, [EB_P7, EB_P10]), (1.0, EB_P12), (1.5, [EB_P8, EB_P11]), (2.0, EB_P14), (3.0, [BB_P6, BB_P10]), (4.0, [BB_P8, BB_P12]), (4.5, [BB_P10, BB_P15]), (5.0, BB_P16)],
             "principal", 0.126, 0.114, 0.26),
        (23, [(0.0, [BB_P3, BB_P5, BB_P8], 2.75), (3.0, [C_P1, C_P2, C_P5, C_P7], 2.75)],
             [(0.0, BB_P10), (0.75, BB_P12), (1.5, BB_P15), (2.25, BB_P18), (3.0, C_P7), (4.0, C_P8), (5.0, C_P11), (5.5, C_P14)],
             [(0.0, [BB_P8, BB_P12]), (0.75, BB_P15), (1.5, [BB_P10, BB_P14]), (2.25, BB_P16), (3.0, [C_P5, C_P8]), (4.0, [C_P6, C_P10]), (5.0, [C_P7, C_P11]), (5.5, [C_P8, C_P12])],
             "full", 0.128, 0.115, 0.265),
        (24, [(0.0, [FS_P2, FS_P4, FS_P7], 2.30), (2.5, [A_P1, A_P2, A_P5, A_P8], 1.40), (4.0, [A_P2, A_P4, A_P7, A_P10], 1.80)],
             [(0.0, FS_P8), (1.0, FS_P11), (2.5, A_P8), (4.0, A_P10), (5.0, A_P12), (5.5, A_P16)],
             [(0.0, [FS_P6, FS_P10]), (1.0, FS_P12), (1.5, [FS_P8, FS_P11]), (2.5, [A_P6, A_P10]), (3.5, [A_P7, A_P11]), (4.0, [A_P8, A_P12]), (5.0, [A_P10, A_P14]), (5.5, [A_P12, A_P16])],
             "full", 0.130, 0.118, 0.27),
    ]:
        t_idx = mallet_virtuoso_bar(bar_i, o_ev, c_ev, v_ev, t_idx, stop=st_n, org_amp=oa, ch_amp=ca, vib_amp=va, **hum_m)
    t_idx = mallet_virtuoso_bar(
        25, [(0.0, [G_P2, G_P4, G_P6], 2.5), (3.0, [G_P3, G_P5, G_P8], 2.5)],
        [(0.0, G_P8), (1.5, G_P10), (2.25, G_P12), (3.0, G_P11), (4.5, G_P14)],
        [(0.0, [G_P6, G_P10]), (0.75, G_P12), (1.5, [G_P8, G_P11]), (2.25, G_P14), (3.0, [G_P7, G_P10]), (3.75, G_P12), (4.5, [G_P8, G_P12]), (5.25, G_P10)],
        t_idx, stop="principal", org_amp=0.124, ch_amp=0.112, vib_amp=0.255,
    )
    t_idx = 92
    for bar_i, pils, ch_s, v_s, ech in [
        (26, ([G_P2, G_P4, G_P7], [G_P3, G_P6, G_P9]), [G_P9, G_P10, G_P11, G_P14], [G_P7, G_P8, G_P10, G_P12], None),
        (27, ([BB_P3, BB_P5, BB_P8], [BB_P4, BB_P6, BB_P10]), [BB_P8, BB_P10, BB_P11, BB_P15], [[BB_P6, BB_P10], [BB_P8, BB_P12], [BB_P10, BB_P15], [BB_P12, BB_P16]], [BB_P15, BB_P12, BB_P16, BB_P15]),
        (28, None, [D_P8, D_P10, D_P12, D_P16], [D_P6, D_P8, D_P10, D_P12], None),
    ]:
        if bar_i == 28:
            goto(bars(27) + 0.038)
            play_organ_chord([D_P2, D_P4, D_P6], amp=0.122, dur=5.65, release=0.35, stop="principal", pan=-0.18, stagger=0.0, cutoff=_organ_cutoff("principal"))
        t_idx = mallet_pillar_bar(bar_i, pils, ch_s, v_s, t_idx, stop="principal", org_amp=0.122, ch_amp=0.110, vib_amp=0.25, sub_echo=ech, short_last=(bar_i == 28))
    t_idx = 136

    # Section 3: Ekstasis Threshold (Bars 29–48)
    for bar_i, pils, ch_s, v_s, ech in [
        (29, ([D_P2, D_P4, D_P6], [D_P3, D_P5, D_P8]), [D_P8, D_P10, D_P11, D_P12], [D_P6, D_P8, D_P9, D_P10], None),
        (30, ([D_P2, D_P4, D_P7], [D_P3, D_P6, D_P8]), [D_P9, D_P10, D_P11, D_P14], [D_P7, D_P8, D_P10, D_P12], [D_P10, D_P12, D_P14, D_P11]),
        (31, ([D_P2, D_P4, D_P7], [D_P3, D_P6, D_P9]), [D_P10, D_P11, D_P12, D_P14], [D_P7, D_P8, D_P10, D_P12], None),
        (32, ([D_P2, D_P5, D_P8], [D_P3, D_P6, D_P10]), [D_P10, D_P11, D_P13, D_P16], [[D_P8, D_P10], [D_P8, D_P11], [D_P10, D_P13], [D_P12, D_P16]], [D_P12, D_P14, D_P16, D_P14]),
        (33, ([G_P2, G_P4, G_P6], [G_P3, G_P5, G_P8]), [G_P8, G_P10, G_P11, G_P12], [G_P6, G_P8, G_P10, G_P12], [G_P10, G_P11, G_P12, G_P14]),
        (34, ([D_P2, D_P4, D_P7], [D_P3, D_P6, D_P10]), [D_P10, D_P11, D_P13, D_P14], [[D_P7, D_P10], [D_P8, D_P11], [D_P10, D_P13], [D_P11, D_P14]], [D_P12, D_P13, D_P14, D_P16]),
    ]:
        t_idx = mallet_pillar_bar(bar_i, pils, ch_s, v_s, t_idx, stop="principal", org_amp=0.124, ch_amp=0.112, vib_amp=0.25, sub_echo=ech)

    # Bars 35–40: Persephone F_BB mallet feature (Bars 35–38 flute organ + bowed-vibe halo)
    for bar_i, pils, ch_s, v_s, ech, st_n, v_a in [
        (35, ([BB_P3, BB_P5, BB_P8], [BB_P4, BB_P6, BB_P10]), [BB_P8, BB_P10, BB_P11, BB_P12], [BB_P6, BB_P8, BB_P10, BB_P12], None, "flute", 0.23),
        (36, ([BB_P4, BB_P6, BB_P10], [BB_P5, BB_P8, BB_P12]), [BB_P10, BB_P11, BB_P12, BB_P15], [BB_P8, BB_P10, BB_P11, BB_P15], [BB_P12, BB_P14, BB_P15, BB_P16], "flute", 0.24),
        (37, ([BB_P3, BB_P5, BB_P8], [BB_P4, BB_P6, BB_P10]), [BB_P8, BB_P11, BB_P12, BB_P16], [[BB_P6, BB_P10], [BB_P8, BB_P11], [BB_P10, BB_P14], [BB_P12, BB_P16]], [BB_P12, BB_P15, BB_P16, BB_P18], "flute", 0.25),
        (38, None, [BB_P10, BB_P11, BB_P14, BB_P16], [[BB_P8, BB_P12], [BB_P10, BB_P14], [BB_P11, BB_P15], [BB_P12, BB_P16]], [BB_P15, BB_P16, BB_P18, BB_P20], "flute", 0.25),
        (39, ([BB_P3, BB_P6, BB_P10], [BB_P4, BB_P8, BB_P12]), [BB_P11, BB_P12, BB_P15, BB_P20], [[BB_P8, BB_P12], [BB_P10, BB_P15], [BB_P12, BB_P16], [BB_P15, BB_P20]], [BB_P14, BB_P16, BB_P18, BB_P16], "full", 0.29),
        (40, ([BB_P4, BB_P8, BB_P10], [C_P2, C_P4, C_P6]), [BB_P12, BB_P15, C_P8, C_P10], [[BB_P10, BB_P14], [BB_P12, BB_P15], [C_P6, C_P8], [C_P7, C_P10]], [BB_P16, C_P8, C_P9, C_P11], "full", 0.29),
    ]:
        if bar_i in (35, 37):
            goto(bars(bar_i - 1) + 0.010)
            play_vibraphone([BB_P8, BB_P12] if bar_i == 35 else [BB_P10, BB_P15], amp=0.24, dur=5.6, bowed=True, pan=+0.16 if bar_i == 35 else -0.16)
        tri_38 = [[BB_P3, BB_P5, BB_P8], [BB_P4, BB_P6, BB_P10], [BB_P5, BB_P8, BB_P12]] if bar_i == 38 else None
        t_idx = mallet_pillar_bar(
            bar_i, pils, ch_s, v_s, t_idx, stop=st_n,
            org_amp=0.114 if bar_i <= 38 else 0.128, ch_amp=0.132 if bar_i <= 38 else 0.118,
            vib_amp=v_a, sub_echo=ech, org_tri=tri_38,
        )

    # Bars 41–48: Septimal F_C plateau
    for bar_i, pils, ch_s, v_s, ech in [
        (41, ([C_P1, C_P2, C_P4], [C_P2, C_P3, C_P5]), [C_P6, C_P7, C_P8, C_P10], [C_P5, C_P6, C_P7, C_P8], None),
        (42, ([C_P1, C_P2, C_P5], [C_P2, C_P4, C_P6]), [C_P7, C_P8, C_P9, C_P10], [C_P6, C_P7, C_P8, C_P10], [C_P8, C_P9, C_P10, C_P11]),
        (43, ([C_P1, C_P3, C_P5], [C_P2, C_P4, C_P7]), [C_P7, C_P8, C_P10, C_P11], [[C_P5, C_P8], [C_P6, C_P8], [C_P7, C_P10], [C_P8, C_P11]], None),
        (44, ([C_P1, C_P2, C_P4, C_P6], [C_P2, C_P4, C_P6, C_P8]), [C_P8, C_P9, C_P11, C_P12], [[C_P6, C_P8], [C_P7, C_P9], [C_P8, C_P11], [C_P10, C_P12]], [C_P10, C_P11, C_P12, C_P14]),
        (45, ([C_P1, C_P2, C_P4, C_P6], [C_P2, C_P3, C_P5, C_P7]), [C_P7, C_P8, C_P10, C_P12], [C_P6, C_P7, C_P8, C_P10], None),
        (46, ([C_P1, C_P3, C_P5, C_P8], [C_P2, C_P4, C_P6, C_P8]), [C_P8, C_P10, C_P11, C_P12], [[C_P6, C_P9], [C_P7, C_P10], [C_P8, C_P11], [C_P10, C_P12]], [C_P11, C_P12, C_P14, C_P12]),
        (47, ([C_P1, C_P2, C_P4, C_P6], [C_P2, C_P4, C_P5, C_P7]), [C_P7, C_P8, C_P9, C_P10], [[C_P6, C_P8], [C_P7, C_P9], [C_P8, C_P10], [C_P9, C_P12]], [C_P10, C_P11, C_P12, C_P14]),
        (48, ([C_P1, C_P3, C_P5, C_P7], [C_P2, C_P4, C_P6, C_P8]), [C_P8, C_P9, C_P10, C_P12], [[C_P6, C_P8], [C_P8, C_P10], [C_P9, C_P11], [C_P10, C_P12]], [C_P12, C_P14, C_P16, C_P14]),
    ]:
        t_idx = mallet_pillar_bar(bar_i, pils, ch_s, v_s, t_idx, stop="principal" if bar_i <= 43 else "full", org_amp=0.130, ch_amp=0.116, vib_amp=0.27, sub_echo=ech)

    # Section 4: The Blinding Abyss (Bars 49–70)
    t_idx = 0
    for bar_i, pils, ch_s, v_s, ech in [
        (49, ([C_P1, C_P2, C_P4, C_P6], [C_P2, C_P4, C_P5, C_P7]), [C_P8, C_P10, C_P11, C_P12], [[C_P6, C_P8], [C_P7, C_P10], [C_P8, C_P11], [C_P10, C_P12]], [C_P10, C_P11, C_P12, C_P14]),
        (50, ([C_P1, C_P3, C_P5, C_P8], [C_P2, C_P4, C_P6, C_P8]), [C_P10, C_P11, C_P12, C_P16], [[C_P7, C_P10], [C_P8, C_P11], [C_P10, C_P12], [C_P11, C_P16]], [C_P11, C_P12, C_P14, C_P16]),
    ]:
        t_idx = mallet_pillar_bar(bar_i, pils, ch_s, v_s, t_idx, stop="full", org_amp=0.132, ch_amp=0.120, vib_amp=0.275, sub_echo=ech)
    t_idx = mallet_virtuoso_bar(
        51, [(0.0, [EB_P1, EB_P2, EB_P4, EB_P6], 1.85), (2.0, [EB_P2, EB_P4, EB_P7, EB_P8], 1.85), (4.0, [EB_P2, EB_P6, EB_P8, EB_P11], 1.85)],
        [(0.0, EB_P8), (1.0, EB_P10), (2.0, EB_P11), (3.0, EB_P12), (4.0, EB_P14), (5.0, EB_P16)],
        [(0.0, [EB_P6, EB_P10]), (1.0, [EB_P7, EB_P11]), (2.0, [EB_P8, EB_P12]), (2.5, EB_P14), (3.0, [EB_P10, EB_P14]), (4.0, [EB_P11, EB_P16]), (4.5, EB_P14), (5.0, [EB_P12, EB_P16]), (5.5, EB_P18)],
        t_idx, stop="full", org_amp=0.130, ch_amp=0.118, vib_amp=0.27,
    )
    t_idx = mallet_pillar_bar(
        52, ([G_P1, G_P2, G_P4, G_P6], [G_P2, G_P4, G_P6, G_P8]), [G_P8, G_P10, G_P11, G_P16],
        [[G_P6, G_P10], [G_P8, G_P11], [G_P10, G_P14], [G_P12, G_P16]], t_idx, stop="full", org_amp=0.132, ch_amp=0.118, vib_amp=0.275, sub_echo=[G_P11, G_P12, G_P14, None], short_last=True,
    )
    t_idx = 16
    for bar_i, pils, o_tri, ch_s, v_s, ech in [
        (53, None, [[A_P2, A_P4, A_P6], [A_P2, A_P5, A_P8], [A_P3, A_P6, A_P10]], [A_P8, A_P10, A_P11, A_P12], [[A_P6, A_P8], [A_P7, A_P10], [A_P8, A_P11], [A_P10, A_P12]], [A_P9, A_P11, A_P12, A_P14]),
        (54, None, [[BB_P3, BB_P5, BB_P8], [BB_P4, BB_P6, BB_P10], [BB_P5, BB_P8, BB_P12]], [BB_P8, BB_P10, BB_P11, BB_P15], [[BB_P6, BB_P10], [BB_P8, BB_P12], [BB_P10, BB_P15], [BB_P12, BB_P16]], [BB_P11, BB_P14, BB_P16, BB_P20]),
        (55, ([FS_P2, FS_P4, FS_P6, FS_P8], [FS_P3, FS_P5, FS_P8, FS_P10]), None, [FS_P8, FS_P10, FS_P11, FS_P14], [[FS_P6, FS_P8], [FS_P7, FS_P10], [FS_P8, FS_P12], [FS_P10, FS_P14]], [FS_P9, FS_P11, FS_P14, FS_P16]),
        (56, ([D_P1, D_P2, D_P4, D_P6], [D_P2, D_P4, D_P7, D_P10]), None, [D_P8, D_P10, D_P11, D_P16], [[D_P6, D_P8], [D_P7, D_P10], [D_P8, D_P12], [D_P10, D_P16]], [D_P9, D_P11, D_P14, D_P16]),
        (57, None, [[C_P1, C_P2, C_P4, C_P6], [C_P2, C_P4, C_P5, C_P8], [C_P2, C_P5, C_P7, C_P10]], [C_P8, C_P10, C_P11, C_P12], [[C_P6, C_P8], [C_P7, C_P10], [C_P8, C_P11], [C_P10, C_P12]], [C_P9, C_P11, C_P12, C_P14]),
        (58, None, [[EB_P1, EB_P2, EB_P4, EB_P6], [EB_P2, EB_P4, EB_P7, EB_P8], [EB_P3, EB_P6, EB_P8, EB_P10]], [EB_P8, EB_P10, EB_P11, EB_P16], [[EB_P6, EB_P8], [EB_P7, EB_P10], [EB_P8, EB_P12], [EB_P11, EB_P16]], [EB_P10, EB_P11, EB_P14, EB_P16]),
    ]:
        t_idx = mallet_pillar_bar(bar_i, pils, ch_s, v_s, t_idx, stop="full", org_amp=0.128, ch_amp=0.115, vib_amp=0.265, sub_echo=ech, org_tri=o_tri, short_last=(bar_i == 58))
    t_idx = 56
    for bar_i, o_0, o_25, ch_5, vb_5 in [
        (59, [G_P1, G_P2, G_P4, G_P6], [EB_P1, EB_P2, EB_P4, EB_P7], [G_P8, G_P11, EB_P8, EB_P11, EB_P16], [G_P7, G_P10, EB_P7, EB_P10, EB_P14]),
        (60, [BB_P2, BB_P4, BB_P6, BB_P10], [A_P1, A_P2, A_P5, A_P8], [BB_P10, BB_P15, A_P8, A_P11, A_P16], [BB_P8, BB_P12, A_P7, A_P10, A_P14]),
    ]:
        t_idx = mallet_virtuoso_bar(
            bar_i, [(0.0, o_0, 2.25), (2.5, o_25, 3.15)],
            [(0.0, ch_5[0]), (1.25, ch_5[1]), (2.5, ch_5[2]), (3.75, ch_5[3]), (5.0, ch_5[4])],
            [(0.0, [vb_5[0], ch_5[0]]), (0.75, vb_5[1]), (1.5, [vb_5[1], ch_5[1]]), (2.5, [vb_5[2], ch_5[2]]), (3.25, vb_5[3]), (4.0, [vb_5[3], ch_5[3]]), (5.0, [vb_5[4], ch_5[4]])],
            t_idx, stop="full", org_amp=0.122, ch_amp=0.108, vib_amp=0.245,
        )
    t_idx = mallet_virtuoso_bar(
        61, [(0.0, [G_P2, G_P4, G_P6, G_P8], 2.55), (3.0, [G_P3, G_P5, G_P8, G_P10], 2.55)],
        [(0.0, G_P8), (1.5, G_P10), (2.25, G_P12), (3.0, G_P11), (4.5, G_P14)],
        [(0.0, [G_P6, G_P10]), (0.75, G_P12), (1.5, [G_P8, G_P11]), (2.25, G_P14), (3.0, [G_P7, G_P10]), (3.75, G_P12), (4.5, [G_P8, G_P12]), (5.25, G_P14)],
        t_idx, stop="full", org_amp=0.124, ch_amp=0.112, vib_amp=0.255,
    )
    for bar_i, pils, ch_s, v_s, ech in [
        (62, ([G_P2, G_P4, G_P7], [G_P3, G_P6, G_P9]), [G_P9, G_P10, G_P11, G_P14], [[G_P7, G_P9], [G_P8, G_P10], [G_P10, G_P12], [G_P11, G_P14]], [G_P10, G_P12, G_P14, G_P16]),
        (63, ([BB_P3, BB_P5, BB_P8], [BB_P4, BB_P6, BB_P10]), [BB_P8, BB_P10, BB_P11, BB_P15], [[BB_P6, BB_P10], [BB_P8, BB_P12], [BB_P10, BB_P15], [BB_P12, BB_P16]], [BB_P15, BB_P12, BB_P16, BB_P15]),
        (64, ([D_P2, D_P4, D_P6, D_P8], [D_P2, D_P4, D_P7, D_P10]), [D_P8, D_P10, D_P12, D_P16], [[D_P6, D_P8], [D_P8, D_P10], [D_P7, D_P11], [D_P10, D_P14]], [D_P10, D_P12, D_P14, D_P16]),
    ]:
        t_idx = mallet_pillar_bar(bar_i, pils, ch_s, v_s, t_idx, stop="full", org_amp=0.124, ch_amp=0.112, vib_amp=0.255, sub_echo=ech, short_last=False)

    # Stage D (Bars 65–70)
    for bar_i, pils, ch_s, v_s, ech in [
        (65, ([C_P1, C_P2, C_P4, C_P6, C_P8], [C_P2, C_P4, C_P5, C_P7, C_P10]), [C_P8, C_P10, C_P11, C_P12], [[C_P6, C_P8], [C_P7, C_P10], [C_P8, C_P11], [C_P10, C_P12]], [C_P10, C_P12, C_P14, C_P16]),
        (66, ([C_P1, C_P3, C_P5, C_P8, C_P10], [C_P2, C_P4, C_P6, C_P8, C_P12]), [C_P10, C_P11, C_P12, C_P16], [[C_P7, C_P10], [C_P8, C_P11], [C_P10, C_P12], [C_P12, C_P16]], [C_P11, C_P12, C_P14, C_P16]),
        (67, ([EB_P1, EB_P2, EB_P4, EB_P6, EB_P8], [EB_P2, EB_P4, EB_P7, EB_P8, EB_P10]), [EB_P8, EB_P10, EB_P11, EB_P16], [[EB_P6, EB_P8], [EB_P8, EB_P10], [EB_P10, EB_P12], [EB_P11, EB_P16]], [EB_P10, EB_P12, EB_P14, EB_P16]),
        (68, ([EB_P1, EB_P3, EB_P6, EB_P8, EB_P10], [EB_P2, EB_P4, EB_P7, EB_P10, EB_P12]), [EB_P10, EB_P11, EB_P12, EB_P16], [[EB_P7, EB_P10], [EB_P8, EB_P11], [EB_P10, EB_P14], [EB_P12, EB_P16]], [EB_P11, EB_P12, EB_P16, EB_P14]),
        (69, ([G_P1, G_P2, G_P4, G_P6, G_P8], [G_P2, G_P4, G_P6, G_P8, G_P10]), [G_P8, G_P10, G_P11, G_P16], [[G_P6, G_P8], [G_P8, G_P10], [G_P10, G_P12], [G_P11, G_P16]], [G_P10, G_P12, G_P14, G_P16]),
        (70, ([A_P1, A_P2, A_P4, A_P7, A_P10], [A_P2, A_P5, A_P8, A_P10, A_P12]), [A_P10, A_P11, A_P12, A_P16], [[A_P7, A_P10], [A_P8, A_P12], [A_P10, A_P14], [A_P12, A_P16]], [A_P11, A_P14, A_P16, A_P16]),
    ]:
        t_idx = mallet_virtuoso_bar(
            bar_i, [(0.0, pils[0], 2.55), (3.0, pils[1], 2.45 if bar_i == 70 else 2.55)],
            [(k * 1.5, ch_s[k]) for k in range(4)] + [(k * 1.5 + 0.75, ech[k]) for k in range(3)],
            [(k * 1.5, v_s[k]) for k in range(4)] + [(k * 1.5 + 0.75, ech[k]) for k in range(4 if bar_i < 70 else 3)],
            t_idx, stop="full", org_amp=0.116, ch_amp=0.106, vib_amp=0.238,
        )

    # Section 5: Epopteia Finale (Bars 71–83)
    for bar_i, o_evs, ch_s, v_s, ech, st_n, o_a in [
        (71, [(0.0, [D_P1, D_P2, D_P4, D_P6, D_P8], 2.6), (3.0, [D_P2, D_P4, D_P5, D_P8, D_P10], 2.6)], [D_P8, D_P10, D_P12, D_P16], [[D_P8, D_P12], [D_P9, D_P12], [D_P10, D_P14], [D_P12, D_P16]], [D_P10, D_P12, D_P14, D_P16], "full", 0.136),
        (72, [(0.0, [D_P2, D_P4, D_P6, D_P8], 2.6), (3.0, [G_P2, G_P4, G_P6, G_P8], 2.6)], [D_P9, D_P12, G_P8, G_P12], [[D_P6, D_P10], [D_P8, D_P12], [G_P6, G_P10], [G_P8, G_P12]], [D_P14, D_P16, G_P11, G_P14], "full", 0.130),
        (73, [(0.0, [EB_P1, EB_P2, EB_P4, EB_P7], 2.2), (2.5, [A_P1, A_P2, A_P5, A_P8], 3.1)], [EB_P8, EB_P11, A_P10, A_P16], [[EB_P6, EB_P10], [EB_P8, EB_P12], [A_P7, A_P10], [A_P10, A_P14]], [EB_P11, A_P8, A_P12, A_P16], "full", 0.130),
        (74, [(0.0, [D_P2, D_P4, D_P6, D_P8], 2.6), (3.0, [D_P3, D_P5, D_P7, D_P10], 2.6)], [D_P8, D_P10, D_P12, D_P14], [D_P6, D_P8, D_P10, D_P12], [D_P10, D_P12, D_P14, D_P16], "principal", 0.124),
        (75, [(0.0, [D_P2, D_P4, D_P7, D_P10], 2.6), (3.0, [D_P2, D_P4, D_P6, D_P8], 2.6)], [D_P10, D_P11, D_P12, D_P16], [[D_P7, D_P10], [D_P8, D_P11], [D_P10, D_P12], [D_P12, D_P16]], [D_P12, D_P14, D_P16, D_P18], "principal", 0.122),
        (76, [(0.0, [D_P1, D_P2, D_P4, D_P6, D_P8], 5.4)], [D_P8, D_P10, D_P12, D_P16], [[D_P6, D_P10], [D_P8, D_P12], [D_P10, D_P14], [D_P12, D_P16]], None, "principal", 0.122),
        (77, [(0.0, [BB_P3, BB_P5, BB_P8, BB_P10], 2.6), (3.0, [D_P2, D_P4, D_P6, D_P8], 2.6)], [BB_P10, BB_P15, D_P12, D_P16], [[BB_P8, BB_P12], [BB_P10, BB_P15], [D_P8, D_P12], [D_P10, D_P16]], [BB_P12, BB_P16, D_P14, D_P18], "positive", 0.118),
    ]:
        vb_list = [(k * 1.5, v_s[k]) for k in range(4)] + ([(k * 1.5 + 0.75, ech[k]) for k in range(4)] if ech else [])
        t_idx = mallet_virtuoso_bar(bar_i, o_evs, [(k * 1.5, ch_s[k]) for k in range(4)], vb_list, t_idx, stop=st_n, org_amp=o_a, ch_amp=0.114, vib_amp=0.25)

    for bar_i, pils, ch_s, v_s, ech, v_a in [
        (78, ([D_P2, D_P4, D_P6], [D_P3, D_P5, D_P8]), [D_P8, D_P10, D_P11, D_P12], [D_P6, D_P8, D_P10, D_P12], [D_P10, D_P12, D_P14, D_P16], 0.23),
        (79, ([D_P2, D_P4, D_P8], [D_P2, D_P5, D_P10]), [D_P10, D_P11, D_P12, D_P16], [D_P8, D_P9, D_P10, D_P12], [D_P12, D_P14, D_P16, D_P12], 0.22),
        (80, ([BB_P3, BB_P5, BB_P8], [BB_P4, BB_P6, BB_P10]), [BB_P8, BB_P10, BB_P11, BB_P12], [[BB_P6, BB_P10], [BB_P8, BB_P12], [BB_P10, BB_P12], [BB_P11, BB_P15]], [BB_P12, BB_P15, BB_P16, BB_P12], 0.225),
        (81, ([D_P2, D_P4, D_P6], [D_P3, D_P6, D_P8]), [D_P10, D_P12, D_P14, D_P16], [D_P8, D_P10, D_P12, D_P14], None, 0.195),
    ]:
        vb_c = [(k * 1.5, v_s[k]) for k in range(4)] + ([(k * 1.5 + 0.75, ech[k]) for k in range(4)] if ech else [])
        t_idx = mallet_virtuoso_bar(bar_i, [(0.0, pils[0], 2.55), (3.0, pils[1], 2.55)], [(k * 1.5, ch_s[k]) for k in range(4)], vb_c, t_idx, stop="positive", org_amp=0.106, ch_amp=0.098, vib_amp=v_a, bowed_halo=(0.3, [D_P8, D_P12], 5.0) if bar_i == 81 else None)

    goto(bars(81) + 0.04)
    play_organ_chord([D_P2, D_P4, D_P6, D_P8, D_P12], amp=0.104, dur=6.8, attack=0.6, release=3.0, stop="flute", pan=-0.08, cutoff=_organ_cutoff("flute"))
    goto(bars(81) + 0.08)
    play_hand_chime([D_P12, D_P16], amp=0.105, dur=6.0, pan=-0.22)
    goto(bars(81) + 0.12)
    play_vibraphone([D_P8, D_P10, D_P12], amp=0.20, dur=6.5, release=2.2, pan=+0.22)


@drum_slap
def thread_drums_ritual() -> None:
    def _hit(bar_i: int, off: float, kind: str, amp: float, *, pan: float | None = None, vel: str = "f", pitch: float | None = None) -> None:
        goto(bars(bar_i - 1) + off)
        pk = {"pitch": pitch} if pitch is not None else {}
        if kind == "bd":
            play_bass_drum(amp=amp, style="hit", vel=vel, pan=-0.10 if pan is None else pan, **pk)
        elif kind == "fd_o":
            play_frame_drum(amp=amp, style="open", size="large", pan=-0.22 if pan is None else pan, **pk)
        elif kind == "fd_m":
            play_frame_drum(amp=amp, style="muted", size="small", pan=+0.16 if pan is None else pan, **pk)
        elif kind == "fd_h":
            play_frame_drum(amp=amp, style="hand", size="small", pan=+0.16 if pan is None else pan, **pk)
        elif kind == "tabor":
            play_rope_snare(amp=amp, style="tabor", pan=+0.18 if pan is None else pan, **pk)
        elif kind == "field":
            play_rope_snare(amp=amp, style="field", pan=-0.18 if pan is None else pan, **pk)
        elif kind == "snare":
            play_rope_snare(amp=amp, style="snare", pan=+0.22 if pan is None else pan, **pk)
        else:
            p_def = +0.16 if "claves" in kind else -0.15
            play_wood_perc(amp=amp, style=kind, pan=p_def if pan is None else pan, **pk)

    def _roll(bar0: int, a0: float, t1: float, a1: float, vel: str, dur: float, rel: float) -> None:
        goto(bars(bar0))
        play_bass_drum(amp=[(0.0, a0), (t1, a1)], style="roll", vel=vel, dur=dur, release=rel, pan=-0.10)

    # Section 1: Initiatio Pulsus (Bars 1–20)
    for bar_i in range(1, 9):
        _hit(bar_i, 0.0, "bd" if bar_i in (1, 5) else "fd_o", 0.25 if bar_i in (1, 5) else 0.26, vel="mf")
        _hit(bar_i, 2.0, "tabor", 0.20)
        _hit(bar_i, 3.0, "slit_lo", 0.16, pan=-0.14)
        _hit(bar_i, 4.0, "fd_h", 0.24)
        if bar_i >= 5:
            _hit(bar_i, 5.0, "slit_hi", 0.16, pan=+0.14)
    for bar_i in range(9, 20):
        _hit(bar_i, 0.0, "bd" if bar_i in (9, 12, 15, 17) else "fd_o", 0.30 if bar_i in (9, 12, 15, 17) else 0.29, vel="mf")
        for off, k, a in [(1.5, "claves_lo", 0.17), (2.0, "fd_o", 0.27), (3.0, "tabor", 0.22), (4.0, "fd_h", 0.26), (5.0, "field", 0.19)]:
            _hit(bar_i, off, k, a)
    _roll(19, 0.16, 5.0, 0.32, "mf", 5.3, 0.4)

    # Section 2: Machina Kykeon (Bars 21–28; Bars 21–24 humanized)
    for bar_i, hits in [
        (21, [(0.0, "bd", 0.33), (1.0, "wood_hi", 0.19), (1.5, "tabor", 0.24), (2.5, "fd_m", 0.23), (3.5, "bd", 0.31), (4.5, "fd_h", 0.28), (5.5, "snare", 0.23)]),
        (22, [(0.0, "fd_o", 0.31), (1.0, "tabor", 0.23), (2.0, "wood_lo", 0.19), (3.0, "bd", 0.33), (4.0, "fd_h", 0.28), (5.0, "field", 0.22), (5.5, "wood_hi", 0.18)]),
        (23, [(0.0, "bd", 0.33), (1.5, "tabor", 0.25), (2.25, "wood_hi", 0.19), (3.0, "bd", 0.34), (4.0, "fd_o", 0.30), (5.0, "tabor", 0.24), (5.5, "snare", 0.24)]),
        (24, [(0.0, "fd_o", 0.32), (1.0, "wood_lo", 0.19), (2.5, "bd", 0.35), (3.5, "tabor", 0.25), (4.0, "fd_h", 0.29), (4.5, "field", 0.24), (5.0, "snare", 0.26), (5.5, "snare", 0.28)]),
        (25, [(0.0, "bd", 0.32), (1.5, "wood_hi", 0.18), (2.0, "tabor", 0.24), (3.0, "fd_o", 0.27), (3.5, "fd_m", 0.23), (4.0, "fd_h", 0.28), (5.25, "tabor", 0.21)]),
    ]:
        for h_idx, (h_off, h_kind, h_amp) in enumerate(hits):
            if bar_i <= 24:
                t_jit = 0.005 * (1.0 + _hum_bi("drm", bar_i, h_idx, 7)) if h_off == 0.0 else 0.017 * _hum_bi("drm", bar_i, h_idx, 11)
                eff_off = _clamp(h_off + t_jit, 0.0, BAR_LEN - 0.04)
                eff_amp = h_amp * (1.0 + 0.058 * _hum_bi("drm", bar_i, h_idx, 19))
                h_pitch = round(0.16 * _hum_bi("drm", bar_i, h_idx, 23), 3)
                if bar_i == 24 and h_kind == "snare" and h_off >= 4.9:
                    h_pitch = -0.18 if h_off < 5.25 else +0.14
                    eff_amp = h_amp * (0.94 if h_off < 5.25 else 1.05)
            else:
                eff_off, eff_amp, h_pitch = h_off, h_amp, 0.0
            if h_kind == "wood_hi":
                _hit(bar_i, eff_off, "slit_hi", eff_amp, pan=-0.15, pitch=h_pitch * 0.7)
            elif h_kind == "wood_lo":
                _hit(bar_i, eff_off, "slit_lo", eff_amp, pan=+0.15, pitch=h_pitch * 0.7)
            elif h_kind == "bd":
                _hit(bar_i, eff_off, "bd", eff_amp, vel="f" if h_amp >= 0.34 else "mf", pitch=h_pitch * 0.4)
            else:
                _hit(bar_i, eff_off, h_kind, eff_amp, pitch=h_pitch)
    for bar_i in range(26, 29):
        for off, k, a in [(0.0, "fd_o", 0.30), (1.5, "slit_hi" if bar_i % 2 else "slit_lo", 0.18), (2.0, "tabor", 0.24), (3.5, "fd_m", 0.23), (4.0, "fd_h", 0.28)]:
            _hit(bar_i, off, k, a)

    # Section 3: Ekstasis Threshold (Bars 29–48; Bars 35–38 hushed Persephone heartbeat)
    for bar_i in range(29, 48):
        if 35 <= bar_i <= 38:
            _hit(bar_i, 0.0, "fd_m", 0.20, pan=-0.18)
            _hit(bar_i, 1.5, "slit_lo", 0.13, pan=+0.16)
            _hit(bar_i, 3.0, "tabor", 0.16, pan=+0.20)
            _hit(bar_i, 4.5, "fd_m", 0.17, pan=-0.14)
            continue
        prog = (bar_i - 29) / 18.0
        _hit(bar_i, 0.0, "bd", 0.30 + 0.08 * prog, vel="mf" if prog < 0.55 else "f")
        _hit(bar_i, 2.0, "fd_o", 0.30 + 0.07 * prog)
        if bar_i >= 35:
            _hit(bar_i, 3.0, "tabor", 0.22 + 0.05 * prog, pan=+0.20)
        _hit(bar_i, 4.0, "fd_h", 0.28 + 0.07 * prog)
        if bar_i >= 41:
            _hit(bar_i, 5.0, "field", 0.24 + 0.05 * prog)
    _roll(47, 0.20, 4.8, 0.42, "f", 5.2, 0.35)

    # Section 4: The Blinding Abyss (Bars 49–70)
    for bar_i, hits_a in [
        (49, [(0.0, "bd", 0.38), (1.5, "claves_lo", 0.18), (2.0, "fd_o", 0.33), (3.75, "slit_lo", 0.17), (4.0, "fd_h", 0.32), (5.0, "field", 0.22)]),
        (50, [(0.0, "fd_o", 0.34), (1.5, "claves_hi", 0.18), (2.0, "fd_o", 0.32), (3.0, "tabor", 0.24), (4.0, "fd_h", 0.33), (5.0, "field", 0.23)]),
        (51, [(0.0, "bd", 0.38), (1.5, "slit_hi", 0.19), (2.0, "fd_o", 0.35), (3.0, "tabor", 0.25), (4.0, "fd_h", 0.34), (5.0, "field", 0.24)]),
    ]:
        for h_off, h_kind, h_amp in hits_a:
            _hit(bar_i, h_off, h_kind, h_amp)
    _roll(51, 0.22, 5.2, 0.44, "ff", 5.4, 0.45)
    for bar_i in range(53, 58):
        for off, k, a, p in [(0.0, "bd", 0.37, None), (1.5, "tabor", 0.26, +0.20), (2.0, "fd_o", 0.35, None), (3.0, "slit_hi", 0.21, -0.16), (4.0, "fd_h", 0.34, None), (4.5, "field", 0.24, -0.20), (5.0, "snare", 0.27, None)]:
            _hit(bar_i, off, k, a, pan=p)
    _roll(57, 0.22, 5.2, 0.43, "ff", 5.4, 0.4)
    for bar_i in (59, 60):
        for off, k, a, p in [(0.0, "bd", 0.35, None), (1.25, "fd_o", 0.31, None), (2.5, "bd", 0.33, None), (2.52, "snare", 0.26, None), (3.75, "fd_h", 0.32, None), (4.75, "tabor", 0.25, -0.18)]:
            _hit(bar_i, off, k, a, pan=p)
    for bar_i in range(61, 65):
        _hit(bar_i, 0.0, "bd", 0.35)
        _hit(bar_i, 1.5, "slit_hi" if bar_i % 2 else "slit_lo", 0.19)
        _hit(bar_i, 2.0, "tabor", 0.25)
        _hit(bar_i, 3.0, "bd" if bar_i in (61, 64) else "fd_o", 0.33 if bar_i in (61, 64) else 0.31)
        _hit(bar_i, 3.5, "fd_m", 0.25)
        _hit(bar_i, 4.0, "fd_h", 0.32)
        _hit(bar_i, 5.0, "snare" if bar_i >= 63 else "tabor", 0.26, pan=+0.22 if bar_i >= 63 else -0.18)
        if bar_i == 64:
            _hit(64, 5.5, "snare", 0.28)
    for bar_i in range(65, 70):
        for off, k, a in [(0.0, "bd", 0.37), (0.75, "slit_hi", 0.20), (1.5, "tabor", 0.25), (2.25, "fd_o", 0.33), (3.0, "bd", 0.35), (3.75, "field", 0.25), (4.5, "fd_h", 0.34), (5.25, "snare", 0.27)]:
            _hit(bar_i, off, k, a)
    _roll(69, 0.21, 5.2, 0.39, "ff", 5.4, 0.45)

    # Section 5: Epopteia Finale (Bars 71–83)
    goto(bars(70))
    play_bass_drum(amp=0.40, style="deep", vel="f", dur=4.8, release=1.8, pan=-0.10)
    _hit(71, 2.0, "tabor", 0.25)
    _hit(71, 4.0, "fd_h", 0.31)
    for bar_i in range(72, 78):
        _hit(bar_i, 0.0, "bd" if bar_i in (73, 74, 76) else "fd_o", 0.33 if bar_i in (73, 74, 76) else 0.31, vel="mf")
        if bar_i == 73:
            _hit(73, 1.25, "slit_hi", 0.19, pan=-0.14)
            _hit(73, 2.5, "bd", 0.34, vel="mf")
        else:
            _hit(bar_i, 2.0, "tabor", 0.24)
        if bar_i == 72:
            _hit(72, 3.0, "bd", 0.32, vel="mf")
        elif bar_i == 77:
            _hit(77, 3.0, "slit_lo", 0.18, pan=-0.14)
        _hit(bar_i, 4.0, "fd_h", 0.29)
        if bar_i in (72, 73):
            _hit(bar_i, 5.0, "tabor", 0.22, pan=-0.18)
    for bar_i in range(78, 82):
        fade = 1.0 - 0.09 * (bar_i - 78)
        _hit(bar_i, 0.0, "fd_o", 0.26 * fade)
        _hit(bar_i, 2.0, "slit_lo", 0.16 * fade, pan=-0.14)
        _hit(bar_i, 4.0, "fd_h", 0.23 * fade)
    goto(bars(81))
    play_bass_drum(amp=0.28, style="deep", vel="mf", dur=6.0, release=2.6, pan=-0.10)


@metals_clarity
def thread_timpani_metals() -> None:
    def _timp(bar_i: int, off: float, note: float, amp: float, dur: float, vel: str) -> None:
        goto(bars(bar_i - 1) + off)
        play_timpani(note, amp=amp, dur=dur, vel=vel, pan=-0.16)

    def _troll(bar0: int, off: float, note: float, dur: float, amp, rel: float) -> None:
        goto(bars(bar0) + off)
        play_timpani_roll(note, dur=dur, amp=amp, release=rel, pan=-0.16, advance=False)

    def _iron(bar0: int, off: float, amp: float, style: str, vel: str, pan: float = +0.24) -> None:
        goto(bars(bar0) + off)
        play_iron_perc(amp=amp, style=style, vel=vel, pan=pan)

    # Section 1 (Bars 1–20)
    _timp(1, 0.044, D_P2, 0.30, 3.5, "mf")
    _timp(5, 0.044, D_P2, 0.32, 3.5, "mf")
    _timp(9, 0.044, EB_P2, 0.36, 3.5, "f")
    _iron(8, 0.072, 0.24, "brake", "p", +0.22)
    _troll(10, 0.03, EB_P2, 5.4, [(0.0, 0.18), (5.4, 0.34)], 0.4)
    _timp(12, 0.044, D_P2, 0.35, 3.5, "f")
    _timp(15, 0.044, G_P2, 0.34, 3.5, "mf")
    _timp(17, 0.044, A_P2, 0.36, 3.8, "f")
    _troll(19, 0.03, A_P2, 5.4, [(0.0, 0.18), (5.4, 0.36)], 0.45)

    # Section 2 (Bars 21–28; Bars 21–24 humanized)
    for idx_tm, (bar_i, off_t, t_note, t_amp, ir_kind) in enumerate([
        (21, 0.014, D_P2, 0.35, "anvil_dark"), (21, 3.516, FS_P3, 0.34, None),
        (22, 0.018, EB_P2, 0.36, "brake"), (22, 3.015, BB_P3, 0.36, None),
        (23, 0.015, BB_P4, 0.35, None), (23, 3.020, C_P2, 0.38, "anvil"), (24, 0.016, FS_P3, 0.35, None),
    ]):
        t_ev = max(0.004, off_t + 0.011 * _hum_bi("tmp", bar_i, idx_tm, 13))
        _timp(bar_i, t_ev, t_note, t_amp * (1.0 + 0.045 * _hum_bi("tmp", bar_i, idx_tm, 17)), 2.6 + 0.18 * _hum_bi("tmp", bar_i, idx_tm, 21), "f" if t_amp >= 0.36 else "mf")
        if ir_kind is not None:
            goto(bars(bar_i - 1) + t_ev + 0.015 + 0.007 * abs(_hum_bi("irn", bar_i, idx_tm, 29)))
            play_iron_perc(amp=0.23 * (1.0 + 0.05 * _hum_bi("irn", bar_i, idx_tm, 31)), style=ir_kind, vel="p", pan=+0.24, pitch=round(0.14 * _hum_bi("irn", bar_i, idx_tm, 37), 3))
    _troll(23, 2.514, A_P2, 3.14, [(0.0, 0.18), (1.75, 0.25), (3.14, 0.40)], 0.38)
    goto(bars(23) + 2.528)
    play_cymbal(amp=0.25, style="swell_short", dur=3.08, release=0.6, pan=+0.26)
    _timp(25, 0.044, G_P2, 0.35, 3.6, "mf")
    _timp(27, 0.044, BB_P4, 0.35, 3.6, "mf")
    _timp(28, 0.044, D_P2, 0.34, 5.8, "mf")

    # Section 3 (Bars 29–48)
    for bar_i, t_note, t_amp in [(29, D_P2, 0.34), (31, D_P3, 0.35), (33, G_P2, 0.36), (34, D_P2, 0.36), (35, BB_P4, 0.37), (37, BB_P3, 0.38), (39, BB_P4, 0.40)]:
        _timp(bar_i, 0.044, t_note, t_amp, 3.6, "mf" if t_amp < 0.37 else "f")
        if bar_i == 35:
            goto(bars(34) + 0.072)
            play_cymbal(amp=0.22, style="bell", vel="mf", pan=+0.24)
    _troll(39, 0.03, BB_P4, 5.4, [(0.0, 0.20), (5.4, 0.38)], 0.4)
    _timp(41, 0.044, C_P2, 0.42, 3.8, "f")
    goto(bars(40) + 0.075)
    play_tam_tam(amp=0.26, style="hit", vel="mf", dur=6.0, release=2.2, pan=+0.18)
    _timp(44, 0.044, C_P2, 0.42, 3.6, "f")
    _timp(45, 0.044, C_P3 - 12.0, 0.44, 3.6, "f")
    _troll(46, 0.03, C_P2, 10.8, [(0.0, 0.22), (10.8, 0.42)], 0.35)
    goto(bars(46) + 0.075)
    play_cymbal(amp=0.28, style="swell_long", dur=10.0, release=0.6, pan=+0.26)

    # Section 4 (Bars 49–70)
    _timp(49, 0.045, C_P2, 0.45, 3.5, "f")
    _iron(48, 0.075, 0.28, "anvil", "mf")
    _timp(50, 0.045, C_P3 - 12.0, 0.44, 2.8, "f")
    _iron(49, 0.075, 0.25, "brake", "p", +0.22)
    _timp(50, 3.045, C_P2, 0.36, 2.6, "mf")
    _troll(50, 0.03, EB_P2, 5.5, [(0.0, 0.24), (5.5, 0.42)], 0.45)
    goto(bars(50) + 0.055)
    play_tam_tam(amp=0.40, style="roll_long", dur=10.4, release=1.2, pan=+0.18)
    goto(bars(50) + 0.075)
    play_cymbal(amp=0.35, style="swell_long", dur=10.4, release=1.2, pan=+0.26)
    _troll(51, 0.03, G_P2, 5.4, [(0.0, 0.38), (5.4, 0.50)], 0.45)

    for bar_i, t_n0, t_n3, ir_st in [(53, A_P2, A_P3, "anvil"), (54, BB_P4, BB_P3, "brake"), (55, FS_P3, FS_P4, "anvil_dark"), (56, D_P2, D_P3, "brake"), (57, C_P2, C_P3 - 12.0, "anvil")]:
        _timp(bar_i, 0.044, t_n0, 0.42, 2.6, "f")
        _iron(bar_i - 1, 0.074, 0.25, ir_st, "mf")
        _timp(bar_i, 3.044, t_n3, 0.37, 2.5, "mf")
    _troll(57, 0.03, EB_P2, 5.4, [(0.0, 0.25), (5.4, 0.44)], 0.4)
    goto(bars(57) + 0.065)
    play_cymbal(amp=0.30, style="swell_med", dur=5.2, release=0.8, pan=+0.26)

    for bar_i, t_n0, t_n25 in [(59, G_P2, EB_P2), (60, BB_P3, A_P2)]:
        _timp(bar_i, 0.048, t_n0, 0.39, 2.3, "f")
        _timp(bar_i, 2.548, t_n25, 0.37, 3.0, "f")
        _iron(bar_i - 1, 2.576, 0.24, "anvil" if bar_i % 2 else "brake", "mf")
    for bar_i, off_t, t_n, t_a, ir_st in [(61, 0.048, G_P2, 0.38, "brake"), (61, 3.048, G_P3, 0.35, None), (62, 0.048, G_P2, 0.36, None), (63, 0.048, BB_P4, 0.38, "anvil_dark"), (63, 3.048, BB_P3, 0.35, None), (64, 0.048, D_P2, 0.37, None)]:
        _timp(bar_i, off_t, t_n, t_a, 2.6, "f" if t_a >= 0.37 else "mf")
        if ir_st is not None:
            _iron(bar_i - 1, off_t + 0.028, 0.23, ir_st, "mf")
    _troll(63, 3.03, D_P2, 2.65, [(0.0, 0.22), (2.65, 0.40)], 0.38)
    goto(bars(63) + 3.06)
    play_cymbal(amp=0.26, style="swell_short", dur=2.6, release=0.55, pan=+0.26)

    _timp(65, 0.048, C_P2, 0.42, 3.5, "f")
    _iron(64, 0.076, 0.28, "anvil", "f")
    _timp(66, 0.048, C_P2, 0.42, 3.5, "f")
    goto(bars(65) + 1.50)
    play_tam_tam(amp=0.31, style="scrape_1", dur=4.2, release=0.9, pan=-0.26)
    _troll(66, 0.03, EB_P2, 11.4, [(0.0, 0.25), (11.4, 0.44)], 0.45)
    goto(bars(66) + 0.065)
    play_cymbal(amp=0.28, style="clash", vel="mp", dur=3.5, release=1.4, pan=+0.34)
    goto(bars(67) + 0.055)
    play_tam_tam(amp=0.35, style="roll_long", dur=16.0, release=1.4, pan=+0.18)
    goto(bars(67) + 0.100)
    play_cymbal(amp=0.30, style="bow_2", dur=5.6, release=1.0, pan=-0.34)
    _troll(68, 0.03, G_P2, 5.5, [(0.0, 0.26), (5.5, 0.36)], 0.4)
    goto(bars(68) + 0.075)
    play_cymbal(amp=0.28, style="swell_long", dur=10.8, release=1.2, pan=+0.26)
    goto(bars(68) + 0.100)
    play_iron_perc(amp=0.28, style="triangle", vel="f", pan=+0.42)
    _troll(69, 0.03, A_P2, 5.4, [(0.0, 0.28), (5.4, 0.38)], 0.45)

    # Section 5 (Bars 71–83)
    _timp(71, 0.048, D_P2, 0.46, 4.5, "f")
    goto(bars(70) + 0.078)
    play_tam_tam(amp=0.30, style="hit", vel="mf", dur=7.5, release=2.5, pan=+0.18)
    for bar_i, off_t, t_n, t_a in [(72, 3.048, G_P2, 0.37), (73, 0.048, EB_P2, 0.37), (73, 2.548, A_P2, 0.40), (74, 0.048, D_P2, 0.38), (76, 0.048, D_P2, 0.38)]:
        _timp(bar_i, off_t, t_n, t_a, 3.0, "f" if t_a >= 0.39 else "mf")
    _timp(77, 0.048, BB_P4, 0.34, 2.6, "mf")
    _troll(76, 3.03, D_P2, 2.6, [(0.0, 0.24), (2.6, 0.16)], 0.7)
    for bar_i, n, a, d, v in [(78, D_P2, 0.28, 3.5, "mf"), (80, BB_P4, 0.25, 3.5, "p"), (81, D_P2, 0.22, 3.5, "p"), (82, D_P2, 0.30, 5.5, "mf")]:
        _timp(bar_i, 0.048, n, a, d, v)


@bells_shimmer
def thread_bells_bowls_sub() -> None:
    # Section 1 (Bars 1–20)
    goto(0.16)
    play_tubular_bell(f0=F_D, partial_p=8.0, amp=0.145 * BELL_TRIM, dur=5.0, tuning="pure", pan=-0.12)
    goto(0.22)
    sub_ground(dur=48.0, f0=F_D, amp=0.068, attack=0.8, release=1.4, advance=False)
    for bar0, fn, f_cur, p_p, ba, bd, pan, sd, sa in [
        (8, play_church_bell, F_EB, 8.0, 0.16, 5.5, +0.14, 18.0, 0.076),
        (11, play_tubular_bell, F_D, 8.0, 0.15, 5.0, -0.12, 18.0, 0.072),
        (14, None, F_G, 0.0, 0.0, 0.0, 0.0, 12.0, 0.076),
        (16, play_large_bell, F_A, 4.0, 0.165, 6.5, +0.10, 24.0, 0.078),
    ]:
        if fn is not None:
            goto(bars(bar0) + 0.16)
            fn(f0=f_cur, partial_p=p_p, amp=ba * BELL_TRIM, dur=bd, tuning="pure", pan=pan)
        goto(bars(bar0) + 0.22)
        sub_ground(dur=sd, f0=f_cur, amp=sa, attack=0.6, release=1.2, advance=False)

    # Section 2 (Bars 21–28; Bars 21–24 humanized)
    for idx_bl, (bar_i, off_b, f_cur, d_b, b_kind, p_p) in enumerate([
        (21, 0.0, F_D, 3.5, "tubular", 8.0), (21, 3.5, F_FS, 2.5, "church", 8.0),
        (22, 0.0, F_EB, 3.0, "church", 8.0), (22, 3.0, F_BB, 6.0, "large", 4.0),
        (23, 3.0, F_C, 3.0, "large", 4.0), (24, 0.0, F_FS, 2.5, "tubular", 8.0), (24, 2.5, F_A, 3.5, "large", 4.0),
    ]):
        b_lag = 0.052 + 0.014 * _hum_bi("bel", bar_i, idx_bl, 11)
        goto(bars(bar_i - 1) + off_b + b_lag)
        play_bell(kind=b_kind, f0=f_cur, partial_p=p_p, amp=0.155 * BELL_TRIM * (1.0 + 0.048 * _hum_bi("bel", bar_i, idx_bl, 19)), dur=3.8 + 0.25 * _hum_bi("bel", bar_i, idx_bl, 23), tuning="pure", pan=-0.12 if int(off_b + bar_i) % 2 else +0.12)
        goto(bars(bar_i - 1) + off_b + b_lag + 0.018)
        sub_ground(dur=d_b, f0=f_cur, amp=0.080, attack=0.35, release=0.75, advance=False)
    for bar_i, f_cur, d_b, b_kind, p_p in [(25, F_G, 12.0, "tubular", 8.0), (27, F_BB, 6.0, "church", 12.0), (28, F_D, 5.6, "small", 16.0)]:
        goto(bars(bar_i - 1) + 0.16)
        play_bell(kind=b_kind, f0=f_cur, partial_p=p_p, amp=0.155 * BELL_TRIM, dur=5.5, tuning="pure", pan=-0.12 if bar_i % 2 else +0.12)
        goto(bars(bar_i - 1) + 0.22)
        sub_ground(dur=d_b, f0=f_cur, amp=0.078, attack=0.6, release=1.2, advance=False)

    # Section 3 (Bars 29–48; Bars 35–38 rubbed singing bowls + Olympus whispered Eleusinian liturgy)
    _ol_root = Path(SAMPLES_ROOT) / "Olympus Symphonic Choir - Samples" / "Samples"
    for bar_i, f_cur, d_b, b_kind, p_p, b_a in [
        (29, F_D, 24.0, "church", 8.0, 0.155), (33, F_G, 6.0, "tubular", 8.0, 0.155), (34, F_D, 6.0, "tubular", 10.0, 0.155),
        (35, F_BB, 36.0, "church", 10.0, 0.165), (37, F_BB, 0.0, "tubular", 12.0, 0.155), (39, F_BB, 0.0, "large", 4.0, 0.170),
        (41, F_C, 48.0, "large", 4.0, 0.175), (45, F_C, 0.0, "church", 8.0, 0.175),
    ]:
        goto(bars(bar_i - 1) + 0.16)
        play_bell(kind=b_kind, f0=f_cur, partial_p=p_p, amp=b_a * BELL_TRIM, dur=6.0, tuning="pure", pan=-0.10 if bar_i % 2 else +0.12)
        if d_b > 0.0:
            goto(bars(bar_i - 1) + 0.22)
            sub_ground(dur=d_b, f0=f_cur, amp=0.084, attack=0.6, release=1.2, advance=False)
        if bar_i == 35:
            goto(bars(34) + 0.30)
            play_singing_bowl(BB_P8, amp=0.178, dur=10.8, style="rubbed", pan=-0.30, attack=1.2, release=2.2)
            goto(bars(34) + 0.50)
            play_vocal_whisper(str(_ol_root / "whisper/loop/a/vc_poly_S_whisper_devo_A.wav"), amp=0.26, pan=-0.48, attack=0.7, sustain=6.5, release=1.8, send=0.38, loop=False, normalize=True)
            goto(bars(35) + 1.00)
            play_vocal_whisper(str(_ol_root / "poly whisper/poly slow/A/mc_poly_S_whisper_03_kyri_a.wav"), amp=0.22, pan=+0.42, attack=0.5, sustain=4.2, release=1.5, send=0.36, loop=False, normalize=True)
        elif bar_i == 37:
            goto(bars(36) + 0.30)
            play_singing_bowl(BB_P12, amp=0.178, dur=10.8, style="rubbed", pan=+0.30, attack=1.2, release=2.2)
            goto(bars(36) + 0.55)
            play_vocal_whisper(str(_ol_root / "whisper/loop/a/vc_poly_s_whisper_kyria_a.wav"), amp=0.26, pan=+0.50, attack=0.7, sustain=6.2, release=1.8, send=0.38, loop=False, normalize=True)
            goto(bars(36) + 2.20)
            play_vocal_whisper(str(_ol_root / "poly whisper/poly slow/A/mc_poly_S_whisper_10_ador_a.wav"), amp=0.21, pan=-0.40, attack=0.7, sustain=6.8, release=1.8, send=0.36, loop=False, normalize=True)

    # Section 4 (Bars 49–70)
    for bar_i, f_cur, d_b, a_v, rel_b, b_kind in [(49, F_C, 12.0, 0.084, 1.4, "large"), (51, F_EB, 6.0, 0.084, 1.4, "church"), (52, F_G, 5.15, 0.085, 0.65, None)]:
        goto(bars(bar_i - 1) + 0.12)
        play_sub_fundamental(dur=d_b, f0=f_cur, amp=a_v, attack=0.5, release=rel_b, advance=False)
        if b_kind is not None:
            goto(bars(bar_i - 1) + 0.16)
            play_bell(kind=b_kind, f0=f_cur, partial_p=4.0 if b_kind == "large" else 8.0, amp=0.165 * BELL_TRIM, dur=5.8, tuning="pure", pan=+0.10 if b_kind == "large" else -0.10)
    for bar_i, f_cur, d_b, b_kind, p_p in [(53, F_A, 6.0, "large", 4.0), (54, F_BB, 6.0, "church", 10.0), (55, F_FS, 6.0, "church", 8.0), (56, F_D, 6.0, "large", 4.0), (57, F_C, 6.0, "large", 4.0), (58, F_EB, 5.35, "church", 8.0)]:
        goto(bars(bar_i - 1) + 0.14)
        play_bell(kind=b_kind, f0=f_cur, partial_p=p_p, amp=0.175 * BELL_TRIM, dur=5.5, tuning="pure", pan=-0.08 if bar_i % 2 else +0.10)
        goto(bars(bar_i - 1) + 0.20)
        play_sub_fundamental(dur=d_b, f0=f_cur, amp=0.082, attack=0.45, release=0.65 if bar_i == 58 else 0.9, advance=False)
    for bar_i, off_b, f_cur, d_b, b_kind, p_p in [
        (59, 0.0, F_G, 2.5, "tubular", 8.0), (59, 2.5, F_EB, 3.5, "church", 8.0), (60, 0.0, F_BB, 2.5, "large", 4.0), (60, 2.5, F_A, 3.5, "church", 8.0),
        (61, 0.0, F_G, 12.0, "tubular", 8.0), (63, 0.0, F_BB, 6.0, "church", 12.0), (64, 0.0, F_D, 5.6, "tubular", 16.0),
        (65, 0.0, F_C, 12.0, "large", 4.0), (67, 0.0, F_EB, 12.0, "large", 4.0), (69, 0.0, F_G, 6.0, "church", 8.0), (70, 0.0, F_A, 5.4, "large", 4.0),
    ]:
        goto(bars(bar_i - 1) + off_b + 0.14)
        play_bell(kind=b_kind, f0=f_cur, partial_p=p_p, amp=0.172 * BELL_TRIM, dur=min(5.5, d_b + 1.2), tuning="pure", pan=-0.08 if int(bar_i + off_b) % 2 else +0.10)
        goto(bars(bar_i - 1) + off_b + 0.20)
        play_sub_fundamental(dur=d_b, f0=f_cur, amp=0.084, attack=0.35, release=min(0.9, d_b * 0.35), advance=False)

    # Section 5 (Bars 71–83)
    for bar_i, off_b, f_cur, d_b, b_kind, p_p, b_a, pan_b in [
        (71, 0.0, F_D, 9.0, "large", 4.0, 0.19, -0.08), (72, 3.0, F_G, 3.0, "tubular", 8.0, 0.155, -0.08),
        (73, 0.0, F_EB, 2.5, "church", 8.0, 0.16, +0.12), (73, 2.5, F_A, 3.5, "tubular", 8.0, 0.165, +0.12),
        (74, 0.0, F_D, 18.0, "large", 4.0, 0.175, -0.08), (76, 0.0, F_D, 0.0, "church", 8.0, 0.165, -0.08),
        (77, 0.0, F_BB, 3.0, "tubular", 10.0, 0.15, +0.12), (77, 3.0, F_D, 3.0, "small", 16.0, 0.145, -0.08),
        (78, 0.0, F_D, 12.0, "tubular", 12.0, 0.135, -0.08), (80, 0.0, F_BB, 6.0, "small", 15.0, 0.13, -0.08),
        (81, 0.0, F_D, 6.0, "small", 16.0, 0.125, +0.12),
    ]:
        goto(bars(bar_i - 1) + off_b + 0.16)
        play_bell(kind=b_kind, f0=f_cur, partial_p=p_p, amp=b_a * BELL_TRIM, dur=5.5, tuning="pure", pan=pan_b)
        if d_b > 0.0:
            goto(bars(bar_i - 1) + off_b + 0.22)
            sub_ground(dur=d_b, f0=f_cur, amp=0.078, attack=0.5, release=min(1.4, d_b * 0.4), advance=False)
    goto(bars(81) + 0.16)
    play_large_bell(f0=F_D, partial_p=4.0, amp=0.17 * BELL_TRIM, dur=7.5, tuning="pure", pan=-0.06)
    goto(bars(81) + 0.22)
    sub_ground(dur=6.8, f0=F_D, amp=0.070, attack=1.0, release=3.0, advance=False)


@choir_diction
def thread_choir_basso() -> None:
    s1_phryg = glide_curve(EB_P4, D_P4, hold_beats=1.5, glide_beats=2.0, total_beats=5.8, steps=12)
    choir_line("basso_profondo", bars(4), [
        (D_P3, 1.5, "stac:tse"), (D_P4, 1.5, "stac:eh"), (D_P3, 3.0, "s:oh", _so("en")),
        (None, 1.5, "r"), (D_P3, 1.5, "stac:tse"), (D_P4, 1.5, "stac:ah"), (D_P3, 1.5, "stac:sah"),
        (D_P3, 1.5, "stac:tse"), (D_P4, 1.5, "stac:oh"), (D_P3, 3.0, "s:oos", _so("ees")),
        (D_P4, 1.0, "stac:eh"), (D_P3, 1.0, "stac:sah"), (D_P4, 1.0, "stac:oos"), (D_P3, 3.0, "s:oom", _bl("oom")),
    ], default_amp=0.124, quantize=0.72, default_ensemble="solo")
    choir_line("basso_profondo", bars(8), [
        (EB_P3, 1.5, "stac:bog"), (EB_P4, 1.5, "stac:spodt"), (EB_P3, 1.5, "stac:crux"), (EB_P4, 1.5, "stac:doom"),
        (EB_P3, 1.0, "stac:tse"), (EB_P4, 1.0, "stac:ah"), (EB_P3, 1.0, "stac:oh"), (EB_P4, 3.0, "s:voh", _bl("oos")),
        (EB_P4, 1.5, "stac:kay"), (EB_P3, 1.5, "stac:eh"), (EB_P4, 3.0, "s:oh", OPT_LEG), (s1_phryg, 5.8, VOW_PHRYG, OPT_PHRYG),
    ], default_amp=0.124)
    choir_line("basso_profondo", bars(12), [
        (D_P3, 1.5, "stac:ah"), (D_P4, 1.5, "stac:men"), (D_P3, 1.0, "stac:eh"), (D_P4, 1.0, "stac:rees"), (None, 1.0, "r"),
        (D_P4, 1.5, "stac:kay"), (D_P3, 1.5, "stac:eh"), (D_P4, 3.0, "s:oh", _bl("en")),
        (G_P2, 1.5, "stac:sah"), (G_P3, 1.5, "stac:voh"), (G_P2, 1.0, "stac:yah"), (G_P3, 1.0, "stac:yoo"), (G_P2, 1.0, "stac:doom"),
        (G_P3, 3.0, "s:hay", OPT_LEG), (G_P2, 2.8, "ah->oo", _bl("oom", connect=True, legato=0.96)),
        (A_P2, 2.0, "stac:kay"), (A_P3, 2.0, "stac:rees"), (A_P2, 2.0, "stac:eh"),
        (A_P2, 2.0, "stac:tse"), (A_P3, 2.0, "stac:sah"), (A_P2, 2.0, "stac:doom"),
        (A_P2, 1.5, "stac:voh"), (A_P3, 1.5, "stac:oh"), (A_P2, 3.0, "s:rees", _ch("ees")),
        (A_P2, 3.0, "s:doom", _ch("oom")), (None, 3.0, "r"),
    ], default_amp=0.128)
    choir_line("basso_profondo", bars(24), [
        (G_P2, 1.5, "stac:kay"), (G_P3, 1.5, "stac:eh"), (None, 1.5, "r"), (G_P2, 1.5, "stac:oh"),
        (G_P3, 1.0, "stac:ah"), (G_P2, 1.0, "stac:men"), (G_P3, 1.0, "stac:eh"), (G_P2, 3.0, "s:rees", {"release_syl": "ees"}),
        (BB_P4, 1.5, "stac:day"), (BB_P5, 1.5, "stac:men"), (BB_P4, 3.0, "s:eh", {"release_syl": "eh"}),
        (D_P3, 1.5, "stac:kay"), (D_P4, 1.5, "stac:oh"), (None, 3.0, "r"),
    ], default_amp=0.126)
    s3_basso_c = glide_curve(BB_P4, C_P2, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("basso_profondo", bars(28), [
        (D_P3, 1.5, "stac:tse"), (D_P4, 1.5, "stac:ah"), (D_P3, 3.0, "s:oh", _bl("oos")),
        (D_P4, 1.0, "stac:kay"), (D_P3, 1.0, "stac:eh"), (D_P4, 1.0, "stac:oh"), (D_P3, 3.0, "s:men", _bl("en")),
        (D_P3, 1.5, "stac:eh"), (D_P4, 1.5, "stac:sah"), (D_P3, 3.0, "s:rees", _bl("ees")),
        (D_P3, 6.0, "w:adoramus", _bl("oos", release=0.42)),
        (G_P2, 1.5, "stac:bog"), (G_P3, 1.5, "stac:spodt"), (G_P2, 3.0, "s:doom", _bl("oom")),
        (D_P3, 1.5, "stac:tse"), (D_P4, 1.5, "stac:sah"), (D_P3, 2.8, "s:oh", _bl("oos")),
        (BB_P4, 1.5, "stac:tse", _so(amp=0.164)), (None, 4.5, "r"),
        (None, 3.0, "r"), (BB_P5, 1.5, "stac:oh", _so(amp=0.164)), (BB_P4, 1.5, "stac:oos", _so(amp=0.164)),
        (BB_P4, 1.5, "stac:vo", _so(amp=0.164)), (BB_P5, 1.5, "stac:nah", _so(amp=0.164)), (None, 3.0, "r"),
        (None, 3.0, "r"), (BB_P4, 1.5, "stac:tse", _so(amp=0.164)), (BB_P5, 1.5, "stac:ah", _so(amp=0.164)),
        (s3_basso_c, 11.8, VOW_S3, OPT_S3),
        (C_P2, 1.5, "stac:kay"), (C_P3, 1.5, "stac:eh"), (C_P2, 3.0, "s:oh", _bl("en")),
        (C_P2, 6.0, "w:adoramus", _bl("oos")),
        (C_P2, 1.5, "stac:eh"), (C_P3, 1.5, "stac:sah"), (C_P2, 1.5, "stac:rees"), (None, 1.5, "r"),
        (C_P2, 1.0, "stac:tse"), (C_P3, 1.0, "stac:ah"), (C_P2, 1.0, "stac:sah"), (C_P2, 3.0, "s:doom", _bl("oom")),
        (C_P2, 1.5, "stac:bog"), (C_P3, 1.5, "stac:spodt"), (C_P2, 3.0, "s:voh", _bl("oos")),
        (C_P2, 1.0, "stac:kay"), (C_P2, 1.0, "stac:eh"), (C_P3, 1.0, "stac:oh"), (C_P2, 1.5, "stac:crux"), (C_P3, 1.5, "stac:doom"),
        (C_P2, 1.0, "stac:eh"), (C_P3, 1.0, "stac:sah"), (C_P2, 1.0, "stac:rees"), (C_P2, 1.0, "stac:kay"), (C_P3, 1.0, "stac:oh"), (C_P2, 1.0, "stac:yah"),
        (C_P2, 1.5, "stac:kay"), (C_P3, 1.5, "stac:oh"), (C_P2, 2.4, "s:rees", _ch("ees", release=0.35)),
    ], default_amp=0.134)
    choir_line("basso_profondo", bars(60), [
        (G_P2, 1.5, "stac:kay"), (G_P3, 1.5, "stac:eh"), (None, 1.5, "r"), (G_P2, 1.5, "stac:oh"),
        (G_P3, 1.0, "stac:ah"), (G_P2, 1.0, "stac:men"), (G_P3, 1.0, "stac:eh"), (G_P2, 3.0, "s:rees", _bl("ees")),
        (BB_P4, 1.5, "stac:day"), (BB_P5, 1.5, "stac:men"), (BB_P4, 3.0, "s:eh", _ch("en")),
        (D_P3, 1.5, "stac:kay"), (D_P4, 1.5, "stac:oh"), (D_P3, 1.0, "stac:tse"), (D_P4, 1.0, "stac:sah"), (D_P3, 0.8, "stac:doom"),
    ], default_amp=0.138)
    choir_line("basso_profondo", bars(64), [
        (C_P2, 3.0, "s:crux", _bl("ux")), (C_P3, 3.0, "s:doom", _bl("oom")),
        (C_P2, 1.5, "stac:bog"), (C_P3, 1.5, "stac:spodt"), (C_P2, 3.0, "s:voh", _bl("oos")),
        (EB_P3, 3.0, "s:voh", _bl("oos")), (EB_P4, 1.5, "stac:crux"), (EB_P3, 1.5, "stac:doom"),
        (EB_P3, 1.0, "stac:tse"), (EB_P4, 1.0, "stac:ah"), (EB_P3, 1.0, "stac:sah"), (EB_P4, 1.5, "stac:bog"), (EB_P3, 1.5, "stac:doom"),
        (G_P2, 2.0, "stac:kay"), (G_P3, 2.0, "stac:oh"), (G_P2, 2.0, "s:rees", _bl("ees")),
        (A_P2, 1.0, "stac:yah"), (A_P3, 1.0, "stac:yoo"), (A_P2, 1.0, "stac:voh"), (A_P3, 2.7, "s:oom", _ch("oom", amp=0.110)),
    ], default_amp=0.134)
    choir_line("basso_profondo", bars(70), [
        (None, 2.0, "r"), (D_P4, 1.5, "stac:ah"), (D_P3, 1.0, "stac:men"), (D_P4, 1.5, "s:rees", _bl("ees")),
        (None, 1.5, "r"), (D_P3, 0.75, "stac:kay"), (D_P4, 0.75, "stac:eh"), (G_P2, 1.5, "stac:voh"), (G_P3, 1.5, "s:rees", _bl("ees")),
        (EB_P3, 1.0, "stac:tse"), (EB_P4, 1.5, "s:sah", _ch("oos")), (A_P2, 1.0, "stac:kay"), (A_P3, 0.8, "stac:oh"), (A_P2, 1.5, "s:oom", _ch("oom")),
    ], default_amp=0.138)
    s5_wedge = glide_curve(EB_P4, D_P4, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("basso_profondo", bars(73), [
        (s5_wedge, 11.8, [(0.0, "oo"), (3.4, "oh"), (6.5, "ah")], OPT_WEDGE), (None, 0.2, "r"),
        (D_P3, 6.0, "w:gloria", OPT_GLORIA),
        (BB_P4, 1.5, "s:day", _bl()), (BB_P5, 1.5, "stac:men"), (D_P3, 1.0, "stac:kay"), (D_P4, 2.0, "s:oh", _bl("en")),
        (D_P3, 1.5, "stac:tse", _so(amp=0.122)), (D_P4, 1.5, "stac:eh", _so(amp=0.120)), (D_P3, 1.5, "stac:oh", _so(amp=0.118)), (None, 1.5, "r"),
        (D_P3, 4.5, "w:amen", _so("en", amp=0.132)), (None, 1.3, "r"),
    ], default_amp=0.138)
    choir_line("basso_profondo", bars(79), [
        (BB_P5, 1.0, "stac:vo", _so(amp=0.098, vel="p")), (None, 5.0, "r"),
        (D_P3, 9.0, [(0.0, "oh"), (2.2, "oo"), (4.8, "mm")], _hum(0.080)),
    ], default_amp=0.105)


@choir_diction
def thread_choir_bass_1() -> None:
    s1_phryg = glide_curve(EB_P6, D_P6, hold_beats=1.5, glide_beats=2.0, total_beats=5.8, steps=12)
    choir_line("bass_1", bars(4), [
        (None, 1.5, "r"), (D_P5, 1.5, "stac:tse"), (D_P6, 1.5, "stac:eh"), (D_P5, 1.5, "stac:oh"),
        (D_P6, 1.5, "stac:tse"), (D_P5, 1.5, "stac:ah"), (D_P6, 3.0, "s:oh", _so("oos")),
        (None, 1.5, "r"), (D_P5, 1.5, "stac:eh"), (D_P6, 1.5, "stac:sah"), (D_P5, 1.5, "stac:oos"),
        (D_P6, 1.0, "stac:tse"), (D_P5, 1.0, "stac:oh"), (D_P6, 1.0, "stac:oos"), (D_P5, 3.0, "s:men", _bl("en")),
    ], default_amp=0.122, quantize=0.72, default_ensemble="solo")
    choir_line("bass_1", bars(8), [
        (EB_P4, 1.5, "stac:crux"), (EB_P5, 1.5, "stac:bog"), (EB_P6, 1.5, "stac:spodt"), (EB_P5, 1.5, "stac:sah"),
        (EB_P6, 1.0, "stac:kay"), (EB_P5, 1.0, "stac:eh"), (EB_P6, 1.0, "stac:oh"), (EB_P5, 3.0, "s:rees", _bl("ees")),
        (EB_P5, 1.5, "stac:tse"), (EB_P6, 1.5, "stac:sah"), (EB_P5, 3.0, "s:oh", OPT_LEG), (s1_phryg, 5.8, VOW_PHRYG, OPT_PHRYG),
    ], default_amp=0.122)
    choir_line("bass_1", bars(12), [
        (None, 1.5, "r"), (D_P5, 1.5, "stac:ah"), (D_P6, 1.0, "stac:men"), (D_P5, 1.0, "stac:eh"), (D_P6, 1.0, "stac:rees"),
        (D_P5, 1.5, "stac:voh"), (D_P6, 1.5, "stac:sah"), (D_P5, 3.0, "s:rees", _bl("ees")),
        (G_P4, 1.5, "stac:kay"), (G_P5, 1.5, "stac:eh"), (G_P4, 1.0, "stac:oh"), (G_P5, 1.0, "stac:yah"), (G_P4, 1.0, "stac:yeh"),
        (G_P5, 3.0, "s:voh", OPT_LEG), (G_P4, 2.8, "oh->oo", _bl("oos", connect=True, legato=0.96)),
        (A_P3, 2.0, "stac:eh"), (A_P4, 2.0, "stac:sah"), (A_P5, 2.0, "stac:rees"),
        (A_P4, 2.0, "stac:kay"), (A_P3, 2.0, "stac:oh"), (A_P4, 2.0, "stac:men"),
        (A_P4, 1.5, "stac:crux"), (A_P5, 1.5, "stac:voh"), (A_P4, 3.0, "s:oom", _ch("oom")),
        (A_P4, 3.0, "s:rees", _ch("ees")), (None, 3.0, "r"),
    ], default_amp=0.125)
    choir_line("bass_1", bars(24), [
        (None, 1.5, "r"), (G_P4, 1.5, "stac:kay"), (G_P5, 1.5, "stac:eh"), (G_P4, 1.5, "stac:oh"),
        (G_P5, 1.0, "stac:sah"), (G_P4, 1.0, "stac:voh"), (G_P5, 1.0, "stac:oh"), (G_P4, 3.0, "s:men", {"release_syl": "en"}),
        (BB_P6, 1.5, "stac:kay"), (BB_P8, 1.5, "stac:oh"), (BB_P6, 3.0, "s:rees", {"release_syl": "ees"}),
        (None, 1.5, "r"), (D_P5, 1.5, "stac:eh"), (D_P6, 1.5, "stac:sah"), (None, 1.5, "r"),
    ], default_amp=0.124)
    s3_bass1_c = glide_curve(BB_P6, C_P3, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("bass_1", bars(28), [
        (D_P5, 1.5, "stac:tse"), (D_P6, 1.5, "stac:ah"), (D_P5, 3.0, "s:sah", _bl("ees")),
        (D_P6, 1.0, "stac:eh"), (D_P5, 1.0, "stac:sah"), (D_P6, 1.0, "stac:rees"), (D_P5, 3.0, "s:oh", _bl("en")),
        (D_P5, 1.5, "stac:kay"), (D_P6, 1.5, "stac:oh"), (D_P5, 3.0, "s:rees", _bl("ees")),
        (D_P6, 6.0, "w:adoramus", _bl("oos")),
        (G_P4, 1.5, "stac:crux"), (G_P5, 1.5, "stac:voh"), (G_P4, 3.0, "s:oom", _bl("oom")),
        (D_P5, 1.5, "stac:ah"), (D_P6, 1.5, "stac:men"), (D_P5, 2.8, "s:eh", _bl("ees")),
        (None, 3.0, "r"), (BB_P6, 1.5, "stac:tse", _so(amp=0.162)), (None, 1.5, "r"),
        (BB_P8, 1.5, "stac:oh", _so(amp=0.162)), (None, 4.5, "r"),
        (None, 3.0, "r"), (BB_P6, 1.5, "stac:vo", _so(amp=0.162)), (BB_P8, 1.5, "stac:nah", _so(amp=0.162)),
        (BB_P6, 1.5, "stac:eh", _so(amp=0.162)), (None, 4.5, "r"),
        (s3_bass1_c, 11.8, VOW_S3, OPT_S3),
        (C_P3, 1.5, "stac:eh"), (C_P4, 1.5, "stac:sah"), (C_P3, 3.0, "s:rees", _bl("ees")),
        (C_P3, 6.0, "w:nashikh", _bl("ihk")),
        (None, 1.5, "r"), (C_P3, 1.5, "stac:kay"), (C_P4, 1.5, "stac:eh"), (C_P3, 1.5, "stac:oh"),
        (C_P4, 1.0, "stac:tse"), (C_P3, 1.0, "stac:ah"), (C_P4, 1.0, "stac:oh"), (C_P3, 3.0, "s:oom", _bl("oom")),
        (C_P3, 1.5, "stac:crux"), (C_P4, 1.5, "stac:doom"), (C_P3, 3.0, "s:rees", _bl("ees")),
        (C_P3, 1.0, "stac:eh"), (C_P4, 1.0, "stac:sah"), (C_P3, 1.0, "stac:rees"), (C_P4, 1.5, "stac:bog"), (C_P3, 1.5, "stac:spodt"),
        (C_P3, 1.0, "stac:kay"), (C_P4, 1.0, "stac:eh"), (C_P3, 1.0, "stac:oh"), (C_P4, 1.0, "stac:voh"), (C_P3, 1.0, "stac:sah"), (C_P4, 1.0, "stac:yeh"),
        (C_P3, 1.5, "stac:eh"), (C_P4, 1.5, "stac:sah"), (C_P4, 2.4, "s:ees", _ch("ees", release=0.35)),
    ], default_amp=0.132)
    choir_line("bass_1", bars(60), [
        (None, 1.5, "r"), (G_P4, 1.5, "stac:kay"), (G_P5, 1.5, "stac:eh"), (G_P4, 1.5, "stac:oh"),
        (G_P5, 1.0, "stac:sah"), (G_P4, 1.0, "stac:voh"), (G_P5, 1.0, "stac:oh"), (G_P4, 3.0, "s:men", _bl("en")),
        (BB_P6, 1.5, "stac:kay"), (BB_P8, 1.5, "stac:oh"), (BB_P6, 3.0, "s:rees", _ch("ees")),
        (None, 1.5, "r"), (D_P5, 1.5, "stac:eh"), (D_P6, 1.0, "stac:sah"), (D_P7, 1.0, "stac:voh"), (D_P6, 0.8, "stac:rees"),
    ], default_amp=0.136)
    choir_line("bass_1", bars(64), [
        (C_P3, 3.0, "s:crux", _bl("ux")), (C_P4, 3.0, "s:doom", _bl("oom")),
        (C_P3, 1.5, "stac:bog"), (C_P4, 1.5, "stac:spodt"), (C_P4, 3.0, "s:voh", _bl("oos")),
        (EB_P5, 3.0, "s:voh", _bl("oos")), (EB_P6, 1.5, "stac:crux"), (EB_P5, 1.5, "stac:doom"),
        (EB_P5, 1.0, "stac:tse"), (EB_P6, 1.0, "stac:ah"), (EB_P5, 1.0, "stac:sah"), (EB_P6, 1.5, "stac:bog"), (EB_P5, 1.5, "stac:doom"),
        (G_P4, 2.0, "stac:kay"), (G_P5, 2.0, "stac:oh"), (G_P4, 2.0, "s:rees", _bl("ees")),
        (A_P4, 1.0, "stac:yah"), (A_P5, 1.0, "stac:yoo"), (A_P4, 1.0, "stac:voh"), (A_P5, 2.7, "s:oom", _ch("oom", amp=0.112)),
    ], default_amp=0.144)
    choir_line("bass_1", bars(70), [
        (None, 1.0, "r"), (D_P6, 1.5, "stac:ah"), (D_P5, 1.5, "stac:men"), (D_P6, 2.0, "s:rees", _bl("ees")),
        (None, 1.5, "r"), (D_P5, 0.75, "stac:kay"), (D_P6, 0.75, "stac:eh"), (G_P4, 1.5, "stac:sah"), (G_P5, 1.5, "s:ees", _bl("ees")),
        (EB_P5, 1.0, "stac:tse"), (EB_P6, 1.5, "s:sah", _ch("oos")), (A_P4, 1.0, "stac:kay"), (A_P5, 0.8, "stac:oh"), (A_P4, 1.5, "s:oom", _ch("oom")),
    ], default_amp=0.136)
    s5_wedge = glide_curve(53.0, D_P5, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("bass_1", bars(73), [
        (s5_wedge, 11.8, VOW_WEDGE, OPT_WEDGE), (None, 0.2, "r"),
        (D_P6, 6.0, "w:gloria", OPT_GLORIA),
        (BB_P6, 1.5, "s:day", _bl()), (BB_P8, 1.5, "stac:men"), (D_P5, 1.0, "stac:kay"), (D_P6, 2.0, "s:rees", _bl("ees")),
        (D_P5, 1.5, "stac:tse", _so(amp=0.120)), (D_P6, 1.5, "stac:eh", _so(amp=0.118)), (D_P5, 1.5, "stac:oh", _so(amp=0.116)), (None, 1.5, "r"),
        (D_P5, 4.5, "w:amen", _so("en", amp=0.130)), (None, 1.3, "r"),
    ], default_amp=0.136)
    choir_line("bass_1", bars(79), [
        (None, 1.0, "r"), (BB_P6, 1.0, "stac:eh", _so(amp=0.096, vel="p")), (None, 4.0, "r"),
        (None, 0.5, "r"), (D_P5, 8.5, [(0.0, "oh"), (2.0, "oo"), (4.5, "mm")], _hum(0.078)),
    ], default_amp=0.104)


@choir_diction
def thread_choir_tenor() -> None:
    s1_phryg = glide_curve(EB_P8, D_P8, hold_beats=1.5, glide_beats=2.0, total_beats=5.8, steps=12)
    choir_line("tenor", bars(4), [
        (D_P6, 1.5, "stac:eh"), (D_P7, 1.5, "stac:sah"), (D_P8, 3.0, "s:ikh", _so("ees")),
        (D_P7, 1.5, "stac:ikh"), (D_P8, 1.5, "stac:eh"), (D_P6, 3.0, "s:oh", _so("en")),
        (D_P8, 1.0, "stac:tse"), (D_P7, 1.0, "stac:ah"), (D_P8, 1.0, "stac:oh"), (D_P6, 1.5, "stac:vo"), (D_P7, 1.5, "stac:ikh"),
        (D_P8, 1.5, "stac:ah"), (D_P7, 1.5, "stac:nah"), (D_P6, 3.0, "s:ees", _bl("ees")),
    ], default_amp=0.124, quantize=0.72, default_ensemble="solo")
    choir_line("tenor", bars(8), [
        (EB_P6, 1.5, "stac:bog"), (EB_P7, 1.5, "stac:spodt"), (EB_P8, 1.5, "stac:crux"), (EB_P7, 1.5, "stac:sah"),
        (EB_P8, 1.0, "stac:eh"), (EB_P7, 1.0, "stac:sah"), (EB_P8, 1.0, "stac:rees"), (EB_P6, 3.0, "s:voh", _bl("oos")),
        (EB_P7, 1.5, "stac:kay"), (EB_P8, 1.5, "stac:oh"), (EB_P7, 3.0, "s:rees", OPT_LEG),
        (s1_phryg, 5.8, VOW_PHRYG, _bl(soloist="tenor_1", connect=True, legato=0.96, release=0.6)),
    ], default_amp=0.124)
    choir_line("tenor", bars(12), [
        (D_P6, 1.5, "stac:ah"), (D_P7, 1.5, "stac:men"), (D_P8, 1.0, "stac:eh"), (D_P9, 1.0, "stac:rees"), (D_P8, 1.0, "stac:oh"),
        (D_P7, 1.5, "stac:kay"), (D_P8, 1.5, "stac:eh"), (D_P6, 3.0, "s:oh", _bl("en")),
        (G_P5, 1.5, "stac:voh"), (G_P6, 1.5, "stac:sah"), (G_P7, 1.0, "stac:yah"), (G_P6, 1.0, "stac:yeh"), (G_P5, 1.0, "stac:doom"),
        (G_P6, 3.0, "s:hay", OPT_LEG), (G_P5, 2.8, "eh->ee", _bl("ees", connect=True, legato=0.96)),
        (A_P5, 2.0, "stac:kay"), (A_P6, 2.0, "stac:eh"), (A_P7, 2.0, "stac:oh"),
        (A_P6, 2.0, "stac:tse"), (A_P5, 2.0, "stac:ah"), (A_P6, 2.0, "stac:sah"),
        (A_P6, 1.5, "stac:voh"), (A_P7, 1.5, "stac:oh"), (A_P6, 3.0, "s:rees", _ch("ees")),
        (A_P6, 3.0, "s:oom", _ch("oom")), (None, 3.0, "r"),
    ], default_amp=0.126)
    choir_line("tenor", bars(24), [
        (G_P5, 1.5, "stac:eh"), (G_P6, 1.5, "stac:sah"), (None, 1.5, "r"), (G_P7, 1.5, "stac:rees"),
        (G_P6, 1.0, "stac:kay"), (G_P7, 1.0, "stac:eh"), (G_P6, 1.0, "stac:oh"), (G_P5, 3.0, "s:en", {"release_syl": "en"}),
        (BB_P8, 1.5, "stac:kay"), (BB_P9, 1.5, "stac:oh"), (BB_P10, 3.0, "s:rees", {"release_syl": "ees"}),
        (D_P6, 1.5, "stac:ah"), (D_P7, 1.5, "stac:men"), (None, 3.0, "r"),
    ], default_amp=0.125)
    s3_ten_c5 = glide_curve(C_P4, C_P5, hold_beats=2.0, glide_beats=3.0, total_beats=11.8, steps=12)
    choir_line("tenor", bars(28), [
        (D_P7, 1.5, "stac:tse"), (D_P8, 1.5, "stac:ah"), (D_P7, 3.0, "s:oh", _bl("oos")),
        (D_P8, 1.0, "stac:kay"), (D_P7, 1.0, "stac:eh"), (D_P8, 1.0, "stac:oh"), (D_P6, 3.0, "s:men", _bl("en")),
        (D_P7, 1.5, "stac:eh"), (D_P8, 1.5, "stac:sah"), (D_P7, 3.0, "s:ees", _bl("ees")),
        (D_P7, 6.0, "w:adoramus", _bl("oos", release=0.42)),
        (G_P5, 1.5, "stac:bog"), (G_P6, 1.5, "stac:spodt"), (G_P7, 3.0, "s:voh", _bl("oos")),
        (D_P7, 1.5, "stac:tse"), (D_P8, 1.5, "stac:sah"), (D_P7, 2.8, "s:ees", _bl("ees")),
        (BB_P8, 1.5, "stac:ikh", _so(amp=0.164)), (None, 4.5, "r"),
        (None, 3.0, "r"), (BB_P9, 1.5, "stac:oh", _so(amp=0.164)), (BB_P10, 1.5, "stac:ikh", _so(amp=0.164)),
        (BB_P8, 1.5, "stac:vo", _so(amp=0.164)), (BB_P10, 1.5, "stac:nah", _so(amp=0.164)), (None, 3.0, "r"),
        (None, 3.0, "r"), (BB_P9, 1.5, "stac:tse", _so(amp=0.164)), (BB_P10, 1.5, "stac:ah", _so(amp=0.164)),
        (C_P4, 11.8, [(0.0, "oo"), (4.2, "oh"), (8.0, "eh")], _bl(soloist="tenor_1", straight_tone=True, vibrato=False)),
        (s3_ten_c5, 11.8, [(0.0, "eh"), (3.2, "oh"), (6.2, "ah")], _bl(soloist="tenor_1", tie=True, connect=True, legato=0.98, vibrato=[(0.0, 0.0), (5.8, 0.0), (11.8, 0.10)], release=0.45)),
        (C_P5, 1.5, "stac:eh"), (C_P6, 1.5, "stac:sah"), (C_P5, 1.5, "stac:rees"), (None, 1.5, "r"),
        (C_P5, 1.0, "stac:tse"), (C_P6, 1.0, "stac:ah"), (C_P5, 1.0, "stac:sah"), (C_P6, 3.0, "s:voh", _bl("oos")),
        (C_P5, 1.5, "stac:kay"), (C_P6, 1.5, "stac:oh"), (C_P5, 3.0, "s:rees", _bl("ees")),
        (C_P5, 1.0, "stac:kay"), (C_P6, 1.0, "stac:eh"), (C_P5, 1.0, "stac:oh"), (C_P6, 1.5, "stac:crux"), (C_P5, 1.5, "stac:doom"),
        (C_P5, 1.0, "stac:eh"), (C_P6, 1.0, "stac:sah"), (C_P5, 1.0, "stac:rees"), (C_P6, 1.0, "stac:kay"), (C_P5, 1.0, "stac:oh"), (C_P6, 1.0, "stac:yah"),
        (C_P5, 1.5, "stac:kay"), (C_P6, 1.5, "stac:rees"), (C_P6, 2.4, "s:ees", _ch("ees", release=0.35)),
    ], default_amp=0.134)
    choir_line("tenor", bars(60), [
        (G_P5, 1.5, "stac:eh"), (G_P6, 1.5, "stac:sah"), (None, 1.5, "r"), (G_P7, 1.5, "stac:rees"),
        (G_P6, 1.0, "stac:kay"), (G_P7, 1.0, "stac:eh"), (G_P6, 1.0, "stac:oh"), (G_P5, 3.0, "s:en", _bl("en")),
        (BB_P8, 1.5, "stac:kay"), (BB_P9, 1.5, "stac:oh"), (BB_P10, 3.0, "s:rees", _ch("ees")),
        (D_P6, 1.5, "stac:ah"), (D_P7, 1.5, "stac:men"), (D_P8, 1.0, "stac:tse"), (D_P7, 1.0, "stac:ah"), (D_P7, 0.8, "stac:oh"),
    ], default_amp=0.138)
    choir_line("tenor", bars(64), [
        (None, 1.5, "r"), (C_P5, 3.0, "s:crux", _bl("ux")), (C_P6, 3.0, "s:doom", _bl("oom")),
        (C_P5, 1.5, "stac:kay"), (C_P6, 3.0, "s:rees", _bl("ees")),
        (EB_P7, 1.5, "stac:voh"), (EB_P8, 1.5, "stac:sah"), (EB_P7, 3.0, "s:oh", _bl("oos")),
        (EB_P7, 1.0, "stac:eh"), (EB_P8, 1.0, "stac:sah"), (EB_P7, 1.0, "stac:rees"), (EB_P8, 1.5, "stac:crux"), (EB_P7, 1.5, "stac:doom"),
        (G_P6, 1.5, "stac:voh"), (G_P7, 1.5, "stac:oh"), (G_P8, 3.0, "s:ees", _bl("ees")),
        (A_P6, 1.0, "stac:yah"), (A_P7, 1.0, "stac:yoo"), (A_P6, 1.0, "stac:kay"), (A_P7, 2.7, "s:oom", _ch("oom", amp=0.110)),
    ], default_amp=0.134)
    choir_line("tenor", bars(70), [
        (D_P8, 1.5, "stac:eh"), (D_P6, 1.5, "stac:sah"), (D_P7, 1.5, "stac:rees"), (D_P8, 1.5, "s:ees", _bl("ees")),
        (None, 1.5, "r"), (D_P7, 0.75, "stac:kay"), (D_P8, 0.75, "stac:eh"), (G_P6, 1.5, "stac:voh"), (G_P7, 1.5, "s:ees", _bl("ees")),
        (EB_P6, 1.0, "stac:tse"), (EB_P7, 1.5, "s:sah", _ch("oos")), (A_P6, 1.0, "stac:kay"), (A_P7, 0.8, "stac:oh"), (A_P6, 1.5, "s:oom", _ch("oom")),
    ], default_amp=0.138)
    s5_wedge = glide_curve(60.0, D_P7, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("tenor", bars(73), [
        (s5_wedge, 11.8, VOW_WEDGE, OPT_WEDGE), (None, 0.2, "r"),
        (D_P8, 6.0, "w:gloria", OPT_GLORIA),
        (BB_P8, 1.5, "s:day", _bl()), (BB_P10, 1.5, "stac:men"), (D_P7, 1.0, "stac:kay"), (D_P8, 2.0, "s:oh", _bl("en")),
        (D_P7, 1.5, "stac:ikh", _so(amp=0.120)), (D_P8, 1.5, "stac:eh", _so(amp=0.118)), (D_P7, 1.5, "stac:oh", _so(amp=0.116)), (None, 1.5, "r"),
        (D_P8, 4.5, "w:amen", _so("en", amp=0.130)), (None, 1.3, "r"),
    ], default_amp=0.138)
    choir_line("tenor", bars(79), [
        (None, 2.0, "r"), (BB_P8, 1.0, "stac:oh", _so(amp=0.096, vel="p")), (None, 3.0, "r"),
        (None, 1.0, "r"), (D_P6, 7.2, [(0.0, "oh"), (1.8, "oo"), (3.9, "mm")], _hum(0.078)),
    ], default_amp=0.104)


@choir_diction
def thread_choir_alto() -> None:
    s1_phryg = glide_curve(EB_P10, D_P10, hold_beats=1.5, glide_beats=2.0, total_beats=5.8, steps=12)
    choir_line("alto", bars(4), [
        (None, 1.5, "r"), (D_P8, 1.5, "stac:toom"), (D_P9, 1.5, "stac:moos"), (D_P10, 1.5, "stac:eh"),
        (D_P8, 1.5, "stac:tee"), (D_P10, 1.5, "stac:oh"), (D_P8, 3.0, "s:ah", _so("ees")),
        (None, 1.5, "r"), (D_P9, 1.5, "stac:tee"), (D_P10, 1.5, "stac:ah"), (D_P8, 1.5, "stac:ah"),
        (D_P10, 1.0, "stac:eh"), (D_P9, 1.0, "stac:lah"), (D_P10, 1.0, "stac:toos"), (D_P8, 3.0, "s:oh", _bl("en")),
    ], default_amp=0.124, quantize=0.72, default_ensemble="solo")
    choir_line("alto", bars(8), [
        (EB_P8, 1.5, "stac:crux"), (EB_P9, 1.5, "stac:bog"), (EB_P10, 1.5, "stac:sah"), (EB_P8, 1.5, "stac:doom"),
        (EB_P10, 1.0, "stac:kay"), (EB_P9, 1.0, "stac:eh"), (EB_P10, 1.0, "stac:oh"), (EB_P8, 3.0, "s:rees", _bl("ees")),
        (EB_P9, 1.5, "stac:tse"), (EB_P10, 1.5, "stac:sah"), (EB_P9, 3.0, "s:oh", OPT_LEG), (s1_phryg, 5.8, [(0.0, "ah"), (2.4, "oo")], OPT_PHRYG),
    ], default_amp=0.124)
    choir_line("alto", bars(12), [
        (None, 1.5, "r"), (D_P8, 1.5, "stac:kay"), (D_P9, 1.0, "stac:eh"), (D_P10, 1.0, "stac:oh"), (D_P8, 1.0, "stac:men"),
        (D_P9, 1.5, "stac:ah"), (D_P10, 1.5, "stac:men"), (D_P8, 3.0, "s:ees", _bl("ees")),
        (G_P6, 1.5, "stac:day"), (G_P7, 1.5, "stac:men"), (G_P8, 1.0, "stac:eh"), (G_P7, 1.0, "stac:sah"), (G_P6, 1.0, "stac:oh"),
        (G_P8, 3.0, "s:voh", OPT_LEG), (G_P7, 2.8, "oh->oo", _bl("oos", connect=True, legato=0.96)),
        (A_P6, 2.0, "stac:eh"), (A_P7, 2.0, "stac:sah"), (A_P8, 2.0, "stac:ees"),
        (A_P7, 2.0, "stac:kay"), (A_P6, 2.0, "stac:oh"), (A_P7, 2.0, "stac:rees"),
        (A_P7, 1.5, "stac:voh"), (A_P8, 1.5, "stac:yah"), (A_P7, 3.0, "s:oom", _ch("oom")),
        (A_P8, 3.0, "s:ees", _ch("ees")), (None, 3.0, "r"),
    ], default_amp=0.126)
    choir_line("alto", bars(24), [
        (None, 1.5, "r"), (G_P6, 1.5, "stac:day"), (G_P7, 1.5, "stac:men"), (G_P8, 1.5, "stac:eh"),
        (G_P7, 1.0, "stac:sah"), (G_P8, 1.0, "stac:voh"), (G_P7, 1.0, "stac:oh"), (G_P6, 3.0, "s:ees", {"release_syl": "ees"}),
        (BB_P10, 1.5, "stac:kay"), (BB_P11, 1.5, "stac:oh"), (BB_P12, 3.0, "s:ree", {"release_syl": "ee"}),
        (None, 1.5, "r"), (D_P8, 1.5, "stac:kay"), (D_P10, 1.5, "stac:oh"), (None, 1.5, "r"),
    ], default_amp=0.125)
    s3_alto_undec = _phold(67.0, D_P11, 1.5, 2.5, 6.0, steps=12)
    s3_alto_c6 = glide_curve(BB_P12, C_P6, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("alto", bars(28), [
        (D_P9, 1.5, "stac:tse"), (D_P10, 1.5, "stac:ah"), (D_P9, 3.0, "s:sah", _bl("ees")),
        (D_P10, 1.0, "stac:eh"), (D_P9, 1.0, "stac:lah"), (D_P10, 1.0, "stac:ees"), (D_P8, 3.0, "s:oh", _bl("en")),
        (D_P10, 1.5, "stac:kay"), (D_P11, 1.5, "stac:oh"), (D_P10, 3.0, "s:ree", _bl("ees")),
        (s3_alto_undec, 6.0, [(0.0, "oo"), (2.5, "ah")], _bl(vibrato=[(0.0, 0.0), (4.3, 0.0), (6.0, 0.10)], release=0.42)),
        (G_P7, 1.5, "stac:crux"), (G_P8, 1.5, "stac:voh"), (G_P7, 3.0, "s:oom", _bl("oom")),
        (D_P10, 1.5, "stac:ah"), (D_P11, 1.5, "stac:men"), (D_P10, 2.8, "s:ees", _bl("ees")),
        (None, 3.0, "r"), (BB_P10, 1.5, "stac:tee", _so(amp=0.164)), (None, 1.5, "r"),
        (BB_P11, 1.5, "stac:oh", _so(amp=0.164)), (None, 4.5, "r"),
        (None, 3.0, "r"), (BB_P10, 1.5, "stac:toom", _so(amp=0.164)), (BB_P12, 1.5, "stac:moos", _so(amp=0.164)),
        (BB_P11, 1.5, "stac:eh", _so(amp=0.164)), (None, 4.5, "r"),
        (s3_alto_c6, 11.8, VOW_S3, OPT_S3),
        (C_P6, 1.5, "stac:eh"), (C_P7, 1.5, "stac:sah"), (C_P6, 3.0, "s:ees", _bl("ees")),
        (C_P6, 6.0, "w:benedicte", _bl("ees")),
        (None, 1.5, "r"), (C_P6, 1.5, "stac:kay"), (C_P7, 1.5, "stac:eh"), (C_P6, 1.5, "stac:oh"),
        (C_P7, 1.0, "stac:tse"), (C_P6, 1.0, "stac:ah"), (C_P7, 1.0, "stac:oh"), (C_P6, 3.0, "s:voh", _bl("oos")),
        (C_P6, 1.5, "stac:crux"), (C_P7, 1.5, "stac:doom"), (C_P6, 3.0, "s:ees", _bl("ees")),
        (C_P6, 1.0, "stac:eh"), (C_P7, 1.0, "stac:sah"), (C_P6, 1.0, "stac:ees"), (C_P7, 1.5, "stac:bog"), (C_P6, 1.5, "stac:sah"),
        (C_P6, 1.0, "stac:kay"), (C_P7, 1.0, "stac:eh"), (C_P6, 1.0, "stac:oh"), (C_P7, 1.0, "stac:voh"), (C_P6, 1.0, "stac:sah"), (C_P7, 1.0, "stac:yeh"),
        (C_P6, 1.5, "stac:eh"), (C_P7, 1.5, "stac:sah"), (C_P7, 2.4, "s:ees", _ch("ees", release=0.35)),
    ], default_amp=0.134)
    choir_line("alto", bars(60), [
        (None, 1.5, "r"), (G_P6, 1.5, "stac:day"), (G_P7, 1.5, "stac:men"), (G_P8, 1.5, "stac:eh"),
        (G_P7, 1.0, "stac:sah"), (G_P8, 1.0, "stac:voh"), (G_P7, 1.0, "stac:oh"), (G_P6, 3.0, "s:ees", _bl("ees")),
        (BB_P10, 1.5, "stac:kay"), (BB_P11, 1.5, "stac:oh"), (BB_P12, 3.0, "s:ree", _ch("ees")),
        (None, 1.5, "r"), (D_P8, 1.5, "stac:kay"), (D_P10, 1.0, "stac:oh"), (D_P11, 1.0, "stac:sah"), (D_P10, 0.8, "stac:ees"),
    ], default_amp=0.138)
    choir_line("alto", bars(64), [
        (None, 1.5, "r"), (C_P6, 3.0, "s:crux", _bl("oox")), (C_P7, 3.0, "s:doom", _bl("oom")),
        (C_P6, 1.5, "stac:kay"), (C_P7, 3.0, "s:ees", _bl("ees")),
        (EB_P10, 1.5, "stac:voh"), (EB_P11, 1.5, "stac:sah"), (EB_P10, 3.0, "s:oh", _bl("oos")),
        (EB_P10, 1.0, "stac:eh"), (EB_P11, 1.0, "stac:sah"), (EB_P10, 1.0, "stac:ees"), (EB_P11, 1.5, "stac:crux"), (EB_P10, 1.5, "stac:doom"),
        (G_P8, 1.5, "stac:voh"), (G_P9, 1.5, "stac:oh"), (G_P10, 3.0, "s:ees", _bl("ees")),
        (A_P8, 1.0, "stac:yah"), (A_P9, 1.0, "stac:yoo"), (A_P8, 1.0, "stac:kay"), (A_P9, 2.7, "s:oom", _ch("oom", amp=0.110)),
    ], default_amp=0.134)
    choir_line("alto", bars(70), [
        (None, 2.0, "r"), (D_P10, 1.5, "stac:ah"), (D_P8, 1.0, "stac:men"), (D_P11, 1.5, "s:voh", _bl("oos")),
        (D_P9, 0.75, "stac:eh"), (D_P10, 0.75, "stac:sah"), (None, 1.5, "r"), (G_P7, 1.5, "stac:day"), (G_P8, 1.5, "s:men", _bl("en")),
        (EB_P8, 1.0, "stac:kay"), (EB_P10, 1.5, "s:oh", _ch("en")), (A_P7, 1.0, "stac:eh"), (A_P8, 0.8, "stac:sah"), (A_P9, 1.5, "s:ees", _ch("ees")),
    ], default_amp=0.138)
    s5_wedge = glide_curve(66.0, D_P10, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("alto", bars(73), [
        (s5_wedge, 11.8, VOW_WEDGE, OPT_WEDGE), (None, 0.2, "r"),
        (D_P10, 6.0, "w:gloria", OPT_GLORIA),
        (BB_P10, 1.0, "stac:kay"), (BB_P11, 1.0, "stac:eh"), (BB_P12, 1.0, "stac:oh"), (D_P10, 3.0, "s:ees", _bl("ees")),
        (D_P10, 4.5, "w:kyria", _bl(blend_ratio=0.32, amp=0.130, release=0.40)), (D_P9, 1.5, "stac:toos", _so(amp=0.116)),
        (None, 1.5, "r"), (D_P9, 1.5, "stac:tee", _so(amp=0.114)), (D_P10, 1.5, "stac:oh", _so(amp=0.112)), (D_P8, 1.3, "s:toos", _so("ees", amp=0.112)),
    ], default_amp=0.138)
    choir_line("alto", bars(79), [
        (None, 3.0, "r"), (BB_P10, 1.0, "stac:lah", _so(amp=0.095, vel="p")), (None, 2.0, "r"),
        (None, 1.5, "r"), (D_P8, 7.5, [(0.0, "oh"), (1.9, "oo"), (4.1, "mm")], _hum(0.076)),
    ], default_amp=0.104)


@choir_diction
def thread_choir_soprano_2() -> None:
    s1_phryg = glide_curve(EB_P12, D_P12, hold_beats=1.5, glide_beats=2.0, total_beats=5.8, steps=12)
    choir_line("soprano_2", bars(5), [
        (D_P10, 1.5, "stac:sah"), (D_P12, 1.5, "stac:oh"), (D_P10, 3.0, "s:yeh", _so(release=0.36)),
        (None, 1.5, "r"), (D_P10, 1.5, "stac:eh"), (D_P12, 1.5, "stac:sah"), (D_P10, 1.5, "stac:ee"),
        (D_P12, 1.0, "stac:sah"), (D_P10, 1.0, "stac:eh"), (D_P12, 1.0, "stac:oh"), (D_P14, 3.0, "s:ree", _bl("ees")),
    ], default_amp=0.122, quantize=0.72, default_ensemble="solo")
    choir_line("soprano_2", bars(8), [
        (EB_P10, 1.5, "stac:crux"), (EB_P11, 1.5, "stac:sah"), (EB_P12, 1.5, "stac:voh"), (EB_P10, 1.5, "stac:doom"),
        (EB_P12, 1.0, "stac:tse"), (EB_P11, 1.0, "stac:ah"), (EB_P12, 1.0, "stac:oh"), (EB_P10, 3.0, "s:ees", _bl("ees")),
        (EB_P11, 1.5, "stac:kay"), (EB_P12, 1.5, "stac:oh"), (EB_P11, 3.0, "s:ree", OPT_LEG), (s1_phryg, 5.8, VOW_PHRYG, OPT_PHRYG),
    ], default_amp=0.122)
    choir_line("soprano_2", bars(12), [
        (None, 1.5, "r"), (D_P10, 1.5, "stac:eh"), (D_P12, 1.0, "stac:lah"), (D_P14, 1.0, "stac:ee"), (D_P12, 1.0, "stac:sah"),
        (D_P10, 1.5, "stac:kay"), (D_P12, 1.5, "stac:oh"), (D_P10, 3.0, "s:ree", _bl(release=0.38)),
        (G_P8, 1.5, "stac:kay"), (G_P9, 1.5, "stac:ree"), (G_P10, 1.0, "stac:eh"), (G_P9, 1.0, "stac:sah"), (G_P8, 1.0, "stac:oh"),
        (G_P10, 3.0, "s:voh", OPT_LEG), (G_P9, 2.8, "oh->oo", _bl("oos", connect=True, legato=0.96)),
        (A_P8, 2.0, "stac:day"), (A_P9, 2.0, "stac:men"), (A_P10, 2.0, "stac:eh"),
        (A_P9, 2.0, "stac:kay"), (A_P8, 2.0, "stac:oh"), (A_P9, 2.0, "stac:ree"),
        (A_P9, 1.5, "stac:syo"), (A_P10, 1.5, "stac:sah"), (A_P9, 3.0, "s:oos", _ch("oos")),
        (A_P10, 3.0, "s:ees", _ch("ees")), (None, 3.0, "r"),
    ], default_amp=0.125)
    choir_line("soprano_2", bars(24), [
        (None, 1.5, "r"), (G_P8, 1.5, "stac:kay"), (G_P9, 1.5, "stac:ree"), (G_P10, 1.5, "stac:eh"),
        (G_P9, 1.0, "stac:voh"), (G_P10, 1.0, "stac:oh"), (G_P9, 1.0, "stac:ees"), (G_P8, 3.0, "s:oh", {"release_syl": "oos"}),
        (BB_P12, 1.5, "stac:day"), (BB_P14, 1.5, "stac:men"), (BB_P12, 3.0, "s:eh", {"release_syl": "eh"}),
        (None, 1.5, "r"), (D_P10, 1.5, "stac:eh"), (D_P12, 1.5, "stac:lah"), (None, 1.5, "r"),
    ], default_amp=0.124)
    s3_sop2_c7 = glide_curve(BB_P15, C_P7, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("soprano_2", bars(28), [
        (D_P12, 1.5, "stac:ah"), (D_P13, 1.5, "stac:men"), (D_P12, 3.0, "s:eh", _bl("ees")),
        (D_P12, 1.0, "stac:kay"), (D_P10, 1.0, "stac:eh"), (D_P12, 1.0, "stac:oh"), (D_P10, 3.0, "s:ree", _bl(release=0.38)),
        (D_P12, 1.5, "stac:tse"), (D_P14, 1.5, "stac:ah"), (D_P12, 3.0, "s:oh", _bl("oos")),
        (D_P12, 6.0, "w:adoramus", _bl("oos")),
        (G_P9, 1.5, "stac:day"), (G_P10, 1.5, "stac:men"), (G_P9, 3.0, "s:eh", _bl("en")),
        (D_P12, 1.5, "stac:eh"), (D_P13, 1.5, "stac:sah"), (D_P12, 2.8, "s:ees", _bl("ees")),
        (None, 3.0, "r"), (BB_P12, 1.5, "stac:sah", _so(amp=0.162)), (None, 1.5, "r"),
        (BB_P14, 1.5, "stac:oh", _so(amp=0.162)), (None, 4.5, "r"),
        (None, 3.0, "r"), (BB_P14, 1.5, "stac:la", _so(amp=0.162)), (BB_P15, 1.5, "stac:yeh", _so(amp=0.162)),
        (BB_P14, 1.5, "stac:eh", _so(amp=0.162)), (None, 4.5, "r"),
        (s3_sop2_c7, 11.8, VOW_S3, OPT_S3),
        (C_P7, 1.5, "stac:kay"), (C_P8, 1.5, "stac:oh"), (C_P7, 3.0, "s:ree", _bl("ees")),
        (C_P7, 6.0, "w:raduisya", _bl(release=0.42)),
        (None, 1.5, "r"), (C_P7, 1.5, "stac:eh"), (C_P8, 1.5, "stac:sah"), (C_P7, 1.5, "stac:ees"),
        (C_P8, 1.0, "stac:kay"), (C_P7, 1.0, "stac:eh"), (C_P8, 1.0, "stac:oh"), (C_P7, 3.0, "s:voh", _bl("oos")),
        (C_P8, 1.5, "stac:crux"), (C_P9, 1.5, "stac:sah"), (C_P8, 3.0, "s:ees", _bl("ees")),
        (C_P8, 1.0, "stac:eh"), (C_P9, 1.0, "stac:sah"), (C_P8, 1.0, "stac:ees"), (C_P9, 1.5, "stac:kay"), (C_P8, 1.5, "stac:oh"),
        (C_P8, 1.0, "stac:kay"), (C_P9, 1.0, "stac:eh"), (C_P8, 1.0, "stac:oh"), (C_P9, 1.0, "stac:voh"), (C_P8, 1.0, "stac:sah"), (C_P9, 1.0, "stac:yeh"),
        (C_P8, 1.5, "stac:kay"), (C_P9, 1.5, "stac:oh"), (C_P9, 2.4, "s:en", _ch("en", release=0.35)),
    ], default_amp=0.134)
    choir_line("soprano_2", bars(60), [
        (None, 1.5, "r"), (G_P8, 1.5, "stac:kay"), (G_P9, 1.5, "stac:ree"), (G_P10, 1.5, "stac:eh"),
        (G_P9, 1.0, "stac:voh"), (G_P10, 1.0, "stac:oh"), (G_P9, 1.0, "stac:ees"), (G_P8, 3.0, "s:oh", _bl("oos")),
        (BB_P12, 1.5, "stac:day"), (BB_P14, 1.5, "stac:men"), (BB_P12, 3.0, "s:eh", _ch("en")),
        (None, 1.5, "r"), (D_P10, 1.5, "stac:eh"), (D_P12, 1.0, "stac:lah"), (D_P14, 1.0, "stac:sah"), (D_P12, 0.8, "stac:ees"),
    ], default_amp=0.136)
    _ol_trill = Path(SAMPLES_ROOT) / "Olympus Symphonic Choir - Samples" / "Samples" / "trills"
    s4_sop2_abyss = glide_curve(C_P8, C_P9, hold_beats=1.5, glide_beats=2.5, total_beats=6.0, steps=14)
    choir_line("soprano_2", bars(64), [
        (None, 3.0, "r"), (C_P8, 3.0, "s:voh", _bl(legato=0.97, amp=0.152)),
        (s4_sop2_abyss, 6.0, [(0.0, "oh"), (2.3, "eh"), (4.2, "ah")], _bl("oos", tie=True, connect=True, legato=0.97, amp=0.168, vibrato=[(0.0, 0.0), (4.3, 0.0), (6.0, 0.11)])),
        (EB_P11, 3.0, "s:voh", _bl("oos")), (EB_P12, 1.5, "stac:eh"), (EB_P14, 1.5, "stac:sah"),
        (EB_P12, 1.0, "stac:kay"), (EB_P14, 1.0, "stac:eh"), (EB_P12, 1.0, "stac:oh"), (EB_P14, 1.5, "stac:crux"), (EB_P12, 1.5, "stac:ees"),
    ], default_amp=0.134)
    play_vocal_trill(str(_ol_trill / "whole-tone/a/vc_trill_wt_ah_11_a.wav"), note=74.10, pitch=-0.90, interval_st=2.0, vowel="a", amp=0.175, pan=+0.36, attack=0.50, sustain=4.1, release=0.85, send=0.30, loop=False, normalize=False)
    choir_line("soprano_2", bars(68), [
        (G_P9, 2.0, "stac:kay"), (G_P10, 2.0, "stac:oh"), (G_P11, 2.0, "s:ees", _bl("ees")),
        (A_P10, 1.0, "stac:yah"), (A_P11, 1.0, "stac:yoo"), (A_P10, 1.0, "stac:syo"), (A_P11, 2.7, "s:oos", _ch("oos", amp=0.110)),
    ], default_amp=0.134)
    choir_line("soprano_2", bars(70), [
        (None, 1.0, "r"), (D_P14, 1.5, "stac:kay"), (D_P10, 1.5, "stac:oh"), (D_P12, 2.0, "s:ree", _bl(release=0.35)),
        (D_P12, 0.75, "stac:eh"), (D_P14, 0.75, "stac:sah"), (None, 1.5, "r"), (G_P9, 1.5, "stac:kay"), (G_P10, 1.5, "s:ree", _bl("ees")),
        (EB_P10, 1.0, "stac:kay"), (EB_P11, 1.5, "s:oh", _ch("en")), (A_P9, 1.0, "stac:eh"), (A_P10, 0.8, "stac:sah"), (A_P11, 1.5, "s:oos", _ch("oos")),
    ], default_amp=0.138)
    s5_wedge = glide_curve(72.0, D_P14, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("soprano_2", bars(73), [
        (s5_wedge, 11.8, VOW_WEDGE, OPT_WEDGE), (None, 0.2, "r"),
        (D_P12, 6.0, "w:gloria", OPT_GLORIA),
        (BB_P14, 1.0, "stac:kay"), (BB_P15, 1.0, "stac:eh"), (BB_P16, 1.0, "stac:oh"), (D_P14, 3.0, "s:ree", _bl(release=0.38)),
        (D_P12, 4.5, "w:devo", _bl(blend_ratio=0.32, amp=0.130, release=0.40)), (D_P14, 1.5, "stac:oh", _so(amp=0.116)),
        (None, 1.5, "r"), (D_P12, 1.5, "stac:sah", _so(amp=0.112)), (D_P14, 1.5, "stac:oh", _so(amp=0.110)), (D_P12, 1.3, "s:ee", _so("ees", amp=0.110)),
    ], default_amp=0.138)
    choir_line("soprano_2", bars(79), [
        (None, 4.0, "r"), (BB_P12, 1.0, "stac:yeh", _so(amp=0.094, vel="p")), (None, 1.0, "r"),
        (None, 2.0, "r"), (D_P12, 7.0, [(0.0, "oh"), (1.8, "oo"), (3.8, "mm")], _hum(0.074)),
    ], default_amp=0.104)


@choir_diction
def thread_choir_soprano_1() -> None:
    s1_phryg = glide_curve(EB_P14, D_P14, hold_beats=1.5, glide_beats=2.0, total_beats=5.8, steps=12)
    choir_line("soprano_1", bars(5), [
        (None, 1.5, "r"), (D_P12, 1.5, "stac:eh"), (D_P14, 1.5, "stac:ah"), (D_P12, 1.5, "stac:soos"),
        (D_P14, 1.5, "stac:ah"), (D_P12, 1.5, "stac:oh"), (D_P14, 3.0, "s:ee", _so("ees")),
        (D_P14, 1.0, "stac:ah"), (D_P12, 1.0, "stac:oh"), (D_P14, 1.0, "stac:eh"), (D_P16, 3.0, "s:ees", _bl("ees")),
    ], default_amp=0.124, quantize=0.72, default_ensemble="solo")
    choir_line("soprano_1", bars(8), [
        (EB_P11, 1.5, "stac:bog"), (EB_P12, 1.5, "stac:sah"), (EB_P14, 1.5, "stac:crux"), (EB_P12, 1.5, "stac:voh"),
        (EB_P14, 1.0, "stac:eh"), (EB_P12, 1.0, "stac:sah"), (EB_P14, 1.0, "stac:ees"), (EB_P12, 3.0, "s:voh", _bl("oos")),
        (EB_P12, 1.5, "stac:tse"), (EB_P14, 1.5, "stac:ah"), (EB_P12, 3.0, "s:oh", OPT_LEG), (s1_phryg, 5.8, [(0.0, "oo"), (2.1, "oh"), (3.8, "ah")], OPT_PHRYG),
    ], default_amp=0.124)
    choir_line("soprano_1", bars(12), [
        (D_P12, 1.5, "stac:ah"), (D_P14, 1.5, "stac:men"), (D_P16, 1.0, "stac:eh"), (D_P14, 1.0, "stac:ees"), (D_P12, 1.0, "stac:oh"),
        (D_P14, 1.5, "stac:kay"), (D_P16, 1.5, "stac:eh"), (D_P14, 3.0, "s:oh", _bl("en")),
        (G_P9, 1.5, "stac:eh"), (G_P10, 1.5, "stac:sah"), (G_P12, 1.0, "stac:ees"), (G_P10, 1.0, "stac:voh"), (G_P9, 1.0, "stac:oh"),
        (G_P12, 3.0, "s:voh", OPT_LEG), (G_P10, 2.8, "oh->oo", _bl("oos", connect=True, legato=0.96)),
        (A_P9, 2.0, "stac:kay"), (A_P10, 2.0, "stac:eh"), (A_P12, 2.0, "stac:oh"),
        (A_P10, 2.0, "stac:eh"), (A_P9, 2.0, "stac:sah"), (A_P10, 2.0, "stac:ees"),
        (A_P10, 1.5, "stac:yah"), (A_P12, 1.5, "stac:yoo"), (A_P10, 3.0, "s:ees", _ch("ees")),
        (A_P12, 3.0, "s:oos", _ch("oos")), (None, 3.0, "r"),
    ], default_amp=0.128)
    choir_line("soprano_1", bars(24), [
        (G_P9, 1.5, "stac:eh"), (G_P10, 1.5, "stac:sah"), (None, 1.5, "r"), (G_P12, 1.5, "stac:ees"),
        (G_P10, 1.0, "stac:kay"), (G_P12, 1.0, "stac:eh"), (G_P10, 1.0, "stac:oh"), (G_P9, 3.0, "s:en", {"release_syl": "en"}),
        (BB_P15, 1.5, "stac:day"), (BB_P16, 1.5, "stac:men"), (BB_P15, 3.0, "s:eh", {"release_syl": "eh"}),
        (D_P12, 1.5, "stac:ah"), (D_P14, 1.5, "stac:men"), (None, 3.0, "r"),
    ], default_amp=0.126)
    s3_sop1_c10 = glide_curve(C_P8, C_P10, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("soprano_1", bars(28), [
        (D_P14, 1.5, "stac:tse"), (D_P15, 1.5, "stac:ah"), (D_P14, 3.0, "s:oh", _bl("oos")),
        (D_P14, 1.0, "stac:ah"), (D_P12, 1.0, "stac:men"), (D_P14, 1.0, "stac:eh"), (D_P16, 3.0, "s:ees", _bl("ees")),
        (D_P14, 1.5, "stac:eh"), (D_P16, 1.5, "stac:sah"), (D_P14, 3.0, "s:ees", _bl("ees")),
        (D_P14, 6.0, "w:adoramus", _bl("oos")),
        (G_P10, 1.5, "stac:voh"), (G_P12, 1.5, "stac:oh"), (G_P10, 3.0, "s:ees", _bl("ees")),
        (D_P14, 1.5, "stac:tse"), (D_P15, 1.5, "stac:sah"), (D_P14, 2.8, "s:ees", _bl("ees")),
        (BB_P15, 1.5, "stac:ah", _so(amp=0.166)), (None, 4.5, "r"),
        (None, 3.0, "r"), (BB_P16, 1.5, "stac:oh", _so(amp=0.166)), (BB_P15, 1.5, "stac:ee", _so(amp=0.166)),
        (BB_P15, 1.5, "stac:ah", _so(amp=0.166)), (BB_P16, 1.5, "stac:eh", _so(amp=0.166)), (None, 3.0, "r"),
        (None, 3.0, "r"), (BB_P16, 1.5, "stac:soos", _so(amp=0.166)), (BB_P18, 1.5, "stac:ah", _so(amp=0.166)),
        (C_P8, 11.8, [(0.0, "oo"), (4.2, "oh"), (8.0, "eh")], _bl(straight_tone=True, vibrato=False)),
        (s3_sop1_c10, 11.8, [(0.0, "eh"), (3.2, "oh"), (6.2, "ah")], _bl(tie=True, connect=True, legato=0.98, vibrato=[(0.0, 0.0), (5.8, 0.0), (11.8, 0.11)], release=0.45)),
        (C_P9, 1.5, "stac:eh"), (C_P10, 1.5, "stac:sah"), (C_P9, 1.5, "stac:ees"), (None, 1.5, "r"),
        (C_P9, 1.0, "stac:tse"), (C_P10, 1.0, "stac:ah"), (C_P9, 1.0, "stac:sah"), (C_P10, 3.0, "s:voh", _bl("oos")),
        (C_P9, 1.5, "stac:kay"), (C_P10, 1.5, "stac:oh"), (C_P9, 3.0, "s:rees", _bl("ees")),
        (C_P9, 1.0, "stac:kay"), (C_P10, 1.0, "stac:eh"), (C_P9, 1.0, "stac:oh"), (C_P10, 1.5, "stac:crux"), (C_P9, 1.5, "stac:doom"),
        (C_P9, 1.0, "stac:eh"), (C_P10, 1.0, "stac:sah"), (C_P9, 1.0, "stac:ees"), (C_P10, 1.0, "stac:kay"), (C_P9, 1.0, "stac:oh"), (C_P10, 1.0, "stac:yah"),
        (C_P9, 1.5, "stac:voh"), (C_P10, 1.5, "stac:oh"), (C_P10, 2.4, "s:ees", _ch("ees", release=0.35)),
    ], default_amp=0.136)
    choir_line("soprano_1", bars(60), [
        (G_P9, 1.5, "stac:eh"), (G_P10, 1.5, "stac:sah"), (None, 1.5, "r"), (G_P12, 1.5, "stac:ees"),
        (G_P10, 1.0, "stac:kay"), (G_P12, 1.0, "stac:eh"), (G_P10, 1.0, "stac:oh"), (G_P9, 3.0, "s:en", _bl("en")),
        (BB_P15, 1.5, "stac:day"), (BB_P16, 1.5, "stac:men"), (BB_P15, 3.0, "s:eh", _ch("en")),
        (D_P12, 1.5, "stac:ah"), (D_P14, 1.5, "stac:men"), (D_P16, 1.0, "stac:tse"), (D_P14, 1.0, "stac:sah"), (D_P14, 0.8, "stac:ees"),
    ], default_amp=0.138)
    _ol_trill = Path(SAMPLES_ROOT) / "Olympus Symphonic Choir - Samples" / "Samples" / "trills"
    s4_sop1_abyss = glide_curve(C_P10, C_P11, hold_beats=1.5, glide_beats=2.5, total_beats=6.0, steps=14)
    choir_line("soprano_1", bars(64), [
        (None, 3.0, "r"), (C_P10, 3.0, "s:voh", _bl(legato=0.97, amp=0.156)),
        (s4_sop1_abyss, 6.0, [(0.0, "oh"), (2.3, "eh"), (4.2, "ah")], _bl("oos", tie=True, connect=True, legato=0.97, amp=0.174, vibrato=[(0.0, 0.0), (4.3, 0.0), (6.0, 0.11)])),
        (EB_P14, 3.0, "s:voh", _bl("oos")), (EB_P16, 1.5, "stac:eh"), (EB_P15, 1.5, "stac:sah"),
    ], default_amp=0.136)
    play_vocal_trill(str(_ol_trill / "whole-tone/a/vc_trill_wt_ah_10_a.wav"), note=72.81, pitch=-0.19, interval_st=2.0, vowel="a", amp=0.205, pan=-0.34, attack=0.55, sustain=4.1, release=0.85, send=0.30, loop=False, normalize=False)
    choir_line("soprano_1", bars(67), [
        (EB_P14, 1.0, "stac:kay"), (EB_P16, 1.0, "stac:eh"), (EB_P14, 1.0, "stac:oh"), (EB_P16, 1.5, "stac:crux"), (EB_P14, 1.5, "stac:ees"),
        (G_P11, 2.0, "stac:kay"), (G_P12, 2.0, "stac:oh"), (G_P14, 2.0, "s:ees", _bl("ees")),
    ], default_amp=0.136)
    play_vocal_trill(str(_ol_trill / "half-tone/ah/A/vc_trill_ht_ah_13_A.wav"), note=78.75, pitch=-0.25, interval_st=1.0, vowel="a", amp=0.185, pan=-0.32, attack=0.50, sustain=3.9, release=0.85, send=0.30, loop=False, normalize=False)
    choir_line("soprano_1", bars(69), [
        (A_P12, 1.0, "stac:yah"), (A_P14, 1.0, "stac:yoo"), (A_P12, 1.0, "stac:voh"), (A_P14, 2.7, "s:ees", _ch("ees", amp=0.110)),
    ], default_amp=0.136)
    choir_line("soprano_1", bars(70), [
        (D_P16, 1.5, "stac:ah"), (D_P12, 1.5, "stac:men"), (D_P14, 1.5, "stac:eh"), (D_P16, 1.5, "s:ees", _bl("ees")),
        (D_P14, 0.75, "stac:eh"), (D_P16, 0.75, "stac:sah"), (None, 1.5, "r"), (G_P12, 1.5, "stac:voh"), (G_P14, 1.5, "s:oos", _bl("oos")),
        (EB_P12, 1.0, "stac:tse"), (EB_P14, 1.5, "s:sah", _ch("oos")), (A_P11, 1.0, "stac:kay"), (A_P12, 0.8, "stac:oh"), (A_P14, 1.5, "s:ees", _ch("ees")),
    ], default_amp=0.142)
    s5_wedge = glide_curve(D_P14, D_P16, hold_beats=2.0, glide_beats=3.5, total_beats=11.8, steps=14)
    choir_line("soprano_1", bars(73), [
        (s5_wedge, 11.8, VOW_WEDGE, OPT_WEDGE), (None, 0.2, "r"),
        (D_P16, 6.0, "w:gloria", OPT_GLORIA),
        (BB_P15, 1.0, "stac:kay"), (BB_P16, 1.0, "stac:eh"), (BB_P18, 1.0, "stac:oh"), (D_P18, 1.5, "stac:ees"), (D_P16, 1.5, "s:oh", _bl("en")),
        (D_P16, 4.5, "w:kyria", _bl(blend_ratio=0.32, amp=0.134, release=0.40)), (D_P18, 1.5, "stac:soos", _so(amp=0.118)),
        (None, 1.5, "r"), (D_P14, 1.5, "stac:ah", _so(amp=0.114)), (D_P16, 1.5, "stac:oh", _so(amp=0.112)), (D_P16, 1.3, "s:soos", _so("ees", amp=0.112)),
    ], default_amp=0.142)
    choir_line("soprano_1", bars(79), [
        (None, 5.0, "r"), (BB_P15, 1.0, "stac:ah", _so(amp=0.094, vel="p")),
        (None, 2.5, "r"), (D_P16, 6.5, [(0.0, "oh"), (1.6, "oo"), (3.5, "mm")], _hum(0.074)),
    ], default_amp=0.104)


# ============================================================================
# 5. TRACK EXECUTION & SUBTERRANEAN ACOUSTICS
# ============================================================================

with run_track(WAV_PATH, midi=None, gain_db=1.95, length=TOTAL_BEATS, tail="cut", play_after=False):
    use_random_seed(202)
    use_time_signature(6, 4)
    use_vocal_ensemble("choir")
    use_dynamics([
        (0.0, 0.76), (24.0, 0.80), (48.0, 0.85), (72.0, 0.88), (108.0, 0.91),
        (120.0, 0.91), (144.0, 0.88), (162.0, 0.91), (168.0, 0.96), (198.0, 0.98),
        (210.0, 0.88), (234.0, 0.90), (246.0, 0.97), (282.0, 0.99), (288.0, 0.90),
        (312.0, 0.93), (348.0, 0.92), (378.0, 0.95), (384.0, 0.96), (414.0, 0.97),
        (420.0, 0.93), (432.0, 0.92), (438.0, 0.94), (456.0, 0.94), (462.0, 0.88),
        (474.0, 0.82), (486.0, 0.78), (TOTAL_BEATS + bars(2), 0.70),
    ], curve="cosine")

    with tempo_map([
        (0.0, 106.0), (48.0, 108.0), (84.0, 110.0), (120.0, 110.0), (168.0, 112.0),
        (204.0, 113.0), (240.0, 115.0), (288.0, 115.0), (312.0, 116.0), (360.0, 117.0),
        (384.0, 118.0), (420.0, 114.0), (438.0, 110.0), (462.0, 106.0), (480.0, 102.0),
        (486.0, 96.0), (TOTAL_BEATS + bars(2), 92.0),
    ], curve="cosine"):
        with fx("compressor", threshold_db=-3.2, attack=0.002, release=0.08, limit=True, true_peak=True), bus(
            "catacomb",
            send=0.24,
            amp=[(0.0, 1.0), (bars(82) + 1.5, 1.0), (bars(82) + 5.8, 0.0)],
            fx=[
                fx("hpf", cutoff="180hz", slope=24),
                fx("eq", low_shelf=-2.0, low_freq=220.0, mid_gain=0.6, mid_freq=1250.0, high_shelf=2.2, high_freq=5200.0),
                fx("reverb", room=0.72, damp=0.26, mix=1.0),
                fx("level", amp=0.74),
            ],
        ):
            for th_name, th_fn in [
                ("piano_1", thread_piano_1), ("piano_2", thread_piano_2), ("mallets", thread_mallets),
                ("drums_ritual", thread_drums_ritual), ("timpani_metals", thread_timpani_metals),
                ("bells_bowls_sub", thread_bells_bowls_sub), ("choir_basso", thread_choir_basso),
                ("choir_bass_1", thread_choir_bass_1), ("choir_tenor", thread_choir_tenor),
                ("choir_alto", thread_choir_alto), ("choir_soprano_2", thread_choir_soprano_2),
                ("choir_soprano_1", thread_choir_soprano_1),
            ]:
                in_thread(th_fn, name=th_name)

            for sec_name, sec_bars in [
                ("initiatio_pulsus", 20), ("machina_kykeon", 8), ("ekstasis_threshold", 20),
                ("the_blinding_abyss", 22), ("epopteia_finale", 13),
            ]:
                with section(sec_name, bars=sec_bars):
                    sleep(bars(sec_bars))
