"""IN ANAMNESIS — Movement V: Unchained Sun (C# minor via -1.0 st transposition).
112 bars (448.0 beats in 4/4) for organ, dual antiphonal pianos, Olympus soloists & choir, bells, and percussion.
"""

from __future__ import annotations

from contextlib import contextmanager
import math
import os
import sys
from typing import Sequence

_suite_root = os.path.dirname(os.path.abspath(__file__))
while _suite_root != os.path.dirname(_suite_root) and not os.path.isfile(os.path.join(_suite_root, "palette.py")):
    _suite_root = os.path.dirname(_suite_root)
if _suite_root not in sys.path:
    sys.path.insert(0, _suite_root)
from palette import *  # noqa: E402,F401,F403

WAV_PATH, _ = movement_output_paths(__file__)
TOTAL_BARS = 112
TOTAL_BEATS = TOTAL_BARS * 4.0
set_transposition_schedule(-1.0)

IR_OLYMPUS_DIR = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical")
IR_FEM_SWEEP_1 = os.path.join(IR_OLYMPUS_DIR, "fem_sweep_1.wav")
IR_FEM_SWEEP_2 = os.path.join(IR_OLYMPUS_DIR, "fem_sweep_2.wav")
IR_MALE_SWEEP = os.path.join(IR_OLYMPUS_DIR, "woo-ahh (male).wav")
WHISPER_VENUS_DIR = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "whisper", "loop", "a")
WHISPER_MARS_DIR = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "poly whisper", "poly slow", "A")

VOCAL_AMP_SCALE = 1.35
TEMPESTAS_BUILD = [(0.0, 0.66), (16.0, 0.74), (32.0, 0.84), (48.0, 0.92), (62.0, 0.96)]
TEMPO_POINTS = [
    (0.0, 76.0), (16.0, 84.0), (64.0, 88.0), (80.0, 92.0),         # S1: Toccata -> Fugue -> Fracture
    (96.0, 102.0), (136.0, 110.0), (152.0, 108.0), (160.0, 94.0),  # S2: Liberatio Chromatica
    (164.0, 82.0), (172.0, 73.0),                                  # S2: F_D spectral glide -> F#m
    (176.0, 68.0), (208.0, 64.0), (232.0, 68.0), (256.0, 62.0),    # S3: Elegia Domus Perditae
    (264.0, 82.0), (296.0, 98.0), (320.0, 106.0),                  # S4: Tempestas et Promethea
    (328.0, 88.0), (360.0, 84.0), (384.0, 80.0),                   # S5: Apotheosis Solis Invinculati
    (392.0, 72.0), (416.0, 64.0), (TOTAL_BEATS, 58.0),             # S6: Horizon Apertus Coda
]

(
    D_P2, D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9,
    D_P10, D_P11, D_P12, D_P14, D_P15, D_P16, D_P20, D_P24,
) = partial_midis(F_D, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 20, 24)
FS_P2, FS_P4, FS_P5, FS_P6, FS_P8, FS_P9, FS_P10, FS_P12, FS_P16 = partial_midis(F_FS, 2, 4, 5, 6, 8, 9, 10, 12, 16)
BB_P4, BB_P5, BB_P6, BB_P8, BB_P10, BB_P12, BB_P15, BB_P16, BB_P20 = partial_midis(F_BB, 4, 5, 6, 8, 10, 12, 15, 16, 20)


def m(pitch: str | int | float) -> float:
    return float(note_to_midi(pitch)) if isinstance(pitch, str) else float(pitch)


def _notes(x):
    return x.split() if isinstance(x, str) else x


def one_way_slide(
    start_pitch: str | float, end_pitch: str | float,
    hold_start: float = 1.0, glide_dur: float = 3.0, total_beats: float = 8.0, steps: int = 10,
) -> list[tuple[float, float]]:
    m0, m1 = m(start_pitch), m(end_pitch)
    h0, g1 = max(0.0, float(hold_start)), max(0.05, float(glide_dur))
    tot, n_st = max(h0 + g1, float(total_beats)), max(2, int(steps))
    pts = [(0.0, round(m0, 5))]
    if h0 > 1e-4:
        pts.append((round(h0, 4), round(m0, 5)))
    for k in range(1, n_st + 1):
        u = k / n_st
        s = 0.5 * (1.0 - math.cos(math.pi * u))
        pts.append((round(h0 + g1 * u, 4), round(m0 + (m1 - m0) * s, 5)))
    if tot > h0 + g1 + 1e-4:
        pts.append((round(tot, 4), round(m1, 5)))
    return pts


def two_stage_slide(
    start_pitch: str | float, mid_pitch: str | float, end_pitch: str | float,
    hold_start: float = 0.8, glide_1: float = 3.0, hold_mid_until: float = 8.3,
    glide_2: float = 2.3, total_beats: float = 11.65, steps: int = 10,
) -> list[tuple[float, float]]:
    m0, mm, m1 = m(start_pitch), m(mid_pitch), m(end_pitch)
    pts = [(0.0, round(m0, 5))]
    if hold_start > 1e-4:
        pts.append((round(hold_start, 4), round(m0, 5)))
    for k in range(1, steps + 1):
        u = k / steps
        s = 0.5 * (1.0 - math.cos(math.pi * u))
        pts.append((round(hold_start + glide_1 * u, 4), round(m0 + (mm - m0) * s, 5)))
    if hold_mid_until > hold_start + glide_1 + 1e-4:
        pts.append((round(hold_mid_until, 4), round(mm, 5)))
    for k in range(1, steps + 1):
        u = k / steps
        s = 0.5 * (1.0 - math.cos(math.pi * u))
        pts.append((round(hold_mid_until + glide_2 * u, 4), round(mm + (m1 - mm) * s, 5)))
    if total_beats > hold_mid_until + glide_2 + 1e-4:
        pts.append((round(total_beats, 4), round(m1, 5)))
    return pts


def schedule_organ_poly(
    start_beat: float, voices: Sequence[tuple[str, float, float, Sequence[tuple]]], send: float = 0.30,
) -> None:
    events = []
    for v_idx, (v_stop, v_amp, v_pan, line) in enumerate(voices):
        t_cur, stagger = float(start_beat), 0.010 + v_idx * 0.014
        for item in line:
            note, dur = item[0], float(item[1])
            opts = dict(item[2]) if len(item) > 2 and isinstance(item[2], dict) else {}
            if note is not None:
                events.append((round(t_cur + stagger, 4), v_idx, note, dur, v_stop, float(v_amp), float(v_pan), opts))
            t_cur += dur
    events.sort(key=lambda x: (x[0], x[1]))
    for onset, v_idx, note, dur, v_stop, v_amp, v_pan, opts in events:
        goto(onset)
        leg = float(opts.pop("legato", 0.92))
        det = float(opts.pop("detune_cents", (-0.30, +0.25, -0.15, +0.30)[v_idx % 4]))
        play_organ(
            note, amp=opts.pop("amp", v_amp), dur=max(0.18, dur * leg), stop=opts.pop("stop", v_stop),
            pan=opts.pop("pan", v_pan), detune_cents=det, send=opts.pop("send", send), advance=False, **opts,
        )


def play_organ_mixture(
    notes, *, dur: float = 7.4, amp: float | Sequence[tuple[float, float]] = 0.058,
    stop: str = "positive", pan: float = +0.14, attack: float = 0.22, release: float = 1.4, send: float = 0.36,
) -> None:
    play_organ_chord(
        _notes(notes), dur=dur, amp=amp, stop=stop, pan=pan, spread=0.34,
        attack=attack, release=release, detune_cents=+0.45, cutoff=12600.0, send=send, advance=False,
    )


# ============================================================================
# INCANDESCENT SOLAR-CORONA SPECTRAL SCULPTING HELPERS
# ============================================================================

_VOCAL_EQ_PROFILES = {
    # (low_mid_gain, low_mid_freq, low_mid_q, high_shelf, high_freq, pres_gain, pres_freq)
    "soprano_1": (-3.6, 460.0, 0.85, 2.0, 3600.0, 1.5, 2000.0),
    "soprano_2": (-4.2, 440.0, 0.82, 2.8, 3300.0, 2.0, 2100.0),
    "alto":      (-4.6, 420.0, 0.80, 3.2, 3100.0, 2.2, 2000.0),
    "tenor":     (-4.0, 400.0, 0.82, 2.6, 3100.0, 2.0, 1950.0),
    "bass_1":    (-4.2, 370.0, 0.82, 2.6, 2900.0, 1.8, 1900.0),
}


@contextmanager
def _vocal_corona_eq(voice: str):
    """De-mud 250–800 Hz vocal buildup and restore 1.8–7 kHz harmonic presence while taming >10.5 kHz air."""
    mg, mf, mq, hs, hf, pg, pf = _VOCAL_EQ_PROFILES[voice]
    with (
        fx("eq", mid_gain=mg, mid_freq=mf, mid_q=mq, high_shelf=hs, high_freq=hf),
        fx("eq", mid_gain=pg, mid_freq=pf, mid_q=0.78, high_shelf=-3.4, high_freq=10500.0),
    ):
        yield


@contextmanager
def _vocal_s5_corona_sheen():
    """Subtle incandescent upper-harmonic saturation on S5 Apotheosis choral tutti."""
    with (
        fx("distortion", distort=0.14, mix=0.13),
        fx("eq", mid_gain=1.5, mid_freq=2400.0, mid_q=0.85, high_shelf=1.4, high_freq=4500.0),
        fx("eq", high_shelf=-1.8, high_freq=10500.0),
    ):
        yield


@contextmanager
def _memory_erosion_vocal_fx(role: str = "inner"):
    """Corroded magnetic-tape vocal degradation strictly for S3B (beats 212-232)."""
    if role == "lead":
        with (
            fx("hpf", cutoff="300hz", slope=24),
            fx("lpf", cutoff=[(0.0, "4600hz"), (10.0, "2650hz"), (19.5, "3600hz")], slope=24),
            fx("bitcrusher", bits=11.5, sample_rate=16000.0, mix=0.22),
            fx("flanger", phase=5.2, depth=0.0020, delay=0.0030, decay=0.08, mix=0.36),
            fx("echo", phase=1.5, decay=3.4, mix=0.24),
            fx("level", amp=1.68),
        ):
            yield
    elif role == "bass":
        with (
            fx("hpf", cutoff="210hz", slope=24),
            fx("lpf", cutoff=[(0.0, "3400hz"), (10.0, "2150hz"), (19.5, "3000hz")], slope=24),
            fx("bitcrusher", bits=11.0, sample_rate=14500.0, mix=0.24),
            fx("flanger", phase=4.4, depth=0.0022, delay=0.0032, decay=0.08, mix=0.38),
            fx("level", amp=1.82),
        ):
            yield
    else:
        with (
            fx("hpf", cutoff="340hz", slope=24),
            fx("lpf", cutoff=[(0.0, "4200hz"), (10.0, "2400hz"), (19.5, "3300hz")], slope=24),
            fx("bitcrusher", bits=11.0, sample_rate=14800.0, mix=0.26),
            fx("flanger", phase=4.8, depth=0.0024, delay=0.0033, decay=0.08, mix=0.42),
            convolve_fx(IR_FEM_SWEEP_1, mix=0.14, fallback="vowel", vowel="a"),
            fx("level", amp=1.88),
        ):
            yield


@contextmanager
def _organ_foundation_eq():
    """Global pipe-organ low-mid clarity carve + upper-rank chiff while preserving 16'/32' weight."""
    with (
        fx("eq", low_shelf=0.4, low_freq=110.0, mid_gain=-3.6, mid_freq=425.0, mid_q=0.82, high_shelf=2.6, high_freq=2700.0),
        fx("eq", mid_gain=1.8, mid_freq=2000.0, mid_q=0.78, high_shelf=-3.2, high_freq=10500.0),
    ):
        yield


@contextmanager
def _unchained_piano_fx():
    """Sculpted Blüthner voicing: carves 420 Hz boxiness and lifts 2.2–7 kHz hammer brilliance."""
    with (
        fx("eq", low_shelf=-0.2, low_freq=140.0, mid_gain=-4.0, mid_freq=420.0, mid_q=0.82, high_shelf=2.8, high_freq=2600.0),
        fx("eq", mid_gain=1.6, mid_freq=4200.0, mid_q=0.90, high_shelf=-3.2, high_freq=10500.0),
    ):
        yield


@contextmanager
def _bells_clarity_eq():
    """Tame low-mid hum on church bells & rubbed bowls so bronze overtones gleam."""
    with (
        fx("eq", mid_gain=-4.2, mid_freq=450.0, mid_q=0.82, high_shelf=3.0, high_freq=2700.0),
        fx("eq", high_shelf=-2.4, high_freq=10500.0),
    ):
        yield


def _solar_hall_bus():
    """Clean stone-hall reverb return with pre-reverb 440 Hz de-mudding and golden 1.8–6 kHz sheen."""
    return bus(
        "hall",
        amp=1.0,
        fx=[
            fx("hpf", cutoff="185hz", slope=24),
            fx("eq", low_shelf=-1.2, low_freq=200.0, mid_gain=-4.2, mid_freq=440.0, mid_q=0.82, high_shelf=2.0, high_freq=3200.0),
            fx("eq", mid_gain=1.8, mid_freq=2000.0, mid_q=0.80, high_shelf=-3.0, high_freq=10500.0),
            fx("reverb", room=0.88, damp=0.28, mix=1.0),
            fx("level", amp=0.88),
        ],
        send=0.30,
    )


def piano_seq(
    events: Sequence[tuple], *, piano_id: int = 1, amp: float = 0.20, secco: bool = False,
    pedal: float = 0.0, una_corda: bool = False, cantabile: bool = False, roll: float = 0.014, send: float = 0.16,
) -> None:
    for ev in events:
        item, dur = ev[0], float(ev[1])
        acc = float(ev[2]) if len(ev) > 2 and ev[2] is not None else 1.0
        opts = dict(ev[3]) if len(ev) > 3 and isinstance(ev[3], dict) else {}
        if item is None:
            sleep(dur)
            continue
        if isinstance(item, str) and " " in item:
            item = item.split()
        p_amp, p_ped = float(opts.pop("amp", amp)), opts.pop("pedal", pedal)
        p_sec, p_uc = bool(opts.pop("secco", secco)), bool(opts.pop("una_corda", una_corda))
        p_cant, p_send = bool(opts.pop("cantabile", cantabile)), float(opts.pop("send", send))
        p_roll = float(opts.pop("roll", roll))
        if isinstance(item, (list, tuple)):
            play_piano_chord(
                item, amp=p_amp, dur=dur, piano_id=piano_id, pedal=p_ped, roll=p_roll,
                accent=acc, una_corda=p_uc, secco=p_sec, cantabile_top=p_cant, send=p_send, advance=True, **opts,
            )
        else:
            play_piano(
                item, amp=p_amp, dur=max(0.10, dur * (0.86 if p_sec else 0.96)), piano_id=piano_id,
                pedal=p_ped, accent=acc, una_corda=p_uc, cantabile=p_cant, secco=p_sec, send=p_send, **opts,
            )
            sleep(dur)


def piano_arp_bar(
    notes, *, piano_id: int = 1, amp: float = 0.19, subdiv: float = 0.5, pedal: float = 3.6,
    una_corda: bool = False, cantabile: bool = True, secco: bool = False,
    accent_every: int = 4, amp_end: float | None = None, send: float = 0.18,
) -> None:
    notes = _notes(notes)
    n, a0 = len(notes), float(amp)
    a1 = a0 if amp_end is None else float(amp_end)
    for i, pt in enumerate(notes):
        t0, frac = beat(), i / max(1, n - 1)
        cur_amp = a0 + (a1 - a0) * frac
        acc = (1.18 if (i % accent_every == 0) else 0.92) * (0.92 + 0.16 * math.sin(math.pi * frac))
        rem_ped = max(0.35, float(pedal) - i * subdiv) if pedal > 0.0 else 0.0
        if isinstance(pt, str) and " " in pt:
            pt = pt.split()
        if isinstance(pt, (list, tuple)):
            play_piano_chord(
                pt, amp=cur_amp, dur=subdiv * 0.92, piano_id=piano_id, pedal=rem_ped, roll=0.008,
                accent=acc, una_corda=una_corda, secco=secco, cantabile_top=cantabile, send=send, advance=False,
            )
        else:
            play_piano(
                pt, amp=cur_amp, dur=subdiv * 0.92, piano_id=piano_id, pedal=rem_ped,
                accent=acc, una_corda=una_corda, cantabile=cantabile, secco=secco, send=send,
            )
        rem = (t0 + subdiv) - beat()
        if rem > 1e-6:
            sleep(rem)


_VOICE_STAGGER = {"soprano_1": 0.008, "soprano_2": 0.026, "alto": 0.044, "tenor": 0.062, "bass_1": 0.080}


def _vocal_amp(amp: float) -> float:
    return round(float(amp) * VOCAL_AMP_SCALE, 5)


def sing_seq(
    voice: str, start_beat: float, events: Sequence[tuple], *,
    default_amp: float = 0.112, default_ensemble: str = "solo",
    legato: float = 0.95, send: float | None = 0.32, **defaults,
) -> None:
    goto(float(start_beat) + _VOICE_STAGGER.get(voice, 0.0))
    for idx, ev in enumerate(events):
        pitch, dur = ev[0], float(ev[1])
        tok = ev[2] if len(ev) > 2 else "a"
        if pitch is None:
            sing_voice(None, dur, voice=voice, advance=True)
            continue
        if len(ev) > 3 and isinstance(ev[3], (int, float)):
            amp_val = float(ev[3])
            opts = dict(ev[4]) if len(ev) > 4 and isinstance(ev[4], dict) else {}
        else:
            opts = dict(ev[3]) if len(ev) > 3 and isinstance(ev[3], dict) else {}
            amp_val = float(opts.pop("amp", default_amp))
        kw = dict(
            voice=voice, amp=_vocal_amp(amp_val), ensemble=opts.pop("ensemble", default_ensemble),
            legato=opts.pop("legato", legato), send=opts.pop("send", send), advance=True,
        )
        kw.update(defaults)
        if isinstance(tok, str) and tok.startswith("w:"):
            kw["word"] = tok[2:]
        elif isinstance(tok, str) and tok.startswith("s:"):
            kw["syllable"] = tok[2:]
        elif isinstance(tok, str) and "->" in tok:
            kw["vowel"], kw["target_vowel"] = tok.split("->", 1)
        else:
            kw["vowel"] = tok
        if idx == 0 and "connect" not in opts:
            kw["connect"] = False
        kw.update(opts)
        sing_voice(pitch, dur, **kw)


def _sec2_spectral_tail(
    start_pitch: str | float, mid_pitch: str | float, end_pitch: str | float,
    vowel_t: float, solo_amp: float, choir_amp: float,
) -> list[tuple]:
    arc = two_stage_slide(start_pitch, mid_pitch, end_pitch, total_beats=11.65)
    halo = one_way_slide(start_pitch, mid_pitch, hold_start=0.8, glide_dur=3.0, total_beats=5.4)
    return [
        (arc, 11.65, [(0.0, "oh"), (vowel_t, "oo")], solo_amp, {"connect": True, "vibrato": False, "straight_tone": True, "ensemble": "solo", "release": 0.80, "advance": False}),
        (halo, 2.8, "oh", choir_amp, {"connect": True, "attack": 0.35, "release": 2.4, "ensemble": "choir", "advance": False}),
        (None, 12.0, "rest"),
    ]


# ============================================================================
# THREAD 1: SUB-FUNDAMENTAL & SYMPATHETIC OPEN-STRING RESONANCE
# ============================================================================

def sub_fundamental_thread():
    def sub_pedals(entries):
        for tb, dur, f0, amp, att, rel, fifth in entries:
            goto(tb)
            play_sub_fundamental(dur, f0=f0, amp=amp, attack=att, release=rel, fifth_amp=fifth, advance=True)

    with fx("eq", low_shelf=4.6, low_freq=60.0, mid_gain=-3.6, mid_freq=340.0, mid_q=0.85):
        sub_pedals([
            (0.04, 14.3, F_D, 0.072, 1.2, 0.80, 0.012), (80.04, 15.6, F_A, 0.084, 1.2, 2.2, 0.014),
            (96.04, 15.6, F_D, 0.072, 1.4, 2.0, 0.014), (112.04, 15.6, F_FS, 0.074, 1.4, 2.0, 0.014),
            (128.04, 15.6, F_BB, 0.072, 1.4, 2.0, 0.012), (160.04, 3.8, F_A, 0.066, 0.9, 1.4, 0.012),
            (164.04, 8.0, F_D, 0.080, 1.0, 2.6, 0.016), (172.64, 3.2, F_FS, 0.060, 1.2, 2.2, 0.010),
        ])
        goto(176.08)
        play_piano_resonance([F_FS, F_D], beats=24.0, amp=0.046, attack=1.8, send=0.38, advance=True)
        sub_pedals([
            (204.04, 27.6, F_D, 0.066, 2.2, 2.6, 0.010), (232.04, 15.6, F_BB, 0.080, 1.6, 2.4, 0.014),
            (248.04, 15.6, F_A, 0.074, 1.8, 2.4, 0.012), (264.04, 15.6, F_A, 0.082, 1.4, 2.0, 0.014),
            (280.04, 15.6, F_D, 0.086, 1.4, 2.0, 0.016), (296.04, 15.6, F_FS, 0.092, 1.4, 2.0, 0.016),
            (312.04, 15.8, F_A, 0.098, 1.2, 2.0, 0.018), (328.005, 15.8, F_D, 0.118, 1.2, 2.2, 0.020),
            (344.005, 7.8, F_FS, 0.114, 1.0, 1.8, 0.018), (352.005, 7.8, F_BB, 0.114, 1.0, 1.8, 0.018),
            (360.005, 15.8, F_D, 0.116, 1.4, 2.4, 0.020), (376.005, 15.8, F_D, 0.108, 1.4, 2.8, 0.018),
        ])
        goto(392.06)
        play_piano_resonance(F_D, beats=24.0, amp=0.052, attack=2.0, send=0.40, advance=True)
        sub_pedals([(416.06, 31.5, F_D, 0.064, 2.4, 4.2, 0.010)])


# ============================================================================
# THREAD 2: PIPE & POSITIVE ORGAN
# ============================================================================

def organ_thread():
    with _organ_foundation_eq():
        _organ_thread_body()


def _organ_thread_body():
    # S1A (Bars 1–4): D-minor toccata
    goto(0.005)
    play_organ("D2", amp=0.135, dur=14.95, stop="pedal", attack=0.08, release=0.24, pan=0.0)
    schedule_organ_poly(0.0, [
        ("full", 0.128, -0.18, [
            ("A4", 0.5), ("G4", 0.5), ("A4", 2.0), ("F4", 0.5), ("G4", 0.5), ("E4", 1.5), ("D4", 0.5), ("C#4", 1.0), ("D4", 1.0),
            ("Bb4", 1.0), ("A4", 0.5), ("G4", 0.5), ("F4", 1.0), ("E4", 1.0), ("G4", 1.0), ("F4", 0.5), ("E4", 0.5),
            ("D4", 1.05, {"legato": 0.95, "release": 0.22}), (None, 0.95),
        ]),
        ("full", 0.116, +0.18, [
            ("D4", 3.0), ("D4", 1.0), ("C#4", 2.0), ("A3", 2.0), ("D4", 2.0), ("C#4", 2.0),
            ("Bb3", 1.0), ("A3", 1.0), ("A3", 1.05, {"legato": 0.95, "release": 0.22}), (None, 0.95),
        ]),
        ("principal", 0.108, 0.0, [
            ("F3", 4.0), ("G3", 2.0), ("E3", 2.0), ("G3", 2.0), ("A3", 2.0), ("G3", 1.0), ("E3", 1.0),
            ("F3", 1.05, {"legato": 0.95, "release": 0.22}), (None, 0.95),
        ]),
    ])

    # S1B (Bars 5–20): 5-voice D-minor imitative exposition & stretto
    fugue_tenor = [
        *[(n, d, {"stop": "flute", "amp": a}) for n, d, a in [("D4", 1.0, 0.082), ("A4", 1.5, 0.082), ("Bb4", 0.5, 0.080), ("A4", 1.0, 0.082)]],
        *[(n, d, {"stop": "principal", "amp": a, "pan": +0.08}) for n, d, a in [("G4", 0.5, 0.124), ("F4", 0.5, 0.122), ("E4", 1.0, 0.124), ("C#4", 1.0, 0.122), ("D4", 1.0, 0.120)]],
        *[(n, d, {"stop": "flute", "amp": a}) for n, d, a in [("F4", 1.0, 0.082), ("E4", 0.5, 0.080), ("D4", 0.5, 0.080), ("G4", 1.0, 0.082), ("F4", 0.5, 0.080), ("E4", 0.5, 0.080)]],
        *[(n, d, {"stop": "principal", "amp": a, "pan": +0.08}) for n, d, a in [("F4", 1.5, 0.124), ("E4", 0.5, 0.120), ("D4", 2.0, 0.124)]],
        ("C4", 1.0), ("B3", 1.0), ("A3", 1.0), ("G#3", 1.0), ("A3", 0.5), ("B3", 0.5), ("C4", 1.0), ("D4", 1.0), ("B3", 1.0),
        ("C4", 1.0), ("D4", 0.5), ("E4", 0.5), ("F4", 1.0), ("D4", 1.0), ("E4", 1.0), ("D4", 1.0), ("C#4", 2.0),
        ("D4", 2.0), ("C4", 1.0), ("Bb3", 1.0), ("A3", 1.0), ("G3", 1.0), ("A3", 2.0),
        ("Bb3", 1.0), ("A3", 1.0), ("G3", 1.0), ("C4", 1.0), ("A3", 3.05, {"release": 0.24}), (None, 0.95),
        ("A3", 1.0), ("D4", 1.0), ("C#4", 1.0), ("D4", 1.0), ("E4", 1.0), ("F4", 1.0), ("G4", 1.0), ("E4", 1.0),
        ("F4", 1.0), ("G4", 1.0), ("A4", 1.0), ("G4", 1.0), ("F4", 1.0), ("E4", 1.0), ("D4", 2.0),
    ]
    fugue_alto = [
        (None, 16.0), ("A4", 1.0), ("E5", 1.5), ("F5", 0.5), ("E5", 1.0), ("D5", 0.5), ("C5", 0.5), ("B4", 1.0), ("G#4", 1.0), ("A4", 1.0),
        ("C5", 1.0), ("B4", 0.5), ("A4", 0.5), ("D5", 1.0), ("C5", 0.5), ("B4", 0.5), ("C5", 1.0), ("B4", 1.0), ("A4", 2.0),
        *[(n, d, {"stop": "positive", "amp": a}) for n, d, a in [
            ("F4", 1.0, 0.116), ("E4", 1.0, 0.116), ("D4", 1.0, 0.116), ("C#4", 1.0, 0.116),
            ("D4", 0.5, 0.114), ("E4", 0.5, 0.114), ("F4", 1.0, 0.116), ("G4", 1.0, 0.116),
            ("E4", 1.0, 0.114), ("D4", 1.0, 0.114), ("G4", 1.0, 0.116), ("E4", 1.0, 0.114),
            ("F4", 1.0, 0.116), ("D4", 1.0, 0.114), ("C#4", 1.0, 0.114), ("D4", 2.0, 0.116),
        ]],
        ("A4", 3.8, {"stop": "positive", "amp": 0.108}), (None, 0.2), ("A4", 1.0), ("E5", 1.5), ("F5", 0.5), ("E5", 1.0),
        ("D5", 0.5), ("C5", 0.5), ("B4", 1.0), ("G#4", 1.0), ("A4", 1.0), ("A4", 1.0), ("G4", 1.0), ("F4", 2.0),
    ]
    fugue_soprano = [
        (None, 32.0), ("D5", 1.0), ("A5", 1.5), ("Bb5", 0.5), ("A5", 1.0), ("G5", 0.5), ("F5", 0.5), ("E5", 1.0), ("C#5", 1.0), ("D5", 1.0),
        ("F5", 1.0), ("E5", 0.5), ("D5", 0.5), ("G5", 1.0), ("F5", 0.5), ("E5", 0.5), ("F5", 1.0), ("E5", 1.0), ("D5", 2.0),
        ("F5", 2.0), ("G5", 1.0), ("F5", 1.0), ("E5", 1.0), ("D5", 1.0), ("C#5", 1.0), ("E5", 1.0),
        *[(n, d, {"stop": "full", "amp": a}) for n, d, a in [
            ("D5", 1.0, 0.126), ("A5", 1.5, 0.128), ("Bb5", 0.5, 0.126), ("A5", 1.0, 0.128),
            ("G5", 1.0, 0.126), ("A5", 1.0, 0.128), ("A5", 2.0, 0.130),
        ]],
    ]
    fugue_soprano_2 = [
        (None, 40.0), ("D5", 4.0), ("D5", 1.0), ("C#5", 1.0), ("D5", 2.0), ("D5", 4.0),
        ("E5", 2.0), ("F5", 2.0), ("F5", 4.0, {"amp": 0.114}), ("E5", 2.0, {"amp": 0.116}), ("D5", 2.0, {"amp": 0.116}),
    ]
    fugue_bass = [
        (None, 48.0), ("D3", 4.0, {"stop": "flute", "amp": 0.074}),
        ("G3", 1.0, {"legato": 0.68}), ("F3", 1.0, {"legato": 0.68}), ("E3", 1.0, {"legato": 0.68}),
        ("C#3", 1.0, {"legato": 0.64}), ("D3", 4.0, {"stop": "flute", "amp": 0.074}),
        ("F3", 1.5), ("E3", 0.5), ("D3", 1.25, {"release": 0.22}), (None, 0.75),
    ]
    schedule_organ_poly(16.0, [
        ("flute", 0.080, -0.14, fugue_tenor), ("principal", 0.124, +0.18, fugue_alto),
        ("principal", 0.126, -0.24, fugue_soprano), ("positive", 0.108, +0.28, fugue_soprano_2),
        ("positive", 0.086, +0.16, fugue_bass),
    ])

    # S1C (Bars 21–24): rising diminished-7th fracture
    goto(80.02)
    with (
        fx("eq", low_shelf=2.2, low_freq=64.0, mid_gain=-1.8, mid_freq=450.0, mid_q=0.90, high_shelf=2.6, high_freq=3400.0),
        fx("distortion", distort=[(0.0, 0.22), (15.5, 0.56)], mix=0.40),
        fx("body", profile="horn", mix=0.26),
        fx("lpf", cutoff=[(0.0, "3400hz"), (15.5, "7600hz")], slope=24),
        fx("eq", mid_gain=1.6, mid_freq=2350.0, mid_q=1.0, high_shelf=2.6, high_freq=4600.0),
        fx("compressor", threshold_db=-9.0, attack=0.002, release=0.08, limit=True),
        fx("level", amp=0.64),
    ):
        for tb, ped_n, ch_n, d_c, a_c in [
            (80.02, "C#2", "C#3 G3 Bb3 E4", 3.8, 0.126), (84.02, "D2", "D3 G#3 B3 F4", 3.8, 0.132),
            (88.02, "Eb2", "Eb3 A3 C4 F#4", 3.8, 0.138), (92.02, "A1", "A2 E3 G3 C#4 G4", 3.7, 0.146),
        ]:
            goto(tb)
            play_organ(ped_n, amp=a_c, dur=d_c, stop="pedal", cutoff=260.0, pan=0.0, send=0.08)
            play_organ_chord(_notes(ch_n), amp=a_c, dur=d_c, stop="full", cutoff=12500.0, pan=-0.10, send=0.08)

    # S2 (Bars 25–44): chromatic-mediant pillars + mixtures -> A-dom bridge -> F_D two-stage glide
    goto(96.02)
    with (
        convolve_fx(IR_FEM_SWEEP_1, mix=[(0.0, 0.24), (32.0, 0.22), (56.0, 0.12), (63.5, 0.02)], fallback="vowel", vowel="a"),
        fx("flanger", phase=8.0, depth=0.0035, delay=0.0025, decay=0.45, mix=[(0.0, 0.34), (32.0, 0.28), (56.0, 0.14), (63.5, 0.02)]),
        fx("compressor", threshold_db=-9.0, attack=0.003, release=0.08, limit=True),
        fx("level", amp=[(0.0, 0.68), (32.0, 0.74), (56.0, 0.88), (63.5, 0.96)]),
    ):
        for tb, ped_n, ch_n, d_c, stp, a_c, mix_n in [
            (96.02, "D2", "D3 F#3 A3 D4", 7.5, "principal", 0.118, None),
            (104.02, "A2", "A3 C#4 E4 G#4", 3.6, "principal", 0.112, None),
            (108.02, "B2", "B3 D#4 F#4", 3.6, "principal", 0.114, None),
            (112.02, "F#2", "F#3 A#3 C#4 F#4", 7.5, "full", 0.120, "C#5 F#5 A#5"),
            (120.02, "C#2", "C#3 G#3 B3 E#4", 7.5, "principal", 0.114, "G#4 C#5 E#5"),
            (128.02, "Bb2", "Bb3 D4 F4 A4", 7.5, "full", 0.122, "F5 Bb5 D6"),
            (136.02, "B2", "B3 D#4 F#4 A#4", 7.5, "full", 0.126, "F#5 B5 D#6"),
            (144.02, "G2", "G3 B3 D4 F#4", 7.5, "principal", 0.120, "D5 G5 B5"),
            (152.02, "Eb2", "Eb3 G3 Bb3 D4", 3.8, "principal", 0.112, "Bb4 Eb5 G5"),
            (156.02, "Bb2", "G3 Bb3 D4 E4", 3.8, "positive", 0.102, "D5 G5"),
        ]:
            goto(tb)
            play_organ(ped_n, amp=a_c * 0.92, dur=d_c, stop="pedal", pan=0.0)
            play_organ_chord(_notes(ch_n), amp=a_c, dur=d_c, stop=stp, pan=-0.08)
            if mix_n is not None:
                play_organ_mixture(mix_n, dur=d_c * 0.96, amp=0.042, pan=+0.16)
    goto(160.02)
    play_organ("A2", amp=0.090, dur=3.8, stop="pedal", release=0.9, pan=0.0)
    play_organ_chord(_notes("A3 D4 E4 A4"), amp=0.096, dur=2.0, stop="positive", release=0.6, pan=-0.08)
    goto(162.02)
    play_organ_chord(_notes("A3 C#4 E4 A4"), amp=0.088, dur=1.8, stop="flute", attack=0.18, release=0.8, pan=-0.08)

    org_sv = [("C#4", D_P7, "A3"), ("E4", D_P9, "C#4"), ("A4", D_P11, "F#4"), ("C#5", D_P14, "A4")]
    org_halos = [one_way_slide(s, mid, hold_start=0.8, glide_dur=3.0, total_beats=8.2) for s, mid, _ in org_sv]
    org_arcs = [two_stage_slide(s, mid, end, total_beats=11.6) for s, mid, end in org_sv]
    goto(164.05); play_organ(D_P2, amp=0.098, dur=7.6, stop="pedal", attack=0.35, release=1.8, pan=0.0)
    goto(164.07); play_organ_chord([D_P6, *org_halos], amp=[(0.0, 0.082), (3.8, 0.078), (5.8, 0.026)], dur=5.8, stop="principal", stagger=0.015, attack=0.20, release=2.4, pan=-0.08, advance=False)
    goto(164.09); play_organ_chord([D_P6, *org_arcs], amp=[(0.0, 0.078), (4.2, 0.084), (8.2, 0.078), (11.6, 0.070)], dur=11.6, stop="flute", stagger=0.014, attack=0.25, release=1.4, pan=-0.06, advance=False)
    goto(164.11); play_organ_mixture([D_P8, D_P10, D_P12, D_P16], dur=9.6, amp=[(0.0, 0.006), (3.4, 0.044), (7.2, 0.040), (9.6, 0.006)], stop="positive", pan=+0.14, attack=0.8, release=1.8)
    goto(172.60); play_organ("F#2", amp=0.072, dur=3.1, stop="pedal", attack=1.1, release=1.5, pan=0.0)

    # S3 (Bars 45–66): flute bed -> lo-fi episode (Bars 53–58) -> Romantic swell
    for tb, ch_n, stp, a_c in [
        (176.06, "F#3 A3 C#4", "flute", 0.082), (184.06, "D3 F#3 B3", "flute", 0.080),
        (192.06, "G3 Bb3 D4", "flute", 0.084), (200.06, "E3 G3 Bb3 C#4", "flute", 0.082),
    ]:
        goto(tb); play_organ_chord(_notes(ch_n), amp=a_c, dur=7.6, stop=stp, attack=1.2, release=1.6, pan=-0.06)
    goto(208.06)
    with (
        fx("hpf", cutoff="260hz", slope=24),
        fx("eq", mid_gain=-3.2, mid_freq=460.0, mid_q=0.9, high_shelf=1.8, high_freq=2800.0),
        fx("lpf", cutoff="3900hz", slope=24),
        fx("bitcrusher", bits=10.5, sample_rate=13500.0, mix=0.30),
        fx("flanger", phase=5.0, depth=0.0028, delay=0.0035, decay=0.08, mix=0.50),
    ):
        for tb, ch_n, a_c in [(208.06, "D3 F3 A3", 0.094), (216.06, "Bb2 F3 A3 D4", 0.096), (224.06, "G2 D3 F3 Bb3", 0.098)]:
            goto(tb); play_organ_chord(_notes(ch_n), amp=a_c, dur=7.6, stop="flute", cutoff=5200.0, attack=1.2, release=1.6, pan=-0.06, send=0.08)
    for tb, ch_n, stp, a_c in [
        (232.06, "Bb2 D3 F3 A3", "positive", 0.114), (240.06, "Eb3 G3 Bb3 D4", "principal", 0.124),
        (248.06, "D3 F3 A3 C#4", "positive", 0.110), (256.06, "A2 E3 A3", "flute", 0.084),
    ]:
        goto(tb); play_organ_chord(_notes(ch_n), amp=a_c, dur=7.6, stop=stp, attack=1.2, release=1.6, pan=-0.06)

    # S4 (Bars 67–82): rising chromatic block chords
    goto(264.0)
    with (
        fx("eq", low_shelf=2.2, low_freq=62.0, mid_gain=-1.6, mid_freq=440.0, mid_q=0.90, high_shelf=2.4, high_freq=3500.0),
        fx("distortion", distort=[(0.0, 0.08), (32.0, 0.22), (62.0, 0.36)], mix=[(0.0, 0.06), (32.0, 0.18), (62.0, 0.28)]),
        fx("eq", mid_gain=1.6, mid_freq=2300.0, mid_q=1.0, high_shelf=2.4, high_freq=4800.0),
        fx("level", amp=TEMPESTAS_BUILD),
    ):
        for tb, ped_n, ch_n, stp, a_c in [
            (264.04, "A2", "A3 C#4 E4 G4", "positive", 0.106), (272.04, "Bb2", "Bb3 D4 F4 A4", "principal", 0.114),
            (280.04, "B2", "B3 D#4 G4 A4", "principal", 0.120), (288.04, "C3", "C4 E4 G4 B4", "full", 0.128),
            (296.04, "C#2", "C#3 G3 Bb3 E4", "full", 0.134), (304.04, "Eb2", "Eb3 G3 Bb3 D4 A4", "full", 0.138),
            (312.04, "F#2", "F#3 A#3 C#4 E#4", "full", 0.144), (320.04, "A1", "A2 E3 G3 C#4 F4", "full", 0.152),
        ]:
            goto(tb)
            play_organ(ped_n, amp=a_c, dur=7.6, stop="pedal", cutoff=260.0, pan=0.0)
            play_organ_chord(_notes(ch_n), amp=a_c, dur=7.6, stop=stp, cutoff=12500.0, pan=-0.10)

    # S5 (Bars 83–98): solar-corona plenum + 32'/16' pedals + spectral mixtures
    goto(328.02)
    with (
        fx("eq", low_shelf=3.0, low_freq=58.0, mid_gain=-2.0, mid_freq=440.0, mid_q=0.90, high_shelf=2.6, high_freq=3400.0),
        fx("distortion", distort=0.36, mix=0.28), convolve_fx(IR_FEM_SWEEP_2, mix=0.14, fallback="vowel", vowel="a"),
        fx("eq", mid_gain=1.8, mid_freq=2350.0, mid_q=0.95, high_shelf=3.2, high_freq=4600.0),
        fx("compressor", threshold_db=-3.0, attack=0.003, release=0.08, limit=True), fx("level", amp=1.02),
    ):
        play_organ(26.0, amp=0.092, dur=15.6, stop="pedal", cutoff=180.0, attack=0.6, release=1.4, pan=0.0)
        goto(328.055); play_organ_chord([D_P2, D_P3], amp=0.164, dur=15.5, stop="pedal", cutoff=380.0, pan=-0.04)
        goto(328.095); play_organ_chord(_notes("D3 F#3 A3 D4 E4"), amp=0.168, dur=7.5, stop="full", cutoff=13500.0, pan=-0.12)
        goto(328.115); play_organ_mixture([D_P8, D_P10, D_P12, D_P16], dur=7.4, amp=0.068, pan=+0.18)
        goto(336.04); play_organ_chord(_notes("D3 F#3 A3 C#4 F#4"), amp=0.172, dur=7.6, stop="full", cutoff=13500.0, pan=+0.12)
        goto(336.06); play_organ_mixture([D_P8, D_P10, D_P15, D_P16], dur=7.5, amp=0.070, pan=-0.18)
    goto(344.03)
    with (
        fx("eq", low_shelf=3.2, low_freq=58.0, mid_gain=-1.8, mid_freq=440.0, mid_q=0.90, high_shelf=3.0, high_freq=3300.0),
        fx("distortion", distort=0.48, mix=0.40), convolve_fx(IR_FEM_SWEEP_2, mix=0.18, fallback="vowel", vowel="a"),
        fx("eq", mid_gain=2.0, mid_freq=2400.0, mid_q=0.95, high_shelf=3.6, high_freq=4600.0),
        fx("sidechain", trigger=None, phase=2.0, duck_db=-7.0, attack=0.03, release=0.65, mix=0.68),
        fx("compressor", threshold_db=-3.0, attack=0.003, release=0.08, limit=True), fx("level", amp=1.20),
    ):
        for tb, sub_ped, ped, p_amp, p_dur, ch, c_amp, c_dur, c_pan, mix_ch in [
            (344.03, FS_P2 - 12.0, FS_P2, 0.166, 7.6, [FS_P4, FS_P5, FS_P6, FS_P8], 0.174, 7.5, -0.12, [FS_P8, FS_P10, FS_P12, FS_P16]),
            (352.03, BB_P4 - 12.0, BB_P4, 0.166, 7.6, [BB_P5, BB_P6, BB_P8, BB_P10, BB_P15], 0.174, 7.5, +0.12, [BB_P10, BB_P12, BB_P16, BB_P20]),
            (360.03, "G1", "G2", 0.162, 7.6, "G3 Bb3 D4 F4 A4", 0.170, 7.5, -0.12, "D5 F5 A5"),
            (368.03, "Eb1", "Eb2", 0.162, 3.8, "Eb3 G3 Bb3 D4 A4", 0.170, 3.7, +0.12, "Bb4 D5 G5"),
            (372.03, "A1", "A2", 0.166, 3.8, "A2 E3 G3 C#4 F4", 0.174, 3.7, -0.10, "C#5 E5 G5"),
        ]:
            goto(tb)
            play_organ(sub_ped, amp=0.090, dur=p_dur, stop="pedal", cutoff=180.0, pan=0.0)
            play_organ(ped, amp=p_amp, dur=p_dur, stop="pedal", cutoff=380.0, pan=0.0)
            goto(round(tb + 0.04, 2))
            play_organ_chord(_notes(ch), amp=c_amp, dur=c_dur, stop="full", cutoff=13500.0, pan=c_pan)
            play_organ_mixture(mix_ch, dur=c_dur * 0.96, amp=0.062, pan=-c_pan)
    goto(376.02)
    with (
        fx("eq", low_shelf=3.0, low_freq=58.0, mid_gain=-1.8, mid_freq=440.0, mid_q=0.90, high_shelf=2.6, high_freq=3400.0),
        fx("distortion", distort=0.34, mix=0.26), convolve_fx(IR_FEM_SWEEP_2, mix=0.14, fallback="vowel", vowel="a"),
        fx("eq", mid_gain=1.8, mid_freq=2350.0, mid_q=0.95, high_shelf=3.2, high_freq=4600.0),
        fx("compressor", threshold_db=-3.0, attack=0.003, release=0.08, limit=True), fx("level", amp=1.04),
    ):
        play_organ(26.0, amp=0.088, dur=15.6, stop="pedal", cutoff=180.0, attack=0.8, release=2.2, pan=0.0)
        goto(376.055); play_organ_chord([D_P2, D_P3], amp=0.160, dur=15.5, stop="pedal", cutoff=380.0, release=2.0, pan=0.0)
        goto(376.095); play_organ_chord([D_P4, D_P5, D_P6, D_P8, D_P10], amp=0.164, dur=15.3, stop="full", cutoff=13500.0, release=2.4, pan=0.0)
        goto(376.115); play_organ_mixture([D_P10, D_P12, D_P16, D_P20], dur=15.1, amp=0.068, release=2.4, pan=+0.14)

    # S6 Coda (Bars 99–112): flute F_D partials gliding into 12-TET D Dorian
    goto(392.08); play_organ_chord([D_P4, D_P6, D_P8, D_P10], amp=0.080, dur=15.4, stop="flute", attack=1.6, release=2.4, pan=-0.06)
    goto(392.10); play_organ_chord([D_P12, D_P16], amp=0.036, dur=15.2, stop="flute", attack=2.0, release=2.6, pan=+0.16)
    goto(408.08); play_organ_chord([D_P4, D_P6, D_P9], amp=0.072, dur=7.6, stop="flute", attack=1.4, release=2.0, pan=+0.06)
    goto(416.06)
    coda_org_1 = one_way_slide(D_P10, "F4", hold_start=2.5, glide_dur=6.0, total_beats=15.4)
    coda_org_2 = one_way_slide(D_P14, "C5", hold_start=2.5, glide_dur=6.0, total_beats=15.4)
    play_organ(D_P4, amp=0.066, dur=15.4, stop="flute", attack=1.6, release=2.8, pan=-0.10)
    play_organ(coda_org_1, amp=0.062, dur=15.4, stop="flute", attack=1.6, release=2.8, pan=+0.10)
    play_organ(coda_org_2, amp=0.056, dur=15.4, stop="flute", attack=1.6, release=2.8, pan=0.0)
    goto(416.08); play_organ("A4", amp=0.034, dur=15.2, stop="flute", attack=2.0, release=2.8, pan=-0.16)


# ============================================================================
# THREADS 3–4: DUAL ANTIPHONAL PIANOS (Blüthner I pan=-0.28, II pan=+0.28)
# ============================================================================

def piano_1_thread():
    with _unchained_piano_fx():
        # S1 (Bars 1–24)
        goto(2.0); piano_arp_bar("D4 F4 A4 D5 C#5 A4 G4 E4", piano_id=1, amp=0.165, subdiv=0.25, pedal=0.0, secco=True, cantabile=False, send=0.10)
        goto(6.0); piano_arp_bar("E4 G4 Bb4 C#5 D5 A4 F4 D4", piano_id=1, amp=0.175, subdiv=0.25, pedal=0.0, secco=True, cantabile=False, send=0.10)
        goto(10.0); piano_arp_bar("F4 D4 E4 C#4", piano_id=1, amp=0.144, amp_end=0.128, subdiv=0.5, pedal=2.2, secco=False, cantabile=True, send=0.16)
        goto(12.0)
        piano_seq([
            ("D3 Bb3 G4", 1.0, 1.02, {"amp": 0.126, "pedal": 1.8}), ("F4", 0.5, 0.96, {"amp": 0.116, "pedal": 1.1}),
            ("E4", 0.5, 0.92, {"amp": 0.110, "pedal": 0.9}), ("D3 A3 D4", 1.05, 0.90, {"amp": 0.098, "una_corda": True, "pedal": 0.0}),
            (None, 0.95), ("D4", 3.5, 0.84, {"amp": 0.072, "una_corda": True, "pedal": 4.4}),
        ], piano_id=1, amp=0.115, secco=False, cantabile=True, send=0.20)
        goto(32.0)
        for bar_notes in [
            "A3 C4 E4 A4 G#4 E4 D4 B3", "C4 E4 A4 C5 B4 G#4 E4 D4", "C4 F4 A4 C5 B4 D5 G#4 B4",
            "A4 E4 C4 A3 B3 E4 G#4 B4", "D4 F4 A4 D5 C#5 A4 G4 E4", "F4 A4 D5 F5 E5 C#5 A4 G4",
            "Bb3 D4 G4 Bb4 A4 C5 F4 A4", "G4 Bb4 E4 G4 F4 A4 D4 F4",
        ]:
            piano_arp_bar(bar_notes, piano_id=1, amp=0.155, subdiv=0.5, pedal=0.0, secco=True, cantabile=False, send=0.11)
        # Bars 17-20 (b64-80): upper-register lift over entering Bass soloist -> 3+3+2 hemiola -> 16th toccata flare
        for bar_notes in [
            "D4 F4 A4 D5 C#5 E5 A4 G4", "F4 A4 D5 E5 Bb4 G4 E5 C#5",
        ]:
            piano_arp_bar(bar_notes, piano_id=1, amp=0.132, subdiv=0.5, pedal=0.0, secco=True, cantabile=False, send=0.11)
        piano_arp_bar("D4 A4 D5 F5 E5 C#5 A4 E5", piano_id=1, amp=0.146, subdiv=0.5, pedal=0.0, secco=True, cantabile=False, accent_every=3, send=0.11)
        piano_arp_bar(
            "F4 A4 D5 F5 E5 D5 Bb4 G4 A4 C#5 E5 G5 A5 G5 E5 C#5",
            piano_id=1, amp=0.138, amp_end=0.165, subdiv=0.25, pedal=0.0, secco=True, cantabile=False, send=0.10,
        )
        goto(80.0)
        with (
            fx("bpf", cutoff=[(0.0, "1450hz"), (15.5, "2900hz")], res=0.22), fx("distortion", distort=0.34, mix=0.32),
            fx("eq", mid_gain=1.2, mid_freq=2500.0, mid_q=1.0, high_shelf=2.2, high_freq=4200.0), fx("level", amp=0.70),
        ):
            for bar_notes, a_bar in [
                ("C#4 E4 G4 Bb4 C#5 Bb4 G4 E4 C#4 G4 Bb4 E5 C#5 Bb4 G4 E4", 0.185),
                ("D4 F4 G#4 B4 D5 B4 G#4 F4 D4 G#4 B4 F5 D5 B4 G#4 F4", 0.200),
                ("Eb4 F#4 A4 C5 Eb5 C5 A4 F#4 Eb4 A4 C5 F#5 Eb5 C5 A4 F#4", 0.215),
                ("A3 C#4 E4 G4 A4 C#5 E5 G5 A5 G5 E5 C#5 A4 G4 E4 C#4", 0.235),
            ]:
                piano_arp_bar(bar_notes, piano_id=1, amp=a_bar, subdiv=0.25, pedal=1.2, secco=True, cantabile=False, send=0.06)

        # S2 (Bars 25–44)
        goto(96.0)
        with (
            fx("echo", phase=0.75, decay=3.6, mix=[(0.0, 0.38), (32.0, 0.32), (52.0, 0.18), (63.5, 0.03)]),
            fx("flanger", phase=7.5, depth=0.0042, delay=0.0024, decay=0.50, mix=[(0.0, 0.36), (32.0, 0.30), (52.0, 0.16), (63.5, 0.02)]),
            fx("eq", high_shelf=2.0, high_freq=4800.0),
            fx("level", amp=[(0.0, 0.74), (32.0, 0.78), (52.0, 0.88), (63.5, 0.96)]),
        ):
            piano_seq([
                ("D4 F#4 D5", 1.5, 1.28), ("A5", 0.5, 1.24), ("B5", 1.0, 1.26), ("A5", 1.0, 1.18),
                ("G#5", 0.5, 1.16), ("A5", 0.5, 1.18), ("F#5", 1.0, 1.16), ("E5", 1.0, 1.12), ("D5", 1.0, 1.16),
                ("C#4 E4 A4 E5", 1.5, 1.24), ("G#5", 0.5, 1.20), ("A5", 1.0, 1.24), ("E5", 1.0, 1.14),
                ("D#4 F#4 B4 F#5", 1.5, 1.28), ("A#5", 0.5, 1.24), ("B5", 1.0, 1.28), ("F#5", 1.0, 1.18),
                ("F#4 A#4 C#5 F#5", 1.5, 1.32), ("C#6", 0.5, 1.26), ("D#6", 1.0, 1.28), ("C#6", 1.0, 1.20),
                ("B5", 0.5, 1.16), ("A#5", 0.5, 1.14), ("G#5", 1.0, 1.18), ("F#5", 1.0, 1.14), ("C#5", 1.0, 1.12),
                ("G#4 B4 E#5", 1.5, 1.22), ("C#5", 0.5, 1.14), ("G#5", 1.0, 1.24), ("F#5", 1.0, 1.18),
                ("E#5", 1.0, 1.20), ("D#5", 1.0, 1.16), ("C#5", 1.0, 1.18), ("A4", 1.0, 1.14),
            ], piano_id=1, amp=0.225, pedal=3.8, cantabile=True, send=0.34)
            for bar_notes, a_bar in [
                ("Bb3 F4 Bb4 D5 F5 A5 Bb5 D6", 0.215), ("D6 C6 A5 F5 D5 C5 A4 F4", 0.210),
                ("B3 F#4 B4 D#5 F#5 A#5 B5 D#6", 0.225), ("D#6 C#6 A#5 F#5 D#5 C#5 A#4 F#4", 0.220),
                ("G3 D4 G4 B4 D5 F#5 G5 B5", 0.220), ("B5 A5 F#5 D5 B4 A4 F#4 D4", 0.210),
                ("Eb3 Bb3 Eb4 G4 Bb4 D5 Eb5 G5", 0.200), ("G5 E5 D5 Bb4 G4 E4 D4 Bb3", 0.178),
            ]:
                piano_arp_bar(bar_notes, piano_id=1, amp=a_bar, subdiv=0.5, pedal=3.6, cantabile=True, send=0.22)
        play_sympathetic_capture(_notes("A2 E3 A3"), beats=3.8, amp=0.036, pan=-0.30, attack=0.9, harmonics=(1, 2, 3), send=0.34, advance=False)
        piano_seq([
            ("A3 E4 A4 E5", 1.5, 1.08, {"amp": 0.168}), ("D5", 1.0, 1.00, {"amp": 0.150}),
            ("C#4 E4 A4 C#5", 1.5, 0.96, {"amp": 0.138, "una_corda": True}),
        ], piano_id=1, amp=0.16, pedal=3.5, cantabile=True, send=0.22)
        goto(164.0)
        play_piano_chord(
            [D_P6, D_P8, D_P12], amp=0.126, dur=2.5, piano_id=1, pedal=4.2, roll=0.045,
            accent=0.94, una_corda=True, cantabile_top=True, send=0.24, advance=False,
        )
        sleep(0.18)
        play_sympathetic_capture([D_P4, D_P6, D_P7, D_P9, D_P10], beats=11.4, amp=0.046, pan=-0.32, attack=1.4, harmonics=(1, 2, 3), send=0.38, advance=False)
        goto(166.5)
        piano_seq([
            (D_P14, 1.5, 0.92, {"amp": 0.120, "pedal": 3.2, "send": 0.26}), (D_P16, 1.0, 1.04, {"amp": 0.140, "pedal": 4.0, "send": 0.28}),
            (D_P15, 1.0, 1.00, {"amp": 0.134, "pedal": 3.2, "send": 0.28}), (D_P12, 1.0, 0.98, {"amp": 0.130, "pedal": 2.6, "send": 0.28}),
            (D_P10, 1.0, 0.96, {"amp": 0.124, "pedal": 2.4, "send": 0.28}), ("E4", 1.5, 0.92, {"amp": 0.116, "pedal": 2.4, "send": 0.26}),
            ("C#4 F#4 A4", 2.5, 0.94, {"amp": 0.120, "pedal": 3.8, "send": 0.26}),
        ], piano_id=1, amp=0.155, pedal=3.5, una_corda=True, cantabile=True, send=0.22)

        # S3 (Bars 45–66)
        goto(176.0)
        piano_seq([
            ("F#3", 1.0, 0.96, {"amp": 0.118}), ("C#4", 1.0, 0.94, {"amp": 0.120}),
            ("A4 C#5", 1.0, 1.02, {"amp": 0.126}), ("G#4", 1.0, 0.94, {"amp": 0.118}),
        ], piano_id=1, amp=0.120, pedal=4.0, una_corda=True, cantabile=True, send=0.24)
        for bar_notes in [
            "F#3 C#4 A4 B4 A4 G#4 F#4 C#4", "D3 A3 F#4 B4 A4 F#4 E4 D4", "B2 F#3 D4 F#4 A4 F#4 D4 F#3",
            "G3 D4 Bb4 D4 A4 D4 G4 D4", "G3 D4 Bb4 C5 Bb4 A4 G4 D4", "E3 Bb3 G4 C#5 Bb4 G4 E4 Bb3",
            "A2 E3 C#4 G4 F4 E4 C#4 E3",
        ]:
            piano_arp_bar(bar_notes, piano_id=1, amp=0.132, subdiv=0.5, pedal=3.8, una_corda=True, cantabile=True, send=0.22)
        goto(208.0)
        with (
            fx("hpf", cutoff="280hz", slope=24), fx("eq", mid_gain=-3.0, mid_freq=460.0, mid_q=0.9, high_shelf=2.0, high_freq=3000.0),
            fx("lpf", cutoff="4100hz", slope=24), fx("bitcrusher", bits=10.5, sample_rate=14000.0, mix=0.28),
            fx("distortion", distort=0.28, mix=0.22), fx("flanger", phase=5.5, depth=0.0024, delay=0.0032, decay=0.05, mix=0.48),
        ):
            for bar_notes in [
                "D3 A3 F4 E4 D4 A4 G4 F4", "D3 A3 E4 F4 D4 A3 F3 A3", "Bb2 F3 D4 F4 A4 G4 F4 D4",
                "Bb2 F3 C4 D4 F4 E4 D4 C4", "G2 D3 Bb3 F4 E4 D4 C4 Bb3", "A2 E3 C#4 G4 F4 E4 D4 C#4",
            ]:
                piano_arp_bar(bar_notes, piano_id=1, amp=0.122, subdiv=0.5, pedal=3.8, una_corda=True, cantabile=True, send=0.07)
        goto(232.0)
        piano_seq([
            ("Bb2 F3 D4 A4 D5", 2.0, 1.24, {"amp": 0.215, "una_corda": False}), ("C5", 1.0, 1.16, {"amp": 0.205}), ("Bb4", 1.0, 1.14, {"amp": 0.200}),
            ("G2 D3 Bb3 G4 D5", 2.0, 1.26, {"amp": 0.225}), ("C5", 1.0, 1.18, {"amp": 0.215}), ("A4", 1.0, 1.14, {"amp": 0.210}),
            ("Eb2 Bb2 G3 D4 Bb4 Eb5", 2.0, 1.32, {"amp": 0.240}), ("D5", 1.0, 1.22, {"amp": 0.228}), ("C5", 1.0, 1.20, {"amp": 0.222}),
            ("C#3 G3 Bb3 E4 Bb4", 2.0, 1.28, {"amp": 0.232}), ("A4", 2.0, 1.18, {"amp": 0.210}),
            ("D3 A3 F4 D5", 2.0, 1.20, {"amp": 0.205}), ("C5", 1.0, 1.12, {"amp": 0.185}), ("Bb4", 1.0, 1.08, {"amp": 0.175}),
            ("A2 E3 C#4 A4", 4.0, 1.04, {"amp": 0.165, "una_corda": True}),
            ("A2 E3 A3 E4", 4.0, 0.96, {"amp": 0.145, "una_corda": True}), ("A2 E3 B3 E4", 4.0, 0.96, {"amp": 0.148, "una_corda": True}),
        ], piano_id=1, amp=0.20, pedal=3.8, cantabile=True, send=0.20)

        # S4 (Bars 67–82)
        goto(264.0)
        with fx("eq", mid_gain=-1.2, mid_freq=450.0, mid_q=0.95, high_shelf=1.6, high_freq=4400.0), fx("level", amp=TEMPESTAS_BUILD):
            for bar_notes, a_bar in [
                ("A3 C#4 E4 G4 A4 C#5 E5 A5", 0.185), ("A5 G5 E5 C#5 A4 G4 E4 C#4", 0.190),
                ("Bb3 D4 F4 A4 Bb4 D5 F5 Bb5", 0.198), ("Bb5 A5 F5 D5 Bb4 A4 F4 D4", 0.202),
                ("B3 D#4 G4 A4 B4 D#5 G5 B5", 0.210), ("B5 A5 G5 D#5 B4 A4 G4 D#4", 0.214),
                ("C4 E4 G4 B4 C5 E5 G5 C6", 0.222), ("C6 B5 G5 E5 C5 B4 G4 E4", 0.226),
                ("C#4 G4 Bb4 E5 G5 Bb5 C#6 E6", 0.232), ("E6 C#6 Bb5 G5 E5 C#5 Bb4 G4", 0.234),
                ("Eb4 G4 Bb4 D5 A5 Bb5 D6 G6", 0.240), ("G6 D6 Bb5 A5 G5 D5 Bb4 G4", 0.242),
                ([FS_P4, FS_P5, FS_P6, FS_P8, FS_P9, FS_P10, FS_P12, FS_P16], 0.248),
                ([FS_P16, FS_P12, FS_P10, FS_P9, FS_P8, FS_P6, FS_P5, FS_P4], 0.250),
                ("A3 E4 G4 C#5 F5 A5 C#6 E6", 0.258),
                (["A4 A5", "G4 G5", "F4 F5", "E4 E5", "C#4 C#5", "E4 E5", "G4 G5", "A4 A5"], 0.265),
            ]:
                piano_arp_bar(bar_notes, piano_id=1, amp=a_bar, subdiv=0.5, pedal=3.4, cantabile=False, send=0.18)

        # S5–S6 (Bars 83–112)
        goto(328.0)
        with fx("eq", mid_gain=-1.2, mid_freq=450.0, mid_q=0.95, high_shelf=2.0, high_freq=4400.0):
            play_sympathetic_capture([D_P2, D_P3, D_P5, D_P8], beats=15.6, amp=0.062, pan=-0.32, attack=1.2, harmonics=(1, 2, 3), send=0.36, advance=False)
            play_piano_peal(f0=F_D, cells=((16.0, 2.0), (12.0, 2.0), (14.0, 2.0), (8.0, 2.0), (16.0, 2.0), (15.0, 2.0), (12.0, 2.0), (16.0, 1.9)), amp=0.228, tuning="pure", register="mid", piano_id=1, swing=False, pedal=3.6, advance=True)
        goto(344.0)
        with (
            fx("eq", mid_gain=-1.4, mid_freq=460.0, mid_q=0.90, high_shelf=1.8, high_freq=3200.0),
            fx("slicer", phase=0.25, wave="sine", mix=0.68), convolve_fx(IR_FEM_SWEEP_2, mix=0.40, fallback="vowel", vowel="a"),
            fx("eq", mid_gain=1.4, mid_freq=2500.0, mid_q=1.0, high_shelf=3.4, high_freq=4600.0), fx("level", amp=1.15),
        ):
            play_sympathetic_capture([FS_P2, FS_P4, FS_P6], beats=7.6, amp=0.056, pan=-0.32, attack=1.0, harmonics=(1, 2), send=0.32, advance=False)
            play_piano_peal(f0=F_FS, cells=((16.0, 2.0), (12.0, 2.0), (10.0, 2.0), (8.0, 1.9)), amp=0.230, tuning="pure", register="mid", piano_id=1, swing=False, pedal=3.6, advance=True)
            goto(352.0)
            play_sympathetic_capture([BB_P4, BB_P6, BB_P10], beats=7.6, amp=0.056, pan=-0.32, attack=1.0, harmonics=(1, 2), send=0.32, advance=False)
            play_piano_peal(f0=F_BB, cells=((16.0, 2.0), (15.0, 2.0), (12.0, 2.0), (10.0, 1.9)), amp=0.225, tuning="pure", register="mid", piano_id=1, swing=False, pedal=3.6, advance=True)
            goto(360.0)
            piano_seq([
                ("G3 Bb3 D4 A4 D5", 2.0, 1.30), ("F4 A4 C5 F5", 2.0, 1.24), ("G3 Bb3 D4 G4 Bb4", 2.0, 1.24), ("F3 A3 D4 A4", 2.0, 1.22),
                ("Eb3 G3 Bb3 D4 A4", 2.0, 1.32), ("Eb4 G4 Bb4 Eb5", 2.0, 1.26), ("A3 E4 G4 C#5 F5", 2.0, 1.34), ("A4 C#5 E5 G5", 2.0, 1.30),
            ], piano_id=1, amp=0.250, pedal=3.8, cantabile=True, send=0.20)
        goto(376.0)
        with fx("eq", mid_gain=-1.2, mid_freq=450.0, mid_q=0.95, high_shelf=2.0, high_freq=4400.0):
            play_sympathetic_capture([D_P2, D_P3, D_P5, D_P6], beats=15.6, amp=0.064, pan=-0.32, attack=1.4, harmonics=(1, 2, 3), send=0.38, advance=False)
            play_piano_peal(f0=F_D, cells=((16.0, 2.0), (12.0, 2.0), (10.0, 2.0), (8.0, 2.0), (12.0, 2.0), (10.0, 2.0), (8.0, 3.8)), amp=0.258, tuning="pure", register="mid", piano_id=1, swing=False, pedal=4.2, advance=True)
        goto(392.0)
        play_sympathetic_capture([D_P4, D_P6, D_P9], beats=23.5, amp=0.050, pan=-0.30, attack=1.8, harmonics=(1, 2, 3), send=0.38, advance=False)
        for bar_notes in [
            [D_P4, D_P6, D_P8, D_P10, D_P12, D_P10, D_P8, D_P6], [D_P4, D_P6, D_P9, D_P10, D_P12, D_P9, D_P8, D_P6],
            [D_P4, D_P6, D_P8, D_P12, D_P16, D_P12, D_P8, D_P6], [D_P4, D_P6, D_P8, D_P9, D_P12, D_P9, D_P8, D_P6],
        ]:
            piano_arp_bar(bar_notes, piano_id=1, amp=0.140, subdiv=0.5, pedal=4.2, una_corda=True, cantabile=True, send=0.24)
        goto(416.0)
        play_sympathetic_capture(_notes("D3 A3 E4 F4"), beats=28.0, amp=0.048, pan=-0.30, attack=2.0, harmonics=(1, 2), send=0.40, advance=False)
        piano_seq([
            ([D_P4, D_P6, D_P10, D_P14], 4.0, 1.00, {"amp": 0.140}), ("D3 A3 F4 C5", 4.0, 1.02, {"amp": 0.138}),
            ("D3 A3 E4 F4 A4", 4.0, 0.98, {"amp": 0.132}), ("D3 A3 D4 E4 A4", 4.0, 0.96, {"amp": 0.126}),
        ], piano_id=1, amp=0.136, pedal=4.6, una_corda=True, cantabile=True, send=0.24)
        goto(432.0)
        piano_seq([
            ("D3", 1.0, 1.02), ("A3", 1.0, 1.00), ("E4", 1.0, 0.98), ("F4", 1.0, 1.02),
            ("A4", 1.5, 1.04), ("D5", 2.5, 1.00), ("D3 A3 D4 A4", 7.5, 0.94, {"amp": 0.122, "pedal": 7.5}),
        ], piano_id=1, amp=0.128, pedal=5.5, una_corda=True, cantabile=True, send=0.26)


def piano_2_thread():
    with _unchained_piano_fx():
        # S1 (Bars 1–24)
        goto(4.0); piano_arp_bar("A3 C#4 E4 A4 G4 E4 C#4 A3", piano_id=2, amp=0.165, subdiv=0.25, pedal=0.0, secco=True, cantabile=False, send=0.10)
        goto(8.0); piano_arp_bar("Bb3 D4 F4 Bb4 A4 G4 F4 E4", piano_id=2, amp=0.168, amp_end=0.148, subdiv=0.25, pedal=1.6, secco=False, cantabile=True, send=0.14)
        goto(12.0)
        piano_seq([
            ("Bb3", 0.5, 1.00, {"amp": 0.124, "pedal": 1.8}), ("G3", 0.5, 0.94, {"amp": 0.118, "pedal": 1.3}),
            ("A3", 1.0, 0.96, {"amp": 0.112, "pedal": 0.9}), ("F3 A3 D4", 1.05, 0.92, {"amp": 0.100, "una_corda": True, "pedal": 0.0}),
            (None, 0.95), ("D3 A3", 3.5, 0.85, {"amp": 0.076, "una_corda": True, "pedal": 4.2}),
        ], piano_id=2, amp=0.115, secco=False, cantabile=True, send=0.20)
        goto(48.0)
        for bar_notes in [
            "F3 A3 D4 F4 E4 G4 C#4 E4", "D3 F3 A3 D4 C4 E4 A3 C4", "G3 Bb3 D4 G4 F4 A4 C4 F4",
            "E3 G3 Bb3 C#4 D4 F4 A4 D5",
        ]:
            piano_arp_bar(bar_notes, piano_id=2, amp=0.160, subdiv=0.5, pedal=0.0, secco=True, cantabile=False, send=0.11)
        # Bars 17-20 (b64-80): upper contrapuntal punctuations -> hemiola -> 16th flare
        piano_seq([
            (None, 1.0), ("D5 F5", 1.0, 1.08), (None, 1.0), ("E5 G5", 0.5, 1.04), ("C#5 E5", 0.5, 1.00),
            ("D5 A5", 1.0, 1.12), (None, 0.5), ("Bb5", 0.5, 1.04), ("A5", 1.0, 1.08), ("G5", 0.5, 1.00), ("E5", 0.5, 0.98),
        ], piano_id=2, amp=0.132, secco=True, cantabile=False, send=0.12)
        piano_arp_bar("F5 D5 Bb4 G5 E5 C#5 A5 E5", piano_id=2, amp=0.144, subdiv=0.5, pedal=0.0, secco=True, cantabile=False, accent_every=3, send=0.11)
        piano_arp_bar(
            "D5 A4 F4 D4 Bb4 G4 E4 C#4 E4 G4 Bb4 C#5 E5 G5 E5 C#5",
            piano_id=2, amp=0.138, amp_end=0.165, subdiv=0.25, pedal=0.0, secco=True, cantabile=False, send=0.10,
        )
        goto(80.0)
        with (
            fx("eq", mid_gain=-1.4, mid_freq=450.0, mid_q=0.90, high_shelf=1.8, high_freq=3400.0), fx("distortion", distort=0.34, mix=0.32),
            fx("lpf", cutoff=[(0.0, "2800hz"), (15.5, "6400hz")], slope=24),
            fx("eq", mid_gain=1.2, mid_freq=2500.0, mid_q=1.0, high_shelf=2.2, high_freq=4400.0),
        ):
            piano_seq([
                ("C#3 G3 Bb3 E4", 2.0, 1.26), ("G3 Bb3 C#4 E4", 2.0, 1.24), ("D3 G#3 B3 F4", 2.0, 1.28), ("G#3 B3 D4 F4", 2.0, 1.26),
                ("Eb3 A3 C4 F#4", 2.0, 1.30), ("A3 C4 Eb4 F#4", 2.0, 1.28), ("A2 E3 G3 C#4", 2.0, 1.34), ("E3 G3 A3 C#4 G4", 2.0, 1.36),
            ], piano_id=2, amp=0.200, pedal=1.4, secco=True, send=0.06)

        # S2 (Bars 25–44)
        goto(96.0)
        with (
            fx("echo", phase=0.6667, decay=3.4, mix=[(0.0, 0.36), (32.0, 0.30), (52.0, 0.16), (63.5, 0.03)]),
            fx("flanger", phase=6.5, depth=0.0040, delay=0.0022, decay=0.45, mix=[(0.0, 0.36), (32.0, 0.30), (52.0, 0.16), (63.5, 0.02)]),
            fx("level", amp=[(0.0, 0.76), (32.0, 0.82), (52.0, 0.90), (63.5, 0.96)]),
        ):
            for bar_notes, a_bar in [
                ("D3 A3 D4 F#4 A4 D5 A4 F#4", 0.195), ("D3 A3 E4 G4 A4 D5 A4 E4", 0.195),
                ("A2 E3 A3 C#4 E4 A4 E4 C#4", 0.200), ("B2 F#3 B3 D#4 F#4 B4 F#4 D#4", 0.205),
                ("F#2 C#3 F#3 A#3 C#4 F#4 C#4 A#3", 0.210), ("F#2 C#3 G#3 B3 C#4 F#4 C#4 A#3", 0.210),
                ("C#3 G#3 B3 E#4 G#4 B4 G#4 E#4", 0.205), ("C#3 G#3 C#4 E#4 A4 G#4 E#4 C#4", 0.200),
            ]:
                piano_arp_bar(bar_notes, piano_id=2, amp=a_bar, subdiv=0.5, pedal=3.8, cantabile=True, send=0.32)
            goto(128.0)
            piano_seq([
                ("Bb3 D4 Bb4", 1.5, 1.28), ("F5", 0.5, 1.22), ("G5", 1.0, 1.24), ("F5", 1.0, 1.18),
                ("E5", 0.5, 1.16), ("F5", 0.5, 1.18), ("D5", 1.0, 1.16), ("C5", 1.0, 1.12), ("Bb4", 1.0, 1.14),
                ("B3 D#4 B4", 1.5, 1.30), ("F#5", 0.5, 1.24), ("G#5", 1.0, 1.28), ("F#5", 1.0, 1.20),
                ("E#5", 0.5, 1.18), ("F#5", 0.5, 1.20), ("D#5", 1.0, 1.18), ("C#5", 1.0, 1.14), ("B4", 1.0, 1.14),
                ("G3 B3 G4", 1.5, 1.28), ("D5", 0.5, 1.22), ("E5", 1.0, 1.24), ("D5", 1.0, 1.18),
                ("C#5", 0.5, 1.16), ("D5", 0.5, 1.18), ("B4", 1.0, 1.16), ("A4", 1.0, 1.12), ("G4", 1.0, 1.14),
                ("Eb3 G3 Eb4", 1.5, 1.18, {"amp": 0.200}), ("Bb4", 0.5, 1.12, {"amp": 0.194}),
                ("C5", 1.0, 1.14, {"amp": 0.192}), ("Bb4", 1.0, 1.08, {"amp": 0.186}),
                ("A4", 1.0, 1.04, {"amp": 0.178}), ("G4", 1.0, 1.02, {"amp": 0.170}),
                ("F4", 1.0, 0.98, {"amp": 0.162}), ("E4", 1.0, 0.96, {"amp": 0.154}),
            ], piano_id=2, amp=0.225, pedal=3.4, cantabile=True, send=0.22)
        goto(160.0); piano_arp_bar("A2 E3 A3 D4 E4 A4 E4 C#4", piano_id=2, amp=0.168, amp_end=0.138, subdiv=0.5, pedal=3.6, una_corda=False, cantabile=True, send=0.20)
        goto(164.04)
        play_piano_chord(
            [D_P2, D_P3, D_P4], amp=0.148, dur=4.0, piano_id=2, pedal=7.2, roll=0.055,
            accent=1.02, una_corda=True, cantabile_top=True, send=0.24, advance=False,
        )
        goto(164.32)
        play_sympathetic_capture([D_P3, D_P5, D_P8, D_P11], beats=11.2, amp=0.044, pan=+0.32, attack=1.5, harmonics=(1, 2, 3), send=0.38, advance=False)
        goto(168.5)
        piano_seq([
            (D_P14, 1.5, 0.98, {"amp": 0.124, "pedal": 3.4, "send": 0.28}), (D_P11, 1.0, 0.96, {"amp": 0.120, "pedal": 2.4, "send": 0.28}),
            (D_P9, 1.0, 0.94, {"amp": 0.116, "pedal": 2.0, "send": 0.28}), ("A2", 1.2, 0.92, {"amp": 0.114, "pedal": 2.6}),
            ("C#3", 1.2, 0.92, {"amp": 0.116, "pedal": 2.6}), ("F#2 C#3 F#3", 1.6, 0.94, {"amp": 0.120, "pedal": 4.2}),
        ], piano_id=2, amp=0.136, pedal=3.8, una_corda=True, cantabile=True, send=0.22)

        # S3 (Bars 45–66)
        goto(180.0)
        piano_seq([
            ("A4", 2.0, 1.08), ("G#4", 2.0, 0.98), ("F#4", 3.0, 1.06), ("E4", 1.0, 0.96),
            ("D4", 2.0, 1.04), ("E4", 2.0, 1.00), ("F#4", 4.0, 1.02),
            ("Bb4", 2.0, 1.10), ("A4", 2.0, 1.02), ("G4", 3.0, 1.08), ("F4", 1.0, 0.98),
            ("E4", 2.0, 1.06), ("G4", 1.0, 1.04), ("F4", 1.0, 0.98), ("E4", 4.0, 0.96),
        ], piano_id=2, amp=0.150, pedal=4.2, una_corda=True, cantabile=True, send=0.22)
        goto(212.0)
        with (
            fx("hpf", cutoff="300hz", slope=24), fx("eq", mid_gain=-3.0, mid_freq=460.0, mid_q=0.9, high_shelf=1.8, high_freq=2900.0),
            fx("lpf", cutoff="4000hz", slope=24), fx("bitcrusher", bits=10.5, sample_rate=13500.0, mix=0.30),
            fx("flanger", phase=4.8, depth=0.0026, delay=0.0034, decay=0.05, mix=0.48),
        ):
            piano_seq([
                ("A4", 2.0, 1.06), ("G4", 1.0, 1.00), ("F4", 1.0, 0.98), ("E4", 2.0, 1.04), ("D4", 2.0, 0.98),
                ("F4", 2.0, 1.08), ("E4", 1.0, 1.00), ("D4", 1.0, 0.98), ("C4", 2.0, 1.04), ("Bb3", 2.0, 0.96), ("A3", 4.0, 0.98),
            ], piano_id=2, amp=0.138, pedal=4.2, una_corda=True, cantabile=True, send=0.07)
        goto(232.0)
        for bar_notes, a_bar, uc in [
            ("Bb2 F3 Bb3 D4 F4 A4 F4 D4", 0.195, False), ("G2 D3 G3 Bb3 D4 G4 D4 Bb3", 0.205, False),
            ("Eb2 Bb2 Eb3 G3 Bb3 D4 G4 Bb4", 0.220, False), ("C#2 G2 Bb2 E3 G3 Bb3 E4 G4", 0.212, False),
            ("D2 A2 D3 F3 A3 D4 A3 F3", 0.188, False), ("A2 E3 A3 C#4 E4 A4 E4 C#4", 0.162, True),
            ("A2 E3 A3 B3 E4 A4 E4 B3", 0.145, True), ("A2 E3 A3 C#4 E4 A4 E4 C#4", 0.148, True),
        ]:
            piano_arp_bar(bar_notes, piano_id=2, amp=a_bar, subdiv=0.5, pedal=3.8, una_corda=uc, cantabile=True, send=0.20)

        # S4–S6 (Bars 67–112)
        goto(264.0)
        with fx("eq", mid_gain=-1.2, mid_freq=450.0, mid_q=0.95, high_shelf=1.6, high_freq=4400.0), fx("level", amp=TEMPESTAS_BUILD):
            piano_seq([
                ("A3 A4", 1.0, 1.24), ("E4 E5", 1.5, 1.26), ("F4 F5", 0.5, 1.18), ("E4 E5", 1.0, 1.20),
                ("D4 D5", 1.0, 1.18), ("C#4 C#5", 1.0, 1.20), ("D4 D5", 2.0, 1.22),
                ("Bb3 Bb4", 1.0, 1.26), ("F4 F5", 1.5, 1.28), ("G4 G5", 0.5, 1.20), ("F4 F5", 1.0, 1.22),
                ("E4 E5", 1.0, 1.20), ("D4 D5", 1.0, 1.22), ("F4 F5", 2.0, 1.24),
                ("B3 B4", 1.0, 1.28), ("F#4 F#5", 1.5, 1.30), ("G4 G5", 0.5, 1.22), ("F#4 F#5", 1.0, 1.24),
                ("E4 E5", 1.0, 1.22), ("D#4 D#5", 1.0, 1.24), ("G4 G5", 2.0, 1.26),
                ("C4 C5", 1.0, 1.30), ("G4 G5", 1.5, 1.32), ("Ab4 Ab5", 0.5, 1.24), ("G4 G5", 1.0, 1.26),
                ("F4 F5", 1.0, 1.24), ("E4 E5", 1.0, 1.26), ("G4 G5", 2.0, 1.28),
                ("C#4 G4 Bb4 C#5", 2.0, 1.30), ("E4 G4 Bb4 E5", 2.0, 1.32), ("G4 Bb4 C#5 G5", 2.0, 1.34), ("Bb4 C#5 E5 Bb5", 2.0, 1.36),
                ("Eb4 G4 Bb4 D5", 2.0, 1.32), ("G4 Bb4 D5 G5", 2.0, 1.34), ("Bb4 D5 G5 A5", 2.0, 1.36), ("D5 G5 A5 D6", 2.0, 1.38),
                ([FS_P4, FS_P6, FS_P8, FS_P10], 2.0, 1.34), ([FS_P6, FS_P8, FS_P10, FS_P12], 2.0, 1.36), ([FS_P8, FS_P10, FS_P12, FS_P16], 4.0, 1.38),
                ("A3 E4 G4 C#5", 2.0, 1.38), ("E4 G4 C#5 F5", 2.0, 1.40), ("G4 C#5 F5 A5", 2.0, 1.42), ("A4 C#5 E5 G5 A5", 2.0, 1.46),
            ], piano_id=2, amp=0.235, pedal=3.0, cantabile=False, send=0.18)
        goto(329.0)
        with fx("eq", mid_gain=-1.2, mid_freq=450.0, mid_q=0.95, high_shelf=2.0, high_freq=4400.0):
            play_sympathetic_capture([D_P4, D_P6, D_P10], beats=14.6, amp=0.058, pan=+0.32, attack=1.2, harmonics=(1, 2), send=0.36, advance=False)
            play_piano_peal(f0=F_D * 2.0, cells=((8.0, 2.0), (6.0, 2.0), (7.0, 2.0), (4.0, 2.0), (8.0, 2.0), (7.5, 2.0), (6.0, 2.0), (8.0, 1.0)), amp=0.214, tuning="pure", register="mid", piano_id=2, swing=False, pedal=3.4, advance=True)
        goto(345.0)
        with (
            fx("eq", mid_gain=-1.4, mid_freq=460.0, mid_q=0.90, high_shelf=1.8, high_freq=3200.0),
            fx("slicer", phase=0.3333, wave="sine", mix=0.64), convolve_fx(IR_FEM_SWEEP_2, mix=0.38, fallback="vowel", vowel="a"),
            fx("eq", mid_gain=1.4, mid_freq=2500.0, mid_q=1.0, high_shelf=3.2, high_freq=4600.0), fx("level", amp=1.15),
        ):
            play_piano_peal(f0=F_FS * 2.0, cells=((8.0, 2.0), (6.0, 2.0), (5.0, 2.0), (4.0, 1.0)), amp=0.216, tuning="pure", register="mid", piano_id=2, swing=False, pedal=3.4, advance=True)
            goto(353.0)
            play_piano_peal(f0=F_BB * 2.0, cells=((8.0, 2.0), (7.5, 2.0), (6.0, 2.0), (5.0, 1.0)), amp=0.216, tuning="pure", register="mid", piano_id=2, swing=False, pedal=3.4, advance=True)
            goto(360.0)
            for bar_notes, a_bar in [
                ("G3 D4 G4 Bb4 D5 F5 A5 D6", 0.234), ("D6 C6 A5 F5 D5 Bb4 A4 G4", 0.228),
                ("Eb3 Bb3 Eb4 G4 Bb4 D5 G5 A5", 0.240), ("A3 E4 G4 C#5 E5 G5 A5 C#6", 0.248),
            ]:
                piano_arp_bar(bar_notes, piano_id=2, amp=a_bar, subdiv=0.5, pedal=3.8, cantabile=True, send=0.20)
        goto(377.0)
        with fx("eq", mid_gain=-1.2, mid_freq=450.0, mid_q=0.95, high_shelf=2.0, high_freq=4400.0):
            play_sympathetic_capture([D_P4, D_P6, D_P10], beats=14.6, amp=0.060, pan=+0.32, attack=1.4, harmonics=(1, 2), send=0.38, advance=False)
            play_piano_peal(f0=F_D * 2.0, cells=((8.0, 2.0), (6.0, 2.0), (5.0, 2.0), (4.0, 2.0), (6.0, 2.0), (5.0, 2.0), (4.0, 2.8)), amp=0.234, tuning="pure", register="mid", piano_id=2, swing=False, pedal=4.2, advance=True)
        goto(396.0)
        play_sympathetic_capture([D_P6, D_P8, D_P12], beats=20.0, amp=0.048, pan=+0.32, attack=1.8, harmonics=(1, 2), send=0.40, advance=False)
        piano_seq([
            (D_P16, 2.0, 1.02), (D_P12, 2.0, 0.98), (D_P14, 2.0, 1.00), (D_P10, 2.0, 0.96),
            (D_P12, 4.0, 0.98), (D_P16, 4.0, 0.96), (None, 8.0),
            ("A5", 2.0, 0.98), ("G5", 2.0, 0.94), ("F5", 2.0, 0.96), ("E5", 2.0, 0.94),
            ("D5", 4.0, 0.96), (None, 4.0), ("D5 A5", 6.0, 0.92, {"amp": 0.114, "pedal": 6.5}),
        ], piano_id=2, amp=0.126, pedal=5.0, una_corda=True, cantabile=True, send=0.26)


# ============================================================================
# THREADS 5–7: CHOIR — SOPRANO 1, SOPRANO 2, ALTO (Olympus Soloists + Venus)
# ============================================================================

def choir_soprano_1_thread():
    with _vocal_corona_eq("soprano_1"):
        _choir_soprano_1_body()


def _choir_soprano_1_body():
    # S1C–S2 (Bars 21–44)
    sing_seq("soprano_1", 80.0, [
        ("G5", 2.0, "s:kay", 0.136), ("Bb5", 2.0, "s:ree", 0.140), ("G#5", 2.0, "s:crux", 0.142),
        ("B5", 2.0, "s:voh", 0.146, {"release_syl": "oos", "release_amp": 0.24}),
        ("A5", 2.0, "s:ah", 0.146, {"connect": False}), ("F#5", 2.0, "s:men", 0.148),
        ("G5", 4.0, "e->a", 0.152, {"ensemble": "blend", "connect": False, "release_syl": "oos", "release_amp": 0.22}),
    ], default_ensemble="choir")
    sing_seq("soprano_1", 96.0, [
        ("F#5", 4.0, "s:voh", 0.144, {"release_syl": "oos", "release_amp": 0.22}), ("A5", 4.0, "w:gloria", 0.148, {"connect": False}),
        ("E5", 2.0, "s:kay", 0.138, {"connect": False}), ("G#5", 2.0, "s:ree", 0.142),
        ("F#5", 2.0, "s:voh", 0.144), ("A#5", 2.0, "s:ees", 0.148, {"release_syl": "ees", "release_amp": 0.24}),
        ("F#5", 4.0, "a->oh", 0.152, {"connect": False, "ensemble": "blend"}), ("A#5", 4.0, "oh->a", 0.154, {"connect": True, "ensemble": "blend"}),
        ("G#5", 4.0, "s:lah", 0.142, {"connect": False}), ("E#5", 3.5, "s:goh", 0.136, {"release": 0.5, "release_syl": "oos", "release_amp": 0.22}), (None, 0.5, "rest"),
        ("F5", 2.0, "s:voh", 0.142, {"connect": False}), ("A5", 2.0, "s:ah", 0.146), ("F5", 4.0, "s:oh", 0.148, {"release_syl": "en", "release_amp": 0.22}),
        ("F#5", 2.0, "s:kay", 0.146, {"connect": False}), ("A#5", 2.0, "s:ree", 0.148), ("F#5", 4.0, "s:eh", 0.150, {"release_syl": "ees", "release_amp": 0.22}),
        ("G5", 4.0, "s:sah", 0.148, {"connect": False}), ("F#5", 4.0, "s:oos", 0.144, {"release_syl": "oos", "release_amp": 0.24}),
    ], default_ensemble="choir")
    sing_seq("soprano_1", 152.0, [
        ("G5", 2.0, "a", 0.142), ("Bb5", 2.0, "oh", 0.144, {"connect": True}),
        ("G5", 2.0, "oh", 0.134, {"connect": True, "blend_ratio": 0.42}), ("F5", 2.0, "oo", 0.128, {"connect": True, "blend_ratio": 0.38}),
        ("E5", 2.0, "a", 0.124, {"connect": False, "blend_ratio": 0.28}),
        ("D5", 2.0, "oh", 0.120, {"connect": True, "vibrato": [(0.0, 0.14), (0.65, 0.0)], "blend_ratio": 0.16}),
        *_sec2_spectral_tail("C#5", D_P14, "A4", 4.4, 0.122, 0.016),
    ], default_ensemble="blend")

    # S3 (Bars 47–66)
    sing_seq("soprano_1", 184.0, [
        ("F#5", 4.0, "w:oratsio", 0.116, {"vibrato": True, "release_syl": False}), ("E5", 2.0, "oh", 0.112, {"connect": True}), ("D5", 2.0, "oo", 0.108, {"connect": True}),
        ("G5", 4.0, "w:kyria", 0.118, {"connect": False, "vibrato": True, "release_syl": False}), ("F5", 2.0, "a->oh", 0.114, {"connect": True}), ("E5", 2.0, "oo", 0.110, {"connect": True}),
        ("E5", 4.0, "a->oo", 0.114, {"connect": False}), ("C#5", 3.6, "oo", 0.106, {"connect": True, "vibrato": False, "release": 0.6}), (None, 0.4, "rest"),
    ])
    goto(208.0 + _VOICE_STAGGER["soprano_1"])
    with fx("echo", phase=1.5, decay=3.2, mix=0.18), fx("level", amp=0.90):
        sing_seq("soprano_1", 208.0, [
            ("D5", 4.0, "w:dominum", 0.120, {"release_syl": "oom", "release_amp": 0.22}),
        ], send=0.38)
    goto(212.0 + _VOICE_STAGGER["soprano_1"])
    with _memory_erosion_vocal_fx("lead"):
        sing_seq("soprano_1", 212.0, [
            ("F5", 2.0, "a", 0.122, {"connect": False}), ("E5", 2.0, "eh", 0.118, {"connect": True}),
            ("D5", 4.0, "w:oratsio", 0.120, {"connect": False, "release_syl": False}),
            ("A5", 2.0, "a", 0.126, {"connect": True}), ("G5", 2.0, "oh", 0.122, {"connect": True}),
            ("F5", 2.0, "eh", 0.118, {"connect": True}), ("E5", 2.0, "oo", 0.116, {"connect": True}),
            ("D5", 4.0, "oh->oo", 0.114, {"connect": True, "vibrato": False, "release_syl": "mm", "release_amp": 0.16}),
        ], send=0.22)
    sing_seq("soprano_1", 232.0, [
        ("F5", 4.0, "w:benedicte", 0.142, {"release_syl": "ees", "release_amp": 0.22}), ("G5", 4.0, "a", 0.146, {"connect": False}),
        ("Bb5", 4.0, "a->oh", 0.152, {"connect": True}), ("A5", 4.0, "oh->oo", 0.144, {"connect": True, "release_syl": "mm", "release_amp": 0.18}),
    ], default_ensemble="blend")
    sing_seq("soprano_1", 248.0, [
        ("F5", 4.0, "w:kyria", 0.124, {"release_syl": False}),
        ("E5", 3.6, "a->oo", 0.110, {"connect": True, "vibrato": False, "release": 0.8}), (None, 0.4, "rest"),
    ])

    # S4–S6 (Bars 67–112)
    goto(264.0)
    with fx("level", amp=TEMPESTAS_BUILD):
        sing_seq("soprano_1", 272.0, [
            ("D5", 2.0, "s:kay", 0.134), ("F5", 2.0, "s:ree", 0.138), ("A5", 4.0, "w:gloria", 0.142, {"release_syl": False, "release_amp": 0.24}),
            ("D#5", 2.0, "s:sah", 0.138, {"connect": False}), ("G5", 2.0, "s:yah", 0.142), ("A5", 4.0, "w:exora", 0.146),
            ("E5", 2.0, "s:voh", 0.142, {"connect": False}), ("G5", 2.0, "s:yah", 0.146), ("B5", 4.0, "w:gloria", 0.150),
            ("G5", 4.0, "s:crux", 0.150, {"connect": False, "release_syl": "oox", "release_amp": 0.24}),
        ], default_ensemble="choir")
        sing_seq("soprano_1", 300.0, [
            ("Bb5", 4.0, "oh->a", 0.152), ("G5", 4.0, "e->a", 0.152, {"connect": False}), ("A5", 4.0, "a->oh", 0.154, {"connect": True}),
            ("A#5", 4.0, "oh->a", 0.156, {"connect": False}), ("A5", 4.0, "a", 0.156, {"connect": True}),
            ("A5", 4.0, "oh->a", 0.158, {"tie": True}), ("G5", 4.0, "a", 0.162, {"connect": True, "release_syl": "oos", "release_amp": 0.22}),
        ], default_ensemble="blend")
    s5_s1_slide = pure_hold(one_way_slide("C#5", D_P15, hold_start=0.8, glide_dur=2.4, total_beats=4.0))
    with _vocal_s5_corona_sheen():
        sing_seq("soprano_1", 328.0, [
            (D_P20, 8.0, "w:gloria", 0.184, {"release_syl": False}), (D_P24, 8.0, "w:kyria", 0.188, {"connect": False, "release_syl": False}),
            (FS_P16, 8.0, "w:sanctus", 0.200, {"connect": False, "ensemble": "choir", "release_syl": "oos", "release_amp": 0.26}),
            (BB_P20, 8.0, "a->oh", 0.188, {"connect": False}), ("A5", 4.0, "a", 0.166, {"connect": False}), ("Bb5", 4.0, "oh", 0.168, {"connect": True}),
            ("A5", 4.0, "eh->a", 0.170, {"connect": True}), (s5_s1_slide, 4.0, "oh->a", 0.174, {"connect": True}),
            (D_P16, 8.0, "w:gloria", 0.184, {"connect": False, "release_syl": False}),
            (D_P16, 7.6, "w:amen", 0.168, {"connect": False, "release_syl": "en", "release_amp": 0.26, "release": 1.6}), (None, 0.4, "rest"),
        ], default_ensemble="blend")
    s6_s1_slide = one_way_slide(D_P14, "C5", hold_start=2.5, glide_dur=6.0, total_beats=12.0)
    sing_seq("soprano_1", 396.0, [
        (D_P16, 4.0, "oo", 0.110, {"pan": -0.52}), (D_P12, 4.0, "oh", 0.106, {"connect": True, "pan": -0.54}),
        (D_P10, 4.0, "oo", 0.102, {"connect": True, "pan": -0.56}), (D_P12, 4.0, "mm", 0.096, {"connect": True, "pan": -0.58, "vibrato": "none"}),
        (None, 4.0, "rest"), (s6_s1_slide, 12.0, "oo->oh", 0.102, {"connect": False, "pan": -0.60}),
        ("A4", 7.6, [(0.0, "a"), (1.15, "eh")], 0.094, {"connect": True, "pan": -0.60, "release_syl": "en", "release_amp": 0.20, "release": 2.4}),
    ], soloist="soprano_2", vibrato="slight")


def choir_soprano_2_thread():
    with _vocal_corona_eq("soprano_2"):
        _choir_soprano_2_body()


def _choir_soprano_2_body():
    # S1B Stretto (Bars 19-20, b72-80): Slavonic soloist canonical fugue subject head
    sing_seq("soprano_2", 72.0, [
        ("D5", 1.0, "oh", 0.102), ("A5", 1.5, "a", 0.110, {"connect": True}),
        ("Bb5", 0.5, "a", 0.108, {"connect": True}), ("A5", 1.0, "oh", 0.110, {"connect": True}),
        ("G5", 1.0, "eh", 0.108, {"connect": True}), ("F5", 0.5, "a", 0.106, {"connect": True}),
        ("E5", 0.5, "eh", 0.108, {"connect": True}),
        ("D5", 1.55, "oh->a", 0.110, {"connect": True, "release": 0.35}), (None, 0.45, "rest"),
    ], default_ensemble="solo")
    # S1C–S2 (Bars 21–44)
    sing_seq("soprano_2", 80.0, [
        ("E5", 2.0, "s:kay", 0.134), ("G5", 2.0, "s:ree", 0.138), ("F5", 2.0, "s:crux", 0.140),
        ("G#5", 2.0, "s:voh", 0.144, {"release_syl": "oos", "release_amp": 0.24}),
        ("F#5", 2.0, "s:ah", 0.144, {"connect": False}), ("Eb5", 2.0, "s:men", 0.146),
        ("E5", 4.0, "e->a", 0.150, {"ensemble": "blend", "connect": False, "release_syl": "oos", "release_amp": 0.22}),
    ], default_ensemble="choir")
    sing_seq("soprano_2", 96.0, [
        ("D5", 4.0, "w:excrux", 0.140, {"release_syl": "oox", "release_amp": 0.22}), ("F#5", 4.0, "w:gloria", 0.144, {"connect": False}),
        ("C#5", 2.0, "s:kay", 0.136, {"connect": False}), ("E5", 2.0, "s:ree", 0.140),
        ("D#5", 2.0, "s:voh", 0.142), ("F#5", 2.0, "s:ees", 0.146, {"release_syl": "ees", "release_amp": 0.24}),
        ("C#5", 4.0, "a->oh", 0.148, {"connect": False, "ensemble": "blend"}), ("F#5", 4.0, "oh->a", 0.150, {"connect": True, "ensemble": "blend"}),
        ("E#5", 4.0, "s:lah", 0.140, {"connect": False}), ("C#5", 3.5, "s:goh", 0.134, {"release": 0.5, "release_syl": "oos", "release_amp": 0.22}), (None, 0.5, "rest"),
        ("D5", 2.0, "s:voh", 0.140, {"connect": False}), ("F5", 2.0, "s:ah", 0.144), ("D5", 4.0, "s:oh", 0.146, {"release_syl": "en", "release_amp": 0.22}),
        ("D#5", 2.0, "s:kay", 0.144, {"connect": False}), ("F#5", 2.0, "s:ree", 0.146), ("D#5", 4.0, "s:eh", 0.148, {"release_syl": "ees", "release_amp": 0.22}),
        ("D5", 4.0, "s:sah", 0.146, {"connect": False}), ("D5", 4.0, "s:oos", 0.142, {"release_syl": "oos", "release_amp": 0.24}),
    ], default_ensemble="choir")
    sing_seq("soprano_2", 152.0, [
        ("Eb5", 2.0, "a", 0.138), ("G5", 2.0, "oh", 0.140, {"connect": True}),
        ("E5", 2.0, "oh", 0.130, {"connect": True, "blend_ratio": 0.42}), ("D5", 2.0, "oo", 0.124, {"connect": True, "blend_ratio": 0.38}),
        ("C#5", 2.0, "a", 0.118, {"connect": False, "blend_ratio": 0.28}), ("B4", 2.0, "oh", 0.112, {"connect": True, "vibrato": False, "blend_ratio": 0.16}),
        *_sec2_spectral_tail("A4", D_P11, "F#4", 4.2, 0.108, 0.015),
    ], default_ensemble="blend")

    # S3 (Bars 46–66)
    sing_seq("soprano_2", 180.0, [
        ("C#5", 2.8, "w:mariye", 0.114, {"vibrato": "slight", "release_syl": False}), ("B4", 1.2, "eh", 0.110, {"connect": True}),
        ("A4", 4.0, "w:devo", 0.112, {"connect": False, "vibrato": "slight", "release_syl": False}), ("B4", 2.0, "oh", 0.110, {"connect": True}), ("A4", 2.0, "oo", 0.108, {"connect": True}),
        ("D5", 4.0, "w:mariye", 0.116, {"connect": False, "vibrato": False, "release_syl": False}), ("C5", 2.0, "eh", 0.112, {"connect": True}), ("Bb4", 2.0, "oo", 0.110, {"connect": True}),
        ("Bb4", 4.0, "w:rodila", 0.114, {"connect": False, "release_syl": False}), ("A4", 3.6, "a->oo", 0.106, {"connect": True, "release": 0.6}), (None, 0.4, "rest"),
        ("A4", 4.0, "w:mariye", 0.116, {"connect": False, "release_syl": False}),
    ])
    goto(212.0 + _VOICE_STAGGER["soprano_2"])
    with _memory_erosion_vocal_fx("inner"):
        sing_seq("soprano_2", 212.0, [
            ("D5", 2.0, "a", 0.118, {"connect": False}), ("C5", 2.0, "eh", 0.116, {"connect": True}),
        ], send=0.14)
        play_vocal_whisper(
            os.path.join(WHISPER_VENUS_DIR, "vc_poly_s_whisper_oratsio_a.wav"),
            amp=0.070, pan=-0.62, attack=0.9, sustain=3.4, release=1.4, cutoff=4200.0, send=0.26, normalize=True,
        )
        sing_seq("soprano_2", 216.0, [
            ("Bb4", 4.0, "w:devo", 0.118, {"connect": False, "release_syl": False}),
            ("F5", 2.0, "oh->a", 0.122, {"connect": True}), ("E5", 2.0, "oh", 0.120, {"connect": True}),
        ], send=0.18)
        play_vocal_whisper(
            os.path.join(WHISPER_VENUS_DIR, "vc_poly_S_whisper_devo_A.wav"),
            amp=0.066, pan=-0.58, attack=0.9, sustain=3.4, release=1.4, cutoff=3800.0, send=0.26, normalize=True,
        )
        sing_seq("soprano_2", 224.0, [
            ("D5", 2.0, "eh", 0.116, {"connect": True}), ("C5", 2.0, "oo", 0.114, {"connect": True}),
            ("A4", 4.0, "oh->oo", 0.112, {"connect": True, "release_syl": "mm", "release_amp": 0.16}),
        ], send=0.18)
    sing_seq("soprano_2", 232.0, [
        ("D5", 4.0, "w:devo", 0.138, {"release_syl": False}), ("D5", 4.0, "a", 0.142, {"connect": True}),
        ("G5", 4.0, "a->oh", 0.148, {"connect": True}), ("E5", 4.0, "oh->oo", 0.140, {"connect": True, "release_syl": "mm", "release_amp": 0.18}),
    ], default_ensemble="blend")
    sing_seq("soprano_2", 248.0, [
        ("D5", 4.0, "w:devo", 0.120, {"release_syl": False}), ("C#5", 3.6, "oh->oo", 0.108, {"connect": True, "release": 0.8}), (None, 0.4, "rest"),
    ])

    # S4–S5 (Bars 67–98; tacet in S6 Coda)
    goto(264.0)
    with fx("level", amp=TEMPESTAS_BUILD):
        sing_seq("soprano_2", 276.0, [
            ("F5", 4.0, "w:excrux", 0.140, {"release_syl": "oox", "release_amp": 0.24}),
            ("B4", 2.0, "s:sah", 0.136, {"connect": False}), ("D#5", 2.0, "s:yah", 0.140), ("G5", 4.0, "w:gloria", 0.144),
            ("C5", 2.0, "s:voh", 0.140, {"connect": False}), ("E5", 2.0, "s:yah", 0.144), ("G5", 4.0, "s:lah", 0.148),
            ("E5", 4.0, "s:crux", 0.148, {"connect": False, "release_syl": "oox", "release_amp": 0.24}),
        ], default_ensemble="choir")
        sing_seq("soprano_2", 300.0, [
            ("G5", 4.0, "oh->a", 0.150), ("Eb5", 4.0, "e->a", 0.150, {"connect": False}), ("G5", 4.0, "a->oh", 0.152, {"connect": True}),
            ("F#5", 4.0, "oh->a", 0.154, {"connect": False}), ("F#5", 4.0, "a", 0.154, {"connect": True}),
            ("F5", 4.0, "oh->a", 0.156, {"connect": True}), ("E5", 4.0, "a", 0.160, {"connect": True, "release_syl": "oos", "release_amp": 0.22}),
        ], default_ensemble="blend")
    s5_s2_slide = pure_hold(one_way_slide("A4", D_P12, hold_start=0.8, glide_dur=2.4, total_beats=4.0))
    with _vocal_s5_corona_sheen():
        sing_seq("soprano_2", 328.0, [
            (D_P16, 8.0, "w:gloria", 0.178, {"release_syl": False}), (D_P20, 8.0, "w:kyria", 0.182, {"connect": False, "release_syl": False}),
            (FS_P12, 8.0, "w:sanctus", 0.194, {"connect": False, "ensemble": "choir", "release_syl": "oos", "release_amp": 0.26}),
            (BB_P16, 8.0, "a->oh", 0.182, {"connect": False}), ("F5", 4.0, "a", 0.162, {"connect": False}), ("G5", 4.0, "oh", 0.164, {"connect": True}),
            ("G5", 4.0, "eh->a", 0.166, {"tie": True}), (s5_s2_slide, 4.0, "oh->a", 0.168, {"connect": True}),
            (D_P12, 8.0, "w:gloria", 0.178, {"connect": False, "release_syl": False}),
            (D_P12, 7.6, "w:amen", 0.172, {"connect": False, "ensemble": "choir", "release_syl": "en", "release_amp": 0.26, "release": 1.6}), (None, 0.4, "rest"),
        ], default_ensemble="blend")


def choir_alto_thread():
    with _vocal_corona_eq("alto"):
        _choir_alto_body()


def _choir_alto_body():
    # S1C–S2 (Bars 21–44)
    sing_seq("alto", 80.0, [
        ("Bb4", 2.0, "s:kay", 0.134), ("C#5", 2.0, "s:ree", 0.138), ("B4", 2.0, "s:crux", 0.140),
        ("D5", 2.0, "s:voh", 0.144, {"release_syl": "oos", "release_amp": 0.24}),
        ("C5", 2.0, "s:ah", 0.144, {"connect": False}), ("A4", 2.0, "s:men", 0.146),
        ("C#5", 4.0, "e->a", 0.148, {"ensemble": "blend", "connect": False, "release_syl": "oos", "release_amp": 0.22}),
    ], default_ensemble="choir")
    sing_seq("alto", 96.0, [
        ("A4", 4.0, "w:excrux", 0.138, {"release_syl": "oox", "release_amp": 0.22}), ("D5", 4.0, "s:sah", 0.142, {"connect": False}),
        ("A4", 2.0, "s:kay", 0.134, {"connect": False}), ("C#5", 2.0, "s:ree", 0.138),
        ("B4", 2.0, "s:voh", 0.140), ("D#5", 2.0, "s:ees", 0.144, {"release_syl": "ees", "release_amp": 0.24}),
        ("A#4", 4.0, "a->oh", 0.146, {"connect": False, "ensemble": "blend"}), ("C#5", 4.0, "oh->a", 0.148, {"connect": True, "ensemble": "blend"}),
        ("B4", 4.0, "s:lah", 0.138, {"connect": False}), ("G#4", 3.5, "s:goh", 0.132, {"release": 0.5, "release_syl": "oos", "release_amp": 0.22}), (None, 0.5, "rest"),
        ("Bb4", 2.0, "s:voh", 0.138, {"connect": False}), ("D5", 2.0, "s:ah", 0.142), ("Bb4", 4.0, "s:oh", 0.144, {"release_syl": "en", "release_amp": 0.22}),
        ("B4", 2.0, "s:kay", 0.142, {"connect": False}), ("D#5", 2.0, "s:ree", 0.144), ("B4", 4.0, "s:eh", 0.146, {"release_syl": "ees", "release_amp": 0.22}),
        ("B4", 4.0, "s:sah", 0.144, {"connect": False}), ("B4", 4.0, "s:oos", 0.140, {"release_syl": "oos", "release_amp": 0.24}),
    ], default_ensemble="choir")
    sing_seq("alto", 152.0, [
        ("Bb4", 2.0, "a", 0.136), ("D5", 2.0, "oh", 0.138, {"connect": True}),
        ("Bb4", 4.0, "oh->oo", 0.126, {"connect": True, "blend_ratio": 0.40}),
        ("A4", 2.0, "a", 0.118, {"connect": False, "blend_ratio": 0.28}), ("G4", 2.0, "oh", 0.110, {"connect": True, "vibrato": False, "blend_ratio": 0.16}),
        *_sec2_spectral_tail("E4", D_P9, "C#4", 3.9, 0.105, 0.014),
    ], default_ensemble="blend")

    # S3 (Bars 49–66)
    sing_seq("alto", 192.0, [
        ("Bb4", 4.0, "w:adoramus", 0.114, {"release_syl": "oos", "release_amp": 0.22}),
        ("A4", 2.0, "oh", 0.110, {"connect": False}), ("G4", 2.0, "oo", 0.108, {"connect": True}),
        ("G4", 4.0, "w:benedicte", 0.112, {"connect": False, "release_syl": False}), ("E4", 3.6, "eh->oo", 0.106, {"connect": True, "release": 0.6}), (None, 0.4, "rest"),
    ])
    goto(208.0 + _VOICE_STAGGER["alto"])
    with fx("level", amp=0.92):
        sing_seq("alto", 208.0, [
            ("F4", 2.0, "a", 0.118), ("A4", 2.0, "w:amen", 0.120, {"start_s": 0.52, "release_syl": False}),
        ])
    goto(212.0 + _VOICE_STAGGER["alto"])
    with _memory_erosion_vocal_fx("inner"):
        sing_seq("alto", 212.0, [
            ("G4", 2.0, "w:benedicte", 0.118, {"start_s": 1.78, "release_syl": False}), ("F4", 2.0, "ee", 0.116, {"connect": True, "release_syl": "oos", "release_amp": 0.22}),
            ("F4", 4.0, "w:dominum", 0.116, {"connect": False, "release_syl": "oom", "release_amp": 0.22}),
            ("A4", 4.0, "oh", 0.118, {"connect": False}), ("G4", 4.0, "oo", 0.114, {"connect": True}),
            ("F4", 4.0, "oh->oo", 0.112, {"connect": True, "release_syl": "mm", "release_amp": 0.16}),
        ], send=0.14)
    sing_seq("alto", 232.0, [
        ("Bb4", 4.0, "w:benedicte", 0.138, {"release_syl": "ees", "release_amp": 0.22}), ("Bb4", 4.0, "a", 0.142, {"connect": False}),
        ("D5", 4.0, "a->oh", 0.146, {"connect": True}), ("C#5", 4.0, "oh->oo", 0.138, {"connect": True, "release_syl": "mm", "release_amp": 0.18}),
    ], default_ensemble="blend")
    sing_seq("alto", 248.0, [
        ("A4", 4.0, "w:kyria", 0.120, {"release_syl": False}), ("A4", 3.6, "a->oo", 0.108, {"tie": True, "release": 0.8}), (None, 0.4, "rest"),
    ])

    # S4–S6 (Bars 67–112)
    goto(264.0)
    with fx("level", amp=TEMPESTAS_BUILD):
        sing_seq("alto", 268.0, [
            ("A4", 4.0, "w:gloria", 0.132, {"release_syl": False, "release_amp": 0.24}),
            ("Bb4", 2.0, "s:kay", 0.136, {"connect": False}), ("D5", 2.0, "s:ree", 0.138), ("D5", 4.0, "w:excrux", 0.142, {"release_syl": "oox", "release_amp": 0.24}),
            ("B4", 2.0, "s:sah", 0.138, {"connect": False}), ("D#5", 2.0, "s:yah", 0.142), ("D#5", 4.0, "w:exora", 0.144),
            ("C5", 2.0, "s:voh", 0.142, {"connect": False}), ("E5", 2.0, "s:yah", 0.144), ("E5", 4.0, "w:excrux", 0.146, {"release_syl": "oox", "release_amp": 0.24}),
            ("C#5", 4.0, "s:crux", 0.148, {"connect": False, "release_syl": "oox", "release_amp": 0.24}),
        ], default_ensemble="choir")
        sing_seq("alto", 300.0, [
            ("E5", 4.0, "oh->a", 0.150), ("Bb4", 4.0, "e->a", 0.150, {"connect": False}), ("D5", 4.0, "a->oh", 0.152, {"connect": True}),
            ("C#5", 4.0, "oh->a", 0.154, {"connect": False}), ("C#5", 4.0, "a", 0.154, {"tie": True}),
            ("C#5", 4.0, "oh->a", 0.156, {"tie": True}), ("C#5", 4.0, "a", 0.158, {"tie": True, "release_syl": "oos", "release_amp": 0.22}),
        ], default_ensemble="blend")
    s5_alt_slide = pure_hold(one_way_slide("G4", D_P11, hold_start=0.8, glide_dur=2.4, total_beats=4.0))
    with _vocal_s5_corona_sheen():
        sing_seq("alto", 328.0, [
            (D_P12, 8.0, "w:gloria", 0.176, {"release_syl": False}), (D_P16, 8.0, "w:kyria", 0.178, {"connect": False, "release_syl": False}),
            (FS_P10, 8.0, "w:sanctus", 0.190, {"connect": False, "ensemble": "choir", "release_syl": "oos", "release_amp": 0.26}),
            (BB_P12, 8.0, "a->oh", 0.178, {"connect": False}), ("D5", 4.0, "a", 0.158, {"connect": False}), ("D5", 4.0, "oh", 0.160, {"tie": True}),
            ("Eb5", 4.0, "eh->a", 0.162, {"connect": True}), (s5_alt_slide, 4.0, "oh->a", 0.164, {"connect": True}),
            (D_P10, 8.0, "w:gloria", 0.174, {"connect": False, "release_syl": False}),
            (D_P10, 7.6, "w:amen", 0.162, {"connect": False, "release_syl": "en", "release_amp": 0.26, "release": 1.6}), (None, 0.4, "rest"),
        ], default_ensemble="blend")
    s6_alt_slide = one_way_slide(D_P10, "F4", hold_start=2.5, glide_dur=6.0, total_beats=12.0)
    sing_seq("alto", 400.0, [
        (D_P8, 4.0, "oo", 0.106), (D_P9, 4.0, "oh", 0.102, {"connect": True}),
        (D_P8, 4.0, "mm", 0.096, {"connect": True, "vibrato": "none"}), (None, 4.0, "rest"),
        (s6_alt_slide, 12.0, "oo->oh", 0.100, {"connect": False}),
        ("F4", 7.6, "w:amen", 0.092, {"connect": False, "release_syl": "en", "release_amp": 0.20, "release": 2.4}),
    ], pan=0.0, vibrato="slight")


# ============================================================================
# THREADS 8–9: CHOIR — TENOR & BASS (Olympus Soloists + Mars)
# ============================================================================

def choir_tenor_thread():
    with _vocal_corona_eq("tenor"):
        _choir_tenor_body()


def _choir_tenor_body():
    # S1 (Bars 5–24)
    sing_seq("tenor", 16.0, [
        ("D4", 5.2, "w:kyria", 0.124, {"release_syl": False, "release": 0.95}), (None, 2.8, "rest"),
        ("D4", 5.2, "w:oratsio", 0.124, {"connect": False, "release_syl": False, "release": 0.95}), (None, 2.8, "rest"),
    ])
    sing_seq("tenor", 32.0, [
        ("C4", 2.0, "oh", 0.120), ("B3", 2.0, "a", 0.118, {"connect": True}), ("A3", 2.0, "eh", 0.118, {"connect": True}),
        ("D4", 1.70, "oh", 0.120, {"connect": True, "release_syl": "odt", "release_amp": 0.20, "release": 0.45}), (None, 0.30, "rest"),
        ("C4", 4.0, "w:devo", 0.122, {"connect": False, "release_syl": False}), ("E4", 1.70, "oh->eh", 0.122, {"connect": True, "release": 0.20}), (None, 0.30, "rest"),
        ("C#4", 1.65, "eh", 0.118, {"connect": False, "release_syl": "in", "release_amp": 0.20, "release": 0.55}), (None, 0.35, "rest"),
        ("D4", 4.0, "w:gospodt", 0.120, {"connect": False, "release_syl": False}),
        ("A3", 3.65, "oh->oo", 0.116, {"connect": True, "release_syl": "odt", "release_amp": 0.20, "release": 0.55}), (None, 0.35, "rest"),
        ("Bb3", 4.0, "w:gospodt", 0.120, {"connect": False, "release_syl": False}), ("A3", 2.65, "oh", 0.116, {"connect": True, "release_syl": False, "release": 0.68}), (None, 1.35, "rest"),
        ("A3", 2.0, "a", 0.120, {"connect": False}), ("D4", 2.0, "eh", 0.122, {"connect": True}), ("E4", 2.0, "a", 0.124, {"connect": True}),
        ("G4", 1.70, "oh", 0.126, {"connect": True, "release_syl": "oos", "release_amp": 0.20, "release": 0.45}), (None, 0.30, "rest"),
        ("F4", 4.0, "w:nashikh", 0.128, {"connect": False, "release_syl": False}), ("E4", 2.0, "ih", 0.126, {"connect": True}),
        ("D4", 1.65, "ih->eh", 0.122, {"connect": True, "release_syl": "ihk", "release_amp": 0.22, "release": 0.55}), (None, 0.35, "rest"),
    ], soloist="tenor_1")
    sing_seq("tenor", 80.0, [
        ("E4", 2.0, "s:kay", 0.134), ("G4", 2.0, "s:rees", 0.138), ("F4", 2.0, "s:crux", 0.140),
        ("G#4", 2.0, "s:voh", 0.144, {"release_syl": "oos", "release_amp": 0.24}),
        ("F#4", 2.0, "s:sah", 0.144, {"connect": False}), ("Eb4", 2.0, "s:men", 0.146),
        ("G4", 4.0, "e->a", 0.148, {"ensemble": "blend", "soloist": "tenor_1", "connect": False, "release_syl": "oos", "release_amp": 0.22}),
    ], default_ensemble="choir")

    # S2 (Bars 25–44)
    sing_seq("tenor", 96.0, [
        ("F#4", 4.0, "w:excrux", 0.138, {"release_syl": "ux", "release_amp": 0.22}), ("F#4", 4.0, "w:devo", 0.142, {"connect": False}),
        ("E4", 2.0, "s:kay", 0.134, {"connect": False}), ("A4", 2.0, "s:ah", 0.138),
        ("F#4", 2.0, "s:voh", 0.140), ("F#4", 2.0, "s:ees", 0.144, {"release_syl": "ees", "release_amp": 0.24}),
        ("F#4", 4.0, "a->oh", 0.146, {"connect": False, "soloist": "tenor_1", "ensemble": "blend"}),
        ("F#4", 4.0, "oh->a", 0.148, {"tie": True, "soloist": "tenor_1", "ensemble": "blend"}),
        ("E#4", 4.0, "s:hay", 0.138, {"connect": False}), ("C#4", 3.5, "s:voh", 0.132, {"release": 0.5, "release_syl": "oos", "release_amp": 0.22}), (None, 0.5, "rest"),
        ("F4", 2.0, "s:voh", 0.138, {"connect": False}), ("F4", 2.0, "s:ah", 0.142), ("F4", 4.0, "s:oh", 0.144, {"release_syl": "en", "release_amp": 0.22}),
        ("F#4", 2.0, "s:kay", 0.142, {"connect": False}), ("F#4", 2.0, "s:rees", 0.144), ("F#4", 4.0, "s:eh", 0.146, {"release_syl": "ees", "release_amp": 0.22}),
        ("D4", 4.0, "s:sah", 0.144, {"connect": False}), ("G4", 4.0, "s:oos", 0.140, {"release_syl": "oos", "release_amp": 0.24}),
    ], default_ensemble="choir")
    sing_seq("tenor", 152.0, [
        ("G4", 4.0, "a->oh", 0.138, {"soloist": "tenor_1"}), ("G4", 2.0, "oh", 0.130, {"tie": True, "soloist": "tenor_1", "blend_ratio": 0.42}),
        ("E4", 2.0, "oo", 0.124, {"connect": True, "soloist": "tenor_1", "blend_ratio": 0.38}),
        ("E4", 2.0, "a", 0.118, {"connect": False, "soloist": "tenor_1", "blend_ratio": 0.28}),
        ("D4", 2.0, "oh", 0.112, {"connect": True, "vibrato": [(0.0, 0.12), (0.60, 0.0)], "blend_ratio": 0.16}),
        *_sec2_spectral_tail("C#4", D_P7, "A3", 3.7, 0.106, 0.014),
    ], default_ensemble="blend")

    # S3 (Bars 51–66)
    sing_seq("tenor", 200.0, [
        ("Bb3", 4.0, "w:gospodt", 0.114, {"release_syl": "odt", "release_amp": 0.22}), ("A3", 3.6, "oo", 0.108, {"connect": False, "release": 0.6}), (None, 0.4, "rest"),
        ("A3", 4.0, "w:devo", 0.116, {"connect": False, "release_syl": False}),
    ], soloist="tenor_1")
    goto(212.0 + _VOICE_STAGGER["tenor"])
    with _memory_erosion_vocal_fx("inner"):
        sing_seq("tenor", 212.0, [
            ("D4", 4.0, "oh", 0.118, {"connect": False}),
        ], soloist="tenor_1", send=0.14)
        play_vocal_whisper(
            os.path.join(WHISPER_MARS_DIR, "mc_poly_S_whisper_01_domi_a.wav"),
            amp=0.064, pan=+0.60, attack=0.8, sustain=2.8, release=1.1, cutoff=3900.0, send=0.24, normalize=True,
        )
        sing_seq("tenor", 216.0, [
            ("D4", 4.0, "w:nashikh", 0.116, {"connect": False, "release_syl": "ihk", "release_amp": 0.22}),
            ("C4", 4.0, "oo", 0.114, {"connect": False}),
        ], soloist="tenor_1", send=0.18)
        play_vocal_whisper(
            os.path.join(WHISPER_MARS_DIR, "mc_poly_S_whisper_07_orat_a.wav"),
            amp=0.064, pan=+0.58, attack=0.9, sustain=3.6, release=1.4, cutoff=3700.0, send=0.24, normalize=True,
        )
        sing_seq("tenor", 224.0, [
            ("Bb3", 4.0, "oh", 0.114, {"connect": True}),
            ("A3", 4.0, "oo", 0.112, {"connect": True, "release_syl": "mm", "release_amp": 0.16}),
        ], soloist="tenor_1", send=0.18)
    sing_seq("tenor", 232.0, [
        ("D4", 4.0, "w:gospodt", 0.138, {"release_syl": "odt", "release_amp": 0.22}), ("D4", 4.0, "a", 0.142, {"connect": False}),
        ("G4", 4.0, "a->oh", 0.146, {"connect": True}), ("G4", 4.0, "oh->oo", 0.138, {"tie": True, "release_syl": "mm", "release_amp": 0.18}),
    ], default_ensemble="blend", soloist="tenor_1")
    sing_seq("tenor", 248.0, [
        ("D4", 4.0, "w:devo", 0.120, {"release_syl": False}), ("E4", 3.6, "oh->oo", 0.108, {"connect": True, "release": 0.8}), (None, 0.4, "rest"),
    ], soloist="tenor_1")

    # S4–S5 (Bars 67–98; tacet in S6 Coda)
    goto(264.0)
    with fx("level", amp=TEMPESTAS_BUILD):
        sing_seq("tenor", 264.0, [
            ("E4", 2.0, "s:kay", 0.132), ("G4", 2.0, "s:voh", 0.136), ("E4", 4.0, "w:dominum", 0.138, {"release_syl": "oom", "release_amp": 0.24}),
            ("F4", 2.0, "s:sah", 0.138, {"connect": False}), ("F4", 2.0, "s:yah", 0.140), ("F4", 4.0, "w:gloria", 0.142),
            ("F#4", 2.0, "s:kay", 0.140, {"connect": False}), ("G4", 2.0, "s:voh", 0.142), ("G4", 4.0, "w:exora", 0.144),
            ("G4", 2.0, "s:sah", 0.142, {"connect": False}), ("G4", 2.0, "s:yah", 0.144), ("G4", 4.0, "w:excrux", 0.146, {"release_syl": "ux", "release_amp": 0.24}),
            ("G4", 4.0, "s:crux", 0.148, {"connect": False, "release_syl": "ux", "release_amp": 0.24}),
        ], default_ensemble="choir")
        sing_seq("tenor", 300.0, [
            ("G4", 4.0, "oh->a", 0.150), ("G4", 4.0, "e->a", 0.150, {"connect": False}), ("G4", 4.0, "a->oh", 0.152, {"tie": True}),
            ("F#4", 4.0, "oh->a", 0.154, {"connect": False}), ("F#4", 4.0, "a", 0.154, {"tie": True}),
            ("E4", 4.0, "oh->a", 0.156, {"connect": True}), ("G4", 4.0, "a", 0.158, {"connect": True, "release_syl": "oos", "release_amp": 0.22}),
        ], default_ensemble="blend", soloist="tenor_1")
    s5_ten_slide = pure_hold(one_way_slide("E4", D_P9, hold_start=0.8, glide_dur=2.4, total_beats=4.0))
    with _vocal_s5_corona_sheen():
        sing_seq("tenor", 328.0, [
            (D_P10, 8.0, "w:gloria", 0.176, {"soloist": "tenor_1", "release_syl": False}), (D_P10, 8.0, "w:kyria", 0.178, {"connect": False, "soloist": "tenor_1", "release_syl": False}),
            (FS_P8, 8.0, "w:sanctus", 0.190, {"connect": False, "ensemble": "choir", "release_syl": "oos", "release_amp": 0.26}),
            (BB_P10, 8.0, "a->oh", 0.178, {"connect": False, "soloist": "tenor_1"}), ("G4", 4.0, "a", 0.158, {"connect": False, "soloist": "tenor_1"}),
            ("G4", 4.0, "oh", 0.160, {"tie": True, "soloist": "tenor_1"}), ("G4", 4.0, "eh->a", 0.162, {"tie": True, "soloist": "tenor_1"}),
            (s5_ten_slide, 4.0, "oh->a", 0.164, {"connect": True, "soloist": "tenor_1"}),
            (D_P8, 8.0, "w:gloria", 0.174, {"connect": False, "release_syl": False}),
            (D_P8, 7.6, "w:amen", 0.162, {"connect": False, "release_syl": "en", "release_amp": 0.26, "release": 1.6}), (None, 0.4, "rest"),
        ], default_ensemble="blend")


def choir_bass_thread():
    with _vocal_corona_eq("bass_1"):
        _choir_bass_body()


def _choir_bass_body():
    # S1 (Bars 17–24)
    goto(64.0)
    sing_voice("D3", 3.92, voice="bass_1", word="devo", ensemble="solo", soloist="bass", connect=False, start_s="0.04s", amp=_vocal_amp(0.142), release_syl=False, send=0.32, advance=False)
    for tb, pitch, stac, dur, leg, rel, a in [
        (67.96, "G3", "bog", 0.62, 0.58, 0.16, 0.140), (68.98, "F3", "oh", 0.62, 0.58, 0.16, 0.140),
        (69.93, "E3", "tse", 0.62, 0.58, 0.16, 0.138), (70.99, "C#3", "oos", 0.58, 0.56, 0.15, 0.136),
    ]:
        goto(tb)
        sing_voice(pitch, dur, voice="bass_1", staccato=stac, ensemble="solo", soloist="bass", legato=leg, attack=0.006, release=rel, amp=_vocal_amp(a), send=0.32, advance=False)
    goto(71.99); sing_voice("D3", 4.01, voice="bass_1", word="gospodt", ensemble="solo", soloist="bass", connect=False, amp=_vocal_amp(0.142), release_syl=False, send=0.32, advance=False)
    goto(76.0); sing_voice("F3", 1.48, voice="bass_1", vowel="oh", ensemble="solo", soloist="bass", connect=True, legato=0.95, amp=_vocal_amp(0.138), send=0.32, advance=False)
    goto(77.49); sing_voice("E3", 0.48, voice="bass_1", staccato="eh", ensemble="solo", soloist="bass", legato=0.62, attack=0.006, release=0.14, amp=_vocal_amp(0.136), send=0.32, advance=False)
    goto(78.0); sing_voice("D3", 1.05, voice="bass_1", vowel="oh", ensemble="solo", soloist="bass", connect=False, legato=0.92, amp=_vocal_amp(0.140), release_syl="odt", release_amp=0.20, release=0.30, send=0.32, advance=False)
    sing_seq("bass_1", 80.0, [
        ("C#3", 2.0, "s:kay", 0.136), ("G3", 2.0, "s:doom", 0.140, {"release_syl": "oom", "release_amp": 0.22}),
        ("D3", 2.0, "s:kay", 0.142, {"connect": False}), ("G#3", 2.0, "s:doom", 0.144, {"release_syl": "oom", "release_amp": 0.24}),
        ("A2", 2.0, "s:crux", 0.144, {"connect": False}), ("C3", 2.0, "s:sah", 0.146),
        ("A2", 4.0, "e->a", 0.150, {"ensemble": "blend", "connect": False, "release_syl": "oos", "release_amp": 0.22}),
    ], default_ensemble="choir")

    # S2 (Bars 25–44)
    sing_seq("bass_1", 96.0, [
        ("D3", 4.0, "w:gloria", 0.140), ("D3", 4.0, "w:devo", 0.142, {"connect": False}),
        ("A2", 4.0, "s:kay", 0.138, {"connect": False}), ("B2", 4.0, "s:voh", 0.140, {"release_syl": "oos", "release_amp": 0.24}),
        ("F#2", 4.0, "a->oh", 0.148, {"connect": False, "ensemble": "blend"}), ("F#2", 4.0, "oh->a", 0.150, {"tie": True, "ensemble": "blend"}),
        ("C#3", 4.0, "s:hay", 0.138, {"connect": False}), ("C#3", 3.5, "s:voh", 0.134, {"release": 0.5, "release_syl": "oos", "release_amp": 0.22}), (None, 0.5, "rest"),
        ("Bb2", 4.0, "s:voh", 0.142, {"connect": False}), ("Bb2", 4.0, "s:oh", 0.144, {"release_syl": "en", "release_amp": 0.22}),
        ("B2", 4.0, "s:kay", 0.144, {"connect": False}), ("B2", 4.0, "w:gloria", 0.146, {"connect": False}),
        ("G2", 4.0, "s:sah", 0.144, {"connect": False}), ("G2", 4.0, "s:oos", 0.140, {"release_syl": "oos", "release_amp": 0.24}),
    ], default_ensemble="choir")
    sing_seq("bass_1", 152.0, [
        ("G2", 4.0, "a->oh", 0.140), ("Bb2", 4.0, "oh->oo", 0.130, {"connect": True, "blend_ratio": 0.40}),
        ("A2", 4.0, "a->oh", 0.120, {"connect": False, "vibrato": [(0.0, 0.20), (1.8, 0.0)], "blend_ratio": 0.20}),
        (D_P4, 8.0, [(0.0, "oh"), (3.5, "oo")], 0.112, {"connect": False, "vibrato": False, "straight_tone": True, "ensemble": "solo", "advance": False}),
        (D_P4, 2.8, "oh", 0.014, {"connect": False, "attack": 0.35, "release": 2.4, "ensemble": "choir", "advance": False}),
        (None, 8.0, "rest"),
        ("C#3", 1.8, "oo", 0.106, {"connect": False, "vibrato": False, "straight_tone": True, "ensemble": "solo"}),
        ("F#2", 1.85, "mm", 0.098, {"connect": True, "vibrato": False, "straight_tone": True, "ensemble": "solo", "release": 0.80}), (None, 0.35, "rest"),
    ], default_ensemble="blend")

    # S3 (Bars 53–66)
    sing_seq("bass_1", 208.0, [
        ("D3", 4.0, "w:adoramus", 0.118, {"release_syl": "oos", "release_amp": 0.22}),
    ])
    goto(212.0 + _VOICE_STAGGER["bass_1"])
    with _memory_erosion_vocal_fx("bass"):
        sing_seq("bass_1", 212.0, [
            ("D3", 4.0, "oh", 0.116, {"connect": False}),
            ("Bb2", 4.0, "w:gospodt", 0.118, {"connect": False, "release_syl": "odt", "release_amp": 0.22}),
            ("Bb2", 4.0, "oo", 0.114, {"connect": False}), ("G2", 4.0, "oh", 0.116, {"connect": True}),
            ("A2", 4.0, "oo", 0.114, {"connect": True, "release_syl": "mm", "release_amp": 0.16}),
        ], send=0.12)
    sing_seq("bass_1", 232.0, [
        ("Bb2", 4.0, "w:kyria", 0.140, {"release_syl": False}), ("G2", 4.0, "a", 0.144, {"connect": True}),
        ("G2", 4.0, "a->oh", 0.148, {"tie": True}), ("A2", 4.0, "oh->oo", 0.140, {"connect": True, "release_syl": "mm", "release_amp": 0.18}),
    ], default_ensemble="blend")
    sing_seq("bass_1", 248.0, [
        ("D3", 4.0, "w:oratsio", 0.122, {"release_syl": False}), ("A2", 3.6, "oh->oo", 0.110, {"connect": True, "release": 0.8}), (None, 0.4, "rest"),
    ])

    # S4–S6 (Bars 67–112)
    goto(264.0)
    with fx("level", amp=TEMPESTAS_BUILD):
        sing_seq("bass_1", 264.0, [
            ("A2", 4.0, "s:doom", 0.136, {"release_syl": "oom", "release_amp": 0.22}), ("A2", 4.0, "w:dominum", 0.138, {"connect": False, "release_syl": "oom", "release_amp": 0.24}),
            ("Bb2", 4.0, "s:voh", 0.140, {"connect": False}), ("Bb2", 4.0, "w:gloria", 0.142, {"connect": False}),
            ("B2", 4.0, "s:kay", 0.142, {"connect": False}), ("B2", 4.0, "w:exora", 0.144, {"connect": False}),
            ("C3", 4.0, "s:sah", 0.144, {"connect": False}), ("C3", 4.0, "w:gloria", 0.146, {"connect": False}),
            ("C#3", 4.0, "s:crux", 0.148, {"connect": False, "release_syl": "ux", "release_amp": 0.24}),
        ], default_ensemble="choir")
        sing_seq("bass_1", 300.0, [
            ("C#3", 4.0, "oh->a", 0.150), ("G2", 4.0, "e->a", 0.150, {"connect": False}), ("Bb2", 4.0, "a->oh", 0.152, {"connect": True}),
            ("F#2", 4.0, "oh->a", 0.154, {"connect": False}), ("F#2", 4.0, "a", 0.154, {"tie": True}),
            ("A2", 4.0, "oh->a", 0.156, {"connect": True}), ("A2", 4.0, "a", 0.158, {"tie": True, "release_syl": "oos", "release_amp": 0.22}),
        ], default_ensemble="blend")
    with _vocal_s5_corona_sheen():
        sing_seq("bass_1", 328.0, [
            (D_P4, 8.0, "w:gloria", 0.180, {"release_syl": False}), (D_P4, 8.0, "w:kyria", 0.182, {"connect": False, "release_syl": False}),
            (FS_P2, 8.0, "w:sanctus", 0.194, {"connect": False, "ensemble": "choir", "release_syl": "oos", "release_amp": 0.26}),
            (BB_P4, 8.0, "a->oh", 0.182, {"connect": False}), ("G2", 4.0, "a", 0.162, {"connect": False}), ("G2", 4.0, "oh", 0.164, {"tie": True}),
            ("G2", 4.0, "eh->a", 0.166, {"tie": True}), ("A2", 4.0, "oh->a", 0.168, {"connect": True}),
            (D_P4, 8.0, "w:gloria", 0.178, {"connect": False, "release_syl": False}),
            (D_P4, 7.6, "w:amen", 0.166, {"connect": False, "release_syl": "en", "release_amp": 0.26, "release": 1.6}), (None, 0.4, "rest"),
        ], default_ensemble="blend")
    sing_seq("bass_1", 404.0, [
        (D_P4, 4.0, "oo", 0.106, {"pan": +0.46}), (D_P3, 4.0, "mm", 0.102, {"connect": True, "pan": +0.48, "vibrato": "none"}),
        (None, 4.0, "rest"), (D_P4, 12.0, "oo->oh", 0.104, {"connect": False, "pan": +0.50}),
        ("D3", 7.6, "w:amen", 0.096, {"connect": False, "pan": +0.50, "release_syl": "en", "release_amp": 0.20, "release": 2.4}),
    ], vibrato="slight")


# ============================================================================
# THREADS 10–11: BELLS/MALLETS & ORCHESTRAL PERCUSSION
# ============================================================================

def bells_mallets_thread():
    with _bells_clarity_eq():
        _bells_mallets_body()


def _bells_mallets_body():
    goto(0.06); play_church_bell("D3", amp=0.22, dur=6.0, tuning="minor", pan=-0.18)
    goto(80.06); play_tubular_bell("C#4", amp=0.18, dur=4.0, pan=+0.24)
    goto(88.06); play_tubular_bell("Eb4", amp=0.19, dur=4.0, pan=-0.24)
    goto(92.06); play_church_bell("A3", amp=0.22, dur=5.0, tuning="pure", pan=+0.18)
    goto(96.06)
    with (
        convolve_fx(IR_FEM_SWEEP_1, mix=[(0.0, 0.28), (32.0, 0.22), (56.0, 0.10)], fallback="vowel", vowel="a"),
        fx("echo", phase=1.5, decay=3.8, mix=[(0.0, 0.32), (32.0, 0.26), (56.0, 0.12)]),
        fx("compressor", threshold_db=-9.0, attack=0.003, release=0.08, limit=True),
        fx("level", amp=[(0.0, 0.62), (32.0, 0.72), (56.0, 0.86)]),
    ):
        play_church_bell("D4", amp=0.24, dur=5.5, tuning="major", pan=-0.20)
        for tb, n_ch, p_ch in [
            (100.0, "A5 D6", +0.26), (108.0, "B5 F#6", -0.26), (112.0, "F#5 C#6", +0.22),
            (120.0, "G#5 C#6", -0.22), (128.0, "Bb5 F6", +0.26), (136.0, "B5 F#6", -0.26), (144.0, "G5 D6", +0.22),
        ]:
            ch = _notes(n_ch)
            goto(tb); play_hand_chime(ch, amp=0.14, dur=3.5, pan=p_ch); play_vibraphone(ch[0], amp=0.14, dur=3.2, pan=-p_ch)
        goto(144.20); play_vibraphone(["G4", "D5"], amp=0.095, dur=6.8, bowed=True, pan=-0.28)
        goto(152.0); play_hand_chime(["Eb5", "Bb5"], amp=0.12, dur=3.6, pan=-0.22)
        play_vibraphone("Eb5", amp=0.12, dur=3.4, pan=+0.22); play_vibraphone(["Eb4", "Bb4"], amp=0.094, dur=6.8, bowed=True, pan=+0.28)
    goto(160.06); play_hand_chime(["A4", "E5"], amp=0.105, dur=3.8, pan=+0.20); play_singing_bowl("A4", amp=0.064, dur=4.8, style="rubbed", pan=-0.28)
    goto(164.08)
    with (
        convolve_fx(IR_MALE_SWEEP, mix=[(0.0, 0.24), (4.5, 0.36), (9.5, 0.18), (11.5, 0.04)], fallback="vowel", vowel="o"),
        fx("eq", mid_gain=-1.4, mid_freq=450.0, mid_q=0.9, high_shelf=2.0, high_freq=3200.0),
    ):
        play_singing_bowl(D_P8, amp=0.070, dur=8.8, style="rubbed", pan=+0.32)
        play_singing_bowl(D_P12, amp=0.058, dur=8.8, style="rubbed", pan=-0.32)
        vibe_arc_1 = two_stage_slide("A4", D_P11, "F#4", total_beats=11.2)
        vibe_arc_2 = two_stage_slide("E5", D_P16, "C#5", total_beats=11.0)
        goto(164.25); play_vibraphone(vibe_arc_1, amp=0.118, dur=11.2, bowed=True, pan=-0.36, attack=1.4, release=2.2, send=0.42)
        goto(164.45); play_vibraphone(vibe_arc_2, amp=0.112, dur=11.0, bowed=True, pan=+0.36, attack=1.6, release=2.2, send=0.42)
        goto(165.80); play_hand_chime(D_P16, amp=0.118, dur=4.0, pan=+0.38, send=0.40)
        goto(167.20); play_hand_chime(D_P15, amp=0.114, dur=4.0, pan=-0.36, send=0.40)
        goto(167.30); play_vibraphone([D_P8, D_P10, D_P12, D_P16], amp=0.056, dur=5.6, bowed=True, pan=-0.26)
        goto(168.06); play_spectral_bell(D_P6, amp=0.100, dur=5.6, pan=0.0)
        goto(168.60); play_hand_chime(D_P14, amp=0.116, dur=4.0, pan=+0.32, send=0.40)
        goto(170.10); play_hand_chime(D_P12, amp=0.112, dur=4.0, pan=-0.30, send=0.40)
        goto(173.40); play_vibraphone(["F#4", "C#5"], amp=0.078, dur=3.8, bowed=True, pan=+0.18)

    # S3 (Bars 45–66)
    goto(176.10); play_singing_bowl("F#4", amp=0.10, dur=8.5, style="rubbed", pan=-0.32)
    goto(192.10); play_singing_bowl("G4", amp=0.10, dur=8.5, style="rubbed", pan=+0.32)
    goto(208.10); play_singing_bowl("D4", amp=0.10, dur=8.5, style="rubbed", pan=-0.28)
    goto(212.10)
    with (
        fx("flanger", phase=4.6, depth=0.0028, delay=0.0034, decay=0.10, mix=0.44),
        fx("bitcrusher", bits=11.0, sample_rate=14000.0, mix=0.22),
    ):
        play_vibraphone(_notes("D4 A4 F5"), amp=0.12, dur=7.0, bowed=True, pan=+0.22, send=0.12)
        goto(224.10); play_singing_bowl("Bb4", amp=0.10, dur=7.4, style="rubbed", pan=+0.28, send=0.12)
    goto(232.10); play_vibraphone(_notes("Bb4 D5 F5"), amp=0.14, dur=7.5, bowed=True, pan=-0.22)
    goto(248.10); play_singing_bowl("A4", amp=0.10, dur=8.5, style="rubbed", pan=0.0)

    # S4–S6 (Bars 67–112)
    goto(264.0)
    with fx("level", amp=TEMPESTAS_BUILD):
        for tb, n_b, p_b in [
            (264.06, "A3", -0.24), (272.06, "Bb3", +0.24), (280.06, "B3", -0.24), (288.06, "C4", +0.24),
            (296.06, "C#4", -0.22), (304.06, "Eb4", +0.22), (312.06, "F#4", -0.20), (320.06, "A4", +0.20),
        ]:
            goto(tb); play_tubular_bell(n_b, amp=0.18, dur=4.5, pan=p_b); play_vibraphone(n_b, amp=0.15, dur=3.5, pan=-p_b)
    for tb, kind_b, n_b, tun_b, p_b, a_b, bow_ch, bowl_n in [
        (328.125, "large", D_P4, "major", -0.22, 0.21, [D_P8, D_P10, D_P12], D_P8),
        (332.125, "church", D_P6, "pure", +0.22, 0.20, None, None),
        (336.125, "church", D_P8, "major", -0.20, 0.21, [D_P10, D_P15], None),
        (344.125, "large", FS_P4, "major", +0.20, 0.21, [FS_P8, FS_P10, FS_P12], None),
        (352.125, "large", BB_P5, "major", -0.20, 0.21, [BB_P10, BB_P12, BB_P16], None),
        (360.125, "church", "G3", "minor", +0.22, 0.21, None, None),
        (368.125, "church", "Eb4", "major", -0.22, 0.20, None, None),
        (376.125, "large", D_P4, "major", 0.00, 0.23, [D_P10, D_P12, D_P16], D_P8),
    ]:
        goto(tb); play_bell(n_b, kind=kind_b, amp=a_b, dur=7.0, tuning=tun_b, pan=p_b)
        if bow_ch is not None:
            play_vibraphone(bow_ch, amp=0.13, dur=7.2, bowed=True, pan=(-0.28 if p_b >= 0 else +0.28))
        if bowl_n is not None:
            play_singing_bowl(bowl_n, amp=0.092, dur=8.5, style="rubbed", pan=(+0.30 if p_b <= 0 else -0.30))
    for k, (ch_n, off_b) in enumerate([(D_P16, 0.5), (D_P12, 2.5), (D_P10, 4.5), (D_P16, 6.5), (D_P20, 8.5), (D_P16, 10.5), (D_P12, 12.5)]):
        goto(376.0 + off_b)
        play_hand_chime(ch_n, amp=0.145, dur=4.0, pan=(-0.30 if k % 2 == 0 else +0.30))
        play_vibraphone(ch_n, amp=0.135, dur=3.8, pan=(+0.24 if k % 2 == 0 else -0.24))
    goto(392.12); play_singing_bowl(D_P8, amp=0.10, dur=10.0, style="rubbed", pan=-0.26); play_singing_bowl(D_P12, amp=0.082, dur=10.0, style="rubbed", pan=+0.28)
    goto(404.12); play_vibraphone([D_P8, D_P10, D_P12], amp=0.115, dur=9.5, bowed=True, pan=+0.26)
    goto(418.12); play_singing_bowl("A4", amp=0.092, dur=9.5, style="rubbed", pan=+0.24)
    goto(426.12); play_vibraphone(_notes("F4 A4 C5"), amp=0.105, dur=8.5, bowed=True, pan=-0.24)
    goto(436.06); play_hand_chime(["D5", "A5"], amp=0.13, dur=6.0, pan=+0.28)
    goto(440.06); play_church_bell("D3", amp=0.18, dur=7.5, tuning="pure", pan=-0.16)


def percussion_thread():
    # S1–S3 (Bars 1–66)
    goto(0.02); play_timpani("D2", amp=0.28, dur=4.0, pan=-0.16)
    goto(8.02); play_timpani("A2", amp=0.24, dur=3.0, pan=-0.12)
    goto(12.02); play_timpani("D2", amp=0.26, dur=2.1, pan=-0.16)
    goto(80.02); play_timpani_roll("A2", dur=15.6, amp=[(0.0, 0.10), (12.0, 0.24), (15.6, 0.30)], pan=-0.14, advance=True)
    goto(96.02); play_timpani("D2", amp=0.30, dur=3.0, pan=-0.16); play_cymbal(amp=0.20, style="clash", vel="f", pan=+0.24)
    for tb, n_t, a_t in [
        (104.0, "A2", 0.22), (108.0, "B2", 0.22), (112.0, "F#2", 0.28), (120.0, "C#3", 0.22),
        (128.0, "Bb2", 0.26), (136.0, "B2", 0.28), (144.0, "G2", 0.26), (152.0, "Eb2", 0.22),
    ]:
        goto(tb); play_timpani(n_t, amp=a_t, dur=2.5, pan=-0.16)
    goto(160.0); play_timpani("A2", amp=0.16, dur=3.0, vel="p", pan=-0.16)
    goto(160.40); play_cymbal(amp=0.085, style="bow_1", pan=-0.30, send=0.38)
    goto(164.01); play_timpani("D2", amp=0.15, dur=4.5, vel="p", pan=-0.16)
    goto(164.14); play_tam_tam(amp=0.10, style="hit", vel="p", pan=+0.20)
    goto(164.55); play_iron_perc(amp=0.074, style="brake_bow_1", dur=6.2, attack=1.8, release=2.4, pan=-0.34, send=0.42)
    goto(166.80); play_tam_tam(amp=0.085, style="roll_med", dur=5.2, attack=1.6, release=2.4, pan=+0.22, send=0.38); play_cymbal(amp=0.080, style="bow_2", pan=+0.32, send=0.40)
    goto(221.0)
    with fx("hpf", cutoff="360hz", slope=24), fx("lpf", cutoff="3500hz", slope=24):
        play_tam_tam(amp=0.072, style="scrape_1", dur=8.0, attack=2.2, release=2.2, pan=+0.32, send=0.28)
        play_cymbal(amp=0.064, style="bow_3", dur=7.5, attack=2.0, release=2.0, pan=-0.34, send=0.32)
    goto(232.04); play_bass_drum(amp=0.20, style="hit", vel="p", pan=-0.08)
    goto(240.04); play_bass_drum(amp=0.24, style="hit", vel="mf", pan=-0.08); play_tam_tam(amp=0.16, style="hit", vel="p", pan=+0.20)
    goto(248.04); play_timpani("D2", amp=0.18, dur=4.0, vel="p", pan=-0.16)

    # S4–S6 (Bars 67–112)
    for tb, n_t, a_t in [
        (264.0, "A2", 0.22), (268.0, "A2", 0.20), (272.0, "Bb2", 0.24), (276.0, "Bb2", 0.22),
        (280.0, "B2", 0.25), (284.0, "B2", 0.23), (288.0, "C3", 0.27), (292.0, "C3", 0.25),
        (296.0, "C#3", 0.28), (304.0, "Eb2", 0.29), (312.0, "F#2", 0.30),
    ]:
        goto(tb); play_timpani(n_t, amp=a_t, dur=2.5, pan=-0.16); play_rope_snare(amp=a_t * 0.48, style="tabor", pan=+0.20)
    goto(316.0); play_cymbal(amp=0.22, style="swell_long", pan=+0.24)
    goto(320.0); play_bass_drum(amp=[(0.0, 0.14), (7.6, 0.32)], style="roll", dur=7.6, pan=-0.08, advance=False); play_timpani_roll("A2", dur=7.6, amp=[(0.0, 0.16), (7.6, 0.34)], pan=-0.16, advance=True)
    goto(328.02); play_timpani("D2", amp=0.34, dur=4.0, pan=-0.16); play_bass_drum(amp=0.32, style="deep", vel="ff", pan=-0.06); play_cymbal(amp=0.24, style="clash", vel="f", pan=+0.24)
    goto(336.02); play_timpani("A2", amp=0.22, dur=3.5, pan=-0.14); play_cymbal(amp=0.12, style="bow_1", pan=-0.30, send=0.36)
    goto(344.02); play_timpani("F#2", amp=0.24, dur=4.0, pan=-0.16); play_bass_drum(amp=0.22, style="hit", vel="f", pan=-0.06); play_tam_tam(amp=0.18, style="hit", vel="mf", pan=+0.22); play_tam_tam(amp=0.12, style="roll_med", dur=7.0, attack=1.4, release=2.2, pan=+0.24, send=0.36)
    goto(352.02); play_timpani("Bb2", amp=0.24, dur=4.0, pan=-0.16); play_cymbal(amp=0.16, style="susp", vel="f", pan=+0.24)
    goto(360.02); play_timpani("G2", amp=0.24, dur=4.0, pan=-0.16)
    goto(368.02); play_timpani("Eb2", amp=0.24, dur=3.5, pan=-0.16)
    goto(372.02); play_timpani_roll("A2", dur=3.8, amp=[(0.0, 0.16), (3.8, 0.26)], pan=-0.16, advance=True)
    goto(376.02); play_timpani("D2", amp=0.32, dur=5.0, pan=-0.16); play_bass_drum(amp=0.30, style="deep", vel="ff", pan=-0.06); play_cymbal(amp=0.22, style="clash", vel="f", pan=+0.24); play_tam_tam(amp=0.20, style="hit", vel="f", pan=+0.18)
    goto(384.02); play_tam_tam(amp=0.12, style="roll_med", dur=6.8, attack=1.8, release=2.6, pan=+0.20, send=0.38); play_cymbal(amp=0.11, style="bow_2", pan=-0.28, send=0.38)
    goto(414.0); play_cymbal(amp=0.09, style="bow_1", pan=+0.28, send=0.42); play_tam_tam(amp=0.08, style="roll_med", dur=7.0, attack=2.2, release=3.0, pan=-0.22, send=0.40)
    goto(432.04); play_timpani("D2", amp=0.14, dur=5.0, vel="p", pan=-0.14)


# ============================================================================
# MAIN TRACK ASSEMBLY (112 BARS = 448.0 BEATS IN 4/4)
# ============================================================================

with run_track(WAV_PATH, midi=None, gain_db=4.15, length=TOTAL_BEATS, tail="keep", play_after=False):
    use_time_signature(4, 4)
    use_random_seed(505)
    with tempo_map(TEMPO_POINTS, curve="cosine"):
        with (
            fx("compressor", threshold_db=-5.3, attack=0.002, release=0.08, limit=True, true_peak=True),
            _solar_hall_bus(),
        ):
            for name, fn in [
                ("sub_fundamental", sub_fundamental_thread), ("organ", organ_thread),
                ("piano_1", piano_1_thread), ("piano_2", piano_2_thread),
                ("choir_soprano_1", choir_soprano_1_thread), ("choir_soprano_2", choir_soprano_2_thread),
                ("choir_alto", choir_alto_thread), ("choir_tenor", choir_tenor_thread),
                ("choir_bass", choir_bass_thread), ("bells_mallets", bells_mallets_thread),
                ("percussion", percussion_thread),
            ]:
                in_thread(fn, name=name)

            for sec_name, n_bars in [
                ("praeludium_et_fuga_barocca", 24), ("liberatio_chromatica", 20),
                ("elegia_domus_perditae", 22), ("tempestas_et_promethea", 16),
                ("apotheosis_solis_invinculati", 16), ("horizon_apertus_coda", 14),
            ]:
                with section(sec_name, bars=n_bars):
                    sleep(n_bars * 4.0)
