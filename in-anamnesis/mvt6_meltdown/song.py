"""IN ANAMNESIS — Movement VI: Meltdown (126 bars, 504 beats in 4/4, ~04:07).
Five-cycle process contrasting 12-TET mechanical drive with colliding multi-fundamental harmonic spectra."""

from __future__ import annotations

from contextlib import contextmanager
from functools import partial
import math
import os
import sys

_d = os.path.dirname(os.path.abspath(__file__))
while _d != os.path.dirname(_d) and not os.path.isfile(os.path.join(_d, "palette.py")):
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)
from palette import *  # noqa: E402,F401,F403
from palette import (  # noqa: E402
    _apply_active_transpose,
    _beats_to_seconds_span,
    _fold_note_to_range,
    _get_file_rms_peak,
    _get_sample_rms_peak,
    _parse_pitch_spec,
    _pin_note_to_region,
    _scale_amp_spec,
)
from monochord.core.samples import get_sample  # noqa: E402

WAV_PATH, _ = movement_output_paths(__file__)
TOTAL_BEATS = 504.0  # 126 bars in 4/4
# Sound in C# (-1.0 st) through Rift II, stepping up to Eb (+1.0 st) at Bar 64 (Beat 252.0)
set_transposition_schedule([(0.0, -1.0), (252.0, +1.0)])

# --- Parallel Harmonic Series Tables ---
D_P2, D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9, D_P10, D_P11, D_P12, D_P13, D_P14, D_P15, D_P16 = partial_midis(
    F_D, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16
)
EB_P4, EB_P6, EB_P7, EB_P8, EB_P9, EB_P10, EB_P11, EB_P12, EB_P13, EB_P14 = partial_midis(
    F_EB, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14
)
FS_P2, FS_P4, FS_P5, FS_P7, FS_P8, FS_P10, FS_P11, FS_P12, FS_P13 = partial_midis(F_FS, 2, 4, 5, 7, 8, 10, 11, 12, 13)
C_P3, C_P4, C_P5, C_P7, C_P9, C_P11 = partial_midis(F_C, 3, 4, 5, 7, 9, 11)
BB_P4, BB_P6, BB_P8, BB_P12, BB_P13 = partial_midis(F_BB, 4, 6, 8, 12, 13)
A_P2, A_P3, A_P4, A_P5, A_P7, A_P8, A_P11 = partial_midis(F_A, 2, 3, 4, 5, 7, 8, 11)

_SERIES_ODD_PARTIALS = (1, 3, 5, 7, 9, 11, 13, 15)
_PRIME_SPECTRAL_PARTIALS = (7, 11, 13)
_LATTICE_OFFSET_CACHE: dict[tuple[float, ...], tuple[float, ...]] = {}


# --- Multi-Fundamental Temperament & Compositional Helpers ---
def _eval_blend(blend: float | tuple[float, float], frac: float) -> float:
    if isinstance(blend, (tuple, list)):
        b0, b1 = float(blend[0]), float(blend[1])
        return b0 + (b1 - b0) * max(0.0, min(1.0, float(frac)))
    return float(blend)


def _owner_pc_of_partial(f0_hz: float, odd_n: int) -> int:
    root_m = partial_midi(1, f0_hz)
    root_pc, root_shift = int(round(root_m)) % 12, root_m - round(root_m)
    if odd_n == 11:
        return (root_pc + (6 if root_shift > 0.08 else 5)) % 12
    if odd_n == 13:
        return (root_pc + (9 if root_shift > 0.13 else 8)) % 12
    return int(round(partial_midi(odd_n, f0_hz))) % 12


def _lattice_semitone_offsets(funs_key: tuple[float, ...]) -> tuple[float, ...]:
    """Cached 12-pc semitone offsets across one or more fundamentals."""
    cached = _LATTICE_OFFSET_CACHE.get(funs_key)
    if cached is not None:
        return cached
    if len(funs_key) == 1:
        f0 = funs_key[0]
        offsets: list[float] = []
        for pc in range(12):
            p, delta = 60.0 + pc, None
            for odd_n in _SERIES_ODD_PARTIALS:
                if _owner_pc_of_partial(f0, odd_n) == pc:
                    base = partial_midi(odd_n, f0)
                    delta = base + round((p - base) / 12.0) * 12.0 - p
                    break
            if delta is None:
                best_err, best_d = 999.0, 0.0
                for odd_n in _SERIES_ODD_PARTIALS:
                    base = partial_midi(odd_n, f0)
                    cand = base + round((p - base) / 12.0) * 12.0
                    err = abs(cand - p)
                    if err < best_err:
                        best_err, best_d = err, cand - p
                delta = best_d if best_err <= 1.25 else 0.0
            offsets.append(delta)
        res = tuple(offsets)
        _LATTICE_OFFSET_CACHE[funs_key] = res
        return res

    assigned: dict[int, float] = {}
    claimed_pcs: list[float] = []
    for pc in range(12):
        p, cands = 60.0 + pc, []
        for idx, f0 in enumerate(funs_key):
            for odd_n in _SERIES_ODD_PARTIALS:
                if _owner_pc_of_partial(f0, odd_n) == pc:
                    base = partial_midi(odd_n, f0)
                    cand = base + round((p - base) / 12.0) * 12.0
                    tier = 0 if (idx == 0 and odd_n in (1, 3)) else (1 if odd_n == 1 else (2 if odd_n in _PRIME_SPECTRAL_PARTIALS else 3))
                    cands.append((tier, idx, abs(cand - p), cand - p))
        if cands:
            cands.sort(key=lambda x: (x[0], x[1], x[2]))
            assigned[pc] = cands[0][3]
            claimed_pcs.append((pc + assigned[pc]) % 12.0)

    for pc in range(12):
        if pc in assigned:
            continue
        p, free_cands = 60.0 + pc, []
        for idx, f0 in enumerate(funs_key):
            for odd_n in _SERIES_ODD_PARTIALS:
                base = partial_midi(odd_n, f0)
                cand = base + round((p - base) / 12.0) * 12.0
                err = abs(cand - p)
                if err <= 0.65:
                    cand_pc = cand % 12.0
                    if all(min(abs(cand_pc - u), 12.0 - abs(cand_pc - u)) >= 0.16 for u in claimed_pcs):
                        free_cands.append((2 if odd_n in _PRIME_SPECTRAL_PARTIALS else 3, idx, err, cand - p))
        if free_cands:
            free_cands.sort(key=lambda x: (x[0], x[1], x[2]))
            assigned[pc] = free_cands[0][3]
            claimed_pcs.append((pc + assigned[pc]) % 12.0)
        else:
            assigned[pc] = 0.0
            claimed_pcs.append(float(pc))

    res = tuple(assigned[pc] for pc in range(12))
    _LATTICE_OFFSET_CACHE[funs_key] = res
    return res


def tune_pitch(note_or_midi, fundamentals=None, blend: float = 0.0) -> float | None:
    if note_or_midi is None:
        return None
    p, b = m(note_or_midi), float(blend)
    if b <= 1e-6 or not fundamentals or abs(p - round(p)) > 1e-3:
        return p
    offsets = _lattice_semitone_offsets(tuple(round(float(f0), 6) for f0 in fundamentals))
    return p + b * offsets[int(round(p)) % 12]


def tune_item(item, fundamentals=None, blend: float = 0.0):
    if item is None:
        return None
    return [tune_pitch(x, fundamentals, blend) for x in item] if isinstance(item, (list, tuple)) else tune_pitch(item, fundamentals, blend)


def m(note_or_midi) -> float:
    return float(note_to_midi(note_or_midi)) if isinstance(note_or_midi, str) else float(note_or_midi)


def shift(item, semis: int):
    if item is None:
        return None
    return [m(x) + semis for x in item] if isinstance(item, (list, tuple)) else m(item) + semis


def ns(s: str) -> list[str]:
    return s.split()


def chs(s: str) -> list[list[str]]:
    return [g.split() for g in s.split("|")]


def _window_pedal(elapsed: float, pedal: float, pedal_window: float) -> float:
    return max(0.35, pedal_window - (elapsed % pedal_window) + 0.25) if pedal_window > 0.0 else float(pedal)


def _eval_dyn(amp_spec, frac: float, curve: str = "linear") -> float:
    u = max(0.0, min(1.0, float(frac)))
    if isinstance(amp_spec, (list, tuple)):
        if len(amp_spec) == 2 and not isinstance(amp_spec[0], (list, tuple)):
            a0, a1 = float(amp_spec[0]), float(amp_spec[1])
            s = (u ** 1.65) if curve == "exp" else (math.sin(math.pi * u) if curve == "arch" else u)
            return a0 + (a1 - a0) * s
        pts = [(float(t), float(v)) for t, v in amp_spec]
        if u <= pts[0][0]:
            return pts[0][1]
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if u <= t1:
                w = (u - t0) / (t1 - t0) if t1 > t0 else 1.0
                return v0 + (v1 - v0) * (0.5 - 0.5 * math.cos(math.pi * w))
        return pts[-1][1]
    return float(amp_spec)


def _rubato_durs(durs: list[float], rubato: float = 0.0, shape: str = "arch") -> list[float]:
    if abs(float(rubato)) <= 1e-6 or len(durs) <= 1:
        return [float(d) for d in durs]
    n, r, weights = len(durs), float(rubato), []
    for i in range(n):
        u = i / max(1, n - 1)
        if shape == "allargando":
            w = 1.0 - 0.55 * r * (1.0 - u) + 1.65 * r * (u ** 2.2)
        elif shape == "surge":
            w = 1.0 - r * math.sin(math.pi * u) + 0.45 * r * (u ** 2)
        elif shape == "cantabile":
            w = 1.0 + r * math.cos(2.0 * math.pi * u)
        else:
            w = 1.0 - r * math.sin(math.pi * u) + 0.75 * r * (u ** 1.8)
        weights.append(max(0.72, w))
    total = sum(float(d) for d in durs)
    raw = [float(d) * w for d, w in zip(durs, weights)]
    scale = total / max(1e-9, sum(raw))
    return [x * scale for x in raw]


def p_line(
    events, piano_id: int = 1, amp=0.21, amp_curve: str = "linear", accent_contrast: float = 1.65,
    rubato: float = 0.0, rubato_shape: str = "arch", bass_voicing: float = 1.15, top_voicing: float = 1.36,
    secco: bool = True, pedal: float = 0.0, pedal_window: float = 0.0, pedal_bars=(), bar_pedal_window: float = 2.0,
    una_corda: bool = False, cantabile: bool = False, send: float = 0.11, fundamentals=None, blend=0.0,
) -> None:
    """Play a sequence of `(note_or_chord_or_None, dur, accent)` on Piano I or II."""
    n_ev = max(1, len(events) - 1)
    base_secco = False if (pedal_window > 0.0 or pedal > 0.0) else secco
    nom_durs = [float(d) for _, d, _ in events]
    eff_durs = _rubato_durs(nom_durs, rubato=rubato, shape=rubato_shape)
    total_nom, elapsed = max(1e-6, sum(nom_durs)), 0.0
    for i, ((item, dur, acc), eff_dur) in enumerate(zip(events, eff_durs)):
        if item is None:
            sleep(eff_dur)
        else:
            frac = elapsed / total_nom
            tuned = tune_item(item, fundamentals, _eval_blend(blend, i / n_ev))
            in_ped_bar = int((elapsed + 1e-5) // 4.0) in pedal_bars
            eff_pw = bar_pedal_window if in_ped_bar else pedal_window
            eff_secco = False if in_ped_bar else base_secco
            eff_send = max(send, 0.16) if in_ped_bar else (send * 0.72 if eff_secco else send)
            ped = _window_pedal(elapsed, pedal, eff_pw)
            dyn_amp = _eval_dyn(amp, frac, curve=amp_curve)
            eff_contrast = float(accent_contrast) * (1.08 if eff_secco else 1.0)
            eff_acc = max(0.58, min(1.85, 1.04 + (float(acc) - 1.04) * eff_contrast))
            gate_dur = eff_dur * 0.82 if eff_secco else eff_dur
            if isinstance(tuned, (list, tuple)):
                play_piano_chord(
                    tuned, amp=dyn_amp, dur=eff_dur, hold_dur=gate_dur, piano_id=piano_id, pedal=ped,
                    roll=0.010 if not eff_secco else 0.003, accent=eff_acc, una_corda=una_corda, secco=eff_secco,
                    bass_voicing=bass_voicing, top_voicing=top_voicing, cantabile_top=cantabile, send=eff_send, advance=True,
                )
            else:
                play_piano(tuned, amp=dyn_amp, dur=gate_dur, piano_id=piano_id, pedal=ped, accent=eff_acc, una_corda=una_corda, cantabile=cantabile, secco=eff_secco, send=eff_send)
                sleep(eff_dur)
        elapsed += dur


def play_16th_run(
    pitches, piano_id: int = 1, amp=0.20, amp_curve: str = "linear", accent_hi: float = 1.36, accent_lo: float = 0.78,
    contour: float = 0.20, rubato: float = 0.0, rubato_shape: str = "arch", secco: bool = True,
    pedal_window: float = 0.0, accent_every: int = 4, accent_steps=None, una_corda: bool = False,
    send: float = 0.10, fundamentals=None, blend=0.0,
) -> None:
    """Play a continuous 16th-note keyboard run with contour, rubato, optional aksak `accent_steps`, and pedal."""
    n = len(pitches)
    eff_secco = False if pedal_window > 0.0 else secco
    eff_send = send * 0.72 if eff_secco else send
    eff_durs = _rubato_durs([0.25] * n, rubato=rubato, shape=rubato_shape)
    midis = [m(pt) for pt in pitches if pt is not None]
    m_lo, m_span = min(midis), max(6.0, max(midis) - min(midis))
    hi_use, lo_use = accent_hi * (1.06 if eff_secco else 1.0), accent_lo * (0.92 if eff_secco else 1.0)
    acc_set = set(accent_steps) if accent_steps is not None else None
    for i, (pt, eff_dur) in enumerate(zip(pitches, eff_durs)):
        if pt is None:
            sleep(eff_dur)
            continue
        pm = m(pt)
        frac = i / max(1, n - 1)
        arch = (1.0 - 0.5 * contour) + contour * math.sin(math.pi * frac)
        is_acc = (i in acc_set) if acc_set is not None else (i % accent_every == 0)
        acc = max(0.60, min(1.85, (hi_use if is_acc else lo_use) * arch * (0.92 + 0.18 * ((pm - m_lo) / m_span))))
        play_piano(tune_item(pt, fundamentals, _eval_blend(blend, frac)), amp=_eval_dyn(amp, frac, curve=amp_curve), dur=max(0.11, eff_dur * (0.76 if eff_secco else 0.88)), piano_id=piano_id, secco=eff_secco, una_corda=una_corda, pedal=_window_pedal(i * 0.25, 0.0, pedal_window), accent=acc, send=eff_send)
        sleep(eff_dur)


def broken_modern_bar(
    chord_notes, mode: str = "quartal_pulse", piano_id: int = 2, amp=0.165, amp_curve: str = "linear",
    accent_hi: float = 1.42, accent_lo: float = 0.76, rubato: float = 0.0, rubato_shape: str = "arch",
    accents=(0, 3, 6), secco: bool = True, pedal_window: float = 0.0, send: float = 0.10, fundamentals=None, blend=0.0,
) -> None:
    """One 4-beat bar of broken-chord accompaniment."""
    c = [m(x) for x in chord_notes]
    c3 = c[3] if len(c) > 3 else c[0] + 12
    top = c[4] if len(c) > 4 else c3 + 7
    subdiv = 0.5
    if mode == "quartal_pulse":
        seq = [c[0], c[2], c3, c[1], c3, c[2], c[0], c3]
    elif mode == "ligeti_weave":
        seq = [c[0], c[1], c[2], c3, c[1], c[2], c[0], c3]
    elif mode == "wide_arp":
        seq = [c[0], c[1], c3, top, c[2], c3, c[1], c[2]]
    elif mode == "synco_dyads":
        low = c[0] - 12 if c[0] > 42 else c[0]
        seq = [c[0], [c[1], c3], c[2], [c[1], c[2]], low, [c[2], c3], c[1], [c[1], c3]]
    else:
        subdiv = 0.25
        seq = [c[0], c[2], c[1], c3, top, c3, c[1], c[2], c[0], c3, c[2], top, c3, c[2], c[1], c3]
    n_steps = int(round(4.0 / subdiv))
    eff_secco = False if pedal_window > 0.0 else secco
    eff_send = send * 0.72 if eff_secco else send
    hi_use, lo_use, gate_mul = accent_hi * (1.05 if eff_secco else 1.0), accent_lo * (0.92 if eff_secco else 1.0), (0.74 if eff_secco else 0.85)
    for i, eff_dur in enumerate(_rubato_durs([subdiv] * n_steps, rubato=rubato, shape=rubato_shape)):
        frac = i / max(1, n_steps - 1)
        acc, dyn_amp = (hi_use if i in accents else lo_use), _eval_dyn(amp, frac, curve=amp_curve)
        tuned = tune_item(seq[i % len(seq)], fundamentals, _eval_blend(blend, frac))
        ped = _window_pedal(i * subdiv, 0.0, pedal_window)
        if isinstance(tuned, (list, tuple)):
            play_piano_chord(tuned, amp=dyn_amp * 1.15, dur=eff_dur * gate_mul, piano_id=piano_id, secco=eff_secco, pedal=ped, accent=acc, send=eff_send, advance=False)
        else:
            play_piano(tuned, amp=dyn_amp, dur=eff_dur * gate_mul, piano_id=piano_id, secco=eff_secco, pedal=ped, accent=acc, send=eff_send)
        sleep(eff_dur)


def stravinsky_cell_bar(
    chords, grid, piano_id: int = 1, amp=0.22, amp_curve: str = "linear", chord_accent: float = 1.38,
    rubato: float = 0.0, pedal_window: float = 0.0, send: float = 0.10, fundamentals=None, blend=0.0,
) -> None:
    """One 4-beat bar (8 eighths) shaped by an asymmetric Stravinsky accent `grid`."""
    n_steps = sum(grid)
    total_steps, has_ped = max(1, n_steps - 1), pedal_window > 0.0
    eff_secco = not has_ped
    eff_send = max(send, 0.15) if has_ped else send * 0.70
    eff_durs = _rubato_durs([0.5] * n_steps, rubato=rubato, shape="surge")
    idx = 0
    for g_idx, grp in enumerate(grid):
        ch = chords[g_idx % len(chords)]
        for step in range(grp):
            frac, eff_dur = idx / total_steps, eff_durs[idx]
            dyn_amp = _eval_dyn(amp, frac, curve=amp_curve)
            tuned_ch = tune_item(ch, fundamentals, _eval_blend(blend, frac))
            ped, t0 = _window_pedal(idx * 0.5, 0.0, pedal_window), beat()
            if step == 0:
                play_piano_chord(tuned_ch, amp=dyn_amp * 1.18, dur=eff_dur * (0.75 if eff_secco else 0.84), piano_id=piano_id, secco=eff_secco, pedal=ped, roll=0.005 if eff_secco else 0.008, accent=min(1.85, chord_accent * (1.06 if eff_secco else 1.0)), bass_voicing=1.24, top_voicing=1.40, send=eff_send, advance=False)
            elif step == grp - 1 and grp >= 3:
                play_piano(tuned_ch[-1], amp=dyn_amp * 0.86, dur=eff_dur * (0.72 if eff_secco else 0.80), piano_id=piano_id, secco=eff_secco, pedal=ped, accent=1.20, send=eff_send)
            else:
                play_piano(tuned_ch[idx % len(tuned_ch)], amp=dyn_amp * 0.58, dur=eff_dur * (0.68 if eff_secco else 0.76), piano_id=piano_id, secco=eff_secco, pedal=ped, accent=0.72, send=eff_send)
            rem = (t0 + eff_dur) - beat()
            if rem > 1e-6:
                sleep(rem)
            idx += 1


def bartok_counter_cell_bar(
    chords, grid, piano_id: int = 2, amp=0.22, amp_curve: str = "linear", chord_accent: float = 1.44,
    rubato: float = 0.0, pedal_window: float = 0.0, send: float = 0.09, fundamentals=None, blend=0.0,
) -> None:
    """One 4-beat bar (8 eighths) of Bartokian off-beat counter-hocket against `stravinsky_cell_bar`,
    firing syncopated low-register stabs on the weak eighths and converging in unison sfz on the final group."""
    n_steps = sum(grid)
    total_steps, has_ped = max(1, n_steps - 1), pedal_window > 0.0
    eff_secco = not has_ped
    eff_send = max(send, 0.14) if has_ped else send * 0.70
    eff_durs = _rubato_durs([0.5] * n_steps, rubato=rubato, shape="surge")
    n_grps, idx = len(grid), 0
    for g_idx, grp in enumerate(grid):
        ch = chords[g_idx % len(chords)]
        is_last = g_idx == n_grps - 1
        for step in range(grp):
            frac, eff_dur = idx / total_steps, eff_durs[idx]
            dyn_amp = _eval_dyn(amp, frac, curve=amp_curve)
            tuned_ch = tune_item(ch, fundamentals, _eval_blend(blend, frac))
            ped, t0 = _window_pedal(idx * 0.5, 0.0, pedal_window), beat()
            if is_last and step == 0:
                # Converging unison sfz hammer on the bar's culminating asymmetric accent
                play_piano_chord(tuned_ch, amp=dyn_amp * 1.26, dur=eff_dur * (0.74 if eff_secco else 0.84), piano_id=piano_id, secco=eff_secco, pedal=ped, roll=0.004, accent=min(1.85, chord_accent * 1.12), bass_voicing=1.28, top_voicing=1.34, send=eff_send, advance=False)
            elif (not is_last) and step == 1:
                # Syncopated off-beat Bartokian whip-back counter-chord answering Piano I
                play_piano_chord(tuned_ch, amp=dyn_amp * 1.18, dur=eff_dur * (0.70 if eff_secco else 0.80), piano_id=piano_id, secco=eff_secco, pedal=ped, roll=0.004, accent=min(1.85, chord_accent * 1.06), bass_voicing=1.26, top_voicing=1.32, send=eff_send, advance=False)
            elif (not is_last) and step == 0:
                # Crisp dry single-bass anchor so Piano I's left-stage attack leaps out unobstructed
                play_piano(tuned_ch[0], amp=dyn_amp * 0.52, dur=eff_dur * 0.58, piano_id=piano_id, secco=True, pedal=0.0, accent=0.78, send=eff_send * 0.8)
            elif step == grp - 1 and grp >= 3:
                play_piano(tuned_ch[-1], amp=dyn_amp * 0.84, dur=eff_dur * 0.66, piano_id=piano_id, secco=True, pedal=0.0, accent=1.18, send=eff_send)
            rem = (t0 + eff_dur) - beat()
            if rem > 1e-6:
                sleep(rem)
            idx += 1


def bartok_hocket_cell_bar(
    chords, grid, piano_id: int = 1, amp=0.085, amp_curve: str = "linear", chord_accent: float = 1.44,
    una_corda: bool = False, send: float = 0.07, fundamentals=None, blend=0.0,
) -> None:
    """One 4-beat bar (8 eighths) of interlocking Left/Right Bartokian secco hocket."""
    total_steps, idx = max(1, sum(grid) - 1), 0
    for g_idx, grp in enumerate(grid):
        ch, lead_pid = chords[g_idx % len(chords)], (1 if g_idx % 2 == 0 else 2)
        for step in range(grp):
            frac = idx / total_steps
            dyn_amp, tuned_ch, t0 = _eval_dyn(amp, frac, curve=amp_curve), tune_item(ch, fundamentals, _eval_blend(blend, frac)), beat()
            if step == 0 and int(piano_id) == lead_pid:
                play_piano_chord(tuned_ch, amp=dyn_amp * 1.14, dur=0.33, piano_id=piano_id, secco=True, pedal=0.0, roll=0.004, accent=chord_accent, una_corda=una_corda, bass_voicing=1.20, top_voicing=1.38, send=send, advance=False)
            elif step == 1 and int(piano_id) != lead_pid:
                ans = [tuned_ch[0], tuned_ch[-1]] if len(tuned_ch) >= 2 else tuned_ch[0]
                if isinstance(ans, list):
                    play_piano_chord(ans, amp=dyn_amp * 0.96, dur=0.30, piano_id=piano_id, secco=True, pedal=0.0, roll=0.003, accent=1.24, una_corda=una_corda, send=send, advance=False)
                else:
                    play_piano(ans, amp=dyn_amp * 0.92, dur=0.30, piano_id=piano_id, secco=True, una_corda=una_corda, accent=1.22, send=send)
            elif step == grp - 1 and grp >= 3 and int(piano_id) == lead_pid:
                play_piano(tuned_ch[-1], amp=dyn_amp * 0.64, dur=0.25, piano_id=piano_id, secco=True, una_corda=una_corda, accent=0.96, send=send)
            rem = (t0 + 0.5) - beat()
            if rem > 1e-6:
                sleep(rem)
            idx += 1


# --- Thematic Material ---
THEME_OPENING_1_8: list[tuple[object, float, float]] = [
    ("D5", 0.75, 1.22), ("A5", 0.5, 1.16), ("G5", 0.25, 1.04), ("F5", 0.5, 1.14), ("E5", 0.5, 1.08), ("D5", 0.5, 1.12), (None, 0.5, 1.0), ("F5", 0.5, 1.08),
    ("G5", 0.75, 1.20), ("Bb5", 0.5, 1.18), ("A5", 0.25, 1.04), ("G5", 0.5, 1.14), ("F5", 0.75, 1.12), ("Eb5", 0.25, 1.06), ("D5", 0.5, 1.14), (None, 0.5, 1.0),
    ("G5", 0.75, 1.22), ("D6", 0.5, 1.24), ("C6", 0.25, 1.04), ("A5", 0.5, 1.14), ("F5", 0.5, 1.10), ("C6", 0.5, 1.18), ("Bb5", 0.5, 1.12), ("G5", 0.5, 1.02),
    ("A5", 0.5, 1.18), ("F5", 0.25, 1.04), ("G5", 0.25, 1.06), ("A5", 0.5, 1.16), ("D5", 0.5, 1.12), ("E5", 0.5, 1.08), ("F5", 0.5, 1.12), ("A5", 0.5, 1.18), (None, 0.5, 1.0),
    ("Bb5", 0.75, 1.22), ("F5", 0.5, 1.10), ("G5", 0.25, 1.04), ("A5", 0.5, 1.16), ("C6", 0.5, 1.18), ("D6", 0.5, 1.20), (None, 0.5, 1.0), ("C6", 0.5, 1.10),
    ("D6", 0.5, 1.20), ("C6", 0.5, 1.10), ("G5", 0.5, 1.14), ("Bb5", 0.75, 1.18), ("A5", 0.25, 1.04), ("G5", 0.5, 1.10), (None, 0.5, 1.0), ("C6", 0.5, 1.16),
    ("B5", 0.75, 1.24), ("A5", 0.25, 1.04), ("G5", 0.5, 1.12), ("C6", 0.5, 1.18), ("E6", 0.25, 1.22), ("D6", 0.25, 1.06), ("B5", 0.25, 1.08), ("G5", 0.25, 1.04), ("A5", 0.5, 1.16), ("E5", 0.5, 1.08),
    ("G5", 0.5, 1.18), ("Eb5", 0.5, 1.10), ("D5", 0.5, 1.08), ("G5", 0.5, 1.16), ("F5", 0.5, 1.10), ("Eb5", 0.5, 1.12), ("D5", 0.5, 1.06), (None, 0.5, 1.0),
]

THEME_EXPOSITION: list[tuple[object, float, float]] = [
    ("D5", 0.75, 1.24), ("A5", 0.5, 1.18), ("G5", 0.25, 1.02), ("E5", 0.5, 1.12), ("F5", 0.5, 1.16), ("C6", 0.75, 1.22), ("A5", 0.25, 1.04), ("E5", 0.5, 1.06),
    ("Eb5", 0.5, 1.22), ("Bb5", 0.75, 1.20), ("A5", 0.25, 1.04), ("G5", 0.5, 1.10), ("D5", 0.5, 1.14), (["G5", "A5"], 0.5, 1.20), ("Eb5", 0.5, 1.08), ("A4", 0.5, 1.04),
    ("G5", 0.75, 1.22), ("D6", 0.5, 1.24), ("C6", 0.25, 1.04), ("A5", 0.5, 1.14), ("F5", 0.5, 1.10), ("C6", 0.5, 1.18), ("Bb5", 0.5, 1.12), ("G5", 0.5, 1.02),
    ("A5", 0.5, 1.20), ("E5", 0.25, 1.02), ("F5", 0.25, 1.06), ("D5", 0.5, 1.16), ("G5", 0.5, 1.14), ("Ab5", 0.5, 1.24), ("D6", 0.5, 1.26), ("C6", 0.5, 1.14), ("G5", 0.5, 1.08),
    ("Bb5", 0.75, 1.22), ("F5", 0.5, 1.08), ("C6", 0.25, 1.12), ("E6", 0.5, 1.26), ("D6", 0.5, 1.16), ("A5", 0.5, 1.10), ("C6", 0.5, 1.14), ("G5", 0.5, 1.04),
    ("D6", 0.5, 1.22), ("A5", 0.25, 1.04), ("G5", 0.25, 1.00), ("E5", 0.5, 1.12), ("Bb5", 0.5, 1.18), ("A5", 0.25, 1.06), ("G5", 0.25, 1.00), ("D5", 0.25, 1.04), ("E5", 0.25, 1.08), ("G5", 0.5, 1.14), ("C6", 0.5, 1.18),
    ("B5", 0.75, 1.24), ("A5", 0.25, 1.04), ("G5", 0.5, 1.12), ("C6", 0.5, 1.18), ("E6", 0.25, 1.22), ("D6", 0.25, 1.06), ("B5", 0.25, 1.08), ("G5", 0.25, 1.04), ("A5", 0.5, 1.16), ("E5", 0.5, 1.08),
    ("G5", 0.5, 1.20), ("D6", 0.5, 1.24), ("Bb5", 0.5, 1.18), ("F5", 0.5, 1.12), ("Eb5", 0.5, 1.20), ("Bb5", 0.5, 1.16), ("G5", 0.5, 1.14), ("E5", 0.5, 1.10),
]

ANGULAR_SUBJECT: list[tuple[object, float, float]] = [
    ("A4", 0.75, 1.24), ("E5", 0.5, 1.18), ("Eb5", 0.25, 1.10), ("B4", 0.5, 1.14), ("C5", 0.5, 1.12), ("G5", 0.75, 1.22), ("F#5", 0.25, 1.06), ("D5", 0.5, 1.08),
    ("E5", 0.5, 1.18), ("B4", 0.25, 1.02), ("C5", 0.25, 1.06), ("G4", 0.5, 1.12), ("A4", 0.5, 1.14), ("D5", 0.5, 1.18), ("Ab5", 0.5, 1.22), ("G5", 0.5, 1.14), ("E5", 0.5, 1.08),
    ("F5", 0.25, 1.14), ("C5", 0.25, 1.02), ("D5", 0.25, 1.06), ("A5", 0.25, 1.18), ("G5", 0.5, 1.14), ("Db5", 0.5, 1.16), ("Eb5", 0.5, 1.18), ("Bb5", 0.5, 1.22), ("A5", 0.5, 1.14), ("E5", 0.5, 1.08),
    ("G5", 0.5, 1.18), ("D5", 0.5, 1.10), ("C5", 0.5, 1.14), ("F#5", 0.5, 1.20), ("E5", 0.5, 1.18), ("B4", 0.5, 1.10), ("A4", 1.0, 1.22),
]

# --- Olympus Choral Sequencer & Abyss Helpers ---
_OLYMPUS_SAMPLES_DIR = os.path.join(SUITE_ROOT, "samples", "Olympus Symphonic Choir - Samples", "Samples")
_OLYMPUS_ABYSS_WAVS = {
    "alto1_oratsio": "soloists/alto 1 latin/whispers/poly slow/a/vc_s_alto_1_whisper_poly_oratsio_A.wav",
    "alto1_kyria": "soloists/alto 1 latin/whispers/poly slow/a/vc_s_alto_1_whisper_poly_kyria_A.wav",
    "alto1_dominum": "soloists/alto 1 latin/whispers/poly slow/a/vc_s_alto_1_whisper_poly_dominum_A.wav",
    "alto1_amen": "soloists/alto 1 latin/whispers/poly slow/a/vc_s_alto_1_whisper_poly_amen_A.wav",
    "venus_oratsio": "whisper/loop/a/vc_poly_s_whisper_oratsio_a.wav",
    "venus_salvatoris": "whisper/loop/a/vc_poly_s_whisper_salvatoris_a.wav",
    "venus_devo": "whisper/loop/a/vc_poly_S_whisper_devo_A.wav",
    "mars_salvatoris": "poly whisper/poly slow/A/mc_poly_S_whisper_12_salv_a.wav",
    "mars_kyria": "poly whisper/poly slow/A/mc_poly_S_whisper_03_kyri_a.wav",
    "mars_amen": "poly whisper/poly slow/A/mc_poly_S_whisper_04_amen_a.wav",
    "drone_venus_salvatoris": "drone/loop/a/vc_poly_s_drone_salvatoris_a.wav",
    "drone_venus_kyria": "drone/loop/a/vc_poly_s_drone_kyria_a.wav",
    "drone_mars_salvatoris": "poly drone/poly long/A/mc_poly_L_drone_04_salvatoris_a.wav",
}
_VOICE_STAGGER = {"soprano_1": 0.000, "soprano_2": 0.026, "alto": 0.052, "tenor": 0.078, "bass_1": 0.104, "basso_profondo": 0.130}
_LES_NOCES_FUNS = (F_D, F_EB, F_FS)
_LES_NOCES_STEPS = (
    (1.5, "s:crux", {}), (1.0, "s:kay", {}), (1.5, "s:sah", {"release_syl": "oos"}), (1.0, "s:doom", {}),
    (1.5, "s:shikh", {}), (1.5, "s:kay", {}), (1.5, "s:ah", {}), (1.5, "s:men", {}),
    (1.0, "s:eh", {}), (1.0, "s:crux", {}), (1.0, "s:men", {}), (0.75, "s:ees", {"release": 0.10, "release_syl": "ees"}),
)
_LES_NOCES_BASE_AMPS = (0.118, 0.116, 0.120, 0.120, 0.122, 0.122, 0.124, 0.126, 0.126, 0.128, 0.130, 0.134)
_LES_NOCES_BLENDS = (0.78, 0.78, 0.80, 0.80, 0.82, 0.82, 0.84, 0.85, 0.85, 0.86, 0.86, 0.88)
_LES_NOCES_BASSO_BLENDS = (0.80, 0.80, 0.82, 0.82, 0.84, 0.84, 0.85, 0.86, 0.86, 0.88, 0.88, 0.88)


def _ch(amp: float, **kw) -> dict:
    return {"amp": amp, "ensemble": "choir", **kw}


def _bl(amp: float, br: float, **kw) -> dict:
    return {"amp": amp, "ensemble": "blend", "blend_ratio": br, **kw}


def _ss(amp: float, **kw) -> dict:
    return {"amp": amp, "ensemble": "solo", "vibrato": False, "straight_tone": True, **kw}


def _sv(amp: float, **kw) -> dict:
    return {"amp": amp, "ensemble": "solo", "vibrato": True, "straight_tone": False, **kw}


def _les_noces_items(pitches: str, amp_offset: float = 0.0, blends=_LES_NOCES_BLENDS) -> list[tuple]:
    return [
        (tune_pitch(p, _LES_NOCES_FUNS, 0.95), dur, syl, {"amp": round(a + amp_offset, 3), "blend_ratio": br, **extra})
        for p, (dur, syl, extra), a, br in zip(pitches.split(), _LES_NOCES_STEPS, _LES_NOCES_BASE_AMPS, blends)
    ]


def play_olympus_abyss(key: str, dur: float, amp=0.048, pan=0.0, attack=1.6, release=2.2, cutoff=4800.0) -> None:
    rel_path = _OLYMPUS_ABYSS_WAVS.get(key)
    if rel_path is None:
        return
    fp = os.path.join(_OLYMPUS_SAMPLES_DIR, rel_path)
    if not olympus_available() or not os.path.isfile(fp):
        dur_f, rel = float(dur), float(release)
        atk = min(float(attack), dur_f * 0.42)
        sus = max(0.12, dur_f - atk)
        if key.startswith("drone_"):
            base_notes = (43.0, 44.3, 49.0) if "mars" in key else (58.0, 59.3, 64.0)
            tr_st = current_transpose_semitones()
            for idx_c, cn in enumerate(base_notes):
                play(
                    cn + tr_st,
                    synth="formant",
                    vowel="u",
                    body="voice",
                    amp=max(0.002, min(0.14, float(amp) * 0.55)),
                    pan=max(-0.9, min(0.9, float(pan) + 0.08 * (idx_c - 1))),
                    attack=atk,
                    sustain=sus,
                    release=rel,
                    cutoff=min(float(cutoff), 2400.0),
                    noise=0.06,
                    noise_cutoff=2800.0,
                    send=0.44,
                )
        else:
            play_vocal_whisper(
                None, amp=float(amp) * 1.4, pan=pan, attack=atk, sustain=sus,
                release=rel, cutoff=cutoff, send=0.44,
            )
        return
    buf = get_sample(fp)
    sr, dur_f, rel = float(buf.sample_rate), float(dur), float(release)
    atk = min(float(attack), dur_f * 0.42)
    eff_amp = float(amp) * (1.12 if key.startswith("drone_") else 1.58)
    use_smpl = (
        _beats_to_seconds_span(dur_f + rel) > buf.duration * 0.94
        and buf.loop_start is not None and buf.loop_end is not None
        and (buf.loop_end - buf.loop_start) > int(0.45 * sr)
    )
    if use_smpl:
        amp_env = [(0.0, 0.0), (round(atk, 4), round(eff_amp, 6)), (round(max(atk + 0.05, dur_f), 4), round(eff_amp, 6)), (round(dur_f + rel, 4), 0.0)]
        sample(fp, amp=amp_env, pan=pan, pitch=0.0, attack=0.01, sustain=max(0.12, dur_f + rel - 0.03), release=0.02, cutoff=cutoff, send=0.44, normalize=True, loop=True, loop_start=round(buf.loop_start / sr + 0.03, 4), loop_end=round(min(float(buf.duration), buf.loop_end / sr) - 0.03, 4), loop_crossfade=0.09)
    else:
        sample(fp, amp=eff_amp, pan=pan, pitch=0.0, attack=atk, sustain=max(0.12, dur_f - atk), release=rel, cutoff=cutoff, send=0.44, normalize=True)


def play_olympus_trill(
    note, dur: float, vowel: str = "oo", amp: float = 0.095, pan: float = 0.0,
    attack: float = 2.0, release: float = 2.6, cutoff: float = 5200.0, send: float = 0.46,
) -> None:
    """Looped Venus 33-woman half-tone trill (`G3-A5`), calibrated to palette Olympus choir RMS."""
    vow = "ah" if str(vowel).strip().lower().startswith("a") else "oo"
    target_m = m(note) + current_transpose_semitones()
    while target_m < 54.0:
        target_m += 12.0
    while target_m > 82.0:
        target_m -= 12.0
    idx = max(1, min(14, int(round((target_m - 55.0) / 2.0)) + 1))
    root_m = 55.0 + 2.0 * (idx - 1)
    fp = os.path.join(_OLYMPUS_SAMPLES_DIR, "trills", "half-tone", vow, "A", f"vc_trill_ht_{vow}_{idx:02d}_A.wav")
    if not olympus_available() or not os.path.isfile(fp):
        dur_f, rel = float(dur), float(release)
        atk = min(float(attack), dur_f * 0.42)
        play_vocal_trill(
            None, note=m(note), interval_st=1.0, vowel=vow, amp=amp, pan=pan,
            attack=atk, sustain=max(0.12, dur_f - atk), release=rel, cutoff=cutoff, send=send,
        )
        return
    buf = get_sample(fp)
    sr, dur_f, rel = float(buf.sample_rate), float(dur), float(release)
    atk = min(float(attack), dur_f * 0.42)
    s_rms, s_pk = _get_file_rms_peak(fp)
    # Match palette._calibrated_olympus_amp reference (0.148 * 1.48 = 0.219 / s_rms)
    eff_amp = min(float(amp) * (0.22 / max(0.008, s_rms)), float(amp) * 2.6 / max(0.02, s_pk), 1.25)
    pitch_st = round(target_m - root_m, 4)
    ls = (buf.loop_start / sr) if buf.loop_start is not None else 1.85
    le = (buf.loop_end / sr) if buf.loop_end is not None else float(buf.duration)
    amp_env = [(0.0, 0.0), (round(atk, 4), round(eff_amp, 6)), (round(max(atk + 0.05, dur_f), 4), round(eff_amp, 6)), (round(dur_f + rel, 4), 0.0)]
    sample(
        fp, amp=amp_env, pan=pan, pitch=pitch_st, attack=0.01, sustain=max(0.15, dur_f + rel - 0.03),
        release=0.02, cutoff=cutoff, send=send, normalize=False, loop=True,
        loop_start=round(ls + 0.04, 4), loop_end=round(min(float(buf.duration), le) - 0.04, 4), loop_crossfade=0.10,
    )


def play_timpani_gliss(
    start_note, end_note, dur: float = 6.0, amp=0.26, hold_frac: float = 0.20, pan: float = -0.16,
    attack: float = 0.35, release: float = 0.65, send: float = 0.18, vel: str | None = None, advance: bool = False,
) -> None:
    """Bartokian pedal-timpani glissando roll pinned to a single recorded roll region."""
    folder = sample_folder("timpani_rolls")
    dur_f = max(0.5, float(dur))
    h_b = dur_f * max(0.0, min(0.6, float(hold_frac)))
    curve = glide_curve(m(start_note), m(end_note), h_b, max(0.25, dur_f - h_b - 0.15), dur_f, steps=14)
    if folder is None:
        play_timpani_roll(
            curve, dur=dur_f, amp=amp, vel=vel, pan=pan,
            attack=attack, release=release, send=send, advance=advance,
        )
        return
    is_c, raw_m, raw_norm = _parse_pitch_spec(curve)
    raw_m, raw_norm = _apply_active_transpose(is_c, raw_m, raw_norm)
    _, norm = _fold_note_to_range(is_c, raw_m, raw_norm, 36.0, 58.0)
    peak_a = max(float(v) for _, v in amp) if isinstance(amp, (list, tuple)) else float(amp)
    vel_lbl = "f" if (vel in ("f", "ff") or (vel is None and peak_a >= 0.25)) else "p"
    pin_norm, pin_det = _pin_note_to_region(folder, norm, 0.0, velocity=vel_lbl)
    pin_m = float(pin_norm[0][1])
    s_rms, _ = _get_sample_rms_peak(folder, pin_m, vel_lbl)
    target_rms = 0.055 if vel_lbl == "f" else 0.036
    roll_gain = max(0.90, min(4.2, 1.42 * ((target_rms / max(0.008, s_rms)) ** 0.70)))
    amp_arg = _scale_amp_spec(amp, roll_gain, 1.70)
    atk = min(float(attack), dur_f * 0.42)
    sample_instrument(
        folder, pin_norm, amp=amp_arg, pan=float(pan), velocity=vel_lbl, detune_cents=pin_det,
        attack=atk, sustain=max(0.08, dur_f - atk), release=float(release),
        loop=True, loop_crossfade=0.14, normalize=False, send=float(send),
    )
    if advance:
        sleep(dur_f)


def choir_seq(voice_name: str, start_beat: float, items: list[tuple], default_ensemble: str = "blend", default_send: float = 0.34) -> None:
    """Schedule a multi-event Olympus vocal line starting at `start_beat` with ensemble stagger."""
    is_bars_83_86 = abs(float(start_beat) - 328.0) < 0.5
    goto(round(float(start_beat) + _VOICE_STAGGER.get(voice_name, 0.0), 4))
    for idx, item in enumerate(items):
        note, dur, raw_tok = item[0], float(item[1]), item[2]
        opts = dict(item[3]) if len(item) > 3 and isinstance(item[3], dict) else {}
        is_c = isinstance(note, (list, tuple)) and len(note) > 0 and isinstance(note[0], (list, tuple))
        amp_v = float(opts.pop("amp", 0.112)) * (1.12 if voice_name in ("soprano_1", "soprano_2") else 1.05)
        snd_v, ens, b_rat, rel_syl = float(opts.pop("send", default_send)), str(opts.pop("ensemble", default_ensemble)), float(opts.pop("blend_ratio", 0.50)), opts.pop("release_syl", None)
        word_arg = syl_arg = t_vow = None
        vow_arg: object = "a"
        if isinstance(raw_tok, (list, tuple)):
            vow_arg = list(raw_tok)
        else:
            tok = str(raw_tok).strip()
            if tok.startswith("w:"):
                word_arg = tok[2:].strip()
            elif tok.startswith("s:"):
                syl_arg = tok[2:].strip().lower()
            elif "->" in tok:
                p0, p1 = tok.split("->", 1)
                vow_arg, t_vow = p0.strip(), p1.strip()
            else:
                vow_arg = tok
        is_marcato = syl_arg is not None
        if not is_bars_83_86:
            if float(start_beat) < 376.0:
                amp_v *= 1.12
            if voice_name == "tenor" and "soloist" not in opts:
                if (max(float(p) for _, p in note) if is_c else m(note)) > 61.2:
                    opts["soloist"] = "tenor_1"
        conn = opts.pop("connect", False if (idx == 0 or is_marcato or word_arg) else None)
        st_tone = bool(opts.pop("straight_tone", is_c or ens != "solo"))
        if is_bars_83_86:
            leg_v, atk_v, vib_v = float(opts.pop("legato", 0.78 if is_marcato else 0.95)), opts.pop("attack", 0.012 if is_marcato else None), opts.pop("vibrato", False if st_tone else 0.20)
        else:
            leg_v, atk_v, vib_v = float(opts.pop("legato", 0.82 if is_marcato else 0.96)), opts.pop("attack", 0.014 if is_marcato else None), opts.pop("vibrato", False if st_tone else True)
        sing_voice(note, dur, voice=voice_name, vowel=vow_arg, target_vowel=t_vow, amp=amp_v, legato=leg_v, attack=atk_v, straight_tone=st_tone, vibrato=vib_v, send=snd_v, connect=conn, ensemble=ens, blend_ratio=b_rat, word=word_arg, syllable=syl_arg, staccato=False, release_syl=rel_syl, advance=True, **opts)


def play_bartok_mallet(note, amp: float = 0.138, dur: float = 0.30, pan: float = +0.16, send: float = 0.08) -> None:
    play_vibraphone(note, amp=amp, dur=dur, vel="f", bowed=False, pan=pan, attack=0.0015, release=0.14, send=send, advance=False)


# --- Bartokian Concertante & Spectral-Rift FX ---
def bartok_concertante_hall_bus(name="hall", send=0.18, room=0.71, damp=0.46, trim=0.68, amp=1.0):
    return bus(name, amp=amp, send=send, fx=[
        fx("hpf", cutoff="195hz", slope=24),
        fx("eq", low_shelf=-2.0, low_freq=220.0, mid_gain=-2.4, mid_freq=1850.0, mid_q=0.80, high_shelf=0.6, high_freq=5800.0),
        fx("reverb", room=room, damp=damp, mix=1.0),
        fx("pan", pan=-0.12),
        fx("level", amp=round(trim, 4)),
    ])


@contextmanager
def bartok_piano_fx(piano_id: int = 1):
    if int(piano_id) == 1:
        # Compensate Bluthner treble rightward skew, de-glare 1-3 kHz presence, lift 5.2 kHz wooden brilliance
        with fx("eq", low_shelf=0.6, low_freq=300.0, mid_gain=-3.6, mid_freq=1600.0, mid_q=0.65, high_shelf=3.6, high_freq=5200.0), fx("pan", pan=-0.09), fx("level", amp=1.10):
            yield
    else:
        with fx("eq", low_shelf=-0.5, low_freq=135.0, mid_gain=-1.6, mid_freq=2100.0, mid_q=0.82, high_shelf=3.4, high_freq=4800.0), fx("pan", pan=-0.01), fx("level", amp=1.02):
            yield


@contextmanager
def bartok_perc_high_fx():
    with fx("hpf", cutoff="115hz", slope=24), fx("eq", low_shelf=-1.0, low_freq=220.0, mid_gain=-1.8, mid_freq=1850.0, mid_q=0.85, high_shelf=2.6, high_freq=5000.0), fx("pan", pan=-0.06), fx("level", amp=1.06):
        yield


@contextmanager
def bartok_perc_low_fx():
    with fx("eq", low_shelf=-0.8, low_freq=90.0, mid_gain=-1.8, mid_freq=275.0, mid_q=1.05, high_shelf=2.6, high_freq=3800.0):
        yield


@contextmanager
def bartok_mallet_bells_fx():
    with fx("eq", low_shelf=-1.2, low_freq=240.0, mid_gain=-2.0, mid_freq=2000.0, mid_q=0.85, high_shelf=2.6, high_freq=5000.0):
        yield


@contextmanager
def concertante_organ_fx():
    with fx("eq", low_shelf=-0.4, low_freq=160.0, mid_gain=-2.8, mid_freq=1950.0, mid_q=0.82, high_shelf=-1.2, high_freq=5600.0), fx("level", amp=0.93):
        yield


@contextmanager
def spectral_rift_vocal_fx():
    with fx("eq", low_shelf=0.4, low_freq=240.0, mid_gain=-3.6, mid_freq=2200.0, mid_q=0.72, high_shelf=0.4, high_freq=7000.0), fx("level", amp=0.96):
        yield


# --- Shared Macro Envelopes, Tempo Map & Formal Sections ---
TEMPO_MAP = [
    (0.0, 126.0), (64.0, 132.0), (96.0, 132.0), (116.0, 134.0), (128.0, 130.0), (176.0, 136.0), (214.0, 130.0),
    (224.0, 90.0), (238.0, 82.0), (252.0, 96.0), (264.0, 130.0), (320.0, 136.0), (376.0, 140.0), (420.0, 148.0),
    (454.0, 154.0), (464.0, 102.0), (478.0, 74.0), (500.0, 68.0), (TOTAL_BEATS, 64.0),
]
# Dual-space hall architecture: dry Bartokian recital chamber vs. cavernous spectral rifts
HALL_ROOM_ENV = [
    (0.0, 0.50), (80.0, 0.50), (86.0, 0.90), (126.4, 0.92), (127.0, 0.46), (154.0, 0.50),
    (158.0, 0.90), (168.0, 0.90), (174.0, 0.50), (210.0, 0.50), (220.0, 0.95), (254.0, 0.95),
    (263.0, 0.50), (305.0, 0.50), (308.5, 0.90), (318.0, 0.88), (324.0, 0.50), (343.0, 0.50),
    (344.5, 0.88), (356.0, 0.88), (361.0, 0.50), (416.0, 0.52), (426.0, 0.88), (458.5, 0.88),
    (460.0, 0.74), (464.5, 0.95), (TOTAL_BEATS, 0.95),
]
HALL_DAMP_ENV = [
    (0.0, 0.68), (80.0, 0.68), (86.0, 0.24), (126.4, 0.22), (127.0, 0.72), (154.0, 0.68),
    (158.0, 0.24), (168.0, 0.24), (174.0, 0.68), (210.0, 0.68), (220.0, 0.20), (254.0, 0.20),
    (263.0, 0.68), (305.0, 0.68), (308.5, 0.24), (318.0, 0.26), (324.0, 0.68), (343.0, 0.68),
    (344.5, 0.28), (356.0, 0.28), (361.0, 0.68), (416.0, 0.66), (426.0, 0.28), (458.5, 0.28),
    (460.0, 0.44), (464.5, 0.20), (TOTAL_BEATS, 0.20),
]
HALL_AMP_ENV = [
    (0.0, 0.68), (80.0, 0.68), (86.0, 1.36), (126.4, 1.36), (126.95, 0.12), (127.9, 0.12),
    (128.2, 0.66), (154.0, 0.68), (158.0, 1.32), (168.0, 1.32), (174.0, 0.68), (210.0, 0.68),
    (220.0, 1.46), (254.0, 1.46), (263.0, 0.68), (305.0, 0.68), (308.5, 1.32), (318.0, 1.28),
    (324.0, 0.68), (342.75, 0.68), (343.05, 0.22), (343.9, 0.22), (344.5, 1.28), (356.0, 1.28), (361.0, 0.68), (416.0, 0.72),
    (426.0, 1.20), (459.0, 1.20), (459.45, 0.24), (459.90, 0.24), (460.0, 0.94), (464.5, 1.44),
    (501.6, 1.44), (502.4, 1.02), (503.1, 0.46), (503.6, 0.11), (503.92, 0.015), (504.0, 0.0),
]
MASTER_AMP_ENV = [(0.0, 1.0), (500.0, 1.0), (500.6, 0.94), (501.3, 0.74), (502.0, 0.44), (502.7, 0.16), (503.3, 0.03), (503.7, 0.0)]
SECTIONS = [
    ("allegro_meccanico", 24), ("metamorfosi_spettrale", 8), ("danse_de_lautomate", 24), ("rift_ii_parallel_spectra", 10),
    ("recapitulation_et_scherzo", 28), ("meltdown_accelerando", 22), ("coda_post_human_void", 10),
]


# --- 1. Piano I (Left-Center, Principal Keyboard) ---
def piano_1_thread():
    line, run16, cell, hock = partial(p_line, piano_id=1), partial(play_16th_run, piano_id=1), partial(stravinsky_cell_bar, piano_id=1), partial(bartok_hocket_cell_bar, piano_id=1)
    p_ch, p_one = partial(play_piano_chord, piano_id=1), partial(play_piano, piano_id=1)
    with bartok_piano_fx(piano_id=1):
        # Sec 1: Allegro meccanico (Bars 1-24, b.0-96)
        goto(0.0)
        line(THEME_OPENING_1_8, amp=[(0.0, 0.145), (0.28, 0.21), (0.42, 0.14), (0.58, 0.225), (0.72, 0.155), (0.86, 0.215), (1.0, 0.165)], accent_contrast=1.55, rubato=0.022, rubato_shape="arch", secco=True, pedal_bars=(2, 6), bar_pedal_window=2.0, send=0.12)

        goto(32.0)  # Bars 9-12: Role-swap hushed una-corda filigree so Piano II cantabile sings
        for idx_f, (bar_s, dyn) in enumerate([
            ("F5 G5 B5 C6 E6 C6 B5 G5 A5 B5 E6 G6 E6 C6 B5 A5", (0.078, 0.112)),
            ("Eb5 F5 A5 Bb5 D6 Bb5 A5 F5 G5 A5 D6 F6 D6 Bb5 A5 G5", (0.098, 0.145)),
            ("D5 E5 G5 A5 C6 G5 E5 A5 C6 E6 G6 E6 C6 A5 G5 E5", (0.125, 0.175)),
            ("A4 D5 Eb5 G5 A5 D6 C6 G5 Eb5 A5 G5 D5 F5 G5 C6 A5", (0.140, 0.105)),
        ]):
            run16(ns(bar_s), amp=dyn, amp_curve="arch", accent_hi=1.24, accent_lo=0.72, contour=0.26, rubato=0.045, rubato_shape="cantabile", pedal_window=2.0, accent_every=4, una_corda=(idx_f < 2), send=0.16)

        goto(48.0)  # Bars 13-16: Motivic development
        line([
            ("G5", 0.75, 1.22), ("D6", 0.5, 1.20), ("C6", 0.25, 1.06), ("Bb5", 0.5, 1.16), ("A5", 0.5, 1.10), ("G5", 0.5, 1.14), (None, 0.5, 1.0), ("A5", 0.5, 1.12),
            ("Bb5", 0.5, 1.20), ("F5", 0.25, 1.04), ("G5", 0.25, 1.08), ("Bb5", 0.5, 1.16), ("D6", 0.5, 1.22), ("C6", 0.5, 1.18), ("G5", 0.25, 1.04), ("A5", 0.25, 1.08), ("C6", 0.5, 1.20), ("E6", 0.5, 1.24),
            ("F#5", 0.5, 1.20), ("C#6", 0.5, 1.18), ("B5", 0.5, 1.22), ("E6", 0.5, 1.26), ("D6", 0.5, 1.20), ("A5", 0.5, 1.08), ("G5", 0.5, 1.06), ("F#5", 0.5, 1.08),
            ("E5", 0.5, 1.18), ("A5", 0.5, 1.14), ("G5", 0.5, 1.10), ("F#5", 0.5, 1.18), ("A5", 0.5, 1.16), ("C#6", 0.5, 1.22), ("B5", 0.5, 1.20), ("C#6", 0.5, 1.26),
        ], amp=[(0.0, 0.15), (0.35, 0.22), (0.55, 0.18), (0.80, 0.245), (1.0, 0.265)], accent_contrast=1.58, rubato=0.03, rubato_shape="surge", secco=True, pedal_bars=(2,), bar_pedal_window=2.0, send=0.12)

        goto(64.0)  # Bars 17-21: Stravinskyan surge -> F_D
        for idx, (ch_s, grid, dyn) in enumerate([
            ("D5 G5 A5 | Ab4 D5 Eb5 | D5 A5 C6", (3, 3, 2), (0.13, 0.16)),
            ("E5 A5 B5 | Bb4 E5 F5 | E5 B5 D6", (2, 3, 3), (0.155, 0.185)),
            ("F5 Bb5 C6 | B4 F5 G5 | F5 C6 Eb6", (3, 2, 3), (0.18, 0.21)),
            ("G5 C6 D6 | C#5 G5 A5 | A5 D6 E6", (3, 3, 2), (0.20, 0.23)),
            ("Bb5 Eb6 F6 | G#5 D6 E6 | A5 E6 G6", (2, 2, 4), (0.22, 0.25)),
        ]):
            cell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.32 + 0.025 * idx, rubato=0.025, pedal_window=(2.0 if idx in (1, 3) else 0.0), send=0.10, fundamentals=(F_D,), blend=0.15 + 0.08 * idx)

        goto(84.0)  # Bars 22-24: Pedalled F_D overtone cascades
        run16(ns("A5 E5 G5 D5 C6 G5 F5 D5 E5 A5 C6 G5 D6 A5 G5 E5"), amp=(0.12, 0.195), amp_curve="exp", contour=0.28, rubato=0.055, pedal_window=2.0, send=0.16, fundamentals=(F_D,), blend=(0.48, 0.68))
        run16([D_P8, D_P9, D_P11, D_P12, D_P13, D_P14, D_P15, D_P8 + 12, D_P14, D_P13, D_P12, D_P11, D_P9, D_P8, D_P7, D_P8], amp=(0.155, 0.24), amp_curve="arch", contour=0.28, rubato=0.06, rubato_shape="cantabile", pedal_window=4.0, send=0.18)
        run16([D_P8 + 12, D_P15, D_P14, D_P13, D_P12, D_P11, D_P12, D_P13, D_P14, D_P15, D_P8 + 12, D_P9 + 12, D_P11 + 12, D_P9 + 12, D_P8 + 12, D_P15], amp=(0.175, 0.265), amp_curve="exp", contour=0.26, rubato=0.05, rubato_shape="surge", pedal_window=4.0, send=0.18)

        # Sec 2: Metamorfosi spettrale (Bars 25-32, b.96-128)
        goto(96.0)
        line([
            ("D5", 0.75, 1.22), ("A5", 0.5, 1.18), (D_P11 + 12, 0.25, 1.14), ("E5", 0.5, 1.10), ("F#5", 0.5, 1.14), (D_P13 + 12, 0.75, 1.20), (D_P14 + 12, 0.25, 1.10), ("A5", 0.5, 1.06),
            ("G5", 0.5, 1.16), ("D5", 0.5, 1.08), (D_P11, 0.5, 1.18), (D_P9, 0.5, 1.08), (D_P7, 0.5, 1.18), (D_P8, 0.5, 1.12), (D_P12, 0.5, 1.18), (D_P14, 0.5, 1.16),
        ], amp=[(0.0, 0.135), (0.45, 0.225), (0.65, 0.155), (1.0, 0.24)], accent_contrast=1.80, rubato=0.035, secco=True, send=0.11, fundamentals=(F_D, F_A), blend=(0.72, 0.86))

        goto(104.0)
        run16([D_P8 + 12, D_P12, D_P14, D_P11, D_P13, D_P15, D_P8 + 12, D_P14, A_P7 + 12, A_P11, D_P15, D_P13, D_P12, D_P11, D_P9, D_P8], amp=(0.13, 0.235), amp_curve="arch", contour=0.28, rubato=0.055, rubato_shape="cantabile", pedal_window=2.0, accent_every=4, send=0.16)
        run16(ns("D5 A5 G#5 C6 E6 B5 A5 F#5 E5 B5 A5 D6 F#6 C#6 B5 G5"), amp=(0.16, 0.27), amp_curve="exp", contour=0.26, rubato=0.045, rubato_shape="surge", pedal_window=2.0, accent_every=4, send=0.16, fundamentals=(F_D, F_A), blend=(0.82, 0.94))

        goto(112.0)  # Bars 29-32 -> Guillotine silence cliff at b.127.0
        for idx, (ch_s, grid, dyn) in enumerate([
            ("D5 G#5 C6 | F#5 A5 D6 | D5 A5 C6", (3, 3, 2), (0.185, 0.22)),
            ("E5 A#5 D6 | G#5 B5 E6 | E5 B5 D6", (2, 3, 3), (0.215, 0.255)),
            ("F#5 C6 E6 | A5 C#6 F#6 | F#5 C#6 E6", (3, 2, 3), (0.245, 0.285)),
        ]):
            cell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.38 + 0.03 * idx, rubato=0.03, pedal_window=(2.0 if idx == 2 else 0.0), send=0.10, fundamentals=(F_D, F_FS), blend=0.86 + 0.03 * idx)
        line([(ns("G#5 D6 F#6"), 0.5, 1.44), ("F#6", 0.5, 0.86), (ns("A5 C6 E6"), 0.5, 1.46), ("E6", 0.5, 0.88), (ns("G#5 B5 E6"), 0.5, 1.48), (ns("G#5 D6 F#6"), 0.5, 1.56), (None, 1.0, 1.0)], amp=(0.275, 0.32), accent_contrast=1.75, secco=True, send=0.08, fundamentals=(F_D, F_FS), blend=0.95)

        # Sec 3: Danse de l'automate (Bars 33-56, b.128-224) — RESET #1 hocket -> surge
        goto(128.0)
        for idx, (ch_s, grid, funs, b_val, dyn) in enumerate([
            ("A4 D5 E5 | Bb4 E5 F5 | A4 D5 G5", (3, 3, 2), (F_A, F_D), 0.0, (0.068, 0.082)),
            ("B4 E5 F#5 | C5 F5 G5 | B4 E5 A5", (2, 3, 3), (F_E, F_F), 0.0, (0.080, 0.098)),
            ("C5 F5 G5 | Db5 Gb5 Ab5 | C5 F5 Bb5", (3, 2, 3), (F_F, F_C), 0.0, (0.100, 0.122)),
            ("D5 G5 A5 | Eb5 Ab5 Bb5 | D5 G5 C6", (3, 3, 2), (F_D, F_G), 0.0, (0.124, 0.152)),
            ("E5 A5 B5 | F5 Bb5 C6 | D#5 A5 B5", (2, 2, 2, 2), (F_A, F_E), (0.0, 0.28), (0.170, 0.215)),
            ("F5 Bb5 C6 | E5 A5 D6 | G5 C6 D6", (3, 2, 3), (F_F, F_BB), (0.28, 0.50), (0.215, 0.255)),
            ("G5 C6 D6 | F#5 B5 E6 | E5 A5 C#6", (2, 3, 3), (F_G, F_FS), (0.50, 0.68), (0.250, 0.285)),
            ("F5 A5 D6 | Eb5 G5 C6 | D5 G#5 B5", (3, 3, 2), (F_D, F_EB), (0.68, 0.80), (0.265, 0.215)),
            ("E5 A5 C6 | D5 G#5 B5 | C5 F#5 A5", (2, 3, 3), (F_A, F_FS), (0.80, 0.88), (0.195, 0.160)),
            ("B4 E5 G#5 | C5 F5 A5 | D5 G#5 B5", (3, 2, 3), (F_E, F_D), (0.88, 0.94), (0.175, 0.205)),
        ]):
            if idx < 4:
                hock(chs(ch_s), grid, amp=dyn, chord_accent=1.42 + 0.03 * idx, una_corda=(idx < 2), send=0.06, fundamentals=funs, blend=b_val)
            else:
                cell(chs(ch_s), grid, amp=dyn, chord_accent=1.38 + (0.06 if 4 <= idx <= 7 else 0.0), rubato=0.025, pedal_window=(2.0 if idx in (4, 7) else 0.0), send=0.09, fundamentals=funs, blend=b_val)

        goto(168.0)  # Bars 43-44 descent; Bars 45-48 RESET #2 fugato
        run16(ns("E6 B5 A5 Eb6 D6 A5 G5 C6 B5 F#5 E5 Bb5 A5 E5 D5 G5"), amp=(0.26, 0.145), contour=0.22, rubato=0.045, pedal_window=2.0, send=0.15, fundamentals=(F_A, F_D), blend=(0.90, 0.40))
        run16(ns("F#5 C#5 B4 F5 E5 B4 A4 Eb5 D5 A4 G4 C5 B4 F#4 G4 A4"), amp=(0.165, 0.115), contour=0.20, rubato=0.04, secco=True, send=0.10, fundamentals=(F_A, F_D), blend=(0.40, 0.0))

        goto(176.0)
        line(ANGULAR_SUBJECT[:17], amp=(0.125, 0.195), amp_curve="exp", accent_contrast=1.80, rubato=0.025, secco=True, send=0.10, fundamentals=(F_A,), blend=0.0)
        line(ANGULAR_SUBJECT[17:], amp=(0.185, 0.265), amp_curve="exp", accent_contrast=1.80, rubato=0.035, secco=True, pedal_bars=(0,), bar_pedal_window=2.0, send=0.10, fundamentals=(F_A,), blend=(0.0, 0.52))

        goto(192.0)  # Bars 49-56: Countersubject & unwinding stretto
        for idx, (bar_s, dyn) in enumerate([
            ("A5 E5 D5 G5 F5 C6 Bb5 E5 G5 D6 C6 F5 A5 E5 D5 A5", (0.145, 0.195)),
            ("Bb5 F5 Eb5 A5 G5 D6 C6 F#5 A5 E6 D6 G5 Bb5 F5 Eb5 G5", (0.18, 0.24)),
            ("F#5 C#6 B5 E5 A5 D6 C6 G5 F5 C6 Bb5 Eb5 G5 D6 C6 A5", (0.21, 0.275)),
            ("E5 B5 A5 D6 C6 G5 F5 C6 Bb5 E5 A5 G5 D5 A5 F5 E5", (0.255, 0.215)),
        ]):
            pw = 2.0 if idx == 1 else 0.0
            run16(ns(bar_s), amp=dyn, contour=0.24, rubato=0.03, secco=(pw == 0.0), pedal_window=pw, send=0.15 if pw > 0.0 else 0.10, fundamentals=(F_D, F_FS), blend=(0.56 + 0.08 * idx, 0.64 + 0.08 * idx))

        goto(208.0)
        line([
            ("D5", 0.5, 1.18), ("A5", 0.5, 1.12), ("G5", 0.5, 1.16), ("Eb5", 0.5, 1.12), ("Bb5", 0.5, 1.16), ("A5", 0.5, 1.20), ("E5", 0.5, 1.10), ("F5", 0.5, 1.08),
            ("C6", 0.5, 1.12), ("G5", 0.5, 1.04), ("F#5", 0.5, 1.08), ("D5", 0.5, 1.02), ("A5", 0.5, 1.04), ("Eb5", 0.5, 1.00), ("D5", 1.0, 1.06),
            ("F#5", 1.0, 0.96), ("E5", 1.0, 0.90), ("D5", 1.5, 0.86), ("A4", 0.5, 0.82), ("E5", 2.5, 0.80), ("D5", 3.5, 0.72),
        ], amp=[(0.0, 0.25), (0.35, 0.21), (0.65, 0.135), (1.0, 0.085)], accent_contrast=1.55, rubato=0.075, rubato_shape="allargando", pedal=2.8, send=0.22, fundamentals=(F_D, F_FS), blend=(0.88, 1.0))

        # Sec 4: Rift II — Parallel Spectra (Bars 57-66, b.224-264)
        for b_pos, item, a_v, d_v, ped_v, snd_v in [
            (229.5, [D_P6, D_P10, D_P16], 0.115, 3.5, 5.5, 0.40), (233.0, D_P15, 0.10, 2.2, 3.8, 0.40),
            (235.2, D_P14, 0.095, 2.6, 4.0, 0.40), (239.0, [FS_P4, FS_P8, FS_P11], 0.11, 3.8, 5.2, 0.42),
            (245.0, [C_P4, C_P7, C_P9], 0.105, 3.6, 4.8, 0.42), (248.8, D_P11, 0.092, 2.6, 3.4, 0.38),
        ]:
            goto(b_pos)
            if isinstance(item, list):
                p_ch(item, amp=a_v, dur=d_v, pedal=ped_v, roll=0.14, una_corda=True, send=snd_v, advance=False)
            else:
                p_one(item, amp=a_v, dur=d_v, pedal=ped_v, una_corda=True, cantabile=True, send=snd_v)

        goto(252.0)
        line([
            ("D5", 1.0, 0.86), ("A5", 1.0, 0.90), ("G5", 1.0, 0.94), ("E5", 1.0, 0.92),
            ("F5", 0.5, 0.98), ("C6", 0.5, 1.00), ("A5", 0.5, 1.00), ("Eb5", 0.5, 0.98), ("Bb5", 0.5, 1.04), ("A5", 0.5, 1.02), ("G5", 0.5, 1.08), ("D5", 0.5, 1.10),
            ("E5", 0.25, 1.12), ("A5", 0.25, 1.06), ("G5", 0.25, 1.08), ("C6", 0.25, 1.12), ("B5", 0.25, 1.16), ("E6", 0.25, 1.14), ("D6", 0.25, 1.20), ("A5", 0.25, 1.14),
            ("G5", 0.5, 1.22), ("D6", 0.5, 1.20), ("C6", 0.5, 1.22), ("A5", 0.5, 1.18),
        ], amp=[(0.0, 0.085), (0.35, 0.14), (0.70, 0.225), (1.0, 0.30)], accent_contrast=1.75, rubato=0.05, rubato_shape="surge", secco=True, pedal_bars=(1,), bar_pedal_window=2.0, send=0.12, fundamentals=(F_D, F_FS, F_C), blend=(1.0, 0.15))

        # Sec 5: Recapitulation & Scherzo (Bars 67-94, b.264-376) — RESET #3
        goto(264.0)
        recap_oct = [([n, shift(n, -12)] if isinstance(n, str) and m(n) >= 72 else n, d, a * 1.04) for n, d, a in THEME_EXPOSITION]
        line(recap_oct[:33], amp=[(0.0, 0.28), (0.25, 0.20), (0.55, 0.295), (0.78, 0.195), (1.0, 0.31)], accent_contrast=1.80, rubato=0.03, rubato_shape="surge", bass_voicing=1.22, top_voicing=1.40, secco=True, pedal_bars=(2,), bar_pedal_window=2.0, send=0.10, fundamentals=(F_D, F_A), blend=0.0)
        line(recap_oct[33:], amp=[(0.0, 0.29), (0.35, 0.20), (0.65, 0.285), (1.0, 0.335)], accent_contrast=1.80, rubato=0.035, rubato_shape="surge", bass_voicing=1.24, top_voicing=1.42, secco=True, pedal_bars=(1,), bar_pedal_window=2.0, send=0.10, fundamentals=(F_D, F_A), blend=(0.0, 0.84))

        goto(296.0)  # Bars 75-82: Rotating dual-fundamental 16th runs
        for idx, (bar_s, funs, dyn) in enumerate([
            ("F5 C6 G5 B5 E6 B5 A5 E5 G5 C6 E6 B5 A5 G5 E5 C5", (F_F, F_C), (0.16, 0.27)),
            ("Ab5 Eb6 Bb5 D6 G6 D6 C6 G5 Bb5 Eb6 G6 D6 C6 Bb5 G5 Eb5", (F_EB, F_BB), (0.19, 0.30)),
            ("B5 F#6 C#6 F6 Bb5 F#5 E5 B5 C#6 F#6 A6 E6 D6 C#6 A5 F#5", (F_FS, F_BB), (0.165, 0.29)),
            ("Eb5 Bb5 F5 A5 D6 A5 G5 D5 F5 Bb5 D6 A5 G5 F5 D5 A4", (F_EB, F_D), (0.225, 0.155)),
            ("D5 A5 E5 G5 C6 G5 F5 C5 E5 A5 D6 A5 G5 E5 D5 A4", (F_D, F_A), (0.17, 0.235)),
            ("G5 D6 A5 C6 F6 C6 Bb5 F5 A5 D6 F6 C6 Bb5 A5 G5 D5", (F_G, F_D), (0.215, 0.28)),
            ("C#6 G#6 D#6 G6 B5 F#5 E5 Bb5 A5 E6 D6 G#5 G5 D6 C6 F#5", (F_A, F_FS), (0.26, 0.32)),
            ("A5 E5 G5 D6 C#6 G#5 B5 E6 D6 A5 G5 C6 Bb5 F5 E5 A5", (F_D, F_EB), (0.29, 0.35)),
        ]):
            ped_w = 2.0 if (idx < 4 or idx == 6) else 0.0
            run16(ns(bar_s), amp=dyn, amp_curve=("arch" if idx < 3 else ("linear" if idx == 3 else "exp")), accent_hi=1.34 + 0.02 * idx, accent_lo=0.75, contour=0.28, rubato=(0.055 if idx < 4 else 0.035), rubato_shape=("cantabile" if idx < 4 else "surge"), secco=(ped_w == 0.0), pedal_window=ped_w, accent_every=4, send=0.15 if ped_w > 0.0 else 0.10, fundamentals=funs, blend=0.84 + 0.015 * idx)

        goto(328.0)  # Bars 83-86: Polychordal Les Noces surge -> Bar 86 syncopated sfz cutoff & breath
        for idx, (ch_s, grid, dyn) in enumerate([
            ("D5 G5 Ab5 C6 | Eb5 A5 Bb5 | D5 F#5 A5", (3, 2, 3), (0.215, 0.245)),
            ("E5 A5 Bb5 D6 | F5 B5 C6 | E5 G#5 B5", (2, 3, 3), (0.235, 0.265)),
            ("F5 Bb5 B5 D6 | Gb5 C6 Db6 | F5 A5 C6", (3, 3, 2), (0.255, 0.285)),
        ]):
            cell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.40 + 0.03 * idx, rubato=0.025, pedal_window=(2.0 if idx == 1 else 0.0), send=0.09, fundamentals=(F_D, F_EB, F_FS), blend=0.95)
        line([
            (ns("G5 C6 C#6 E6"), 0.5, 1.44), ("E6", 0.5, 0.84), (ns("Ab5 D6 Eb6"), 0.5, 1.48), ("Eb6", 0.5, 0.86),
            (ns("A5 D6 E6"), 0.5, 1.52), (ns("A5 D6 E6 A6"), 0.5, 1.64), (None, 1.0, 1.0),
        ], amp=(0.275, 0.315), accent_contrast=1.75, secco=True, send=0.08, fundamentals=(F_D, F_EB, F_FS), blend=0.95)

        goto(344.0)  # Bars 87-90: RESET #4 hushed una-corda Bb-Lydian oasis -> bend; Bars 91-94 ascent
        line([
            ("F5", 0.75, 1.12), ("C6", 0.5, 1.10), ("E6", 0.75, 1.16), ("D6", 0.5, 1.08), ("A5", 0.5, 1.04), ("C6", 0.5, 1.08), ("G5", 0.5, 1.02),
            ("Eb5", 0.75, 1.12), ("Bb5", 0.5, 1.10), ("D6", 0.75, 1.18), ("A5", 0.5, 1.08), ("G5", 0.5, 1.04), ("C6", 0.5, 1.10), ("F5", 0.5, 1.02),
            ("D5", 0.75, 1.12), ("A5", 0.5, 1.10), ("C6", 0.75, 1.16), ("G5", 0.5, 1.08), ("F5", 0.5, 1.04), ("Bb5", 0.5, 1.10), ("E5", 0.5, 1.04),
        ], amp=[(0.0, 0.082), (0.28, 0.145), (0.55, 0.175), (0.80, 0.108), (1.0, 0.135)], accent_contrast=1.55, rubato=0.075, rubato_shape="cantabile", pedal_window=4.0, una_corda=True, cantabile=True, send=0.22, fundamentals=(F_BB, F_D), blend=0.0)
        line([("E5", 0.5, 1.16), ("B5", 0.5, 1.14), ("A5", 0.5, 1.18), ("Eb6", 0.5, 1.22), ("D6", 0.5, 1.20), ("A5", 0.5, 1.16), ("G5", 0.5, 1.18), ("C#6", 0.5, 1.24)], amp=(0.145, 0.31), amp_curve="exp", accent_contrast=1.85, rubato=0.055, rubato_shape="surge", pedal_window=2.0, cantabile=True, send=0.16, fundamentals=(F_BB, F_D), blend=(0.0, 0.74))

        goto(360.0)
        for idx, (bar_s, dyn) in enumerate([
            ("D5 A5 G5 C6 E5 Bb5 A5 D6 F5 C6 B5 E6 G5 D6 C#6 A5", (0.18, 0.24)),
            ("Eb5 Bb5 A5 D6 F5 C6 B5 Eb6 G5 D6 C#6 F6 Ab5 Eb6 D6 Bb5", (0.23, 0.285)),
            ("E5 B5 A#5 Eb6 G5 D6 C#6 F#6 A5 E6 Eb6 G6 Bb5 F6 E6 C#6", (0.275, 0.33)),
            ("F5 C6 B5 E6 G#5 D6 C#6 F#6 A5 E6 D6 G6 Bb5 F6 E6 A6", (0.315, 0.375)),
        ]):
            pw = 2.0 if idx == 2 else 0.0
            run16(ns(bar_s), amp=dyn, amp_curve="exp", accent_hi=1.36 + 0.025 * idx, accent_lo=0.76, contour=0.26, rubato=0.04, rubato_shape="surge", secco=(pw == 0.0), pedal_window=pw, send=0.15 if pw > 0.0 else 0.10, fundamentals=(F_D, F_EB, F_A), blend=0.78 + 0.06 * idx)

        # Sec 6: Meltdown Accelerando (Bars 95-116, b.376-464)
        goto(376.0)
        for idx, (bar_s, funs, dyn) in enumerate([
            ("D5 A5 E5 G5 C6 D6 A5 Eb6 Bb5 A5 E5 G5 D5 A5 C6 E6", (F_D, F_EB), (0.24, 0.295)),
            ("G5 D6 A5 C6 F6 G6 D6 Ab6 Eb6 D6 A5 C6 G5 D6 F6 A5", (F_G, F_FS), (0.255, 0.31)),
            ("C6 G6 D6 F6 Bb5 C6 G5 Db6 Ab5 G5 D5 F5 C5 G5 Bb5 D6", (F_C, F_FS), (0.20, 0.275)),
            ("F5 C6 G5 B5 E6 F6 C6 Gb6 Db6 C6 G5 B5 F5 C6 Eb6 G6", (F_F, F_EB), (0.245, 0.315)),
            ("Bb5 F6 C6 E6 A6 G6 D6 Ab6 Eb6 D6 A5 C6 Bb5 F6 A6 E6", (F_BB, F_A), (0.265, 0.33)),
            ("Eb6 Bb5 F5 A5 D6 Eb6 Bb5 E6 B5 A5 E5 G5 Eb5 Bb5 Db6 G6", (F_EB, F_D), (0.28, 0.345)),
            ("E5 B5 F#5 A#5 D#6 E6 B5 F6 C6 B5 F#5 A5 E5 B5 D6 G#6", (F_E, F_BB), (0.295, 0.36)),
            ("A5 E6 B5 Eb6 G6 A6 E6 Bb6 F6 E6 B5 D6 A5 E6 G6 C#6", (F_A, F_EB), (0.31, 0.375)),
        ]):
            pw = 2.0 if idx in (1, 4, 6) else 0.0
            run16(ns(bar_s), amp=dyn, amp_curve="exp", accent_hi=1.36 + 0.015 * idx, accent_lo=0.75, contour=0.28, rubato=0.04, rubato_shape="surge", secco=(pw == 0.0), pedal_window=pw, accent_every=3 if idx % 2 else 4, send=0.15 if pw > 0.0 else 0.09, fundamentals=funs, blend=min(1.0, 0.92 + 0.01 * idx))

        goto(408.0)  # Stage B — RESET #5 subito pp coiled-spring hocket -> surge (Bars 103-108)
        for idx, (ch_s, grid, b_val, dyn) in enumerate([
            ("D5 G5 A5 | Ab5 D6 Eb6 | D5 A5 C6", (3, 2, 3), 0.0, (0.078, 0.098)),
            ("E5 A5 B5 | Bb5 E6 F6 | E5 B5 D6", (2, 3, 3), 0.0, (0.105, 0.145)),
            ("F5 Bb5 C6 | B5 F6 G6 | F5 C6 Eb6", (3, 3, 2), (0.0, 0.45), (0.185, 0.22)),
            ("G5 C6 D6 | C#6 G6 A6 | G5 D6 F6", (2, 2, 4), (0.45, 0.78), (0.205, 0.235)),
            ("A5 D6 E6 | Eb6 A6 Bb6 | A5 E6 G6", (3, 2, 3), (0.78, 0.95), (0.215, 0.245)),
            ("Bb5 Eb6 F6 | E6 Bb6 B6 | A5 E6 G6", (2, 3, 3), 1.0, (0.225, 0.255)),
        ]):
            if idx < 2:
                hock(chs(ch_s), grid, amp=dyn, chord_accent=1.46 + 0.04 * idx, una_corda=(idx == 0), send=0.06, fundamentals=(F_D, F_FS), blend=b_val)
            else:
                cell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.34 + 0.025 * idx, rubato=0.035, pedal_window=(2.0 if idx in (3, 5) else 0.0), send=0.09, fundamentals=(F_D, F_FS), blend=b_val)

        goto(432.0)  # Stage C — Apex with accelerating Bartokian aksak hemiola & hair-trigger breath (Bars 109-115)
        aksak_maps = {
            3: (0, 3, 6, 9, 12),
            4: (0, 3, 6, 8, 11, 14),
            5: (0, 3, 6, 8, 11, 14),
            6: (0, 2, 5, 7, 10, 12, 14),
        }
        for idx, (bar_s, dyn) in enumerate([
            ("D6 A6 G6 C#6 E6 Bb6 A6 D6 F6 C6 B5 E6 A5 D6 G5 D5", (0.185, 0.225)),
            ("Eb5 Bb5 A5 Eb6 G6 D6 C6 F#5 A5 E6 D6 G5 C#5 G5 A5 D6", (0.23, 0.28)),
            ("A5 E6 Eb6 A6 G6 D6 C#6 F#6 E6 B5 Bb5 E6 D6 A5 G5 C#5", (0.265, 0.31)),
            ("D5 A5 E6 G6 C6 D6 A5 E5 Eb5 Bb5 F6 A6 D6 Eb6 Bb5 F5", (0.29, 0.34)),
            ("E5 B5 F#6 A#6 D6 E6 B5 F#5 F5 C6 G6 B6 E6 F6 C6 G5", (0.285, 0.33)),
            ("Bb5 F6 E6 A5 D6 C6 G5 A5 Eb6 D6 A5 E5 G5 D6 A5 D5", (0.295, 0.335)),
            ("D5 A5 E6 G6 A6 D6 E6 A6 C#7 A6 G6 E6 D6 A6 G6 _", (0.305, 0.35)),
        ]):
            ped_w = 2.0 if idx == 1 else (0.0 if idx < 4 else (2.0 if idx < 6 else 0.0))
            pts = [None if x == "_" else x for x in ns(bar_s)]
            run16(pts, amp=dyn, amp_curve="exp", accent_hi=1.38 + 0.025 * idx, accent_lo=0.74 + 0.01 * idx, contour=0.28, rubato=(0.085 if idx == 6 else (0.055 if idx >= 4 else 0.04)), rubato_shape=("allargando" if idx == 6 else "surge"), secco=(ped_w == 0.0), pedal_window=ped_w, accent_steps=aksak_maps.get(idx), send=0.18 if ped_w > 0.0 else 0.10, fundamentals=(F_D, F_FS, F_A), blend=1.0)

        goto(460.0)
        sleep(0.075); p_ch(tune_item(ns("D4 A4 E5 G5 A5 D6"), (F_D, F_EB), 0.85), amp=0.27, dur=0.925, secco=True, roll=0.022, accent=1.44, bass_voicing=1.24, top_voicing=1.36, send=0.12, advance=True)
        sleep(0.065); p_ch(tune_item(ns("Eb4 Bb4 F5 A5 Bb5"), (F_EB, F_D), 0.90), amp=0.315, dur=0.935, secco=True, roll=0.032, accent=1.50, bass_voicing=1.30, top_voicing=1.40, send=0.14, advance=True)
        sleep(0.155); p_ch(tune_item(ns("D4 A4 E5 A5 D6"), (F_D,), 1.0), amp=0.345, dur=2.0, secco=False, pedal=6.0, roll=0.062, accent=1.56, bass_voicing=1.28, top_voicing=1.35, send=0.24, advance=True)

        # Sec 7: Coda — una-corda echo of THEME_EXPOSITION (b.482-494)
        goto(482.0)
        line([
            ("D5", 0.75, 0.90), ("A5", 0.5, 0.88), ("G5", 0.25, 0.84), ("E5", 0.5, 0.86), ("F5", 0.5, 0.88), ("C6", 0.75, 0.92), ("A5", 0.25, 0.84), ("E5", 0.5, 0.82),
            ("Eb5", 0.5, 0.86), ("Bb5", 0.75, 0.90), ("A5", 0.25, 0.84), ("G5", 0.5, 0.82), ("D5", 1.0, 0.86), ("E5", 1.0, 0.82), ("C#5", 4.0, 0.92),
        ], amp=[(0.0, 0.115), (0.35, 0.14), (0.65, 0.105), (1.0, 0.075)], accent_contrast=1.45, rubato=0.085, rubato_shape="cantabile", pedal=3.0, una_corda=True, cantabile=True, send=0.28, fundamentals=(F_D, F_EB), blend=(0.0, 1.0))


# --- 2. Piano II (Right-Center, Second Keyboard) ---
def piano_2_thread():
    line, run16, broken, cell, ccell, hock = partial(p_line, piano_id=2), partial(play_16th_run, piano_id=2), partial(broken_modern_bar, piano_id=2), partial(stravinsky_cell_bar, piano_id=2), partial(bartok_counter_cell_bar, piano_id=2), partial(bartok_hocket_cell_bar, piano_id=2)
    p_ch, p_one = partial(play_piano_chord, piano_id=2), partial(play_piano, piano_id=2)
    with bartok_piano_fx(piano_id=2):
        # Sec 1: Allegro meccanico (Bars 1-24, b.0-96)
        goto(0.0)
        for kind, payload, dyn in [
            ("g", [(ns("D3 A3"), 0.5, 1.18), (ns("F3 A3 E4"), 0.5, 0.88), (None, 0.5, 1.0), ("A2", 0.5, 1.08), (ns("F3 C4"), 0.5, 0.86), (None, 0.5, 1.0), (ns("D3 F3 A3 E4"), 0.5, 1.16), (None, 0.5, 1.0)], (0.115, 0.135)),
            ("g", [(ns("Eb3 Bb3"), 0.5, 1.18), (ns("G3 Bb3 D4"), 0.5, 0.88), (None, 0.5, 1.0), ("Bb2", 0.5, 1.08), (ns("G3 A3 D4"), 0.5, 0.86), (None, 0.5, 1.0), (ns("Eb3 G3 Bb3 F4"), 0.5, 1.16), (None, 0.5, 1.0)], (0.125, 0.15)),
            ("p", ns("G2 D3 A3 C4"), (0.135, 0.175)),
            ("g", [(ns("D3 A3"), 0.5, 1.16), (ns("F3 C4"), 0.5, 0.86), (None, 0.5, 1.0), ("A2", 0.5, 1.10), (ns("E3 G3 C4"), 0.5, 0.88), ("D3", 0.5, 0.94), (ns("C3 E3 A3"), 0.5, 1.14), ("A2", 0.5, 1.10)], (0.12, 0.145)),
            ("g", [(ns("Bb2 F3"), 0.5, 1.20), (ns("D3 F3 A3"), 0.5, 0.88), (None, 0.5, 1.0), ("F2", 0.5, 1.08), (ns("D3 A3 C4"), 0.5, 0.86), (None, 0.5, 1.0), (ns("Bb2 D3 F3 C4"), 0.5, 1.18), (None, 0.5, 1.0)], (0.145, 0.18)),
            ("g", [(ns("C3 G3"), 0.5, 1.18), (ns("E3 Bb3 D4"), 0.5, 0.88), (None, 0.5, 1.0), ("G2", 0.5, 1.08), (ns("E3 G3 Bb3"), 0.5, 0.86), (None, 0.5, 1.0), (ns("C3 E3 G3 D4"), 0.5, 1.16), (None, 0.5, 1.0)], (0.13, 0.155)),
            ("p", ns("F2 C3 G3 B3"), (0.14, 0.18)),
            ("g", [(ns("C2 G2"), 0.5, 1.18), (ns("Eb3 G3 Bb3"), 0.5, 0.88), (None, 0.5, 1.0), ("G2", 0.5, 1.08), (ns("Eb3 Bb3 D4"), 0.5, 0.86), ("C3", 0.5, 0.94), (ns("F3 Bb3 C4"), 0.5, 1.12), (None, 0.5, 1.0)], (0.155, 0.13)),
        ]:
            if kind == "p":
                broken(payload, mode="wide_arp", amp=dyn, accents=(0, 3, 6), rubato=0.02, secco=False, pedal_window=2.0, send=0.15)
            else:
                line(payload, amp=dyn, accent_contrast=1.45, rubato=0.02, secco=True, send=0.11)

        goto(32.0)  # Bars 9-12: Role-swap cantabile
        for bar_ev, dyn in [
            ([("F4", 0.75, 1.18), ("C5", 0.5, 1.12), ("B4", 0.75, 1.22), ("A4", 0.5, 1.08), ("G4", 0.5, 1.10), ("E4", 0.5, 1.04), ("C5", 0.5, 1.14)], (0.145, 0.215)),
            ([("Eb4", 0.75, 1.18), ("Bb4", 0.5, 1.12), ("A4", 0.75, 1.22), ("G4", 0.5, 1.08), ("F4", 0.5, 1.10), ("D4", 0.5, 1.04), ("Bb4", 0.5, 1.14)], (0.215, 0.25)),
            ([("D4", 0.75, 1.18), ("A4", 0.5, 1.12), ("G4", 0.75, 1.20), ("E4", 0.5, 1.08), ("C4", 0.5, 1.10), ("G4", 0.5, 1.12), ("A4", 0.5, 1.14)], (0.25, 0.175)),
            ([("A3", 0.5, 1.18), ("Eb4", 0.5, 1.16), ("D4", 0.5, 1.14), ("G4", 0.5, 1.16), ("E4", 0.5, 1.14), ("A4", 0.5, 1.18), ("G4", 1.0, 1.20)], [(0.0, 0.175), (0.35, 0.165), (1.0, 0.225)]),
        ]:
            line(bar_ev, amp=dyn, accent_contrast=1.65, rubato=0.045, rubato_shape="cantabile", pedal_window=4.0, cantabile=True, send=0.20)

        goto(48.0)  # Bars 13-16: Antiphonal groove & DMaj9 bloom
        line([(ns("G2 D3"), 0.5, 1.18), (ns("Bb3 D4 F4"), 0.5, 0.88), (None, 0.5, 1.0), ("D3", 0.5, 1.08), (ns("Bb3 C4 F4"), 0.5, 0.86), (None, 0.5, 1.0), (ns("G3 Bb3 D4 F4"), 0.5, 1.16), (None, 0.5, 1.0)], amp=(0.13, 0.155), accent_contrast=1.45, rubato=0.025, secco=True, send=0.11)
        line([(ns("Eb2 Bb2"), 0.5, 1.20), (ns("G3 Bb3 D4"), 0.5, 0.90), ("Bb2", 0.5, 1.06), (ns("G3 D4"), 0.5, 0.92), (ns("F2 C3"), 0.5, 1.20), (ns("A3 C4 E4"), 0.5, 0.92), ("C3", 0.5, 1.08), (ns("A3 E4"), 0.5, 0.96)], amp=(0.15, 0.18), amp_curve="exp", accent_contrast=1.45, rubato=0.025, secco=True, send=0.11)
        broken(ns("D2 F#2 C#3 E3"), mode="quartal_pulse", amp=(0.165, 0.205), amp_curve="exp", accents=(0, 2, 5), rubato=0.025, secco=False, pedal_window=2.0, send=0.15)
        line([(ns("A2 E3"), 0.5, 1.22), (ns("G3 C#4"), 0.5, 0.92), ("E3", 0.5, 0.88), (ns("A2 E3"), 0.5, 1.22), (ns("G3 B3 C#4"), 0.5, 0.94), ("E3", 0.5, 0.90), (ns("A2 G3 C#4"), 0.5, 1.24), ("A2", 0.5, 1.16)], amp=(0.185, 0.225), amp_curve="exp", accent_contrast=1.48, rubato=0.025, secco=True, send=0.11)

        goto(64.0)  # Bars 17-21: Interlocking Bartokian counter-hockets against Piano I
        for idx, (ch_s, grid, dyn) in enumerate([
            ("D2 A2 | Ab2 Eb3 | D2 G2", (3, 3, 2), (0.130, 0.160)), ("E2 B2 | Bb2 F3 | E2 A2", (2, 3, 3), (0.155, 0.185)),
            ("F2 C3 | B2 F3 | F2 Bb2", (3, 2, 3), (0.180, 0.210)), ("G2 D3 | C#2 G2 | A2 E3", (3, 3, 2), (0.200, 0.230)),
            ("Bb2 F3 | E2 B2 | A1 A2", (2, 2, 4), (0.220, 0.250)),
        ]):
            ccell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.36 + 0.025 * idx, rubato=0.025, pedal_window=(2.0 if idx in (1, 3) else 0.0), send=0.09, fundamentals=(F_D, F_A), blend=0.15 + 0.08 * idx)

        goto(84.0)
        for idx, (ch, mode, acc, pw, dyn) in enumerate([
            (ns("D2 A2 E3 G3"), "quartal_pulse", (0, 3, 6), 2.0, (0.115, 0.165)),
            ([D_P4 - 12, D_P5, D_P7, D_P9], "wide_arp", (0, 2, 5), 4.0, (0.145, 0.21)),
            ([D_P4 - 12, D_P7, D_P9, D_P11], "cross_16th", (0, 6, 12), 4.0, (0.175, 0.24)),
        ]):
            broken(ch, mode=mode, amp=dyn, amp_curve="exp", accents=acc, rubato=0.045, pedal_window=pw, send=0.17, fundamentals=(F_D, F_EB), blend=0.50 + 0.10 * idx)

        # Sec 2: Metamorfosi spettrale (Bars 25-32, b.96-128)
        goto(96.0)
        for idx, (ch, mode, acc, pw, dyn) in enumerate([
            ([EB_P4 - 12, EB_P7 - 12, EB_P9 - 12, EB_P11 - 12], "quartal_pulse", (0, 3, 6), 0.0, (0.12, 0.175)),
            (ns("D2 A2 E3 G#3"), "ligeti_weave", (0, 2, 5), 0.0, (0.135, 0.195)),
            ([EB_P4 - 12, EB_P9 - 12, EB_P11 - 12, EB_P13 - 12], "wide_arp", (0, 3, 6), 2.0, (0.135, 0.215)),
            (ns("A1 E2 B2 G3"), "cross_16th", (0, 6, 12), 2.0, (0.165, 0.245)),
        ]):
            broken(ch, mode=mode, amp=dyn, amp_curve="exp", accents=acc, rubato=(0.045 if pw > 0.0 else 0.025), secco=(pw == 0.0), pedal_window=pw, send=0.16 if pw > 0.0 else 0.10, fundamentals=(F_EB, F_D), blend=0.75 + 0.05 * idx)

        goto(112.0)
        for idx, (ch_s, grid, dyn) in enumerate([
            ("Eb2 Bb2 | D2 A2 | Eb2 Ab2", (3, 3, 2), (0.18, 0.215)),
            ("F2 C3 | E2 B2 | F2 Bb2", (2, 3, 3), (0.21, 0.25)),
            ("G2 D3 | F#2 C#3 | A2 E3", (3, 2, 3), (0.24, 0.28)),
        ]):
            cell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.38 + 0.03 * idx, rubato=0.03, pedal_window=(2.0 if idx == 2 else 0.0), send=0.09, fundamentals=(F_EB, F_A), blend=0.86 + 0.03 * idx)
        line([(ns("Ab2 Eb3"), 0.5, 1.44), ("Eb3", 0.5, 0.86), (ns("E2 B2"), 0.5, 1.46), ("B2", 0.5, 0.88), (ns("A1 E2"), 0.5, 1.48), (ns("A1 E2 A2"), 0.5, 1.56), (None, 1.0, 1.0)], amp=(0.27, 0.315), accent_contrast=1.75, secco=True, send=0.08, fundamentals=(F_EB, F_A), blend=0.95)

        # Sec 3: Danse de l'automate (Bars 33-56, b.128-224) — RESET #1 hocket -> surge
        goto(128.0)
        for idx, (ch_s, grid, funs, b_val, dyn) in enumerate([
            ("D2 A2 | Eb2 Bb2 | D2 G2", (3, 3, 2), (F_D, F_EB), 0.0, (0.065, 0.078)),
            ("E2 B2 | F2 C3 | E2 A2", (2, 3, 3), (F_E, F_FS), 0.0, (0.076, 0.094)),
            ("F2 C3 | Gb2 Db3 | F2 Bb2", (3, 2, 3), (F_F, F_EB), 0.0, (0.096, 0.118)),
            ("G2 D3 | Ab2 Eb3 | G2 C3", (3, 3, 2), (F_G, F_C), 0.0, (0.120, 0.148)),
            ("A2 E3 | Bb2 F3 | B2 F#3", (2, 2, 2, 2), (F_A, F_BB), (0.0, 0.28), (0.165, 0.210)),
            ("Bb2 F3 | A2 E3 | G2 D3", (3, 2, 3), (F_BB, F_A), (0.28, 0.50), (0.210, 0.250)),
            ("C3 G3 | B2 F#3 | A2 E3", (2, 3, 3), (F_C, F_FS), (0.50, 0.68), (0.245, 0.280)),
            ("D2 A2 | C2 G2 | B1 F2", (3, 3, 2), (F_D, F_C), (0.68, 0.80), (0.260, 0.210)),
            ("A1 E2 | B1 F2 | C2 F#2", (2, 3, 3), (F_A, F_EB), (0.80, 0.88), (0.190, 0.155)),
            ("E2 B2 | F2 C3 | E2 G#2", (3, 2, 3), (F_E, F_A), (0.88, 0.94), (0.170, 0.200)),
        ]):
            if idx < 4:
                hock(chs(ch_s), grid, amp=dyn, chord_accent=1.42 + 0.03 * idx, una_corda=(idx < 2), send=0.06, fundamentals=funs, blend=b_val)
            else:
                cell(chs(ch_s), grid, amp=dyn, chord_accent=1.38 + (0.06 if 4 <= idx <= 7 else 0.0), rubato=0.025, pedal_window=(2.0 if idx in (4, 7) else 0.0), send=0.09, fundamentals=funs, blend=b_val)

        goto(168.0)  # Bars 43-56: Descent, RESET #2 fugato bass & answer, unwinding stretto
        line([
            ("A2", 0.5, 1.16), ("E3", 0.5, 1.06), ("Eb3", 0.5, 1.10), ("B2", 0.5, 1.04), ("D3", 0.5, 1.14), ("A2", 0.5, 1.02), ("G2", 0.5, 1.08), ("C3", 0.5, 1.04),
            ("F#2", 0.5, 1.16), ("C#3", 0.5, 1.06), ("B2", 0.5, 1.12), ("F2", 0.5, 1.04), ("E2", 0.5, 1.14), ("B2", 0.5, 1.06), ("G2", 0.5, 1.14), ("A2", 0.5, 1.10),
        ], amp=(0.22, 0.115), accent_contrast=1.65, rubato=0.04, secco=True, pedal_bars=(0,), bar_pedal_window=2.0, send=0.10, fundamentals=(F_A, F_E), blend=(0.90, 0.0))

        goto(176.0)  # RESET #2 Fugato: sparse two-voice Bartokian bass commentary -> full broken drive
        line([
            (ns("A2 E3"), 0.5, 1.18), (None, 1.0, 1.0), ("B2", 0.5, 1.06), (None, 0.5, 1.0), (ns("D3 E3"), 0.5, 1.14), (None, 1.0, 1.0),
            (ns("F2 C3"), 0.5, 1.20), (None, 1.0, 1.0), ("G2", 0.5, 1.08), (None, 0.5, 1.0), (ns("B2 C3"), 0.5, 1.16), (None, 0.5, 1.0), ("E2", 0.5, 1.10),
        ], amp=(0.088, 0.128), accent_contrast=1.65, rubato=0.025, secco=True, send=0.08, fundamentals=(F_A, F_D), blend=0.0)
        for idx, (ch_s, mode, acc, b_val, dyn) in enumerate([
            ("D2 A2 E3 G3", "wide_arp", (0, 3, 6), (0.0, 0.28), (0.145, 0.185)), ("E2 B2 F3 A3", "synco_dyads", (0, 3, 6), (0.28, 0.52), (0.175, 0.215)),
        ]):
            pw = 2.0 if idx == 0 else 0.0
            broken(ns(ch_s), mode=mode, amp=dyn, accents=acc, rubato=0.025, secco=(pw == 0.0), pedal_window=pw, send=0.15 if pw > 0.0 else 0.10, fundamentals=(F_A, F_D), blend=b_val)

        goto(192.0)
        line([(shift(n, -7), d, a) for n, d, a in ANGULAR_SUBJECT], amp=[(0.0, 0.19), (0.45, 0.255), (0.80, 0.29), (1.0, 0.245)], accent_contrast=1.80, rubato=0.03, secco=True, pedal_bars=(1,), bar_pedal_window=2.0, send=0.10, fundamentals=(F_D,), blend=(0.56, 0.88))

        goto(208.0)
        line([
            ("D3", 0.5, 1.18), ("A2", 0.5, 1.06), ("Bb2", 0.5, 1.12), ("F2", 0.5, 1.06), ("G#2", 0.5, 1.14), ("D2", 0.5, 1.04), ("G2", 0.5, 1.10), ("C3", 0.5, 1.08),
            ("F2", 0.5, 1.10), ("C2", 0.5, 1.04), ("Eb2", 0.5, 1.06), ("Bb2", 0.5, 1.12), ("A2", 1.0, 1.02), ("D2", 1.0, 0.96),
            ("F#2", 1.5, 0.90), ("E2", 1.5, 0.86), ("D2", 2.0, 0.84), (ns("D2 A2"), 3.0, 0.80),
        ], amp=[(0.0, 0.235), (0.40, 0.185), (0.75, 0.12), (1.0, 0.085)], accent_contrast=1.55, rubato=0.07, rubato_shape="allargando", pedal=2.6, send=0.20, fundamentals=(F_D, F_C), blend=(0.88, 1.0))

        # Sec 4: Rift II — Parallel Spectra (Bars 57-66, b.224-264)
        goto(227.5); p_ch([D_P2, D_P4, D_P8], amp=0.105, dur=4.5, pedal=6.5, roll=0.16, una_corda=True, send=0.40, advance=False)
        goto(232.5); play_sympathetic_capture([D_P10, FS_P11, C_P9], beats=14.0, amp=0.052, pan=PIANO_II_PAN, attack=1.8, send=0.42, advance=False)
        goto(236.8); p_ch([FS_P2, FS_P5, FS_P8], amp=0.102, dur=4.5, pedal=6.2, roll=0.16, una_corda=True, send=0.42, advance=False)
        goto(243.2); p_ch([D_P4, C_P5, C_P7], amp=0.098, dur=4.5, pedal=6.0, roll=0.16, una_corda=True, send=0.42, advance=False)
        goto(256.0)
        line([
            ("D3", 1.0, 0.92), ("A2", 1.0, 0.94), ("Eb2", 0.5, 1.02), ("Bb2", 0.5, 1.00), ("A2", 0.5, 1.08), ("E2", 0.5, 1.04),
            ("G2", 0.5, 1.12), ("D3", 0.5, 1.10), ("A2", 0.5, 1.16), ("E2", 0.5, 1.18), (ns("D2 A2"), 0.5, 1.24), ("E2", 0.5, 1.16), (ns("A1 E2"), 0.5, 1.26), ("G2", 0.5, 1.18),
        ], amp=[(0.0, 0.10), (0.45, 0.185), (1.0, 0.295)], accent_contrast=1.75, rubato=0.045, rubato_shape="surge", secco=True, pedal_bars=(0,), bar_pedal_window=2.0, send=0.11, fundamentals=(F_D, F_FS), blend=(1.0, 0.15))

        # Sec 5: Recapitulation & Scherzo (Bars 67-94, b.264-376) — RESET #3 stretto canon
        goto(266.0)
        canon_low = [(shift(n, -12), d, a) for n, d, a in THEME_EXPOSITION[:-4]]
        line(canon_low[:30], amp=[(0.0, 0.24), (0.30, 0.18), (0.60, 0.265), (1.0, 0.28)], accent_contrast=1.75, rubato=0.03, rubato_shape="surge", secco=True, pedal_bars=(2,), bar_pedal_window=2.0, send=0.10, fundamentals=(F_D, F_EB), blend=0.0)
        line(canon_low[30:], amp=[(0.0, 0.26), (0.40, 0.195), (0.75, 0.285), (1.0, 0.315)], accent_contrast=1.75, rubato=0.035, rubato_shape="surge", secco=True, pedal_bars=(1,), bar_pedal_window=2.0, send=0.10, fundamentals=(F_D, F_EB), blend=(0.0, 0.88))

        goto(296.0)  # Bars 75-82: Rotating dual-fundamental broken-chord bass
        for idx, (ch_s, mode, acc, funs, dyn) in enumerate([
            ("F2 C3 G3 B3", "wide_arp", (0, 3, 6), (F_F, F_EB), (0.15, 0.245)),
            ("Ab1 Eb2 Bb2 D3", "wide_arp", (0, 2, 5), (F_EB, F_BB), (0.18, 0.28)),
            ("B1 F#2 C#3 E3", "quartal_pulse", (0, 3, 6), (F_FS, F_BB), (0.16, 0.27)),
            ("Eb2 Bb2 F3 A3", "wide_arp", (0, 3, 6), (F_EB, F_D), (0.205, 0.145)),
            ("D2 A2 E3 G3", "cross_16th", (0, 6, 12), (F_D, F_EB), (0.16, 0.22)),
            ("G1 D2 A2 C3", "ligeti_weave", (0, 3, 6), (F_G, F_FS), (0.205, 0.265)),
            ("A1 E2 B2 Eb3", "quartal_pulse", (0, 2, 5), (F_A, F_EB), (0.25, 0.305)),
            ("D2 A2 E3 G3", "synco_dyads", (0, 3, 6), (F_D, F_FS), (0.28, 0.335)),
        ]):
            pw = 2.0 if (idx < 4 or idx == 6) else 0.0
            broken(ns(ch_s), mode=mode, amp=dyn, amp_curve=("arch" if idx < 3 else ("linear" if idx == 3 else "exp")), accent_hi=1.40 + 0.02 * idx, accent_lo=0.75, rubato=(0.05 if idx < 4 else 0.03), rubato_shape=("cantabile" if idx < 4 else "surge"), accents=acc, secco=(pw == 0.0), pedal_window=pw, send=0.15 if pw > 0.0 else 0.10, fundamentals=funs, blend=0.84 + 0.015 * idx)

        goto(328.0)  # Bars 83-86: Interlocking Bartokian counter-hockets -> Bar 86 sfz cutoff & breath
        for idx, (ch_s, grid, dyn) in enumerate([
            ("D2 Ab2 | Eb2 Bb2 | D2 A2", (3, 2, 3), (0.210, 0.240)),
            ("E2 Bb2 | F2 C3 | E2 B2", (2, 3, 3), (0.230, 0.260)),
            ("F2 B2 | Gb2 Db3 | F2 C3", (3, 3, 2), (0.250, 0.280)),
        ]):
            ccell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.40 + 0.03 * idx, rubato=0.025, pedal_window=(2.0 if idx == 1 else 0.0), send=0.09, fundamentals=(F_EB, F_FS, F_A), blend=0.95)
        line([
            ("G2", 0.5, 0.80), (ns("G2 C#3"), 0.5, 1.46), ("Ab2", 0.5, 0.82), (ns("Ab2 Eb3"), 0.5, 1.50),
            (ns("A1 A2"), 0.5, 1.54), (ns("A1 E2 A2"), 0.5, 1.66), (None, 1.0, 1.0),
        ], amp=(0.270, 0.310), accent_contrast=1.75, secco=True, send=0.08, fundamentals=(F_EB, F_FS, F_A), blend=0.95)

        goto(344.0)  # RESET #4: hushed una-corda Bb-Lydian oasis
        for idx, (ch_s, mode, acc, b_val, pw, dyn) in enumerate([
            ("Bb1 F2 C3 E3", "wide_arp", (0, 4), 0.0, 4.0, (0.068, 0.102)), ("Eb2 Bb2 F3 A3", "wide_arp", (0, 4), 0.0, 4.0, (0.085, 0.125)),
            ("D2 A2 E3 G3", "wide_arp", (0, 3, 6), 0.0, 4.0, (0.098, 0.078)), ("A1 E2 B2 Eb3", "quartal_pulse", (0, 3, 6), (0.0, 0.74), 2.0, (0.125, 0.27)),
        ]):
            if idx < 3:
                # Hushed una-corda arpeggiated veil underneath the soloists
                c_n = [m(x) for x in ns(ch_s)]
                seq_u = [c_n[0], c_n[1], c_n[3], c_n[3] + 7, c_n[2], c_n[3], c_n[1], c_n[2]]
                line([(x, 0.5, 1.10 if i in acc else 0.82) for i, x in enumerate(seq_u)], amp=dyn, amp_curve=("arch" if idx < 2 else "linear"), accent_contrast=1.35, rubato=0.07, rubato_shape="cantabile", secco=False, pedal_window=pw, una_corda=True, send=0.20, fundamentals=(F_BB, F_EB), blend=b_val)
            else:
                broken(ns(ch_s), mode=mode, amp=dyn, amp_curve="exp", rubato=0.05, rubato_shape="surge", accents=acc, pedal_window=pw, send=0.18, fundamentals=(F_BB, F_EB), blend=b_val)

        goto(360.0)
        for idx, (ch_s, mode, acc, dyn) in enumerate([
            ("D2 A2 E3 G3", "cross_16th", (0, 6, 12), (0.175, 0.23)), ("Eb2 Bb2 F3 A3", "cross_16th", (0, 6, 12), (0.22, 0.275)),
            ("E2 B2 F#3 Bb3", "ligeti_weave", (0, 3, 6), (0.265, 0.32)), ("F2 C3 G3 B3", "quartal_pulse", (0, 2, 5), (0.305, 0.365)),
        ]):
            pw = 2.0 if idx == 2 else 0.0
            broken(ns(ch_s), mode=mode, amp=dyn, amp_curve="exp", accent_hi=1.40 + 0.025 * idx, accent_lo=0.76, rubato=0.035, rubato_shape="surge", accents=acc, secco=(pw == 0.0), pedal_window=pw, send=0.15 if pw > 0.0 else 0.09, fundamentals=(F_D, F_EB, F_FS), blend=0.78 + 0.06 * idx)

        # Sec 6: Meltdown Accelerando (Bars 95-116, b.376-464)
        goto(376.0)
        for idx, (ch_s, mode, acc, funs, dyn) in enumerate([
            ("D2 A2 E3 G3", "ligeti_weave", (0, 3, 6), (F_D, F_EB), (0.23, 0.285)),
            ("G1 D2 A2 C3", "quartal_pulse", (0, 2, 5), (F_G, F_FS), (0.245, 0.30)),
            ("C2 G2 D3 F3", "cross_16th", (0, 6, 12), (F_C, F_FS), (0.195, 0.265)),
            ("F1 C2 G2 B2", "ligeti_weave", (0, 3, 6), (F_F, F_EB), (0.235, 0.305)),
            ("Bb1 F2 C3 E3", "quartal_pulse", (0, 2, 5), (F_BB, F_A), (0.255, 0.32)),
            ("Eb2 Bb2 F3 A3", "cross_16th", (0, 6, 12), (F_EB, F_D), (0.27, 0.335)),
            ("E2 B2 F#3 Bb3", "synco_dyads", (0, 3, 6), (F_E, F_BB), (0.285, 0.35)),
            ("A1 E2 B2 G3", "cross_16th", (0, 6, 12), (F_A, F_EB), (0.30, 0.365)),
        ]):
            pw = 2.0 if idx in (1, 4, 6) else 0.0
            broken(ns(ch_s), mode=mode, amp=dyn, amp_curve="exp", accent_hi=1.40 + 0.015 * idx, accent_lo=0.75, rubato=0.035, rubato_shape="surge", accents=acc, secco=(pw == 0.0), pedal_window=pw, send=0.15 if pw > 0.0 else 0.09, fundamentals=funs, blend=min(1.0, 0.92 + 0.01 * idx))

        goto(408.0)  # Stage B — RESET #5 subito pp hocket -> interlocking counter-hocket surge (Bars 103-108)
        for idx, (ch_s, grid, b_val, dyn) in enumerate([
            ("D2 A2 | Ab2 Eb3 | D2 G#2", (3, 2, 3), 0.0, (0.074, 0.094)), ("E2 B2 | Bb2 F3 | E2 A#2", (2, 3, 3), 0.0, (0.100, 0.140)),
            ("F2 C3 | B2 F3 | F2 B2", (3, 3, 2), (0.0, 0.45), (0.185, 0.215)), ("G2 D3 | C#2 G2 | G2 C#3", (2, 2, 4), (0.45, 0.78), (0.200, 0.230)),
            ("A2 E3 | Eb2 Bb2 | A1 A2", (3, 2, 3), (0.78, 0.95), (0.210, 0.240)), ("Bb2 F3 | E2 B2 | A1 E2", (2, 3, 3), 1.0, (0.220, 0.250)),
        ]):
            if idx < 2:
                hock(chs(ch_s), grid, amp=dyn, chord_accent=1.46 + 0.04 * idx, una_corda=(idx == 0), send=0.06, fundamentals=(F_EB, F_C), blend=b_val)
            else:
                ccell(chs(ch_s), grid, amp=dyn, amp_curve="exp", chord_accent=1.36 + 0.025 * idx, rubato=0.035, pedal_window=(2.0 if idx in (3, 5) else 0.0), send=0.09, fundamentals=(F_EB, F_C), blend=b_val)

        goto(432.0)  # Stage C — Apex with accelerating Bartokian aksak hemiola & hair-trigger breath (Bars 109-115)
        aksak_maps_2 = {
            3: (0, 3, 6, 9, 12),
            4: (0, 3, 6, 8, 11, 14),
            5: (0, 3, 6, 8, 11, 14),
            6: (0, 2, 5, 7, 10, 12, 14),
        }
        for idx, (bar_s, dyn) in enumerate([
            ("D2 A2 E3 A2 D3 G2 E2 A2 C#2 G#2 D3 G2 A2 E2 D2 A1", (0.175, 0.215)),
            ("Eb2 Bb2 F3 Bb2 Eb3 A2 F2 Bb2 D2 A2 E3 A2 G2 D2 C2 G1", (0.22, 0.27)),
            ("A1 E2 B2 E2 A2 Eb3 G2 E2 F2 C3 G2 F2 E2 B2 A1 E2", (0.255, 0.30)),
            ("D2 A2 E3 G3 D3 A2 E2 D2 Eb2 Bb2 F3 A3 Eb3 Bb2 F2 Eb2", (0.28, 0.33)),
            ("E2 B2 F#3 A#3 E3 B2 F#2 E2 F2 C3 G3 B3 F3 C3 G2 F2", (0.275, 0.32)),
            ("Bb1 F2 C3 E2 A2 D2 G2 C2 Eb2 Bb2 F2 A2 D2 A2 E2 D2", (0.28, 0.32)),
            ("D2 A2 C#2 G#2 C2 G2 B1 F#2 Bb1 F2 A1 E2 G1 D2 A1 _", (0.29, 0.335)),
        ]):
            pw = 2.0 if idx == 1 else (0.0 if idx < 4 else (2.0 if idx < 6 else 0.0))
            pts = [None if x == "_" else x for x in ns(bar_s)]
            run16(pts, amp=dyn, amp_curve="exp", accent_hi=1.38 + 0.025 * idx, accent_lo=0.74 + 0.01 * idx, contour=0.28, rubato=(0.085 if idx == 6 else (0.055 if idx >= 4 else 0.04)), rubato_shape=("allargando" if idx == 6 else "surge"), secco=(pw == 0.0), pedal_window=pw, accent_steps=aksak_maps_2.get(idx), send=0.18 if pw > 0.0 else 0.09, fundamentals=(F_D, F_EB, F_A), blend=1.0)

        goto(460.0)
        sleep(0.050); p_ch(tune_item(ns("D1 D2 A2 E3"), (F_D, F_EB), 0.85), amp=0.27, dur=0.950, secco=True, roll=0.020, accent=1.44, bass_voicing=1.30, top_voicing=1.24, send=0.12, advance=True)
        sleep(0.055); p_ch(tune_item(ns("Eb1 Eb2 Bb2 F3"), (F_EB, F_D), 0.90), amp=0.32, dur=0.945, secco=True, roll=0.030, accent=1.50, bass_voicing=1.36, top_voicing=1.26, send=0.14, advance=True)
        sleep(0.075); p_ch(tune_item(ns("D1 D2 A2 E3"), (F_D,), 1.0), amp=0.345, dur=2.0, secco=False, pedal=6.5, roll=0.058, accent=1.56, bass_voicing=1.31, top_voicing=1.19, send=0.24, advance=True)

        # Sec 7: Coda (b.497-504)
        goto(497.0); p_one(EB_P7, amp=0.088, dur=4.5, pedal=5.5, una_corda=True, send=0.42)
        goto(499.0); play_sympathetic_capture([BB_P8, EB_P8, D_P8], beats=11.0, amp=0.046, pan=PIANO_II_PAN, attack=2.0, send=0.46, advance=False)


# --- 3. Organ (Wind-Choir Counterpoint & Untempered Flute Spectra) ---
def organ_thread():
    def org(ch, dur, amp, stop="positive", atk=0.015, rel=0.09, send=0.16, **kw):
        play_organ_chord(ch, dur=dur, amp=amp, stop=stop, attack=atk, release=rel, send=send, **kw)

    with concertante_organ_fx():
        goto(16.0)  # Sec 1 (b.16-96)
        for ch_s, d_on, d_rest in [("Bb3 D4 E4 A4", 0.45, 3.55), ("C4 D4 G4 Bb4", 0.45, 3.55), ("F3 A3 B3 E4", 0.55, 3.45), ("Eb3 G3 Bb3 D4", 0.55, 3.45)]:
            org(ns(ch_s), d_on, 0.155, rel=0.10); sleep(d_on + d_rest)
        goto(32.0)
        for ch_s in ("F4 G4 B4", "Eb4 G4 A4", "D4 G4 C5", "A3 D4 Eb4 G4"):
            org(ns(ch_s), 3.6, 0.135, "flute", atk=0.12, rel=0.22, send=0.22); sleep(4.0)
        goto(64.0)
        for idx, ch_s in enumerate(("D4 F4 A4", "E4 G4 Bb4", "F4 A4 C5", "G4 Bb4 D5", "A4 C#5 E5")):
            org(tune_item(ns(ch_s), (F_D,), 0.15 + 0.08 * idx), 0.50, 0.17, "principal", rel=0.10); sleep(4.0)
        goto(84.0)
        for ch in ([D_P4, D_P7, D_P9], [D_P4, D_P7, D_P11], [D_P4, D_P9, D_P12]):
            org(ch, 0.55, 0.16, rel=0.10); sleep(4.0)

        goto(96.0)  # Sec 2 (b.96-128)
        for ch, pv in [([D_P4, D_P7, D_P11], -0.18), ([EB_P4, EB_P7, EB_P11], +0.18), ([D_P4, D_P9, D_P13], -0.18), ([EB_P4, EB_P9, EB_P13], +0.18)]:
            org(ch, 0.50, 0.16, rel=0.10, pan=pv); sleep(2.0); org(ch, 0.40, 0.145, pan=pv); sleep(2.0)
        for idx_m, ch in enumerate(([D_P4, FS_P5, D_P11], [EB_P4, A_P7, EB_P11], [FS_P5, D_P11, FS_P11], [EB_P4, D_P12, FS_P11])):
            org(ch, 0.45, 0.17, "principal", rel=0.08); sleep(1.5)
            org(ch, 0.35 if idx_m == 3 else 0.40, 0.16, "principal", rel=0.07, send=0.15); sleep(2.5)

        goto(140.0)  # Sec 3 (b.140-228)
        for ch_s, b_val, a_o in [("D4 G4 A4", 0.0, 0.105), ("E4 A4 B4", 0.20, 0.135), ("F4 Bb4 C5", 0.42, 0.155), ("G4 C5 D5", 0.62, 0.170), ("F4 A4 D5", 0.76, 0.170), ("E4 A4 C5", 0.85, 0.155), ("B3 E4 G#4", 0.92, 0.160)]:
            tc = tune_item(ns(ch_s), (F_D, F_A), b_val)
            org(tc, 0.42, a_o, send=0.15); sleep(1.5); org(tc, 0.38, a_o * 0.94, send=0.15); sleep(2.5)
        goto(180.0)
        for idx, (n, d) in enumerate([("A3", 2.0), ("Eb3", 1.0), ("E3", 1.0), ("B3", 2.0), ("G3", 2.0), ("D3", 2.0), ("A3", 2.0), ("G3", 1.5), ("C4", 0.5), ("F#3", 2.0), ("Bb3", 2.0), ("E3", 2.0), ("A3", 2.0), ("Eb3", 2.0), ("D3", 2.0), ("G3", 2.0), ("E3", 2.0), ("D3", 4.0)]):
            play_organ(tune_pitch(n, (F_A, F_D), 0.0 if idx < 3 else min(0.88, 0.15 * (idx - 2))), dur=d * 0.85, amp=0.145, stop="positive", attack=0.02, release=0.14, send=0.18); sleep(d)
        goto(214.0); org(ns("D3 A3"), 14.0, 0.12, "flute", atk=1.8, rel=3.2, send=0.36)

        # Sec 4: Rift II (b.220-259) — breathing dynamic arch on b.227 & b.235
        for b_pos, ch, dur, amp, rel, pv in [
            (220.0, [D_P7, D_P11], 22.0, 0.125, 3.4, -0.35),
            (227.0, [FS_P5, FS_P7, FS_P11], 24.0, [(0.0, 0.025), (6.0, 0.045), (12.0, 0.155), (18.5, 0.095), (24.0, 0.030)], 3.4, +0.05),
            (235.0, [C_P7, C_P9], 24.0, [(0.0, 0.030), (5.5, 0.145), (12.0, 0.115), (18.5, 0.055), (24.0, 0.030)], 3.6, +0.38),
        ]:
            goto(b_pos); org(ch, dur, amp, "flute", atk=3.2, rel=rel, pan=pv, send=0.46)

        goto(260.0)  # Sec 5: Recapitulation & Scherzo (b.260-356)
        org(ns("A3 C#4 E4"), 3.4, 0.135, atk=0.35, rel=0.30, send=0.18); sleep(4.0)
        for ch_s in ("D4 A4", "Eb4 A4", "G3 Bb3 D4", "D4 F4 A4", "Bb3 F4", "C4 G4", "F3 A3 C4", "C4 E4 Bb4"):
            org(ns(ch_s), 1.6, 0.155, atk=0.02, rel=0.12); sleep(2.0)
        goto(328.025)
        for idx_o, ch_s in enumerate(("D3 F3 Ab3 C4", "E3 G3 Bb3 D4", "F3 Ab3 B3 D4", "A2 C#3 G3 A3")):
            c = ns(ch_s)
            org(c, 0.45, 0.175, "full"); sleep(2.0); org(c, 0.40, 0.165, "full"); sleep(1.95 if idx_o == 3 else 2.0)
        goto(344.15); org(ns("Bb2 F3 D4"), 7.5, 0.082, "flute", atk=1.2, rel=1.4, send=0.38)
        goto(352.0); org(ns("D3 A3 E4"), 4.0, 0.080, "flute", atk=1.0, rel=1.2, send=0.38)

        goto(368.0)  # Sec 6: Meltdown Accelerando (b.368-464)
        for ch_s in ("E3 G3 Bb3 C#4", "D3 F3 A3 C#4"):
            c = ns(ch_s)
            org(c, 0.45, 0.16, "principal"); sleep(2.0); org(c, 0.40, 0.165, "principal"); sleep(2.0)
        for idx_s6, ch_s in enumerate(("D3 F3 A3 D4", "G3 Bb3 D4 G4", "C3 Eb3 G3 C4", "F3 Ab3 C4 F4", "Bb2 D3 F3 Ab3", "Eb3 G3 Bb3 Eb4", "E3 G3 Bb3 Db4", "A2 C#3 E3 G3", "D3 F3 Ab3", "E3 G3 Bb3", "F3 A3 B3", "G3 Bb3 C#4", "A3 C#4 E4", "Bb3 D4 F4")):
            c = ns(ch_s)
            if idx_s6 == 8:  # Bar 103 (b.408-412): true tacet for RESET #5 subito pp hocket
                sleep(4.0)
            elif idx_s6 == 9:  # Bar 104 (b.412-416): hushed flute whisper-crescendo coiling into Bar 105
                org(c, 3.6, [(0.0, 0.028), (3.5, 0.105)], "flute", atk=0.9, rel=0.22, send=0.28); sleep(4.0)
            elif idx_s6 == 12:  # Bar 107 (b.424): micro-staggered downbeat
                sleep(0.025); org(c, 0.45, 0.175, "full"); sleep(1.475); org(c, 0.40, 0.17, "full"); sleep(2.5)
            else:
                org(c, 0.45, 0.175, "full"); sleep(1.5); org(c, 0.40, 0.17, "full"); sleep(2.5)
        goto(432.0); org([D_P11, EB_P11], 27.15, 0.135, "flute", atk=3.5, rel=0.20, pan=-0.22, send=0.40)
        goto(440.0); org([FS_P11, A_P11], 19.15, 0.13, "flute", atk=3.5, rel=0.20, pan=+0.22, send=0.40)
        goto(460.0); org(ns("D2 D3 A3 D4 F4"), 0.55, 0.19, "full", rel=0.12, send=0.18); sleep(1.0)
        org(ns("Eb2 Eb3 Bb3 Eb4 G4"), 0.55, 0.195, "full", rel=0.12, send=0.18); sleep(1.0)
        org(ns("D2 D3 A3 D4"), 2.5, 0.19, "full", rel=2.2, send=0.28)

        # Sec 7: Coda (b.466-504)
        for b_pos, ch, dur, amp, atk, pv, snd in [(466.0, [D_P7, D_P11], 24.0, 0.12, 3.5, -0.30, 0.48), (474.0, [EB_P7, BB_P13], 26.0, 0.115, 3.5, +0.30, 0.48), (496.0, [D_P11, EB_P14, BB_P13], 14.0, 0.105, 2.5, 0.0, 0.50)]:
            goto(b_pos); org(ch, dur, amp, "flute", atk=atk, rel=4.5, pan=pv, send=snd)


# --- 4. Vibraphone, Chimes & Bells ---
def vibraphone_bells_thread():
    mal = play_bartok_mallet
    def bvib(note, amp, dur, pan, send):
        play_vibraphone(note, amp=amp, dur=dur, bowed=True, pan=pan, send=send)

    with bartok_mallet_bells_fx():
        # Sec 1 (b.32-84)
        for b_off, note in [(0.0, "F5"), (2.0, "C6"), (6.0, "G5"), (10.0, "Bb5"), (16.0, "Bb5"), (20.0, "D6"), (24.0, "E6"), (28.0, "C#6")]:
            goto(32.0 + b_off); play_vibraphone(note, amp=0.145, dur=0.9, vel="mf", pan=+0.22, send=0.16)
        for idx, (n_ch, b_mal, m_s, b_v) in enumerate([("D5", 67.0, "A5 C6", 0.15), ("E5", 70.5, "B5 D6", 0.23), ("F5", 74.5, "C6 Eb6", 0.31), ("G5", 79.0, "A5 E6", 0.39), ("A5", 82.0, "A5 G6", 0.47)]):
            goto(64.045 + 4.0 * idx); play_cold_chime(tune_pitch(n_ch, (F_D,), 0.15 + 0.08 * idx), amp=0.18, dur=1.8, pan=+0.24, send=0.18)
            goto(b_mal); mal(tune_item(ns(m_s), (F_D,), b_v), amp=0.138 + 0.004 * idx, dur=0.30, pan=-0.16 if idx % 2 == 0 else +0.18)

        # Sec 2 (b.88-126)
        for b_abs, note, pv, is_stac in [
            (88.0, D_P11, -0.24, False), (92.0, D_P13, +0.24, False), (96.0, D_P14, -0.24, False), (100.0, EB_P11, +0.24, False),
            (104.0, D_P11 + 12, -0.22, False), (108.0, EB_P13, +0.22, False), (112.0, FS_P11, -0.24, False), (115.0, D_P15, +0.18, True),
            (116.0, A_P11, +0.24, False), (119.0, EB_P14, -0.18, True), (120.0, D_P14, -0.24, False), (123.5, FS_P12, +0.18, True),
            (124.0, EB_P14, +0.24, False), (126.0, A_P11, -0.18, True),
        ]:
            goto(b_abs)
            if is_stac:
                mal(note, amp=0.142, dur=0.28, pan=pv)
            else:
                play_vibraphone(note, amp=0.15, dur=1.1, vel="mf", pan=pv, send=0.18)

        # Sec 3 (b.131-216)
        for b_abs, ch_s, funs, b_v, pv, a_m, s_m in [
            (131.0, "D5 G5", (F_A, F_D), 0.0, +0.16, 0.072, 0.06), (134.5, "E5 A5", (F_E, F_F), 0.0, -0.16, 0.080, 0.06),
            (138.5, "F5 Bb5", (F_F, F_C), 0.0, +0.18, 0.090, 0.06), (143.0, "G5 C6", (F_D, F_G), 0.0, -0.16, 0.105, 0.06),
            (147.0, "A5 B5", (F_A, F_E), 0.22, +0.18, 0.146, 0.08), (150.5, "C6 D6", (F_F, F_BB), 0.44, -0.16, 0.150, 0.08),
            (154.5, "A5 C#6", (F_G, F_FS), 0.62, +0.18, 0.150, 0.08), (159.0, "G#5 B5", (F_D, F_EB), 0.78, -0.16, 0.140, 0.08),
        ]:
            goto(b_abs); mal(tune_item(ns(ch_s), funs, b_v), amp=a_m, dur=0.28, pan=pv, send=s_m)
        goto(160.0); bvib(EB_P11, 0.095, 7.0, +0.30, 0.44)
        for b_off, n, is_stac in [
            (0.0, "A5", False), (2.0, "E5", False), (5.5, ns("G5 F#5"), True), (8.0, "E5", False), (11.0, ns("Ab5 G5"), True),
            (14.0, "A5", False), (16.0, "D5", False), (18.0, "A5", False), (21.5, ns("Bb5 Eb6"), True), (24.0, "A5", False),
            (27.5, ns("F#5 C6"), True), (30.0, "D5", False), (32.0, "D5", False), (36.0, "A5", False), (40.0, "F#5", False),
        ]:
            goto(176.0 + b_off)
            if is_stac:
                mal(n, amp=0.135, dur=0.28, pan=-0.16)
            else:
                play_vibraphone(n, amp=0.145, dur=0.9, vel="mf", pan=+0.20, send=0.16)

        # Sec 4: Rift II (b.219-264)
        goto(219.0); bvib(FS_P11, 0.11, 11.0, +0.30, 0.46)
        goto(223.0); play_spectral_bell(f0=F_FS, partial_p=7.0, amp=0.155, dur=9.0, pan=+0.32, send=0.46)
        goto(230.0); bvib([D_P11, C_P7], 0.13, 16.0, -0.28, 0.48)
        goto(245.0); bvib([C_P9, FS_P13], 0.12, 18.0, +0.28, 0.48)
        goto(254.0); play_hand_chime([D_P15, C_P11], amp=0.105, dur=11.0, pan=-0.10, send=0.48)

        # Sec 5: Recapitulation & Scherzo (b.264-376)
        for b_abs, ch_s, b_v, pv, a_m in [
            (265.25, "A5 D6", 0.0, +0.16, 0.142), (267.00, "F5 C6", 0.0, -0.16, 0.138), (269.25, "Bb5 Eb6", 0.0, +0.18, 0.144), (270.50, "G5 A5", 0.0, -0.16, 0.136),
            (273.25, "D6 G6", 0.0, +0.18, 0.146), (275.00, "Bb5 F6", 0.0, -0.16, 0.140), (277.50, "D5 A5", 0.0, +0.16, 0.138), (278.50, "Ab5 D6", 0.0, -0.18, 0.148),
            (281.25, "Bb5 F6", 0.12, +0.18, 0.144), (282.50, "A5 E6", 0.24, -0.16, 0.148), (285.50, "G5 D6", 0.38, +0.16, 0.140), (287.50, "G5 C6", 0.50, -0.18, 0.146),
            (289.50, "B5 E6", 0.62, +0.18, 0.148), (291.00, "A5 D6", 0.70, -0.16, 0.142), (293.00, "Bb5 F6", 0.78, +0.18, 0.150), (295.00, "Eb5 Bb5", 0.84, -0.16, 0.152),
        ]:
            goto(b_abs); mal(tune_item(ns(ch_s), (F_D, F_A), b_v), amp=a_m, dur=0.28, pan=pv)
        for b_abs, ch_s, funs, pv in [(297.5, "G5 C6", (F_F, F_C), +0.18), (299.0, "A5 E6", (F_F, F_C), -0.16), (301.0, "Bb5 Eb6", (F_EB, F_BB), +0.18), (303.0, "C6 G6", (F_EB, F_BB), -0.16), (305.5, "C#6 F#6", (F_FS, F_BB), +0.18), (307.0, "E5 B5", (F_FS, F_BB), -0.16)]:
            goto(b_abs); mal(tune_item(ns(ch_s), funs, 0.86), amp=0.142, dur=0.28, pan=pv)
        goto(310.0); bvib([FS_P11, C_P9], 0.095, 7.0, -0.28, 0.44)
        for b_abs, ch_s, funs, pv in [(317.5, "A5 D6", (F_D, F_A), +0.18), (319.0, "G5 C6", (F_D, F_A), -0.16), (321.5, "A5 F6", (F_G, F_D), +0.18), (323.0, "Bb5 D6", (F_G, F_D), -0.16), (325.5, "A5 E6", (F_A, F_FS), +0.18), (327.0, "G5 D6", (F_D, F_EB), -0.16)]:
            goto(b_abs); mal(tune_item(ns(ch_s), funs, 0.92), amp=0.146, dur=0.28, pan=pv)
        goto(328.055); play_iron_tower_bell("D3", amp=0.21, dur=3.5, pan=+0.24, send=0.20)
        goto(329.5); mal(tune_item(ns("Eb5 Bb5"), (F_D, F_EB, F_FS), 0.95), amp=0.148, dur=0.30, pan=-0.18)
        goto(333.0); mal(tune_item(ns("F5 C6"), (F_D, F_EB, F_FS), 0.95), amp=0.150, dur=0.30, pan=+0.18)
        goto(336.055); play_iron_tower_bell("F3", amp=0.21, dur=3.5, pan=-0.24, send=0.20)
        goto(337.5); mal(tune_item(ns("Gb5 Db6"), (F_D, F_EB, F_FS), 0.95), amp=0.152, dur=0.30, pan=+0.18)
        goto(341.0); mal(tune_item(ns("Ab5 Eb6"), (F_D, F_EB, F_FS), 0.95), amp=0.154, dur=0.30, pan=-0.18)
        for b_abs, ch_s, pv in [(361.5, "A5 D6", -0.16), (365.5, "B5 Eb6", +0.18), (369.5, "C#6 F#6", -0.16)]:
            goto(b_abs); mal(tune_item(ns(ch_s), (F_D, F_EB, F_A), 0.88), amp=0.144, dur=0.28, pan=pv)

        # Sec 6: Meltdown Accelerando (b.372-464)
        goto(372.045); play_cold_chime("A4", amp=0.185, dur=2.4, pan=+0.25, send=0.20)
        goto(374.5); mal(tune_item(ns("D6 G6"), (F_D, F_EB, F_A), 0.96), amp=0.150, dur=0.28, pan=+0.18)
        for idx_c, n_c in enumerate(("D4", "G4", "C4", "F4"), start=1):
            goto(372.045 + 8.0 * idx_c); play_cold_chime(n_c, amp=0.185, dur=2.4, pan=(+0.25 if idx_c % 2 == 0 else -0.25), send=0.20)
        goto(409.5); mal(ns("Ab5 Eb6"), amp=0.072, dur=0.24, pan=-0.16, send=0.06)
        goto(413.0); mal(ns("Bb5 F6"), amp=0.082, dur=0.24, pan=+0.18, send=0.06)
        goto(416.045); play_cold_chime("Bb4", amp=0.185, dur=2.4, pan=-0.25, send=0.20)
        goto(417.5); mal(tune_item(ns("B5 G6"), (F_D, F_FS), 0.35), amp=0.140, dur=0.28, pan=-0.16)
        goto(421.0); mal(tune_item(ns("G5 D6"), (F_D, F_FS), 0.65), amp=0.144, dur=0.28, pan=+0.18)
        goto(424.0); bvib(D_P11, 0.12, 20.0, -0.30, 0.42)
        goto(425.5); mal(tune_item(ns("A5 E6"), (F_D, F_FS), 0.88), amp=0.146, dur=0.28, pan=-0.16)
        goto(429.0); mal(tune_item(ns("A5 G6"), (F_D, F_FS), 1.0), amp=0.148, dur=0.28, pan=+0.18)
        goto(436.0); play_vibraphone([EB_P11, FS_P13], amp=0.14, dur=23.15, bowed=True, pan=+0.24, release=0.20, send=0.42)
        goto(448.0); play_vibraphone(A_P11, amp=0.13, dur=11.15, bowed=True, pan=-0.14, release=0.20, send=0.44)
        goto(461.0); play_iron_tower_bell("Eb3", amp=0.21, dur=1.2, pan=-0.26, send=0.20)
        goto(462.0); play_iron_tower_bell("D3", amp=0.25, dur=5.5, pan=0.0, send=0.26)

        # Sec 7: Coda (b.466-504)
        goto(466.0); bvib([D_P11, EB_P14], 0.125, 18.0, -0.28, 0.48)
        goto(476.0); bvib([BB_P13, D_P15], 0.12, 18.0, +0.28, 0.48)
        goto(496.0); play_hand_chime([D_P11, EB_P11], amp=0.105, dur=9.0, pan=0.0, send=0.50)


# --- 5. Percussion Low (Timpani, Gran Cassa, Tam-Tam) ---
def percussion_low_thread():
    def timp(n, amp, dur=0.8, pan=-0.16, send=0.14):
        play_timpani(n, amp=amp, dur=dur, pan=pan, send=send)
    def bd(amp, dur=0.7, style="hit", send=0.14):
        play_bass_drum(amp=amp, style=style, dur=dur, pan=-0.08, send=send)

    with bartok_perc_low_fx():
        goto(0.0)  # Sec 1 (b.0-32, b.64-84)
        for n1, n2 in [("D2", "A2"), ("Eb2", "A2"), ("G2", "D2"), ("D2", "A2"), ("Bb2", "F2"), ("C2", "G2"), ("F2", "C2"), ("C2", "G2")]:
            timp(n1, 0.26, 1.1); sleep(1.5); timp(n2, 0.22, 0.85); sleep(1.5); timp(n1, 0.24, 0.75); sleep(1.0)
        goto(64.0)
        for n1, n2 in [("D2", "Ab2"), ("E2", "Bb2"), ("F2", "B2"), ("G2", "C#2"), ("Bb2", "A2")]:
            timp(n1, 0.31, 1.0); bd(0.27, 0.8); sleep(1.5); timp(n2, 0.29, 0.9); sleep(1.5); timp(n1, 0.30, 0.8); sleep(1.0)

        goto(84.0)  # Sec 2 (b.84-127, Guillotine cut at b.126.5) + Bartok pedal glissando
        for idx_t2, (n1, n2) in enumerate([("D2", "A2"), ("D2", "A2"), ("D2", "Eb2"), ("Eb2", "D2"), ("D2", "A2"), ("Eb2", "A2"), ("A2", "E2"), ("Eb2", "D2"), ("F2", "E2"), ("G2", "A2"), ("Ab2", "E2")]):
            if idx_t2 == 1:
                play_timpani_gliss("D2", "F2", dur=7.2, amp=[(0.0, 0.08), (4.5, 0.19), (7.0, 0.24)], hold_frac=0.28, pan=-0.16, send=0.20)
            if idx_t2 == 10:
                play_timpani_gliss("Ab2", "A2", dur=2.65, amp=[(0.0, 0.18), (2.45, 0.34)], hold_frac=0.15, pan=-0.16, release=0.12, send=0.16)
                sleep(4.0)
                continue
            timp(n1, 0.29, 0.85); sleep(1.5); timp(n2, 0.26, 0.8, send=0.13); sleep(1.5)
            timp(n1, 0.27, 0.8)
            sleep(1.0)

        goto(142.5); timp("D2", 0.17, 0.7, send=0.12)  # Sec 3 (b.142.5-222)
        goto(144.0)
        for idx, (n1, n2, (d_a, d_b, d_c)) in enumerate([("A2", "Bb2", (1.0, 2.0, 1.0)), ("Bb2", "A2", (1.5, 1.0, 1.5)), ("C2", "B2", (1.0, 1.5, 1.5)), ("D2", "C2", (1.5, 1.5, 1.0)), ("A2", "B2", (1.0, 1.5, 1.5)), ("E2", "F2", (1.5, 1.0, 1.5))]):
            t_amp = 0.24 + 0.018 * min(idx, 4)
            timp(n1, t_amp, 0.85); bd(t_amp * 0.86, 0.8); sleep(d_a); timp(n2, t_amp * 0.92, 0.75); sleep(d_b); timp(n1, t_amp * 0.95, 0.75); sleep(d_c)
        goto(208.0)
        for n in ("D2", "A2", "D2", "A2"):
            timp(n, 0.28, 1.0); sleep(2.0)
        play_timpani_gliss("A2", "F2", dur=6.0, amp=[(0.0, 0.23), (5.5, 0.07)], hold_frac=0.22, pan=-0.16, send=0.24, advance=True)

        # Sec 4: Rift II (b.226-264) — bronze scrapes, tam-tam roll & Bartokian pedal-timpani glissandi
        goto(226.0); play_tam_tam(amp=0.155, style="scrape_2", dur=12.0, pan=-0.18, send=0.44)
        goto(234.0); play_timpani_gliss("F#2", "D2", dur=8.2, amp=[(0.0, 0.05), (3.2, 0.24), (8.0, 0.08)], hold_frac=0.22, pan=-0.20, release=1.4, send=0.34)
        goto(234.5); play_tam_tam(amp=[(0.0, 0.06), (5.5, 0.22), (10.5, 0.08)], style="roll_med", dur=10.5, pan=+0.22, send=0.44)
        goto(244.0); play_tam_tam(amp=0.165, style="scrape_1", dur=8.5, pan=+0.18, send=0.44)
        goto(256.0); play_timpani_gliss("D2", "Ab2", dur=7.8, amp=[(0.0, 0.12), (4.0, 0.26), (7.5, 0.42)], hold_frac=0.14, pan=-0.16, release=0.30, send=0.18, advance=True)

        goto(264.0)  # Sec 5: Recapitulation & Scherzo (b.264-376)
        for idx_r, (n1, n2, n3) in enumerate([("D2", "A2", "F2"), ("Eb2", "Bb2", "A2"), ("G2", "D2", "Bb2"), ("D2", "Ab2", "G2"), ("Bb2", "F2", "C2"), ("C2", "G2", "Bb2"), ("F2", "C2", "A2"), ("Eb2", "Bb2", "E2")]):
            timp(n1, 0.27, 0.90, send=0.13); sleep(2.0 if idx_r % 2 == 0 else 1.5)
            timp(n2, 0.24, 0.75, pan=-0.14, send=0.13); sleep(1.5); timp(n3, 0.22, 0.65, pan=-0.18, send=0.13); sleep(0.5 if idx_r % 2 == 0 else 1.0)
        goto(296.0)
        for idx_d, (n1, n2, funs) in enumerate([("F2", "C2", (F_F, F_EB)), ("Ab2", "Eb2", (F_EB, F_BB)), ("B2", "F#2", (F_FS, F_BB)), ("Eb2", "Bb2", (F_EB, F_D)), ("D2", "A2", (F_D, F_EB)), ("G2", "D2", (F_G, F_FS)), ("A2", "E2", (F_A, F_EB)), ("D2", "A2", (F_D, F_FS))]):
            if idx_d == 3:
                timp(tune_pitch(n1, funs, 0.86), 0.21, 1.1, send=0.16); sleep(4.0)
            else:
                a_t = 0.23 + 0.008 * idx_d
                timp(tune_pitch(n1, funs, 0.86), a_t, 0.80, send=0.13); sleep(1.5); timp(tune_pitch(n2, funs, 0.86), a_t * 0.88, 0.75, pan=-0.14, send=0.13); sleep(2.5)
        goto(328.0)
        for idx_p, (n1, n2) in enumerate([("D2", "Eb2"), ("E2", "F2"), ("F2", "Gb2"), ("G2", "A2")]):
            if idx_p == 3:
                timp(n1, 0.35); bd(0.33); sleep(1.5); timp(n2, 0.33); sleep(1.0); timp(n2, 0.36, 0.45); bd(0.34, 0.45); sleep(1.5)
            else:
                timp(n1, 0.35); bd(0.33); sleep(1.5); timp(n2, 0.33); sleep(1.5); timp(n1, 0.34); sleep(1.0)
        goto(368.0); play_timpani_gliss("G2", "Bb2", dur=7.8, amp=[(0.0, 0.13), (4.5, 0.25), (7.5, 0.35)], hold_frac=0.22, pan=-0.16, send=0.16, advance=True)

        goto(376.0)  # Sec 6: Meltdown Accelerando (b.376-464)
        reset5_grids = [(1.5, 1.0, 1.5), (1.0, 1.5, 1.5), (1.5, 1.5, 1.0), (1.0, 1.0, 2.0), (1.5, 1.0, 1.5), (1.0, 1.5, 1.5)]
        for bar_i, n_root in enumerate(ns("D2 G2 C2 F2 Bb2 Eb2 E2 A2 D2 E2 F2 G2 A2 Bb2 D2 Eb2 A2 D2 E2 G2 D2")):
            if bar_i == 19:  # Bars 114-115 (b.452-459.35): tritone pedal gliss + true looped gran cassa storm into air-gap
                play_timpani_gliss("D2", "Ab2", dur=7.25, amp=[(0.0, 0.19), (4.5, 0.31), (7.1, 0.39)], hold_frac=0.14, pan=-0.16, release=0.10, send=0.18)
                play_bass_drum(amp=[(0.0, 0.13), (4.5, 0.25), (7.1, 0.35)], style="roll", vel="f", dur=7.25, release=0.08, pan=-0.08, send=0.18)
            if 8 <= bar_i <= 13:
                r_idx = bar_i - 8
                d1, d2, d3 = reset5_grids[r_idx]
                if r_idx < 2:
                    a_r = 0.13 + 0.025 * r_idx
                    timp(n_root, a_r, 0.55, send=0.10); sleep(d1 + d2); timp(n_root, a_r * 0.92, 0.50, send=0.10); sleep(d3)
                else:
                    a_r = 0.22 + 0.016 * r_idx
                    timp(n_root, a_r, 0.75, send=0.13)
                    if r_idx >= 3:
                        bd(0.22 + 0.025 * (r_idx - 3))
                    sleep(d1); timp("A2", a_r * 0.92, 0.7, send=0.13); sleep(d2)
                    timp(n_root, a_r * 0.96, 0.7, send=0.13); sleep(d3)
            else:
                timp(n_root, 0.33); bd(0.31); sleep(1.5 if bar_i % 2 == 0 else 2.0)
                timp("A2" if n_root != "A2" else "E2", 0.31); sleep(1.5 if bar_i % 2 == 0 else 1.0)
                if bar_i < 20:
                    timp(n_root, 0.32, 0.7)
                    if bar_i >= 14:
                        bd(0.29, 0.6)
                sleep(1.0)
        goto(460.025)
        timp("D2", 0.35, 0.9); bd(0.34, 0.9, "deep"); sleep(1.0); timp("Eb2", 0.34, 0.9); sleep(1.0)
        timp("D2", 0.36, 3.0, send=0.22); bd(0.35, 3.0, "deep", send=0.22); play_tam_tam(amp=0.19, style="hit", vel="mf", dur=3.8, release=1.4, pan=+0.18, send=0.26)

        goto(464.5); play_tam_tam(amp=0.145, style="hit", vel="p", dur=16.0, pan=+0.15, send=0.44)  # Sec 7


# --- 6. Percussion High (Slit-Drum, Frame-Drum, Tabor/Snare, Cymbal, Iron) ---
def percussion_high_thread():
    def snare(amp, style="snare", pan=-0.24):
        play_rope_snare(amp=amp, style=style, pan=pan, send=0.07)
    def wood(amp, style, pan=+0.20):
        play_wood_perc(amp=amp, style=style, pan=pan, send=0.06)
    def frame(amp, style, pan=-0.18, send=0.07):
        play_frame_drum(amp=amp, style=style, size="small", pan=pan, send=send)
    def iron(amp, style, pan=+0.26, send=0.07, **kw):
        play_iron_perc(amp=amp, style=style, pan=pan, send=send, **kw)
    def cym(amp, style, pan=+0.26, send=0.16, **kw):
        play_cymbal(amp=amp, style=style, pan=pan, send=send, **kw)
    def ruff(target_beat: float, amp: float = 0.16, style: str = "snare", pan: float = -0.24):
        """Crisp Bartokian 16th-note double-grace snare ruff launching into `target_beat`."""
        goto(target_beat - 0.25); snare(amp * 0.62, style, pan=pan); sleep(0.125); snare(amp * 0.82, style, pan=pan)

    with bartok_perc_high_fx():
        goto(0.0)  # Sec 1 (b.0-32, b.64-84)
        for bar_i in range(8):
            if bar_i in (2, 6):
                cym(0.125, "bell", vel="pp"); frame(0.14, "muted", pan=-0.20); sleep(1.5)
                wood(0.13, "slit_hi"); sleep(1.5); wood(0.12, "slit_lo", pan=-0.18); sleep(1.0)
            else:
                wood(0.16, "slit_hi" if bar_i % 2 == 0 else "slit_lo"); sleep(1.5)
                snare(0.15, "tabor"); sleep(1.5); frame(0.15, "hand"); wood(0.14, "claves_hi", pan=+0.22); sleep(1.0)
        ruff(64.0, 0.18)
        goto(64.0)
        for idx_s, (d1, d2, d3) in enumerate([(1.5, 1.5, 1.0), (1.0, 1.5, 1.5), (1.5, 1.0, 1.5), (1.5, 1.5, 1.0), (1.0, 1.0, 2.0)]):
            snare(0.20 + 0.01 * idx_s); iron(0.14, "triangle_muted", pan=+0.28); sleep(d1)
            wood(0.18, "slit_hi", pan=+0.18); sleep(d2)
            snare(0.21 + 0.01 * idx_s, "field", pan=-0.22); iron(0.15, "brake" if idx_s < 3 else "anvil", send=0.09, vel="p"); sleep(d3)

        goto(84.0)  # Sec 2 (b.84-127, Guillotine cut at b.127.0) + bowed cymbal halo
        for bar_i in range(11):
            if bar_i == 3:
                cym(0.12, "bow_1", pan=-0.26, send=0.42, dur=8.0)
            if bar_i in (3, 7, 9):
                cym(0.135, "bell", vel="mf")
            wood(0.16, "slit_lo" if bar_i % 2 else "woodblock_lo", pan=+0.18); sleep(1.5 if bar_i % 2 == 0 else 1.0)
            snare(0.18, "tabor" if bar_i < 5 else "snare"); sleep(1.0 if bar_i % 2 == 0 else 1.5)
            wood(0.15, "claves_hi", pan=+0.22); sleep(0.5)
            if bar_i < 10:
                snare(0.19, "field", pan=-0.22)
            sleep(1.0)

        goto(128.0)  # Sec 3 (b.128-216)
        for h_i, (d1, d2) in enumerate([(1.5, 2.5), (1.0, 3.0), (1.5, 2.5), (1.5, 2.25)]):
            wood(0.072 + 0.008 * h_i, "claves_lo", pan=-0.22); sleep(d1); wood(0.076 + 0.008 * h_i, "woodblock"); sleep(d2)
        ruff(144.0, 0.16)
        goto(144.0)
        for k_s, (d1, d2, d3) in enumerate([(1.0, 1.0, 2.0), (1.5, 1.0, 1.5), (1.0, 1.5, 1.5), (1.5, 1.5, 1.0), (1.0, 1.5, 1.5), (1.5, 1.0, 1.5)]):
            snare(0.175 + 0.012 * min(k_s, 4)); wood(0.155, "slit_hi" if k_s % 2 == 0 else "claves_hi"); sleep(d1)
            frame(0.15, "hand"); sleep(d2); iron(0.145, "brake" if k_s % 2 == 0 else "triangle_muted", vel="p"); sleep(d3)
        goto(176.0)
        for bar_i in range(10):
            wood(0.13, "slit_hi" if bar_i % 2 == 0 else "woodblock_lo", pan=+0.18); sleep(1.5)
            frame(0.11, "muted", pan=-0.20, send=0.08)
            if bar_i in (2, 6):
                iron(0.11, "brake_yarn", pan=+0.24, send=0.14)
            sleep(1.0); wood(0.12, "claves_lo" if bar_i % 2 == 0 else "slit_lo", pan=+0.22); sleep(1.5)

        goto(232.0); iron(0.125, "brake_bow_2", pan=-0.28, send=0.44, dur=12.0)  # Sec 4 Rift II metallic chorus
        goto(235.5); cym(0.20, "bow_2", pan=+0.28, send=0.46, dur=11.0)
        goto(246.0); cym(0.175, "scrape", pan=-0.22, send=0.42, dur=6.0)
        goto(260.0)
        for idx_a, a in enumerate((0.14, 0.19, 0.24, 0.28)):
            snare(a)
            if idx_a == 3:
                sleep(0.5); snare(0.24, "field", pan=-0.22); sleep(0.25); snare(0.22, "snare", pan=-0.24); sleep(0.125); snare(0.27, "snare", pan=-0.24); sleep(0.125)
            else:
                sleep(1.0)

        goto(264.0)  # Sec 5: Recapitulation & Scherzo (b.264-368)
        for bar_i in range(8):
            if bar_i == 0:
                cym(0.145, "bell", send=0.14, vel="mf")
            elif bar_i in (2, 6):
                iron(0.105, "triangle", pan=+0.28, send=0.14, vel="p")
            snare(0.165, "tabor" if bar_i % 2 == 0 else "snare"); sleep(0.75); wood(0.155, "slit_hi" if bar_i % 2 == 0 else "woodblock_lo"); sleep(0.75)
            frame(0.15, "hand" if bar_i % 2 == 0 else "muted"); sleep(0.50)
            wood(0.155, "slit_lo", pan=-0.16); wood(0.14, "claves_hi", pan=+0.22); sleep(1.00)
            if bar_i == 7:
                cym(0.135, "swell_short", pan=+0.24, send=0.18, dur=1.8)
            else:
                snare(0.16, "snare" if bar_i >= 4 else "field", pan=-0.22)
            sleep(1.00)
        goto(296.0)
        for bar_i in range(8):
            if bar_i == 3:
                cym(0.125, "bell", send=0.18, vel="pp"); sleep(4.0)
            elif bar_i == 4:
                sleep(2.0); wood(0.135, "slit_lo", pan=-0.18); sleep(1.0); wood(0.145, "slit_hi"); sleep(1.0)
            else:
                if bar_i == 0:
                    cym(0.14, "bell", vel="mf")
                wood(0.155, "slit_hi" if bar_i % 2 == 0 else "woodblock"); sleep(1.5)
                snare(0.16 + (0.02 if bar_i >= 5 else 0.0), "tabor" if bar_i < 5 else "snare"); sleep(1.5)
                if bar_i >= 5:
                    iron(0.145, "brake" if bar_i < 7 else "anvil_dark", vel="p")
                else:
                    wood(0.145, "slit_lo", pan=-0.16)
                sleep(0.75 if bar_i == 7 else 1.0)
        ruff(328.0, 0.21)
        goto(328.0)
        for idx_sc, (d1, d2, d3) in enumerate([(1.5, 1.0, 1.5), (1.0, 1.5, 1.5), (1.5, 1.5, 1.0), (1.0, 1.0, 2.0)]):
            snare(0.22); iron(0.175, "anvil", send=0.09, vel="mf"); sleep(d1)
            snare(0.21, "field", pan=-0.22); wood(0.16, "slit_hi", pan=+0.18); sleep(d2)
            if idx_sc == 3:
                iron(0.165, "anvil_dark", send=0.09, vel="mf"); sleep(0.5); snare(0.24); iron(0.19, "anvil", send=0.08, vel="f"); sleep(1.5)
            else:
                iron(0.165, "brake" if idx_sc % 2 == 0 else "anvil_dark", send=0.09, vel="mf"); sleep(d3)
        goto(360.0)
        for bar_i in range(2):
            wood(0.14 + 0.015 * bar_i, "slit_lo", pan=-0.18); sleep(1.5); wood(0.15 + 0.015 * bar_i, "slit_hi"); sleep(1.5)
            snare(0.15 + 0.02 * bar_i, "tabor"); sleep(1.0)

        ruff(376.0, 0.21)
        goto(376.0)  # Sec 6: Meltdown Accelerando (b.376-464)
        for bar_i in range(8):
            snare(0.22); wood(0.175, "slit_hi" if bar_i % 2 == 0 else "woodblock", pan=+0.18)
            if bar_i == 0:
                cym(0.18, "clash", pan=+0.24, send=0.15, dur=2.2)
            sleep(1.5 if bar_i % 2 == 0 else 1.0); snare(0.21, "field", pan=-0.22); sleep(1.0 if bar_i % 2 == 0 else 1.5)
            iron(0.165, "brake" if bar_i % 2 == 0 else "anvil", send=0.09, vel="mf"); sleep(0.5); snare(0.23); sleep(1.0)
        goto(408.0)
        for r_idx, (d1, d2, d3) in enumerate([(1.5, 1.0, 1.5), (1.0, 1.5, 1.5), (1.5, 1.5, 1.0), (1.0, 1.0, 2.0), (1.5, 1.0, 1.5), (1.0, 1.5, 1.25)]):
            if r_idx < 2:
                wood(0.085 + 0.015 * r_idx, "claves_lo", pan=-0.22); sleep(d1)
                wood(0.090 + 0.015 * r_idx, "woodblock")
                if r_idx == 1:
                    iron(0.068, "triangle_muted", pan=+0.26, send=0.08)
                    sleep(d2 + d3 - 0.25); snare(0.17 * 0.62, "snare", pan=-0.24); sleep(0.125); snare(0.17 * 0.82, "snare", pan=-0.24); sleep(0.125)
                else:
                    sleep(d2 + d3)
                continue
            if r_idx == 3:
                cym(0.135 + 0.015 * r_idx, "bell", send=0.15, vel="mf")
            snare(0.155 + 0.014 * r_idx, "tabor" if r_idx < 3 else "snare")
            wood(0.15 + 0.01 * r_idx, "slit_lo" if r_idx % 2 == 0 else "slit_hi"); sleep(d1)
            frame(0.15 + 0.01 * r_idx, "muted" if r_idx < 3 else "hand"); sleep(d2)
            if r_idx == 5:
                cym(0.15, "swell_short", pan=+0.24, send=0.18, dur=1.5)
            else:
                wood(0.15, "claves_hi", pan=+0.22)
            sleep(d3)
        ruff(432.0, 0.22)
        goto(432.0)
        for bar_i in range(7):
            snare(0.235); wood(0.18, "woodblock", pan=+0.18)
            if bar_i in (0, 4):
                cym(0.185, "clash", pan=+0.24, send=0.15, dur=2.2)
            sleep(1.0); iron(0.165, "brake", pan=+0.28, vel="f"); sleep(0.5); snare(0.225, "field", pan=-0.22); sleep(1.0)
            iron(0.185, "anvil", send=0.09, vel="mf"); sleep(0.5)
            if bar_i == 5:
                cym(0.195, "swell_short", pan=+0.26, send=0.18, dur=4.30, release=0.08)
            if bar_i < 6:
                snare(0.245)
            sleep(0.75 if bar_i == 6 else 1.0)
        ruff(460.0, 0.24)
        goto(460.0); snare(0.25); iron(0.21, "anvil", send=0.09, vel="f"); sleep(1.0)
        snare(0.24, "field", pan=-0.22); iron(0.20, "anvil_dark", pan=-0.24, send=0.09, vel="f"); sleep(1.0)
        cym(0.22, "clash", pan=+0.22, send=0.20, dur=3.5, release=2.0)
        goto(472.0); cym(0.115, "bow_3", pan=-0.26, send=0.48, dur=14.0)  # Sec 7 Coda bowed-cymbal overtone


# --- 7. Spectral Void & 7b. Ghost Clockwork (7:11 Poly-Tempo) ---
def spectral_void_thread():
    def bowl(n, amp, dur, pan, send):
        play_singing_bowl(n, amp=amp, dur=dur, style="rubbed", pan=pan, send=send)
    def res(funs, beats, amp, atk, partials, send):
        play_piano_resonance(funs, beats=beats, amp=amp, attack=atk, partials=partials, send=send, advance=False)
    def sub(dur, f0, amp, atk, pan):
        play_sub_fundamental(dur, f0=f0, amp=amp, attack=atk, release=4.5, pan=pan, send=0.16, advance=False)

    goto(160.5); bowl(FS_P7, 0.085, 8.0, -0.28, 0.46)
    goto(217.0); sub(46.0, F_D, 0.082, 4.5, -0.28); sleep(0.45); sub(44.0, F_FS, 0.078, 4.5, +0.28); sleep(0.45); res([F_D, F_FS, F_C], 44.0, 0.070, 3.8, (7, 9, 11, 13), 0.48)
    goto(227.0); bowl(FS_P7, 0.125, 15.0, +0.26, 0.46)
    goto(236.0); bowl(C_P7, 0.12, 15.0, -0.26, 0.46)
    goto(310.5); res([F_FS, F_C], 7.0, 0.048, 2.2, (7, 11), 0.44)
    goto(424.0); res([F_D], 20.0, 0.056, 3.5, (7, 11, 13), 0.40)
    goto(432.5); res([F_EB, F_FS], 26.8, 0.064, 3.5, (7, 11, 13), 0.42)
    goto(446.0); res([F_A], 13.3, 0.060, 3.0, (7, 11), 0.42)
    goto(462.5); sub(46.0, F_D, 0.082, 3.5, -0.25); sleep(0.40); sub(45.5, F_EB, 0.076, 4.0, +0.25); sleep(0.40); res([F_D, F_EB, F_BB], 45.0, 0.068, 3.2, (7, 11, 13, 14), 0.48)
    goto(469.0); bowl(D_P11, 0.12, 17.0, -0.30, 0.48)
    goto(479.0); bowl(BB_P13, 0.115, 17.0, +0.30, 0.48)
    goto(495.0); bowl(EB_P14, 0.105, 15.0, 0.0, 0.50)


def ghost_clockwork_thread():
    dt_7_11 = 7.0 / 11.0
    notes_seq = [None if x == "_" else x for x in "D5 A5 G5 F5 E5 D5 _ F5 G5 Bb5 A5 G5 F5 Eb5 D5 _ G5 D6 C6 A5 F5 C6 Bb5 G5 _ A5 F5 G5 A5 _ Bb5 F5 A5 _ E5 _ D5".split()]
    with piano_tone_fx(), fx("eq", low_shelf=-3.2, low_freq=240.0, high_shelf=3.4, high_freq=4000.0), fx("echo", phase=dt_7_11, decay=3.6, mix=0.42):
        goto(228.0)
        n_tot = max(1, len(notes_seq) - 1)
        for idx, n in enumerate(notes_seq):
            frac = idx / n_tot
            pan_n = (-0.42 if idx % 2 == 0 else +0.42) * (0.78 + 0.22 * math.sin(idx * 0.45))
            if n is not None:
                tuned_n = tune_pitch(n, (F_D, F_FS, F_C), min(0.85, frac * 0.90))
                play_piano(tuned_n, amp=0.215 * (1.0 - 0.26 * frac), dur=dt_7_11 * 0.82, piano_id=(1 if idx % 2 == 0 else 2), una_corda=True, secco=True, pan=pan_n, send=0.34)
                if idx % 3 == 0:
                    play_hand_chime(tuned_n + 12.0, amp=0.125 * (1.0 - 0.24 * frac), dur=2.0, pan=-pan_n, send=0.42)
            if idx % 4 == 0:
                play_wood_perc(amp=0.095, style="claves_lo", pan=-pan_n * 0.8, send=0.24)
            if idx % 6 == 3:
                play_iron_perc(amp=0.082, style="triangle_muted", pan=+0.38 if idx % 2 else -0.38, send=0.30)
            sleep(dt_7_11)


# --- 8-14. Six-Voice Olympus Consort & Abyss Stems ---
def choir_soprano_1_thread():
    seq = partial(choir_seq, "soprano_1")
    with spectral_rift_vocal_fx():
        seq(90.0, [(D_P15, 5.5, "ooh->mm", _ss(0.086, attack=1.6, release=1.8, send=0.44))])
        seq(104.0, [(D_P12, 2.0, "s:ah", {"amp": 0.104}), (D_P14, 2.5, "s:men", {"amp": 0.108}), (D_P13, 1.5, "s:eh", {"amp": 0.106}), (D_P15, 2.0, "s:ees", {"amp": 0.110, "release_syl": "ees"})], default_ensemble="choir", default_send=0.38)
        seq(120.0, [(FS_P11, 4.0, "ooh->a", {"amp": 0.114, "attack": 0.9}), (FS_P12, 2.85, "s:ees", {"amp": 0.126, "release": 0.11, "release_syl": "ees"})], default_ensemble="choir", default_send=0.32)
        seq(160.0, [(pure_hold(glide_curve(69.0, EB_P11, 1.5, 2.5, 7.4)), 7.4, "ooh->mm", _ss(0.088, attack=1.4, release=1.6, send=0.44))])
        seq(220.0, [
            (pure_hold(glide_curve(74.0, D_P16, 2.0, 2.5, 9.5)), 9.5, [(0.0, "mm"), (3.2, "ooh"), (6.8, "a")], _bl(0.104, 0.42, attack=2.4)),
            (D_P16, 3.5, "s:ah", _ch(0.122)), (D_P15, 2.2, "s:men", _ch(0.124)), (D_P14, 3.3, "s:eh", _ch(0.122)),
            (FS_P11, 6.5, "ee->ih", _ch(0.124, connect=True, release_syl="ees")),
            (glide_curve(C_P9, D_P14, 4.5, 4.5, 18.0), 18.0, "w:salvatoris", _ch(0.122, release=3.0)),
        ], default_send=0.46)
        seq(328.0, _les_noces_items("D5 Eb5 D5 E5 F5 E5 F5 Gb5 F5 G5 Ab5 A5", amp_offset=0.0), default_send=0.22)
        seq(420.0, [
            (tune_pitch("G5", (F_D, F_FS), 0.62), 4.0, "s:men", _ch(0.132)), (tune_pitch("A5", (F_D, F_FS), 0.86), 4.0, "s:eh", _ch(0.142)),
            (FS_P13, 4.0, "s:ees", _ch(0.150, release_syl="ees")), (glide_curve(D_P16, FS_P13, 4.0, 4.0, 14.0), 14.0, "w:salvatoris", _ch(0.154, release_syl="ees")),
            (glide_curve(76.0, D_P16, 3.0, 5.0, 13.35), 13.35, [(0.0, "ooh"), (4.5, "eh"), (9.5, "a")], _bl(0.146, 0.88, release=0.08)),
        ], default_send=0.34)
        seq(460.0, [(D_P16, 1.0, "s:crux", _ch(0.155)), (EB_P12, 1.0, "s:ah", _ch(0.160)), (D_P16, 3.5, "a->ooh", _bl(0.145, 0.85, release=2.8, send=0.44))], default_send=0.30)
        seq(468.5, [(D_P11, 13.0, "mm->ooh", _ss(0.084, attack=3.0, release=3.2, send=0.48))])
        seq(482.2, [(D_P16, 4.0, "mm->ooh", _ss(0.082, attack=1.4)), (EB_P12, 3.8, "ooh->eh", _ss(0.084, connect=True)), (D_P15, 6.2, "eh->mm", _ss(0.086, connect=True, release=2.8))], default_send=0.48)


def choir_soprano_2_thread():
    seq = partial(choir_seq, "soprano_2")
    with spectral_rift_vocal_fx():
        seq(106.0, [(EB_P10, 2.0, "s:ah", {"amp": 0.102}), (EB_P12, 2.0, "s:men", {"amp": 0.106}), (EB_P11, 2.0, "s:eh", {"amp": 0.106}), (EB_P13, 1.9, "s:ees", {"amp": 0.108, "release_syl": "ees"})], default_ensemble="choir", default_send=0.38)
        seq(120.0, [(EB_P11, 4.0, "ooh->a", {"amp": 0.112, "attack": 0.9}), (EB_P14, 2.85, "s:ees", {"amp": 0.124, "release": 0.11, "release_syl": "ees"})], default_ensemble="choir", default_send=0.32)
        seq(161.0, [(FS_P10, 6.4, "mm->ooh", _ss(0.085, attack=1.4, release=1.6, send=0.44))])
        seq(224.0, [
            (pure_hold(glide_curve(74.0, FS_P13, 3.0, 4.5, 14.0)), 14.0, [(0.0, "mm"), (4.5, "ooh"), (9.5, "a")], {"amp": 0.106, "blend_ratio": 0.44, "attack": 2.6}),
            (FS_P12, 8.0, "w:raduisya", {"amp": 0.112, "blend_ratio": 0.50}),
            (C_P11, 5.0, "a->ooh", {"amp": 0.108, "blend_ratio": 0.46, "connect": True, "attack": 1.2}),
            (glide_curve(C_P9, D_P12, 4.0, 5.0, 15.0), 15.0, "ooh->mm", {"amp": 0.098, "blend_ratio": 0.38, "connect": True, "release": 3.4}),
        ], default_send=0.46)
        seq(309.0, [(pure_hold(glide_curve(FS_P11, C_P9, 2.5, 3.0, 8.5)), 8.5, [(0.0, "mm"), (3.2, "ooh"), (6.5, "eh")], _ss(0.084, attack=1.6, release=1.8, send=0.46))])
        seq(328.0, _les_noces_items("Ab4 A4 F#4 Bb4 B4 G#4 B4 C5 A4 C#5 D5 E5", amp_offset=-0.002), default_send=0.22)
        seq(348.2, [
            (70.0, 2.0, "a", _sv(0.096, soloist="soprano_2", connect=False)),
            (74.0, 2.0, "w:mariye", _sv(0.100, soloist="soprano_2", start_s=0.04, finish_s=1.32)),
            (72.0, 2.0, "eh", _sv(0.098, soloist="soprano_2", connect=True)),
            (69.0, 1.8, "ee->ooh", _sv(0.096, soloist="soprano_2", connect=True)),
            (pure_hold(glide_curve(69.0, A_P8, 0.8, 2.0, 3.5)), 3.5, "ooh->mm", _ss(0.096, soloist="soprano_2", connect=True, tie=True, release=0.6)),
        ], default_send=0.36)
        seq(416.0, [
            (tune_pitch("F5", (F_D, F_FS), 0.30), 4.0, "s:ah", _ch(0.124)), (tune_pitch("F5", (F_D, F_FS), 0.62), 4.0, "s:men", _ch(0.130)),
            (tune_pitch("G5", (F_D, F_FS), 0.86), 4.0, "s:eh", _ch(0.138)), (EB_P14, 4.0, "s:ees", _ch(0.146, release_syl="ees")),
            (glide_curve(EB_P14, A_P11, 4.0, 4.0, 14.0), 14.0, "w:kyria", _bl(0.136, 0.85)),
            (glide_curve(74.0, EB_P14, 3.0, 5.0, 13.35), 13.35, [(0.0, "ooh"), (4.5, "oh"), (9.5, "a")], _bl(0.142, 0.88, release=0.08)),
        ], default_send=0.34)
        seq(460.0, [(D_P12, 1.0, "s:crux", _ch(0.152)), (EB_P10, 1.0, "s:ah", _ch(0.156)), (D_P12, 3.5, "a->ooh", _bl(0.140, 0.85, release=2.8, send=0.44))], default_send=0.30)
        seq(471.0, [(EB_P14, 10.5, "mm->ooh", _ss(0.082, attack=2.8, release=3.0, send=0.48))])


def choir_alto_thread():
    seq = partial(choir_seq, "alto")
    with spectral_rift_vocal_fx():
        seq(88.0, [(glide_curve(67.0, D_P11, 1.2, 2.8, 7.5), 7.5, "ooh->mm", _ss(0.088, attack=1.8, release=1.8, send=0.44))])
        seq(104.0, [(D_P9, 4.0, "ooh->a", {"amp": 0.098, "attack": 1.0}), (D_P11, 3.9, "a->mm", {"amp": 0.102, "connect": True, "release_syl": "mm", "release_amp": 0.18})], default_ensemble="choir", default_send=0.38)
        seq(120.0, [(FS_P8, 4.0, "ooh->a", {"amp": 0.110, "attack": 0.9}), (A_P7, 2.85, "s:voh", {"amp": 0.122, "release": 0.11, "release_syl": "oos"})], default_ensemble="choir", default_send=0.32)
        seq(160.5, [(FS_P7, 6.8, "eh->mm", _ss(0.084, attack=1.5, release=1.6, send=0.44))])
        seq(216.0, [
            (pure_hold(glide_curve(66.0, D_P10, 2.0, 3.5, 14.0)), 14.0, [(0.0, "mm"), (4.0, "ooh"), (9.0, "a")], _bl(0.106, 0.42, attack=2.4)),
            (FS_P8, 10.0, "w:kyria", _bl(0.114, 0.50)),
            (C_P5, 3.5, "s:ah", _ch(0.118)), (C_P7, 3.5, "s:men", _ch(0.122)), (D_P11, 3.5, "s:eh", _ch(0.120)),
            (D_P10, 5.5, "ee->ih", _ch(0.118, connect=True, release_syl="ees")),
            (FS_P7, 9.5, "ooh->mm", _bl(0.094, 0.34, attack=1.8, release=3.4)),
        ], default_send=0.46)
        seq(308.5, [(FS_P8, 9.0, "ooh->mm", _ss(0.086, attack=1.6, release=1.8, send=0.46))])
        seq(328.0, _les_noces_items("F4 Eb4 D4 G4 F4 E4 Ab4 Gb4 F4 G4 Ab4 A4", amp_offset=-0.004), default_send=0.22)
        seq(344.2, [
            (65.0, 4.0, "w:oratsio", _sv(0.106, start_s=1.15)), (63.0, 3.8, "oh->ooh", _sv(0.102, connect=True)),
            (62.0, 4.0, "ooh->a", _sv(0.104, connect=True)),
            (pure_hold(glide_curve(64.0, tune_pitch("E4", (F_BB, F_D), 0.74), 0.8, 2.2, 3.5)), 3.5, "a->ooh", _ss(0.104, connect=True, release=0.6)),
        ], default_send=0.36)
        seq(416.0, [
            (tune_pitch("C5", (F_D, F_FS), 0.30), 4.0, "s:ah", _ch(0.122)), (tune_pitch("D5", (F_D, F_FS), 0.62), 4.0, "s:men", _ch(0.128)),
            (tune_pitch("E5", (F_D, F_FS), 0.86), 4.0, "s:eh", _ch(0.135)), (FS_P11, 4.0, "s:ees", _ch(0.144, release_syl="ees")),
            (glide_curve(D_P11, FS_P11, 4.0, 4.0, 14.0), 14.0, "w:crucifixus", _bl(0.134, 0.85, release_syl="oos")),
            (glide_curve(69.0, FS_P11, 3.0, 5.0, 13.35), 13.35, [(0.0, "ooh"), (4.2, "oh"), (9.0, "a")], _bl(0.140, 0.88, release=0.08)),
        ], default_send=0.34)
        seq(460.0, [(D_P9, 1.0, "s:crux", _ch(0.150)), (EB_P9, 1.0, "s:ah", _ch(0.154)), (D_P9, 3.5, "a->ooh", _bl(0.138, 0.85, release=2.8, send=0.44))], default_send=0.30)
        seq(472.5, [(BB_P13, 9.0, [(0.0, "mm"), (3.5, "ooh"), (6.8, "mm")], _ss(0.082, attack=2.6, release=2.8, send=0.48))])
        seq(484.0, [(D_P10, 4.0, "mm->ooh", _ss(0.080, attack=1.4)), (EB_P8, 3.0, "ooh", _ss(0.082, connect=True)), (D_P9, 5.0, "ooh->mm", _ss(0.080, connect=True, release=2.6))], default_send=0.48)


def choir_tenor_thread():
    seq = partial(choir_seq, "tenor")
    with spectral_rift_vocal_fx():
        seq(86.0, [(glide_curve(60.0, D_P7, 1.5, 3.0, 9.4), 9.4, "mm->ooh", _ss(0.086, attack=2.0, release=1.8, send=0.44))])
        seq(104.0, [(D_P6, 4.0, "ooh->a", {"amp": 0.096, "attack": 1.0}), (A_P5, 3.9, "a->mm", {"amp": 0.100, "connect": True, "release_syl": "mm", "release_amp": 0.18})], default_ensemble="choir", default_send=0.38)
        seq(120.0, [(FS_P5, 4.0, "ooh->a", {"amp": 0.108, "attack": 0.9}), (D_P8, 2.85, "s:men", {"amp": 0.120, "release": 0.11, "release_syl": "en"})], default_ensemble="choir", default_send=0.32)
        seq(217.5, [
            (pure_hold(glide_curve(64.0, D_P9, 2.0, 3.0, 10.5)), 10.5, "ooh->mm", _bl(0.104, 0.38, soloist="tenor_1", attack=2.2)),
            (D_P8, 3.5, "s:ah", _ch(0.118)), (D_P10, 3.5, "s:men", _ch(0.122)), (D_P9, 3.0, "s:eh", _ch(0.120)),
            (FS_P7, 6.0, "ee->ih", _ch(0.122, connect=True, release_syl="ees")),
            (C_P5, 9.5, "w:devo", _bl(0.112, 0.45, soloist="tenor_1")),
            (D_P6, 10.0, "oh->mm", _bl(0.098, 0.35, soloist="tenor_1", connect=True, attack=1.4, release=3.0)),
        ], default_send=0.46)
        seq(310.0, [(BB_P8, 7.5, "ooh->mm", _ss(0.082, attack=1.6, release=1.8, send=0.46))])
        seq(328.0, _les_noces_items("C4 Bb3 A3 D4 C4 B3 D4 Db4 C4 E4 Eb4 E4", amp_offset=-0.006), default_send=0.22)
        seq(346.0, [(58.0, 5.8, "w:devo", _sv(0.094, soloist="tenor_1")), (57.0, 4.0, "oh->mm", _sv(0.092, soloist="tenor_1", connect=True, release=0.8))], default_send=0.36)
        seq(396.0, [(EB_P7, 4.0, "ooh->a", {"amp": 0.116}), (64.0, 4.0, "s:kay", {"amp": 0.128}), (A_P5, 3.7, "s:crux", {"amp": 0.136, "release": 0.15, "release_syl": "ux"})], default_ensemble="choir", default_send=0.28)
        seq(416.0, [
            (tune_pitch("F4", (F_D, F_FS), 0.30), 4.0, "s:ah", _ch(0.120)), (tune_pitch("G4", (F_D, F_FS), 0.62), 4.0, "s:men", _ch(0.128)),
            (tune_pitch("E4", (F_D, F_FS), 0.86), 4.0, "s:eh", _ch(0.134)), (EB_P9, 4.0, "s:ees", _ch(0.142, release_syl="ees")),
            (glide_curve(D_P8, EB_P9, 4.0, 4.0, 14.0), 14.0, "w:gospodt", _bl(0.132, 0.85, soloist="tenor_1", release_syl="odt")),
            (glide_curve(65.0, A_P7, 3.0, 5.0, 13.35), 13.35, [(0.0, "oh"), (4.5, "eh"), (9.5, "a")], _bl(0.138, 0.88, soloist="tenor_1", release=0.08)),
        ], default_send=0.34)
        seq(460.0, [(D_P8, 1.0, "s:crux", _ch(0.148)), (EB_P8, 1.0, "s:ah", _ch(0.152)), (D_P8, 3.5, "a->ooh", _bl(0.136, 0.85, soloist="tenor_1", release=2.8, send=0.44))], default_send=0.30)
        seq(482.5, [(D_P6, 6.0, "mm->ooh", _ss(0.078, soloist="tenor_1", attack=1.6)), (D_P8, 7.0, "ooh->mm", _ss(0.080, soloist="tenor_1", connect=True, release=2.6))], default_send=0.48)


def choir_bass_1_thread():
    seq = partial(choir_seq, "bass_1")
    with spectral_rift_vocal_fx():
        seq(106.0, [(EB_P4, 5.9, "ooh->mm", {"amp": 0.098, "attack": 1.1, "release_syl": "mm", "release_amp": 0.18})], default_ensemble="choir", default_send=0.38)
        seq(120.0, [(FS_P4, 4.0, "ooh->a", {"amp": 0.108, "attack": 0.9}), (EB_P4, 2.85, "s:doom", {"amp": 0.120, "release": 0.11, "release_syl": "oom"})], default_ensemble="choir", default_send=0.32)
        seq(219.5, [
            (D_P4, 12.5, "mm->ooh", {"amp": 0.104, "blend_ratio": 0.40, "attack": 2.4}),
            (FS_P4, 12.0, "w:dominum", {"amp": 0.110, "blend_ratio": 0.46, "release_syl": "oom"}),
            (C_P3, 10.0, "w:gospodt", {"amp": 0.108, "blend_ratio": 0.45, "release_syl": "odt"}),
            (D_P4, 9.0, "oh->mm", {"amp": 0.098, "blend_ratio": 0.35, "attack": 1.4, "release": 2.8}),
        ], default_send=0.46)
        seq(328.0, _les_noces_items("Ab3 G3 F#3 Bb3 A3 G#3 B3 Bb3 A3 C#4 C4 A3", amp_offset=-0.006), default_send=0.22)
        seq(392.0, [(BB_P6, 4.0, "ooh->a", {"amp": 0.112}), (EB_P6, 4.0, "a->oh", {"amp": 0.118, "connect": True}), (56.0, 4.0, "s:doom", {"amp": 0.128}), (A_P4, 3.7, "s:crux", {"amp": 0.136, "release": 0.15, "release_syl": "ux"})], default_ensemble="choir", default_send=0.28)
        seq(416.0, [
            (tune_pitch("C4", (F_D, F_FS), 0.30), 4.0, "s:ah", _ch(0.120)), (tune_pitch("D4", (F_D, F_FS), 0.62), 4.0, "s:men", _ch(0.128)),
            (tune_pitch("A3", (F_D, F_FS), 0.86), 4.0, "s:eh", _ch(0.134)), (EB_P6, 4.0, "s:ees", _ch(0.142, release_syl="ees")),
            (glide_curve(D_P5, FS_P5, 4.0, 4.0, 14.0), 14.0, "w:dominum", _bl(0.132, 0.85, release_syl="oom")),
            (glide_curve(55.0, FS_P4, 3.0, 5.0, 13.35), 13.35, [(0.0, "ooh"), (4.5, "oh"), (9.5, "a")], _bl(0.138, 0.88, release=0.08)),
        ], default_send=0.34)
        seq(460.0, [(D_P6, 1.0, "s:crux", _ch(0.148)), (EB_P6, 1.0, "s:ah", _ch(0.152)), (D_P6, 3.5, "a->ooh", _bl(0.136, 0.85, release=2.8, send=0.44))], default_send=0.30)
        seq(469.0, [(D_P4, 12.5, "mm->ooh", _ss(0.086, attack=2.8, release=3.2, send=0.48))])


def choir_basso_thread():
    seq = partial(choir_seq, "basso_profondo")
    with spectral_rift_vocal_fx():
        seq(88.2, [(D_P4, 7.2, "mm->ooh", _ss(0.088, attack=2.2, release=1.8, send=0.44))])
        seq(120.0, [(D_P3, 6.80, "w:dominum", _ch(0.114, release=0.12, release_syl="oom", send=0.32))])
        seq(218.0, [
            (D_P3, 16.0, "mm->ooh", {"amp": 0.106, "blend_ratio": 0.42, "attack": 2.8}),
            (FS_P2, 14.0, "w:adoramus", {"amp": 0.112, "blend_ratio": 0.48, "release_syl": "oos"}),
            (D_P4, 12.0, "ooh->mm", {"amp": 0.104, "blend_ratio": 0.40, "attack": 2.0, "release": 3.2}),
        ], default_send=0.46)
        seq(328.0, _les_noces_items("D3 Eb3 D3 E3 F3 E3 F3 Gb3 F3 G3 Ab3 A2", amp_offset=-0.002, blends=_LES_NOCES_BASSO_BLENDS), default_send=0.22)
        seq(392.0, [(BB_P4, 4.0, "ooh->a", {"amp": 0.114}), (EB_P4, 4.0, "a->oh", {"amp": 0.120, "connect": True}), (A_P3, 4.0, "s:doom", {"amp": 0.130}), (A_P2, 3.7, "s:crux", {"amp": 0.138, "release": 0.15, "release_syl": "ux"})], default_ensemble="choir", default_send=0.28)
        seq(424.0, [
            (D_P3, 4.0, "s:eh", _ch(0.136)), (BB_P4, 4.0, "s:ees", _ch(0.144, release_syl="ees")),
            (glide_curve(D_P4, EB_P4, 4.0, 4.0, 14.0), 14.0, "w:adoramus", _bl(0.136, 0.85, release_syl="oos")),
            (glide_curve(46.0, D_P3, 3.0, 5.0, 13.35), 13.35, [(0.0, "ooh"), (4.5, "oh"), (9.5, "a")], _bl(0.142, 0.88, release=0.08)),
        ], default_send=0.34)
        seq(460.0, [(D_P4, 1.0, "s:crux", _ch(0.154)), (EB_P4, 1.0, "s:ah", _ch(0.158)), (D_P3, 3.5, "a->ooh", _bl(0.142, 0.85, release=2.8, send=0.44))], default_send=0.30)
        seq(468.0, [(BB_P4, 13.5, "ooh->mm", _ss(0.088, attack=2.8, release=3.2, send=0.48))])


def choir_abyss_thread():
    with spectral_rift_vocal_fx():
        abyss_events = [
            (84.5, "abyss", ("alto1_dominum", 10.5, 0.044, -0.28, 2.2, 2.4, 4800.0)),
            (88.5, "abyss", ("mars_kyria", 8.0, 0.038, +0.28, 2.0, 2.2, 4800.0)),
            (96.5, "trill", (D_P11, 10.0, "oo", 0.095, -0.34, 2.0, 2.4, 4800.0, 0.44)),
            (100.5, "trill", (EB_P11, 9.5, "oo", 0.092, +0.34, 2.0, 2.4, 4800.0, 0.44)),
            (158.5, "abyss", ("venus_salvatoris", 9.0, 0.046, +0.32, 1.6, 1.8, 4800.0)),
            (160.095, "abyss", ("alto1_oratsio", 7.5, 0.044, -0.26, 1.4, 1.8, 4800.0)),
            (160.2, "trill", (FS_P10, 5.6, "oo", 0.092, -0.30, 1.4, 1.6, 4800.0, 0.46)),
            (218.5, "abyss", ("alto1_oratsio", 18.0, 0.050, -0.30, 2.8, 3.2, 4800.0)),
            (225.0, "abyss", ("drone_venus_salvatoris", 24.0, 0.030, 0.0, 4.0, 4.5, 2700.0)),
            (228.5, "trill", (D_P11, 12.5, "oo", 0.112, -0.36, 2.4, 3.0, 5000.0, 0.48)),
            (234.0, "trill", (FS_P11, 13.5, "ah", 0.118, +0.36, 2.4, 3.2, 5600.0, 0.48)),
            (236.0, "abyss", ("venus_devo", 18.0, 0.048, +0.34, 2.6, 3.2, 4800.0)),
            (241.0, "trill", (C_P9, 11.0, "oo", 0.108, -0.32, 2.2, 2.8, 5000.0, 0.48)),
            (246.0, "abyss", ("mars_salvatoris", 14.0, 0.042, -0.24, 2.4, 2.8, 4800.0)),
            (246.5, "trill", (D_P14, 7.0, "ah", 0.102, +0.28, 1.6, 2.4, 5600.0, 0.46)),
            (308.5, "abyss", ("alto1_oratsio", 8.5, 0.044, -0.22, 1.6, 2.0, 4800.0)),
            (309.2, "trill", (FS_P11, 6.8, "oo", 0.095, +0.30, 1.6, 1.8, 4800.0, 0.46)),
            (392.0, "abyss", ("mars_salvatoris", 15.5, 0.050, -0.30, 1.8, 0.25, 4800.0)),
            (394.0, "abyss", ("venus_oratsio", 13.5, 0.050, +0.30, 1.6, 0.25, 4800.0)),
            (398.0, "abyss", ("alto1_kyria", 9.5, 0.046, 0.0, 1.2, 0.25, 4800.0)),
            (408.5, "abyss", ("alto1_dominum", 6.8, 0.036, 0.0, 1.4, 0.22, 3400.0)),
            (432.5, "abyss", ("drone_mars_salvatoris", 26.6, 0.036, -0.24, 3.2, 0.14, 2500.0)),
            (434.0, "trill", (D_P13, 18.0, "ah", 0.112, -0.34, 2.6, 2.2, 5600.0, 0.38)),
            (436.0, "abyss", ("drone_venus_kyria", 23.1, 0.034, +0.24, 3.0, 0.14, 2900.0)),
            (442.0, "trill", (EB_P13, 17.1, "ah", 0.115, +0.34, 2.4, 0.14, 5600.0, 0.38)),
            (444.0, "abyss", ("mars_amen", 15.1, 0.046, +0.18, 2.0, 0.14, 4800.0)),
            (467.5, "abyss", ("alto1_oratsio", 14.0, 0.048, -0.18, 2.8, 3.5, 4800.0)),
            (474.0, "trill", (D_P11, 13.0, "oo", 0.088, -0.30, 2.8, 3.4, 4200.0, 0.50)),
            (483.5, "trill", (EB_P11, 11.0, "oo", 0.084, +0.30, 2.6, 3.4, 4000.0, 0.50)),
            (498.5, "abyss", ("alto1_amen", 10.5, 0.042, +0.16, 2.4, 3.8, 4800.0)),
        ]
        _ir_fem_sweep = os.path.join(SUITE_ROOT, "samples", "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "fem_sweep_1.wav")
        def _emit_abyss_item(b_pos, kind, args):
            goto(b_pos)
            if kind == "trill":
                n_t, dur, vow, amp, pan, atk, rel, cut, snd = args
                play_olympus_trill(n_t, dur=dur, vowel=vow, amp=amp, pan=pan, attack=atk, release=rel, cutoff=cut, send=snd)
            else:
                key, dur, amp, pan, atk, rel, cut = args
                play_olympus_abyss(key, dur=dur, amp=amp, pan=pan, attack=atk, release=rel, cutoff=cut)

        pre_rift = [ev for ev in abyss_events if ev[0] < 228.0]
        mid_rift = [ev for ev in abyss_events if 228.0 <= ev[0] <= 250.0]
        post_rift = [ev for ev in abyss_events if ev[0] > 250.0]
        for b_pos, kind, args in pre_rift:
            _emit_abyss_item(b_pos, kind, args)
        with convolve_fx(_ir_fem_sweep, mix=0.42, fallback="vowel", vowel="a"), fx("eq", low_shelf=-3.2, low_freq=220.0):
            for b_pos, kind, args in mid_rift:
                if kind == "trill":
                    n_t, dur, vow, amp, pan, atk, rel, cut, snd = args
                    p_start = max(-0.55, min(0.55, pan * 1.45))
                    p_end = -p_start * 0.85
                    pan_env = [(0.0, round(p_start, 3)), (round(dur * 0.50, 3), round(p_end, 3)), (round(dur, 3), round(p_start * 0.50, 3))]
                    cut_env = [(0.0, 950.0), (round(dur * 0.45, 3), min(6400.0, float(cut) * 1.15)), (round(dur, 3), 1150.0)]
                    args = (n_t, dur, vow, amp * 0.94, pan_env, atk, rel, cut_env, snd)
                _emit_abyss_item(b_pos, kind, args)
        for b_pos, kind, args in post_rift:
            _emit_abyss_item(b_pos, kind, args)


THREADS = [
    ("piano_1", piano_1_thread), ("piano_2", piano_2_thread), ("organ", organ_thread),
    ("vibraphone_bells", vibraphone_bells_thread), ("percussion_low", percussion_low_thread),
    ("percussion_high", percussion_high_thread), ("spectral_void", spectral_void_thread),
    ("ghost_clockwork", ghost_clockwork_thread), ("choir_soprano_1", choir_soprano_1_thread),
    ("choir_soprano_2", choir_soprano_2_thread), ("choir_alto", choir_alto_thread),
    ("choir_tenor", choir_tenor_thread), ("choir_bass_1", choir_bass_1_thread),
    ("choir_basso", choir_basso_thread), ("choir_abyss", choir_abyss_thread),
]

# --- Composition Execution ---
with run_track(WAV_PATH, midi=None, gain_db=4.0, length=TOTAL_BEATS, tail="cut", play_after=False):
    use_time_signature(4, 4)
    use_random_seed(606)
    use_vocal_ensemble("solo")
    with tempo_map(TEMPO_MAP, curve="cosine"):
        with fx("compressor", threshold_db=-5.2, attack=0.001, release=0.06, limit=True, true_peak=True):
            with bartok_concertante_hall_bus(name="hall", send=0.18, room=HALL_ROOM_ENV, damp=HALL_DAMP_ENV, trim=0.68, amp=HALL_AMP_ENV), fx("level", amp=MASTER_AMP_ENV):
                for _name, _fn in THREADS:
                    in_thread(_fn, name=_name)
                for _sec, _bars in SECTIONS:
                    with section(_sec, bars=_bars):
                        sleep(_bars * 4.0)
