"""IN ANAMNESIS — Movement I: Logos (63 bars / 252 beats, 4/4, ~03:27).
Five sections: Prologos, Antiphonia & Fugato, Ascensus ad Logon, Logos Climax & Evolitio, Epilogos."""

from __future__ import annotations

from contextlib import contextmanager
import os
import sys

_root = os.path.dirname(os.path.abspath(__file__))
while _root != os.path.dirname(_root) and not os.path.isfile(os.path.join(_root, "palette.py")):
    _root = os.path.dirname(_root)
sys.path.insert(0, _root)
from monochord.core.tempo import TempoMap
from palette import *  # noqa: E402,F401,F403

WAV_PATH, _ = movement_output_paths(__file__)
glide_curve = selective_slides(glide_curve, [(26.0, 42.0), (61.5, 63.0), (146.0, 162.0), (197.5, 202.0), (216.0, 252.0)])
TOTAL_BEATS = 252.0  # 63 bars in 4/4
_ORIG_TM = TempoMap([(0.0, 68.0), (200.0, 79.0), (220.0, 78.0), (276.0, 67.0)], curve="cosine")
TEMPO_POINTS = (
    [(float(b), _ORIG_TM.bpm_at(b)) for b in range(0, 157)]
    + [
        (156.0 + k, _ORIG_TM.bpm_at(156.0) + (_ORIG_TM.bpm_at(196.0) - _ORIG_TM.bpm_at(156.0)) * 0.5 * (1.0 - math.cos(math.pi * k / 16.0)))
        for k in range(1, 16)
    ]
    + [(float(b), _ORIG_TM.bpm_at(b + 24.0)) for b in range(172, 253)]
)

# Harmonic-series partials over F_D, F_G, F_A, F_BB
(
    D_P2, D_P3, D_P4, D_P5, D_P6, D_P7, D_P8, D_P9,
    D_P10, D_P11, D_P12, D_P14, D_P15, D_P16, D_P20, D_P24,
) = partial_midis(F_D, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 20, 24)
D_P7_LO = D_P7 - 12.0
G_P3, G_P4, G_P5, G_P6, G_P7, G_P8, G_P9, G_P10, G_P12 = partial_midis(F_G, 3, 4, 5, 6, 7, 8, 9, 10, 12)
A_P2, A_P3, A_P4, A_P5, A_P6, A_P7, A_P8, A_P9, A_P10, A_P12 = partial_midis(F_A, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)
BB_P4, BB_P5, BB_P6, BB_P8, BB_P9, BB_P10, BB_P12, BB_P15 = partial_midis(F_BB, 4, 5, 6, 8, 9, 10, 12, 15)

SUB_TRIM = 0.44
BELL_TRIM = 0.90
VOCAL_PRESENCE = 1.56
VOCAL_TUTTI = 1.22

MACRO_DYNAMICS = [
    (0.0, 0.65), (27.5, 0.85), (39.8, 0.78), (61.8, 0.96), (79.8, 0.89),
    (100.0, 0.97), (111.8, 0.76), (127.8, 0.73), (143.8, 0.92), (148.0, 0.97),
    (156.0, 0.96), (159.2, 0.76), (160.5, 0.72), (164.0, 0.79),
    (168.0, 0.88), (172.0, 0.94), (174.4, 0.95), (175.7, 1.16), (187.0, 1.15), (189.0, 1.08),
    (196.0, 1.00), (197.0, 0.85), (217.8, 0.88), (228.0, 0.75), (232.0, 0.63),
]
PIANO_DYNAMICS = [(b_m, min(v_m, 1.0)) for b_m, v_m in MACRO_DYNAMICS]

# Architectural space envelopes: expansive Prologos/Epilogos, crisp Antiphonia/Fugato,
# and luminous marble-vault bloom across the Bar 44 luftpause into the Logos Climax.
TEMPLE_ROOM_ARC = [
    (0.0, 0.84), (76.0, 0.83), (80.0, 0.71), (111.0, 0.72),
    (112.5, 0.76), (127.5, 0.76), (128.5, 0.72), (146.5, 0.76),
    (148.5, 0.84), (160.0, 0.76), (166.0, 0.82), (173.8, 0.84),
    (195.5, 0.84), (198.0, 0.82), (231.0, 0.83), (233.0, 0.84),
    (252.0, 0.84),
]
TEMPLE_DAMP_ARC = [
    (0.0, 0.32), (76.0, 0.34), (80.0, 0.58), (111.5, 0.56),
    (112.5, 0.44), (127.5, 0.44), (128.5, 0.54), (147.0, 0.48),
    (148.5, 0.32), (160.5, 0.48), (166.5, 0.36), (174.0, 0.22),
    (176.5, 0.28), (196.0, 0.34), (232.0, 0.30), (252.0, 0.34),
]
TEMPLE_AMP_ARC = [
    (0.0, 1.10), (76.0, 1.08), (80.0, 0.80), (111.0, 0.82),
    (112.5, 0.90), (127.5, 0.90), (128.5, 0.82), (147.0, 0.90),
    (148.5, 1.08), (160.2, 0.84), (166.5, 1.04), (174.3, 1.28),
    (175.9, 1.25), (176.5, 1.10), (186.5, 1.04), (195.5, 1.02),
    (197.0, 1.04), (232.0, 1.14), (246.0, 1.08), (252.0, 1.04),
]
SANCTUARY_ER_AMP_ARC = [
    (0.0, 1.15), (76.0, 1.10), (80.0, 0.58), (111.0, 0.62),
    (112.5, 0.95), (127.5, 0.95), (128.5, 0.62), (147.0, 0.78),
    (148.5, 1.06), (160.2, 0.68), (166.5, 0.98), (174.3, 1.34),
    (175.9, 1.30), (176.5, 1.08), (186.5, 0.94), (195.5, 0.94),
    (232.0, 1.18), (246.0, 0.95), (252.0, 0.90),
]


@contextmanager
def logos_piano_tone_fx():
    """Hall-perspective Blüthner voicing: silky upper sheen and warm wooden body."""
    with fx(
        "eq",
        low_shelf=-0.4, low_freq=140.0,
        mid_gain=-0.5, mid_freq=2100.0, mid_q=0.75,
        high_shelf=-1.7, high_freq=5800.0,
    ):
        yield


def ground(dur: float, amp: float, **kw) -> None:
    play_sub_fundamental(dur, amp=amp * SUB_TRIM, **kw)


def play_bourdon_pedal(
    f0_hz: float, dur: float, *, amp: float = 0.125, coupled: bool = False,
    attack: float = 1.0, release: float = 1.5, cutoff: float = 155.0,
) -> None:
    """16'/32' stopped-wood Pipe Organ Bourdon pedal division (29–55 Hz)."""
    m_ped = partial_midi(1, f0_hz)
    if m_ped < 24.0:
        org_dir = sample_folder("organ")
        if org_dir is not None:
            sample_instrument(
                org_dir, 24.0, amp=round(amp * 2.25, 4), pan=0.0, velocity="p",
                detune_cents=round((m_ped - 24.0) * 100.0, 3), attack=attack,
                sustain=max(0.2, dur - attack * 0.75), release=release,
                cutoff=min(cutoff, 140.0), send=0.08, loop=False, normalize=False,
            )
            return
        play_organ(m_ped, dur=dur, amp=amp, stop="pedal", vel="p", pan=0.0,
                   attack=attack, release=release, cutoff=min(cutoff, 140.0), send=0.08, advance=False)
        return
    play_organ(m_ped, dur=dur, amp=amp, stop="pedal", vel="p", pan=0.0,
               attack=attack, release=release, cutoff=cutoff, send=0.08, advance=False)
    if coupled:
        play_organ(m_ped, dur=dur, amp=round(amp * 0.48, 4), stop="full", vel="f", pan=0.0,
                   attack=attack, release=release, cutoff=320.0, send=0.14, advance=False)


def v_amp(a: float) -> float:
    return round(a * VOCAL_PRESENCE, 4)


def v_tutti(a: float) -> float:
    return round(a * VOCAL_TUTTI, 4)


def sing_syllables(
    voice: str, notes: tuple[tuple[float, float, str, str | None], ...], *,
    amp: float, vibrato: bool = False, release_end: float | None = None,
) -> None:
    last = len(notes) - 1
    for idx, (pitch, dur, syl, rel) in enumerate(notes):
        sing_voice(pitch, dur, voice=voice, syllable=syl, release_syl=rel, amp=amp,
                   ensemble="choir", vibrato=vibrato, legato=0.95, connect=False,
                   release=release_end if idx == last else None)


# --- 1. Sub-Fundamental (Open Low Piano Strings) ---
def sub_fundamental_thread():
    for b, dur, f0, amp, att, rel, fifth, adv in (
        # Sec 1: Prologos (Bars 1–20)
        (0.05, 41.5, F_D, 0.082, 3.5, 3.2, 0.0, False),
        (39.4, 24.0, F_D, 0.090, 1.8, 3.0, 0.014, False),
        (61.4, 20.0, F_D, 0.094, 1.6, 3.0, 0.018, False),
        # Sec 2: Antiphonia & Fugato (Bars 21–40)
        (79.5, 21.4, F_D, 0.092, 1.4, 2.6, 0.015, False),
        (99.6, 29.2, F_G, 0.095, 1.4, 2.6, 0.015, False),
        (127.6, 17.2, F_BB, 0.100, 1.4, 2.6, 0.012, False),
        (143.6, 17.0, F_A, 0.104, 1.3, 2.6, 0.020, False),
        # Sec 3: Ascensus ad Logon (Bars 41–44)
        (160.2, 14.1, F_A, 0.108, 1.6, 1.1, 0.022, False),
        # Sec 4: Logos Climax & Evolitio (Bars 45–58)
        (175.75, 21.2, F_D, 0.116, 1.0, 2.8, 0.0, False),
        (195.4, 23.8, F_D, 0.106, 1.4, 2.8, 0.018, False),
        (217.4, 15.8, F_D, 0.098, 1.5, 3.2, 0.022, False),
        # Sec 5: Epilogos (Bars 59–63)
        (231.4, 20.5, F_D, 0.074, 1.8, 4.5, 0.010, True),
    ):
        goto(b)
        ground(dur, f0=f0, amp=amp, attack=att, release=rel, fifth_amp=fifth, advance=adv)


# --- 2. Piano I (North / Left Antiphonal Blüthner, pan = -0.28) ---
def piano_1_thread():
    use_dynamics(PIANO_DYNAMICS, curve="cosine")
    with logos_piano_tone_fx():
        # Sec 1: Prologos (Bars 1–20)
        goto(4.02); play_piano_bell(f0=F_D, partial_p=4.0, amp=0.18, dur=5.0, pedal=7.5, register="low", una_corda=True, piano_id=1)
        goto(12.02); play_piano_bell(f0=F_D, partial_p=8.0, amp=0.19, dur=5.0, pedal=7.0, una_corda=True, piano_id=1)
        goto(20.02); play_piano_chord([D_P4, D_P6, D_P8], amp=0.18, dur=6.0, piano_id=1, pedal=6.5, roll=0.04, una_corda=True)
        goto(32.02); play_piano_peal(f0=F_D, cells=((16.0, 2.0), (12.0, 2.0), (14.0, 2.0), (8.0, 1.9)), amp=0.20, una_corda=True, piano_id=1, pedal=3.8)
        goto(40.02)
        for idx, (n, d) in enumerate((
            (D_P4, 1.5), (D_P6, 1.5), (D_P8, 1.5), (D_P9, 1.5), (D_P10, 1.5), (D_P12, 1.5), (D_P14, 1.5),
            (D_P12, 1.5), (D_P10, 1.5), (D_P9, 1.5), (D_P8, 1.5), (D_P6, 1.5), (D_P8, 2.0), (D_P12, 1.9),
        )):
            play_piano(n, amp=0.16 + 0.003 * (idx % 5), dur=d, piano_id=1, pedal=3.2, una_corda=True, cantabile=True); sleep(d)
        goto(62.02)
        play_piano_peal(
            f0=F_D, cells=((12.0, 3.0), (16.0, 3.0), (14.0, 2.5), (12.0, 2.5), (10.0, 2.0), (8.0, 1.75), (12.0, 1.75), (10.0, 1.5)),
            amp=0.19, una_corda=True, piano_id=1, pedal=4.5,
        )

        # Sec 2: Antiphonia & Fugato (Bars 21–40)
        goto(80.02)
        ost_d = (([D_P4, D_P8], 1.25), ([D_P6, D_P9], 1.25), ([D_P8, D_P10], 1.25), ([D_P9, D_P12], 1.25), ([D_P10, D_P14], 1.50), ([D_P8, D_P12], 1.50))
        for cycle in range(2):
            for ch, d in ost_d:
                play_piano_chord(ch, amp=0.20 + 0.01 * cycle, dur=d, piano_id=1, pedal=2.6, roll=0.015)
        for ch, d in (([D_P4, D_P8], 1.25), ([D_P6, D_P9], 1.25), ([D_P8, D_P10], 1.50)):
            play_piano_chord(ch, amp=0.22, dur=d, piano_id=1, pedal=2.6, roll=0.015)
        for ch, d in (([G_P3, G_P6], 1.25), ([G_P4, G_P8], 1.25), ([G_P5, G_P9], 1.25), ([G_P6, G_P10], 1.25), ([G_P7, G_P12], 1.50), ([G_P6, G_P9], 1.50)):
            play_piano_chord(ch, amp=0.235, dur=d, piano_id=1, pedal=2.5, roll=0.015, accent=1.08)
        for ch, d in (([G_P4, G_P8], 1.25), ([G_P6, G_P9], 1.25), ([G_P7, G_P12], 1.50)):
            play_piano_chord(ch, amp=0.24, dur=d, piano_id=1, pedal=2.5, roll=0.015, accent=1.10)

        goto(112.02)  # Bars 29–32: basso seguente under stretto fugato
        for n, d in ((G_P3, 2.5), (G_P4, 2.5), (G_P5, 3.0), (G_P4, 2.5), (G_P6, 2.5), (G_P3, 3.0)):
            play_piano(n, amp=0.18, dur=d, piano_id=1, pedal=3.0, una_corda=True, cantabile=True); sleep(d)

        goto(128.02)  # Bars 33–36: F_BB undertone opening toward F_A
        for idx, (ch, d) in enumerate((
            ([BB_P4, BB_P8], 1.25), ([BB_P5, BB_P10], 1.25), ([BB_P6, BB_P12], 1.25), ([BB_P8, BB_P12], 1.25), ([BB_P9, BB_P15], 1.50), ([BB_P6, BB_P10], 1.50),
            ([BB_P4, BB_P10], 1.25), ([BB_P6, BB_P12], 1.25), ([BB_P8, BB_P15], 1.25), ([D_P4, D_P8], 1.25), ([A_P2, A_P6], 1.50), ([A_P3, A_P8], 1.50),
        )):
            hush = idx < 6
            play_piano_chord(ch, amp=0.195 if hush else 0.245, dur=d, piano_id=1, pedal=2.5,
                             roll=0.020 if hush else 0.015, una_corda=hush, accent=1.00 if hush else 1.08)

        goto(144.02)  # Bars 37–40: F_A & Slide 3
        for ch, d in (([A_P2, A_P6], 1.25), ([A_P4, A_P8], 1.25), ([A_P5, A_P10], 1.50)):
            play_piano_chord(ch, amp=0.235, dur=d, piano_id=1, pedal=2.6, roll=0.015, accent=1.08)
        goto(148.02)
        for ch, d in (
            ([D_P4, D_P8], 1.25), ([D_P6, D_P12], 1.25), ([A_P4, A_P8], 1.25), ([D_P6, D_P11], 1.25), ([D_P8, D_P14], 1.50),
            ([D_P6, D_P12], 1.50),
        ):
            play_piano_chord(ch, amp=0.255, dur=d, piano_id=1, pedal=2.5, roll=0.015, accent=1.10)
        # Bar 40: dissolve hocket into calm pivot toward F_A
        play_piano_chord([D_P4, D_P8], amp=0.205, dur=2.00, piano_id=1, pedal=2.6, roll=0.020, accent=1.02, cantabile_top=False, top_voicing=1.04)
        play_piano_chord([D_P3, D_P6], amp=0.175, dur=2.00, piano_id=1, pedal=2.8, roll=0.026, una_corda=True, accent=0.98, cantabile_top=False, top_voicing=1.02)

        # Sec 3: Ascensus ad Logon (Bars 41–44: warm harmonic foundation beneath Piano II melody)
        goto(160.02)
        for ch, d, amp, uc, ped, rl, acc in (
            ([A_P2, A_P3], 2.00, 0.172, True, 2.8, 0.026, 0.98),
            ([A_P2, A_P4], 2.00, 0.180, True, 2.8, 0.024, 1.00),
            ([A_P2, A_P3, A_P4], 2.00, 0.192, False, 2.7, 0.024, 1.02),
            ([A_P3, A_P4, A_P5], 2.00, 0.200, False, 2.6, 0.022, 1.03),
            ([A_P3, A_P4, A_P6], 1.50, 0.206, False, 2.2, 0.020, 1.04),
            ([A_P4, A_P5, A_P7], 1.50, 0.212, False, 2.2, 0.020, 1.05),
            ([A_P4, A_P6, A_P8], 1.50, 0.218, False, 2.2, 0.020, 1.06),
            ([A_P3, A_P5, A_P7, A_P8], 1.95, 0.224, False, 1.95, 0.024, 1.07),
        ):
            play_piano_chord(ch, amp=amp, dur=d, piano_id=1, una_corda=uc, pedal=ped, roll=rl, accent=acc, cantabile_top=False, top_voicing=1.04)

        # Sec 4: Logos Climax & Evolitio (Bars 45–58)
        goto(176.025); play_piano_peal(f0=F_D, cells=((16.0, 2.5), (12.0, 2.5), (14.0, 2.5), (8.0, 2.5)), amp=0.235, piano_id=1, pedal=5.0)
        goto(186.025)
        play_piano_peal(f0=F_D, cells=((16.0, 2.5), (12.0, 2.5)), amp=0.175, register="great", piano_id=1, pedal=4.2)
        play_piano_peal(f0=F_D, cells=((10.0, 2.5), (8.0, 2.45)), amp=0.225, register="great", piano_id=1, pedal=2.8)
        goto(196.025); play_piano_peal(f0=F_D, cells=((16.0, 2.5), (12.0, 2.5), (8.0, 2.5), (12.0, 2.45)), amp=0.25, una_corda=True, piano_id=1, pedal=3.8)
        goto(206.025); play_piano_peal(f0=F_D, cells=((16.0, 2.5), (14.0, 2.5), (12.0, 2.5), (10.0, 2.45)), amp=0.24, una_corda=True, piano_id=1, pedal=3.6)
        goto(216.025); play_piano_peal(f0=F_D, cells=((12.0, 2.5), (16.0, 2.5), (14.0, 2.5), (9.0, 2.45)), amp=0.25, register="great", piano_id=1, pedal=3.8)
        goto(226.025); play_piano_peal(f0=F_D, cells=((16.0, 2.5), (14.0, 3.45)), amp=0.215, una_corda=True, piano_id=1, pedal=4.4)

        # Sec 5: Epilogos (Bars 59–63)
        goto(232.025); play_piano_peal(f0=F_D, cells=((16.0, 3.75), (12.0, 4.25), (16.0, 5.25)), amp=0.13, register="high", una_corda=True, piano_id=1, pedal=5.8)
        goto(246.525); play_piano_chord([D_P8, D_P12, D_P16], amp=0.105, dur=5.2, piano_id=1, pedal=7.5, roll=0.06, una_corda=True)


# --- 3. Piano II (South / Right Antiphonal Blüthner, pan = +0.28) ---
def piano_2_thread():
    use_dynamics(PIANO_DYNAMICS, curve="cosine")
    with logos_piano_tone_fx():
        # Sec 1: Prologos (Bars 1–20)
        goto(7.02); play_piano_bell(f0=F_D, partial_p=6.0, amp=0.17, dur=5.0, pedal=7.0, una_corda=True, piano_id=2)
        goto(15.02); play_piano_bell(f0=F_D, partial_p=12.0, amp=0.18, dur=5.0, pedal=6.8, una_corda=True, piano_id=2)
        goto(24.02); play_piano_chord([D_P6, D_P8, D_P12], amp=0.17, dur=6.0, piano_id=2, pedal=6.5, roll=0.04, una_corda=True)
        goto(33.5); play_piano_peal(f0=F_D * 2.0, cells=((16.0, 2.0), (12.0, 2.0), (14.0, 2.0)), amp=0.18, una_corda=True, piano_id=2, pedal=3.5)
        goto(41.02)
        for ch, d in (
            ([D_P8, D_P12], 2.0), ([D_P9, D_P14], 2.0), ([D_P10, D_P16], 2.0), ([D_P8, D_P12], 2.0), ([D_P6, D_P10], 2.0),
            ([D_P7, D_P12], 2.0), ([D_P8, D_P14], 2.0), ([D_P9, D_P12], 2.0), ([D_P10, D_P16], 2.0), ([D_P8, D_P12], 2.8),
        ):
            play_piano_chord(ch, amp=0.16, dur=d, piano_id=2, pedal=3.0, roll=0.02, una_corda=True)
        goto(63.5)
        play_piano_peal(
            f0=F_D * 2.0, cells=((14.0, 3.0), (12.0, 3.0), (10.0, 2.5), (8.0, 2.5), (12.0, 2.0), (14.0, 1.75), (12.0, 1.5), (10.0, 0.875)),
            amp=0.17, register="high", una_corda=True, piano_id=2, pedal=4.2,
        )

        # Sec 2: Antiphonia & Fugato (Bars 21–40)
        goto(80.625)
        hock_d = ((D_P12, 1.25), (D_P14, 1.25), (D_P16, 1.25), (D_P15, 1.25), (D_P12, 1.50), (D_P10, 1.50))
        for cycle in range(2):
            for n, d in hock_d:
                play_piano(n, amp=0.17 + 0.01 * cycle, dur=d, piano_id=2, pedal=2.2, cantabile=True); sleep(d)
        for n, d in ((D_P12, 1.25), (D_P14, 1.25), (D_P16, 1.50)):
            play_piano(n, amp=0.19, dur=d, piano_id=2, pedal=2.2, cantabile=True); sleep(d)
        for n, d in ((G_P8, 1.25), (G_P9, 1.25), (G_P10, 1.25), (G_P12, 1.25), (G_P10, 1.50), (G_P8, 1.50)):
            play_piano(n, amp=0.21, dur=d, piano_id=2, pedal=2.2, accent=1.08, cantabile=True); sleep(d)
        for n, d in ((G_P9, 1.25), (G_P10, 1.25), (G_P12, 1.50)):
            play_piano(n, amp=0.215, dur=d, piano_id=2, pedal=2.3, accent=1.10, cantabile=True); sleep(d)

        goto(112.625)  # Bars 29–32: harmonic glints above stretto fugato
        for n, d in ((G_P8, 2.5), (G_P10, 2.5), (D_P16, 3.0), (G_P9, 2.5), (G_P12, 2.5), (BB_P15, 3.0)):
            play_piano(n, amp=0.175, dur=d, piano_id=2, pedal=2.8, una_corda=True, cantabile=True); sleep(d)

        goto(128.625)  # Bars 33–36: F_BB hocket opening toward F_A
        for idx, (n, d) in enumerate((
            (BB_P10, 1.25), (BB_P12, 1.25), (BB_P15, 1.25), (D_P16, 1.25), (BB_P15, 1.50), (BB_P12, 1.50),
            (BB_P12, 1.25), (BB_P15, 1.25), (D_P16, 1.25), (D_P12, 1.25), (A_P8, 1.50), (A_P10, 1.50),
        )):
            hush = idx < 6
            play_piano(n, amp=0.185 if hush else 0.235, dur=d, piano_id=2, pedal=2.3,
                       una_corda=hush, accent=1.00 if hush else 1.08, cantabile=True); sleep(d)

        goto(144.625)  # Bars 37–40: F_A & Slide 3 hocket
        for n, d in ((A_P8, 1.25), (A_P9, 1.25), (A_P12, 1.50)):
            play_piano(n, amp=0.25, dur=d, piano_id=2, pedal=2.3, accent=1.12, cantabile=True); sleep(d)
        goto(148.625)
        for n, d in ((D_P12, 1.25), (D_P16, 1.25), (A_P8, 1.25), (D_P11, 1.25), (D_P15, 1.50), (D_P14, 1.50)):
            play_piano(n, amp=0.24, dur=d, piano_id=2, pedal=2.3, accent=1.10, cantabile=True); sleep(d)
        # Bar 40: gently settle C5 -> A4 -> F#4 and align onto the Bar 41 off-beat
        play_piano(D_P12, amp=0.200, dur=1.625, piano_id=2, pedal=2.4, accent=1.02, cantabile=True); sleep(1.625)
        play_piano(D_P10, amp=0.172, dur=1.77, piano_id=2, pedal=2.6, una_corda=True, accent=0.98, cantabile=True); sleep(1.77)

        # Sec 3: Ascensus ad Logon (Bars 41–44: unbroken 8-step cantabile ascent C#4 -> A5)
        goto(161.02)
        for n, d, amp, uc, acc in (
            (A_P5, 2.00, 0.168, True, 1.00),
            (A_P6, 2.00, 0.180, True, 1.01),
            (A_P8, 2.00, 0.194, False, 1.03),
            (A_P9, 1.75, 0.204, False, 1.04),
        ):
            play_piano(n, amp=amp, dur=d, piano_id=2, una_corda=uc, pedal=2.6, accent=acc, cantabile=True); sleep(d)
        goto(168.77)
        for ch, d, amp, ped, acc in (
            ([A_P7, A_P10], 1.50, 0.212, 2.2, 1.05),
            ([A_P8, A_P12], 1.50, 0.220, 2.2, 1.06),
            ([A_P10, A_P7 + 12.0], 1.50, 0.226, 2.0, 1.07),
            ([A_P10, A_P12, A_P8 + 12.0], 1.20, 0.232, 1.22, 1.08),
        ):
            play_piano_chord(ch, amp=amp, dur=d, piano_id=2, una_corda=False, pedal=ped, roll=0.020, accent=acc)

        # Sec 4: Logos Climax & Evolitio (Bars 45–58)
        goto(177.5); play_piano_peal(f0=F_D * 2.0, cells=((16.0, 2.5), (12.0, 2.5), (14.0, 2.5), (8.0, 2.5)), amp=0.26, piano_id=2, pedal=5.0)
        goto(187.5)
        play_piano_peal(f0=F_D * 2.0, cells=((16.0, 2.5), (12.0, 2.5)), amp=0.255, piano_id=2, pedal=4.2)
        play_piano_peal(f0=F_D * 2.0, cells=((14.0, 2.5), (16.0, 2.2)), amp=0.195, register="low", piano_id=2, pedal=2.3)
        goto(197.5); play_piano_peal(f0=F_D * 2.0, cells=((16.0, 2.5), (12.0, 2.5), (8.0, 2.5), (14.0, 2.45)), amp=0.22, una_corda=True, piano_id=2, pedal=3.6)
        goto(207.5); play_piano_peal(f0=F_D * 2.0, cells=((14.0, 2.5), (12.0, 2.5), (10.0, 2.5), (8.0, 2.45)), amp=0.21, una_corda=True, piano_id=2, pedal=3.5)
        goto(217.5); play_piano_peal(f0=F_D * 2.0, cells=((16.0, 2.5), (11.0, 2.5), (10.0, 2.5), (12.0, 2.45)), amp=0.22, register="low", piano_id=2, pedal=3.6)
        goto(227.5); play_piano_peal(f0=F_D * 2.0, cells=((14.0, 2.5), (10.0, 3.7)), amp=0.19, una_corda=True, piano_id=2, pedal=4.2)

        # Sec 5: Epilogos (Bars 59–63)
        goto(233.75); play_piano_peal(f0=F_D * 2.0, cells=((12.0, 4.25), (16.0, 5.2)), amp=0.115, register="high", una_corda=True, piano_id=2, pedal=5.8)
        goto(248.0); play_piano_chord([D_P12, D_P16, D_P20, D_P24], amp=0.09, dur=3.8, piano_id=2, pedal=7.0, roll=0.07, una_corda=True)


# --- 4. Piano Sympathetic Resonance (Harmonic-Lock Aliquot Capture) ---
def piano_res_thread():
    with groove(jitter=0.06):
        goto(0.0); play_piano_resonance(F_D, 25.5, amp=0.056, partials=(3, 4, 5, 6, 8), piano_id=1, send=0.26, advance=False)
        for b, notes, dur, amp, pan, att, snd in (
            (31.8, [D_P4, D_P5, D_P10], 8.2, 0.072, -0.24, 0.85, 0.28),
            (None, [D_P6, D_P10], 8.0, 0.064, +0.24, 1.05, 0.28),
            (65.8, [D_P5, D_P15], 11.2, 0.074, -0.28, 0.90, 0.28),
            (None, [D_P7, D_P14], 11.2, 0.074, +0.28, 0.90, 0.28),
            (106.2, [G_P4, G_P7, G_P10], 4.6, 0.068, +0.24, 0.65, 0.26),
            (151.6, [D_P5, D_P11, D_P14], 8.2, 0.088, -0.26, 0.80, 0.30),
            (None, [A_P5, A_P7, D_P12], 8.2, 0.084, +0.26, 0.90, 0.30),
            (164.2, [A_P3, A_P5, A_P8], 9.6, 0.074, -0.26, 0.85, 0.28),
            (None, [A_P4, A_P6, A_P10], 9.6, 0.072, +0.26, 0.95, 0.28),
            (176.1, [D_P4, D_P6, D_P8, D_P10, D_P12], 11.8, 0.092, -0.24, 0.65, 0.30),
            (None, [D_P5, D_P8, D_P12, D_P14], 11.8, 0.086, +0.24, 0.75, 0.30),
            (201.7, [D_P7, D_P10, D_P14], 7.4, 0.078, +0.24, 0.80, 0.28),
            (221.8, [D_P5, D_P9, D_P11, D_P14], 6.4, 0.076, -0.22, 0.80, 0.28),
        ):
            if b is not None:
                goto(b)
            play_sympathetic_capture(notes, dur, amp=amp, pan=pan, attack=att, harmonics=(1, 2), send=snd)
        goto(229.5); play_piano_resonance(F_D, 22.3, amp=0.062, partials=(4, 5, 6, 7, 8, 10, 12, 14, 16), piano_id=None, advance=True)


# --- 5. Mallets & Organ (16'/32' Bourdon Pedal, Manuals, Bowed Vibraphone, Chimes) ---
def mallets_thread():
    # Sec 1: Prologos (Bars 1–20)
    goto(8.02); play_bourdon_pedal(F_D, 11.5, amp=0.128, attack=1.3, release=1.6)
    goto(16.05); play_organ_chord([D_P4, D_P6], amp=0.078, dur=13.2, attack=1.2, release=1.4, stop="flute", pan=-0.16, cutoff=2000.0)
    goto(19.8); play_bourdon_pedal(F_D, 8.0, amp=0.132, attack=1.0, release=1.4)
    goto(27.95); play_bourdon_pedal(F_D, 11.8, amp=0.138, attack=0.9, release=1.6)
    goto(28.0)  # Slide 1
    play_vibraphone(glide_curve(66.0, D_P10, hold_beats=2.2, glide_beats=1.6, total_beats=10.5, steps=12), amp=0.17, dur=10.5, bowed=True, pan=+0.20, attack=0.8, release=2.2)
    goto(39.6); play_organ_chord([D_P4, D_P6, D_P10], amp=0.082, dur=18.8, attack=1.4, release=1.4, stop="flute", pan=-0.16, cutoff=2300.0)
    goto(48.02); play_bourdon_pedal(F_D, 13.5, amp=0.126, attack=1.1, release=1.5)
    goto(62.0)  # Slide 2
    play_bourdon_pedal(F_D, 14.0, amp=0.136, attack=0.9, release=1.8)
    play_vibraphone(glide_curve(72.0, D_P14, hold_beats=2.0, glide_beats=1.8, total_beats=12.5, steps=12), amp=0.18, dur=12.5, bowed=True, pan=+0.22, attack=0.8, release=2.4)
    goto(75.0); play_hand_chime([D_P12, D_P16], amp=0.12, dur=6.0, pan=+0.18)
    goto(76.5); play_organ_chord([D_P4, D_P8], amp=0.062, dur=6.0, attack=1.2, release=2.0, stop="flute", pan=-0.16, cutoff=1900.0)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(81.5)
    for v_n, v_gap in ((D_P12, 4.0), (D_P14, 4.0), (D_P10, 4.0), (D_P16, 4.0)):
        play_vibraphone(v_n, amp=0.16, dur=3.8, bowed=False, pan=+0.20); sleep(v_gap)
    goto(98.05)
    play_bourdon_pedal(F_D, 2.0, amp=0.122, attack=0.5, release=0.8)
    play_organ_chord([D_P4, D_P8, D_P12], amp=0.088, dur=4.8, release=1.0, stop="positive", pan=-0.18, cutoff=2900.0)
    goto(100.05); play_bourdon_pedal(F_G, 8.4, amp=0.132, attack=0.8, release=1.1)
    goto(100.625); play_vibraphone(G_P8, amp=0.15, dur=3.6, bowed=False, pan=+0.20)
    goto(103.14); play_organ_chord([G_P3, G_P6, G_P8, G_P10], amp=0.086, dur=5.4, release=1.1, stop="positive", pan=-0.18, cutoff=2900.0)
    goto(108.625); play_vibraphone(G_P9, amp=0.155, dur=3.4, bowed=False, pan=+0.20)

    goto(112.05)  # Bars 29–36: F_G fugato & F_BB undertone pedals
    play_bourdon_pedal(F_G, 7.8, amp=0.116, attack=0.9, release=1.1)
    play_organ_chord([G_P3, G_P5, G_P8], amp=0.080, dur=15.4, attack=1.0, release=1.1, stop="flute", pan=-0.16, cutoff=2300.0)
    goto(113.875); play_vibraphone(G_P9, amp=0.145, dur=3.4, bowed=False, pan=+0.20)
    goto(119.85); play_bourdon_pedal(F_G, 7.6, amp=0.118, attack=0.8, release=1.1)
    goto(121.875); play_vibraphone(G_P12, amp=0.145, dur=3.4, bowed=False, pan=+0.20)
    goto(129.875); play_vibraphone(BB_P12, amp=0.155, dur=3.6, bowed=False, pan=+0.20)
    goto(132.02); play_bourdon_pedal(F_BB, 9.8, amp=0.138, attack=0.9, release=1.2)
    goto(132.05); play_organ_chord([BB_P4, BB_P6, BB_P8, BB_P10], amp=0.088, dur=9.6, release=1.1, stop="positive", pan=-0.18, cutoff=2700.0)
    goto(142.125); play_vibraphone(A_P8, amp=0.15, dur=2.6, bowed=False, pan=+0.20)

    goto(144.05); play_bourdon_pedal(F_A, 3.1, amp=0.136, coupled=True, attack=0.45, release=0.85)  # Bars 37–40: F_A & Slide 3
    goto(144.15); play_organ_chord([A_P3, A_P5, A_P7, A_P9], amp=0.098, dur=3.0, release=0.9, stop="principal", pan=-0.18, cutoff=3200.0)
    goto(148.0)
    play_vibraphone(glide_curve(67.0, D_P11, hold_beats=1.8, glide_beats=1.8, total_beats=11.0, steps=14), amp=0.20, dur=11.0, bowed=True, pan=+0.22, attack=0.7, release=2.0)
    goto(148.15); play_bourdon_pedal(F_D, 11.5, amp=0.142, attack=0.8, release=1.4)
    goto(148.215); play_organ_chord([D_P3, D_P4, D_P6], amp=0.078, dur=11.5, attack=1.2, release=1.4, stop="flute", pan=-0.18, cutoff=2100.0)
    goto(156.0); play_hand_chime([D_P8, D_P12], amp=0.104, dur=4.0, pan=-0.18)
    goto(159.35); play_vibraphone(A_P8, amp=0.118, dur=4.8, bowed=True, pan=+0.20, attack=1.4, release=2.0)

    # Sec 3: Ascensus ad Logon (Bars 41–44: flute -> principal -> full swell)
    goto(160.40)
    play_bourdon_pedal(F_A, 3.8, amp=0.112, attack=1.1, release=0.9)
    play_organ_chord([A_P2, A_P3, A_P4], amp=0.072, dur=3.8, attack=1.1, release=0.9, stop="flute", pan=-0.18, cutoff=2100.0)
    goto(164.02)
    play_bourdon_pedal(F_A, 4.2, amp=0.128, attack=0.75, release=0.9)
    play_organ_chord([A_P2, A_P3, A_P5, A_P6], amp=0.090, dur=4.2, attack=0.80, release=0.9, stop="principal", pan=-0.18, cutoff=2900.0)
    goto(165.02); play_vibraphone(A_P8, amp=0.124, dur=3.4, bowed=False, pan=+0.20)
    goto(168.02)
    play_bourdon_pedal(F_A, 6.43, amp=0.142, coupled=True, attack=0.75, release=0.55)
    play_organ_chord(
        [A_P3, A_P5, A_P7, A_P8, A_P10],
        amp=[(0.0, 0.086), (3.5, 0.108), (6.4, 0.118)],
        dur=6.43, attack=0.80, release=0.55, stop="full", pan=-0.18,
        cutoff=[(0.0, 2800.0), (6.4, 3900.0)],
    )
    goto(171.02); play_hand_chime([A_P8, A_P12], amp=0.102, dur=3.3, pan=+0.18)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(176.042)
    play_bourdon_pedal(F_D, 11.8, amp=0.158, coupled=True, attack=0.45, release=1.2, cutoff=175.0)
    goto(176.058)
    play_organ_chord([D_P2, D_P3, D_P4, D_P6], amp=0.132, dur=3.99, release=0.6, stop="full", pan=-0.18, cutoff=2600.0, advance=True)
    goto(180.05); play_organ_chord([D_P3, D_P4, D_P5, D_P8, D_P10], amp=0.136, dur=4.0, release=0.5, stop="full", pan=-0.18, cutoff=3400.0, advance=True)
    goto(184.05); play_organ_chord([D_P4, D_P6, D_P8, D_P10, D_P12], amp=0.128, dur=4.0, release=0.5, stop="full", pan=-0.18, cutoff=3600.0, advance=True)
    goto(188.05)
    play_bourdon_pedal(F_D, 7.5, amp=0.134, attack=0.5, release=1.0)
    play_organ_chord([D_P4, D_P6], amp=0.095, dur=7.5, attack=0.5, release=0.8, stop="flute", pan=-0.18, cutoff=2200.0)

    goto(196.05); play_bourdon_pedal(F_D, 12.0, amp=0.126, attack=0.9, release=1.4)
    goto(198.0)  # Slide 4a
    play_vibraphone(glide_curve(72.0, D_P14, hold_beats=2.5, glide_beats=1.2, total_beats=10.0, steps=12), amp=0.21, dur=10.0, bowed=True, pan=+0.22, attack=0.8, release=2.2)
    goto(208.2)
    play_bourdon_pedal(F_D, 9.6, amp=0.118, attack=0.8, release=1.2)
    play_organ_chord([D_P4, D_P6, D_P10], amp=0.088, dur=10.4, attack=0.8, release=1.2, stop="flute", pan=-0.15, cutoff=2400.0)
    goto(218.0)  # Slide 4b
    play_bourdon_pedal(F_D, 9.8, amp=0.122, attack=0.8, release=1.3)
    play_vibraphone(glide_curve(68.0, D_P11, hold_beats=2.0, glide_beats=1.8, total_beats=10.0, steps=14), amp=0.19, dur=10.0, bowed=True, pan=-0.20, attack=0.8, release=2.2)
    goto(228.15)  # Bar 58 weave
    play_bourdon_pedal(F_D, 5.8, amp=0.094, attack=0.8, release=1.2)
    play_organ_chord([D_P3, D_P4, D_P6, D_P8], amp=[(0.0, 0.076), (2.2, 0.070), (4.6, 0.024), (6.4, 0.002)],
                     dur=6.4, attack=0.8, release=0.9, stop="flute", pan=-0.14, cutoff=2100.0)

    # Sec 5: Epilogos (Bars 59–63)
    goto(232.50)  # Slide 4c -> Slide 5
    play_bourdon_pedal(F_D, 11.5, amp=0.088, attack=1.4, release=2.4)
    goto(232.76)
    play_vibraphone(glide_curve(66.0, D_P10, hold_beats=1.6, glide_beats=1.9, total_beats=8.0, steps=14), amp=0.16, dur=8.0, bowed=True, pan=+0.18, attack=0.9, release=2.0)
    goto(240.80)
    play_vibraphone(glide_curve(72.0, D_P14, hold_beats=1.6, glide_beats=2.0, total_beats=9.5, steps=14), amp=0.15, dur=9.5, bowed=True, pan=+0.20, attack=1.0, release=2.6)
    goto(246.5); play_hand_chime([D_P12, D_P16, D_P20], amp=0.10, dur=5.2, pan=+0.16)


# --- 6. Orchestral & World Percussion Consort ---
def percussion_thread():
    def perc_cycle_8(s: float = 1.0, timp_end=None) -> None:
        play_frame_drum(amp=0.245 * s, style="open", size="large", vel="mf", pan=-0.20); sleep(1.25)
        play_frame_drum(amp=0.175 * s, style="muted", size="small", pan=+0.16); sleep(1.25)
        play_wood_perc(amp=0.205 * s, style="slit_lo", pan=+0.14); sleep(1.25)
        play_frame_drum(amp=0.185 * s, style="hand", size="large", pan=-0.18); sleep(1.25)
        play_rope_snare(amp=0.215 * s, style="tabor", vel="mf", pan=-0.22); sleep(1.50)
        play_wood_perc(amp=0.190 * s, style="slit_hi", pan=+0.16)
        if timp_end is not None:
            play_timpani(timp_end, amp=0.20 * s, dur=2.4, vel="p", pan=-0.16)
        sleep(1.50)

    def perc_half_4(s: float = 1.0, timp_end=None) -> None:
        play_frame_drum(amp=0.24 * s, style="open", size="large", vel="mf", pan=-0.20); sleep(1.25)
        play_wood_perc(amp=0.20 * s, style="slit_lo", pan=+0.14); sleep(1.25)
        play_rope_snare(amp=0.22 * s, style="tabor", vel="mf", pan=-0.22)
        if timp_end is not None:
            play_timpani(timp_end, amp=0.205 * s, dur=2.2, vel="p", pan=-0.16)
        sleep(1.50)

    # Sec 1: Prologos (Bars 1–20)
    goto(8.03); play_bass_drum(amp=0.165, style="hit", vel="pp", dur=5.8, release=2.6, pan=-0.08)
    goto(27.0); play_timpani_roll(D_P2, dur=5.0, vel="p", amp=[(0.0, 0.08), (2.5, 0.14), (5.0, 0.06)], pan=-0.16, advance=False)
    goto(28.02); play_bass_drum(amp=0.18, style="hit", vel="p", dur=5.5, release=2.4, pan=-0.08)
    goto(60.0); play_cymbal(amp=0.14, style="swell_med", dur=5.0, pan=+0.24)
    goto(62.02); play_timpani(D_P2, amp=0.18, dur=4.0, vel="p", pan=-0.16)
    goto(77.0); play_timpani_roll(D_P2, dur=3.0, vel="p", amp=[(0.0, 0.05), (3.0, 0.14)], pan=-0.16, advance=False)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(80.01); play_bass_drum(amp=0.175, style="hit", vel="p", dur=4.8, release=2.2, pan=-0.08)
    for bar_idx in range(2):
        play_frame_drum(amp=0.17, style="open", size="large", pan=-0.20); sleep(2.5)
        play_wood_perc(amp=0.13, style="slit_lo", pan=+0.14); sleep(2.5)
        play_rope_snare(amp=0.14, style="tabor", pan=-0.22); sleep(1.5)
        if bar_idx == 1:
            play_timpani(D_P2, amp=0.18, dur=2.5, vel="p", pan=-0.16)
        sleep(1.5)
    play_frame_drum(amp=0.18, style="open", size="large", pan=-0.20); sleep(2.5)
    play_rope_snare(amp=0.15, style="tabor", pan=-0.22); sleep(1.5)

    goto(100.01); play_timpani(G_P3, amp=0.195, dur=3.2, vel="p", pan=-0.16)
    perc_cycle_8(1.00); perc_half_4(1.04, timp_end=G_P3)

    goto(112.01)  # Bars 29–32: chamber oasis for stretto fugato
    play_timpani(G_P3, amp=0.145, dur=3.2, vel="p", pan=-0.16)
    play_frame_drum(amp=0.155, style="open", size="large", vel="p", pan=-0.20); sleep(8.0)
    play_frame_drum(amp=0.16, style="open", size="large", vel="p", pan=-0.20); sleep(8.0)

    goto(128.01); play_bass_drum(amp=0.195, style="hit", vel="p", dur=5.5, release=2.4, pan=-0.08)
    perc_cycle_8(0.68); perc_cycle_8(0.96, timp_end=A_P2)

    goto(144.01); play_timpani(A_P2, amp=0.22, dur=3.8, vel="mf", pan=-0.16); perc_half_4(0.94)
    goto(148.01)
    play_bass_drum(amp=0.23, style="hit", vel="mf", dur=4.5, release=2.0, pan=-0.10)
    play_cymbal(amp=0.16, style="susp", vel="mp", dur=4.5, pan=+0.24)
    perc_cycle_8(0.96)
    goto(156.01)
    play_timpani(D_P2, amp=0.155, dur=3.6, vel="p", pan=-0.16)
    play_frame_drum(amp=0.145, style="open", size="large", vel="p", pan=-0.20)
    goto(158.01); play_frame_drum(amp=0.115, style="muted", size="large", vel="p", pan=-0.20)

    # Sec 3: Ascensus ad Logon (Bars 41–44, unified orchestral swell into Bar 44 luftpause)
    goto(160.02); play_bass_drum(amp=0.135, style="hit", vel="pp", dur=4.5, release=2.0, pan=-0.08)
    goto(164.01); play_timpani(A_P2, amp=0.165, dur=3.8, vel="p", pan=-0.16)
    goto(166.01); play_frame_drum(amp=0.155, style="open", size="large", vel="p", pan=-0.20)
    goto(168.01); play_frame_drum(amp=0.185, style="open", size="large", vel="p", pan=-0.20)
    goto(169.50)
    play_timpani_roll(A_P2, dur=4.95, vel="f", amp=[(0.0, 0.07), (2.5, 0.15), (4.95, 0.25)], attack=0.5, release=0.50, pan=-0.16, advance=False)
    goto(170.00)
    play_bass_drum(amp=[(0.0, 0.05), (2.5, 0.11), (4.45, 0.18)], style="roll", vel="p", dur=4.45, attack=0.6, release=0.50, pan=-0.08)
    goto(170.50)
    play_cymbal(amp=[(0.0, 0.05), (2.2, 0.11), (3.95, 0.20)], style="roll", dur=3.95, attack=0.6, release=0.60, pan=+0.24)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(176.0); play_bass_drum(amp=0.245, style="hit", vel="f", dur=6.2, release=2.4, pan=-0.08)
    goto(176.018); play_timpani(D_P2, amp=0.26, dur=4.0, pan=-0.16)
    goto(176.03); play_tam_tam(amp=0.21, style="hit", vel="f", pan=+0.18)
    goto(184.0); play_timpani_roll(D_P3, dur=5.0, vel="p", amp=[(0.0, 0.14), (5.0, 0.20)], pan=-0.16, advance=False)
    goto(186.0); play_bass_drum(amp=0.17, style="hit", vel="p", dur=4.8, release=2.0, pan=-0.08)
    goto(189.0); play_timpani_roll(D_P3, dur=5.2, vel="p", amp=[(0.0, 0.22), (5.2, 0.08)], release=1.0, pan=-0.16, advance=False)
    goto(208.02); play_timpani(D_P2, amp=0.20, dur=4.2, vel="p", pan=-0.16)
    goto(218.0); play_tam_tam(amp=0.18, style="hit", vel="p", dur=6.0, release=2.8, pan=+0.18)
    goto(228.02); play_timpani_roll(D_P2, dur=4.0, vel="p", amp=[(0.0, 0.09), (2.0, 0.16), (4.0, 0.05)], release=1.0, pan=-0.16, advance=False)

    # Sec 5: Epilogos (Bars 59–63)
    goto(232.02); play_bass_drum(amp=0.14, style="hit", vel="pp", dur=5.8, release=2.8, pan=-0.08)


# --- 7. Bell Consort (Bourdon, Church, Tubular & Small Handbells) ---
def bells_thread():
    for b, fn, f0, p, amp, dur, pan in (
        # Sec 1: Prologos
        (8.04, play_large_bell, F_D, 4.0, 0.13, 8.0, -0.08),
        (28.04, play_church_bell, F_D, 10.0, 0.12, 6.5, +0.14),
        (52.04, play_small_bell, F_D, 12.0, 0.11, 4.5, -0.16),
        (62.04, play_church_bell, F_D, 14.0, 0.13, 6.5, +0.16),
        # Sec 2: Antiphonia & Fugato
        (80.05, play_tubular_bell, F_D, 8.0, 0.13, 5.5, -0.12),
        (100.05, play_church_bell, F_G, 8.0, 0.135, 6.0, +0.14),
        (112.05, play_large_bell, F_G, 4.0, 0.12, 7.5, -0.08),
        (128.05, play_church_bell, F_BB, 10.0, 0.12, 6.5, +0.12),
        (144.12, play_large_bell, F_A, 4.0, 0.16, 6.5, -0.08),
        (148.05, play_church_bell, F_D, 11.0, 0.15, 6.5, +0.16),
        (154.05, play_tubular_bell, F_D, 15.0, 0.14, 5.0, -0.14),
        # Sec 3: Ascensus ad Logon
        (160.05, play_large_bell, F_A, 4.0, 0.105, 5.8, -0.08),
        (164.05, play_church_bell, F_A, 8.0, 0.128, 5.2, +0.14),
        (168.05, play_tubular_bell, F_A, 12.0, 0.148, 4.8, -0.16),
        (172.05, play_small_bell, F_A, 16.0, 0.152, 2.5, +0.18),
        # Sec 4: Logos Climax & Evolitio
        (176.082, play_large_bell, F_D, 4.0, 0.175, 9.5, -0.06),
        (186.04, play_church_bell, F_D, 12.0, 0.145, 7.5, +0.14),
        (192.02, play_small_bell, F_D, 16.0, 0.14, 3.2, -0.18),
        (196.04, play_large_bell, F_D, 4.0, 0.16, 7.5, -0.08),
        (201.04, play_church_bell, F_D, 12.0, 0.14, 6.0, +0.14),
        (206.04, play_small_bell, F_D, 16.0, 0.13, 4.8, -0.16),
        (211.04, play_tubular_bell, F_D, 14.0, 0.135, 5.2, +0.18),
        (216.04, play_large_bell, F_D, 4.0, 0.155, 7.5, -0.08),
        (221.04, play_church_bell, F_D, 10.0, 0.14, 6.0, +0.12),
        (226.04, play_small_bell, F_D, 12.0, 0.13, 5.0, -0.16),
        (231.04, play_church_bell, F_D, 14.0, 0.13, 6.2, +0.15),
        # Sec 5: Epilogos
        (243.04, play_small_bell, F_D, 16.0, 0.09, 6.0, -0.14),
    ):
        goto(b)
        fn(f0=f0, partial_p=p, amp=amp * BELL_TRIM, dur=dur, tuning="pure", pan=pan)


# --- 8. Singing Bowls (Harmonic-Lock Rubbed Bronze Overtone Nodes) ---
def bowls_thread():
    for b, pitch, amp, dur, att, rel, pan, snd in (
        (1.0, D_P8, 0.12, 9.0, None, 2.8, -0.10, 0.28),
        (18.0, D_P12, 0.125, 8.5, None, 2.5, +0.12, 0.28),
        (31.8, D_P10, 0.135, 7.8, 1.0, 2.2, -0.08, 0.28),
        (65.8, D_P14, 0.132, 8.6, 1.0, 2.4, +0.16, 0.28),
        (66.2, D_P15, 0.118, 8.2, 1.1, 2.4, -0.16, 0.28),
        (106.2, G_P7, 0.128, 4.8, 0.8, 1.6, +0.12, 0.26),
        (132.0, BB_P10, 0.13, 8.0, None, 2.4, +0.10, 0.28),
        (151.6, D_P11, 0.145, 7.6, 0.9, 2.0, -0.14, 0.30),
        (152.1, D_P14, 0.125, 7.2, 1.0, 2.0, +0.16, 0.30),
        (160.8, A_P8, 0.122, 5.8, 1.2, 1.8, +0.12, 0.28),
        (201.7, D_P14, 0.142, 7.0, 0.9, 2.0, +0.08, 0.28),
        (221.8, D_P11, 0.135, 6.2, 0.9, 2.0, -0.12, 0.28),
        (228.0, D_P12, 0.13, 7.2, None, 2.4, +0.10, 0.28),
        (236.0, D_P14, 0.115, 8.5, None, 2.8, -0.10, None),
        (244.0, D_P16, 0.108, 7.8, None, 3.2, +0.06, None),
    ):
        goto(b)
        kw = {"amp": amp, "dur": dur, "release": rel, "style": "rubbed", "pan": pan}
        if att is not None:
            kw["attack"] = att
        if snd is not None:
            kw["send"] = snd
        play_singing_bowl(pitch, **kw)


# --- 9. Choir — Basso Profondo (Center Low Pillar, pan = +0.04) ---
def choir_basso_thread():
    # Sec 1: Prologos (Bars 1–20)
    goto(8.02)
    sing_voice(D_P3, 8.0, voice="basso_profondo", vowel=[(0.0, "mm"), (3.2, "oo"), (5.8, "oh")], amp=v_amp(0.118), ensemble="solo", vibrato=False, connect=False, attack=1.4)
    sing_voice(D_P4, 11.9, voice="basso_profondo", vowel="ooh", amp=v_amp(0.124), ensemble="solo", vibrato=False, release=1.4)
    goto(27.92)
    sing_voice(D_P4, 12.4, voice="basso_profondo", vowel=[(0.0, "oo"), (2.6, "oh"), (4.6, "ah")], release_syl="oom", amp=v_amp(0.128), ensemble="blend", blend_ratio=0.38, straight_tone=True, vibrato=False, connect=True, attack=0.35, release=1.8)
    goto(50.02)
    sing_voice(D_P3, 6.0, voice="basso_profondo", word="dominum", release_syl=False, amp=v_amp(0.124), ensemble="solo", vibrato=False, connect=False, attack=0.9)
    sing_voice(D_P4, 5.9, voice="basso_profondo", vowel=[(0.0, "oo"), (2.6, "oh")], release_syl="oom", amp=v_amp(0.126), ensemble="solo", vibrato=False, connect=True)
    goto(62.02)
    sing_voice(D_P4, 15.5, voice="basso_profondo", word="adoramus", release_syl=False, amp=v_amp(0.126), ensemble="solo", straight_tone=True, vibrato=False, connect=False, release=1.3)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(100.02)
    sing_voice(G_P3, 8.4, voice="basso_profondo", word="dominum", release_syl="oom", amp=v_amp(0.128), ensemble="blend", blend_ratio=0.48, vibrato=False, connect=False, attack=0.9, release=1.0)
    goto(132.02)
    sing_voice(BB_P4, 3.3, voice="basso_profondo", word="devo", release_syl=False, amp=v_amp(0.134), ensemble="solo", vibrato=False, connect=False)
    sing_voice(BB_P5, 3.3, voice="basso_profondo", vowel=[(0.0, "oh"), (1.5, "ah")], amp=v_amp(0.134), ensemble="solo", vibrato=False, connect=True)
    sing_voice(BB_P6, 3.2, voice="basso_profondo", word="amen", release_syl="en", amp=v_amp(0.134), ensemble="solo", vibrato=False, release=0.9)
    goto(144.02)
    sing_voice(A_P2, 3.1, voice="basso_profondo", word="sanctus", release_syl="oos", amp=v_amp(0.082), ensemble="blend", blend_ratio=0.62, vibrato=True, connect=False, attack=0.45, release=0.75)
    goto(148.165)  # Slide 3 foundation
    sing_voice(D_P3, 5.4, voice="basso_profondo", vowel="oo", target_vowel="ah", amp=v_amp(0.140), ensemble="blend", blend_ratio=0.55, straight_tone=True, vibrato=False, connect=False, attack=0.45)
    sing_voice(D_P4, 6.2, voice="basso_profondo", word="devo", release_syl=False, amp=v_amp(0.138), ensemble="blend", blend_ratio=0.55, vibrato=False, release=1.4)

    # Sec 3: Ascensus ad Logon (Bars 41–44: ascending 1.5-beat overtone pyramid)
    goto(164.00)
    sing_voice(A_P2, 10.45, voice="basso_profondo", vowel=[(0.0, "oo"), (3.5, "oh"), (7.2, "ah")], release_syl=False, amp=v_tutti(0.138), ensemble="choir", vibrato=False, connect=False, attack=0.65, release=0.55)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(176.01)
    sing_voice(D_P4, 8.0, voice="basso_profondo", word="gloria", release_syl=False, amp=v_tutti(0.114), ensemble="choir", vibrato=True, attack=0.45)
    sing_voice(D_P3, 4.0, voice="basso_profondo", syllable="sah", amp=v_tutti(0.124), ensemble="choir", vibrato=True)
    sing_voice(D_P4, 7.99, voice="basso_profondo", word="sanctus", release_syl="oos", amp=v_tutti(0.154), ensemble="choir", vibrato=True, release=1.6)
    goto(196.0)
    sing_voice(D_P4, 12.0, voice="basso_profondo", vowel=[(0.0, "oo"), (3.2, "oh"), (6.5, "ah")], amp=v_amp(0.132), ensemble="blend", blend_ratio=0.52, straight_tone=True, vibrato=False, connect=False, attack=1.0, release=1.2)
    goto(208.02)
    sing_voice(D_P3, 9.95, voice="basso_profondo", word="oratsio", release_syl="oom", amp=v_amp(0.134), ensemble="blend", blend_ratio=0.45, vibrato=False, attack=0.6, release=1.2)
    goto(218.02)  # Slide 4b positive organ
    play_organ(glide_curve(51.0, D_P4, hold_beats=2.5, glide_beats=2.0, total_beats=10.0, steps=12), dur=10.0, amp=0.118, stop="positive", pan=+0.04, attack=0.45, release=1.0, advance=True)
    goto(228.05)  # Bar 58 flute-organ/voice weave
    play_organ(D_P4, dur=6.2, amp=[(0.0, 0.104), (2.0, 0.092), (4.5, 0.030), (6.2, 0.002)], stop="flute", pan=+0.04, attack=0.7, release=0.85, advance=False)
    goto(229.80)
    sing_voice(D_P4, 2.70, voice="basso_profondo", vowel="oo", amp=v_amp(0.082), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=1.9, release=1.2)

    # Sec 5: Epilogos (Bars 59–63)
    goto(232.58)
    sing_voice(D_P4, 9.5, voice="basso_profondo", vowel=[(0.0, "oo"), (4.2, "mm")], amp=v_amp(0.098), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.1, release=1.4)
    sing_voice(D_P4, 9.4, voice="basso_profondo", vowel="mm", amp=v_amp(0.092), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.4, release=3.2)


# --- 10. Choir — Bass 1 (South Low Voice, pan = +0.22) ---
def choir_bass1_thread():
    # Sec 1: Prologos (Bars 1–20)
    goto(16.03)
    sing_voice(D_P4, 6.0, voice="bass_1", vowel="mm", target_vowel="ooh", amp=v_amp(0.116), ensemble="solo", vibrato=False, connect=False, attack=1.2)
    sing_voice(D_P6, 5.94, voice="bass_1", vowel="ooh", amp=v_amp(0.120), ensemble="solo", vibrato=False, release=1.0)
    goto(27.97)
    sing_voice(D_P6, 12.35, voice="bass_1", soloist="tenor_2", vowel=[(0.0, "oo"), (2.6, "oh"), (4.6, "ah")], amp=v_amp(0.124), ensemble="blend", blend_ratio=0.38, straight_tone=True, vibrato=False, connect=True, attack=0.35, release=1.8)
    goto(48.03)
    sing_voice(D_P6, 4.5, voice="bass_1", soloist="tenor_2", word="adoramus", release_syl=False, amp=v_amp(0.122), ensemble="solo", vibrato=False, connect=False)
    sing_voice(D_P5, 4.5, voice="bass_1", soloist="tenor_2", vowel="oo", target_vowel="oh", amp=v_amp(0.122), ensemble="solo", vibrato=False, connect=True)
    sing_voice(D_P4, 4.9, voice="bass_1", word="amen", release_syl="en", amp=v_amp(0.122), ensemble="solo", vibrato=False)
    goto(62.08)
    sing_voice(D_P6, 15.4, voice="bass_1", soloist="tenor_2", vowel=[(0.0, "oh"), (5.5, "oo"), (10.8, "mm")], amp=v_amp(0.122), ensemble="solo", straight_tone=True, vibrato=False, connect=False, release=1.3)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(98.52)
    sing_voice(D_P6, 1.5, voice="bass_1", syllable="kay", amp=v_amp(0.126), ensemble="choir", vibrato=False, connect=False, attack=0.4)
    sing_voice(G_P4, 2.5, voice="bass_1", word="kyria", release_syl=False, amp=v_amp(0.128), ensemble="blend", blend_ratio=0.50, vibrato=False, release=0.7)
    goto(103.02)
    sing_voice(G_P4, 5.5, voice="bass_1", soloist="tenor_2", word="adoramus", release_syl="oos", amp=v_amp(0.128), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=0.7, release=1.0)
    goto(114.52)  # Stretto fugato entry 2
    sing_voice(G_P4, 1.75, voice="bass_1", soloist="tenor_1", word="raduisya", start_s="0.0s", finish_s="1.68s", release_syl=False, amp=v_amp(0.130), ensemble="solo", vibrato=False, legato=0.96, connect=False)
    sing_voice(G_P5, 1.75, voice="bass_1", soloist="tenor_1", word="raduisya", start_s="1.66s", release_syl=False, amp=v_amp(0.130), ensemble="solo", vibrato=False, legato=0.96)
    for n_f, d_f, vow_f in ((G_P6, 2.0, "ah"), (G_P7, 2.0, "eh"), (G_P6, 1.75, "ah"), (G_P5, 1.75, "oh")):
        sing_voice(n_f, d_f, voice="bass_1", soloist="tenor_1", vowel=vow_f, amp=v_amp(0.130), ensemble="solo", vibrato=False, legato=0.96, connect=True)
    sing_voice(G_P4, 2.3, voice="bass_1", soloist="tenor_1", word="gospodt", start_s="0.32s", release_syl="odt", amp=v_amp(0.130), ensemble="solo", vibrato=False, legato=0.95)
    goto(133.52)
    sing_voice(BB_P6, 2.8, voice="bass_1", soloist="tenor_2", word="oratsio", start_s="0.65s", release_syl=False, amp=v_amp(0.132), ensemble="solo", vibrato=False, connect=False)
    sing_voice(BB_P8, 2.7, voice="bass_1", soloist="tenor_2", vowel="oh", target_vowel="ah", amp=v_amp(0.132), ensemble="solo", vibrato=False, connect=True)
    sing_voice(BB_P8, 2.8, voice="bass_1", soloist="tenor_2", word="adoramus", start_s="0.68s", release_syl="oos", amp=v_amp(0.132), ensemble="solo", vibrato=False, release=0.9)
    goto(144.08)
    sing_voice(A_P4, 3.05, voice="bass_1", word="sanctus", release_syl="oos", amp=v_amp(0.082), ensemble="blend", blend_ratio=0.62, vibrato=True, connect=False, attack=0.45, release=0.75)
    goto(148.08)  # Slide 3: 54.0 -> D_P5
    sing_voice(glide_curve(54.0, D_P5, hold_beats=1.8, glide_beats=1.8, total_beats=11.75, steps=12), 11.75, voice="bass_1", soloist="tenor_2", vowel=[(0.0, "oo"), (2.0, "oh"), (3.8, "ah")], release_syl=False, amp=v_amp(0.138), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=0.45, release=1.4)

    # Sec 3: Ascensus ad Logon (Bars 41–44)
    goto(165.50)
    sing_voice(A_P3, 8.95, voice="bass_1", vowel=[(0.0, "oo"), (2.8, "oh"), (5.8, "ah")], release_syl=False, amp=v_tutti(0.136), ensemble="choir", vibrato=False, connect=False, attack=0.60, release=0.55)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(176.03)
    sing_voice(D_P3, 8.0, voice="bass_1", word="gloria", release_syl=False, amp=v_tutti(0.108), ensemble="choir", vibrato=True, attack=0.45)
    sing_voice(D_P5, 4.60, voice="bass_1", word="gloria", release_syl=False, amp=v_tutti(0.128), ensemble="choir", vibrato=True, release=0.35)
    goto(189.02)
    sing_syllables("bass_1", ((D_P8, 2.0, "ah", None), (D_P6, 2.0, "men", None), (D_P7, 2.0, "eh", None), (D_P4, 1.6, "ees", "ees")), amp=v_tutti(0.144), vibrato=True, release_end=0.55)
    goto(201.02)  # Slide 4a: 48.0 -> D_P7_LO
    sing_voice(glide_curve(48.0, D_P7_LO, hold_beats=2.0, glide_beats=1.3, total_beats=8.9, steps=12), 8.9, voice="bass_1", vowel=[(0.0, "oo"), (2.2, "oh"), (3.8, "ah")], amp=v_amp(0.132), ensemble="blend", blend_ratio=0.52, straight_tone=True, vibrato=False, connect=False, attack=0.8, release=1.1)
    goto(210.02)
    sing_syllables("bass_1", ((D_P5, 2.5, "kay", None), (D_P6, 2.5, "rees", None), (D_P7, 2.95, "voh", "oos")), amp=v_amp(0.134), release_end=1.1)
    goto(218.04)  # Slide 4b positive organ
    play_organ(glide_curve(54.0, D_P5, hold_beats=2.2, glide_beats=1.8, total_beats=9.9, steps=12), dur=9.9, amp=0.118, stop="positive", pan=+0.22, attack=0.45, release=1.0, advance=True)
    goto(228.04)  # Bar 58 flute-organ/voice weave
    play_organ(D_P6, dur=6.0, amp=[(0.0, 0.096), (2.2, 0.082), (4.5, 0.028), (6.0, 0.002)], stop="flute", pan=+0.22, attack=0.7, release=0.85, advance=False)
    goto(230.48)
    sing_voice(D_P6, 2.0, voice="bass_1", soloist="tenor_2", vowel="oo", amp=v_amp(0.078), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=1.6, release=1.1)

    # Sec 5: Epilogos (Bars 59–63)
    goto(232.48)  # Slide 4c: 53.0 -> D_P5
    play_organ(glide_curve(53.0, D_P5, hold_beats=1.2, glide_beats=2.0, total_beats=6.8, steps=14), dur=6.8, amp=[(0.0, 0.084), (3.5, 0.032), (6.8, 0.002)], stop="flute", pan=+0.22, attack=0.75, release=0.85, advance=False)
    goto(232.53)
    sing_voice(glide_curve(53.0, D_P5, hold_beats=1.2, glide_beats=2.0, total_beats=8.2, steps=14), 8.2, voice="bass_1", soloist="tenor_2", vowel=[(0.0, "oo"), (3.8, "mm")], amp=v_amp(0.096), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.1, release=1.2)
    sing_voice(D_P6, 8.2, voice="bass_1", soloist="tenor_2", vowel="mm", amp=v_amp(0.088), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.2, release=2.8)


# --- 11. Choir — Tenor (North Inner Voice, pan = -0.22) ---
def choir_tenor_thread():
    # Sec 1: Prologos (Bars 1–20)
    goto(20.02)
    sing_voice(D_P6, 7.9, voice="tenor", vowel="mm", target_vowel="ooh", amp=v_amp(0.118), ensemble="solo", vibrato=False, connect=False, attack=1.1)
    goto(28.05)  # Slide 1: 54.0 -> D_P5
    sing_voice(glide_curve(54.0, D_P5, hold_beats=2.2, glide_beats=1.6, total_beats=12.0, steps=12), 12.0, voice="tenor", soloist="tenor_2", vowel="oo", target_vowel="ah", amp=v_amp(0.128), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=0.55, release=1.6)
    goto(42.02)
    sing_voice(D_P6, 4.0, voice="tenor", word="gospodt", release_syl="odt", amp=v_amp(0.122), ensemble="solo", vibrato=False, connect=False)
    sing_voice(D_P8, 4.0, voice="tenor", vowel="oh", target_vowel="ah", amp=v_amp(0.122), ensemble="solo", vibrato=False, connect=False)
    sing_voice(D_P7, 4.0, voice="tenor", vowel="ah", target_vowel="oh", amp=v_amp(0.122), ensemble="solo", vibrato=False, connect=True)
    sing_voice(D_P6, 4.0, voice="tenor", soloist="tenor_1", word="devo", release_syl=False, amp=v_amp(0.122), ensemble="solo", vibrato=False)
    sing_voice(D_P8, 3.9, voice="tenor", soloist="tenor_1", vowel="oh", release_syl="oom", amp=v_amp(0.122), ensemble="solo", vibrato=False, connect=True)
    goto(62.09)
    sing_voice(D_P8, 15.35, voice="tenor", soloist="tenor_2", vowel=[(0.0, "oh"), (5.5, "oo"), (10.8, "mm")], amp=v_amp(0.122), ensemble="solo", straight_tone=True, vibrato=False, connect=False, release=1.3)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(96.02)
    sing_voice(D_P8, 3.0, voice="tenor", syllable="oh", amp=v_amp(0.126), ensemble="choir", vibrato=False, connect=False, attack=0.5)
    sing_voice(D_P6, 2.8, voice="tenor", syllable="voh", release_syl="oos", amp=v_amp(0.124), ensemble="choir", vibrato=False, release=0.8)
    goto(103.04)  # Slide 2b: 65.0 -> G_P7
    sing_voice(glide_curve(65.0, G_P7, hold_beats=1.8, glide_beats=1.4, total_beats=5.5, steps=12), 5.5, voice="tenor", soloist="tenor_1", vowel=[(0.0, "oo"), (2.0, "oh"), (3.5, "ah")], amp=v_amp(0.128), ensemble="solo", straight_tone=False, vibrato=[(0.0, 0.0), (3.2, 0.0), (5.5, 0.12)], connect=False, attack=0.7, release=1.0)
    goto(112.0)  # Stretto fugato leader + 3-note tail
    sing_voice(G_P6, 1.75, voice="tenor", soloist="tenor_1", word="bogoroditse", start_s="0.0s", finish_s="1.72s", release_syl=False, amp=v_amp(0.132), ensemble="solo", vibrato=False, legato=0.96, connect=False)
    sing_voice(G_P7, 1.75, voice="tenor", soloist="tenor_1", word="bogoroditse", start_s="1.70s", release_syl=False, amp=v_amp(0.132), ensemble="solo", vibrato=False, legato=0.96)
    for n_f, d_f, vow_f in ((G_P8, 2.0, "eh"), (G_P9, 2.0, "ah"), (G_P8, 1.75, "oh"), (G_P7, 1.75, "oo")):
        sing_voice(n_f, d_f, voice="tenor", soloist="tenor_1", vowel=vow_f, amp=v_amp(0.132), ensemble="solo", vibrato=False, legato=0.96, connect=True)
    sing_voice(G_P5, 3.0, voice="tenor", soloist="tenor_1", word="devo", release_syl=False, amp=v_amp(0.134), ensemble="solo", vibrato=False, legato=0.95)
    sing_voice(G_P6, 1.5, voice="tenor", soloist="tenor_1", vowel="eh", amp=v_amp(0.130), ensemble="solo", vibrato=False, legato=0.96, connect=True)
    sing_voice(G_P4, 4.0, voice="tenor", soloist="tenor_1", vowel="oh", target_vowel="ah", release_syl="oom", amp=v_amp(0.130), ensemble="solo", vibrato=[(0.0, 0.0), (2.0, 0.0), (4.0, 0.16)], legato=0.96, connect=True, release=0.7)
    goto(132.03)
    sing_voice(BB_P8, 2.5, voice="tenor", soloist="tenor_1", word="gospodt", release_syl=False, amp=v_amp(0.132), ensemble="solo", vibrato=False, connect=False)
    sing_voice(BB_P9, 2.5, voice="tenor", soloist="tenor_1", vowel="oh", target_vowel="ah", amp=v_amp(0.132), ensemble="solo", vibrato=False, connect=True)
    sing_voice(BB_P10, 2.4, voice="tenor", soloist="tenor_1", word="raduisya", start_s="0.72s", release_syl=False, amp=v_amp(0.132), ensemble="blend", blend_ratio=0.40, vibrato=False)
    sing_voice(D_P8, 2.4, voice="tenor", soloist="tenor_1", vowel="ah", target_vowel="oh", release_syl="oom", amp=v_amp(0.132), ensemble="blend", blend_ratio=0.44, vibrato=False, connect=True, release=0.85)
    goto(144.04)
    sing_voice(A_P5, 3.05, voice="tenor", word="sanctus", release_syl="oos", amp=v_amp(0.082), ensemble="blend", blend_ratio=0.62, vibrato=True, connect=False, attack=0.45, release=0.75)
    goto(148.05)  # Slide 3: 61.0 -> A_P5
    sing_voice(glide_curve(61.0, A_P5, hold_beats=1.8, glide_beats=1.8, total_beats=11.8, steps=12), 11.8, voice="tenor", soloist="tenor_2", vowel=[(0.0, "oo"), (2.0, "oh"), (3.8, "ah")], amp=v_amp(0.138), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=0.45, release=1.4)

    # Sec 3: Ascensus ad Logon (Bars 41–44)
    goto(167.00)
    sing_voice(A_P5, 7.45, voice="tenor", vowel=[(0.0, "oo"), (2.2, "oh"), (4.5, "ah")], release_syl=False, amp=v_tutti(0.138), ensemble="choir", vibrato=False, connect=False, attack=0.55, release=0.55)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(176.036)
    sing_voice(D_P6, 8.0, voice="tenor", word="gloria", release_syl=False, amp=v_tutti(0.106), ensemble="choir", vibrato=True, attack=0.45)
    sing_voice(D_P5, 3.60, voice="tenor", word="gloria", release_syl=False, amp=v_tutti(0.124), ensemble="choir", vibrato=True, release=0.35)
    goto(188.02)
    sing_syllables("tenor", ((D_P8, 2.0, "ah", None), (D_P6, 2.0, "men", None), (D_P7, 2.0, "eh", None), (D_P4, 1.85, "ees", "ees")), amp=v_tutti(0.142), vibrato=True, release_end=0.55)
    goto(196.02)
    sing_voice(D_P6, 12.9, voice="tenor", soloist="tenor_2", vowel=[(0.0, "oo"), (3.2, "oh"), (6.5, "ah")], amp=v_amp(0.130), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=1.0, release=1.2)
    goto(209.02)
    sing_syllables("tenor", ((D_P6, 3.0, "ah", None), (D_P7, 3.0, "ee", None), (D_P8, 2.95, "oh", "en")), amp=v_amp(0.134), release_end=1.1)
    goto(218.03)  # Slide 4b positive organ
    play_organ(glide_curve(64.0, D_P9, hold_beats=2.0, glide_beats=1.6, total_beats=9.9, steps=12), dur=9.9, amp=0.116, stop="positive", pan=-0.22, attack=0.45, release=1.0, advance=True)
    goto(228.04)  # Bar 58 flute-organ/voice weave
    play_organ(D_P8, dur=5.8, amp=[(0.0, 0.094), (2.2, 0.078), (4.4, 0.026), (5.8, 0.002)], stop="flute", pan=-0.22, attack=0.7, release=0.85, advance=False)
    goto(231.10)
    sing_voice(D_P8, 1.40, voice="tenor", soloist="tenor_1", vowel="oo", amp=v_amp(0.076), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=1.1, release=1.0)

    # Sec 5: Epilogos (Bars 59–63)
    goto(232.64)  # Slide 4c: 58.0 -> D_P6
    play_organ(glide_curve(58.0, D_P6, hold_beats=1.2, glide_beats=2.0, total_beats=6.8, steps=14), dur=6.8, amp=[(0.0, 0.082), (3.5, 0.030), (6.8, 0.002)], stop="flute", pan=-0.22, attack=0.75, release=0.85, advance=False)
    goto(232.69)
    sing_voice(glide_curve(58.0, D_P6, hold_beats=1.2, glide_beats=2.0, total_beats=8.4, steps=14), 8.4, voice="tenor", soloist="tenor_2", vowel=[(0.0, "oo"), (4.0, "mm")], amp=v_amp(0.096), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.1, release=1.2)
    sing_voice(D_P8, 8.3, voice="tenor", soloist="tenor_1", vowel=[(0.0, "oo"), (3.2, "mm")], amp=v_amp(0.092), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.2, release=2.8)


# --- 12. Choir — Alto (Center Inner Voice, pan = -0.06) ---
def choir_alto_thread():
    # Sec 1: Prologos (Bars 1–20)
    goto(22.02)
    sing_voice(D_P8, 5.9, voice="alto", vowel="mm", target_vowel="ooh", amp=v_amp(0.118), ensemble="solo", vibrato=False, connect=False, attack=1.0)
    goto(28.18)  # Slide 1: 66.0 -> D_P10
    sing_voice(glide_curve(66.0, D_P10, hold_beats=2.2, glide_beats=1.6, total_beats=11.8, steps=12), 11.8, voice="alto", vowel="oo", target_vowel="ah", amp=v_amp(0.128), ensemble="blend", blend_ratio=0.38, straight_tone=True, vibrato=False, connect=False, attack=0.55, release=1.4)
    goto(40.02)
    sing_voice(D_P8, 4.0, voice="alto", vowel="ooh", amp=v_amp(0.124), ensemble="solo", vibrato=False, connect=False, attack=0.45)
    sing_voice(D_P9, 4.0, voice="alto", vowel="ooh", target_vowel="a", amp=v_amp(0.124), ensemble="solo", vibrato=False, connect=True)
    sing_voice(D_P10, 4.5, voice="alto", word="oratsio", release_syl=False, amp=v_amp(0.124), ensemble="solo", vibrato=False)
    sing_voice(D_P12, 4.5, voice="alto", vowel="oh", target_vowel="ah", amp=v_amp(0.124), ensemble="solo", vibrato=[(0.0, 0.0), (2.0, 0.0), (4.5, 0.14)], connect=True)
    sing_voice(D_P10, 4.8, voice="alto", vowel="oh", target_vowel="oo", release_syl="oom", amp=v_amp(0.124), ensemble="solo", vibrato=False, connect=True)
    goto(62.004)
    sing_voice(D_P10, 15.3, voice="alto", vowel="oo", target_vowel="mm", amp=v_amp(0.124), ensemble="solo", straight_tone=True, vibrato=False, connect=False, release=1.3)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(100.10)
    sing_voice(G_P6, 2.8, voice="alto", word="oratsio", start_s="0.85s", release_syl=False, amp=v_amp(0.126), ensemble="solo", vibrato=False, connect=False, attack=0.6)
    goto(103.0)  # Slide 2b: 65.0 -> G_P7
    sing_voice(glide_curve(65.0, G_P7, hold_beats=1.8, glide_beats=1.4, total_beats=5.6, steps=12), 5.6, voice="alto", vowel=[(0.0, "oh"), (2.0, "oo"), (3.6, "ah")], release_syl="in", amp=v_amp(0.130), ensemble="solo", straight_tone=True, vibrato=False, connect=True, release=1.0)
    goto(117.02)  # Stretto fugato entry 3
    sing_voice(G_P7, 1.6, voice="alto", word="oratsio", start_s="0.0s", finish_s="1.68s", release_syl=False, amp=v_amp(0.132), ensemble="solo", vibrato=(0.0, 0.12), legato=0.96, connect=False)
    sing_voice(G_P8, 1.6, voice="alto", word="oratsio", start_s="1.15s", release_syl=False, amp=v_amp(0.132), ensemble="solo", vibrato=(0.12, 0.22), legato=0.96)
    for n_f, d_f, vow_f, v_f in ((G_P9, 2.0, "oh", (0.22, 0.32)), (G_P10, 2.0, "ah", (0.32, 0.42)), (G_P9, 1.6, "eh", (0.40, 0.46))):
        sing_voice(n_f, d_f, voice="alto", vowel=vow_f, amp=v_amp(0.132), ensemble="solo", vibrato=v_f, legato=0.96, connect=True)
    sing_voice(G_P8, 2.0, voice="alto", word="amen", release_syl="en", amp=v_amp(0.132), ensemble="solo", vibrato=[(0.0, 0.42), (0.85, 0.0)], legato=0.95)
    goto(133.54)
    sing_voice(BB_P10, 2.8, voice="alto", word="kyria", release_syl=False, amp=v_amp(0.134), ensemble="solo", vibrato=False, connect=False)
    sing_voice(BB_P12, 2.7, voice="alto", vowel="ah", target_vowel="oh", amp=v_amp(0.134), ensemble="blend", blend_ratio=0.40, vibrato=[(0.0, 0.0), (1.0, 0.0), (2.7, 0.14)], connect=True)
    sing_voice(D_P9, 2.8, voice="alto", word="benedicte", start_s="0.82s", release_syl="ees", amp=v_amp(0.134), ensemble="blend", blend_ratio=0.45, vibrato=(0.14, 0.24), release=0.85)
    goto(144.06)
    sing_voice(A_P6, 3.05, voice="alto", word="sanctus", release_syl="oos", amp=v_amp(0.082), ensemble="blend", blend_ratio=0.62, vibrato=True, connect=False, attack=0.45, release=0.75)
    goto(148.18)  # Slide 3: 67.0 -> D_P11
    sing_voice(glide_curve(67.0, D_P11, hold_beats=1.8, glide_beats=1.8, total_beats=11.62, steps=14), 11.62, voice="alto", vowel="oo", target_vowel="ah", release_syl=False, amp=v_amp(0.140), ensemble="blend", blend_ratio=0.58, straight_tone=True, vibrato=False, connect=False, attack=0.45, release=0.8)

    # Sec 3: Ascensus ad Logon (Bars 41–44)
    goto(168.50)
    sing_voice(A_P7, 5.95, voice="alto", vowel=[(0.0, "oo"), (1.6, "oh"), (3.2, "ah")], release_syl=False, amp=v_tutti(0.140), ensemble="choir", vibrato=False, connect=False, attack=0.50, release=0.55)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(178.02)
    sing_voice(D_P8, 6.0, voice="alto", word="gloria", release_syl=False, amp=v_tutti(0.105), ensemble="choir", vibrato=True, attack=0.8)
    sing_voice(D_P10, 11.98, voice="alto", word="adoramus", release_syl="oos", amp=v_tutti(0.132), ensemble="choir", vibrato=True, release=1.8)
    goto(198.015)  # Slide 4a: 60.0 -> D_P7
    sing_voice(glide_curve(60.0, D_P7, hold_beats=2.5, glide_beats=1.2, total_beats=10.8, steps=12), 10.8, voice="alto", vowel=[(0.0, "oo"), (2.6, "oh"), (4.4, "ah")], amp=v_amp(0.138), ensemble="blend", blend_ratio=0.52, straight_tone=True, vibrato=False, connect=False, attack=0.8, release=1.2)
    goto(209.04)
    sing_voice(D_P8, 4.5, voice="alto", syllable="lah", amp=v_amp(0.134), ensemble="choir", vibrato=False, connect=False)
    sing_voice(D_P10, 4.4, voice="alto", syllable="goh", release_syl="oos", amp=v_amp(0.136), ensemble="choir", vibrato=False, connect=False, release=1.1)
    goto(218.01)  # Slide 4b positive organ
    play_organ(glide_curve(68.0, D_P11, hold_beats=2.0, glide_beats=1.8, total_beats=9.9, steps=14), dur=9.9, amp=0.120, stop="positive", pan=-0.06, attack=0.45, release=1.0, advance=True)
    goto(228.02)  # Bar 58 flute-organ/voice weave
    play_organ(D_P10, dur=5.6, amp=[(0.0, 0.098), (2.2, 0.082), (4.2, 0.026), (5.6, 0.002)], stop="flute", pan=-0.06, attack=0.6, release=0.85, advance=False)
    goto(231.45)
    sing_voice(D_P12, 1.0, voice="alto", vowel="oo", amp=v_amp(0.076), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=0.9, release=0.9)

    # Sec 5: Epilogos (Bars 59–63)
    goto(232.45)  # Slide 4c: 60.0 -> D_P7
    play_organ(glide_curve(60.0, D_P7, hold_beats=1.5, glide_beats=1.8, total_beats=6.6, steps=12), dur=6.6, amp=[(0.0, 0.084), (3.4, 0.030), (6.6, 0.002)], stop="flute", pan=-0.06, attack=0.7, release=0.85, advance=False)
    goto(232.49)
    sing_voice(glide_curve(60.0, D_P7, hold_beats=1.5, glide_beats=1.8, total_beats=8.5, steps=12), 8.5, voice="alto", vowel=[(0.0, "oo"), (4.2, "mm")], amp=v_amp(0.098), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.1, release=1.2)
    sing_voice(D_P12, 9.0, voice="alto", vowel=[(0.0, "oo"), (3.5, "mm")], amp=v_amp(0.094), ensemble="solo", straight_tone=True, vibrato=False, tie=True, attack=1.2, release=2.8)


# --- 13. Choir — Soprano 1 (North Crown Voice, pan = -0.42) ---
def choir_sop1_thread():
    # Sec 1: Prologos (Bars 1–20)
    goto(44.0)
    sing_voice(D_P12, 3.5, voice="soprano_1", vowel="oh", amp=v_amp(0.128), ensemble="solo", vibrato=False, connect=False)
    sing_voice(D_P14, 3.5, voice="soprano_1", vowel="ah", target_vowel="eh", amp=v_amp(0.128), ensemble="solo", vibrato=False, connect=True)
    sing_voice(D_P16, 4.0, voice="soprano_1", word="gloria", release_syl=False, amp=v_amp(0.128), ensemble="solo", vibrato=False)
    sing_voice(D_P14, 3.5, voice="soprano_1", vowel="ah", target_vowel="oh", amp=v_amp(0.128), ensemble="solo", vibrato=False, connect=True)
    sing_voice(D_P12, 3.4, voice="soprano_1", vowel="oh", release_syl="in", amp=v_amp(0.128), ensemble="solo", vibrato=False, connect=True)
    goto(62.0)  # Slide 2: 72.0 -> D_P15 -> D_P12
    sing_voice(glide_curve(72.0, D_P15, hold_beats=2.0, glide_beats=1.8, total_beats=9.0, steps=12), 9.0, voice="soprano_1", vowel="oo", target_vowel="eh", amp=v_amp(0.134), ensemble="blend", blend_ratio=0.42, straight_tone=True, vibrato=False, connect=False, attack=0.8, release=0.6)
    sing_voice(D_P12, 6.2, voice="soprano_1", vowel=[(0.0, "eh"), (2.4, "oh"), (4.3, "mm")], amp=v_amp(0.128), ensemble="solo", vibrato=False, connect=True, release=1.25)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(96.0)
    sing_voice(D_P12, 3.0, voice="soprano_1", syllable="lah", amp=v_amp(0.130), ensemble="choir", vibrato=False, connect=False, attack=0.5)
    sing_voice(D_P14, 2.8, voice="soprano_1", syllable="goh", release_syl="oos", amp=v_amp(0.132), ensemble="choir", vibrato=False, release=0.8)
    goto(121.5)  # Stretto fugato entry 5
    sing_voice(G_P9, 1.5, voice="soprano_1", soloist="soprano_1", word="oratsio", start_s="0.0s", finish_s="1.76s", release_syl=False, amp=v_amp(0.138), ensemble="solo", vibrato=(0.24, 0.38), legato=0.96, connect=False)
    sing_voice(G_P10, 1.5, voice="soprano_1", soloist="soprano_1", word="oratsio", start_s="1.75s", release_syl=False, amp=v_amp(0.138), ensemble="solo", vibrato=[(0.0, 0.38), (1.05, 0.50), (1.45, 0.0)], legato=0.96)
    for n_f, d_f, vow_f in ((G_P12, 1.75, "oh"), (D_P16, 1.75, "ah")):
        sing_voice(n_f, d_f, voice="soprano_1", vowel=vow_f, amp=v_amp(0.138), ensemble="solo", vibrato=False, legato=0.96, connect=True)
    sing_voice(BB_P15, 1.8, voice="soprano_1", soloist="soprano_1", word="amen", start_s="0.65s", release_syl="en", amp=v_amp(0.138), ensemble="solo", vibrato=False, legato=0.95, release=0.8)
    goto(136.0)
    sing_voice(BB_P12, 3.0, voice="soprano_1", word="gloria", release_syl=False, amp=v_amp(0.136), ensemble="blend", blend_ratio=0.45, vibrato=[(0.0, 0.0), (1.2, 0.0), (3.0, 0.20)], connect=False, attack=0.6)
    sing_voice(BB_P15, 2.85, voice="soprano_1", word="oratsio", start_s="1.05s", release_syl="oom", amp=v_amp(0.138), ensemble="blend", blend_ratio=0.48, vibrato=(0.20, 0.36), release=0.85)
    goto(144.0)
    sing_voice(A_P10, 3.1, voice="soprano_1", word="sanctus", release_syl="oos", amp=v_amp(0.086), ensemble="blend", blend_ratio=0.62, vibrato=True, connect=False, attack=0.45, release=0.75)
    goto(148.12)  # Slide 3: 73.0 -> D_P14
    sing_voice(glide_curve(73.0, D_P14, hold_beats=2.0, glide_beats=1.8, total_beats=11.68, steps=14), 11.68, voice="soprano_1", vowel="eh", target_vowel="oh", amp=v_amp(0.146), ensemble="blend", blend_ratio=0.58, straight_tone=True, vibrato=False, connect=False, attack=0.45, release=0.8)

    # Sec 3: Ascensus ad Logon (Bars 41–44)
    goto(171.50)
    sing_voice(A_P12, 2.95, voice="soprano_1", vowel=[(0.0, "oh"), (0.9, "ah")], release_syl=False, amp=v_tutti(0.148), ensemble="choir", vibrato=False, connect=False, attack=0.42, release=0.55)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(180.02)
    sing_voice(D_P14, 4.0, voice="soprano_1", word="gloria", release_syl=False, amp=v_tutti(0.114), ensemble="choir", vibrato=True, attack=0.8)
    sing_voice(D_P16, 3.60, voice="soprano_1", word="gloria", release_syl=False, amp=v_tutti(0.136), ensemble="choir", vibrato=True, release=0.35)
    goto(188.0)
    sing_syllables("soprano_1", ((D_P16, 2.0, "ah", None), (D_P12, 2.0, "men", None), (D_P14, 2.0, "eh", None), (D_P8, 1.9, "ees", "ees")), amp=v_tutti(0.152), vibrato=True, release_end=0.55)
    goto(198.0)  # Slide 4a: 72.0 -> D_P14
    sing_voice(glide_curve(72.0, D_P14, hold_beats=2.5, glide_beats=1.2, total_beats=10.8, steps=12), 10.8, voice="soprano_1", vowel=[(0.0, "oo"), (2.6, "oh"), (4.4, "ah")], amp=v_amp(0.152), ensemble="blend", blend_ratio=0.52, straight_tone=True, vibrato=False, connect=False, attack=0.8, release=1.2)
    goto(209.0)
    sing_syllables("soprano_1", ((D_P12, 3.0, "ah", None), (D_P14, 3.0, "ee", None), (D_P16, 2.9, "oh", "en")), amp=v_amp(0.144), release_end=1.1)
    goto(218.0)  # Slide 4b positive organ
    play_organ(glide_curve(73.0, D_P15, hold_beats=1.8, glide_beats=1.4, total_beats=5.0, steps=10), dur=5.0, amp=0.124, stop="positive", pan=-0.42, attack=0.45, release=0.45, advance=True)
    play_organ(glide_curve(D_P15, D_P14, hold_beats=0.8, glide_beats=1.5, total_beats=4.9, steps=10), dur=4.9, amp=0.122, stop="positive", pan=-0.42, attack=0.35, release=1.0, advance=True)
    goto(228.0)  # Bar 58 flute organ
    play_organ(D_P16, dur=5.2, amp=[(0.0, 0.104), (2.0, 0.086), (3.8, 0.028), (5.2, 0.002)], stop="flute", pan=-0.42, attack=0.5, release=0.85, advance=False)

    # Sec 5: Epilogos (Bars 59–63)
    goto(232.84)  # Slide 4c / Slide 5: 72.0 -> D_P14 -> D_P16
    play_organ(glide_curve(72.0, D_P14, hold_beats=2.2, glide_beats=1.9, total_beats=6.8, steps=14), dur=6.8, amp=[(0.0, 0.088), (3.6, 0.032), (6.8, 0.002)], stop="flute", pan=-0.42, attack=0.7, release=0.85, advance=False)
    goto(232.90)
    sing_voice(glide_curve(72.0, D_P14, hold_beats=2.2, glide_beats=1.9, total_beats=8.5, steps=14), 8.5, voice="soprano_1", vowel=[(0.0, "oh"), (3.2, "oo")], amp=v_amp(0.106), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=1.0, release=0.8)
    sing_voice(glide_curve(D_P14, D_P16, hold_beats=0.9, glide_beats=2.1, total_beats=10.1, steps=12), 10.1, voice="soprano_1", vowel=[(0.0, "oo"), (4.2, "mm")], amp=v_amp(0.100), ensemble="solo", straight_tone=True, vibrato=False, connect=True, release=3.0)


# --- 14. Choir — Soprano 2 (South Crown Voice, pan = +0.42) ---
def choir_sop2_thread():
    # Sec 1: Prologos (Bars 1–20)
    goto(46.0)
    sing_voice(D_P10, 3.5, voice="soprano_2", soloist="soprano_2", word="devo", release_syl=False, amp=v_amp(0.126), ensemble="solo", vibrato=False, connect=False)
    sing_voice(D_P12, 3.5, voice="soprano_2", vowel="oh", target_vowel="ah", amp=v_amp(0.126), ensemble="solo", vibrato=False, connect=True)
    sing_voice(D_P14, 4.0, voice="soprano_2", soloist="soprano_2", word="raduisya", release_syl=False, amp=v_amp(0.126), ensemble="solo", vibrato=False)
    sing_voice(D_P12, 4.8, voice="soprano_2", soloist="soprano_2", word="nashikh", release_syl="ihk", amp=v_amp(0.126), ensemble="solo", vibrato=False)
    goto(62.068)  # Slide 2: 72.0 -> D_P14 -> D_P12
    sing_voice(glide_curve(72.0, D_P14, hold_beats=2.0, glide_beats=1.8, total_beats=9.0, steps=12), 9.0, voice="soprano_2", vowel=[(0.0, "oh"), (2.2, "oo"), (4.2, "ah")], amp=v_amp(0.132), ensemble="blend", blend_ratio=0.42, straight_tone=True, vibrato=False, connect=False, attack=0.8, release=0.6)
    sing_voice(D_P12, 6.25, voice="soprano_2", vowel=[(0.0, "ah"), (2.4, "oo"), (4.3, "mm")], amp=v_amp(0.126), ensemble="solo", vibrato=False, connect=True, release=1.25)

    # Sec 2: Antiphonia & Fugato (Bars 21–40)
    goto(98.5)
    sing_voice(D_P12, 1.5, voice="soprano_2", syllable="kay", amp=v_amp(0.128), ensemble="choir", vibrato=False, connect=False, attack=0.4)
    sing_voice(G_P8, 2.8, voice="soprano_2", word="kyria", release_syl=False, amp=v_amp(0.130), ensemble="blend", blend_ratio=0.50, vibrato=False, release=0.8)
    goto(119.52)  # Stretto fugato entry 4
    sing_voice(G_P8, 1.5, voice="soprano_2", soloist="soprano_2", word="devo", start_s="0.0s", finish_s="1.68s", release_syl=False, amp=v_amp(0.136), ensemble="solo", vibrato=(0.12, 0.24), legato=0.96, connect=False)
    for n_f, d_f, vow_f, v_f in ((G_P9, 1.5, "oh", (0.24, 0.36)), (G_P10, 1.8, "ah", (0.36, 0.48)), (G_P12, 1.8, "eh", [(0.0, 0.46), (0.85, 0.20), (1.15, 0.0)]), (G_P10, 1.5, "oh", False)):
        sing_voice(n_f, d_f, voice="soprano_2", vowel=vow_f, amp=v_amp(0.136), ensemble="solo", vibrato=v_f, legato=0.96, connect=True)
    sing_voice(BB_P15, 1.7, voice="soprano_2", soloist="soprano_2", word="nashikh", start_s="0.68s", release_syl="ihk", amp=v_amp(0.136), ensemble="solo", vibrato=False, legato=0.95, release=0.8)
    goto(135.02)
    sing_voice(BB_P10, 3.4, voice="soprano_2", word="raduisya", release_syl=False, amp=v_amp(0.134), ensemble="blend", blend_ratio=0.42, vibrato=[(0.0, 0.0), (1.8, 0.0), (3.4, 0.14)], connect=False, attack=0.6)
    sing_voice(BB_P12, 3.4, voice="soprano_2", word="stoboyu", release_syl="oom", amp=v_amp(0.136), ensemble="blend", blend_ratio=0.46, vibrato=(0.14, 0.28), release=0.85)
    goto(144.14)
    sing_voice(A_P8, 3.0, voice="soprano_2", word="sanctus", release_syl="oos", amp=v_amp(0.084), ensemble="blend", blend_ratio=0.62, vibrato=True, connect=False, attack=0.45, release=0.75)
    goto(148.238)  # Slide 3: 67.0 -> A_P7
    sing_voice(glide_curve(67.0, A_P7, hold_beats=2.0, glide_beats=1.8, total_beats=11.6, steps=14), 11.6, voice="soprano_2", vowel="ah", target_vowel="oo", amp=v_amp(0.142), ensemble="blend", blend_ratio=0.58, straight_tone=True, vibrato=False, connect=False, attack=0.45, release=1.4)

    # Sec 3: Ascensus ad Logon (Bars 41–44)
    goto(170.00)
    sing_voice(A_P10, 4.45, voice="soprano_2", vowel=[(0.0, "oh"), (1.9, "ah")], release_syl=False, amp=v_tutti(0.144), ensemble="choir", vibrato=False, connect=False, attack=0.48, release=0.55)

    # Sec 4: Logos Climax & Evolitio (Bars 45–58)
    goto(178.05)
    sing_voice(D_P12, 6.0, voice="soprano_2", word="gloria", release_syl=False, amp=v_tutti(0.110), ensemble="choir", vibrato=True, attack=0.8)
    sing_voice(D_P14, 4.60, voice="soprano_2", word="gloria", release_syl=False, amp=v_tutti(0.128), ensemble="choir", vibrato=True, release=0.35)
    goto(189.0)
    sing_syllables("soprano_2", ((D_P16, 2.0, "ah", None), (D_P12, 2.0, "men", None), (D_P14, 2.0, "eh", None), (D_P8, 1.6, "ees", "ees")), amp=v_tutti(0.146), vibrato=True, release_end=0.55)
    goto(201.0)  # Slide 4a: 66.0 -> D_P10
    sing_voice(glide_curve(66.0, D_P10, hold_beats=2.0, glide_beats=1.3, total_beats=8.9, steps=12), 8.9, voice="soprano_2", vowel=[(0.0, "oo"), (2.2, "oh"), (3.8, "ah")], amp=v_amp(0.140), ensemble="blend", blend_ratio=0.52, straight_tone=True, vibrato=False, connect=False, attack=0.8, release=1.1)
    goto(210.0)
    sing_syllables("soprano_2", ((D_P14, 2.5, "kay", None), (D_P12, 2.5, "ree", None), (D_P10, 2.95, "voh", "oos")), amp=v_amp(0.140), release_end=1.1)
    goto(218.02)  # Slide 4b positive organ
    play_organ(glide_curve(71.0, D_P14, hold_beats=2.2, glide_beats=1.8, total_beats=9.9, steps=14), dur=9.9, amp=0.122, stop="positive", pan=+0.42, attack=0.45, release=1.0, advance=True)
    goto(228.05)  # Bar 58 flute organ
    play_organ(D_P12, dur=5.4, amp=[(0.0, 0.096), (2.2, 0.078), (4.0, 0.024), (5.4, 0.002)], stop="flute", pan=+0.42, attack=0.6, release=0.85, advance=False)

    # Sec 5: Epilogos (Bars 59–63)
    goto(233.20)  # Slide 4c -> Slide 5: 66.0 -> D_P10 then 72.0 -> D_P14
    play_organ(glide_curve(66.0, D_P10, hold_beats=1.6, glide_beats=1.9, total_beats=6.8, steps=14), dur=6.8, amp=[(0.0, 0.086), (3.5, 0.032), (6.8, 0.002)], stop="flute", pan=+0.42, attack=0.75, release=0.85, advance=False)
    goto(233.26)
    sing_voice(glide_curve(66.0, D_P10, hold_beats=1.6, glide_beats=1.9, total_beats=8.2, steps=14), 8.2, voice="soprano_2", vowel=[(0.0, "oo"), (4.0, "mm")], amp=v_amp(0.098), ensemble="solo", straight_tone=True, vibrato=False, connect=False, attack=1.1, release=0.8)
    sing_voice(glide_curve(72.0, D_P14, hold_beats=1.4, glide_beats=2.0, total_beats=8.6, steps=14), 8.6, voice="soprano_2", vowel=[(0.0, "oh"), (2.8, "oo"), (5.5, "mm")], amp=v_amp(0.096), ensemble="solo", straight_tone=True, vibrato=False, connect=True, release=2.8)


with run_track(WAV_PATH, midi=None, gain_db=4.4, length=TOTAL_BEATS, tail="keep", play_after=False):
    use_time_signature(4, 4)
    use_random_seed(101)
    with tempo_map(TEMPO_POINTS, curve="linear"):
        with (
            fx("compressor", threshold_db=-5.6, attack=0.002, release=0.08, limit=True, true_peak=True),
            bus(
                "temple", amp=TEMPLE_AMP_ARC, send=0.26,
                fx=[
                    fx("hpf", cutoff="180hz", slope=24),
                    fx("eq", low_shelf=-1.7, low_freq=220.0, mid_gain=0.45, mid_freq=1050.0, high_shelf=-2.4, high_freq=4800.0),
                    fx("reverb", room=TEMPLE_ROOM_ARC, damp=TEMPLE_DAMP_ARC, mix=1.0),
                    fx("level", amp=0.72),
                ],
            ),
            bus(
                "sanctuary_er", amp=SANCTUARY_ER_AMP_ARC, send=0.16,
                fx=[
                    fx("hpf", cutoff="230hz", slope=24),
                    fx("eq", low_shelf=-2.2, low_freq=260.0, mid_gain=1.05, mid_freq=1450.0, mid_q=0.85, high_shelf=-3.0, high_freq=4400.0),
                    fx("echo", phase=0.052, decay=0.16, mix=0.50),
                    fx("reverb", room=0.72, damp=0.40, mix=1.0),
                    fx("level", amp=0.42),
                ],
            ),
        ):
            use_dynamics(MACRO_DYNAMICS, curve="cosine")
            for name, fn in (
                ("sub_fundamental", sub_fundamental_thread),
                ("piano_1", piano_1_thread),
                ("piano_2", piano_2_thread),
                ("piano_res", piano_res_thread),
                ("mallets", mallets_thread),
                ("percussion", percussion_thread),
            ):
                in_thread(fn, name=name)
            with bus(
                "bronze_gallery",
                fx=fx("eq", low_shelf=-0.6, low_freq=200.0, mid_gain=-0.8, mid_freq=1850.0, mid_q=0.9, high_shelf=-2.2, high_freq=4600.0),
            ):
                for name, fn in (
                    ("bells", bells_thread),
                    ("bowls", bowls_thread),
                ):
                    in_thread(fn, name=name)
            with bus(
                "vocal_consort",
                fx=fx("eq", low_shelf=-0.8, low_freq=220.0, mid_gain=0.70, mid_freq=2200.0, mid_q=0.85, high_shelf=-1.1, high_freq=5500.0),
            ):
                for name, fn in (
                    ("choir_basso", choir_basso_thread),
                    ("choir_bass_1", choir_bass1_thread),
                    ("choir_tenor", choir_tenor_thread),
                    ("choir_alto", choir_alto_thread),
                    ("choir_soprano_1", choir_sop1_thread),
                    ("choir_soprano_2", choir_sop2_thread),
                ):
                    in_thread(fn, name=name)

            with section("prologos_ex_nihilo", bars=20): sleep(80.0)
            with section("antiphonia_et_fugato", bars=20): sleep(80.0)
            with section("ascensus_ad_logon", bars=4): sleep(16.0)
            with section("logos_climax_et_evolitio", bars=14): sleep(56.0)
            with section("epilogos_in_anamnesin", bars=5): sleep(20.0)
