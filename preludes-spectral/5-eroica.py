"""Prélude Spectral No. 5 in Bb — "Eroica" (Allegro maestoso, alla marcia).

Emotional signature: BRAVERY.

Memorable elements:
  * THE HORN CALL: the harmonic series *is* the natural horn, so the theme is a
    dotted fanfare on partials 6-8-8-10-12 ("da-ta DUM-ta DAAH", F-Bb-Bb-D-F),
    answered by a falling 12-10-9-8-9-6.  It is stated on every new key, in minor
    during the struggle, in augmentation as a quiet prayer, and finally in
    thundering octaves over three fundamentals at once.
  * THE MARCH: the left hand's dotted pattern -- bass octave (dotted 8th),
    chord (16th), chord (quarter), twice per bar.

Form (4/4, 66 bars, ~3:20):
  Fanfare (1-4)        the call alone in bass octaves, answered from above
  March (5-20)         Bb -> Eb (4/3) -> F (3/2) -> Bb; call + answer over the march
  Struggle (21-36)     G minor (G + Bb in tandem), fundamentals pushed up by 16/15
                       steps, triplet storms, dry martellato blows, the call in minor
  Prayer (37-44)       una corda chorale on Eb, the call in slow augmentation
  Apotheosis (45-60)   Bb + D + F fundamentals together; the call in octaves, fff
  Coda (61-66)         the call climbs to the 16th partial; final rolled bells
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spectral_piano import *  # noqa: E402,F403

BB = 58.2705        # Bb1 home
EB = BB * 4 / 3     # Eb2 (77.7)
F = BB * 3 / 4      # F1 (43.7)
G = BB * 5 / 6      # G1 (48.6) -- relative minor root
D = BB * 5 / 4      # D2 (72.8)
BB_LO = BB / 2      # Bb0 for colossal bells

CALL = [(6, 0.75), (8, 0.25), (8, 0.5), (10, 0.5), (12, 1.5), (None, 0.5)]
ANSWER = [(12, 0.75), (10, 0.25), (9, 0.5), (8, 0.5), (9, 1.0), (6, 1.0)]

S = marks([("fanfare", 16), ("march", 64), ("struggle", 64), ("prayer", 32),
           ("apotheosis", 64), ("coda", 24)])

PHRASES = (
    [(8, 78, 0.04, 0.18, 0.02), (8, 74, 0.04, 0.26, 0.02)]
    + [(16, 92, 0.05, 0.06)] * 3 + [(16, 92, 0.06, 0.16)]
    + [(16, 104, 0.10, 0.08), (16, 110, 0.12, 0.14), (16, 116, 0.12, 0.10), (16, 108, 0.10, 0.30)]
    + [(16, 58, 0.06, 0.14, 0.10), (16, 54, 0.05, 0.28)]
    + [(16, 84, 0.06, 0.08), (16, 88, 0.08, 0.10), (16, 92, 0.08, 0.10), (16, 86, 0.06, 0.22)]
    + [(12, 80, 0.05, 0.18), (12, 64, 0.02, 0.42)]
)


def march_bar(f, amp=0.22, add=(), dry=False, beats=4.0):
    """Dotted march: [bass 8ve .75][chord .25][chord 1.0] x2.  `add` = tandem fundamentals."""
    bass = hs(f, [1, 2])
    c1 = hs(f, [3, 4, 5]) + [h(o, 3) for o in add]
    c2 = hs(f, [4, 5, 6]) + [h(o, 4) for o in add]
    for half in range(int(beats // 2)):
        chord(bass + [h(o, 1) for o in add], amp=amp * 1.35, dur=0.75,
              hold_dur=2.0, pedal=0.0 if dry else (4.12 if half == 0 else 2.12),
              accent=1.24 if half == 0 else 1.14, roll=0.02, cantabile_top=False)
        chord(c1, amp=amp * 0.70, dur=0.25,
              hold_dur=1.25, pedal=0.0 if dry else 1.38,
              accent=0.98, cantabile_top=False)
        chord(c2, amp=amp * 0.92, dur=1.0,
              hold_dur=1.15, pedal=0.0 if dry else 1.16,
              accent=1.08, cantabile_top=False)


def call(f, cells, amp=0.28, mode="single", una=False, pedal=1.85, aug=1.0):
    """The horn call/answer on fundamental f.  mode: single | octave | chordal."""
    ev = []
    for i, (p, d) in enumerate(cells):
        d = d * aug
        if p is None:
            ev.append((None, d, 0))
            continue
        top = h(f, p)
        if mode == "octave":
            notes = [top / 2.0, top]
        elif mode == "chordal":
            notes = [top / 2.0, h(f, 4) if p > 6 else h(f, 3), top]
        else:
            notes = top
        acc = 1.22 if (i == 0 or d >= 1.0) else 1.02
        ev.append((notes, d, amp * (1.08 if d >= 1.0 else 0.94), acc, 0.015))
    line(ev, pedal=pedal, una=una, legato=1.14)


# Explicit phrase-and-harmony damper-pedal plan: (fundamentals, beats, amp[, clears_to_dry_after])
PEDAL_PLAN = (
    # Fanfare (0-16): bass horn call (4b), treble answer (4b), 2nd call (3.5b), fanfare bell (4.5b)
    [
        (BB, 4, 0.050),
        (BB, 4, 0.052),
        (BB, 3.5, 0.052),
        ([BB_LO, BB], 4.5, 0.072),
    ]
    # March (16-80): light, restrained halo under melodic horn calls; brighter on bar-20 bell
    + [
        (BB, 8, 0.046),
        (BB, 8, 0.048),
        (BB, 8, 0.048),
        (BB, 8, 0.050),
        (EB, 8, 0.050),
        (F, 8, 0.050),
        (BB, 8, 0.052),
        (F, 4, 0.052),
        (BB, 4, 0.064),
    ]
    # Struggle (80-144): 4 blocks of (3 bars G+Bb triplet storms -> 1 bar dry martellato blows)
    + [
        span
        for k in range(4)
        for r in ((16 / 15) ** k,)
        for span in (
            ([G * r, BB * r], 4, 0.064 + 0.004 * k),
            ([G * r, BB * r], 4, 0.068 + 0.004 * k),
            ([G * r, BB * r], 4, 0.070 + 0.004 * k, True),
            (None, 4, 0.0, True),
        )
    ]
    # Prayer (144-176): restrained una corda chorale on Eb then Bb; clears before Apotheosis
    + [
        (EB, 8, 0.045),
        (EB, 8, 0.046),
        (BB, 8, 0.045),
        (BB, 8, 0.046, True),
    ]
    # Apotheosis (176-240): luminous 3-series resonance on [BB_LO, D, F], sweeps, and cadence bells
    + [
        ([BB_LO, D, F], 8, 0.070),
        ([BB_LO, D, F], 8, 0.074),
        ([BB_LO, D, F], 8, 0.076),
        ([BB_LO, D, F], 8, 0.080),
        ([BB_LO, D, F], 8, 0.084),
        ([BB_LO, D, F], 8, 0.086),
        ([BB_LO, D, F], 8, 0.080),
        (F, 4, 0.082),
        ([BB_LO, BB], 4, 0.086),
    ]
    # Coda (240-264): climbing call to 16th & 24th partials, final rolled harmonic bells
    + [
        ([BB_LO, BB], 4, 0.076),
        ([EB / 2, BB], 2, 0.072),
        ([F, BB], 2, 0.074),
        ([BB_LO, BB], 16, 0.082),
    ]
)
set_pedal_plan(PEDAL_PLAN, coda_beat=240.0, bar_beats=4.0)


with run_track("render/5-eroica.wav", play_after=False, midi="render/5-eroica.mid", gain_db=2.5):
    use_time_signature(4)
    use_bpm(92)
    use_tempo_map(rubato_map(PHRASES), curve="cosine")

    with tone(), hall(send=0.24, room=0.82):

        @in_thread(name="piano_pedal")
        def pedal_thread():
            for item in PEDAL_PLAN:
                fs, b = item[0], float(item[1])
                sc = float(item[2]) if len(item) > 2 else 1.0
                if fs is None or sc <= 0.0:
                    sleep(b)
                elif b >= 14.0:
                    resonance(fs, 4.0, amp=sc * 0.94, attack=0.80)
                    resonance(fs, b - 4.0, amp=sc, attack=0.85)
                else:
                    resonance(fs, b, amp=sc, attack=0.80)
            goto(S["_end"][0])

        @in_thread(name="piano_lh")
        def left_hand():
            # Fanfare: the call in bass octaves (partials of Bb0), pause for the answer
            call(BB_LO, CALL, amp=0.30, mode="octave", pedal=1.75)
            sleep(4.0)
            call(BB_LO, CALL[:5], amp=0.32, mode="octave", pedal=1.80)
            chord(hs(BB_LO, [1, 2, 3, 4]), amp=0.40, dur=4.5, pedal=4.65, roll=0.05, accent=1.3)
            goto(S["march"][0])

            # March: Bb (4 bars) Bb (4) | Eb (2) F (2) Bb (2) F->Bb (2)
            for f in [BB] * 8 + [EB, EB, F, F, BB, BB, F, BB]:
                march_bar(f, amp=0.20)
            goto(S["struggle"][0])

            # Struggle: G minor in tandem with Bb, pushed upward by 16/15 every 4 bars
            for k in range(4):
                r = (16 / 15) ** k
                g, b = G * r, BB * r
                for bar in range(3):
                    bar_ped = 3.85 if bar == 2 else 4.12
                    piano_note(h(g, 1), amp=0.32, dur=3.6, pedal=bar_ped, accent=1.28)
                    piano_note(h(g, 2), amp=0.21, dur=3.6, pedal=bar_ped, accent=1.18)
                    storm = [h(g, 3), h(b, 2), h(g, 4), h(b, 3), h(g, 5), h(g, 6),
                             h(b, 4), h(g, 6), h(g, 5), h(b, 3), h(g, 4), h(b, 2)]
                    sweep(storm, 4.0, a0=0.14 + 0.018 * k, a1=0.21 + 0.018 * k,
                          tail=0.0 if bar == 2 else 0.40,
                          rubato=0.18, accent_every=3)
                # bar 4 of each block: dry martellato blows
                for c in ([h(g, 2), h(b, 2), h(g, 3)], [h(g, 2), h(b, 2), h(g, 4)]):
                    chord(c, amp=0.38, dur=0.5, pedal=0.0, accent=1.42)
                    sleep(0.5)
                chord([h(g, 1), h(g, 2), h(b, 2), h(g, 3)], amp=0.42, dur=1.5, pedal=0.0, accent=1.46)
                sleep(0.5)
            goto(S["prayer"][0])

            # Prayer: soft chorale chords on Eb, then Bb
            for f in (EB, EB, BB, BB):
                chord(hs(f, [1, 2, 3]), amp=0.15, dur=4.0, pedal=7.8, roll=0.10, una=True)
                chord(hs(f, [2, 3, 4, 5]), amp=0.12, dur=4.0, pedal=4.12, roll=0.12, una=True)
            goto(S["apotheosis"][0])

            # Apotheosis: march with three fundamentals in tandem (Bb + D + F)
            for bar in range(14):
                march_bar(BB_LO * 2, amp=0.25 + 0.004 * bar, add=(D, F * 2))
            for c in (hs(F, [1, 2, 3, 4]), hs(BB_LO, [1, 2, 3, 4, 6])):
                chord(c, amp=0.46, dur=4.0, pedal=4.18, roll=0.06, accent=1.35)
            goto(S["coda"][0])

            # Coda: bells
            for f, d in ((BB_LO, 4.0), (EB / 2, 2.0), (F, 2.0), (BB_LO, 4.0)):
                chord([h(f, 1), h(f, 2), h(f, 3), h(f, 4)], amp=0.42, dur=d, pedal=d + 0.20,
                      roll=0.05, accent=1.32)
            chord(hs(BB_LO, [1, 2, 3, 4]), amp=0.48, dur=12.0, pedal=14.0, roll=0.08, accent=1.4)
            goto(S["_end"][0])

        @in_thread(name="piano_rh")
        def right_hand():
            # Fanfare: answers from above
            sleep(4.0)
            call(BB, ANSWER, amp=0.24, pedal=1.75)
            sleep(4.0)
            line([(hs(BB, [8, 10, 12, 16]), 4.0, 0.34, 1.3, 0.08)], pedal=4.2)
            goto(S["march"][0])

            # March: call + answer on each key
            for f, amp in ((BB, 0.27), (BB, 0.29)):
                call(f, CALL, amp=amp)
                call(f, ANSWER, amp=amp * 0.92)
                call(f, CALL, amp=amp, mode="octave")
                call(f, ANSWER[:-1] + [(8, 1.0)], amp=amp * 0.94, mode="octave")
            call(EB, CALL, amp=0.29, mode="octave")
            sleep(4.0)
            call(F, CALL, amp=0.31, mode="octave")
            sleep(4.0)
            call(BB, CALL, amp=0.33, mode="chordal")
            call(BB, ANSWER, amp=0.30, mode="octave")
            call(F, [(8, 1.0), (10, 1.0), (12, 1.0), (16, 1.0)], amp=0.32, mode="octave")
            line([(hs(BB, [8, 12, 16]), 4.0, 0.34, 1.3, 0.04)], pedal=4.2)
            goto(S["struggle"][0])

            # Struggle: the call in minor (on the Bb series over G: 5-6-6-8-10 = D-F-F-Bb-D
            # turns into G-Bb-Bb-D-G of G minor: partials 8,10,10,12,16 of G/2.. voiced in octaves)
            for k in range(4):
                r = (16 / 15) ** k
                g, b = G * r, BB * r
                minor_call = [(h(g, 6), 0.75), (h(b, 6), 0.25), (h(b, 6), 0.5), (h(g, 9), 0.5),
                              (h(b, 8), 1.5), (None, 0.5)]
                ev = []
                for (x, d) in minor_call:
                    ev.append((None, d, 0) if x is None else ([x / 2, x], d, 0.30 + 0.02 * k, 1.2))
                line(ev, pedal=1.35, legato=1.0)
                sleep(4.0)
                ev2 = [([h(b, 8) / 2, h(b, 8)], 0.75, 0.33, 1.3), ([h(g, 9) / 2, h(g, 9)], 0.25, 0.30),
                       ([h(b, 6) / 2, h(b, 6)], 1.0, 0.31, 1.2), ([h(g, 8) / 2, h(g, 8)], 2.0, 0.33, 1.3)]
                line(ev2, pedal=1.45, legato=1.0)
                # martellato answer in the 4th bar, in tandem with the left hand
                for c in ([h(g, 8), h(b, 6)], [h(g, 8), h(b, 7)]):
                    chord(c, amp=0.33, dur=0.5, pedal=0.0, accent=1.42)
                    sleep(0.5)
                chord([h(g, 6), h(b, 6), h(g, 8)], amp=0.37, dur=1.5, pedal=0.0, accent=1.46)
                sleep(0.5)
            goto(S["prayer"][0])

            # Prayer: the call in slow augmentation, una corda
            call(EB, CALL, amp=0.18, una=True, aug=2.0, pedal=2.6)
            call(BB, ANSWER, amp=0.17, una=True, aug=2.0, pedal=2.6)
            goto(S["apotheosis"][0])

            # Apotheosis: call in octaves on Bb, then on F and Bb an octave higher
            for rep in range(2):
                call(BB, CALL, amp=0.36, mode="chordal", pedal=1.9)
                call(BB, ANSWER, amp=0.33, mode="octave", pedal=1.9)
            call(F, CALL, amp=0.36, mode="chordal", pedal=1.9)
            call(D, [(6, 0.75), (8, 0.25), (8, 0.5), (10, 0.5), (8, 2.0)], amp=0.35, mode="octave", pedal=1.9)
            call(BB, [(8, 0.75), (12, 0.25), (12, 0.5), (16, 0.5), (16, 2.0)], amp=0.38, mode="chordal", pedal=1.9)
            call(BB, ANSWER, amp=0.34, mode="octave", pedal=1.9)
            # rising cascade of the series into the final bells
            sweep(hs(BB, [4, 5, 6, 8, 10, 12, 16, 20, 24]), 4.0, a0=0.20, a1=0.30, tail=2.4)
            sweep(hs(F * 2, [4, 5, 6, 8, 10, 12, 16, 20]), 4.0, a0=0.22, a1=0.32, tail=2.4)
            line([(hs(BB, [8, 10, 12, 16]), 8.0, 0.40, 1.35, 0.05)], pedal=8.2)
            goto(S["coda"][0])

            # Coda: the call climbs to the 16th partial
            call(BB, [(8, 0.75), (12, 0.25), (12, 0.5), (16, 0.5), (16, 2.0)], amp=0.38, mode="chordal", pedal=2.2)
            call(BB, [(12, 0.75), (16, 0.25), (16, 0.5), (20, 0.5), (24, 2.0)], amp=0.36, mode="octave", pedal=2.0)
            line([(hs(BB, [8, 10, 12, 16]), 12.0, 0.40, 1.4, 0.10)], pedal=15.0)
            goto(S["_end"][0])

    for name in ("fanfare", "march", "struggle", "prayer", "apotheosis", "coda"):
        with section(name, beats=S[name][1] - S[name][0]):
            pass
