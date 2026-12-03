"""Prélude Spectral No. 4 in A minor — "Lamento" (Lento doloroso).

Emotional signature: SADNESS.

Memorable elements:
  * THE GROUND: the base frequency itself descends every bar, A1 -> G1 -> F1 -> E1
    (ratios 1, 8/9, 4/5, 3/4) -- a lament bass made of shifting harmonic keys.
    The left hand rocks in a sighing 8th-note figure on partials 2-3-4-6-5-4-3-4
    of whichever fundamental is sounding.
  * THE SIGH: a falling three-note motif E-D-C sung on partials 10-9-8 of a second
    fundamental C1 (6/5 above A0 -- the minor third), heard in tandem with the ground.
    Over A it is A minor, over G a sixth, over F a major seventh, over E an aching
    augmented clash. It later climbs to 12-11-10 (with the plaintive 11th partial)
    and finally breaks into the cry 16-15-14-12.

Form (4/4, 48 bars, ~3:50):
  Intro (1-4)       ground alone, una corda
  A (5-16)          the sigh enters, rises in three sequences
  B (17-24)         Agitato: the ground doubles speed, sighs in octaves on each new key
  C (25-32)         Sotto voce: sigh in the cello register, tolling 16th-partial tear-bell
  D (33-40)         Disperato: A + C + E fundamentals in tandem, the cry in octaves
  Coda (41-48)      the ground once more; the last sigh never resolves
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spectral_piano import *  # noqa: E402,F403

# Harmonic keys
A = 55.0            # A1 home
G = A * 8 / 9       # G1
F = A * 4 / 5       # F1
E = A * 3 / 4       # E1
C = A * 3 / 5       # C1 (melodic minor-third series, 33 Hz)
D = A * 2 / 3       # D1
GROUND = [A, G, F, E]

SIGH = [(10, 1.5), (9, 0.5), (8, 1.5), (None, 0.5)]
SIGH_UP = [(12, 1.5), (11, 0.5), (10, 1.5), (None, 0.5)]
CRY = [(16, 1.0), (15, 0.5), (14, 0.5), (12, 1.5), (None, 0.5)]

S = marks([("intro", 16), ("A", 48), ("B", 32), ("C", 32), ("D", 32), ("coda", 32)])

PHRASES = (
    [(16, 50, 0.06, 0.20, 0.10)]
    + [(16, 52, 0.10, 0.16)] * 3
    + [(16, 66, 0.16, 0.10), (16, 72, 0.20, 0.26)]
    + [(16, 46, 0.06, 0.14, 0.10), (16, 48, 0.08, 0.22)]
    + [(16, 56, 0.14, 0.12), (16, 60, 0.12, 0.34)]
    + [(16, 46, 0.05, 0.18, 0.12), (16, 40, 0.03, 0.36)]
)


def lament_bar(f, amp=0.12, bass=0.22, una=False, beats=4.0, pat=None, swell=1.28):
    """Bass bell on beat 1 + the rocking spectral wave (2-3-4-6-5-4-3-4)."""
    wave_pat = [2, 3, 4, 6, 5, 4, 3, 4] if pat is None else pat
    piano_note(h(f, 1), amp=bass, dur=beats, pedal=beats + 0.16, accent=1.12, una=una)
    piano_note(h(f, 2), amp=bass * 0.42, dur=beats, pedal=beats + 0.16, una=una)
    sweep(hs(f, wave_pat), beats, a0=amp * 0.86, a1=amp * swell, tail=0.35, una=una,
          accent_every=4, rubato=0.14, surge=1.20)


# Subtle per-wave finger-weight & timing inflections for Section B's upper arpeggiated triads
_B_TRIAD_WEIGHTS = [
    (1.14, 0.94, 1.23, 0.91, 1.11),
    (1.10, 0.96, 1.20, 0.94, 1.14),
    (1.15, 0.91, 1.22, 0.95, 1.09),
    (1.11, 0.95, 1.25, 0.92, 1.13),
    (1.13, 0.95, 1.19, 0.95, 1.10),
    (1.15, 0.90, 1.23, 0.93, 1.12),
    (1.09, 0.96, 1.21, 0.95, 1.11),
    (1.12, 0.93, 1.24, 0.91, 1.14),
    (1.13, 0.92, 1.22, 0.93, 1.10),
    (1.09, 0.95, 1.19, 0.95, 1.13),
    (1.14, 0.90, 1.21, 0.94, 1.08),
    (1.10, 0.94, 1.24, 0.91, 1.12),
    (1.12, 0.94, 1.18, 0.96, 1.09),
    (1.14, 0.89, 1.22, 0.92, 1.11),
    (1.08, 0.95, 1.20, 0.94, 1.10),
    (1.11, 0.92, 1.23, 0.90, 1.13),
]
_B_CREST_TRIM = [
    0.000, -0.003, +0.002, -0.001, -0.004, +0.001, -0.002, +0.003,
    -0.002, -0.004, +0.001, -0.002, -0.003, +0.002, -0.003, +0.001,
]


def agitato_wave(freqs, beats, k, a0, a1, tail=1.8):
    """Section B arpeggio wave with slightly softened, organically varied upper triad keys."""
    n = len(freqs)
    peak_idx = 6
    rub = 0.22 + 0.025 * math.sin(k * 1.7 + 0.4)
    surge = 1.26 + 0.04 * math.cos(k * 1.3 + 0.2)
    settle = 0.34 + 0.025 * math.sin(k * 1.1)
    triad_w = _B_TRIAD_WEIGHTS[k % len(_B_TRIAD_WEIGHTS)]
    linger_shift = 0.035 * math.sin(k * 2.1 + 0.5)

    ws = []
    for i in range(n):
        p = i / float(n - 1)
        w = 1.0 - rub * 0.32 * math.sin(math.pi * p)
        if i == 0:
            w += rub * 0.36
        elif i == n - 1:
            w += rub * 0.22
        elif i == peak_idx - 1:
            w -= rub * 0.03 * linger_shift
        elif i == peak_idx:
            w += rub * (0.24 + 0.03 * linger_shift)
        elif i == peak_idx + 1:
            w += rub * 0.03 * linger_shift
        ws.append(max(0.45, w))
    tot = sum(ws)
    steps = [w / tot * beats for w in ws]

    el = 0.0
    for i, f in enumerate(freqs):
        if i <= peak_idx:
            up_p = i / float(peak_idx)
            a = a0 + (a1 - a0) * (up_p ** surge)
        else:
            dn_p = (i - peak_idx) / float(n - 1 - peak_idx)
            a_end = a0 + settle * (a1 - a0)
            a = a1 - (a1 - a_end) * (dn_p ** 1.15)

        if 4 <= i <= 8:
            acc = triad_w[i - 4]
            a *= 0.96
        elif i in (3, 9):
            acc = 0.93 + 0.015 * math.cos(k * 1.9 + i)
            a *= 0.97 if f >= 240.0 else 1.0
        elif i == 0:
            acc = 1.21 + 0.02 * math.sin(k * 1.5)
        elif i == n - 1:
            acc = 1.09 + 0.02 * math.cos(k * 1.4)
        else:
            acc = 0.94

        st = steps[i]
        rem_in_sweep = max(0.05, beats - el)
        t = rem_in_sweep + max(float(tail), 2.2)
        piano_note(f, amp=a, dur=st, pedal=t, accent=acc, rich=(st >= 0.16), in_sweep=True)
        sleep(st)
        el += st


def tandem_wave(fundamentals, partials):
    """Sorted, deduplicated harmonic frequencies across tandem fundamentals."""
    raw = sorted(h(x, n) for x in fundamentals for n in partials)
    out = []
    for f in raw:
        if not out or abs(f - out[-1]) > 2.0:
            out.append(f)
    return out


def disperato_bass(freqs, amp=0.30, dur=1.0, pedal=4.12, roll=0.055, accent=1.26):
    """Section D foundational bass hit with dramatic weight on the lowest fundamentals."""
    notes = sorted(float(f) for f in freqs)
    n = len(notes)
    per = amp / (n ** 0.68)
    step = min(roll, dur * 0.42) / (n - 1) if (n > 1 and roll > 0) else 0.0
    el = 0.0
    for i, f in enumerate(notes):
        if i == 0:
            w, acc = 1.56, accent * 1.12
        elif i < n - 1:
            w, acc = (1.14 if i == 1 else 1.05), accent * (1.02 if i == 1 else 0.98)
        else:
            w, acc = 1.28, accent * 1.02
        piano_note(
            f,
            amp=per * w,
            dur=max(0.05, dur - el),
            pedal=max(0.0, pedal - el) if pedal > 0 else 0.0,
            accent=acc,
            rich=True,
        )
        if step > 0 and i < n - 1:
            sleep(step)
            el += step
    sleep(max(0.0, dur - el))


def sigh(cells, mel_f0, under_f0, amp, una=False, mult=1, octave=False, pedal=1.9, inner_scale=0.26):
    """Melody over a soft inner voice (partial 6 of the current ground)."""
    total_beats = sum(float(d) for _, d in cells)
    first_p = next((p for p, _ in cells if p is not None), None)
    if under_f0 is not None and first_p is not None and inner_scale > 0:
        top0 = h(mel_f0, first_p * mult)
        inner = h(under_f0, 6)
        if abs(top0 - inner) > 6.0 and (not octave or abs(top0 / 2.0 - inner) > 6.0):
            piano_note(inner, amp=amp * inner_scale, dur=min(2.0, total_beats * 0.65),
                       pedal=total_beats * 0.85, accent=0.82, una=una)
    ev = []
    for i, (p, d) in enumerate(cells):
        if p is None:
            ev.append((None, d, 0))
            continue
        top = h(mel_f0, p * mult)
        notes = [top / 2.0, top] if octave else top
        a = amp * (1.0 if i == 0 else 0.86 if d < 1.0 else 0.92)
        ev.append((notes, d, a, 1.12 if i == 0 else 0.98))
    line(ev, pedal=pedal, una=una)


# Explicit phrase-and-harmony damper-pedal plan: (fundamentals, beats, amp[, clears_to_dry_after])
PEDAL_PLAN = (
    # Intro (0-16): solitary una corda ground, one harmonic key per bar
    [(g, 4, 0.045) for g in GROUND]
    # A (16-64): three 4-bar sequences of the sigh over the descending ground (subtle halo)
    + [(g, 4, 0.046) for g in GROUND]
    + [(g, 4, 0.049) for g in GROUND]
    + [(A, 4, 0.052), (G, 4, 0.052), (F, 4, 0.052), (E, 4, 0.048)]
    # B (64-96): Agitato -- ground at double speed (2 beats per harmonic key), clears before C
    + [(GROUND[k % 4], 2, 0.064 + 0.001 * k, k == 15) for k in range(16)]
    # C (96-128): Sotto voce -- una corda cello sighs & tear-bell, clears before D
    + [([A, C], 8, 0.048), ([F, C], 8, 0.048), ([A, C], 8, 0.048), ([F, C], 8, 0.048, True)]
    # D (128-160): Disperato -- 3-series tandem waves, dry martellato collapse (152-156), receding E-A
    + [
        ([A, C, E], 4, 0.062), ([A, C, E], 4, 0.065),
        ([F, C, A], 4, 0.064), ([F, C, A], 4, 0.067),
        ([D, F, A], 4, 0.067), ([D, F, A], 4, 0.064, True),
        (None, 4, 0.0, True),
        ([E, A], 4, 0.062, True),
    ]
    # Coda (160-192): una corda ground fading into the unresolved sigh and final A bell
    + [(GROUND[k % 4], 4, 0.046 - 0.001 * k) for k in range(7)]
    + [(A, 4, 0.045)]
)
set_pedal_plan(PEDAL_PLAN, coda_beat=160.0)


with run_track("render/4-lamento.wav", play_after=False, midi="render/4-lamento.mid", gain_db=4.3):
    use_time_signature(4)
    use_bpm(50)
    use_tempo_map(rubato_map(PHRASES), curve="cosine")

    with tone(), hall(send=0.28, room=0.86):

        @in_thread(name="piano_pedal")
        def pedal_thread():
            pedal_part(PEDAL_PLAN)
            goto(S["_end"][0])

        @in_thread(name="piano_lh")
        def left_hand():
            # Intro + A: the ground, one fundamental per bar (softly supporting RH in A)
            for k in range(16):
                g = GROUND[k % 4]
                if k < 4:
                    lament_bar(g, amp=0.112, bass=0.19, una=True)
                else:
                    seq = (k - 4) // 4
                    lament_bar(g, amp=0.084 + 0.007 * seq, bass=0.165 + 0.010 * seq,
                               una=False, swell=1.02)
            goto(S["B"][0])

            # B: Agitato -- ground at double speed, sweeping two-octave spectral waves
            for k in range(16):
                g = GROUND[k % 4]
                piano_note(h(g, 1), amp=0.23 + 0.003 * k, dur=2.0, pedal=2.12, accent=1.20)
                pat = (
                    [2, 3, 4, 5, 6, 8, 10, 8, 6, 5, 4, 3]
                    if k < 8
                    else [2, 3, 4, 6, 8, 10, 12, 10, 8, 6, 4, 3]
                )
                agitato_wave(
                    hs(g, pat),
                    2.0,
                    k=k,
                    a0=0.145 + 0.0049 * k,
                    a1=0.214 + 0.0058 * k + _B_CREST_TRIM[k],
                    tail=1.8,
                )
            goto(S["C"][0])

            # C: Sotto voce -- the sigh moves into the cello register (C-series partials 5-4)
            for rep in range(2):
                for f_low in (A, F):
                    piano_note(h(f_low, 1), amp=0.17, dur=8, pedal=8.12, una=True)
                    piano_note(h(f_low, 2), amp=0.10, dur=8, pedal=8.12, una=True)
                    sweep(hs(f_low, [3, 4, 6]) + hs(C, [5, 6]) + hs(f_low, [4]), 2.0,
                          a0=0.095, a1=0.135, tail=2.0, una=True, rubato=0.20)
                    line(motif([(10, 1.5), (9, 0.5), (8, 1.75), (None, 0.25)], C / 2, amp=0.22),
                         pedal=1.8, una=True)
                    sweep(hs(f_low, [3, 4, 5, 6, 8, 6, 4]), 2.0,
                          a0=0.095, a1=0.14, tail=1.6, una=True, rubato=0.22)
            goto(S["D"][0])

            # D: Disperato -- three fundamentals in tandem, supporting the RH octave cries
            for idx, tandem in enumerate(([A, C, E], [F, C, A], [D, F, A])):
                disperato_bass(
                    [h(x, 1) for x in tandem] + [h(tandem[0], 2)],
                    amp=0.295 + 0.008 * idx,
                    dur=1.0,
                    pedal=4.12,
                    roll=0.055,
                    accent=1.25 + 0.02 * idx,
                )
                w1 = tandem_wave(tandem, (2, 3, 4, 6))
                sweep(w1 + w1[-2:1:-1], 3.0, a0=0.145, a1=0.195, tail=2.4, rubato=0.24, surge=1.25)
                disperato_bass(
                    [h(x, 2) for x in tandem],
                    amp=0.232 + 0.006 * idx,
                    dur=1.0,
                    pedal=4.12,
                    roll=0.04,
                    accent=1.19 + 0.02 * idx,
                )
                w2 = tandem_wave(tandem, (3, 4, 5, 6, 8))
                a1_w2 = 0.165 if idx == 2 else 0.21
                sweep(w2 + w2[-2:2:-1], 3.0, a0=0.15, a1=a1_w2, tail=2.4, rubato=0.24, surge=1.25)
            # Bar 39 (152-156): dry martellato collapse stabs with RH, then 1-beat stark silence
            for k in range(3):
                chord([h(E, 1), h(A, 1), h(E, 2), h(A, 2)], amp=0.33 - 0.05 * k, dur=0.75,
                      accent=1.28, pedal=0)
                sleep(0.25)
            sleep(1.0)
            # Bar 40 (156-160): receding E-A spectral wave dissolving into the Coda
            chord([h(E, 1), h(A, 1), h(E, 2)], amp=0.25, dur=1.0, pedal=4.0, roll=0.06, accent=1.16)
            w_ea = tandem_wave([E, A], (2, 3, 4, 5, 6, 8))
            sweep(w_ea + w_ea[-2:1:-1], 3.0, a0=0.21, a1=0.12, tail=2.0, rubato=0.26)
            goto(S["coda"][0])

            # Coda: the ground, fading; final bar hangs on E then A
            for k in range(7):
                g = GROUND[k % 4]
                lament_bar(g, amp=0.098 - 0.005 * k, bass=0.19 - 0.011 * k, una=True)
            chord(hs(A, [1, 2, 3]), amp=0.17, dur=4.0, pedal=9.0, roll=0.30, una=True)
            goto(S["_end"][0])

        @in_thread(name="piano_rh")
        def right_hand():
            goto(S["A"][0])
            # A: three four-bar sequences of the sigh over the ground (main melodic driver)
            for k, g in enumerate(GROUND):
                sigh(SIGH, C, g, amp=0.26 + 0.01 * k)
            for k, g in enumerate(GROUND):
                sigh(SIGH_UP, C, g, amp=0.29 + 0.01 * k)
            for k, g in enumerate(GROUND):
                sigh(CRY if k < 3 else SIGH, C, g, amp=0.32 if k < 3 else 0.26)
            goto(S["B"][0])

            # B: compressed sighs in octaves, each on the minor-third series of the new key
            for k in range(16):
                g = GROUND[k % 4]
                mel = g * 6 / 5 / 2
                cells = (
                    [(10, 0.75), (9, 0.25), (8, 0.82), (None, 0.18)]
                    if k % 4 != 3
                    else [(12, 0.5), (11, 0.5), (10, 0.82), (None, 0.18)]
                )
                sigh(cells, mel, g, amp=0.205 + 0.0055 * k, octave=(k >= 8), pedal=1.0)
            goto(S["C"][0])

            # C: tolling tear-bell on A4 (16th partial of A0 series = 8 * A) with high sighs
            for rep in range(4):
                for b in range(4):
                    piano_note(h(A, 8), amp=0.12 if b else 0.15, dur=1.0, pedal=1.6, una=True)
                    if b == 2:
                        piano_note(h(C, 12), amp=0.10, dur=1.0, pedal=1.6, una=True)
                    sleep(1.0)
                if rep % 2 == 1:
                    line([(h(C, 16), 1.0, 0.16), (h(C, 15), 0.5, 0.13), (h(C, 14), 0.5, 0.13),
                          (h(C, 12), 1.75, 0.14), (None, 0.25, 0)], pedal=1.8, una=True)
                else:
                    sleep(4.0)
            goto(S["D"][0])

            # D: the cry in octaves aligned with each 8-beat tandem, then dry martellato collapse
            sleep(1.0)
            sigh(CRY[:-1], C, A, amp=0.36, octave=True, pedal=1.7, inner_scale=0.22)
            sleep(3.5)
            sleep(1.0)
            sigh([(16, 1.0), (15, 0.5), (14, 0.5), (12, 2.0)], C, F, amp=0.37, octave=True,
                 pedal=1.9, inner_scale=0.22)
            sleep(3.0)
            sigh([(18, 1.5), (16, 0.5), (15, 1.0), (14, 1.0)], C, D, amp=0.39, octave=True,
                 pedal=1.4, inner_scale=0.22)
            sigh([(12, 1.0), (11, 0.5), (10, 0.5), (9, 1.0), (8, 1.0)], C, D, amp=0.33, octave=True,
                 pedal=1.4, inner_scale=0.22)
            # collapse (Bar 39, beats 152-155): dry martellato tandem stabs over E
            for k in range(3):
                chord([h(E, 6), h(C, 8), h(E, 8), h(C, 10)], amp=0.34 - 0.05 * k, dur=0.75,
                      accent=1.30, pedal=0)
                sleep(0.25)
            sleep(5.0)
            goto(S["coda"][0])

            # Coda: the sigh, smaller and smaller; the last one stops on D (no resolution)
            sleep(4.0)
            for k, g in enumerate([G, F, E]):
                sigh(SIGH, C, g, amp=0.20 - 0.022 * k, una=True, pedal=1.8, inner_scale=0.44)
            sleep(4.0)
            line([(h(C, 10), 1.5, 0.13), (h(C, 9), 4.5, 0.11)], pedal=4.8, una=True)
            sleep(2.0)
            line([(h(A, 11) / 2, 0.25, 0.055), (h(A, 6), 3.75, 0.068)], pedal=5.0, una=True)
            goto(S["_end"][0])

    for name in ("intro", "A", "B", "C", "D", "coda"):
        with section(name, beats=S[name][1] - S[name][0]):
            pass
