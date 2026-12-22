"""IN ANAMNESIS — Movement III: Lux Aeterna.
Cathedral spectral-harmonic & liturgical choral suite movement (75 bars = 300 beats, 4/4)."""

from __future__ import annotations

from contextlib import contextmanager
import inspect
import os
import sys
from typing import Sequence

_suite_root = os.path.dirname(os.path.abspath(__file__))
while not os.path.isfile(os.path.join(_suite_root, "palette.py")) and _suite_root != os.path.dirname(_suite_root):
    _suite_root = os.path.dirname(_suite_root)
sys.path.insert(0, _suite_root)
from palette import *  # noqa: E402,F401,F403
from palette import _is_pitch_curve  # noqa: E402

WAV_PATH, _ = movement_output_paths(__file__)
TOTAL_BEATS = 300.0
IR_FEM_SWEEP = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "fem_sweep_1.wav")
CODA_VOCAL_FADE = [(0.0, 1.00), (2.0, 0.94), (5.0, 0.66), (8.0, 0.35), (10.5, 0.14), (12.2, 0.045), (13.3, 0.005)]


# --- 1. Trims, Gallery Wrappers & Harmonic Partial Tables ---

def _amp_trim(fn, trim: float):
    sig = inspect.signature(fn)
    default_amp = sig.parameters["amp"].default if "amp" in sig.parameters else None

    def wrapped(*args, amp=None, **kwargs):
        eff = default_amp if amp is None else amp
        if isinstance(eff, (int, float)):
            kwargs["amp"] = eff * trim
        elif eff is not None:
            kwargs["amp"] = eff
        return fn(*args, **kwargs)

    return wrapped


BELL_TRIM, GROUND_TRIM, VOCAL_TRIM = 1.08, 0.82, 1.78
GALLERY_CHOIR_PANS = {
    "soprano_1": -0.54, "soprano_2": +0.56, "alto": +0.16,
    "tenor": -0.26, "bass_1": +0.24, "basso_profondo": +0.06,
}


def _gallery_sing_wrap(fn):
    def wrapped(*args, **kwargs):
        v = kwargs.get("voice", "soprano_1")
        if kwargs.get("pan") is None and v in GALLERY_CHOIR_PANS:
            kwargs["pan"] = GALLERY_CHOIR_PANS[v]
        if kwargs.get("send") is None:
            kwargs["send"] = 0.46
        return fn(*args, **kwargs)

    return wrapped


play_large_bell = _amp_trim(play_large_bell, BELL_TRIM)
play_church_bell = _amp_trim(play_church_bell, BELL_TRIM)
play_tubular_bell = _amp_trim(play_tubular_bell, BELL_TRIM)
play_small_bell = _amp_trim(play_small_bell, BELL_TRIM)
play_sub_fundamental = _amp_trim(play_sub_fundamental, GROUND_TRIM)
sing_voice = _gallery_sing_wrap(_amp_trim(sing_voice, VOCAL_TRIM))

D_P2, D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9, D_P10, D_P11, D_P12, D_P13, D_P14, D_P16, D_P18, D_P20 = partial_midis(
    F_D, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20
)
EB_P2, EB_P3, EB_P4, EB_P7, EB_P8, EB_P10, EB_P12, EB_P15 = partial_midis(F_EB, 2, 3, 4, 7, 8, 10, 12, 15)
FS_P2, FS_P3, FS_P4, FS_P6, FS_P8, FS_P10, FS_P12, FS_P14, FS_P16 = partial_midis(F_FS, 2, 3, 4, 6, 8, 10, 12, 14, 16)
G_P2, G_P3, G_P4, G_P5, G_P6, G_P7, G_P8, G_P9, G_P10, G_P12 = partial_midis(F_G, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)
A_P2, A_P3, A_P4, A_P5, A_P6, A_P7, A_P8, A_P9, A_P10, A_P12 = partial_midis(F_A, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)
BB_P4, BB_P5, BB_P6, BB_P8, BB_P9, BB_P10, BB_P12, BB_P15, BB_P16 = partial_midis(F_BB, 4, 5, 6, 8, 9, 10, 12, 15, 16)


# --- 2. Vocal & Organ Scheduling Helpers ---

def st_voice(pitch, dur: float, **kw) -> None:
    kw.setdefault("straight_tone", True)
    kw.setdefault("vibrato", False)
    sing_voice(pitch, dur, **kw)


def sing_seq(
    voice: str,
    start_beat: float,
    events: Sequence[tuple],
    *,
    default_amp: float = 0.125,
    default_ensemble: str = "solo",
    legato: float = 0.95,
    send: float | None = None,
    straight_tone: bool = False,
) -> None:
    goto(start_beat)
    after_rest = True
    for idx, ev in enumerate(events):
        pitch, dur = ev[0], float(ev[1])
        tok = ev[2] if len(ev) > 2 else "a"
        opts = dict(ev[3]) if len(ev) > 3 and isinstance(ev[3], dict) else {}
        if pitch is None or (isinstance(tok, str) and tok.strip().lower() == "rest"):
            sing_voice(None, dur, voice=voice, advance=True)
            after_rest = True
            continue
        kw = dict(
            voice=voice, amp=opts.pop("amp", default_amp), ensemble=opts.pop("ensemble", default_ensemble),
            legato=opts.pop("legato", legato), send=opts.pop("send", send), advance=True,
        )
        if straight_tone:
            kw["straight_tone"], kw["vibrato"] = True, False
        if isinstance(tok, str) and tok.startswith("w:"):
            kw["word"] = tok[2:]
        elif isinstance(tok, str) and tok.startswith("s:"):
            kw["syllable"] = tok[2:]
        elif isinstance(tok, str) and tok.startswith("stac:"):
            kw["staccato"] = tok[5:]
        else:
            kw["vowel"] = tok
        if (idx == 0 or after_rest) and "connect" not in opts:
            kw["connect"] = False
        after_rest = False
        kw.update(opts)
        sing_voice(pitch, dur, **kw)


def schedule_organ_poly(
    start_beat: float,
    voices: Sequence[tuple[str, float, float, Sequence[tuple]]],
    send: float = 0.34,
) -> None:
    events: list[tuple[float, int, object, float, str, float, float, dict]] = []
    for v_idx, (v_stop, v_amp, v_pan, line) in enumerate(voices):
        t_cur, stagger = float(start_beat), 0.012 + v_idx * 0.016
        for item in line:
            note, dur = item[0], float(item[1])
            opts = dict(item[2]) if len(item) > 2 and isinstance(item[2], dict) else {}
            if note is not None and not (isinstance(note, str) and note.strip().lower() in ("rest", "r")):
                events.append((round(t_cur + stagger, 4), v_idx, note, dur, v_stop, float(v_amp), float(v_pan), opts))
            t_cur += dur
    events.sort(key=lambda x: (x[0], x[1]))
    for onset, v_idx, note, dur, v_stop, v_amp, v_pan, opts in events:
        goto(onset)
        leg = float(opts.pop("legato", 0.94))
        eff_dur = dur if _is_pitch_curve(note) else max(0.20, dur * leg)
        det = float(opts.pop("detune_cents", (-0.30, +0.25, -0.15, +0.30)[v_idx % 4]))
        play_organ(
            note, amp=opts.pop("amp", v_amp), dur=eff_dur, stop=opts.pop("stop", v_stop),
            pan=opts.pop("pan", v_pan), detune_cents=det, send=opts.pop("send", send), advance=False, **opts,
        )


# --- 3. Macro-Dynamic Arc, EQ Curves & Spatial FX ---

ARC_OFFSET_DB = 0.4


def _db_env(points: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
    return [(float(b), round(10.0 ** ((db + ARC_OFFSET_DB) / 20.0), 4)) for b, db in points]


MASTER_ARC = _db_env([
    (0.0, -0.4), (42.5, -0.4), (44.5, -2.8), (58.5, -3.2),
    (62.0, -2.0), (82.0, -2.0), (86.0, -1.5), (106.0, -1.5),
    (110.0, -0.8), (122.0, -0.8), (126.0, -2.2), (146.0, -2.0),
    (162.0, -1.2), (180.0, -0.4), (187.5, 0.0), (188.3, -4.4),
    (194.5, -3.8), (199.6, -1.6), (200.2, 0.4), (204.0, 1.0),
    (211.6, 1.6), (212.2, 1.8), (227.0, 1.8), (230.0, 0.6),
    (240.0, -0.8), (243.0, -1.6), (245.0, -2.2), (256.5, -1.8),
    (272.0, -1.6), (282.0, -1.0), (287.0, -0.6), (300.0, -0.6),
])

LIGHT_SHELF_DB = [
    (0.0, 0.0), (104.0, 0.0), (112.0, 0.8), (120.0, 0.8), (126.0, -0.3),
    (196.0, -0.2), (199.8, 0.6), (200.2, 1.6), (219.6, 1.9),
    (220.1, -1.6), (227.0, -1.6), (234.0, 0.0), (280.0, 0.0),
    (286.0, 0.9), (294.0, 0.7), (300.0, 0.2),
]

CHOIR_FORMANT_DB = [
    (0.0, 2.1), (43.0, 2.1), (46.0, 2.8), (59.5, 2.9), (62.0, 2.6),
    (106.0, 2.7), (110.0, 3.5), (123.0, 3.5), (126.0, 2.9), (187.5, 3.0),
    (191.5, 3.4), (203.5, 3.4), (205.0, 3.3), (227.0, 3.3), (229.0, 3.2),
    (242.0, 3.0), (245.0, 3.0), (275.0, 3.0), (278.0, 3.3), (300.0, 3.1),
]

LOW_VAULT_PEDAL_SHELF_DB = [
    (0.0, -1.8), (12.0, -3.4), (60.0, -3.8), (84.0, -3.4), (108.0, -3.8),
    (124.0, -3.6), (170.0, -3.2), (180.0, -2.8), (188.0, -3.6), (200.0, -3.2),
    (227.5, -3.2), (232.0, -3.6), (244.0, -3.8), (276.0, -3.6), (300.0, -3.6),
]


@contextmanager
def choir_gallery_fx(high_voice: bool = True):
    with fx("hpf", cutoff=("130hz" if high_voice else "72hz"), slope=24), fx(
        "eq", low_shelf=(-2.0 if high_voice else -1.5), low_freq=210.0, mid_gain=CHOIR_FORMANT_DB, mid_freq=2350.0, mid_q=0.82, high_shelf=0.9, high_freq=5800.0,
    ):
        yield


@contextmanager
def piano_tone_fx():
    with fx("eq", low_shelf=-0.9, low_freq=150.0, mid_gain=-1.1, mid_freq=3050.0, mid_q=0.80, high_shelf=-3.0, high_freq=4800.0):
        yield


@contextmanager
def belfry_distance_fx():
    with fx("eq", low_shelf=-1.4, low_freq=190.0, mid_gain=-1.2, mid_freq=3400.0, mid_q=0.85, high_shelf=-4.4, high_freq=4400.0):
        yield


@contextmanager
def mallet_shimmer_fx():
    with fx("eq", low_shelf=-1.0, low_freq=200.0, mid_gain=0.5, mid_freq=1500.0, mid_q=0.85, high_shelf=-4.0, high_freq=4500.0):
        yield


@contextmanager
def distant_wood_metal_fx():
    with fx("lpf", cutoff="6800hz", slope=24), fx("eq", high_shelf=-4.8, high_freq=3800.0):
        yield


@contextmanager
def low_vault_clarity_fx():
    with fx("eq", low_shelf=LOW_VAULT_PEDAL_SHELF_DB, low_freq=195.0, mid_gain=-1.2, mid_freq=295.0, mid_q=0.85, high_shelf=-1.4, high_freq=5200.0):
        yield


def _mvt3_cathedral_bus(
    name: str = "cathedral",
    send: float = 0.40,
    room: float = 0.95,
    damp: float = 0.33,
    trim: float = 0.90,
):
    """Cathedral send bus with 225 Hz HPF and -2.8 dB 240 Hz shelf so vault tails never mask low voices."""
    return bus(
        name,
        amp=1.0,
        fx=[
            fx("hpf", cutoff="225hz", slope=24),
            fx("eq", low_shelf=-2.8, low_freq=240.0, mid_gain=1.1, mid_freq=1750.0, high_shelf=0.9, high_freq=6000.0),
            fx("reverb", room=room, damp=damp, mix=1.0),
            fx("level", amp=round(trim, 4)),
        ],
        send=send,
    )


# --- 4. Instrumental Threads ---

@low_vault_clarity_fx()
def organ_thread():
    # S1: Lapis et Cantus Obscurus (b.0–60; Valley 1 b.44–60 tacet)
    goto(1.5)
    play_organ(26.0, amp=0.055, dur=10.0, stop="pedal", attack=2.2, release=2.4, pan=0.0)
    schedule_organ_poly(12.0, [("flute", 0.072, -0.10, [(D_P4, 6.0, {"attack": 1.1}), (55.0, 4.0), (D_P6, 6.0)])])
    goto(28.04)
    play_organ(D_P2, amp=0.082, dur=15.5, stop="pedal", attack=1.8, release=1.6, pan=-0.04)
    play_organ_chord([D_P4, D_P6], amp=0.078, dur=15.2, stop="flute", attack=1.4, release=1.5, pan=-0.12)

    # S2: Iconostasis et Organum (b.60–124)
    schedule_organ_poly(60.0, [
        ("pedal", 0.095, -0.04, [(D_P2, 12.0, {"attack": 1.4}), (G_P2, 6.0), (D_P2, 6.0)]),
        ("positive", 0.088, -0.18, [(D_P6, 3.0), (D_P8, 3.0), (D_P9, 2.0), (D_P8, 4.0), (G_P6, 3.0), (G_P8, 3.0), (D_P8, 3.0), (D_P6, 2.8)]),
    ])
    goto(84.05)
    play_organ(G_P2, amp=0.098, dur=11.6, stop="pedal", attack=1.2, release=1.4, pan=-0.04)
    play_organ_chord([G_P4, G_P6, G_P8, G_P9], amp=0.102, dur=11.4, stop="positive", attack=1.0, release=1.3, pan=-0.14)
    goto(96.05)
    play_organ(BB_P4 - 12.0, amp=0.102, dur=6.8, stop="pedal", attack=1.0, release=1.1, pan=-0.04)
    play_organ_chord([BB_P5, BB_P6, BB_P8, BB_P10], amp=0.106, dur=5.6, stop="positive", attack=0.9, release=1.1, pan=+0.12)
    goto(102.05)
    play_organ_chord([BB_P5, BB_P8, A_P5, A_P8], amp=0.104, dur=1.8, stop="positive", attack=0.9, release=1.0, pan=-0.08)
    goto(103.05)
    play_organ(A_P2, amp=0.106, dur=4.8, stop="pedal", attack=0.9, release=1.1, pan=-0.04)
    goto(104.05)
    play_organ_chord([A_P4, A_P5, A_P6, A_P8], amp=0.108, dur=3.6, stop="positive", attack=0.8, release=1.1, pan=-0.12)

    # Slide 1 Claritas (b.108–124)
    goto(108.05)
    play_organ(D_P2, amp=0.110, dur=15.5, stop="pedal", attack=1.2, release=1.8, pan=0.0)
    s1_org_hi = glide_curve(65.0, D_P10, hold_beats=3.5, glide_beats=4.5, total_beats=15.3)
    s1_org_top = glide_curve(72.0, D_P14, hold_beats=3.5, glide_beats=4.5, total_beats=15.3)
    play_organ_chord([D_P4, D_P6], amp=0.104, dur=15.3, stop="positive", attack=1.0, release=1.6, pan=-0.16)
    play_organ(s1_org_hi, amp=0.106, dur=15.3, stop="positive", attack=1.0, release=1.6, pan=+0.14)
    play_organ(s1_org_top, amp=0.098, dur=15.3, stop="flute", attack=1.1, release=1.6, pan=-0.06)

    # S3: Summa Architectura Thomistica (b.124–188; Valley 2 b.188–204.14 tacet)
    for t_o, d_o, ped_n, ch_n, st_o, a_o, pan_o, atk_p, atk_c, rel_o in (
        (124.05, 5.8, D_P2, [D_P4, D_P6, D_P8, D_P10], "positive", 0.110, -0.14, 0.8, 0.7, 1.0),
        (130.05, 5.8, D_P2, [D_P4, D_P6, D_P9, D_P12], "positive", 0.114, +0.14, 0.8, 0.7, 1.0),
        (136.05, 7.8, G_P2, [G_P4, G_P5, G_P6, G_P8], "principal", 0.118, -0.14, 0.8, 0.7, 1.0),
        (144.05, 3.8, A_P2, [A_P4, A_P5, A_P6, A_P8], "principal", 0.122, +0.14, 0.8, 0.7, 1.0),
        (148.05, 7.8, G_P2, [G_P4, G_P6, G_P8, G_P10], "principal", 0.124, -0.16, 0.7, 0.65, 0.9),
        (156.05, 7.8, A_P2, [A_P4, A_P5, A_P6, A_P8], "principal", 0.130, +0.16, 0.7, 0.65, 0.9),
        (164.05, 3.8, D_P2, [D_P4, D_P6, D_P10, D_P12], "full", 0.134, -0.16, 0.7, 0.65, 0.9),
        (168.05, 3.8, A_P2, [A_P4, A_P6, A_P8, A_P10], "full", 0.138, +0.16, 0.7, 0.65, 0.9),
    ):
        goto(t_o)
        play_organ(ped_n, amp=a_o, dur=d_o, stop="pedal", attack=atk_p, release=rel_o, pan=-0.04)
        play_organ_chord(ch_n, amp=a_o, dur=d_o - 0.15, stop=st_o, attack=atk_c, release=rel_o, pan=pan_o)

    goto(172.05)
    play_organ(26.0, amp=0.056, dur=15.4, stop="pedal", attack=1.0, release=0.45, pan=0.0)
    play_organ_chord([A_P2, D_P4], amp=0.140, dur=7.8, stop="pedal", attack=0.7, release=0.4, pan=-0.04)
    play_organ_chord([A_P4, A_P6, A_P7, A_P10], amp=0.138, dur=7.7, stop="full", attack=0.7, release=0.4, pan=-0.16)
    goto(180.05)
    play_organ_chord([D_P2, D_P3], amp=0.150, dur=7.5, stop="pedal", release=0.35, pan=-0.04)
    play_organ_chord([D_P4, 67.0, 70.0, 72.0], amp=[(0.0, 0.134), (6.5, 0.156), (7.5, 0.152)], dur=7.5, release=0.30, stop="full", pan=-0.16)

    # S4: Lux Terribilis (b.204–228; tacet during Slide 2 & Slide 3)
    goto(204.14)
    ir_male_sweep = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "woo-ahh (male).wav")
    with convolve_fx(ir_male_sweep, mix=0.48, fallback="vowel", vowel="o"), fx("eq", low_shelf=-4.5, low_freq=205.0, mid_gain=1.4, mid_freq=920.0, mid_q=0.85, high_shelf=2.4, high_freq=5200.0), fx("level", amp=0.84):
        play_organ_chord([FS_P2, FS_P3], amp=0.155, dur=7.4, stop="pedal", pan=-0.06)
        play_organ_chord([FS_P4, FS_P6, FS_P8], amp=0.145, dur=3.5, stop="full", pan=-0.20)
        play_organ_chord([FS_P8, FS_P12, FS_P14], amp=0.112, dur=3.5, stop="full", pan=+0.20)
        goto(208.06)
        play_organ_chord([FS_P4, FS_P6, FS_P8], amp=0.132, dur=3.5, stop="full", pan=-0.20)
        play_organ_chord([FS_P10, FS_P12, FS_P16], amp=0.118, dur=3.5, stop="full", pan=+0.20)
        goto(212.15)
        play_organ(26.0, amp=0.065, dur=7.4, stop="pedal", attack=0.9, release=0.6, pan=0.0)
        play_organ_chord([D_P2, D_P3], amp=0.165, dur=7.4, stop="pedal", pan=-0.04)
        play_organ_chord([D_P4, FS_P4, D_P6], amp=0.142, dur=3.5, stop="full", pan=-0.20)
        play_organ_chord([FS_P8, D_P12, FS_P12], amp=0.118, dur=3.5, stop="full", pan=+0.20)
        goto(216.06)
        play_organ_chord([D_P3, D_P4, FS_P4, D_P6], amp=0.138, dur=3.4, stop="full", pan=-0.20)
        play_organ_chord([D_P8, FS_P8, D_P12, FS_P16], amp=0.120, dur=3.4, stop="full", pan=+0.20)
    goto(220.08)
    with fx("distortion", distort=0.58, mix=0.45), fx("body", profile="horn", mix=0.38), fx("level", amp=0.82):
        play_organ_chord([EB_P4, EB_P4 + 6.0, EB_P8], amp=0.16, dur=7.0, release=0.32, stop="full", pan=-0.18)
        goto(220.12)
        play_organ_chord([EB_P2, EB_P3], amp=0.17, dur=7.0, release=0.32, stop="pedal", pan=-0.04)

    # S5: Unitas Civitatis et Lux Perpetua (b.244–276)
    goto(244.08)
    play_organ(D_P2, amp=0.125, dur=11.6, stop="pedal", attack=1.2, release=1.4, pan=-0.04)
    play_organ_chord([D_P4, D_P6, D_P8, D_P10], amp=0.125, dur=11.5, stop="positive", attack=1.0, release=1.4, pan=-0.16)
    goto(256.08)
    play_organ(G_P2, amp=0.130, dur=7.6, stop="pedal", attack=1.0, release=1.2, pan=-0.04)
    play_organ_chord([G_P4, G_P6, G_P8, G_P9], amp=0.128, dur=7.5, stop="principal", pan=+0.14)
    goto(264.08)
    play_organ(BB_P4 - 12.0, amp=0.124, dur=5.6, stop="pedal", attack=0.9, release=1.0, pan=-0.04)
    play_organ_chord([BB_P5, BB_P6, BB_P10, BB_P12], amp=0.122, dur=5.5, stop="positive", pan=-0.14)
    goto(270.08)
    play_organ(A_P2, amp=0.128, dur=5.6, stop="pedal", attack=0.9, release=1.2, pan=-0.04)
    play_organ_chord([A_P4, D_P8, A_P6, A_P8], amp=0.124, dur=2.2, stop="principal", attack=0.5, release=0.55, pan=+0.14)
    goto(272.28)
    play_organ_chord([A_P4, A_P5, A_P6, A_P8], amp=0.126, dur=3.3, stop="principal", attack=0.35, release=1.1, pan=+0.14)

    # Slide 4 Sub Uno Sono (b.276–300)
    goto(276.06)
    play_organ(26.0, amp=0.052, dur=10.5, stop="pedal", attack=1.8, release=1.8, pan=0.0)
    play_organ(D_P4, amp=0.095, dur=10.5, stop="flute", attack=1.4, release=1.8, pan=-0.12)
    s4_org_mid = glide_curve(65.0, D_P10, hold_beats=4.0, glide_beats=6.0, total_beats=10.5)
    s4_org_hi = glide_curve(67.0, D_P12, hold_beats=4.0, glide_beats=6.0, total_beats=10.5)
    play_organ(s4_org_mid, amp=0.092, dur=10.5, stop="flute", attack=1.4, release=1.8, pan=+0.12)
    play_organ(s4_org_hi, amp=0.088, dur=10.5, stop="flute", attack=1.6, release=1.8, pan=-0.06)
    goto(286.06)
    play_organ(26.0, amp=[(0.0, 0.050), (2.2, 0.047), (5.5, 0.032), (8.8, 0.016), (11.5, 0.006), (13.4, 0.0008)], dur=13.2, stop="pedal", attack=1.2, release=0.6, pan=0.0)
    play_organ_chord([D_P4, D_P6, D_P10, D_P12], amp=[(0.0, 0.088), (2.2, 0.082), (5.5, 0.054), (8.8, 0.026), (11.5, 0.009), (13.4, 0.0010)], dur=13.2, stop="flute", attack=1.2, release=0.6, pan=-0.06)
    play_organ(D_P16, amp=[(0.0, 0.052), (2.8, 0.049), (6.5, 0.034), (10.0, 0.016), (12.2, 0.005), (13.4, 0.0006)], dur=13.2, stop="flute", attack=1.8, release=0.6, pan=+0.10)
    goto(TOTAL_BEATS)


def _p1_wheel(b0: float, n_steps: int, cycle: Sequence, amp: float, una: bool = False, anchor_ch=None):
    dt = 4.0 / n_steps
    for k in range(n_steps):
        goto(round(b0 + k * dt, 4))
        if k == 0 and anchor_ch is not None:
            play_piano_chord(anchor_ch, amp=amp * 1.12, dur=1.6, piano_id=1, pedal=1.8, roll=0.02, una_corda=una, advance=False)
        else:
            ped_k = 0.75 if n_steps <= 8 else (0.42 if n_steps <= 12 else 0.0)
            play_piano(cycle[k % len(cycle)], amp=amp * (1.05 if k % (max(2, n_steps // 4)) == 0 else 0.88), dur=dt * 0.88, piano_id=1, pedal=ped_k, una_corda=una, cantabile=False, send=0.20)


def piano_1_thread():
    with piano_tone_fx():
        # S1 (Valley 1 b.44–60 tacet)
        goto(4.04)
        play_piano_bell(f0=F_D, partial_p=4.0, amp=0.17, dur=4.8, pedal=6.2, tuning="pure", register="low", una_corda=True, piano_id=1)
        goto(20.04)
        play_piano_bell(f0=F_D, partial_p=8.0, amp=0.18, dur=5.0, pedal=7.0, tuning="pure", register="mid", una_corda=True, piano_id=1)
        goto(36.04)
        play_piano_chord([D_P4, D_P6, D_P8], amp=0.18, dur=6.0, piano_id=1, pedal=6.8, roll=0.06, una_corda=True, advance=False)

        # S2: Trochaic organum & escalating wheels (b.64–124)
        goto(64.03)
        for idx_t, (n_t, d_t) in enumerate((
            (D_P12, 2.0), (D_P10, 1.0), (D_P8, 2.0), (D_P9, 1.0), (D_P12, 2.0), (D_P14, 1.0),
            (D_P16, 2.0), (D_P12, 1.0), (G_P9, 2.0), (G_P8, 1.0), (G_P6, 2.0), (D_P8, 2.8),
        )):
            play_piano(n_t, amp=0.165 + 0.004 * (idx_t % 4), dur=d_t, piano_id=1, pedal=3.0, una_corda=True, cantabile=True)
            sleep(d_t)

        for b_0, n_st, is_u, a_w, cyc_w, anc_w in (
            (84.032, 6, True, 0.190, (G_P6, G_P8, G_P10, G_P8, G_P9, G_P6), [G_P3, G_P6, G_P10]),
            (88.032, 6, True, 0.194, (G_P6, G_P8, G_P12, G_P9, G_P8, G_P6), [G_P4, G_P8]),
            (92.032, 6, True, 0.198, (G_P6, G_P9, G_P10, G_P12, G_P10, G_P8), [G_P3, G_P8, G_P12]),
            (96.032, 6, True, 0.202, (BB_P6, BB_P8, BB_P10, BB_P12, BB_P10, BB_P8), [BB_P4, BB_P8, BB_P10]),
            (100.032, 6, True, 0.205, (BB_P6, BB_P10, BB_P12, A_P5, A_P6, A_P8), [BB_P5, BB_P10]),
            (104.032, 6, True, 0.208, (A_P5, A_P6, A_P8, A_P10, A_P8, A_P6), [A_P3, A_P6, A_P8]),
            (108.032, 8, True, 0.202, (D_P4, D_P6, D_P8, D_P12, D_P8, D_P6), [D_P4, D_P8]),
            (112.032, 8, True, 0.206, (D_P6, D_P8, D_P12, D_P16, D_P12, D_P8), [D_P4, D_P8, D_P12]),
            (116.032, 9, True, 0.210, (D_P6, D_P8, D_P10, D_P12, D_P10, D_P8), [D_P4, D_P8, D_P10]),
            (120.032, 9, True, 0.214, (D_P8, D_P10, D_P12, D_P14, D_P12, D_P10), [D_P4, D_P10, D_P12]),
            # S3: Summa Architectura Thomistica (10 -> 12 -> 16/bar)
            (124.032, 10, True, 0.204, (D_P6, D_P8, D_P9, D_P10, D_P12), [D_P3, D_P8, D_P10]),
            (128.032, 10, True, 0.208, (D_P6, D_P8, D_P10, D_P12, D_P14), [D_P4, D_P8, D_P12]),
            (132.032, 10, False, 0.202, (D_P6, D_P8, D_P10, D_P12, D_P9), [D_P3, D_P6, D_P10]),
            (136.032, 10, False, 0.206, (G_P4, G_P6, G_P8, G_P9, G_P10), [G_P3, G_P6, G_P8]),
            (140.032, 10, False, 0.210, (G_P6, G_P8, G_P9, G_P10, G_P12), [G_P4, G_P8, G_P10]),
            (144.032, 10, False, 0.214, (A_P4, A_P5, A_P6, A_P8, A_P10), [A_P3, A_P5, A_P8]),
            (148.032, 12, False, 0.204, (G_P4, G_P6, G_P8, G_P9, G_P10, G_P8), [G_P3, G_P6, G_P10]),
            (152.032, 12, False, 0.208, (G_P6, G_P8, G_P9, G_P10, G_P12, G_P9), [G_P3, G_P8, G_P12]),
            (156.032, 12, False, 0.212, (A_P4, A_P5, A_P6, A_P8, A_P9, A_P6), [A_P3, A_P5, A_P8]),
            (160.032, 16, False, 0.198, (A_P4, A_P6, A_P8, A_P9, A_P10, A_P8, A_P7, A_P6), [A_P3, A_P6, A_P10]),
            (164.032, 16, False, 0.202, (D_P4, D_P6, D_P8, D_P10, D_P12, D_P10, D_P9, D_P8), [D_P3, D_P6, D_P10]),
            (168.032, 16, False, 0.206, (A_P4, A_P5, A_P6, A_P8, A_P10, A_P12, A_P10, A_P8), [A_P2, A_P5, A_P8]),
        ):
            _p1_wheel(b_0, n_st, cyc_w, amp=a_w, una=is_u, anchor_ch=anc_w)

        # S3 climax 20/bar quintuplets (b.172–187.2; Valley 2 b.188–200 tacet)
        for b_0, n_lim, a_5, cyc_5, anc_5 in (
            (172.032, 20, 0.198, (A_P4, A_P6, A_P7, A_P8, A_P10), [A_P2, A_P5, A_P8]),
            (176.032, 20, 0.204, (A_P5, A_P6, A_P8, A_P9, A_P12), [A_P2, A_P6, A_P10]),
            (180.032, 20, 0.208, (D_P4, D_P8, 67.0, 70.0, 72.0), [D_P2, D_P4, 67.0, 70.0]),
            (184.032, 17, 0.214, (D_P4, 67.0, 70.0, 72.0, D_P16), [26.0, D_P2, D_P4, 67.0, 72.0]),
        ):
            for k in range(n_lim):
                goto(round(b_0 + k * 0.20, 4))
                if k == 0:
                    play_piano_chord(anc_5, amp=a_5 * 1.18, dur=1.5, piano_id=1, pedal=1.6, roll=0.02, advance=False)
                else:
                    play_piano(cyc_5[k % 5], amp=a_5 * (0.94 if k % 5 == 0 else 0.78), dur=0.18, piano_id=1, pedal=0.0, cantabile=False, send=0.18)

        # S4: Lux Terribilis (b.200–244)
        goto(200.04)
        play_piano_bell(f0=F_D, partial_p=16.0, amp=0.36, dur=3.4, pedal=3.4, tuning="pure", register="high", piano_id=1)
        goto(204.04)
        play_piano_chord([FS_P2, FS_P3, FS_P6, FS_P10, FS_P12], amp=0.36, dur=3.8, piano_id=1, pedal=4.0, roll=0.06, accent=1.22, advance=False)
        goto(208.03)
        play_piano_chord([FS_P2, FS_P3, FS_P4, FS_P8, FS_P10, FS_P14], amp=0.34, dur=3.5, piano_id=1, pedal=3.5, roll=0.08, advance=False)
        goto(212.05)
        play_piano_bell(f0=F_D, partial_p=16.0, amp=0.36, dur=4.0, pedal=4.2, tuning="pure", register="great", piano_id=1)
        goto(216.03)
        play_piano_chord([26.0, D_P2, D_P3, D_P5, D_P10, D_P16, D_P20], amp=0.35, dur=3.5, piano_id=1, pedal=3.5, roll=0.07, accent=1.18, advance=False)
        goto(220.04)
        play_piano_chord([EB_P2, EB_P4, EB_P4 + 6.0, EB_P8], amp=0.36, dur=6.4, piano_id=1, pedal=6.4, roll=0.02, accent=1.32, cantabile_top=False, advance=False)
        goto(236.04)
        play_piano_chord([D_P2, D_P3, D_P4, D_P7, D_P16], amp=0.29, dur=6.8, piano_id=1, pedal=7.4, roll=0.12, una_corda=True, advance=False)

        # S5: Unitas Civitatis (b.244–300)
        goto(244.04)
        play_piano_peal(
            f0=F_D, cells=((16.0, 3.0), (12.0, 3.0), (14.0, 3.0), (8.0, 2.8)),
            amp=0.25, tuning="pure", register="mid", piano_id=1, swing=False, pedal=4.5, advance=True,
        )
        goto(256.04)
        play_piano_chord([G_P3, G_P6, G_P8, G_P12], amp=0.25, dur=5.5, piano_id=1, pedal=6.0, roll=0.07, advance=False)
        goto(264.04)
        play_piano_chord([BB_P4, BB_P6, BB_P10, BB_P15], amp=0.24, dur=5.5, piano_id=1, pedal=5.8, roll=0.07, advance=False)
        goto(270.04)
        play_piano_chord([A_P3, D_P8, A_P8, A_P12], amp=0.23, dur=3.2, piano_id=1, pedal=3.6, roll=0.07, advance=False)
        goto(272.24)
        play_piano_chord([A_P5, A_P10], amp=0.19, dur=3.3, piano_id=1, pedal=3.8, roll=0.06, una_corda=True, advance=False)
        goto(286.04)
        play_piano_chord([D_P3, D_P6, D_P10, D_P12, D_P16], amp=0.21, dur=8.5, piano_id=1, pedal=9.5, roll=0.12, una_corda=True, advance=False)
        goto(286.40)
        play_piano_resonance(F_D, beats=12.4, amp=0.052, attack=1.8, partials=(4, 6, 8, 10, 12, 16), piano_id=1, send=0.46, advance=False)
        goto(TOTAL_BEATS)


def _p2_wheel(b0: float, n_steps: int, cycle: Sequence, amp: float, una: bool = False, dyad=None):
    dt = 4.0 / n_steps
    for k in range(n_steps):
        goto(round(b0 + k * dt, 4))
        if k == 0 and dyad is not None:
            play_piano_chord(dyad, amp=amp * 1.10, dur=1.3, piano_id=2, pedal=1.4, roll=0.02, una_corda=una, advance=False)
        else:
            ped_k = 0.65 if n_steps <= 10 else (0.35 if n_steps <= 15 else 0.0)
            play_piano(cycle[k % len(cycle)], amp=amp * (1.02 if k % (max(3, n_steps // 4)) == 0 else 0.85), dur=dt * 0.86, piano_id=2, pedal=ped_k, una_corda=una, cantabile=False, send=0.20)


def piano_2_thread():
    with piano_tone_fx():
        # S1 (Valley 1 b.44–60 tacet)
        goto(8.06)
        play_piano_bell(f0=F_D, partial_p=6.0, amp=0.16, dur=4.2, pedal=5.5, tuning="pure", register="mid", una_corda=True, piano_id=2)
        goto(32.06)
        play_piano_bell(f0=F_D, partial_p=12.0, amp=0.17, dur=5.5, pedal=7.0, tuning="pure", register="high", una_corda=True, piano_id=2)

        # S2: Upper-register trochaic canon & counter-wheels (b.65.53–124)
        goto(65.53)
        for idx_c, (n_c, d_c) in enumerate((
            (D_P16, 2.0), (D_P14, 1.0), (D_P12, 2.0), (D_P14, 1.0), (D_P16, 2.0), (D_P18, 1.0),
            (D_P16, 2.0), (D_P12, 1.0), (G_P12, 2.0), (G_P10, 1.0), (G_P9, 2.8),
        )):
            play_piano(n_c, amp=0.155 + 0.004 * (idx_c % 3), dur=d_c, piano_id=2, pedal=2.8, una_corda=True, cantabile=True)
            sleep(d_c)

        for b_0, n_st, is_u, a_w, cyc_w, dy_w in (
            (84.072, 4, True, 0.180, (G_P12, G_P10, G_P9, G_P8), [G_P8, G_P12]),
            (88.072, 4, True, 0.184, (G_P12, G_P9, G_P10, G_P12), [G_P9, G_P12]),
            (92.072, 8, True, 0.182, (G_P8, G_P9, G_P10, G_P12), [G_P8, G_P12]),
            (96.072, 8, True, 0.186, (BB_P10, BB_P12, BB_P15, BB_P16), [BB_P12, BB_P15]),
            (100.072, 8, True, 0.190, (BB_P12, BB_P15, A_P8, A_P10), None),
            (104.072, 8, True, 0.194, (A_P8, A_P9, A_P10, A_P12), [A_P8, A_P12]),
            (108.072, 5, True, 0.192, (D_P12, D_P16, D_P12, D_P8, D_P12), None),
            (112.072, 5, True, 0.196, (D_P12, D_P14, D_P16, D_P12, D_P16), None),
            (116.072, 10, True, 0.192, (D_P10, D_P12, D_P14, D_P16, D_P12), [D_P10, D_P16]),
            (120.072, 10, True, 0.196, (D_P12, D_P14, D_P16, D_P18, D_P14), [D_P12, D_P16]),
            # S3: Summa Architectura Thomistica (12 -> 15 -> 18/bar)
            (124.072, 12, True, 0.188, (D_P10, D_P12, D_P14, D_P16, D_P14, D_P12), [D_P12, D_P16]),
            (128.072, 12, True, 0.192, (D_P12, D_P14, D_P16, D_P18, D_P16, D_P12), [D_P10, D_P16]),
            (132.072, 12, False, 0.186, (D_P10, D_P12, D_P16, D_P14, D_P12, D_P9), [D_P12, D_P16]),
            (136.072, 12, False, 0.190, (G_P8, G_P9, G_P10, G_P12, G_P10, G_P9), [G_P8, G_P12]),
            (140.072, 12, False, 0.194, (G_P9, G_P10, G_P12, D_P18, G_P12, G_P10), [G_P9, G_P12]),
            (144.072, 12, False, 0.198, (A_P8, A_P9, A_P10, A_P12, A_P10, A_P9), [A_P8, A_P12]),
            (148.072, 15, False, 0.184, (G_P8, G_P9, G_P10, G_P12, D_P18), [G_P8, G_P12]),
            (152.072, 15, False, 0.188, (G_P9, G_P10, G_P12, D_P18, G_P12), [G_P9, D_P18]),
            (156.072, 15, False, 0.190, (A_P8, A_P9, A_P10, A_P12, D_P20), [A_P8, A_P12]),
            (160.072, 18, False, 0.182, (A_P8, A_P9, A_P10, A_P12, D_P20, A_P12), [A_P9, A_P12]),
            (164.072, 18, False, 0.186, (D_P10, D_P12, D_P14, D_P16, D_P18, D_P14), [D_P12, D_P16]),
            (168.072, 18, False, 0.190, (A_P8, A_P9, A_P10, A_P12, D_P18, A_P10), [A_P8, A_P12]),
        ):
            _p2_wheel(b_0, n_st, cyc_w, amp=a_w, una=is_u, dyad=dy_w)

        # S3 climax 24/bar sextuplets (b.172–187.2; Valley 2 b.188–200 tacet)
        dt_6 = 1.0 / 6.0
        for b_0, n_lim, a_5, cyc_5, dy_5 in (
            (172.072, 24, 0.176, (A_P8, A_P9, A_P10, A_P12, D_P18, A_P10), [A_P8, A_P12]),
            (176.072, 24, 0.182, (A_P9, A_P10, A_P12, 76.0, D_P20, 76.0), [A_P9, A_P12, 76.0]),
            (180.072, 24, 0.186, (67.0, 70.0, 72.0, 74.0, 79.0, 72.0), [67.0, 70.0, 72.0, 79.0]),
            (184.072, 20, 0.192, (67.0, 70.0, 72.0, 74.0, 79.0, 84.0), [67.0, 72.0, 74.0, 84.0]),
        ):
            for k in range(n_lim):
                goto(round(b_0 + k * dt_6, 4))
                if k == 0:
                    play_piano_chord(dy_5, amp=a_5 * 1.15, dur=1.3, piano_id=2, pedal=1.4, roll=0.02, advance=False)
                else:
                    play_piano(cyc_5[k % 6], amp=a_5 * (0.92 if k % 6 == 0 else 0.76), dur=0.15, piano_id=2, pedal=0.0, cantabile=False, send=0.18)

        # S4: Lux Terribilis (b.200–244)
        goto(200.08)
        play_piano_chord([D_P8, D_P11, D_P12, D_P13, D_P14, D_P16], amp=0.35, dur=3.4, piano_id=2, pedal=3.4, roll=0.14, advance=False)
        goto(204.08)
        with fx("echo", phase=0.6667, decay=3.2, mix=0.34), convolve_fx(IR_FEM_SWEEP, mix=0.42, fallback="vowel", vowel="a"), fx("eq", low_shelf=-3.5, low_freq=210.0), fx("level", amp=0.84):
            play_piano_bell(f0=F_FS, partial_p=16.0, amp=0.36, dur=6.8, pedal=7.2, tuning="pure", register="mid", piano_id=2)
            goto(212.09)
            play_piano_bell(f0=F_FS, partial_p=16.0, amp=0.35, dur=4.0, pedal=4.2, tuning="pure", register="mid", piano_id=2)
            goto(216.07)
            play_piano_chord([D_P12, D_P16, FS_P12, FS_P16], amp=0.35, dur=3.5, piano_id=2, pedal=3.5, roll=0.08, advance=False)
        goto(220.08)
        with fx("distortion", distort=0.52, mix=0.40), fx("flanger", phase=6.0, depth=0.0038, delay=0.002, decay=0.5, mix=0.38), fx("level", amp=0.84):
            play_piano_chord([EB_P8, 64.0, EB_P10, EB_P12, EB_P15], amp=0.36, dur=6.4, piano_id=2, pedal=6.4, roll=0.06, accent=1.22, advance=False)
        goto(238.03)
        play_piano_chord([D_P8, D_P12, D_P14, D_P16], amp=0.23, dur=5.2, piano_id=2, pedal=5.6, roll=0.14, una_corda=True, advance=False)

        # S5: Unitas Civitatis (b.244–300)
        goto(245.54)
        play_piano_peal(
            f0=F_D, cells=((16.0, 3.0), (12.0, 3.0), (14.0, 3.0), (16.0, 2.8)),
            amp=0.22, tuning="pure", register="high", piano_id=2, swing=False, pedal=4.5, advance=True,
        )
        goto(259.08)
        play_piano_bell(f0=F_G, partial_p=12.0, amp=0.23, dur=4.8, pedal=5.5, tuning="pure", register="high", piano_id=2)
        goto(272.08)
        play_piano_bell(f0=F_A, partial_p=12.0, amp=0.23, dur=3.8, pedal=4.5, tuning="pure", register="high", piano_id=2)
        goto(288.08)
        play_piano_chord([D_P8, D_P12, D_P16, D_P20], amp=0.19, dur=8.0, piano_id=2, pedal=9.0, roll=0.14, una_corda=True, advance=False)
        goto(TOTAL_BEATS)


@belfry_distance_fx()
def bells_thread():
    # S1 (Valley 1 b.44–60 tacet)
    goto(0.06)
    play_large_bell(f0=F_D, partial_p=4.0, tuning="minor", amp=0.14, dur=8.2, pan=-0.14)
    goto(28.02)
    play_church_bell(f0=F_D, partial_p=8.0, tuning="pure", amp=0.12, dur=7.5, pan=+0.18)

    # S2 & S3: Escalating bell queue (b.60–187.015; Valley 2 b.188–200 tacet)
    goto(60.02)
    play_small_bell(f0=F_D, partial_p=16.0, tuning="carillon", amp=0.10, dur=4.5, pan=+0.26)
    bell_ev: list[tuple[float, str, object, str, float, float, float]] = [(84.015, "large", G_P4, "pure", 0.140, 6.0, -0.16)]
    for idx_b1, (t_b1, p_b1) in enumerate((
        (85.515, G_P12), (87.015, G_P10), (90.015, G_P8), (91.515, G_P12), (93.015, G_P9), (94.515, G_P10),
        (96.015, BB_P10), (98.015, BB_P12), (100.015, BB_P15), (102.015, BB_P12), (104.015, A_P10), (106.015, A_P12),
    )):
        kind_1 = "church" if t_b1 in (96.015, 104.015) else ("tubular" if idx_b1 % 3 == 1 else "small")
        bell_ev.append((t_b1, kind_1, p_b1, "pure" if kind_1 != "small" else "carillon", 0.142 + 0.002 * idx_b1, 2.4, +0.26 if idx_b1 % 2 == 0 else -0.26))

    bell_ev.append((116.015, "church", D_P8, "pure", 0.148, 5.0, -0.18))
    for idx_b2, p_b2 in enumerate((D_P12, D_P16, D_P8, D_P12, D_P16, D_P10, D_P12, D_P14, D_P16, D_P18)):
        bell_ev.append((round(108.765 + idx_b2 * 1.5, 4), "small" if idx_b2 % 2 == 0 else "tubular", p_b2, "pure", 0.140 + 0.002 * idx_b2, 1.9, -0.28 if idx_b2 % 2 else +0.28))

    for bar_b3, (b_0, root_b, cyc_b3, n_per) in enumerate((
        (124.015, D_P4, (D_P12, D_P10, D_P16), 3), (128.015, None, (D_P14, D_P12, D_P16), 3),
        (132.015, D_P8, (D_P16, D_P12, D_P10, D_P14), 4), (136.015, G_P4, (G_P12, G_P9, G_P10, G_P8), 4),
        (140.015, None, (G_P10, G_P12, D_P18, G_P9), 4), (144.015, A_P4, (A_P12, A_P9, A_P10, A_P8), 4),
    )):
        if root_b is not None:
            bell_ev.append((b_0, "large" if bar_b3 in (0, 3) else "church", root_b, "pure", 0.150, 5.2, -0.15))
        dt_b3 = 4.0 / n_per
        for k in range(n_per):
            if k == 0 and root_b is not None:
                continue
            bell_ev.append((round(b_0 + k * dt_b3, 4), "small" if k % 2 else "tubular", cyc_b3[k % len(cyc_b3)], "carillon" if k % 2 else "pure", 0.146 + 0.003 * bar_b3, 1.6, +0.28 if k % 2 else -0.28))

    for idx_4, (b_0, bour_n, cyc_6) in enumerate((
        (148.015, G_P4, (G_P8, G_P10, G_P12, G_P9, G_P12, G_P10)),
        (152.015, None, (G_P9, G_P12, D_P18, G_P12, G_P10, G_P8)),
        (156.015, A_P4, (A_P8, A_P10, A_P12, A_P9, A_P12, A_P10)),
        (160.015, None, (A_P9, A_P12, D_P20, A_P12, A_P10, A_P8)),
        (164.015, D_P8, (D_P10, D_P12, D_P16, D_P14, D_P16, D_P12)),
        (168.015, A_P4, (A_P8, A_P10, A_P12, D_P18, A_P12, A_P9)),
    )):
        if bour_n is not None:
            bell_ev.append((b_0, "large" if idx_4 in (0, 2, 5) else "church", bour_n, "pure", 0.154, 5.0, -0.16))
        for k in range(6):
            if k == 0 and bour_n is not None:
                continue
            bell_ev.append((round(b_0 + k * (2.0 / 3.0), 4), "small" if k % 2 else "tubular", cyc_6[k], "carillon" if k % 2 else "pure", 0.148 + 0.003 * idx_4, 1.3, +0.30 if k % 2 else -0.30))

    for idx_5, (b_0, bour_5, tun_5, cyc_8, n_8) in enumerate((
        (172.015, A_P4, "pure", (A_P8, A_P10, A_P12, A_P9, A_P12, D_P18, A_P10, A_P12), 8),
        (176.015, A_P8, "pure", (A_P9, A_P12, 76.0, A_P10, A_P12, D_P20, 76.0, A_P12), 8),
        (180.015, D_P4, "iron", (67.0, 70.0, 72.0, 74.0, 67.0, 72.0, 70.0, 74.0), 8),
        (184.015, 67.0, "iron", (70.0, 72.0, 74.0, 67.0, 70.0, 72.0, 74.0), 7),
    )):
        bell_ev.append((b_0, "large" if idx_5 in (0, 2) else "church", bour_5, tun_5, 0.162, 4.8 if idx_5 < 3 else 3.2, -0.14))
        for k in range(1, n_8):
            bell_ev.append((round(b_0 + k * 0.5, 4), "small" if k % 2 else "tubular", cyc_8[k % len(cyc_8)], tun_5 if tun_5 == "iron" else "carillon", 0.138 + 0.004 * idx_5, 1.0 if (idx_5 == 3 and k >= 5) else 1.3, +0.30 if k % 2 else -0.30))

    for t_b, k_b, n_b, tun_b, a_b, d_b, pan_b in sorted(bell_ev, key=lambda x: x[0]):
        goto(t_b)
        play_bell(note=n_b, kind=k_b, tuning=tun_b, amp=a_b, dur=d_b, pan=pan_b)

    # S4: Lux Terribilis (b.200–244)
    goto(200.02)
    play_large_bell(f0=F_D, partial_p=4.0, tuning="pure", amp=0.18, dur=3.5, pan=-0.18)
    goto(200.06)
    play_tubular_bell(f0=F_D, partial_p=16.0, tuning="pure", amp=0.14, dur=3.4, pan=+0.28)
    goto(204.02)
    ir_fem_sweep_2 = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Impulses-effects-musical", "fem_sweep_2.wav")
    with convolve_fx(ir_fem_sweep_2, mix=0.48, fallback="vowel", vowel="a"), fx("eq", low_shelf=-3.5, low_freq=210.0), fx("level", amp=0.86):
        play_church_bell(f0=F_FS, partial_p=8.0, tuning="pure", amp=0.16, dur=7.2, pan=+0.22)
        goto(207.02)
        play_small_bell(f0=F_FS, partial_p=16.0, tuning="carillon", amp=0.13, dur=3.4, pan=-0.30)
        goto(212.02)
        play_large_bell(f0=F_D, partial_p=2.0, tuning="pure", amp=0.20, dur=7.2, pan=-0.12)
        goto(212.07)
        play_church_bell(f0=F_FS, partial_p=8.0, tuning="pure", amp=0.15, dur=7.0, pan=+0.26)
        for k_ls, (t_ls, p_ls) in enumerate(((212.52, 24.0), (214.02, 20.0), (215.52, 16.0), (217.02, 24.0), (218.52, 20.0))):
            goto(t_ls)
            play_small_bell(f0=F_D, partial_p=p_ls, tuning="carillon", amp=0.105 + 0.004 * k_ls, dur=2.6, pan=(+0.32 if k_ls % 2 == 0 else -0.32))
    goto(220.02)
    with fx("distortion", distort=0.55, mix=0.44), fx("echo", phase=0.375, decay=1.8, mix=0.28), fx("level", amp=0.85):
        play_large_bell(note=EB_P4, tuning="iron", amp=0.20, dur=5.8, pan=+0.18)
    goto(236.02)
    play_large_bell(note=D_P2, tuning="pure", amp=0.16, dur=7.5, pan=-0.14)

    # S5: Unitas Civitatis (b.244–300)
    goto(244.02)
    play_large_bell(f0=F_D, partial_p=4.0, tuning="pure", amp=0.16, dur=7.5, pan=-0.14)
    goto(250.02)
    play_church_bell(f0=F_D, partial_p=12.0, tuning="pure", amp=0.14, dur=6.0, pan=+0.20)
    goto(256.02)
    play_large_bell(f0=F_G, partial_p=4.0, tuning="pure", amp=0.15, dur=7.0, pan=-0.16)
    goto(262.02)
    play_small_bell(f0=F_G, partial_p=12.0, tuning="carillon", amp=0.12, dur=4.8, pan=+0.24)
    goto(270.02)
    play_church_bell(f0=F_A, partial_p=8.0, tuning="pure", amp=0.14, dur=5.8, pan=-0.16)
    goto(286.02)
    play_large_bell(f0=F_D, partial_p=4.0, tuning="pure", amp=0.17, dur=8.8, pan=-0.12)
    goto(286.09)
    play_tubular_bell(f0=F_D, partial_p=8.0, tuning="pure", amp=0.17, dur=8.2, pan=+0.20)
    goto(TOTAL_BEATS)


@mallet_shimmer_fx()
def mallets_thread():
    # S1 (Valley 1 b.44–60 tacet)
    goto(12.10)
    play_vibraphone(D_P8, amp=0.16, dur=9.5, bowed=True, pan=+0.14)

    # S2 & S3: Escalating vibraphone & chime queue (b.62–187.4; Valley 2 b.188–200 tacet)
    goto(62.10)
    play_hand_chime(D_P16, amp=0.12, dur=4.5, pan=+0.22)
    goto(70.10)
    play_hand_chime([D_P12, D_P16], amp=0.13, dur=4.5, pan=-0.20)
    goto(78.10)
    play_vibraphone([G_P8, G_P12], amp=0.18, dur=5.5, bowed=True, pan=+0.16)

    mal_ev: list[tuple[float, str, object, float, float, float, bool]] = []
    for idx_m1, n_m1 in enumerate((
        G_P8, G_P10, G_P12, G_P9, G_P8, G_P10, G_P12, G_P8,
        BB_P10, BB_P12, BB_P15, BB_P12, BB_P10, A_P8, A_P12, A_P9,
    )):
        t_m1 = round(84.095 + idx_m1 * 1.5, 4)
        mal_ev.append((t_m1, "vibe", n_m1, 0.200 + 0.002 * idx_m1, 1.30, +0.18, False))
        if idx_m1 % 2 == 0:
            mal_ev.append((t_m1, "chime", n_m1, 0.140 + 0.002 * idx_m1, 2.40, -0.22 if (idx_m1 // 2) % 2 else +0.22, False))

    mal_ev.append((108.095, "vibe", D_P16, 0.18, 13.0, +0.10, True))
    s2_v_cyc = (D_P8, D_P12, D_P16, D_P12, D_P10, D_P14)
    for k_m2 in range(24):
        t_m2 = round(108.095 + k_m2 * (2.0 / 3.0), 4)
        n_2 = (D_P8, D_P12, D_P16)[k_m2 % 3] if k_m2 < 12 else s2_v_cyc[k_m2 % 6]
        mal_ev.append((t_m2, "vibe", n_2, 0.185 + 0.001 * k_m2, 0.58, +0.20 if k_m2 % 2 == 0 else -0.16, False))
        if k_m2 % 3 == 0:
            mal_ev.append((t_m2, "chime", n_2, 0.136, 1.75, -0.22 if (k_m2 // 3) % 2 else +0.22, False))

    for idx_b3, (b_0, cyc_m3) in enumerate((
        (124.095, (D_P8, D_P9, D_P10, D_P12, D_P10, D_P9)),
        (128.095, (D_P8, D_P10, D_P12, D_P14, D_P12, D_P10)),
        (132.095, (D_P8, D_P10, D_P12, D_P16, D_P12, D_P9)),
        (136.095, (G_P6, G_P8, G_P9, G_P10, G_P12, G_P9)),
        (140.095, (G_P8, G_P9, G_P10, G_P12, D_P18, G_P10)),
        (144.095, (A_P6, A_P8, A_P9, A_P10, A_P12, A_P9)),
    )):
        for k_v in range(12):
            mal_ev.append((round(b_0 + k_v * (1.0 / 3.0), 4), "vibe", cyc_m3[k_v % 6], 0.194 + 0.003 * idx_b3, 0.30, +0.20 if k_v % 2 == 0 else -0.16, False))
        for k_c in range(5):
            mal_ev.append((round(b_0 + k_c * 0.80, 4), "chime", cyc_m3[(k_c * 2) % 6], 0.140 + 0.003 * idx_b3, 0.75, -0.24 if k_c % 2 else +0.24, False))

    for idx_b4, (b_0, n_v4, cyc_m4) in enumerate((
        (148.095, 10, (G_P8, G_P9, G_P10, G_P12, G_P9)), (152.095, 10, (G_P8, G_P10, G_P12, D_P18, G_P10)),
        (156.095, 12, (A_P6, A_P8, A_P9, A_P10, A_P12, A_P8)), (160.095, 15, (A_P8, A_P9, A_P10, A_P12, D_P20)),
        (164.095, 15, (D_P8, D_P10, D_P12, D_P14, D_P16)), (168.095, 15, (A_P8, A_P9, A_P10, A_P12, D_P18)),
    )):
        dt_v4 = 4.0 / n_v4
        for k_v in range(n_v4):
            mal_ev.append((round(b_0 + k_v * dt_v4, 4), "vibe", cyc_m4[k_v % len(cyc_m4)], 0.204 + 0.003 * idx_b4, dt_v4 * 0.85, +0.22 if k_v % 2 == 0 else -0.18, False))
        for k_c in range(6):
            mal_ev.append((round(b_0 + k_c * (2.0 / 3.0), 4), "chime", cyc_m4[k_c % len(cyc_m4)], 0.145 + 0.002 * idx_b4, 0.62, -0.24 if k_c % 2 else +0.24, False))

    for idx_b5, (b_0, n_v5, n_c5, cyc_m5) in enumerate((
        (172.095, 16, 10, (A_P8, A_P9, A_P10, A_P12, D_P18)),
        (176.095, 16, 10, (A_P8, A_P10, A_P12, 76.0, D_P20)),
        (180.095, 18, 10, (67.0, 70.0, 72.0, D_P16, 70.0, 67.0)),
        (184.095, 15, 8, (67.0, 70.0, 72.0, D_P16, 72.0, 70.0)),
    )):
        dt_v5 = (3.4 if idx_b5 == 3 else 4.0) / n_v5
        for k_v in range(n_v5):
            mal_ev.append((round(b_0 + k_v * dt_v5, 4), "vibe", cyc_m5[k_v % len(cyc_m5)], 0.214 + 0.004 * idx_b5, dt_v5 * 0.85, +0.22 if k_v % 2 == 0 else -0.18, False))
        dt_c5 = (3.3 if idx_b5 == 3 else 4.0) / n_c5
        for k_c in range(n_c5):
            mal_ev.append((round(b_0 + k_c * dt_c5, 4), "chime", cyc_m5[k_c % len(cyc_m5)], 0.150 + 0.003 * idx_b5, dt_c5 * 0.85, -0.24 if k_c % 2 else +0.24, False))

    for t_ev, kind_ev, n_ev, a_ev, d_ev, pan_ev, is_bow in sorted(mal_ev, key=lambda x: (x[0], 0 if x[1] == "vibe" else 1)):
        goto(t_ev)
        if kind_ev == "chime":
            play_hand_chime(n_ev, amp=a_ev, dur=d_ev, pan=pan_ev)
        else:
            play_vibraphone(n_ev, amp=a_ev, dur=d_ev, release=(None if is_bow else max(0.22, d_ev * 0.6)), bowed=is_bow, pan=pan_ev)

    # S4: Lux Terribilis (b.200–244)
    goto(200.06)
    play_vibraphone(D_P16, amp=0.24, dur=3.90, bowed=True, pan=+0.14)
    goto(204.11)
    play_vibraphone([FS_P8, FS_P12, FS_P14], amp=0.38, dur=3.8, bowed=False, pan=+0.20)
    goto(208.06)
    play_vibraphone([FS_P8, FS_P12, FS_P16], amp=0.39, dur=3.6, bowed=False, pan=+0.22)
    goto(212.12)
    play_vibraphone([D_P8, D_P12, FS_P12, FS_P16], amp=0.35, dur=5.0, bowed=False, pan=+0.20)
    goto(228.12)
    play_vibraphone(D_P16, amp=0.28, dur=10.38, bowed=True, pan=+0.12)
    goto(229.20)
    play_vibraphone(D_P20, amp=0.098, dur=9.8, bowed=True, attack=2.2, cutoff=3400.0, pan=-0.46, send=0.52)
    goto(240.0)
    play_vibraphone([D_P10, D_P12, D_P16], amp=0.22, dur=4.0, bowed=True, pan=+0.18)

    # S5: Unitas Civitatis (b.244–300)
    goto(248.10)
    play_hand_chime([D_P12, D_P16], amp=0.14, dur=5.0, pan=+0.22)
    for k_an, (t_an, n_an) in enumerate(((256.10, G_P9), (258.10, G_P10), (260.10, G_P12), (262.10, G_P9))):
        goto(t_an)
        play_hand_chime(n_an, amp=0.125, dur=2.6, pan=(+0.26 if k_an % 2 == 0 else -0.24))
    goto(264.10)
    play_hand_chime([BB_P12, BB_P15], amp=0.13, dur=4.8, pan=-0.20)
    goto(276.10)
    play_vibraphone([D_P12, D_P16], amp=0.21, dur=12.0, bowed=True, pan=+0.14)
    goto(286.11)
    play_vibraphone([D_P12, D_P16, D_P20], amp=0.21, dur=11.5, bowed=True, attack=2.2, release=2.6, cutoff=3800.0, pan=+0.18, send=0.52)
    goto(287.60)
    play_singing_bowl(D_P20, amp=0.078, dur=10.5, style="rubbed", attack=2.4, release=2.8, pan=-0.30, send=0.52)
    goto(290.10)
    play_hand_chime([D_P16, D_P20], amp=0.115, dur=6.0, pan=+0.22)
    goto(293.80)
    play_hand_chime(D_P16, amp=0.075, dur=4.8, pan=-0.24)
    goto(TOTAL_BEATS)


def timpani_drums_thread():
    # S1
    goto(0.02)
    play_bass_drum(amp=0.16, style="deep", vel="pp", dur=5.5, pan=-0.08)

    # S3: Processional drum & timpani buildup (b.132–187.4)
    goto(132.0)
    for bar_fd in range(4):
        play_frame_drum(amp=0.105 + 0.007 * bar_fd, style="open", size="large", vel="p", pan=-0.20)
        sleep(2.0)
        play_frame_drum(amp=0.088 + 0.006 * bar_fd, style="muted", size="large", vel="p", pan=-0.16)
        sleep(2.0)

    s4_timp = {2: A_P2, 3: A_P2, 4: D_P2, 5: A_P2}
    for bar_s4 in range(6):
        t_b4 = 148.0 + bar_s4 * 4.0
        goto(t_b4)
        if bar_s4 in s4_timp:
            play_timpani(s4_timp[bar_s4], amp=0.19 + 0.015 * (bar_s4 - 2), dur=3.4, vel="p", pan=-0.16)
        play_frame_drum(amp=0.125 + 0.005 * bar_s4, style="open", size="large", vel="p", pan=-0.20)
        goto(t_b4 + 1.5)
        play_rope_snare(amp=0.105 + 0.005 * bar_s4, style="tabor", vel="p", pan=+0.20)
        goto(t_b4 + 3.0)
        play_frame_drum(amp=0.100 + 0.004 * bar_s4, style="hand", size="small", vel="p", pan=-0.14)

    for bar_s5 in range(2):
        t_b5 = 172.0 + bar_s5 * 4.0
        goto(t_b5)
        if bar_s5 == 0:
            play_bass_drum(amp=0.28, style="deep", vel="mf", pan=-0.08)
        play_timpani(A_P2, amp=0.28 + 0.02 * bar_s5, dur=3.6, pan=-0.16)
        for q_step in range(4):
            goto(t_b5 + q_step * 1.0)
            if q_step % 2 == 0:
                play_frame_drum(amp=0.145, style="open", size="large", vel="p", pan=-0.20)
            else:
                play_rope_snare(amp=0.125, style="tabor", vel="p", pan=+0.20)
    goto(180.0)
    play_timpani_roll(D_P2, dur=7.4, release=0.38, amp=[(0.0, 0.14), (5.5, 0.27), (7.3, 0.35)], pan=-0.16, advance=True)

    # S4: Lux Terribilis (Valley 2 b.188–200 tacet)
    goto(200.0)
    play_timpani(D_P2, amp=0.35, dur=4.0, pan=-0.16)
    goto(204.0)
    play_timpani_roll(FS_P2, dur=7.2, release=0.55, amp=[(0.0, 0.14), (7.0, 0.35)], pan=-0.16, advance=True)
    goto(212.0)
    play_bass_drum(amp=0.42, style="deep", vel="ff", pan=-0.08)
    goto(212.03)
    play_timpani(D_P2, amp=0.40, dur=4.0, pan=-0.16)
    goto(216.0)
    play_timpani(D_P3, amp=0.36, dur=2.5, pan=-0.14)
    goto(220.0)
    play_bass_drum(amp=0.44, style="deep", vel="ff", pan=-0.08)
    goto(220.03)
    play_timpani(EB_P2, amp=0.42, dur=4.2, pan=-0.18)
    goto(236.0)
    play_timpani(D_P2, amp=0.34, dur=4.5, pan=-0.16)
    goto(240.0)
    play_timpani_roll(D_P2, dur=4.0, amp=[(0.0, 0.24), (4.0, 0.06)], pan=-0.16, advance=True)

    # S5 (b.244–300)
    goto(244.03)
    play_timpani(D_P2, amp=0.24, dur=5.0, vel="p", pan=-0.16)
    goto(256.03)
    play_timpani(G_P2, amp=0.24, dur=4.5, vel="p", pan=-0.16)
    goto(270.03)
    play_timpani(A_P2, amp=0.23, dur=4.5, vel="p", pan=-0.16)
    goto(286.03)
    play_bass_drum(amp=0.18, style="deep", vel="p", dur=6.0, pan=-0.08)


@distant_wood_metal_fx()
def metals_wood_thread():
    # S2 & S3: Wooden escapement & metallic punctuation (b.84–187.335; Valley 2 tacet)
    for k_w1 in range(24):
        goto(84.135 + k_w1 * 1.0)
        play_wood_perc(amp=0.048 + 0.0005 * k_w1, style=("woodblock" if k_w1 % 2 == 0 else "woodblock_lo"), vel="p", pan=(-0.16 if k_w1 % 2 == 0 else +0.16), send=0.15)

    for k_w2 in range(24):
        goto(round(108.135 + k_w2 * (2.0 / 3.0), 4))
        if k_w2 == 9:
            play_cymbal(amp=0.105, style="bow_2", dur=6.0, pan=+0.24)
        play_wood_perc(amp=0.052 + 0.0004 * k_w2, style=("woodblock", "claves_lo", "woodblock_lo")[k_w2 % 3], vel="p", pan=(-0.18 if k_w2 % 2 == 0 else +0.18), send=0.14)

    for k_w3 in range(48):
        goto(round(124.135 + k_w3 * 0.5, 4))
        if k_w3 % 16 == 0:
            play_iron_perc(amp=0.085, style="triangle_muted", pan=+0.24)
        play_wood_perc(amp=(0.058 if k_w3 % 2 == 0 else 0.046), style=("woodblock", "claves_lo", "woodblock_lo", "claves_hi")[k_w3 % 4], vel="p", pan=(-0.18 if k_w3 % 2 == 0 else +0.18), send=0.14)

    for bar_w4 in range(6):
        b_w4 = 148.135 + bar_w4 * 4.0
        for k_t in range(12):
            goto(round(b_w4 + k_t * (1.0 / 3.0), 4))
            if k_t == 0:
                play_iron_perc(amp=0.088 + 0.003 * bar_w4, style="triangle_muted", pan=(-0.24 if bar_w4 % 2 else +0.24))
            play_wood_perc(amp=(0.062 + 0.002 * bar_w4) * (1.0 if k_t % 3 == 0 else 0.76), style=("woodblock", "claves_lo", "claves_hi")[k_t % 3], vel="p", pan=(-0.20 if k_t % 2 == 0 else +0.20), send=0.13)

    for bar_w5 in range(4):
        b_w5 = 172.135 + bar_w5 * 4.0
        for k_q in range(13 if bar_w5 == 3 else 15):
            goto(round(b_w5 + k_q * (4.0 / 15.0), 4))
            if k_q == 0:
                play_iron_perc(amp=0.095, style="triangle", vel="p", dur=2.0, pan=-0.24)
                if bar_w5 == 2:
                    play_tam_tam(amp=0.20, style="hit", vel="p", dur=6.5, release=0.6, pan=+0.18)
            play_wood_perc(amp=(0.068 + 0.003 * bar_w5) * (1.0 if k_q % 5 == 0 else 0.74), style=("woodblock", "claves_lo", "woodblock_lo", "claves_hi", "slit_lo")[k_q % 5], vel="p", pan=(-0.20 if k_q % 2 == 0 else +0.20), send=0.13)

    # S4 F# -> D+F# orchestral bronze cymbal & tam-tam arc (b.207.2–219.5) & F_EB rupture
    goto(207.20)
    play_cymbal(amp=0.30, style="swell_long", dur=4.9, release=1.1, pan=+0.26, send=0.40)
    play_tam_tam(amp=[(0.0, 0.06), (4.6, 0.22), (5.2, 0.04)], style="roll_med", dur=5.0, release=1.0, pan=-0.20, send=0.42)
    goto(212.04)
    play_cymbal(amp=0.22, style="clash", vel="mp", dur=3.5, release=2.0, pan=-0.26, send=0.42)
    goto(213.50)
    play_cymbal(amp=0.22, style="bow_3", dur=4.4, attack=1.2, release=1.4, pan=+0.30, send=0.48)
    goto(220.06)
    with fx("distortion", distort=0.62, mix=0.46), fx("body", profile="horn", mix=0.40), fx("echo", phase=0.5, decay=2.0, mix=0.26), fx("level", amp=0.82):
        play_iron_perc(amp=0.28, style="anvil_dark", pan=+0.22)
        goto(220.09)
        play_tam_tam(amp=0.28, style="hit", vel="mf", dur=6.5, release=1.2, pan=+0.18)
    goto(286.08)
    play_tam_tam(amp=0.13, style="hit", vel="pp", dur=7.5, release=3.0, pan=+0.18)
    goto(TOTAL_BEATS)


@low_vault_clarity_fx()
def ground_bowls_thread():
    # S1 (Valley 1 b.44–60 tacet)
    goto(0.10)
    play_singing_bowl(D_P8, amp=0.105, dur=9.5, style="rubbed", pan=-0.08)
    play_sub_fundamental(dur=27.5, f0=F_D, amp=0.078, attack=2.6, release=2.6, advance=True)
    goto(28.10)
    play_singing_bowl(D_P12, amp=0.105, dur=10.0, style="rubbed", pan=+0.10)
    play_sub_fundamental(dur=15.4, f0=F_D, amp=0.084, attack=1.8, release=1.5, fifth_amp=0.015, advance=True)

    # S2 & S3 (Valley 2 b.188–200 tacet)
    goto(60.10)
    play_singing_bowl(D_P10, amp=0.11, dur=9.5, style="rubbed", pan=-0.10)
    play_sub_fundamental(dur=23.5, f0=F_D, amp=0.088, attack=1.8, release=2.0, fifth_amp=0.018, advance=True)
    for t_s, dur_s, f_s, amp_s, atk_s, rel_s, fifth_s in (
        (84.10, 11.8, F_G, 0.090, 1.5, 1.8, None), (96.10, 6.8, F_BB, 0.092, 1.2, 1.2, None),
        (103.10, 4.8, F_A, 0.096, 1.2, 1.4, None),
    ):
        goto(t_s)
        play_sub_fundamental(dur=dur_s, f0=f_s, amp=amp_s, attack=atk_s, release=rel_s, advance=True)
    goto(108.12)
    play_singing_bowl(D_P14, amp=0.115, dur=11.0, style="rubbed", pan=+0.38, send=0.48)
    play_singing_bowl(D_P16, amp=0.086, dur=12.5, style="rubbed", attack=2.2, pan=-0.42, send=0.50)
    play_sub_fundamental(dur=15.5, f0=F_D, amp=0.096, attack=1.6, release=2.2, fifth_amp=0.020, advance=True)

    for t_s, dur_s, f_s, amp_s, atk_s, rel_s, fifth_s in (
        (124.10, 11.8, F_D, 0.096, 1.4, 1.5, 0.018), (136.10, 7.8, F_G, 0.098, 1.2, 1.4, None),
        (144.10, 3.8, F_A, 0.100, 1.0, 1.2, None), (148.12, 7.8, F_G, 0.104, 1.2, 1.4, None),
        (156.12, 7.8, F_A, 0.108, 1.2, 1.4, 0.020), (164.12, 3.8, F_D, 0.110, 1.0, 1.2, 0.020),
        (168.12, 3.8, F_A, 0.112, 1.0, 1.2, 0.022), (172.12, 7.8, F_A, 0.115, 1.0, 1.2, 0.022),
        (180.12, 7.2, F_D, 0.118, 0.9, 0.55, 0.024),
        # S4: Lux Terribilis
        (200.10, 3.3, F_D, 0.105, 0.7, 0.6, None), (204.12, 7.2, F_FS, 0.118, 1.0, 0.7, None),
        (212.14, 7.2, F_D, 0.130, 0.9, 0.7, 0.028), (220.12, 7.2, F_EB, 0.128, 0.6, 0.7, None),
    ):
        goto(t_s)
        kw_s = dict(dur=dur_s, f0=f_s, amp=amp_s, attack=atk_s, release=rel_s, advance=True)
        if fifth_s is not None:
            kw_s["fifth_amp"] = fifth_s
        play_sub_fundamental(**kw_s)

    goto(228.02)
    play_singing_bowl(D_P16, amp=0.110, dur=12.0, style="rubbed", pan=-0.04)
    goto(236.06)
    play_sub_fundamental(dur=7.4, f0=F_D, amp=0.0476, attack=2.0, release=1.4, send=0.24, advance=True)

    # S5 (b.244–300)
    goto(244.12)
    play_sub_fundamental(dur=11.8, f0=F_D, amp=0.098, attack=1.6, release=1.8, fifth_amp=0.020, advance=True)
    goto(256.12)
    play_sub_fundamental(dur=7.8, f0=F_G, amp=0.100, attack=1.4, release=1.6, advance=True)
    goto(264.12)
    play_sub_fundamental(dur=5.8, f0=F_BB, amp=0.098, attack=1.2, release=1.0, advance=True)
    goto(270.12)
    play_sub_fundamental(dur=5.8, f0=F_A, amp=0.098, attack=1.0, release=1.6, advance=True)
    goto(276.12)
    play_singing_bowl(D_P12, amp=0.115, dur=12.0, style="rubbed", pan=-0.36, send=0.48)
    play_singing_bowl(D_P16, amp=0.084, dur=14.0, style="rubbed", attack=2.4, pan=+0.40, send=0.50)
    with dynamics([(0.0, 1.00), (11.5, 1.00), (15.0, 0.66), (18.5, 0.32), (21.2, 0.11), (23.4, 0.015)], curve="cosine"):
        play_sub_fundamental(dur=23.1, f0=F_D, amp=0.094, attack=1.8, release=0.6, fifth_amp=0.022, advance=True)
    goto(TOTAL_BEATS)


# --- 5. Choral Threads ---

@choir_gallery_fx(high_voice=False)
def choir_bass_thread():
    # S1: Men's recitation (adoramus + dominum) & Valley 1 canon (b.48.8)
    goto(28.0)
    sing_voice(D_P4, dur=7.8, voice="bass_1", ensemble="blend", blend_ratio=0.72, word="adoramus", release_syl=False, amp=0.148, attack=0.9, release=0.9, connect=False)
    sing_voice(D_P4, dur=7.8, voice="bass_1", ensemble="blend", blend_ratio=0.72, word="dominum", release_syl="oom", amp=0.146, attack=0.5, release=1.4, connect=False)
    goto(48.8)
    with fx("hpf", cutoff="750hz", slope=12), fx("lpf", cutoff="4200hz", slope=12):
        play_vocal_whisper(
            os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "poly whisper", "poly slow", "B", "mc_poly_S_whisper_03_kyri_b.wav"),
            amp=0.052, attack=1.2, sustain=3.2, release=1.8, pan=-0.28, send=0.62, normalize=True,
        )
    with dynamics([(0.0, 0.45), (2.4, 0.88), (6.5, 0.92), (10.8, 0.35)], curve="cosine"):
        st_voice(BB_P4, dur=4.2, voice="basso_profondo", ensemble="choir", vowel=[(0.0, "mm"), (1.8, "oo"), (3.2, "oh")], amp=0.118, attack=1.1, release=0.9, connect=False)
        goto(53.02)
        st_voice(D_P4, dur=6.6, voice="basso_profondo", ensemble="blend", blend_ratio=0.60, vowel=[(0.0, "oh"), (1.8, "oo"), (4.2, "mm")], amp=0.118, release=1.3, connect=False)

    # S2 & S3
    sing_seq("basso_profondo", 60.02, [
        (D_P4, 8.0, "w:gospodt", {"release_syl": "odt", "amp": 0.148}),
        (D_P3, 4.0, [(0.0, "oo"), (2.0, "oh")], {"release_syl": "oom", "amp": 0.144, "connect": False}),
        (G_P3, 6.0, "w:adoramus", {"ensemble": "blend", "blend_ratio": 0.68, "release_syl": "oos", "amp": 0.150, "connect": False}),
        (D_P4, 5.8, [(0.0, "oo"), (3.4, "mm")], {"ensemble": "choir", "amp": 0.146, "release": 1.3, "connect": False}),
    ])
    goto(104.02)
    sing_voice(A_P3, dur=3.8, voice="basso_profondo", ensemble="solo", vibrato=0.06, word="dominum", amp=0.118, attack=0.6, release=0.9, connect=False)
    goto(110.20)
    st_voice(D_P4, dur=11.4, voice="basso_profondo", ensemble="blend", blend_ratio=0.55, vowel=[(0.0, "mm"), (3.2, "oo"), (7.8, "mm")], amp=0.118, attack=1.6, release=1.6, connect=False)
    goto(148.02)
    sing_voice(G_P3, dur=4.4, voice="bass_1", ensemble="solo", vibrato=0.06, vowel="ooh", amp=0.116, attack=0.7, release=1.0, connect=False)
    sing_seq("bass_1", 176.02, [
        (A_P2, 4.0, "w:adoramus", {"vibrato": 0.06, "amp": 0.128}),
        (D_P4, 7.4, "o", {"ensemble": "choir", "target_vowel": "a", "straight_tone": True, "vibrato": False, "amp": 0.126, "release": 0.42, "connect": False}),
    ])

    # S4: Valley 2 Slide 2 canon (b.195.40) -> tutti -> Slide 3
    goto(195.40)
    with dynamics([(0.0, 0.24), (1.8, 0.52), (4.6, 0.94), (8.25, 0.92)], curve="cosine"):
        st_voice(D_P4, dur=8.25, voice="basso_profondo", ensemble="blend", blend_ratio=0.45, vowel=[(0.0, "mm"), (1.4, "oo"), (3.0, "oh"), (4.8, "ah")], amp=0.152, attack=1.0, legato=0.98, connect=False)
    goto(204.0)
    st_voice(FS_P2, dur=7.65, voice="basso_profondo", ensemble="blend", blend_ratio=0.82, word="gloria", amp=0.118, legato=0.96, advance=False, connect=False)
    sleep(0.03)
    st_voice(FS_P3, dur=7.97, voice="bass_1", ensemble="choir", word="gloria", amp=0.112, legato=0.96, advance=True, connect=False)
    goto(212.0)
    st_voice(D_P4, dur=7.65, voice="basso_profondo", ensemble="blend", blend_ratio=0.90, word="kyria", amp=0.114, attack=0.30, legato=0.96, advance=False, connect=False)
    sleep(0.03)
    st_voice(FS_P4, dur=7.62, voice="bass_1", ensemble="choir", word="kyria", release_syl=False, amp=0.110, attack=0.30, legato=0.96, advance=True, connect=False)
    goto(220.0)
    st_voice(EB_P2, dur=7.65, voice="basso_profondo", ensemble="blend", blend_ratio=0.75, word="crucifixus", release_syl="oos", amp=0.118, legato=0.96, advance=False, connect=False)
    sleep(0.03)
    st_voice(EB_P4, dur=7.62, voice="bass_1", ensemble="choir", word="crucifixus", release_syl="oos", amp=0.112, legato=0.96, advance=True, connect=False)
    goto(228.03)
    st_voice(glide_curve(EB_P4, D_P4, hold_beats=1.97, glide_beats=4.4, total_beats=10.57), dur=10.57, voice="basso_profondo", ensemble="blend", blend_ratio=0.72, vowel=[(0.0, "ah"), (4.2, "oh"), (7.8, "oo")], amp=0.174, legato=0.98, connect=False)
    st_voice(D_P4, dur=4.10, voice="basso_profondo", ensemble="blend", blend_ratio=0.60, vowel=[(0.0, "oo"), (2.4, "mm")], amp=0.142, legato=0.96, release=1.2, tie=True)

    # S5: Full tutti hymn (b.244.02) -> Slide 4 coda
    sing_seq("basso_profondo", 244.02, [
        (D_P4, 6.0, "w:dominum", {"release_syl": "oom", "amp": 0.160, "connect": False}),
        (D_P3, 5.8, [(0.0, "oo"), (2.8, "oh")], {"ensemble": "blend", "release_syl": "oom", "amp": 0.156, "connect": False}),
        (G_P3, 8.0, "w:sanctus", {"release_syl": "oos", "amp": 0.162, "connect": False}),
        (BB_P4, 6.0, "w:stoboyu", {"release_syl": "oos", "amp": 0.158, "connect": False}),
        (A_P2, 5.8, "w:adoramus", {"ensemble": "blend", "release_syl": "oos", "amp": 0.160, "connect": False}),
    ], default_ensemble="choir")
    goto(276.02)
    st_voice(D_P4, dur=10.5, voice="basso_profondo", ensemble="blend", blend_ratio=0.80, vowel=[(0.0, "oo"), (4.5, "oh"), (8.5, "ah")], amp=0.156, attack=1.1, connect=False)
    with dynamics([(0.0, 1.00), (1.8, 0.88), (4.2, 0.52), (6.8, 0.18), (9.2, 0.005)], curve="cosine"):
        st_voice(D_P4, dur=9.2, voice="basso_profondo", ensemble="choir", vowel=[(0.0, "ah"), (2.8, "oo"), (5.6, "mm")], amp=0.152, release=0.65, tie=True)
    goto(TOTAL_BEATS)


@choir_gallery_fx(high_voice=False)
def choir_tenor_thread():
    # S1: Solitary Tenor 1 Cantor (b.12.38–27.36) using close/hall Slavonic slices
    t1_root = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "soloists", "tenor 1")
    rel_odt = (
        [{"file": os.path.join(t1_root, "releases/1/odt/f/A/1/mc_s_tenor_1_rel_odt_07_r1_a.wav"), "root": 62.70}],
        [{"file": os.path.join(t1_root, "releases/1/odt/f/B/1/mc_s_tenor_1_rel_odt_07_r1_b.wav"), "root": 62.70}],
        0.16,
    )
    rel_ikh = (
        [{"file": os.path.join(t1_root, "releases/1/ikh/f/A/1/mc_s_tenor_1_rel_ikh_f_04_r1_a.wav"), "root": 57.05}],
        [{"file": os.path.join(t1_root, "releases/1/ikh/f/B/1/mc_s_tenor_1_rel_ikh_f_04_r1_b.wav"), "root": 57.05}],
        0.15,
    )
    for at_b, dur_b, note_s, w_dir, suf, r_m, ra, rb, st_s, fin_s, lp_b, dyn_p, atk_b, rel_b, rp in (
        (12.38, 1.02, D_P8, "djevo", "djevo_07", 62.752, 0.17772, 0.06834, "0.00s", "1.26s", None, [(0.0, 0.88), (0.55, 0.98), (1.02, 0.96)], 0.03, 0.14, None),
        (13.40, 1.72, [(0.0, 64.96), (0.09, BB_P12)], "rodilla", "rodilla_07", 64.710, 0.22596, 0.19040, "2.46s", None, (3.27, 7.14), [(0.0, 0.95), (0.85, 1.12), (1.72, 1.04)], 0.09, 0.16, None),
        (15.12, 1.90, [(0.0, 64.82), (0.085, D_P9)], "rodilla", "rodilla_07", 64.710, 0.23622, 0.20141, "3.38s", None, (3.44, 7.14), [(0.0, 1.03), (1.10, 0.99), (1.90, 0.94)], 0.11, 0.16, None),
        (17.02, 2.24, D_P8, "djevo", "djevo_07", 62.725, 0.19611, 0.09902, "1.24s", None, (2.64, 7.21), [(0.0, 0.96), (1.05, 1.03), (2.24, 0.74)], 0.09, 0.24, rel_odt),
        (20.06, 1.96, D_P6, "rodilla", "rodilla_03", 56.592, 0.23163, 0.08440, "2.44s", None, (3.09, 7.38), [(0.0, 0.86), (0.95, 0.98), (1.96, 0.94)], 0.08, 0.16, None),
        (22.02, 1.96, [(0.0, 60.00), (0.08, BB_P9)], "djevo", "djevo_06", 60.720, 0.17719, 0.07195, "1.24s", None, (1.80, 7.25), [(0.0, 0.95), (0.95, 1.06), (1.96, 0.99)], 0.09, 0.16, None),
        (23.98, 1.46, [(0.0, 59.78), (0.085, 59.059)], "djevo", "djevo_05", 58.200, 0.13270, 0.04756, "2.32s", None, (2.40, 7.14), [(0.0, 0.98), (0.80, 0.93), (1.46, 0.88)], 0.11, 0.16, None),
        (25.44, 1.92, D_P6, "raduisya", "raduisya_04", 56.797, 0.17513, 0.04426, "1.65s", None, None, [(0.0, 0.90), (0.85, 0.96), (1.55, 0.84), (1.92, 0.72)], 0.07, 0.24, rel_ikh),
    ):
        goto(at_b)
        stem = f"mc_s_tenor_1_poly_S_{suf}"
        reg_a = {"file": os.path.join(t1_root, "poly slow", "slavonic", w_dir, "A", f"{stem}_a.wav"), "root": r_m}
        reg_b = {"file": os.path.join(t1_root, "poly slow", "slavonic", w_dir, "B", f"{stem}_b.wav"), "root": r_m}
        use_loop = lp_b is not None
        if use_loop:
            reg_a["loop_start"], reg_b["loop_start"] = lp_b[0], lp_b[0]
            reg_a["loop_end"], reg_b["loop_end"] = lp_b[1], lp_b[1]
        ga, gb = 0.0420 / ra, 0.0114 / rb
        common: dict = dict(start=st_s, attack=atk_b, sustain=max(0.08, dur_b - atk_b), release=rel_b, loop=use_loop, normalize=False)
        if fin_s is not None:
            common["finish"] = fin_s
        if use_loop:
            common["loop_crossfade"] = 0.08
        kw_a = dict(common, amp=[(round(t, 3), round(v * ga, 5)) for t, v in dyn_p], pan=-0.18, send=0.33)
        kw_b = dict(common, amp=[(round(t, 3), round(v * gb, 5)) for t, v in dyn_p], pan=-0.04, send=0.12)
        if rp is not None:
            kw_a["release_folder"], kw_b["release_folder"] = rp[0], rp[1]
            kw_a["release_amp"], kw_b["release_amp"] = rp[2], round(rp[2] * 0.75, 4)
        if olympus_available() and os.path.isfile(reg_a["file"]):
            sample_instrument([reg_a], note_s, **kw_a)
            sample_instrument([reg_b], note_s, **kw_b)
        else:
            sing_voice(
                note_s, dur_b, voice="tenor", vowel="o" if w_dir == "djevo" else "a",
                amp=0.102, pan=-0.16, attack=atk_b, release=rel_b, send=0.33,
                ensemble="solo", vibrato=0.14, connect=(at_b not in (12.38, 20.06)), advance=False,
            )

    # Men's choir line & Valley 1 canon (b.47.60)
    sing_seq("tenor", 30.02, [
        (D_P6, 4.0, [(0.0, "oo"), (2.2, "oh")], {"amp": 0.142}),
        (60.0, 3.0, "s:kay", {"amp": 0.145}),
        (59.0, 2.5, "s:rees", {"amp": 0.144}),
        (D_P6, 4.3, [(0.0, "eh"), (2.6, "oh")], {"release_syl": "oos", "amp": 0.142, "connect": True}),
        (None, 3.78, "rest"),
        (BB_P9, 2.6, [(0.0, "mm"), (1.0, "oo"), (1.9, "oh")], {"ensemble": "blend", "blend_ratio": 0.62, "straight_tone": True, "vibrato": False, "amp": 0.116, "attack": 0.95}),
        (BB_P8, 2.8, [(0.0, "oh"), (1.2, "eh"), (2.1, "oo")], {"ensemble": "blend", "blend_ratio": 0.62, "straight_tone": True, "vibrato": False, "amp": 0.116, "connect": True}),
        (glide_curve(60.0, D_P7, hold_beats=0.6, glide_beats=1.5, total_beats=2.4), 2.4, [(0.0, "oo"), (1.2, "oh")], {"ensemble": "blend", "blend_ratio": 0.58, "straight_tone": True, "vibrato": False, "amp": 0.115, "connect": False}),
        (D_P6, 4.2, [(0.0, "oh"), (1.5, "oo"), (2.6, "mm")], {"ensemble": "blend", "blend_ratio": 0.58, "straight_tone": True, "vibrato": False, "amp": 0.112, "release": 1.3, "connect": True}),
    ], default_ensemble="choir")

    # S2 & S3
    sing_seq("tenor", 62.02, [
        (D_P8, 4.0, "w:devo", {"soloist": "tenor_1", "vibrato": True, "amp": 0.146}),
        (64.0, 2.0, [(0.0, "oh"), (0.9, "eh")], {"soloist": "tenor_1", "vibrato": True, "amp": 0.144, "connect": True}),
        (D_P8, 4.0, "w:gospodt", {"soloist": "tenor_1", "vibrato": True, "release_syl": "odt", "amp": 0.146, "connect": False}),
        (G_P6, 4.0, "w:kyria", {"ensemble": "choir", "amp": 0.148, "connect": False}),
        (G_P5, 3.5, [(0.0, "ah"), (1.6, "oh")], {"ensemble": "choir", "amp": 0.146, "connect": True}),
        (D_P6, 4.3, [(0.0, "oh"), (2.2, "oo")], {"ensemble": "choir", "release_syl": "oom", "amp": 0.144, "connect": True}),
    ])
    sing_seq("tenor", 86.52, [(G_P6, 3.5, "w:raduisya", {"vibrato": 0.08, "amp": 0.118}), (G_P7, 2.5, "ooh", {"vibrato": 0.06, "amp": 0.116})])
    goto(108.04)
    st_voice(D_P6, dur=12.2, voice="tenor", ensemble="solo", vowel=[(0.0, "oo"), (4.2, "oh"), (8.0, "ah")], amp=0.136, release=1.2, connect=False)
    sing_seq("tenor", 132.04, [(D_P8, 2.0, "w:oratsio", {"start_s": 0.78, "vibrato": 0.08, "amp": 0.118}), (D_P6, 1.8, "ooh", {"vibrato": 0.06, "amp": 0.114})])
    sing_seq("tenor", 156.04, [
        (A_P6, 3.0, "w:kyria", {"start_s": 0.58, "vibrato": 0.08, "amp": 0.120}),
        (A_P5, 2.4, "ooh", {"vibrato": 0.06, "amp": 0.116}),
        (None, 2.6, "rest"),
        (D_P8, 5.2, "a", {"vibrato": 0.08, "target_vowel": "ooh", "amp": 0.120}),
        (None, 6.8, "rest"),
        (A_P6, 4.0, "w:sanctus", {"vibrato": 0.06, "amp": 0.126}),
        (D_P8, 7.4, "o", {"ensemble": "choir", "target_vowel": "a", "straight_tone": True, "vibrato": False, "amp": 0.124, "release": 0.42, "connect": False}),
    ])

    # S4: Valley 2 Slide 2 canon (b.194.15) -> tutti -> Slide 3
    goto(194.15)
    with dynamics([(0.0, 0.22), (2.0, 0.48), (5.8, 0.94), (9.50, 0.92)], curve="cosine"):
        st_voice(glide_curve(65.000, D_P9, hold_beats=1.35, glide_beats=4.5, total_beats=9.50), dur=9.50, voice="tenor", ensemble="blend", soloist="tenor_1", blend_ratio=0.45, vowel=[(0.0, "oo"), (2.4, "oh"), (5.6, "ah")], amp=0.146, attack=0.95, legato=0.98, connect=False)
    goto(204.02)
    st_voice(FS_P6, dur=7.63, voice="tenor", ensemble="blend", blend_ratio=0.85, word="gloria", amp=0.115, legato=0.96, connect=False)
    goto(212.02)
    st_voice(FS_P6, dur=7.98, voice="tenor", ensemble="blend", blend_ratio=0.90, word="kyria", amp=0.112, attack=0.30, legato=0.96, connect=False)
    goto(220.02)
    st_voice(EB_P7, dur=7.65, voice="tenor", ensemble="blend", blend_ratio=0.85, word="crucifixus", release_syl="oos", amp=0.116, legato=0.96, connect=False)
    goto(228.06)
    st_voice(glide_curve(EB_P7, D_P7, hold_beats=4.94, glide_beats=5.5, total_beats=11.74), dur=11.74, voice="tenor", ensemble="blend", blend_ratio=0.72, vowel=[(0.0, "ah"), (5.6, "eh"), (9.0, "oh")], amp=0.172, legato=0.98, connect=False)
    st_voice(D_P6, dur=4.00, voice="tenor", ensemble="blend", blend_ratio=0.58, vowel=[(0.0, "oh"), (1.8, "oo"), (3.1, "mm")], amp=0.142, legato=0.96, release=0.9, connect=True)

    # S5: Pure-tuned tenor hymn line (b.244.04) -> Slide 4 coda
    sing_seq("tenor", 244.04, [
        (D_P6, 4.0, "w:kyria", {"ensemble": "blend", "blend_ratio": 0.70, "amp": 0.160, "connect": False}),
        (D_P8, 4.0, [(0.0, "ah"), (2.2, "eh")], {"amp": 0.160, "connect": True}),
        (D_P9, 2.0, "s:kay", {"amp": 0.158}),
        (D_P8, 1.8, "s:rees", {"release_syl": "ees", "amp": 0.156}),
        (G_P6, 4.0, "w:devo", {"amp": 0.160, "connect": False}),
        (G_P8, 3.8, [(0.0, "oh"), (2.0, "ah")], {"amp": 0.160, "connect": True}),
        (BB_P10, 6.0, "w:salvatoris", {"release_syl": "ees", "amp": 0.158, "connect": False}),
        (A_P6, 5.8, "w:raduisya", {"ensemble": "blend", "soloist": "tenor_1", "blend_ratio": 0.72, "amp": 0.160, "connect": False}),
    ], default_ensemble="choir")
    goto(276.04)
    st_voice(glide_curve(60.0, D_P7, hold_beats=3.5, glide_beats=5.0, total_beats=10.5), dur=10.5, voice="tenor", ensemble="blend", blend_ratio=0.75, vowel=[(0.0, "oo"), (4.5, "oh"), (8.5, "ah")], amp=0.156, connect=False)
    with dynamics([(0.0, 1.00), (2.0, 0.90), (4.8, 0.58), (7.6, 0.22), (10.4, 0.005)], curve="cosine"):
        st_voice(D_P6, dur=3.4, voice="tenor", ensemble="choir", vowel="ah", amp=0.150, connect=True)
        st_voice(D_P6, dur=3.5, voice="tenor", ensemble="choir", vowel="oo", amp=0.148, tie=True)
        st_voice(D_P6, dur=3.5, voice="tenor", ensemble="choir", vowel="mm", amp=0.144, release=0.65, tie=True)
    goto(TOTAL_BEATS)


@choir_gallery_fx(high_voice=True)
def choir_alto_thread():
    # S1: Valley 1 canon (b.45.20) & Slide 0 (b.53.04)
    goto(45.20)
    with dynamics([(0.0, 0.44), (3.0, 0.88), (7.6, 0.95), (12.0, 0.80), (14.5, 0.35)], curve="cosine"):
        st_voice(BB_P10, dur=7.6, voice="alto", ensemble="blend", blend_ratio=0.62, vowel=[(0.0, "mm"), (1.8, "oo"), (4.0, "eh"), (5.8, "oh")], amp=0.120, attack=1.05, release=0.9, connect=False)
        goto(53.04)
        st_voice(glide_curve(65.0, D_P10, hold_beats=1.2, glide_beats=2.6, total_beats=4.8), dur=4.8, voice="alto", ensemble="blend", blend_ratio=0.60, vowel=[(0.0, "oh"), (2.2, "ah"), (3.8, "oo")], amp=0.120, connect=False)
        st_voice(D_P8, dur=2.1, voice="alto", ensemble="blend", blend_ratio=0.60, vowel=[(0.0, "oo"), (0.9, "mm")], amp=0.114, release=1.3, connect=True)

    # S2 & S3
    sing_seq("alto", 64.04, [
        (D_P10, 5.0, "w:semperchristum", {"release_syl": "oom", "amp": 0.144}),
        (65.0, 3.0, [(0.0, "oh"), (1.5, "eh")], {"amp": 0.140, "connect": False}),
        (D_P9, 4.0, "w:benedicte", {"release_syl": "ees", "amp": 0.142, "connect": True}),
        (G_P7, 4.0, "w:devo", {"ensemble": "choir", "amp": 0.146, "connect": False}),
        (D_P8, 3.8, [(0.0, "oh"), (1.9, "oo")], {"ensemble": "choir", "release_syl": "oos", "amp": 0.142, "connect": True}),
    ])
    goto(96.54)
    sing_voice(BB_P12, dur=4.9, voice="alto", ensemble="solo", vibrato=0.08, vowel="ooh", target_vowel="a", amp=0.116, release=1.0, connect=False)
    goto(108.06)
    st_voice(glide_curve(65.0, D_P10, hold_beats=3.5, glide_beats=4.5, total_beats=12.4), dur=12.4, voice="alto", ensemble="blend", blend_ratio=0.38, vowel="ooh", target_vowel="a", amp=0.140, release=1.2, connect=False)
    goto(132.06)
    sing_voice(D_P10, dur=3.7, voice="alto", ensemble="solo", vibrato=0.08, vowel="e", target_vowel="ooh", amp=0.116, release=0.9, connect=False)
    sing_seq("alto", 148.06, [
        (G_P8, 4.4, "w:mariye", {"vibrato": 0.08, "amp": 0.120}),
        (None, 11.6, "rest"),
        (D_P10, 5.2, "ooh", {"vibrato": 0.08, "target_vowel": "a", "amp": 0.120}),
        (None, 6.8, "rest"),
        (A_P7, 4.0, "w:kyria", {"vibrato": 0.06, "amp": 0.126}),
        (67.0, 7.4, "o", {"ensemble": "choir", "target_vowel": "a", "straight_tone": True, "vibrato": False, "amp": 0.126, "release": 0.42, "connect": False}),
    ])

    # S4: Valley 2 Slide 2 canon (b.192.90) -> tutti -> Slide 3
    goto(192.90)
    with dynamics([(0.0, 0.20), (2.4, 0.44), (5.0, 0.76), (7.1, 0.94), (10.75, 0.92)], curve="cosine"):
        st_voice(glide_curve(67.000, D_P11, hold_beats=2.10, glide_beats=5.0, total_beats=10.75), dur=10.75, voice="alto", ensemble="blend", blend_ratio=0.45, vowel=[(0.0, "oo"), (3.4, "oh"), (6.8, "ah")], amp=0.154, attack=1.0, legato=0.98, connect=False)
    goto(204.04)
    st_voice(FS_P10, dur=7.61, voice="alto", ensemble="blend", blend_ratio=0.85, word="gloria", amp=0.116, legato=0.96, connect=False)
    goto(212.04)
    st_voice(D_P12, dur=7.96, voice="alto", ensemble="blend", blend_ratio=0.90, word="kyria", amp=0.114, attack=0.30, legato=0.96, connect=False)
    goto(220.04)
    st_voice(EB_P10, dur=7.65, voice="alto", ensemble="blend", blend_ratio=0.85, word="crucifixus", release_syl="oos", amp=0.118, legato=0.96, connect=False)
    goto(228.09)
    st_voice(glide_curve(EB_P10, D_P10, hold_beats=3.11, glide_beats=5.2, total_beats=11.31), dur=11.31, voice="alto", ensemble="blend", blend_ratio=0.72, vowel=[(0.0, "ah"), (5.0, "oh"), (8.6, "oo")], amp=0.174, legato=0.98, connect=False)
    st_voice(D_P9, dur=2.20, voice="alto", ensemble="blend", blend_ratio=0.58, vowel=[(0.0, "oh"), (1.2, "oo")], amp=0.148, legato=0.98, connect=True)
    st_voice(D_P8, dur=2.25, voice="alto", ensemble="blend", blend_ratio=0.55, vowel=[(0.0, "oo"), (1.3, "mm")], amp=0.136, legato=0.96, release=0.9, connect=True)

    # S5: Full tutti hymn (b.244.06) -> Slide 4 coda
    sing_seq("alto", 244.06, [
        (D_P10, 6.0, "w:salvatoris", {"release_syl": "ees", "amp": 0.160, "connect": False}),
        (D_P9, 3.0, "s:sah", {"amp": 0.158, "connect": False}),
        (D_P8, 2.8, [(0.0, "oh"), (1.4, "oo")], {"release_syl": "en", "amp": 0.156, "connect": True}),
        (G_P8, 8.0, "w:raduisya", {"ensemble": "blend", "soloist": "alto_2", "blend_ratio": 0.72, "amp": 0.162, "connect": False}),
        (BB_P12, 4.0, "w:exora", {"amp": 0.158, "connect": False}),
        (BB_P10, 2.0, "oh", {"amp": 0.156, "connect": True}),
        (BB_P10, 2.34, [(0.0, "oh"), (1.2, "eh")], {"ensemble": "blend", "blend_ratio": 0.70, "amp": 0.162, "tie": True}),
        (A_P5, 3.46, [(0.0, "eh"), (1.6, "ah")], {"ensemble": "blend", "blend_ratio": 0.70, "amp": 0.160, "connect": True}),
    ], default_ensemble="choir")
    goto(276.06)
    st_voice(glide_curve(65.0, D_P10, hold_beats=3.5, glide_beats=5.5, total_beats=10.5), dur=10.5, voice="alto", ensemble="blend", blend_ratio=0.75, vowel=[(0.0, "oo"), (4.5, "oh"), (8.5, "ah")], amp=0.156, connect=False)
    with dynamics([(0.0, 1.00), (2.5, 0.94), (6.0, 0.68), (9.2, 0.38), (11.4, 0.14), (13.0, 0.005)], curve="cosine"):
        st_voice(D_P10, dur=6.2, voice="alto", ensemble="blend", blend_ratio=0.68, vowel=[(0.0, "ah"), (3.4, "oo")], amp=0.150, tie=True)
        st_voice(D_P10, dur=6.6, voice="alto", ensemble="solo", vowel=[(0.0, "oo"), (3.2, "mm")], amp=0.148, release=0.60, tie=True)
    goto(TOTAL_BEATS)


@choir_gallery_fx(high_voice=True)
def choir_soprano_2_thread():
    # S1: Valley 1 canon (b.46.40)
    goto(46.40)
    with dynamics([(0.0, 0.45), (2.8, 0.90), (7.0, 0.95), (11.0, 0.78), (13.3, 0.35)], curve="cosine"):
        sing_seq("soprano_2", 46.40, [
            (BB_P12, 3.3, [(0.0, "mm"), (1.2, "oo"), (2.3, "ih")], {"ensemble": "blend", "blend_ratio": 0.60, "amp": 0.120, "attack": 0.95}),
            (BB_P15, 3.2, [(0.0, "ih"), (1.3, "ee"), (2.4, "oo")], {"ensemble": "blend", "blend_ratio": 0.60, "amp": 0.120, "connect": True}),
            (glide_curve(BB_P15, D_P13, hold_beats=0.6, glide_beats=1.8, total_beats=2.8), 2.8, [(0.0, "oo"), (1.5, "ih")], {"ensemble": "blend", "blend_ratio": 0.58, "amp": 0.119, "connect": True}),
            (glide_curve(D_P13, D_P12, hold_beats=0.4, glide_beats=1.5, total_beats=4.0), 4.0, [(0.0, "ih"), (1.6, "oo"), (2.5, "mm")], {"ensemble": "blend", "blend_ratio": 0.58, "amp": 0.114, "release": 1.3, "connect": True}),
        ], default_ensemble="choir", straight_tone=True)

    # S2 & S3
    sing_seq("soprano_2", 66.02, [
        (D_P12, 5.0, "w:bogoroditse", {"soloist": "soprano_2", "amp": 0.148}),
        (D_P14, 3.0, [(0.0, "eh"), (1.4, "ah")], {"soloist": "soprano_2", "amp": 0.144, "connect": True}),
        (D_P12, 4.0, "w:nashikh", {"soloist": "soprano_2", "release_syl": "ihk", "amp": 0.146, "connect": False}),
        (G_P9, 5.8, "w:raduisya", {"ensemble": "choir", "amp": 0.148, "connect": False}),
    ])
    goto(96.52)
    sing_voice(BB_P15, dur=4.9, voice="soprano_2", ensemble="solo", vibrato=0.08, word="devo", amp=0.118, release=1.0, connect=False)
    goto(112.08)
    st_voice(D_P12, dur=8.3, voice="soprano_2", ensemble="blend", blend_ratio=0.38, vowel=[(0.0, "oo"), (2.2, "oh"), (4.5, "ah")], amp=0.134, release=1.2, connect=False)
    sing_seq("soprano_2", 136.02, [(G_P9, 2.0, "w:devo", {"vibrato": 0.08, "amp": 0.118}), (G_P10, 1.8, "ooh", {"vibrato": 0.06, "amp": 0.116})])
    sing_seq("soprano_2", 156.02, [
        (A_P8, 3.0, "ooh", {"vibrato": 0.08, "amp": 0.118}),
        (A_P10, 2.4, "a", {"vibrato": 0.06, "amp": 0.116}),
        (None, 14.6, "rest"),
        (A_P9, 4.0, "ooh", {"vibrato": 0.06, "amp": 0.126}),
        (70.0, 7.4, "o", {"ensemble": "choir", "target_vowel": "a", "straight_tone": True, "vibrato": False, "amp": 0.126, "release": 0.42, "connect": False}),
    ])

    # S4: Valley 2 Slide 2 canon (b.191.65) -> tutti (gloria, kyria, crucifixus)
    goto(191.65)
    s2_sop2_curve = [(0.0, 71.000), (1.75, 70.000)] + [
        (round(1.75 + t_pt, 4), m_pt)
        for t_pt, m_pt in glide_curve(70.000, D_P13, hold_beats=1.60, glide_beats=5.0, total_beats=10.25)[1:]
    ]
    with dynamics([(0.0, 0.19), (2.8, 0.40), (5.8, 0.74), (8.35, 0.94), (12.00, 0.92)], curve="cosine"):
        st_voice(s2_sop2_curve, dur=12.00, voice="soprano_2", ensemble="blend", blend_ratio=0.45, vowel=[(0.0, "mm"), (1.8, "oo"), (4.8, "oh"), (8.1, "ah")], amp=0.152, attack=1.05, legato=0.98, connect=False)
    goto(204.06)
    trill_dir = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "trills", "half-tone", "ah", "A")
    with fx("level", amp=0.88):
        st_voice(FS_P12, dur=3.94, voice="soprano_2", ensemble="blend", blend_ratio=0.82, word="gloria", amp=0.114, legato=0.96, connect=False)
        st_voice(FS_P14, dur=3.95, voice="soprano_2", ensemble="blend", blend_ratio=0.82, vowel=[(0.0, "ah"), (1.8, "ee")], amp=0.116, legato=0.96, connect=True)
        goto(212.06)
        st_voice(D_P16, dur=3.94, voice="soprano_2", ensemble="choir", word="kyria", release_syl=False, amp=0.110, attack=0.30, legato=0.96, connect=False)
        play_vocal_trill(os.path.join(trill_dir, "vc_trill_ht_ah_10_A.wav"), root=73.28, note=FS_P12, interval_st=1.0, vowel="a", amp=0.22, pan=+0.56, attack=0.55, sustain=2.7, release=0.65, loop=False, normalize=False, send=0.50)
        st_voice(FS_P12, dur=3.60, voice="soprano_2", ensemble="blend", blend_ratio=0.76, vowel=[(0.0, "ah"), (1.6, "ee")], amp=0.092, legato=0.96, connect=True)
    goto(220.06)
    st_voice(EB_P12, dur=7.59, voice="soprano_2", ensemble="blend", blend_ratio=0.85, word="crucifixus", release_syl="oos", amp=0.118, legato=0.96, connect=False)
    goto(228.12)
    st_voice(glide_curve(EB_P12, D_P12, hold_beats=4.18, glide_beats=5.4, total_beats=11.88), dur=11.88, voice="soprano_2", ensemble="blend", blend_ratio=0.70, vowel=[(0.0, "ah"), (5.6, "eh"), (9.2, "oh")], amp=0.168, legato=0.98, connect=False)
    st_voice(D_P10, dur=3.80, voice="soprano_2", ensemble="blend", blend_ratio=0.58, vowel=[(0.0, "oh"), (1.8, "oo"), (3.0, "mm")], amp=0.140, legato=0.96, release=0.9, connect=True)

    # S5: Full tutti hymn (b.244.08) -> Slide 4 coda
    sing_seq("soprano_2", 244.08, [
        (D_P12, 6.0, "w:stoboyu", {"ensemble": "blend", "blend_ratio": 0.65, "amp": 0.160, "connect": False}),
        (D_P14, 3.0, [(0.0, "oo"), (1.4, "ah")], {"amp": 0.158, "connect": True}),
        (D_P12, 2.8, [(0.0, "oh"), (1.4, "oo")], {"release_syl": "oos", "amp": 0.156, "connect": True}),
        (G_P9, 2.0, "s:ah", {"amp": 0.164, "connect": False}),
        (G_P10, 2.0, "s:men", {"amp": 0.162}),
        (G_P12, 2.0, "s:eh", {"amp": 0.164}),
        (G_P9, 2.0, "s:ees", {"release_syl": "ees", "amp": 0.162}),
        (BB_P15, 6.0, "w:bogoroditse", {"ensemble": "blend", "soloist": "soprano_2", "blend_ratio": 0.68, "amp": 0.160, "connect": False}),
        (A_P10, 5.8, "w:nashikh", {"ensemble": "blend", "soloist": "soprano_2", "blend_ratio": 0.68, "release_syl": "ihk", "amp": 0.160, "connect": False}),
    ], default_ensemble="choir")
    goto(276.08)
    st_voice(glide_curve(67.0, D_P11, hold_beats=3.5, glide_beats=5.0, total_beats=10.5), dur=10.5, voice="soprano_2", ensemble="blend", blend_ratio=0.75, vowel=[(0.0, "oo"), (4.5, "oh"), (8.5, "ah")], amp=0.156, connect=False)
    with dynamics([(0.0, 1.00), (2.2, 0.92), (5.2, 0.62), (8.4, 0.25), (11.2, 0.005)], curve="cosine"):
        st_voice(D_P12, dur=11.2, voice="soprano_2", ensemble="choir", vowel=[(0.0, "ah"), (3.5, "oo"), (7.2, "mm")], amp=0.150, release=0.65, connect=True)
    goto(TOTAL_BEATS)


@choir_gallery_fx(high_voice=True)
def choir_soprano_1_thread():
    # S1: Valley 1 canon (b.44.0) & Slide 0 (b.53.0)
    goto(44.0)
    with fx("hpf", cutoff="750hz", slope=12), fx("lpf", cutoff="4200hz", slope=12):
        play_vocal_whisper(
            os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "whisper", "loop", "a", "vc_poly_s_whisper_exora_a.wav"),
            amp=0.044, attack=1.6, sustain=4.8, release=2.2, pan=+0.32, send=0.64, normalize=True,
        )
    with dynamics([(0.0, 0.42), (3.2, 0.88), (8.4, 0.96), (13.0, 0.82), (15.6, 0.35)], curve="cosine"):
        st_voice(BB_P12, dur=4.0, voice="soprano_1", ensemble="blend", blend_ratio=0.58, vowel=[(0.0, "mm"), (1.4, "oo"), (2.8, "ih")], amp=0.120, attack=1.1, connect=False)
        st_voice(BB_P16, dur=4.8, voice="soprano_1", ensemble="blend", blend_ratio=0.58, vowel=[(0.0, "ih"), (1.8, "ee"), (3.5, "oh")], amp=0.121, release=0.9, connect=True)
        goto(53.0)
        st_voice(glide_curve(72.0, D_P14, hold_beats=0.8, glide_beats=2.4, total_beats=4.2), dur=4.2, voice="soprano_1", ensemble="blend", blend_ratio=0.58, vowel=[(0.0, "oh"), (1.6, "ih"), (3.1, "oo")], amp=0.122, connect=False)
        st_voice(D_P12, dur=2.6, voice="soprano_1", ensemble="blend", blend_ratio=0.58, vowel=[(0.0, "oo"), (1.1, "mm")], amp=0.114, release=1.3, connect=True)

    # S2 & S3 (q_icon ascending soloist slide A4 -> D5 at b.68.0)
    goto(68.0)
    q_icon = glide_curve(D_P12, D_P16, hold_beats=1.15, glide_beats=1.55, total_beats=4.0)
    sing_seq("soprano_1", 68.0, [
        (q_icon, 4.0, "a", {"vibrato": [(0.0, 0.06), (2.6, 0.08), (4.0, 0.18)], "amp": 0.148}),
        (D_P14, 3.0, [(0.0, "eh"), (1.5, "ee")], {"soloist": "soprano_1", "vibrato": True, "amp": 0.144, "connect": True}),
        (D_P12, 4.0, "w:kyria", {"soloist": "soprano_1", "vibrato": True, "amp": 0.146, "connect": False}),
        (G_P12, 4.8, "w:gloria", {"ensemble": "choir", "amp": 0.148, "connect": False}),
    ])
    goto(91.50)
    sing_voice(G_P12, dur=4.3, voice="soprano_1", ensemble="solo", vibrato=0.08, word="kyria", amp=0.118, release=1.0, connect=False)
    goto(108.02)
    st_voice(glide_curve(72.0, D_P14, hold_beats=3.5, glide_beats=4.5, total_beats=9.5), dur=9.5, voice="soprano_1", ensemble="blend", blend_ratio=0.38, vowel=[(0.0, "oo"), (4.0, "oh"), (7.8, "ah")], amp=0.140, connect=False)
    sing_voice(D_P16, dur=3.0, voice="soprano_1", ensemble="blend", blend_ratio=0.35, vowel=[(0.0, "ah"), (1.6, "oh")], amp=0.136, vibrato=[(0.0, 0.0), (1.4, 0.0), (3.0, 0.10)], release=1.1, connect=True)
    goto(136.0)
    sing_voice(G_P12, dur=3.8, voice="soprano_1", ensemble="solo", vibrato=0.08, vowel="ooh", target_vowel="a", amp=0.118, release=1.0, connect=False)
    sing_seq("soprano_1", 164.0, [
        (D_P16, 5.4, "w:gloria", {"vibrato": 0.08, "amp": 0.124}),
        (None, 6.6, "rest"),
        (A_P12, 4.0, "w:sanctus", {"vibrato": 0.06, "amp": 0.130}),
        (72.0, 7.5, [(0.0, "oh"), (2.8, "ah"), (5.6, "eh")], {"ensemble": "blend", "blend_ratio": 0.84, "straight_tone": True, "vibrato": False, "amp": 0.128, "release": 0.42, "connect": False}),
    ])

    # S4: Valley 2 Slide 2 canon (b.190.40) -> tutti (crucifixus at b.220.08) -> Slide 3 keystone
    goto(190.40)
    with dynamics([(0.0, 0.18), (3.4, 0.36), (6.8, 0.70), (9.6, 0.94), (13.25, 0.92)], curve="cosine"):
        st_voice(glide_curve(72.000, D_P14, hold_beats=4.60, glide_beats=5.0, total_beats=13.25), dur=13.25, voice="soprano_1", ensemble="blend", blend_ratio=0.45, vowel=[(0.0, "mm"), (2.2, "oo"), (5.8, "oh"), (9.2, "ah")], amp=0.156, attack=1.1, legato=0.98, connect=False)
    goto(204.08)
    trill_dir = os.path.join(SAMPLES_ROOT, "Olympus Symphonic Choir - Samples", "Samples", "trills", "half-tone", "ah", "A")
    st_voice(FS_P14, dur=3.92, voice="soprano_1", ensemble="blend", blend_ratio=0.82, word="gloria", amp=0.114, legato=0.96, connect=False)
    play_vocal_trill(os.path.join(trill_dir, "vc_trill_ht_ah_11_A.wav"), root=75.72, note=FS_P14, interval_st=1.0, vowel="a", amp=0.20, pan=-0.54, attack=0.55, sustain=2.6, release=0.65, loop=False, normalize=False, send=0.50)
    st_voice(FS_P16, dur=3.65, voice="soprano_1", ensemble="blend", blend_ratio=0.80, vowel=[(0.0, "ah"), (1.6, "ee")], amp=0.102, legato=0.96, connect=True)
    goto(212.08)
    st_voice(FS_P16, dur=3.92, voice="soprano_1", ensemble="blend", blend_ratio=0.90, word="kyria", amp=0.112, attack=0.30, legato=0.96, connect=False)
    play_vocal_trill(os.path.join(trill_dir, "vc_trill_ht_ah_12_A.wav"), root=76.96, note=FS_P16, interval_st=1.0, vowel="a", amp=0.24, pan=-0.54, attack=0.50, sustain=2.7, release=0.65, loop=False, normalize=False, send=0.52)
    st_voice(FS_P16, dur=3.65, voice="soprano_1", ensemble="blend", blend_ratio=0.82, vowel=[(0.0, "ah"), (1.5, "ee")], amp=0.094, legato=0.96, tie=True)
    goto(220.08)
    st_voice(EB_P15, dur=7.92, voice="soprano_1", ensemble="blend", blend_ratio=0.85, word="crucifixus", release_syl=False, amp=0.118, legato=0.98, connect=False)
    goto(228.0)
    st_voice(D_P16, dur=11.0, voice="soprano_1", ensemble="blend", blend_ratio=0.72, vowel=[(0.0, "ah"), (5.2, "oh"), (8.8, "oo")], amp=0.174, legato=0.98, tie=True)
    st_voice(D_P14, dur=2.50, voice="soprano_1", ensemble="blend", blend_ratio=0.60, vowel=[(0.0, "oh"), (1.4, "oo")], amp=0.150, legato=0.98, connect=True)
    st_voice(D_P12, dur=2.90, voice="soprano_1", ensemble="blend", blend_ratio=0.54, vowel=[(0.0, "oo"), (1.8, "mm")], amp=0.134, legato=0.96, release=1.1, connect=True)

    # S5: Pure-tuned upper melodic arch echoing the D5–A4–C5 peal (b.246.0) -> Slide 4 coda
    sing_seq("soprano_1", 246.0, [
        (D_P16, 4.0, "w:exora", {"amp": 0.162, "connect": False}),
        (D_P12, 3.0, [(0.0, "ah"), (1.5, "oh")], {"amp": 0.158, "connect": True}),
        (D_P14, 2.8, [(0.0, "oh"), (1.4, "oo")], {"release_syl": "oos", "amp": 0.158, "connect": True}),
        (G_P12, 2.2, [(0.0, "ah"), (1.2, "oh")], {"amp": 0.148, "connect": False}),
        (G_P9, 1.45, "s:ah", {"amp": 0.158, "connect": False}),
        (G_P10, 1.45, "s:men", {"amp": 0.156}),
        (G_P12, 1.45, "s:eh", {"amp": 0.156}),
        (G_P12, 1.45, "s:ees", {"release_syl": "ees", "amp": 0.152}),
        (BB_P16, 3.0, "s:kay", {"amp": 0.158, "connect": False}),
        (D_P16, 3.0, "s:ree", {"amp": 0.160}),
        (A_P12, 5.8, "w:kyria", {"ensemble": "blend", "soloist": "soprano_1", "blend_ratio": 0.72, "amp": 0.162, "connect": False}),
    ], default_ensemble="choir")
    goto(276.0)
    st_voice(glide_curve(72.0, D_P14, hold_beats=3.5, glide_beats=5.0, total_beats=10.5), dur=10.5, voice="soprano_1", ensemble="blend", blend_ratio=0.75, vowel=[(0.0, "oo"), (4.5, "oh"), (8.5, "ah")], amp=0.160, connect=False)
    with dynamics([(0.0, 1.00), (2.8, 0.95), (6.4, 0.72), (9.8, 0.42), (11.8, 0.16), (13.3, 0.005)], curve="cosine"):
        st_voice(D_P16, dur=6.2, voice="soprano_1", ensemble="blend", blend_ratio=0.68, vowel=[(0.0, "ah"), (3.6, "oo")], amp=0.154, connect=True)
        st_voice(D_P16, dur=6.8, voice="soprano_1", ensemble="solo", vowel=[(0.0, "oo"), (3.5, "mm")], amp=0.152, release=0.60, tie=True)
    goto(TOTAL_BEATS)


# --- 6. Movement Execution ---

TEMPO_MAP = [
    (0.0, 56.0), (28.0, 58.0), (60.0, 60.0), (92.0, 62.0), (124.0, 64.0),
    (160.0, 65.0), (188.0, 60.0), (192.0, 60.0), (220.0, 62.0), (228.0, 58.0),
    (244.0, 60.0), (264.0, 61.0), (280.0, 58.0), (300.0, 55.0), (332.0, 51.0),
]

SECTIONS = [
    ("lapis_et_cantus_obscurus", 15),
    ("iconostasis_et_organum", 16),
    ("summa_architectura_thomistica", 17),
    ("lux_terribilis", 13),
    ("unitas_civitatis_et_lux_perpetua", 14),
]

THREADS = [
    ("organ", organ_thread), ("piano_1", piano_1_thread), ("piano_2", piano_2_thread),
    ("bells", bells_thread), ("mallets", mallets_thread), ("timpani_drums", timpani_drums_thread),
    ("metals_wood", metals_wood_thread), ("ground_bowls", ground_bowls_thread),
    ("choir_bass", choir_bass_thread), ("choir_tenor", choir_tenor_thread),
    ("choir_alto", choir_alto_thread), ("choir_soprano_2", choir_soprano_2_thread),
    ("choir_soprano_1", choir_soprano_1_thread),
]

with run_track(WAV_PATH, midi=None, gain_db=2.05, length=TOTAL_BEATS, tail="fade", play_after=False):
    use_random_seed(303)
    use_time_signature(4, 4)
    use_tempo_map(TEMPO_MAP, curve="cosine")
    with fx("compressor", threshold_db=-3.3, attack=0.002, release=0.08, limit=True, true_peak=True), \
         fx("eq", low_shelf=-0.9, low_freq=155.0, mid_gain=0.9, mid_freq=2050.0, mid_q=0.78, high_shelf=LIGHT_SHELF_DB, high_freq=5200.0), \
         fx("level", amp=MASTER_ARC), \
         _mvt3_cathedral_bus(name="cathedral", send=0.40, room=0.95, damp=0.33, trim=0.90):
        for _name, _fn in THREADS:
            in_thread(_fn, name=_name)
        for _sec, _bars in SECTIONS:
            with section(_sec, bars=_bars):
                sleep(_bars * 4.0)
