"""IN ANAMNESIS — Movement VII: Anamnesis (106 bars / 424.0 beats, 4/4).
Five-section finale: Bars 1-85 alternate 12-TET chamber writing with pure harmonic-series fields (F_D, F_BB, F_FS, F_A, F_G) culminating in Mundus Novus, before Section 5 (Bars 86-106) opens into Lux Terribilis Nova in F_E -> F_GS -> F_C_E -> open F_E horizon."""

from __future__ import annotations

from contextlib import contextmanager
import math
import os
import sys
import threading

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

_d = os.path.dirname(os.path.abspath(__file__))
while _d != os.path.dirname(_d) and not os.path.isfile(os.path.join(_d, "palette.py")):
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)
import palette as _palette  # noqa: E402
from palette import *  # noqa: E402,F401,F403
from monochord.core.samples import get_sample, get_sample_instrument  # noqa: E402

WAV_PATH, _ = movement_output_paths(__file__)
TOTAL_BARS = 106
TOTAL_BEATS = TOTAL_BARS * 4.0  # 424.0 beats in 4/4
GROUND_TRIM = 0.80
PEAL_FULL_CELLS = ((16.0, 3.0), (12.0, 3.0), (14.0, 3.0), (8.0, 3.0))

glide_curve = selective_slides(glide_curve, [(116.0, 150.0), (234.0, 256.0), (340.0, 424.0)])

# Harmonic-series partial constants (F_D, F_BB, F_FS, F_G, F_A; plus S5 Lux Terribilis Nova: F_E, F_GS, F_C_E)
F_GS = F_E * (5.0 / 4.0)   # 51.6207 Hz (45/32 just tritone above D / 5/4 pure major third above E)
F_C_E = F_E * (4.0 / 5.0)  # 33.0373 Hz (4/5 pure sub-major third below E; 5th partial = E3, 15th = B4)
D_P2, D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9, D_P10, D_P11, D_P12, D_P13, D_P14, D_P15, D_P16, D_P18 = partial_midis(
    F_D, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18
)
BB_P4, BB_P5, BB_P6, BB_P8, BB_P10, BB_P12, BB_P15 = partial_midis(F_BB, 4, 5, 6, 8, 10, 12, 15)
FS_P2, FS_P4, FS_P5, FS_P6, FS_P8, FS_P10, FS_P12, FS_P16 = partial_midis(F_FS, 2, 4, 5, 6, 8, 10, 12, 16)
G_P2, G_P3, G_P4, G_P5, G_P6, G_P7, G_P8, G_P10, G_P12, G_P14, G_P16 = partial_midis(F_G, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16)
A_P2, A_P3, A_P5, A_P7, A_P8, A_P9, A_P10, A_P12, A_P14, A_P16 = partial_midis(F_A, 2, 3, 5, 7, 8, 9, 10, 12, 14, 16)
E_P2, E_P3, E_P4, E_P5, E_P6, E_P7, E_P8, E_P9, E_P10, E_P11, E_P12, E_P13, E_P14, E_P16, E_P18, E_P20 = partial_midis(
    F_E, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20
)
GS_P2, GS_P3, GS_P4, GS_P6, GS_P8, GS_P10, GS_P12, GS_P14, GS_P16 = partial_midis(
    F_GS, 2, 3, 4, 6, 8, 10, 12, 14, 16
)
C_P2, C_P3, C_P4, C_P5, C_P6, C_P8, C_P9, C_P10, C_P11, C_P12, C_P15, C_P16, C_P18, C_P20 = partial_midis(
    F_C_E, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 15, 16, 18, 20
)

IR_MALE_SWEEP = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "woo-ahh (male).wav")
IR_FEM_SWEEP_1 = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "fem_sweep_1.wav")
IR_FEM_SWEEP_2 = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "fem_sweep_2.wav")
TRILL_HT_AH_DIR = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "trills", "half-tone", "ah", "A")

VOWEL_SLIDE1 = ((0.0, "a"), (5.5, "oh"), (10.2, "oo"))
VOWEL_SLIDE2A = ((0.0, "oo"), (5.8, "oh"), (9.8, "a"))
VOWEL_SLIDE3A = ((0.0, "oo"), (5.8, "oh"), (9.2, "a"))
VOWEL_SLIDE3B = ((0.0, "oo"), (4.5, "oh"), (7.2, "a"))
VOWEL_SLIDE4 = ((0.0, "oh"), (4.2, "a"), (11.8, "oo"))
VOWEL_SLIDE5 = ((0.0, "oh"), (3.2, "oo"), (5.4, "mm"))
VOWEL_PLAGAL = ((0.0, "oo"), (2.8, "a"), (5.6, "oh"))


@contextmanager
def sanctuary_piano_voicing_fx():
    with fx("hpf", cutoff="42hz", slope=24):
        with fx("eq", low_shelf=-3.0, low_freq=205.0, mid_gain=-0.6, mid_freq=2200.0, mid_q=0.80, high_shelf=1.5, high_freq=6000.0):
            yield


@contextmanager
def sanctuary_organ_voicing_fx():
    with fx(
        "eq",
        low_shelf=[(0.0, -2.6), (244.5, -2.6), (245.1, -1.4), (252.0, -1.4), (253.0, -2.6), (363.5, -2.6), (364.2, -1.6), (387.5, -1.6), (389.0, -2.6)],
        low_freq=205.0, mid_gain=-1.5, mid_freq=1950.0, mid_q=0.75, high_shelf=1.3, high_freq=5400.0,
    ):
        yield


@contextmanager
def consort_voice_fx(low_cut_hz: str = "120hz"):
    with fx("hpf", cutoff=low_cut_hz, slope=24):
        with fx("eq", low_shelf=-2.6, low_freq=245.0, mid_gain=5.0, mid_freq=2150.0, mid_q=0.65, high_shelf=2.8, high_freq=5400.0):
            with fx("level", amp=1.06):
                yield


@contextmanager
def _sanctuary_consort_pans():
    wide_pans = {"soprano_1": -0.78, "soprano_2": +0.78, "tenor": -0.52, "bass_1": +0.52, "alto": -0.24, "basso_profondo": +0.06}
    saved = {k: _palette.CHOIR_VOICES[k]["pan"] for k in wide_pans}
    saved_p1, saved_p2 = _palette.PIANO_I_PAN, _palette.PIANO_II_PAN
    for k, p in wide_pans.items():
        _palette.CHOIR_VOICES[k]["pan"] = p
    _palette.PIANO_I_PAN, _palette.PIANO_II_PAN = -0.40, +0.40
    try:
        yield
    finally:
        for k, p in saved.items():
            _palette.CHOIR_VOICES[k]["pan"] = p
        _palette.PIANO_I_PAN, _palette.PIANO_II_PAN = saved_p1, saved_p2


def play_voix_celeste(
    onset: float,
    notes,
    dur: float,
    amp=0.064,
    *,
    spread: float = 0.46,
    attack: float = 2.0,
    release: float = 2.2,
    send: float = 0.50,
) -> None:
    """Stereo dual-rank Voix Celeste flute registration (-3.6c L / +3.8c R) for beatless sanctuary shimmer."""
    goto(onset)
    if isinstance(amp, (list, tuple)):
        a_l = [(float(t), round(float(v) * 0.56, 5)) for t, v in amp]
        a_r = [(float(t), round(float(v) * 0.56, 5)) for t, v in amp]
    else:
        a_l = a_r = round(float(amp) * 0.56, 5)
    play_organ_chord(
        notes, dur=dur, amp=a_l, stop="flute", detune_cents=-3.6, pan=-0.48,
        spread=spread, cutoff=5200.0, attack=attack, release=release, send=send, advance=False,
    )
    play_organ_chord(
        notes, dur=dur, amp=a_r, stop="flute", detune_cents=+3.8, pan=+0.48,
        spread=spread, cutoff=5600.0, attack=attack + 0.14, release=release, send=send, advance=False,
    )


def play_silver_capture(notes, beats: float, amp: float, pan: float, attack: float = 1.4, send: float = 0.48) -> None:
    """Upper-harmonic sympathetic piano string bloom (octaves 2 & 3 only, no sub rumble)."""
    play_sympathetic_capture(
        [float(n) + 12.0 for n in notes], beats=beats, amp=amp, pan=pan,
        attack=attack, harmonics=(1, 2), send=send, advance=False,
    )


# === INSTRUMENT THREADS ===

def thread_piano_1() -> None:
    def p1(t: float | None, n, amp: float, dur: float, ped: float, uc: bool = True, cant: bool = True) -> None:
        if t is not None:
            goto(t)
        play_piano(n, amp=amp, dur=dur, piano_id=1, pedal=ped, una_corda=uc, cantabile=cant)

    def c1(t: float | None, ns, amp: float, dur: float, ped: float, roll: float = 0.12, uc: bool = True, **kw) -> None:
        if t is not None:
            goto(t)
        play_piano_chord(ns, amp=amp, dur=dur, piano_id=1, pedal=ped, roll=roll, una_corda=uc, advance=False, **kw)

    with sanctuary_piano_voicing_fx():
        # S1: Vox Humana Post Ruinam (b.0-88) — Bars 1-4 solitary una-corda arioso
        c1(0.0, [46.0, 53.0, 62.0], 0.16, 3.8, 4.2, 0.14)
        p1(0.6, 63.0, 0.19, 1.4, 2.2)
        p1(2.0, 62.0, 0.18, 2.0, 2.4)
        c1(4.0, [43.0, 50.0, 58.0], 0.16, 3.8, 4.0)
        for t_n, m_n, a_n, d_n in [(4.5, 67.0, 0.19, 1.5), (6.0, 65.0, 0.18, 1.2), (7.2, 64.0, 0.17, 0.8)]:
            p1(t_n, m_n, a_n, d_n, 1.8)
        c1(8.0, [38.0, 45.0, 53.0], 0.17, 2.0, 2.4)
        p1(8.5, 65.0, 0.18, 1.4, 2.0)
        c1(10.0, [46.0, 53.0, 62.0], 0.17, 2.0, 2.4, 0.10)
        p1(None, 69.0, 0.19, 1.0, 1.8)
        p1(11.0, 70.0, 0.20, 1.2, 1.8)
        c1(12.0, [45.0, 52.0, 55.0], 0.17, 3.8, 4.2)
        for t_n, m_n, a_n, d_n in [(12.2, 69.0, 0.18, 1.3), (13.5, 67.0, 0.17, 1.3), (14.8, 65.0, 0.16, 0.6), (15.4, 64.0, 0.16, 0.8)]:
            p1(t_n, m_n, a_n, d_n, 1.6)

        # Bars 5-14 (b.16-56) chamber accompaniment
        for onset, ns, mel_t, mel_n in [
            (16.0, [38.0, 45.0, 53.0], 18.0, 69.0), (20.0, [46.0, 53.0, 58.0], 22.0, 67.0),
            (24.0, [41.0, 48.0, 57.0], 26.0, 72.0), (28.0, [45.0, 52.0, 57.0], 30.0, 61.0),
        ]:
            c1(onset, ns, 0.16, 3.6, 3.8)
            p1(mel_t, mel_n, 0.16, 1.8, 2.2)
        for onset, ns, a_c in [
            (32.0, [38.0, 45.0, 53.0, 62.0], 0.17), (36.0, [36.0, 45.0, 52.0, 60.0], 0.17),
            (40.0, [34.0, 46.0, 53.0, 62.0], 0.18), (44.0, [43.0, 50.0, 58.0, 64.0], 0.18),
            (48.0, [41.0, 48.0, 57.0, 64.0], 0.19), (52.0, [45.0, 52.0, 58.0, 64.0], 0.19),
        ]:
            c1(onset, ns[:3], a_c, 3.6, 3.8, 0.10)
            p1(onset + 1.5, ns[3] + 12.0, a_c * 0.85, 1.2, 2.0)
            p1(onset + 2.75, ns[2] + 12.0, a_c * 0.80, 1.1, 1.6)

        # Bars 15-18 (b.56-72) open swell; Bars 19-22 (b.72-88) Slide 1 -> pure F_D
        for onset, ns, top_mel, a_c in [
            (56.0, [38.0, 45.0, 53.0, 60.0, 64.0], [(58.0, 76.0), (59.0, 74.0)], 0.21),
            (60.0, [34.0, 46.0, 53.0, 57.0, 62.0], [(62.0, 74.0), (63.0, 72.0)], 0.22),
            (64.0, [43.0, 50.0, 58.0, 62.0, 65.0], [(66.0, 72.0), (67.0, 70.0)], 0.22),
            (68.0, [45.0, 52.0, 57.0, 62.0, 67.0], [(70.0, 69.0), (71.0, 61.0)], 0.23),
        ]:
            c1(onset, ns, a_c, 3.6, 3.8, 0.10, uc=False)
            for t_m, n_m in top_mel:
                p1(t_m, n_m, a_c * 0.78, 1.0, 1.8, uc=False)
        c1(72.0, [26.0, 38.0, 45.0, 50.0], 0.23, 10.0, 11.0, 0.08)
        c1(None, [57.0, 64.0, 66.0], 0.18, 2.6, 2.4, 0.08)
        goto(79.6)
        play_silver_capture([D_P8, D_P10, D_P12], beats=8.4, amp=0.044, pan=PIANO_I_PAN, attack=1.4, send=0.46)
        c1(80.5, [38.0, D_P6, D_P9, D_P10], 0.18, 6.5, 7.2, 0.16)
        p1(84.5, D_P16, 0.15, 3.2, 3.8)

        # S2: Dialogus Saeculorum (b.88-180) — 2a concertante, 2b Slides 2a/2b, 2c jazz ii-V-I
        for onset, lh, rh_pass, a_b in [
            (88.0, [38.0, 50.0, 57.0], [62.0, 64.0, 65.0, 69.0], 0.22),
            (92.0, [41.0, 48.0, 57.0], [69.0, 67.0, 65.0, 64.0], 0.22),
            (96.0, [34.0, 46.0, 53.0], [62.0, 65.0, 69.0, 72.0], 0.23),
            (100.0, [43.0, 50.0, 58.0], [70.0, 69.0, 67.0, 65.0], 0.23),
            (104.0, [38.0, 45.0, 53.0], [64.0, 65.0, 69.0, 74.0], 0.24),
            (108.0, [36.0, 48.0, 55.0], [72.0, 70.0, 69.0, 67.0], 0.24),
            (112.0, [41.0, 50.0, 57.0], [65.0, 69.0, 72.0, 74.0], 0.25),
            (116.0, [46.0, 53.0, 58.0], [74.0, 72.0, 70.0, 69.0], 0.24),
        ]:
            c1(onset, lh, a_b, 3.5, 3.6, 0.08, uc=False)
            for k_p, m_p in enumerate(rh_pass):
                p1(onset + 0.5 + k_p * 0.85, m_p, a_b * 0.78, 0.9, 1.4, uc=False)

        c1(120.0, [39.0, 46.0, 55.0, 62.0], 0.20, 3.6, 3.8, 0.14)
        goto(128.72)
        play_silver_capture([BB_P8, BB_P10, BB_P12], beats=7.2, amp=0.044, pan=PIANO_I_PAN, attack=1.3, send=0.46)
        c1(129.5, [BB_P4, BB_P5, BB_P10, BB_P12], 0.19, 6.0, 6.4, 0.16)
        p1(133.0, BB_P15, 0.17, 2.8, 3.2)
        c1(136.0, [38.0, 50.0, D_P10], 0.20, 3.2, 3.4)
        goto(142.8)
        play_silver_capture([FS_P6, FS_P8, FS_P12], beats=8.4, amp=0.046, pan=PIANO_I_PAN, attack=1.4, send=0.46)
        c1(143.2, [FS_P2, FS_P4, FS_P8, FS_P12], 0.22, 8.0, 8.4, 0.16)
        for t_fs, m_fs in [(146.0, FS_P16), (148.0, FS_P12), (150.0, FS_P10)]:
            p1(t_fs, m_fs, 0.18, 1.9, 2.4)

        for onset, ns, a_s in [
            (152.0, [35.0, 47.0, 54.0, 57.0, 62.0], 0.23), (156.0, [34.0, 43.0, 50.0, 58.0, 64.0], 0.24),
            (160.0, [33.0, 45.0, 52.0, 57.0, 61.0], 0.25), (164.0, [38.0, 45.0, 53.0, 60.0, 64.0], 0.26),
            (168.0, [36.0, 48.0, 55.0, 58.0, 63.0], 0.26), (170.0, [29.0, 41.0, 51.0, 57.0, 62.0], 0.27),
            (172.0, [34.0, 46.0, 53.0, 57.0, 64.0], 0.27), (176.0, [40.0, 46.0, 52.0, 58.0, 64.0], 0.28),
            (178.0, [33.0, 45.0, 52.0, 58.0, 61.0], 0.29),
        ]:
            d_s = 2.0 if onset in (168.0, 170.0, 176.0, 178.0) else 3.6
            c1(onset, ns, a_s, d_s, d_s + 0.3, 0.08, uc=False, accent=1.06)
            if d_s >= 3.5:
                p1(onset + 2.0, ns[-1] + 12.0, a_s * 0.72, 0.9, 1.4, uc=False)
                p1(onset + 3.0, ns[-2] + 12.0, a_s * 0.70, 0.9, 1.2, uc=False)

        # S3: The Great Anamnesis (b.180-260) — cadence, Slides 3a/3b, 5 rising waves, Slide 4 Great Melt
        for onset, ns, a, d in [
            (180.0, [38.0, 50.0, 57.0, 64.0, 65.0], 0.26, 3.0),
            (183.0, [34.0, 46.0, 57.0, 62.0, 65.0], 0.26, 2.5),
            (185.5, [40.0, 52.0, 56.0, 62.0, 65.0], 0.27, 2.5),
        ]:
            c1(onset, ns, a, d, d + 0.8, 0.10, uc=False)
        c1(188.0, [45.0, 52.0, 61.0, 67.0], 0.24, 3.0, 2.4, 0.06, uc=False)
        p1(202.0, 62.0, 0.20, 2.0, 2.8)
        c1(204.02, [43.0, 50.0, 59.0, 65.0], 0.21, 2.4, 2.0, 0.05)

        for onset, ns, a, d in [
            (216.0, [34.0, 46.0, 53.0, 62.0, 65.0], 0.25, 3.5), (220.0, [36.0, 48.0, 55.0, 62.0, 67.0], 0.27, 3.5),
            (224.0, [38.0, 45.0, 53.0, 60.0, 64.0], 0.29, 3.5), (228.0, [35.0, 47.0, 55.0, 62.0, 66.0], 0.31, 3.5),
            (232.0, [38.0, 45.0, 54.0, 60.0, 66.0], 0.33, 3.5),
        ]:
            c1(onset, ns, a, d, 3.6, 0.10, uc=False, accent=1.08)
            goto(onset + 2.0)
            for idx_u, p_up in enumerate(ns[1:]):
                rem_u = 2.0 - idx_u * 0.42
                play_piano(p_up + 12.0, amp=a * 0.46, dur=max(0.45, rem_u - 0.15), piano_id=1, pedal=0.0 if rem_u <= 0.80 else (rem_u - 0.35), cantabile=True)
                sleep(0.42)

        c1(236.0, [26.0, 38.0, 45.0], 0.35, 15.5, 15.8, 0.04, uc=False, accent=1.15)
        c1(None, [54.0, 60.0, 66.0, 72.0], 0.24, 3.0, 2.4, 0.06, uc=False)
        c1(252.0, [38.0, 50.0, D_P10, D_P13], 0.23, 4.0, 4.5, 0.16)
        play_silver_capture([D_P8, D_P10, D_P12], beats=7.6, amp=0.046, pan=PIANO_I_PAN, attack=1.2, send=0.46)
        c1(256.0, [38.0, D_P6, D_P9, D_P12], 0.19, 3.8, 4.2, 0.18)

        # S4: Transfigured Peal — Mundus Novus (b.260-340)
        for onset, f0, cells, amp in [
            (260.0, F_D, PEAL_FULL_CELLS, 0.34), (272.0, F_D, ((16.0, 3.0), (12.0, 3.0)), 0.33),
            (278.0, F_A, ((14.0, 3.0), (12.0, 3.0)), 0.32), (284.0, F_G, PEAL_FULL_CELLS, 0.32),
        ]:
            goto(onset)
            play_piano_peal(f0=f0, cells=cells, amp=amp, tuning="pure", register="mid", piano_id=1, swing=False, advance=True)
        c1(296.0, [BB_P4, BB_P5, BB_P12, BB_P15], 0.25, 6.0, 7.5, 0.16)
        for onset, note, a in [(300.0, BB_P15, 0.18), (301.5, D_P9, 0.19), (303.0, A_P10, 0.20), (304.5, D_P15, 0.19)]:
            p1(onset, note, a, 2.2, 3.0)
        goto(306.0)
        play_piano_bell(f0=F_D, partial_p=8.0, amp=0.25, dur=6.0, pedal=7.5, tuning="pure", register="great", una_corda=False, piano_id=1, advance=False)
        goto(312.0)
        play_piano_bell(f0=F_D, partial_p=12.0, amp=0.21, dur=6.0, pedal=7.0, tuning="pure", register="mid", una_corda=True, piano_id=1, advance=False)
        c1(318.0, [26.0, 38.0, D_P6, D_P10], 0.24, 8.0, 9.5, 0.18)
        play_silver_capture([D_P8, D_P10, D_P12], beats=18.0, amp=0.044, pan=PIANO_I_PAN, attack=1.5, send=0.48)
        for onset, note, a, d in [
            (319.5, D_P12, 0.20, 2.0), (321.0, D_P11, 0.19, 2.0), (322.5, D_P10, 0.20, 2.5),
            (324.5, D_P9, 0.19, 2.0), (326.0, D_P10, 0.18, 2.0), (327.5, D_P8, 0.20, 3.5),
        ]:
            p1(onset, note, a, d, 4.0)
        c1(330.0, [38.0, 45.0, D_P8, D_P10], 0.22, 6.0, 7.5, 0.18)
        p1(336.0, D_P8, 0.18, 4.0, 5.5)

        # S5: Lux Terribilis Nova (b.340-424) — F_E threshold, F_GS / E+GS / F_C_E pillars, open F_E beyond
        # Bars 86-90 (b.340-360): tacet while choir drifts from D into F_E prime partials
        goto(360.04)
        play_piano_bell(f0=F_E, partial_p=16.0, amp=0.26, dur=3.6, pedal=3.6, tuning="pure", register="high", una_corda=False, piano_id=1, advance=False)
        c1(364.04, [GS_P2, GS_P3, GS_P6, GS_P10, GS_P12], 0.31, 3.8, 4.0, 0.06, uc=False, accent=1.18)
        c1(368.03, [GS_P2, GS_P3, GS_P4, GS_P8, GS_P10, GS_P14], 0.29, 3.6, 3.6, 0.08, uc=False)
        goto(372.05)
        play_piano_bell(f0=F_E, partial_p=16.0, amp=0.33, dur=4.0, pedal=4.2, tuning="pure", register="great", una_corda=False, piano_id=1, advance=False)
        c1(376.03, [28.039, E_P2, E_P3, E_P5, E_P10, E_P16, E_P20], 0.32, 3.6, 3.6, 0.07, uc=False, accent=1.16)
        c1(380.04, [C_P2, C_P3, C_P5, C_P8, C_P12, C_P15], 0.27, 7.0, 7.4, 0.12, uc=False, accent=1.08)
        p1(384.50, C_P20, 0.175, 3.2, 3.6, uc=True)
        c1(396.04, [E_P2, E_P3, E_P4, E_P7, E_P16], 0.22, 8.2, 9.5, 0.14, uc=True)
        goto(398.5)
        play_silver_capture([E_P9, E_P12, E_P14], beats=15.0, amp=0.038, pan=PIANO_I_PAN, attack=1.8, send=0.48)
        p1(405.0, E_P14, 0.140, 4.5, 6.8)
        p1(409.5, E_P11, 0.122, 4.2, 6.4)
        c1(414.0, [E_P2, E_P3, E_P6, E_P7], 0.132, 7.2, 9.0, 0.24, uc=True)


def thread_piano_2() -> None:
    def p2(t: float | None, n, amp: float, dur: float, ped: float, uc: bool = True, cant: bool = True) -> None:
        if t is not None:
            goto(t)
        play_piano(n, amp=amp, dur=dur, piano_id=2, pedal=ped, una_corda=uc, cantabile=cant)

    def c2(t: float, ns, amp: float, dur: float, ped: float, roll: float = 0.08, uc: bool = False) -> None:
        goto(t)
        play_piano_chord(ns, amp=amp, dur=dur, piano_id=2, pedal=ped, roll=roll, una_corda=uc, advance=False)

    def r2(t: float, f0: float, beats: float, amp: float, partials=None) -> None:
        goto(t)
        kw = {"partials": partials} if partials is not None else {}
        play_piano_resonance(f0, beats=beats, amp=amp, piano_id=2, advance=False, **kw)

    with sanctuary_piano_voicing_fx():
        # S1 (b.13.5-88) — una-corda echoes, antiphonal replies, Slide 1 pitch-bend + resonance
        p2(13.5, 69.0, 0.13, 1.4, 2.4)
        p2(15.0, 64.0, 0.12, 1.4, 2.2)
        for t_n, m_n in [(21.5, 74.0), (23.0, 72.0), (27.5, 69.0), (31.0, 67.0)]:
            p2(t_n, m_n, 0.14, 1.5, 2.2)
        for onset, notes, a_p in [
            (34.0, [62.0, 65.0, 69.0], 0.15), (38.0, [60.0, 64.0, 72.0], 0.15), (42.0, [62.0, 65.0, 74.0], 0.16),
            (46.0, [62.0, 67.0, 70.0], 0.16), (50.0, [60.0, 65.0, 69.0], 0.17), (54.0, [61.0, 64.0, 69.0], 0.17),
            (58.0, [62.0, 65.0, 72.0], 0.19), (62.0, [62.0, 65.0, 69.0], 0.20), (66.0, [62.0, 67.0, 74.0], 0.20),
            (70.0, [61.0, 67.0, 69.0], 0.21),
        ]:
            c2(onset, notes, a_p, 1.8, 2.2, 0.10, uc=(onset < 56.0))
        goto(72.04)
        p2(None, glide_curve(72.0, D_P14, 3.0, 5.0, 10.0), 0.145, 10.0, 10.2)
        p2(None, glide_curve(66.0, D_P10, 3.0, 5.0, 10.0), 0.14, 10.0, 10.2, cant=False)
        r2(79.5, F_D, 8.2, 0.054, (3, 4, 5, 6, 8, 10, 12))

        # S2 (b.88-180) — concertante replies, Slides 2a/2b, antiphonal surge
        for onset, ch, run_ns, a_p in [
            (90.0, [57.0, 62.0, 69.0], [(91.0, 76.0), (91.5, 74.0)], 0.20),
            (94.0, [57.0, 60.0, 65.0], [(95.0, 72.0), (95.5, 69.0)], 0.20),
            (98.0, [58.0, 62.0, 69.0], [(99.0, 74.0), (99.5, 77.0)], 0.21),
            (102.0, [58.0, 62.0, 67.0], [(103.0, 74.0), (103.5, 72.0)], 0.21),
            (106.0, [57.0, 64.0, 69.0], [(107.0, 76.0), (107.5, 77.0)], 0.22),
            (110.0, [55.0, 62.0, 67.0], [(111.0, 76.0), (111.5, 74.0)], 0.22),
            (114.0, [57.0, 65.0, 72.0], [(115.0, 77.0), (115.5, 76.0)], 0.22),
            (118.0, [58.0, 65.0, 70.0], [(119.0, 74.0), (119.5, 70.0)], 0.21),
        ]:
            c2(onset, ch, a_p, 1.8, 2.0)
            for t_r, m_r in run_ns:
                p2(t_r, m_r, a_p * 0.76, 0.75, 1.2, uc=False)
        goto(120.04)
        p2(120.04, glide_curve(63.0, BB_P10, 3.5, 5.5, 11.0), 0.145, 11.0, 11.0)
        r2(128.5, F_BB, 7.2, 0.054, (4, 5, 6, 8, 10, 12))
        goto(136.04)
        p2(136.04, glide_curve(69.0, FS_P10, 3.0, 5.0, 10.5), 0.145, 10.5, 10.5)
        r2(142.92, F_FS, 8.5, 0.056, (3, 4, 5, 6, 8, 10, 12))
        for onset, ch, a_p in [
            (154.0, [62.0, 66.0, 73.0], 0.21), (158.0, [62.0, 67.0, 70.0], 0.22), (162.0, [61.0, 67.0, 74.0], 0.23),
            (166.0, [64.0, 69.0, 76.0], 0.24), (174.0, [62.0, 69.0, 76.0], 0.25), (177.0, [61.0, 67.0, 73.0], 0.26),
        ]:
            c2(onset, ch, a_p, 1.6, 1.8)

        # S3 (b.180-260) — Slides 3a/3b, 5 rising waves, Slide 4 Great Melt resonance + bowl halo
        p2(181.5, 76.0, 0.16, 1.5, 2.0)
        p2(184.5, 74.0, 0.16, 1.5, 2.0)
        goto(188.03)
        p2(None, glide_curve(67.0, A_P7, 3.5, 5.5, 9.5), 0.16, 9.5, 9.5)
        p2(None, glide_curve(61.0, A_P5, 3.5, 5.5, 9.5), 0.15, 9.5, 9.5, cant=False)
        r2(188.25, F_A, 8.0, 0.054, (2, 3, 4, 6, 8))
        r2(196.5, F_A, 6.0, 0.058, (3, 4, 5, 6, 7, 8, 10, 12))
        goto(204.04)
        p2(204.04, glide_curve(65.0, G_P7, 2.5, 4.5, 9.5), 0.16, 9.5, 9.5)
        r2(204.30, F_G, 6.5, 0.054, (2, 3, 4, 6, 8))
        r2(210.5, F_G, 5.0, 0.058, (3, 4, 5, 6, 7, 8, 10, 12))
        for onset, notes, a in [
            (218.0, [62.0, 69.0, 74.0], 0.25), (222.0, [64.0, 69.0, 76.0], 0.27), (226.0, [64.0, 69.0, 76.0], 0.29),
            (230.0, [66.0, 71.0, 79.0], 0.30), (234.0, [66.0, 72.0, 78.0], 0.32),
        ]:
            c2(onset, notes, a, 1.6, 1.5)
        r2(236.25, F_D, 9.0, 0.058, (2, 3, 4, 6, 8, 12))
        r2(245.0, F_D, 14.5, 0.066, (3, 4, 5, 6, 7, 8, 10, 12, 16))
        goto(245.5)
        with fx("echo", phase=1.5, decay=4.5, mix=0.38):
            with convolve_fx(os.path.join(SAMPLES_ROOT, "singing_bowls", "D4_p.wav"), mix=0.36, fallback="reverb", room=0.90, damp=0.20):
                with fx("level", amp=0.86):
                    c2(245.5, [D_P10, D_P12, D_P14, D_P16], 0.28, 8.0, 10.5, 0.18)
                    c2(256.5, [D_P12, D_P16, D_P18], 0.17, 3.2, 3.8, 0.16, uc=True)

        # S4 (b.261.5-340) — antiphonal peals, F_BB bridge, epilogue
        for onset, f0, cells, amp in [
            (261.5, F_D * 2.0, PEAL_FULL_CELLS, 0.29), (273.5, F_D * 2.0, ((16.0, 3.0), (12.0, 3.0)), 0.28),
            (279.5, F_A * 2.0, ((14.0, 3.0), (12.0, 3.0)), 0.27), (285.5, F_G * 2.0, PEAL_FULL_CELLS, 0.27),
        ]:
            goto(onset)
            play_piano_peal(f0=f0, cells=cells, amp=amp, tuning="pure", register="mid", piano_id=2, swing=False, advance=True)
        r2(298.0, F_BB, 8.0, 0.056)
        for onset, note, a in [(300.5, BB_P12, 0.17), (302.0, D_P10, 0.18), (303.5, A_P12, 0.18)]:
            p2(onset, note, a, 2.2, 3.0)
        goto(307.5)
        play_piano_peal(f0=F_D * 2.0, cells=PEAL_FULL_CELLS, amp=0.19, tuning="pure", register="high", una_corda=True, piano_id=2, swing=False, advance=True)
        goto(320.0)
        play_piano_peal(f0=F_D, cells=((16.0, 4.0), (12.0, 4.0), (8.0, 4.0)), amp=0.21, tuning="pure", register="high", una_corda=True, piano_id=2, swing=False, advance=True)
        r2(332.5, F_D, 7.5, 0.056, (4, 5, 6, 8, 10, 12))

        # S5: Lux Terribilis Nova (b.360-424) — spectral cluster, convolved F_GS / E+GS bells, F_C_E prism, open F_E shimmer
        c2(360.09, [E_P8, E_P11, E_P12, E_P13, E_P14, E_P16], 0.24, 3.6, 3.6, 0.14, uc=False)
        goto(364.08)
        with fx("echo", phase=0.6667, decay=3.2, mix=0.34), convolve_fx(IR_FEM_SWEEP_1, mix=0.42, fallback="vowel", vowel="a"), fx("eq", low_shelf=-3.5, low_freq=210.0), fx("level", amp=0.84):
            play_piano_bell(f0=F_GS, partial_p=16.0, amp=0.31, dur=6.8, pedal=7.2, tuning="pure", register="mid", piano_id=2, advance=False)
            goto(372.09)
            play_piano_bell(f0=F_GS, partial_p=16.0, amp=0.31, dur=4.0, pedal=4.2, tuning="pure", register="mid", piano_id=2, advance=False)
            c2(376.07, [E_P12, E_P16, GS_P12, GS_P16], 0.30, 3.5, 3.5, 0.08, uc=False)
        goto(380.08)
        with fx("echo", phase=0.75, decay=3.4, mix=0.28), convolve_fx(IR_FEM_SWEEP_2, mix=0.34, fallback="vowel", vowel="a"), fx("eq", low_shelf=-3.5, low_freq=210.0), fx("level", amp=0.84):
            c2(380.08, [C_P9, C_P11, C_P15, C_P18, C_P20], 0.24, 6.8, 7.2, 0.14, uc=False)
        r2(381.0, F_C_E, 6.6, 0.048, (3, 4, 5, 6, 8, 10, 12, 15))
        c2(398.04, [E_P8, E_P12, E_P14, E_P16], 0.18, 6.0, 6.8, 0.16, uc=True)
        r2(404.5, F_E, 16.5, 0.048, (2, 3, 4, 6, 7, 9, 12, 14))
        p2(407.5, E_P12, 0.125, 4.5, 6.8)
        play_silver_capture([E_P11, E_P12, E_P16], beats=13.5, amp=0.036, pan=PIANO_II_PAN, attack=1.8, send=0.48)
        p2(415.2, E_P16, 0.112, 5.8, 7.5)


@sanctuary_organ_voicing_fx()
def thread_organ() -> None:
    def oc(t: float | None, ch, dur: float, amp, stop: str = "flute", **kw) -> None:
        if t is not None:
            goto(t)
        play_organ_chord(ch, dur=dur, amp=amp, stop=stop, **kw)

    # S1 (b.32-88) — flute pads + Slide 1 F_D window & +3.2c celeste rank
    for onset, ch, a_o in [
        (32.0, [50.0, 57.0], 0.085), (40.0, [46.0, 53.0, 58.0], 0.090), (48.0, [48.0, 53.0, 57.0], 0.095),
        (56.0, [50.0, 57.0, 60.0], 0.100), (64.0, [43.0, 50.0, 58.0], 0.105),
    ]:
        oc(onset, ch, 7.2, a_o, spread=0.38, attack=1.2, release=1.4, send=0.40)
    oc(79.5, [50.0, D_P5, D_P6, D_P8], 7.8, 0.088, spread=0.40, attack=1.5, release=1.6, send=0.40)
    play_voix_celeste(80.1, [D_P10, D_P12, D_P16], 7.2, 0.074, spread=0.44, attack=1.8, release=1.8, send=0.48)

    # S2 (b.88-180) — positive dyads, F_BB/F_FS flute windows, principal pillars
    for onset, ch in [
        (88.0, [50.0, 57.0]), (92.0, [48.0, 57.0]), (96.0, [46.0, 53.0, 62.0]), (100.0, [50.0, 55.0, 58.0]),
        (104.0, [50.0, 57.0, 64.0]), (108.0, [48.0, 55.0, 60.0]), (112.0, [48.0, 53.0, 57.0]), (116.0, [46.0, 53.0, 58.0]),
    ]:
        oc(onset, ch, 3.4, 0.115, "positive", attack=0.12, release=0.35, pan=-0.24, spread=0.34, send=0.36)
    oc(128.8, [BB_P4, BB_P5, BB_P6, BB_P10], 6.8, 0.095, spread=0.40, attack=1.4, release=1.4, send=0.42)
    play_voix_celeste(129.3, [BB_P10, BB_P12, BB_P15], 6.2, 0.074, spread=0.42, attack=1.7, release=1.5, send=0.48)
    oc(143.06, [FS_P4, FS_P5, FS_P6, FS_P8], 8.4, 0.102, spread=0.40, attack=1.4, release=1.5, send=0.42)
    play_voix_celeste(143.6, [FS_P10, FS_P12, FS_P16], 7.8, 0.076, spread=0.42, attack=1.7, release=1.6, send=0.48)
    for onset, ch, a_o in [
        (156.0, [43.0, 50.0, 58.0], 0.115), (160.0, [45.0, 52.0, 57.0], 0.120), (164.0, [50.0, 57.0, 60.0], 0.125),
        (172.0, [46.0, 53.0, 57.0], 0.130), (176.0, [45.0, 52.0, 58.0], 0.132),
    ]:
        oc(onset, ch, 3.5, a_o, "principal", attack=0.18, release=0.35, pan=-0.22, spread=0.36, send=0.38)

    # S3 (b.180-260) — principals, celeste windows, waves, Great Melt convolved plenum
    oc(180.04, [38.0, 50.0, 57.0], 5.2, [(0.0, 0.135), (5.2, 0.085)], "principal", attack=0.10, release=0.6, pan=-0.20, spread=0.34, send=0.40)
    play_voix_celeste(193.6, [A_P8, A_P10, A_P12], 8.0, 0.078, spread=0.44, attack=1.8, release=1.6, send=0.48)
    oc(204.06, [43.0, 50.0], 2.2, 0.64 * 0.20, "principal", release=0.20, pan=-0.22, spread=0.30)
    play_voix_celeste(208.2, [G_P8, G_P10, G_P12], 6.8, 0.076, spread=0.44, attack=1.6, release=1.5, send=0.48)
    for onset, notes, a in [
        (216.04, [46.0, 53.0], 0.68), (220.04, [48.0, 55.0], 0.70), (224.04, [50.0, 57.0], 0.72),
        (228.04, [47.0, 55.0], 0.74), (232.04, [50.0, 54.0], 0.74),
    ]:
        oc(onset, notes, 3.5 if onset >= 232.0 else 3.6, a * 0.20, "principal", release=0.35 if onset >= 232.0 else None, pan=-0.22, spread=0.32)
    goto(245.14)
    with convolve_fx(os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "woo-ahh (male).wav"), mix=0.52, fallback="vowel", vowel="o"):
        play_organ_chord(
            [26.0, 38.0, D_P3, 50.0], dur=6.78,
            amp=[(0.0, 0.065), (3.4, 0.165), (6.72, 0.095)], cutoff=3200.0,
            stop="full", pan=0.0, spread=0.38, attack=1.0, release=1.0, send=0.42, advance=False,
        )
    goto(245.18)
    with convolve_fx(os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "fem_sweep_1.wav"), mix=0.58, fallback="vowel", vowel="a"):
        with fx("flanger", phase=10.0, depth=0.0028, delay=0.0024, decay=0.40, mix=0.34):
            with fx("level", amp=1.32):
                play_organ_chord([26.0, 38.0], dur=6.8, amp=[(0.0, 0.10), (3.5, 0.22), (6.75, 0.15)], stop="pedal", pan=0.0, spread=0.0, attack=0.95, release=0.8, send=0.36, advance=False)
                sleep(0.04)
                play_organ_chord(
                    [D_P3, 50.0, D_P5, D_P6, D_P7, 62.0], dur=6.76,
                    amp=[(0.0, 0.10), (3.5, 0.23), (6.72, 0.16)], cutoff=[(0.0, 2600.0), (3.6, 7800.0), (6.72, 5000.0)],
                    stop="full", pan=0.0, spread=0.48, attack=0.95, release=0.8, send=0.46, advance=False,
                )
                play_voix_celeste(245.5, [D_P12, D_P15, D_P16], 6.8, [(0.0, 0.025), (3.2, 0.092), (6.6, 0.040)], spread=0.48, attack=1.4, release=1.8, send=0.52)
                oc(252.12, [38.0, D_P3, 50.0, D_P5, D_P8], 7.5, 0.112, pan=0.0, spread=0.42, attack=1.2, release=2.0, send=0.44, advance=False)
    play_voix_celeste(252.4, [D_P10, D_P12, D_P16], 7.2, 0.078, spread=0.44, attack=1.6, release=2.0, send=0.50)

    # S4 (b.260-340) — 1.5-beat positive organ pulse + stereo Voix Celeste over bridge & epilogue
    for onset, note, a in [
        (260.04, 38.0, 0.68), (261.5, 50.0, 0.50), (263.0, 45.0, 0.58), (264.5, D_P5, 0.50),
        (266.04, 50.0, 0.60), (267.5, 45.0, 0.50), (269.0, D_P5, 0.58), (270.5, 45.0, 0.50),
        (272.04, 38.0, 0.68), (273.5, 50.0, 0.50), (275.0, D_P5, 0.58), (276.5, 45.0, 0.50),
        (278.04, 45.0, 0.64), (279.5, A_P5, 0.52), (281.0, 52.0, 0.58), (282.5, A_P5, 0.50),
        (284.04, G_P2, 0.68), (285.5, 50.0, 0.50), (287.0, G_P5, 0.58), (288.5, 50.0, 0.50),
        (290.04, 50.0, 0.60), (291.5, G_P5, 0.50), (293.0, G_P6, 0.58), (294.5, 50.0, 0.50),
        (296.04, BB_P4, 0.64), (298.0, BB_P6, 0.54), (300.0, BB_P5, 0.52), (302.0, 45.0, 0.56), (304.0, 52.0, 0.52),
    ]:
        goto(onset)
        play_organ(note, amp=a * 0.22, dur=1.35, release=0.18, stop="positive", pan=-0.18)
        if onset == 296.04:
            play_voix_celeste(296.4, [BB_P12, BB_P15, BB_P10 + 12.0], 7.4, 0.058, spread=0.44, attack=1.8, release=1.8, send=0.48)
    oc(306.04, [26.0, 38.0], 11.8, 0.115, "pedal", pan=0.0, spread=0.0, attack=1.0, release=1.4, send=0.34)
    oc(306.10, [50.0, D_P6, D_P8], 11.8, 0.082, "flute", spread=0.44, attack=1.2, release=1.6, send=0.44)
    play_voix_celeste(307.0, [D_P12, D_P16], 10.8, 0.062, spread=0.46, attack=1.6, release=1.8, send=0.50)
    for onset, note, a in [
        (318.04, 38.0, 0.58), (321.0, 45.0, 0.48), (324.0, 50.0, 0.50), (327.0, 45.0, 0.46), (330.04, 38.0, 0.54),
    ]:
        goto(onset)
        play_organ(note, amp=a * 0.22, dur=1.35, release=0.18, stop="positive", pan=-0.18)
        if onset == 321.0:
            play_voix_celeste(321.4, [D_P12, D_P16, D_P10 + 12.0], 15.0, 0.056, spread=0.48, attack=2.0, release=2.4, send=0.50)

    # S5: Lux Terribilis Nova (b.364-424) — convolved F_GS / E+GS pillars, luminous F_C_E sanctuary window, open F_E horizon
    goto(364.14)
    with convolve_fx(IR_MALE_SWEEP, mix=0.46, fallback="vowel", vowel="o"), fx("eq", low_shelf=-3.8, low_freq=205.0, mid_gain=1.4, mid_freq=920.0, mid_q=0.85, high_shelf=2.0, high_freq=5200.0), fx("level", amp=0.86):
        oc(364.14, [GS_P2, GS_P3], 7.5, 0.155, "pedal", pan=-0.04, spread=0.0, send=0.36, advance=False)
        oc(364.16, [GS_P4, GS_P6, GS_P8], 3.6, 0.138, "full", pan=-0.24, spread=0.34, send=0.44, advance=False)
        oc(364.18, [GS_P8, GS_P12, GS_P14], 3.6, 0.112, "full", pan=+0.24, spread=0.34, send=0.44, advance=False)
        oc(368.06, [GS_P4, GS_P6, GS_P8], 3.5, 0.128, "full", pan=-0.24, spread=0.34, send=0.44, advance=False)
        oc(368.08, [GS_P10, GS_P12, GS_P16], 3.5, 0.116, "full", pan=+0.24, spread=0.34, send=0.44, advance=False)
        oc(372.15, [28.039], 7.5, 0.070, "pedal", pan=0.0, spread=0.0, attack=0.9, release=0.6, send=0.34, advance=False)
        oc(372.17, [E_P2, E_P3], 7.5, 0.165, "pedal", pan=-0.04, spread=0.0, send=0.36, advance=False)
        oc(372.19, [E_P4, GS_P4, E_P6], 3.5, 0.138, "full", pan=-0.24, spread=0.36, send=0.44, advance=False)
        oc(372.21, [GS_P8, E_P12, GS_P12], 3.5, 0.118, "full", pan=+0.24, spread=0.36, send=0.44, advance=False)
        oc(376.06, [E_P3, E_P4, GS_P4, E_P6], 3.4, 0.134, "full", pan=-0.24, spread=0.36, send=0.44, advance=False)
        oc(376.08, [E_P8, GS_P8, E_P12, E_P16], 3.4, 0.120, "full", pan=+0.24, spread=0.36, send=0.44, advance=False)
    oc(380.08, [C_P2, C_P3], 7.3, 0.138, "pedal", attack=0.45, release=0.80, pan=0.0, spread=0.0, send=0.34, advance=False)
    oc(380.16, [C_P4, C_P5, C_P6, C_P8], 7.2, 0.112, "principal", attack=0.45, release=0.80, pan=-0.18, spread=0.42, send=0.44, advance=False)
    play_voix_celeste(380.45, [C_P10, C_P12, C_P15, C_P18], 6.8, 0.062, spread=0.48, attack=1.6, release=1.6, send=0.50)
    oc(398.0, [28.039, E_P2], 20.0, [(0.0, 0.052), (5.0, 0.072), (14.5, 0.036), (19.6, 0.004)], "pedal", pan=0.0, spread=0.0, attack=2.4, release=3.2, send=0.34, advance=False)
    oc(400.0, [E_P4, E_P6, E_P7, E_P9], 18.0, [(0.0, 0.044), (5.0, 0.058), (13.0, 0.028), (17.6, 0.004)], "flute", spread=0.46, attack=2.4, release=3.2, send=0.50, advance=False)
    play_voix_celeste(403.5, [E_P11, E_P12, E_P14, E_P16], 15.5, [(0.0, 0.014), (4.5, 0.056), (11.0, 0.034), (15.2, 0.004)], spread=0.48, attack=2.4, release=3.4, send=0.52)


def thread_vibraphone() -> None:
    def vb(t: float, n, amp: float, dur: float, bowed: bool = True, pan: float = +0.52, **kw) -> None:
        goto(t)
        play_vibraphone(n, amp=amp, dur=dur, bowed=bowed, pan=pan, **kw)

    def hc(t: float | None, n, amp: float, dur: float, pan: float, send: float) -> None:
        if t is not None:
            goto(t)
        play_hand_chime(n, amp=amp, dur=dur, pan=pan, send=send)

    # S1-S3 bowed halos, struck replies, and hand chimes
    vb(60.0, [69.0, 74.0], 0.14, 5.5, True, +0.52, send=0.42)
    vb(79.8, [D_P10, D_P12], 0.16, 7.5, True, +0.58, send=0.44)
    vb(81.2, [D_P15, D_P16], 0.135, 6.2, True, -0.58, send=0.48)
    hc(None, D_P16, 0.105, 4.8, -0.64, 0.46)
    for onset, note, a_v in [
        (89.5, 69.0, 0.18), (93.5, 72.0, 0.18), (97.5, 74.0, 0.19), (101.5, 70.0, 0.19),
        (105.5, 76.0, 0.20), (109.5, 74.0, 0.20), (113.5, 72.0, 0.20), (117.5, 70.0, 0.19),
    ]:
        vb(onset, note, a_v, 2.6, False, +0.46, send=0.36)
    vb(129.0, [BB_P10, BB_P15], 0.19, 6.5, True, +0.58, send=0.46)
    hc(130.2, BB_P15, 0.115, 4.8, -0.62, 0.46)
    vb(143.2, [FS_P8, FS_P12], 0.21, 7.5, True, +0.58, send=0.46)
    hc(144.5, [FS_P10, FS_P16], 0.13, 5.0, -0.60, 0.46)
    vb(193.8, [A_P10, A_P12], 0.175, 7.8, True, +0.60, send=0.48)
    hc(195.0, A_P16, 0.11, 5.0, -0.62, 0.46)
    vb(208.4, [G_P10, G_P12], 0.17, 6.6, True, -0.58, send=0.48)
    hc(209.6, G_P16, 0.105, 4.6, +0.62, 0.46)
    vb(245.65, [D_P12, D_P16], 0.28, 10.0, True, +0.58, send=0.46)
    hc(253.2, D_P16, 0.115, 5.2, -0.56, 0.48)
    hc(256.0, D_P12, 0.108, 4.8, +0.56, 0.48)

    # S4 (b.260-340) pure-overtone struck peal, bowed halos & harmonic hand-chime weave
    for idx_v, (onset, note, a, d, is_bow) in enumerate([
        (260.05, D_P16, 0.28, 3.5, False), (261.55, D_P12, 0.20, 2.5, False), (263.05, D_P12, 0.27, 3.5, False), (264.55, D_P10, 0.20, 2.5, False),
        (266.05, D_P14, 0.28, 3.5, False), (267.55, D_P12, 0.20, 2.5, False), (269.05, D_P10, 0.27, 3.5, False), (270.55, D_P16, 0.20, 2.5, False),
        (272.05, D_P16, 0.27, 3.5, False), (273.55, D_P12, 0.19, 2.5, False), (275.05, D_P12, 0.26, 3.5, False), (276.55, D_P10, 0.19, 2.5, False),
        (278.05, A_P14, 0.27, 3.5, False), (279.55, A_P10, 0.20, 2.5, False), (281.05, A_P12, 0.27, 3.5, False), (282.55, A_P8, 0.20, 2.5, False),
        (284.05, G_P16, 0.27, 3.5, False), (285.55, G_P12, 0.19, 2.5, False), (287.05, G_P12, 0.26, 3.5, False), (288.55, G_P10, 0.19, 2.5, False),
        (290.05, G_P14, 0.27, 3.5, False), (291.55, G_P12, 0.19, 2.5, False), (293.05, G_P8, 0.26, 3.5, False), (294.55, G_P10, 0.19, 2.5, False),
        (296.06, [BB_P10, BB_P12], 0.24, 6.5, True),
    ]):
        vb(onset, note, a, d, is_bow, (+0.52 if idx_v % 2 == 0 else -0.44), send=0.38 if not is_bow else 0.48)
        if onset == 296.06:
            hc(298.5, BB_P15, 0.116, 5.2, +0.56, 0.48)
    hc(306.05, D_P16, 0.125, 4.4, -0.56, 0.46)
    vb(306.10, [D_P12, D_P16], 0.175, 6.5, True, +0.60, send=0.48)
    hc(309.05, D_P12, 0.122, 4.4, +0.56, 0.46)
    hc(312.05, D_P14, 0.125, 4.4, -0.56, 0.46)
    vb(312.10, [D_P10, D_P14], 0.165, 6.5, True, -0.58, send=0.48)
    hc(315.05, D_P10, 0.120, 4.6, +0.56, 0.48)
    vb(322.05, [D_P10, D_P12], 0.22, 9.0, True, +0.52, send=0.48)
    hc(323.5, D_P10 + 12.0, 0.128, 5.4, +0.56, 0.50)
    hc(327.5, D_P12 + 12.0, 0.122, 5.2, -0.54, 0.50)
    hc(332.0, D_P15 + 12.0, 0.120, 5.4, +0.56, 0.50)
    hc(336.0, D_P16, 0.118, 5.2, -0.52, 0.52)

    # S5: Lux Terribilis Nova (b.360-424) — threshold halo, F_GS / E+GS strikes, Slide 3 bowed keystone & open F_E chimes
    vb(360.11, E_P16, 0.21, 3.85, True, +0.48, send=0.48)
    vb(364.12, [GS_P8, GS_P12, GS_P14], 0.28, 3.8, False, +0.46, send=0.42)
    vb(368.06, [GS_P8, GS_P12, GS_P16], 0.29, 3.6, False, -0.46, send=0.42)
    vb(372.12, [E_P8, E_P12, GS_P12, GS_P16], 0.28, 5.0, False, +0.44, send=0.44)
    vb(380.24, [C_P10, C_P15], 0.175, 6.8, True, -0.46, send=0.50)
    hc(384.10, C_P20, 0.102, 4.8, +0.52, send=0.50)
    vb(388.12, E_P16, 0.21, 11.2, True, +0.46, send=0.50)
    vb(389.30, E_P20, 0.088, 10.6, True, -0.52, attack=2.2, cutoff=3400.0, send=0.54)
    hc(404.2, E_P16, 0.102, 5.8, +0.56, 0.50)
    hc(408.8, E_P14, 0.096, 5.8, -0.56, 0.52)
    vb(412.5, [E_P12, E_P16], 0.125, 8.2, True, +0.50, send=0.54)
    hc(414.6, E_P11, 0.082, 5.5, -0.56, 0.52)


def thread_perc_drums() -> None:
    for bar_k in range(8):
        b0 = 88.0 + bar_k * 4.0
        goto(b0)
        play_frame_drum(amp=0.14, style="open", size="large", vel="p", pan=-0.20, send=0.22)
        goto(b0 + 2.5)
        play_rope_snare(amp=0.11, style="tabor", vel="p", pan=+0.18, send=0.20)
    for onset, note, a_t in [(160.0, 45.0, 0.17), (164.0, 38.0, 0.19), (168.0, 48.0, 0.18), (170.0, 41.0, 0.20), (172.0, 46.0, 0.21)]:
        goto(onset)
        play_timpani(note, amp=a_t, dur=3.0, vel="p", pan=-0.16, cutoff=440.0)
    goto(176.0)
    play_timpani_roll(45.0, dur=3.8, amp=[(0.0, 0.12), (3.6, 0.24)], vel="p", pan=-0.16, send=0.22, advance=True)

    goto(180.02)
    play_timpani(38.0, amp=0.27, dur=4.5, vel="mf", pan=-0.16, cutoff=460.0)
    goto(204.08)
    play_timpani(43.0, amp=0.22, dur=4.5, vel="p", pan=-0.16, cutoff=420.0)
    for onset, note, a, v in [
        (216.04, 38.0, 0.16, "p"), (220.04, 43.0, 0.18, "p"), (224.04, 38.0, 0.21, "p"),
        (228.04, 43.0, 0.24, "mf"), (232.04, 45.0, 0.27, "mf"),
    ]:
        goto(onset)
        play_timpani(note, amp=a, dur=3.0, vel=v, pan=-0.16, cutoff=480.0)
    goto(233.5)
    play_timpani_roll(45.0, dur=2.4, amp=[(0.0, 0.15), (2.3, 0.31)], vel="mf", pan=-0.16, advance=True)
    goto(236.04)
    play_bass_drum(amp=0.32, style="hit", vel="mf", pan=-0.10, cutoff=190.0)
    play_timpani(38.0, amp=0.35, dur=6.0, vel="mf", pan=-0.16)

    for onset, note, a in [
        (260.06, 38.0, 0.27), (266.06, 45.0, 0.20), (271.06, 45.0, 0.18), (272.06, 38.0, 0.26), (278.06, 45.0, 0.24),
        (283.06, 45.0, 0.18), (284.06, 43.0, 0.26), (290.06, 38.0, 0.20), (296.06, 46.0, 0.22), (302.06, 45.0, 0.20),
        (306.06, 38.0, 0.25), (312.06, 45.0, 0.20), (318.08, 38.0, 0.21), (330.08, 38.0, 0.17),
    ]:
        goto(onset)
        play_timpani(note, amp=a, dur=4.0, vel="p", pan=-0.16, cutoff=440.0)
    # S5: Lux Terribilis Nova (b.360-404)
    goto(360.0)
    play_timpani(E_P2, amp=0.23, dur=4.0, vel="mf", pan=-0.16, cutoff=480.0)
    goto(364.0)
    play_timpani_roll(GS_P2, dur=7.4, release=0.55, amp=[(0.0, 0.13), (7.2, 0.31)], vel="mf", pan=-0.16, advance=True)
    goto(372.0)
    play_bass_drum(amp=0.34, style="deep", vel="ff", pan=-0.08, cutoff=190.0)
    goto(372.04)
    play_timpani(E_P2, amp=0.34, dur=4.0, vel="mf", pan=-0.16, cutoff=480.0)
    goto(376.0)
    play_timpani(E_P3, amp=0.30, dur=2.8, vel="mf", pan=-0.14, cutoff=480.0)
    goto(380.0)
    play_bass_drum(amp=0.27, style="deep", vel="mf", pan=-0.08, cutoff=185.0)
    goto(380.04)
    play_timpani(C_P4, amp=0.25, dur=5.2, vel="p", pan=-0.18, cutoff=430.0)
    goto(396.0)
    play_timpani(E_P2, amp=0.22, dur=5.0, vel="p", pan=-0.16, cutoff=380.0)
    goto(400.0)
    play_timpani_roll(E_P2, dur=4.0, amp=[(0.0, 0.16), (4.0, 0.03)], vel="p", pan=-0.16, advance=True)


def thread_perc_metals_wood() -> None:
    for b_w in (96.0, 104.0, 112.0):
        goto(b_w + 1.5)
        play_wood_perc(amp=0.11, style="slit_lo", vel="p", pan=+0.40, send=0.24)
    goto(232.2)
    play_cymbal(amp=[(0.0, 0.05), (3.7, 0.20)], style="roll", vel="mp", dur=3.8, pan=+0.44, send=0.40)
    goto(245.25)
    play_tam_tam(amp=0.16, style="hit", vel="p", dur=9.0, pan=+0.36, send=0.44)
    goto(245.35)
    play_cymbal(amp=0.175, style="bow_2", dur=7.5, pan=-0.46, cutoff=8200.0, send=0.52)
    goto(252.20)
    play_cymbal(amp=0.145, style="bow_3", dur=7.0, pan=+0.48, cutoff=7800.0, send=0.52)
    for onset, st, a in [
        (263.04, "triangle_muted", 0.16), (269.04, "triangle", 0.16), (275.04, "triangle_muted", 0.16),
        (281.04, "triangle", 0.16), (287.04, "triangle_muted", 0.15), (293.04, "triangle", 0.15),
        (309.04, "triangle_muted", 0.15), (315.04, "triangle", 0.15), (324.04, "triangle_muted", 0.13),
    ]:
        goto(onset)
        play_iron_perc(amp=a, style=st, vel="p", pan=+0.50, send=0.34)
    # S5: Lux Terribilis Nova bronze swells & dark tam-tam eclipse (b.360.4-388)
    goto(360.40)
    play_cymbal(amp=[(0.0, 0.04), (3.4, 0.19)], style="roll", vel="mp", dur=3.6, pan=+0.42, send=0.42)
    goto(367.20)
    play_cymbal(amp=0.24, style="swell_long", dur=4.9, release=1.1, pan=+0.42, send=0.42)
    goto(367.24)
    play_tam_tam(amp=[(0.0, 0.05), (4.6, 0.20), (5.2, 0.04)], style="roll_med", dur=5.0, release=1.0, pan=-0.32, send=0.44)
    goto(372.05)
    play_cymbal(amp=0.19, style="clash", vel="mp", dur=3.5, release=2.0, pan=-0.38, send=0.42)
    goto(373.50)
    play_cymbal(amp=0.175, style="bow_3", dur=4.6, attack=1.2, release=1.4, pan=+0.44, cutoff=7800.0, send=0.50)
    goto(380.09)
    play_tam_tam(amp=0.18, style="hit", vel="p", dur=7.8, release=1.6, pan=+0.26, send=0.48)
    goto(381.20)
    play_cymbal(amp=0.120, style="bow_2", dur=6.4, pan=-0.44, cutoff=6400.0, send=0.52)


def thread_bells_and_bowls() -> None:
    def bowl(t: float | None, n: float, amp: float, dur: float, pan: float, **kw) -> None:
        if t is not None:
            goto(t)
        play_singing_bowl(n, amp=amp, dur=dur, style="rubbed", pan=pan, **kw)

    bowl(80.0, 62.0, 0.105, 8.0, -0.48, send=0.48)
    bowl(80.8, D_P10 + 12.0, 0.095, 6.8, -0.54, attack=1.9, release=3.2, send=0.52)
    bowl(82.0, 74.0, 0.082, 5.8, +0.56, send=0.50)
    bowl(83.2, D_P12 + 12.0, 0.092, 6.2, +0.56, attack=1.8, release=3.2, send=0.52)
    goto(129.2)
    play_church_bell(f0=F_BB, partial_p=10.0, amp=0.16, dur=6.5, tuning="minor", pan=-0.46, send=0.42)
    bowl(129.6, BB_P10 + 12.0, 0.092, 6.6, -0.54, attack=1.8, release=3.2, send=0.52)
    bowl(131.2, BB_P15 + 12.0, 0.090, 6.2, +0.56, attack=1.8, release=3.0, send=0.52)
    goto(143.4)
    play_small_bell(f0=F_FS, partial_p=12.0, amp=0.15, dur=5.5, tuning="pure", pan=+0.54, send=0.44)
    bowl(None, FS_P8, 0.10, 7.5, +0.52, send=0.48)
    bowl(144.4, FS_P10 + 12.0, 0.092, 6.8, -0.54, attack=1.9, release=3.2, send=0.52)
    bowl(146.2, FS_P12 + 12.0, 0.088, 6.2, +0.56, attack=1.8, release=3.0, send=0.52)
    bowl(194.2, A_P8, 0.095, 7.5, -0.54, send=0.50)
    bowl(195.6, A_P10 + 12.0, 0.092, 6.8, +0.56, attack=1.9, release=3.2, send=0.52)
    bowl(208.8, G_P8, 0.095, 6.4, +0.54, send=0.50)
    bowl(210.0, G_P10 + 12.0, 0.090, 6.0, -0.56, attack=1.8, release=3.0, send=0.52)
    goto(245.52)
    play_large_bell(f0=F_D, partial_p=4.0, amp=0.26, dur=10.0, tuning="pure", pan=-0.18, send=0.40)
    goto(245.59)
    play_small_bell(f0=F_D, partial_p=16.0, amp=0.18, dur=5.5, tuning="pure", pan=+0.58, send=0.46)
    bowl(246.0, D_P16, 0.115, 8.5, -0.52, attack=2.0, release=3.6, send=0.54)
    bowl(252.4, D_P12 + 12.0, 0.094, 7.4, -0.56, attack=1.9, release=3.4, send=0.52)
    bowl(254.4, D_P10 + 12.0, 0.090, 6.8, +0.56, attack=1.9, release=3.2, send=0.52)

    for onset, p_n, p_pan in [(260.08, 16.0, +0.54), (263.08, 12.0, -0.50), (266.08, 14.0, +0.54), (269.08, 8.0, -0.46)]:
        goto(onset)
        play_small_bell(f0=F_D, partial_p=p_n, amp=0.16, dur=4.5, tuning="pure", pan=p_pan, send=0.42)
    goto(272.08)
    play_church_bell(f0=F_D, partial_p=8.0, amp=0.21, dur=7.0, tuning="pure", pan=-0.42, send=0.42)
    goto(278.08)
    play_small_bell(f0=F_A, partial_p=12.0, amp=0.16, dur=5.0, tuning="pure", pan=+0.52, send=0.44)
    goto(284.08)
    play_tubular_bell(f0=F_G, partial_p=8.0, amp=0.19, dur=7.0, tuning="standard", pan=+0.46, send=0.42)
    goto(296.08)
    play_church_bell(f0=F_BB, partial_p=10.0, amp=0.18, dur=6.5, tuning="minor", pan=-0.46, send=0.44)
    bowl(297.2, BB_P12 + 12.0, 0.092, 7.2, -0.56, attack=1.9, release=3.2, send=0.52)
    bowl(299.4, BB_P15 + 12.0, 0.088, 6.6, +0.56, attack=1.8, release=3.0, send=0.52)
    goto(306.08)
    play_small_bell(f0=F_D, partial_p=16.0, amp=0.16, dur=5.0, tuning="pure", pan=+0.58, send=0.44)
    goto(312.08)
    play_small_bell(f0=F_D, partial_p=12.0, amp=0.15, dur=5.0, tuning="pure", pan=-0.52, send=0.44)
    bowl(320.5, D_P12 + 12.0, 0.098, 8.2, -0.56, attack=2.0, release=3.6, send=0.52)
    bowl(324.5, D_P10 + 12.0, 0.096, 8.0, +0.56, attack=2.0, release=3.6, send=0.52)
    bowl(328.5, D_P15 + 12.0, 0.090, 7.8, -0.54, attack=1.9, release=3.4, send=0.52)
    bowl(330.06, 62.0, 0.12, 9.0, -0.34, send=0.48)
    bowl(333.8, D_P12 + 12.0, 0.092, 7.4, +0.56, attack=1.9, release=3.4, send=0.52)
    # S5: Lux Terribilis Nova — lingering D5 bowl, F_E threshold, convolved F_GS / E+GS carillon, F_C_E bells, open F_E bowls
    bowl(341.0, 74.0, 0.068, 8.5, -0.46, attack=2.4, release=3.2, send=0.52)
    bowl(354.5, E_P4, 0.078, 8.5, +0.42, attack=2.6, release=2.4, send=0.52)
    goto(360.02)
    play_large_bell(f0=F_E, partial_p=4.0, tuning="pure", amp=0.19, dur=4.2, pan=-0.18, send=0.42)
    goto(360.07)
    play_tubular_bell(f0=F_E, partial_p=16.0, tuning="pure", amp=0.15, dur=3.8, pan=+0.38, send=0.46)
    goto(364.02)
    with convolve_fx(IR_FEM_SWEEP_2, mix=0.46, fallback="vowel", vowel="a"), fx("eq", low_shelf=-3.5, low_freq=210.0), fx("level", amp=0.86):
        play_church_bell(f0=F_GS, partial_p=8.0, tuning="pure", amp=0.20, dur=7.2, pan=+0.34, send=0.44)
        goto(367.02)
        play_small_bell(f0=F_GS, partial_p=16.0, tuning="carillon", amp=0.16, dur=3.4, pan=-0.42, send=0.46)
        goto(372.02)
        play_large_bell(f0=F_E, partial_p=2.0, tuning="pure", amp=0.25, dur=7.2, pan=-0.16, send=0.42)
        goto(372.07)
        play_church_bell(f0=F_GS, partial_p=8.0, tuning="pure", amp=0.19, dur=7.0, pan=+0.34, send=0.44)
        for k_ls, (t_ls, p_ls) in enumerate(((372.52, 24.0), (374.02, 20.0), (375.52, 16.0), (377.02, 24.0), (378.52, 20.0))):
            goto(t_ls)
            play_small_bell(f0=F_E, partial_p=p_ls, tuning="carillon", amp=0.125 + 0.005 * k_ls, dur=2.6, pan=(+0.46 if k_ls % 2 == 0 else -0.46), send=0.46)
    goto(380.02)
    play_large_bell(f0=F_C_E, partial_p=4.0, tuning="pure", amp=0.19, dur=7.4, pan=+0.20, send=0.44)
    goto(380.07)
    play_tubular_bell(f0=F_C_E, partial_p=15.0, tuning="pure", amp=0.132, dur=5.2, pan=-0.38, send=0.48)
    bowl(382.2, C_P10 + 12.0, 0.086, 7.2, +0.48, attack=2.0, release=3.2, send=0.52)
    bowl(388.05, E_P16, 0.102, 13.0, -0.44, attack=2.0, release=3.6, send=0.54)
    goto(396.02)
    play_large_bell(note=E_P2, tuning="pure", amp=0.19, dur=10.0, pan=-0.16, send=0.44)
    bowl(403.5, E_P12 + 12.0, 0.082, 9.5, +0.54, attack=2.2, release=3.6, send=0.54)
    bowl(408.0, E_P14 + 12.0, 0.078, 9.5, -0.54, attack=2.2, release=3.6, send=0.54)
    bowl(412.5, E_P8, 0.094, 9.0, 0.0, attack=2.2, release=3.5, send=0.54)


def thread_sub_fundamental() -> None:
    for onset, dur, f0, amp, att, rel, fifth in [
        (79.0, 8.8, F_D, 0.062, 3.0, 2.5, None), (128.5, 7.2, F_BB, 0.066, 2.4, 2.2, None),
        (143.16, 8.4, F_FS, 0.068, 2.4, 2.4, None), (188.10, 15.5, F_A, 0.084, 2.5, 2.5, None),
        (204.12, 11.5, F_G, 0.084, 2.0, 2.5, None), (232.08, 27.5, F_D, 0.094, 3.0, 3.2, 0.018),
        (260.12, 17.5, F_D, 0.074, 3.0, 2.5, None), (284.12, 12.0, F_G, 0.072, 2.0, 2.5, None),
        (306.12, 24.0, F_D, 0.072, 3.0, 3.5, None),
        (356.0, 7.6, F_E, 0.076, 3.8, 0.8, None), (364.12, 7.4, F_GS, 0.092, 1.0, 0.7, None),
        (372.12, 7.4, F_E, 0.098, 0.9, 0.7, 0.022), (380.20, 7.4, F_C_E, 0.084, 0.9, 0.9, None),
        (396.10, 22.0, F_E, 0.066, 2.4, 4.2, None),
    ]:
        goto(onset)
        kw = {"fifth_amp": fifth * GROUND_TRIM} if fifth is not None else {}
        play_sub_fundamental(dur, f0=f0, amp=amp * GROUND_TRIM, attack=att, release=rel, advance=True, **kw)


# === OLYMPUS CONSORT & SOPRANO 1 INVERSE-F0 VIBRATO DAMPING ===

SOPRANO_VIB_DAMP = 0.35
_SOP1_F0_CACHE: dict[tuple[str, int, int], tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
_SOP1_VIB_TLS = threading.local()
_ORIG_PALETTE_SI = _palette.sample_instrument


def _track_sop1_wav_f0_semi(filepath: str, root_midi: float, t_lo_s: float, t_hi_s: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    key = (filepath, int(round(t_lo_s * 100)), int(round(t_hi_s * 100)))
    if key in _SOP1_F0_CACHE:
        return _SOP1_F0_CACHE[key]
    buf = get_sample(filepath)
    sr = buf.sample_rate
    win, hop = int(0.040 * sr), int(0.006 * sr)
    i0 = max(0, int(max(0.0, t_lo_s - 0.06) * sr))
    i1 = min(len(buf.left), int((t_hi_s + 0.12) * sr) + win)
    x = 0.5 * (np.asarray(buf.left[i0:i1], dtype=np.float64) + np.asarray(buf.right[i0:i1], dtype=np.float64))
    f0_nom = 440.0 * (2.0 ** ((root_midi - 69.0) / 12.0))
    min_lag, max_lag = max(4, int(sr / (f0_nom * 1.13))), min(win - 2, int(sr / (f0_nom * 0.87)))
    frames = sliding_window_view(x, win)[::hop]
    frames_zm = frames - np.mean(frames, axis=-1, keepdims=True)
    rms = np.sqrt(np.mean(frames_zm * frames_zm, axis=-1))
    fw = frames_zm * np.hanning(win)
    e0 = np.sum(fw * fw, axis=-1) + 1e-12
    n_fft = 1 << (2 * win - 1).bit_length()
    spec = np.fft.rfft(fw, n=n_fft, axis=-1)
    ac = np.fft.irfft(spec * np.conj(spec), n=n_fft, axis=-1)[:, :win]
    pk = np.argmax(ac[:, min_lag : max_lag + 1], axis=-1) + min_lag
    idx_ar = np.arange(len(pk))
    pk_safe = np.clip(pk, 1, win - 2)
    y0, y1, y2 = ac[idx_ar, pk_safe - 1], ac[idx_ar, pk_safe], ac[idx_ar, pk_safe + 1]
    per, denom = y1 / e0, y0 - 2.0 * y1 + y2
    delta = np.where(np.abs(denom) > 1e-12, 0.5 * (y0 - y2) / denom, 0.0)
    lag = pk_safe + np.clip(delta, -0.5, 0.5)
    times = (i0 + idx_ar * hop + 0.5 * win) / sr
    devs = 12.0 * np.log2((sr / lag) / f0_nom)
    voiced = (rms >= 0.004) & (per >= 0.52)
    if np.any(voiced) and not np.all(voiced):
        devs = np.interp(times, times[voiced], devs[voiced])
    if len(devs) >= 7:
        med = np.median(sliding_window_view(np.pad(devs, 1, mode="edge"), 3), axis=-1)
        devs = np.convolve(np.pad(med, 2, mode="edge"), np.array([0.12, 0.23, 0.30, 0.23, 0.12], dtype=np.float64), mode="valid")
    voic_f = voiced.astype(np.float64)
    if len(voic_f) >= 7:
        voic_f = np.convolve(np.pad(voic_f, 3, mode="edge"), np.ones(7) / 7.0, mode="valid")
    _SOP1_F0_CACHE[key] = (times, devs, voic_f)
    return times, devs, voic_f


def _damp_solo_soprano_1_args(folder: str, note_emit, si_kwargs: dict, *, damp: float, word_onset: bool) -> tuple[object, dict]:
    start_arg = si_kwargs.get("start", 0.0)
    if not (isinstance(start_arg, str) and start_arg.endswith("s")):
        return note_emit, si_kwargs
    s_start = float(start_arg[:-1])
    clk = _palette.get_current_clock()
    b0 = float(clk.logical_beats) if clk is not None else 0.0
    t0_sec = clk.beat_to_seconds(b0) if clk is not None else 0.0
    tot_b = float(si_kwargs.get("attack", 0.0)) + float(si_kwargs.get("sustain", 0.0)) + float(si_kwargs.get("release", 0.0))
    tot_sec = (clk.beat_to_seconds(b0 + tot_b) - t0_sec) if clk is not None else tot_b * 0.8
    is_c = isinstance(note_emit, (list, tuple))
    root_m = float(note_emit[0][1]) if is_c else float(note_emit)
    reg0, _ = get_sample_instrument(folder).select(root_m, velocity=si_kwargs.get("velocity"))
    det_orig = float(si_kwargs.get("detune_cents", 0.0))
    needed_s = tot_sec * max(0.7, (2.0 ** ((det_orig / 100.0) / 12.0)) * 1.08) + 0.15
    t_arr, d_arr, v_arr = _track_sop1_wav_f0_semi(reg0.filepath, root_m, s_start, s_start + needed_s)
    settle_s = 0.16 if word_onset else 0.0
    w_mask = (t_arr >= s_start + settle_s) & (t_arr <= s_start + needed_s * 0.92) & (v_arr >= 0.75)
    loc_mean = float(np.mean(d_arr[w_mask])) if np.any(w_mask) else float(np.mean(d_arr))
    n_steps = max(12, int(math.ceil(tot_sec / 0.010)))
    step_s, s_pos = tot_sec / n_steps, s_start
    pts_out: list[tuple[float, float]] = []
    ramp_delay_s = 0.05 if word_onset else 0.0
    ramp_in_s = 0.16 if word_onset else 0.028
    for k in range(n_steps + 1):
        t_play = k * step_s
        b_loc = max(0.0, clk.seconds_to_beat(t0_sec + t_play) - b0) if clk is not None else (tot_b * k / n_steps)
        base_m_k = _palette._eval_piecewise_pts(note_emit, b_loc) if is_c else root_m
        if k == 0 or t_play <= ramp_delay_s:
            eff_damp = 0.0
        elif t_play < ramp_delay_s + ramp_in_s:
            eff_damp = damp * 0.5 * (1.0 - math.cos(math.pi * (t_play - ramp_delay_s) / ramp_in_s))
        else:
            eff_damp = damp
        corr = _palette._clamp(-eff_damp * float(np.interp(s_pos, t_arr, v_arr)) * (float(np.interp(s_pos, t_arr, d_arr)) - loc_mean), -0.75, 0.75)
        m_k = root_m if k == 0 else round(base_m_k + corr, 5)
        pts_out.append((round(b_loc, 4), m_k))
        if k < n_steps:
            s_pos += step_s * (2.0 ** (((m_k - root_m) + (det_orig / 100.0)) / 12.0))
    return pts_out, si_kwargs


def _soprano1_si_dispatch(folder, note_emit, **si_kwargs):
    if not olympus_available():
        return _ORIG_PALETTE_SI(folder, note_emit, **si_kwargs)
    active = getattr(_SOP1_VIB_TLS, "active", None)
    if active is not None and isinstance(folder, str) and "solo_soprano_1" in folder:
        note_emit, si_kwargs = _damp_solo_soprano_1_args(folder, note_emit, si_kwargs, damp=active[0], word_onset=active[1])
    return _ORIG_PALETTE_SI(folder, note_emit, **si_kwargs)


_palette.sample_instrument = _soprano1_si_dispatch


@contextmanager
def _soprano1_vibrato_damp(damp: float, *, word_onset: bool = False):
    prev = getattr(_SOP1_VIB_TLS, "active", None)
    _SOP1_VIB_TLS.active = (float(damp), bool(word_onset))
    try:
        yield
    finally:
        _SOP1_VIB_TLS.active = prev


def _sing_line(t: float, voice: str, items, *, ensemble: str = "solo", legato: float = 0.96, **defaults) -> None:
    goto(t)
    for idx, item in enumerate(items):
        note, dur, tok, amp = item[0], float(item[1]), item[2], item[3]
        opts = dict(defaults)
        if len(item) > 4 and item[4]:
            opts.update(item[4])
        vib_damp = float(opts.pop("vib_damp", 0.0))
        kw = {
            "voice": voice, "amp": opts.pop("amp", amp), "ensemble": opts.pop("ensemble", ensemble),
            "legato": opts.pop("legato", legato), "send": opts.pop("send", None), "advance": True,
        }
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
        if vib_damp > 0.0:
            with _soprano1_vibrato_damp(vib_damp, word_onset=bool(kw.get("word"))):
                sing_voice(note, dur, **kw)
        else:
            sing_voice(note, dur, **kw)


def _sv(t: float, note, dur: float, voice: str, amp: float, **kw) -> None:
    goto(t)
    sing_voice(note, dur, voice=voice, amp=amp, connect=False, **kw)


def _sh(t: float, note, dur: float, voice: str, amp: float, **kw) -> None:
    goto(t)
    kw.setdefault("connect", False)
    sing_voice(note, dur, voice=voice, amp=amp, vibrato=False, straight_tone=True, **kw)


def _sg(t: float, m0: float, m1: float, h: float, g: float, dur: float, voice: str, amp: float, **kw) -> None:
    goto(t)
    kw.setdefault("vibrato", False)
    sing_voice(glide_curve(m0, m1, h, g, dur), dur, voice=voice, amp=amp, straight_tone=True, connect=False, **kw)


@consort_voice_fx("120hz")
def thread_choir_soprano_1() -> None:
    v = "soprano_1"
    # S1 (b.40-88)
    _sing_line(40.0, v, [
        (74.0, 3.0, "ooh", 0.115), (77.0, 2.5, "a", 0.120), (76.0, 2.5, "eh", 0.118),
        (74.0, 4.0, "oh", 0.115, {"target_vowel": "ooh", "vib_damp": SOPRANO_VIB_DAMP}),
        (72.0, 3.8, "mm", 0.108, {"release": 0.9}),
    ])
    _sing_line(56.0, v, [
        (76.0, 4.0, "w:gloria", 0.122), (74.0, 4.0, "a", 0.120, {"target_vowel": "oh"}),
        (74.0, 2.5, "ooh", 0.120, {"vib_damp": SOPRANO_VIB_DAMP, "connect": False}),
        (70.0, 1.5, "oh", 0.118, {"vib_damp": SOPRANO_VIB_DAMP}), (69.0, 3.9, "a", 0.122, {"release": 0.55}),
    ])
    _sg(72.02, 72.0, D_P14, 3.0, 5.0, 14.8, v, 0.125, ensemble="solo", vowel=VOWEL_SLIDE1, vibrato=[(0.0, 0.12), (2.8, 0.0), (14.8, 0.0)], legato=0.98, release=1.5)

    # S2 (b.108-180)
    _sing_line(108.0, v, [
        (76.0, 4.0, "w:benedicte", 0.124, {"release_syl": "ees"}),
        (77.0, 2.5, "a", 0.126, {"vib_damp": SOPRANO_VIB_DAMP, "connect": False}),
        (74.0, 2.5, "oh", 0.122, {"vib_damp": SOPRANO_VIB_DAMP}),
        (70.0, 2.9, "ooh", 0.118, {"vib_damp": SOPRANO_VIB_DAMP, "release": 0.65}),
    ])
    _sg(120.02, 70.0, BB_P15, 4.0, 5.5, 15.2, v, 0.124, ensemble="blend", blend_ratio=0.34, vowel=VOWEL_SLIDE2A, release=1.4)
    _sg(136.02, 74.0, FS_P12, 3.0, 5.0, 15.2, v, 0.128, ensemble="blend", blend_ratio=0.42, vowel=[(0.0, "oo"), (5.2, "oh"), (8.5, "a")], release=1.4)
    _sing_line(164.0, v, [
        (76.0, 4.0, "w:kyria", 0.128), (75.0, 2.0, "oh", 0.126), (74.0, 2.0, "a", 0.128),
        (76.0, 4.0, "a", 0.132, {"vib_damp": SOPRANO_VIB_DAMP, "ensemble": "blend", "blend_ratio": 0.42}),
        (73.0, 3.6, "a", 0.134, {"ensemble": "blend", "blend_ratio": 0.52, "release_syl": "oos"}),
    ])

    # S3 (b.188-260) — Slides 3a/3b, waves, Slide 4 Great Melt
    _sg(188.02, 67.0, A_P7, 3.5, 5.5, 14.0, v, 0.135, ensemble="blend", blend_ratio=0.38, vowel=VOWEL_SLIDE3A, legato=0.98, release=1.3)
    _sg(204.02, 65.0, G_P7, 2.5, 4.5, 11.0, v, 0.132, ensemble="blend", blend_ratio=0.42, vowel=VOWEL_SLIDE3B, legato=0.98, release=1.2)
    _sv(220.02, 67.0, 3.8, v, 0.14, ensemble="blend", blend_ratio=0.55, vowel="a", vibrato=True)
    _sv(224.02, 69.0, 3.8, v, 0.162, ensemble="choir", syllable="men")
    _sv(228.02, 71.0, 3.9, v, 0.170, ensemble="choir", syllable="eh")
    _sv(232.02, 72.0, 3.92, v, 0.178, ensemble="choir", syllable="ees", release_syl="ees")
    goto(236.02)
    with fx("echo", phase=1.5, decay=4.2, mix=[(0.0, 0.0), (8.5, 0.10), (9.5, 0.36), (23.0, 0.30)]):
        with convolve_fx(os.path.join(SAMPLES_ROOT, "singing_bowls", "A5_p.wav"), mix=[(0.0, 0.0), (3.5, 0.0), (9.2, 0.54), (16.5, 0.58), (23.0, 0.48)], fallback="reverb", room=0.90, damp=0.20):
            with fx("flanger", phase=8.0, depth=0.0020, delay=0.0022, decay=0.32, mix=[(0.0, 0.0), (8.5, 0.0), (10.0, 0.26), (23.0, 0.20)]):
                with fx("level", amp=[(0.0, 0.88), (3.5, 0.88), (9.2, 1.08), (23.0, 1.04)]):
                    _sg(236.02, 72.0, D_P14, 3.5, 5.5, 15.63, v, 0.154, ensemble="blend", blend_ratio=0.88, vowel=VOWEL_SLIDE4, attack=0.22, legato=0.99)
                    _sg(252.02, D_P13, D_P12, 3.2, 1.8, 7.6, v, 0.122, ensemble="blend", blend_ratio=0.40, vowel=[(0.0, "a"), (2.8, "oh"), (5.0, "mm")], release=1.6)

    # S4 (b.306.04) & S5 (b.348-396)
    _sing_line(306.04, v, [
        (D_P16, 4.5, "w:gloria", 0.138),
        (D_P14, 3.0, "a", 0.132, {"target_vowel": "oh", "vibrato": False, "straight_tone": True}),
        (D_P12, 4.2, "ooh", 0.126, {"vibrato": False, "straight_tone": True, "release": 1.3}),
    ], legato=0.97)
    # S5: Lux Terribilis Nova (b.345-414) — D5->E_P14 canon, F_GS/E+GS/F_C_E pillars + trills, E5->E_P14 beyond
    goto(345.40)
    with dynamics([(0.0, 0.16), (4.5, 0.34), (9.5, 0.62), (13.8, 0.86), (18.25, 0.78)], curve="cosine"):
        _sg(345.40, D_P16, E_P14, 5.2, 6.2, 18.25, v, 0.122, ensemble="blend", blend_ratio=0.26, vowel=[(0.0, "mm"), (3.0, "oo"), (7.6, "oh"), (12.4, "ah")], attack=1.4, legato=0.98, release=0.55)
    _sh(364.11, GS_P14, 3.89, v, 0.118, ensemble="blend", blend_ratio=0.48, word="gloria", legato=0.96, release=0.35)
    goto(368.00)
    play_vocal_trill(os.path.join(TRILL_HT_AH_DIR, "vc_trill_ht_ah_12_A.wav"), root=77.30, note=GS_P14, interval_st=1.0, vowel="a", amp=0.072, pan=-0.68, attack=0.55, sustain=2.7, release=0.65, loop=False, normalize=False, send=0.52)
    _sh(368.02, GS_P16, 3.68, v, 0.108, ensemble="blend", blend_ratio=0.46, vowel=[(0.0, "ah"), (1.6, "ee")], connect=True, legato=0.96, release=0.40)
    _sh(372.11, GS_P16, 3.89, v, 0.122, ensemble="blend", blend_ratio=0.54, word="kyria", attack=0.28, legato=0.96, release=0.35)
    goto(376.00)
    play_vocal_trill(os.path.join(TRILL_HT_AH_DIR, "vc_trill_ht_ah_13_A.wav"), root=79.10, note=GS_P16, interval_st=1.0, vowel="a", amp=0.076, pan=-0.68, attack=0.50, sustain=2.7, release=0.65, loop=False, normalize=False, send=0.52)
    _sh(376.02, GS_P16, 3.63, v, 0.104, ensemble="blend", blend_ratio=0.46, vowel=[(0.0, "ah"), (1.5, "ee")], tie=True, legato=0.96, release=0.40)
    goto(380.11)
    with dynamics([(0.0, 0.80), (2.4, 1.00), (5.8, 0.88), (7.89, 0.74)], curve="cosine"):
        _sh(380.11, C_P20, 7.89, v, 0.112, ensemble="blend", blend_ratio=0.38, word="oratsio", release_syl=False, legato=0.98, release=0.35)
    goto(388.00)
    with dynamics([(0.0, 0.96), (4.5, 0.84), (9.0, 0.66), (12.0, 0.52)], curve="cosine"):
        _sh(388.00, E_P16, 12.0, v, 0.108, ensemble="blend", blend_ratio=0.28, vowel=[(0.0, "oh"), (6.2, "oo")], tie=True, legato=0.98, release=0.45)
    goto(400.00)
    with dynamics([(0.0, 1.00), (3.0, 0.82), (6.8, 0.42), (10.4, 0.12), (13.6, 0.01)], curve="cosine"):
        _sh(400.00, E_P14, 13.6, v, 0.072, ensemble="solo", vowel=[(0.0, "oo"), (5.4, "mm")], connect=True, legato=0.98, release=2.2)


@consort_voice_fx("120hz")
def thread_choir_soprano_2() -> None:
    v = "soprano_2"
    # S1 (b.32-88)
    _sing_line(32.0, v, [
        (69.0, 2.0, "a", 0.108),
        (74.0, 2.0, "w:devo", 0.112, {"start_s": 0.70, "attack": 0.035, "release_syl": False}),
        (72.0, 2.0, "w:bogoroditse", 0.110, {"start_s": 2.28, "attack": 0.035, "release_syl": False}),
        (71.0, 1.9, "w:nashikh", 0.108, {"start_s": 0.75, "attack": 0.035, "release_syl": "ihk"}),
    ])
    _sing_line(42.0, v, [
        (69.0, 3.0, "ooh", 0.108), (67.0, 3.0, "oh", 0.110),
        (65.0, 4.0, "a", 0.108, {"target_vowel": "ooh"}), (64.0, 3.8, "mm", 0.102, {"release": 0.8}),
    ])
    _sing_line(56.0, v, [
        (72.0, 4.0, "w:gloria", 0.114), (69.0, 4.0, "a", 0.112, {"target_vowel": "oh"}),
        (67.0, 4.0, "oh", 0.114), (67.0, 3.9, "w:devo", 0.115, {"connect": False, "release": 0.55}),
    ])
    _sg(72.05, 66.0, D_P10, 3.0, 5.0, 14.8, v, 0.118, ensemble="solo", vowel=VOWEL_SLIDE1, vibrato=[(0.0, 0.10), (2.8, 0.0), (14.8, 0.0)], legato=0.98, release=1.5)

    # S2 (b.104-180)
    _sing_line(104.0, v, [(74.0, 4.0, "w:raduisya", 0.118), (72.0, 4.0, "a", 0.116, {"target_vowel": "oh"}), (69.0, 3.8, "ooh", 0.112, {"release": 0.75})])
    _sg(120.05, 67.0, BB_P12, 4.0, 5.5, 15.2, v, 0.116, ensemble="blend", blend_ratio=0.34, vowel=VOWEL_SLIDE2A, release=1.4)
    _sh(136.05, D_P10, 15.2, v, 0.120, ensemble="blend", blend_ratio=0.42, vowel=[(0.0, "oo"), (4.8, "eh"), (8.5, "a")], release=1.4)
    _sing_line(164.05, v, [
        (72.0, 4.0, "w:mariye", 0.120), (70.0, 4.0, "oh", 0.120),
        (69.0, 4.0, "oh", 0.124, {"target_vowel": "a", "ensemble": "blend", "blend_ratio": 0.42}),
        (67.0, 3.55, "a", 0.126, {"ensemble": "blend", "blend_ratio": 0.52, "release_syl": "ihk"}),
    ])

    # S3 (b.192-260) — straight-tone suspension descant over F_A/F_G, waves & Slide 4 Great Melt
    _sh(192.0, A_P10, 3.6, v, 0.104, ensemble="blend", blend_ratio=0.36, vowel="oo", target_vowel="oh", attack=1.1, release=0.40)
    _sh(195.6, A_P9, 2.6, v, 0.102, ensemble="blend", blend_ratio=0.36, vowel="oh", connect=True, release=0.35)
    _sh(198.2, A_P8, 3.8, v, 0.100, ensemble="blend", blend_ratio=0.36, vowel="a", target_vowel="oh", connect=True, release=1.3)
    _sh(206.5, G_P12, 3.0, v, 0.104, ensemble="blend", blend_ratio=0.38, vowel="oo", attack=0.9, release=0.35)
    _sh(209.5, G_P10, 2.6, v, 0.102, ensemble="blend", blend_ratio=0.38, vowel="oh", connect=True, release=0.35)
    _sh(212.1, G_P8, 3.1, v, 0.102, ensemble="blend", blend_ratio=0.38, vowel="a", connect=True, release=1.2)
    _sv(220.05, 64.0, 3.8, v, 0.124, ensemble="blend", blend_ratio=0.55, vowel="a", vibrato=True)
    _sv(224.05, 65.0, 3.85, v, 0.150, ensemble="choir", syllable="men")
    _sv(228.05, 66.0, 3.85, v, 0.158, ensemble="choir", syllable="eh")
    _sv(232.05, 66.0, 3.88, v, 0.166, ensemble="choir", syllable="ees", release_syl="ees")
    goto(236.05)
    with fx("echo", phase=1.0, decay=4.2, mix=[(0.0, 0.0), (8.5, 0.0), (9.6, 0.38), (23.0, 0.30)]):
        with convolve_fx(os.path.join(SAMPLES_ROOT, "singing_bowls", "F#5_p.wav"), mix=[(0.0, 0.0), (3.5, 0.0), (9.2, 0.58), (16.5, 0.54), (23.0, 0.46)], fallback="reverb", room=0.90, damp=0.20):
            with fx("level", amp=[(0.0, 0.88), (3.5, 0.88), (9.2, 1.06), (23.0, 1.04)]):
                _sg(236.05, 66.0, D_P10, 3.5, 5.5, 15.63, v, 0.144, ensemble="blend", blend_ratio=0.88, vowel=VOWEL_SLIDE4, attack=0.22, legato=0.99, send=0.42)
                _sh(252.05, D_P10, 7.5, v, 0.110, ensemble="blend", blend_ratio=0.38, vowel=[(0.0, "oh"), (2.8, "oo"), (5.0, "mm")], release=1.6, send=0.42)

    # S4 (b.296-318) & S5 (b.346-388)
    _sh(296.10, BB_P15, 7.5, v, 0.102, ensemble="solo", vowel=[(0.0, "oo"), (2.6, "oh"), (4.8, "a")], release=1.4)
    _sing_line(307.54, v, [
        (D_P12, 4.5, "w:raduisya", 0.128),
        (D_P10, 5.2, "oh", 0.120, {"target_vowel": "ooh", "vibrato": False, "straight_tone": True, "release": 1.3}),
    ], legato=0.97)
    # S5: Lux Terribilis Nova (b.347-413) — E_P13 canon, F_GS/E+GS/F_C_E pillars + trill, C_P16->E_P12 open fifth
    goto(347.00)
    s5_sop2_curve = [(0.0, 73.0), (2.2, 72.0)] + [
        (round(2.2 + t_pt, 4), m_pt) for t_pt, m_pt in glide_curve(72.0, E_P13, 2.4, 5.8, 14.45)[1:]
    ]
    with dynamics([(0.0, 0.18), (4.0, 0.36), (8.6, 0.65), (12.6, 0.86), (16.65, 0.78)], curve="cosine"):
        _sh(347.00, s5_sop2_curve, 16.65, v, 0.118, ensemble="blend", blend_ratio=0.26, vowel=[(0.0, "mm"), (2.6, "oo"), (6.8, "oh"), (11.2, "ah")], attack=1.3, legato=0.98, release=0.55)
    _sh(364.09, GS_P12, 3.91, v, 0.116, ensemble="blend", blend_ratio=0.48, word="gloria", legato=0.96, release=0.35)
    _sh(368.00, GS_P14, 3.70, v, 0.110, ensemble="blend", blend_ratio=0.46, vowel=[(0.0, "ah"), (1.8, "ee")], connect=True, legato=0.96, release=0.40)
    _sh(372.09, E_P16, 3.91, v, 0.120, ensemble="blend", blend_ratio=0.52, word="kyria", release_syl=False, attack=0.28, legato=0.96, release=0.35)
    goto(376.00)
    play_vocal_trill(os.path.join(TRILL_HT_AH_DIR, "vc_trill_ht_ah_11_A.wav"), root=75.20, note=GS_P12, interval_st=1.0, vowel="a", amp=0.072, pan=+0.68, attack=0.55, sustain=2.7, release=0.65, loop=False, normalize=False, send=0.52)
    _sh(376.02, GS_P12, 3.63, v, 0.104, ensemble="blend", blend_ratio=0.46, vowel=[(0.0, "ah"), (1.6, "ee")], connect=True, legato=0.96, release=0.40)
    goto(380.09)
    with dynamics([(0.0, 0.80), (2.4, 1.00), (5.8, 0.88), (7.65, 0.74)], curve="cosine"):
        _sh(380.09, C_P16, 7.65, v, 0.108, ensemble="blend", blend_ratio=0.36, word="devo", release_syl=False, legato=0.96, release=0.45)
    goto(388.12)
    with dynamics([(0.0, 0.96), (4.5, 0.84), (9.0, 0.66), (11.9, 0.52)], curve="cosine"):
        _sg(388.12, C_P16, E_P12, 4.0, 5.4, 11.9, v, 0.104, ensemble="blend", blend_ratio=0.26, vowel=[(0.0, "oh"), (6.5, "oo")], legato=0.98, release=0.45)
    goto(400.02)
    with dynamics([(0.0, 1.00), (2.8, 0.80), (6.4, 0.38), (9.8, 0.10), (12.4, 0.01)], curve="cosine"):
        _sh(400.02, E_P12, 12.4, v, 0.068, ensemble="solo", vowel=[(0.0, "oo"), (4.8, "mm")], tie=True, legato=0.98, release=2.0)


@consort_voice_fx("120hz")
def thread_choir_alto() -> None:
    v = "alto"
    # S1 (b.16-88)
    _sing_line(16.0, v, [
        (62.0, 4.0, "w:oratsio", 0.120), (65.0, 2.0, "oh", 0.118), (64.0, 2.0, "a", 0.116),
        (69.0, 2.5, "a", 0.122), (70.0, 1.5, "eh", 0.122), (69.0, 2.0, "oh", 0.118), (67.0, 1.9, "ooh", 0.114, {"release": 0.65}),
    ])
    _sing_line(32.05, v, [
        (65.0, 4.0, "ooh", 0.110), (64.0, 4.0, "a", 0.110), (62.0, 4.0, "w:adoramus", 0.112),
        (62.0, 3.8, "ooh", 0.108, {"target_vowel": "mm", "connect": False, "release": 0.75}),
    ])
    _sing_line(50.0, v, [
        (60.0, 3.0, "ooh", 0.110), (61.0, 2.9, "eh", 0.110), (64.0, 4.0, "a", 0.114), (62.0, 4.0, "oh", 0.114),
        (62.0, 4.0, "w:amen", 0.114, {"connect": False, "release_syl": False}),
        (61.0, 3.9, "eh", 0.116, {"target_vowel": "a", "release_syl": "en"}),
    ])
    _sg(72.08, 64.0, D_P9, 3.0, 5.0, 9.5, v, 0.116, ensemble="solo", vowel=[(0.0, "a"), (5.5, "oh")], vibrato=[(0.0, 0.10), (2.8, 0.0), (9.5, 0.0)], legato=0.98, release=0.35)
    _sh(81.58, D_P8, 5.2, v, 0.112, ensemble="solo", vowel="oh", target_vowel="oo", connect=True, legato=0.98, release=1.5)

    # S2 (b.100-180)
    _sing_line(100.0, v, [
        (69.0, 2.0, "a", 0.115),
        (72.0, 2.0, "w:amen", 0.118, {"start_s": 0.55, "attack": 0.035, "release_syl": False}),
        (70.0, 2.0, "w:benedicte", 0.116, {"start_s": 1.74, "attack": 0.035, "release_syl": False}),
        (69.0, 1.9, "ih", 0.114, {"attack": 0.035, "release_syl": "oos"}),
    ])
    _sg(120.08, 63.0, BB_P10, 4.0, 5.5, 15.1, v, 0.116, ensemble="blend", blend_ratio=0.34, vowel=VOWEL_SLIDE2A, release=1.4)
    _sg(136.08, 62.0, FS_P6, 3.0, 5.0, 15.1, v, 0.118, ensemble="blend", blend_ratio=0.42, vowel=[(0.0, "oo"), (5.2, "oh"), (8.5, "a")], release=1.4)
    _sing_line(160.0, v, [
        (61.0, 4.0, "ooh", 0.116), (64.0, 4.0, "w:oratsio", 0.120), (63.0, 4.0, "oh", 0.120),
        (64.0, 4.0, "a", 0.124, {"ensemble": "blend", "blend_ratio": 0.42}),
        (61.0, 3.55, "a", 0.126, {"ensemble": "blend", "blend_ratio": 0.52, "release_syl": "en"}),
    ])

    # S3 (b.188-260) — Slides 3a/3b, waves, Slide 4 Great Melt
    _sg(188.06, 61.0, A_P5, 3.5, 5.5, 14.0, v, 0.126, ensemble="blend", blend_ratio=0.38, vowel=VOWEL_SLIDE3A, legato=0.98, release=1.3)
    _sg(204.06, 59.0, G_P5, 2.5, 4.5, 11.0, v, 0.126, ensemble="blend", blend_ratio=0.42, vowel=VOWEL_SLIDE3B, legato=0.98, release=1.2)
    _sv(216.08, 62.0, 3.85, v, 0.126, ensemble="blend", blend_ratio=0.45, vowel="a", vibrato=True)
    _sv(220.08, 60.0, 3.8, v, 0.130, ensemble="blend", blend_ratio=0.58, vowel="ooh", target_vowel="a", vibrato=True)
    _sv(224.08, 60.0, 3.85, v, 0.150, ensemble="choir", syllable="men")
    _sv(228.08, 62.0, 3.85, v, 0.158, ensemble="choir", syllable="eh")
    _sv(232.08, 60.0, 3.88, v, 0.166, ensemble="choir", syllable="ees", release_syl="ees")
    goto(236.08)
    with fx("echo", phase=2.0, decay=4.0, mix=[(0.0, 0.0), (8.5, 0.0), (9.6, 0.28), (23.0, 0.22)]):
        with convolve_fx(os.path.join(SAMPLES_ROOT, "singing_bowls", "D4_p.wav"), mix=[(0.0, 0.0), (3.5, 0.0), (9.2, 0.56), (23.0, 0.46)], fallback="reverb", room=0.90, damp=0.20):
            with fx("level", amp=[(0.0, 0.88), (3.5, 0.88), (9.2, 1.06), (23.0, 1.04)]):
                _sg(236.08, 60.0, D_P7, 3.5, 5.5, 15.63, v, 0.144, ensemble="blend", blend_ratio=0.88, vowel=VOWEL_SLIDE4, attack=0.22, legato=0.99)
                _sh(252.08, D_P8, 7.5, v, 0.112, ensemble="blend", blend_ratio=0.38, vowel=[(0.0, "oh"), (2.8, "oo"), (5.0, "mm")], release=1.6)

    # S4 (b.296.12 & b.310.54 canon) & S5 (b.344-396)
    _sing_line(296.12, v, [
        (BB_P12, 5.0, "w:devo", 0.104),
        (D_P9, 4.2, "oh", 0.098, {"target_vowel": "ooh", "vibrato": False, "straight_tone": True, "release": 1.3}),
    ], legato=0.97)
    _sing_line(310.54, v, [
        (D_P10, 3.0, "w:adoramus", 0.122, {"release_syl": False}),
        (D_P9, 2.2, "oh", 0.118, {"vibrato": False, "straight_tone": True}),
        (D_P8, 3.8, "ooh", 0.115, {"vibrato": False, "straight_tone": True, "release": 1.3}),
    ], legato=0.97)
    # S5: Lux Terribilis Nova (b.348-412) — D_P12->E_P11 canon, F_GS/E+GS/F_C_E pillars, C_P12->E_P10->E_P9 suspended 9th
    goto(348.60)
    with dynamics([(0.0, 0.20), (3.6, 0.40), (7.6, 0.68), (11.2, 0.86), (15.05, 0.78)], curve="cosine"):
        _sg(348.60, D_P12, E_P11, 3.0, 5.6, 15.05, v, 0.120, ensemble="blend", blend_ratio=0.26, vowel=[(0.0, "mm"), (2.2, "oo"), (5.8, "oh"), (9.8, "ah")], attack=1.2, legato=0.98, release=0.55)
    _sh(364.07, GS_P10, 7.61, v, 0.118, ensemble="blend", blend_ratio=0.50, word="gloria", legato=0.96, release=0.45)
    _sh(372.07, E_P12, 7.65, v, 0.122, ensemble="blend", blend_ratio=0.56, word="kyria", attack=0.28, legato=0.96, release=0.45)
    goto(380.07)
    with dynamics([(0.0, 0.80), (2.4, 1.00), (5.8, 0.88), (7.65, 0.74)], curve="cosine"):
        _sh(380.07, C_P12, 7.65, v, 0.110, ensemble="blend", blend_ratio=0.38, word="oratsio", release_syl=False, legato=0.96, release=0.45)
    goto(388.09)
    with dynamics([(0.0, 0.96), (4.5, 0.84), (8.6, 0.66), (11.3, 0.52)], curve="cosine"):
        _sg(388.09, C_P12, E_P10, 3.1, 5.2, 11.3, v, 0.106, ensemble="blend", blend_ratio=0.28, vowel=[(0.0, "oh"), (6.2, "oo")], legato=0.98, release=0.45)
    goto(399.39)
    with dynamics([(0.0, 1.00), (2.8, 0.80), (6.4, 0.40), (9.8, 0.12), (12.6, 0.01)], curve="cosine"):
        _sh(399.39, glide_curve(E_P10, E_P9, 1.2, 3.2, 12.6), 12.6, v, 0.070, ensemble="solo", vowel=[(0.0, "oo"), (5.2, "mm")], connect=True, legato=0.98, release=2.0)


@consort_voice_fx("120hz")
def thread_choir_tenor() -> None:
    v = "tenor"
    # S1 (b.24-88)
    _sing_line(24.0, v, [(53.0, 4.0, "w:devo", 0.112), (52.0, 3.8, "oh", 0.108, {"target_vowel": "ooh", "release": 0.65})], soloist="tenor_1")
    _sing_line(36.0, v, [
        (60.0, 4.0, "ooh", 0.110), (58.0, 4.0, "oh", 0.112), (55.0, 4.0, "a", 0.110), (57.0, 4.0, "w:benedicte", 0.112),
        (57.0, 3.8, "eh", 0.108, {"target_vowel": "ooh", "connect": False, "release": 0.75}),
    ], soloist="tenor_2")
    _sing_line(56.05, v, [
        (60.0, 4.0, "ooh", 0.112), (58.0, 4.0, "a", 0.114),
        (58.0, 4.0, "w:gospodt", 0.112, {"connect": False}), (57.0, 3.85, "oh", 0.114, {"target_vowel": "a", "release": 0.55}),
    ], soloist="tenor_1")
    _sg(72.10, 57.0, D_P6, 3.0, 5.0, 14.7, v, 0.114, ensemble="solo", vowel=VOWEL_SLIDE1, vibrato=[(0.0, 0.10), (2.8, 0.0), (14.7, 0.0)], legato=0.98, release=1.5)

    # S2 (b.96-180)
    _sing_line(96.0, v, [
        (62.0, 2.0, "a", 0.115),
        (65.0, 2.0, "w:devo", 0.118, {"start_s": 1.20, "attack": 0.035, "release_syl": False}),
        (64.0, 2.0, "w:bogoroditse", 0.116, {"start_s": 2.22, "attack": 0.035, "release_syl": False}),
        (62.0, 1.9, "w:nashikh", 0.114, {"start_s": 1.20, "attack": 0.035, "release_syl": "ees"}),
    ], soloist="tenor_1")
    _sg(120.10, 58.0, BB_P8, 4.0, 5.5, 15.1, v, 0.114, ensemble="blend", blend_ratio=0.34, vowel="ooh", target_vowel="a")
    _sg(136.10, 57.0, FS_P5, 3.0, 5.0, 15.1, v, 0.116, ensemble="blend", blend_ratio=0.42, vowel="ooh", target_vowel="a")
    _sing_line(164.10, v, [
        (57.0, 4.0, "ooh", 0.116), (58.0, 4.0, "oh", 0.118, {"target_vowel": "a"}),
        (57.0, 4.0, "oh", 0.122, {"target_vowel": "a", "ensemble": "blend", "blend_ratio": 0.42}),
        (55.0, 3.5, "a", 0.124, {"ensemble": "blend", "blend_ratio": 0.52, "release_syl": "en"}),
    ], soloist="tenor_1")

    # S3 (b.188-260) — Slides 3a/3b, waves, Slide 4 Great Melt
    _sg(188.08, 52.0, A_P3, 3.5, 5.5, 14.0, v, 0.122, ensemble="blend", blend_ratio=0.38, vowel=VOWEL_SLIDE3A, legato=0.98, release=1.3)
    _sh(204.08, 50.0, 11.0, v, 0.122, ensemble="blend", blend_ratio=0.42, vowel=VOWEL_SLIDE3B, release=1.2)
    _sv(216.10, 57.0, 3.85, v, 0.124, ensemble="blend", blend_ratio=0.45, vowel="a", vibrato=True)
    _sv(220.10, 55.0, 3.8, v, 0.126, ensemble="blend", blend_ratio=0.58, vowel="oh", target_vowel="a", vibrato=True)
    _sv(224.10, 57.0, 3.85, v, 0.148, ensemble="choir", syllable="men")
    _sv(228.10, 59.0, 3.85, v, 0.156, ensemble="choir", syllable="eh")
    _sv(232.10, 54.0, 3.88, v, 0.164, ensemble="choir", syllable="ees", release_syl="ees")
    goto(236.10)
    with convolve_fx(os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "woo-ahh (male).wav"), mix=[(0.0, 0.0), (3.5, 0.0), (9.2, 0.48), (23.0, 0.38)], fallback="vowel", vowel="o"):
        with fx("level", amp=[(0.0, 1.0), (3.5, 1.0), (9.2, 1.12), (23.0, 1.08)]):
            _sg(236.10, 54.0, D_P5, 3.5, 5.5, 15.63, v, 0.142, ensemble="blend", blend_ratio=0.88, vowel=[(0.0, "eh"), (4.2, "a")], attack=0.22, legato=0.99)
            _sh(252.10, D_P6, 7.5, v, 0.106, ensemble="blend", blend_ratio=0.38, vowel="oh", target_vowel="ooh", release=1.6)

    # S4 (b.309.04) & S5 (b.342-396)
    _sing_line(309.04, v, [
        (D_P8, 2.5, "w:gospodt", 0.126, {"soloist": "tenor_1", "release_syl": False}),
        (D_P9, 2.5, "w:devo", 0.126, {"start_s": 1.20, "attack": 0.035, "soloist": "tenor_1", "release_syl": False}),
        (D_P6, 3.5, "ooh", 0.118, {"vibrato": False, "straight_tone": True, "release": 1.3}),
    ], legato=0.97)
    # S5: Lux Terribilis Nova (b.350-412) — D_P10->E_P9 canon, F_GS/E+GS/F_C_E pillars, C_P9->E_P7 ghost D4-27c
    goto(350.20)
    with dynamics([(0.0, 0.22), (3.0, 0.44), (6.6, 0.70), (9.8, 0.86), (13.45, 0.78)], curve="cosine"):
        _sg(350.20, D_P10, E_P9, 2.4, 5.0, 7.40, v, 0.118, ensemble="blend", soloist="tenor_1", blend_ratio=0.26, vowel="oo", target_vowel="oh", attack=1.1, legato=0.98, release=0.35)
        _sh(357.60, E_P9, 6.05, v, 0.118, ensemble="blend", soloist="tenor_1", blend_ratio=0.26, vowel="oh", target_vowel="ah", tie=True, legato=0.98, release=0.55)
    _sh(364.05, GS_P6, 7.63, v, 0.116, ensemble="blend", blend_ratio=0.50, word="gloria", legato=0.96, release=0.45)
    _sh(372.05, GS_P6, 7.65, v, 0.120, ensemble="blend", blend_ratio=0.56, word="kyria", attack=0.28, legato=0.96, release=0.45)
    goto(380.05)
    with dynamics([(0.0, 0.80), (2.4, 1.00), (5.8, 0.88), (7.65, 0.74)], curve="cosine"):
        _sh(380.05, C_P9, 7.65, v, 0.108, ensemble="blend", soloist="tenor_1", blend_ratio=0.38, word="devo", release_syl=False, legato=0.96, release=0.45)
    goto(388.06)
    with dynamics([(0.0, 0.96), (4.8, 0.84), (9.2, 0.66), (12.2, 0.52)], curve="cosine"):
        _sh(388.06, C_P9, 4.80, v, 0.104, ensemble="blend", soloist="tenor_1", blend_ratio=0.26, vowel="oh", connect=True, legato=0.98, release=0.35)
        goto(392.86)
        _sh(392.86, glide_curve(C_P9, E_P7, 0.0, 5.4, 7.40), 7.40, v, 0.104, ensemble="blend", soloist="tenor_1", blend_ratio=0.26, vowel="oh", target_vowel="oo", tie=True, legato=0.98, release=0.45)
    goto(400.26)
    with dynamics([(0.0, 1.00), (2.6, 0.78), (6.0, 0.36), (9.2, 0.10), (11.6, 0.01)], curve="cosine"):
        _sh(400.26, E_P7, 5.6, v, 0.068, ensemble="solo", soloist="tenor_1", vowel="oo", tie=True, legato=0.98, release=0.45)
        _sh(405.86, E_P7, 6.0, v, 0.068, ensemble="solo", soloist="tenor_1", vowel="mm", tie=True, legato=0.98, release=2.0)


@consort_voice_fx("82hz")
def thread_choir_bass_1() -> None:
    v = "bass_1"
    # S1 (b.32.1-88)
    _sing_line(32.1, v, [
        (50.0, 4.0, "w:dominum", 0.110), (48.0, 3.8, "ooh", 0.108, {"connect": False}), (46.0, 4.0, "oh", 0.110),
        (43.0, 4.0, "a", 0.110), (41.0, 4.0, "oh", 0.110), (45.0, 3.8, "mm", 0.106, {"release": 0.8}),
    ])
    _sing_line(56.1, v, [
        (50.0, 4.0, "w:gloria", 0.112), (46.0, 4.0, "oh", 0.112, {"target_vowel": "a"}),
        (43.0, 4.0, "ooh", 0.112), (45.0, 3.8, "a", 0.114, {"release_syl": "en"}),
    ])
    _sh(72.12, 50.0, 14.6, v, 0.114, ensemble="solo", vowel=VOWEL_SLIDE1, release=1.5)

    # S2 (b.108.1-180)
    _sing_line(108.1, v, [(48.0, 4.0, "w:devo", 0.112), (41.0, 4.0, "oh", 0.114, {"target_vowel": "a"}), (46.0, 3.8, "ooh", 0.112, {"release": 0.65})])
    _sg(120.12, 51.0, BB_P5, 4.0, 5.5, 15.0, v, 0.114, ensemble="blend", blend_ratio=0.34, vowel="ooh", target_vowel="a")
    _sg(136.12, 50.0, FS_P4, 3.0, 5.0, 15.0, v, 0.116, ensemble="blend", blend_ratio=0.42, vowel="ooh", target_vowel="a")
    _sing_line(164.12, v, [
        (50.0, 4.0, "ooh", 0.116), (48.0, 2.0, "oh", 0.116), (41.0, 2.0, "a", 0.118),
        (46.0, 4.0, "oh", 0.120, {"target_vowel": "a", "ensemble": "blend", "blend_ratio": 0.42}),
        (45.0, 3.45, "a", 0.124, {"ensemble": "blend", "blend_ratio": 0.52, "release_syl": "oos"}),
    ])

    # S3 (b.188.12-260) & S5 (b.340-388)
    _sh(188.12, A_P2, 14.0, v, 0.125, ensemble="blend", blend_ratio=0.38, vowel=VOWEL_SLIDE3A, release=1.3)
    _sh(204.10, G_P2, 11.0, v, 0.125, ensemble="blend", blend_ratio=0.42, vowel=VOWEL_SLIDE3B, release=1.2)
    _sv(216.12, 53.0, 3.85, v, 0.126, ensemble="blend", blend_ratio=0.45, vowel="ooh", target_vowel="oh", vibrato=True)
    _sv(220.12, 48.0, 3.85, v, 0.128, ensemble="blend", blend_ratio=0.58, vowel="oh", target_vowel="a", vibrato=True)
    _sv(224.12, 50.0, 3.8, v, 0.152, ensemble="choir", syllable="men")
    _sv(228.12, 55.0, 3.85, v, 0.158, ensemble="choir", syllable="eh")
    _sv(232.12, 45.0, 3.86, v, 0.166, ensemble="choir", syllable="ees", release_syl="ees")
    _sh(236.12, D_P3, 15.63, v, 0.142, ensemble="blend", blend_ratio=0.88, vowel=VOWEL_SLIDE4, attack=0.22, legato=0.99)
    _sh(252.14, D_P4, 7.4, v, 0.104, ensemble="blend", blend_ratio=0.35, vowel="oh", target_vowel="ooh", release=1.6)
    _sing_line(312.04, v, [
        (D_P6, 3.0, "w:dominum", 0.120, {"release_syl": False}),
        (D_P5, 2.5, "oh", 0.116, {"vibrato": False, "straight_tone": True}),
        (D_P4, 3.6, "ooh", 0.114, {"vibrato": False, "straight_tone": True, "release": 1.4}),
    ], legato=0.97)
    # S5: Lux Terribilis Nova (b.364-388) — upper-bass pillars on F_GS, E+GS, F_C_E
    _sh(364.03, GS_P3, 7.65, v, 0.114, ensemble="blend", blend_ratio=0.46, word="gloria", legato=0.96, release=0.45)
    _sh(372.03, GS_P4, 7.62, v, 0.118, ensemble="blend", blend_ratio=0.50, word="kyria", release_syl=False, attack=0.28, legato=0.96, release=0.45)
    goto(380.03)
    with dynamics([(0.0, 0.80), (2.4, 1.00), (5.6, 0.84), (7.62, 0.62)], curve="cosine"):
        _sh(380.03, C_P6, 7.62, v, 0.104, ensemble="blend", blend_ratio=0.36, word="oratsio", release_syl=False, legato=0.96, release=0.85)


@consort_voice_fx("82hz")
def thread_choir_basso() -> None:
    v = "basso_profondo"
    _sh(128.6, BB_P4, 6.8, v, 0.114, ensemble="blend", blend_ratio=0.36, vowel="ooh", target_vowel="oh", attack=1.0, release=1.3)
    _sh(143.1, FS_P2, 8.2, v, 0.116, ensemble="blend", blend_ratio=0.42, vowel=[(0.0, "oo"), (2.8, "oh"), (5.2, "a")], attack=1.0, release=1.3)
    _sv(220.14, 43.0, 3.8, v, 0.13, ensemble="blend", blend_ratio=0.58, vowel="a", vibrato=True)
    _sv(224.14, 38.0, 3.8, v, 0.15, ensemble="choir", syllable="men")
    _sv(228.14, 43.0, 3.85, v, 0.158, ensemble="choir", syllable="eh")
    _sv(232.14, 50.0, 3.85, v, 0.166, ensemble="choir", syllable="ees", release_syl="ees")
    _sh(236.14, 50.0, 15.63, v, 0.144, ensemble="blend", blend_ratio=0.88, vowel=VOWEL_SLIDE4, attack=0.22, legato=0.99)
    # S5: Lux Terribilis Nova (b.351-410) — E_P4 canon anchor, F_GS/E+GS/F_C_E pillars, C_P4->E_P4 horizon
    goto(351.80)
    with dynamics([(0.0, 0.22), (2.6, 0.48), (6.2, 0.82), (11.85, 0.78)], curve="cosine"):
        _sh(351.80, E_P4, 11.85, v, 0.120, ensemble="blend", blend_ratio=0.26, vowel=[(0.0, "mm"), (2.0, "oo"), (4.6, "oh"), (7.6, "ah")], attack=1.2, legato=0.98, release=0.55)
    _sh(364.00, GS_P2, 7.65, v, 0.120, ensemble="blend", blend_ratio=0.48, word="gloria", legato=0.96, release=0.45)
    _sh(372.00, E_P4, 7.65, v, 0.124, ensemble="blend", blend_ratio=0.54, word="kyria", attack=0.28, legato=0.96, release=0.45)
    goto(380.00)
    with dynamics([(0.0, 0.80), (2.4, 1.00), (5.8, 0.88), (7.65, 0.74)], curve="cosine"):
        _sh(380.00, C_P4, 7.65, v, 0.112, ensemble="blend", blend_ratio=0.40, word="oratsio", release_syl=False, legato=0.96, release=0.45)
    goto(388.03)
    with dynamics([(0.0, 0.96), (4.5, 0.84), (8.6, 0.66), (11.5, 0.52)], curve="cosine"):
        _sg(388.03, C_P4, E_P4, 2.0, 4.6, 6.60, v, 0.106, ensemble="blend", blend_ratio=0.28, vowel="oh", target_vowel="oo", legato=0.98, release=0.35)
        _sh(394.63, E_P4, 4.90, v, 0.106, ensemble="blend", blend_ratio=0.26, vowel="oo", tie=True, legato=0.98, release=0.45)
    goto(399.53)
    with dynamics([(0.0, 1.00), (2.4, 0.76), (5.6, 0.34), (8.6, 0.08), (10.8, 0.01)], curve="cosine"):
        _sh(399.53, E_P4, 5.0, v, 0.068, ensemble="solo", vowel="oo", target_vowel="mm", tie=True, legato=0.98, release=0.45)
        _sh(404.53, E_P4, 5.8, v, 0.068, ensemble="solo", vowel="mm", tie=True, legato=0.98, release=2.0)


# === EXECUTION & WOODEN SANCTUARY ACOUSTICS ===

with run_track(WAV_PATH, midi=None, gain_db=6.4, length=TOTAL_BEATS, tail="keep", play_after=False):
    use_random_seed(707)
    use_time_signature(4, 4)
    use_bpm(72)
    use_tempo_map([
        (0.0, 66.0), (16.0, 68.0), (32.0, 71.0), (56.0, 74.0), (72.0, 70.0),
        (88.0, 78.0), (120.0, 74.0), (136.0, 76.0), (152.0, 84.0), (172.0, 89.0),
        (180.0, 92.0), (216.0, 96.0), (236.0, 86.0), (252.0, 80.0),
        (260.0, 78.0), (306.0, 79.0), (328.0, 74.0),
        (340.0, 71.0), (348.0, 67.0), (364.0, 64.0), (380.0, 65.0), (392.0, 62.0), (408.0, 60.0), (TOTAL_BEATS, 58.0),
    ], curve="cosine")

    with _sanctuary_consort_pans():
        with fx("compressor", threshold_db=-9.1, attack=0.002, release=0.08, limit=True, true_peak=True):
            with (
                bus(
                    "sanctuary_north",
                    fx=[
                        fx("hpf", cutoff="230hz", slope=24),
                        fx("eq", low_shelf=-2.4, low_freq=260.0, mid_gain=3.4, mid_freq=2100.0, mid_q=0.68, high_shelf=2.6, high_freq=5600.0),
                        fx("reverb", room=0.90, damp=0.21, mix=1.0),
                        fx("pan", pan=-1.0),
                        fx("level", amp=0.86),
                    ],
                    send=0.45,
                ),
                bus(
                    "sanctuary_south",
                    fx=[
                        fx("hpf", cutoff="230hz", slope=24),
                        fx("eq", low_shelf=-2.4, low_freq=260.0, mid_gain=3.4, mid_freq=2350.0, mid_q=0.68, high_shelf=2.4, high_freq=5900.0),
                        fx("echo", phase=0.047, decay=0.06, mix=1.0),
                        fx("reverb", room=0.87, damp=0.25, mix=1.0),
                        fx("pan", pan=+1.0),
                        fx("level", amp=0.90),
                    ],
                    send=0.45,
                ),
            ):
                for fn, nm in [
                    (thread_piano_1, "piano_1"), (thread_piano_2, "piano_2"), (thread_organ, "organ"),
                    (thread_vibraphone, "vibraphone"), (thread_perc_drums, "perc_drums"),
                    (thread_perc_metals_wood, "perc_metals_wood"), (thread_bells_and_bowls, "bells_and_bowls"),
                    (thread_sub_fundamental, "sub_fundamental"), (thread_choir_soprano_1, "choir_soprano_1"),
                    (thread_choir_soprano_2, "choir_soprano_2"), (thread_choir_alto, "choir_alto"),
                    (thread_choir_tenor, "choir_tenor"), (thread_choir_bass_1, "choir_bass_1"),
                    (thread_choir_basso, "choir_basso"),
                ]:
                    in_thread(fn, name=nm)

                for name, bars in [
                    ("vox_humana_post_ruinam", 22), ("dialogus_saeculorum", 23), ("the_great_anamnesis", 20),
                    ("transfigured_peal_mundus_novus", 20), ("lux_terribilis_nova", 21),
                ]:
                    with section(name, bars=bars):
                        sleep(bars * 4.0)
