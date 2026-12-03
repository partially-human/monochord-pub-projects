"""Prélude Spectral No. 7 in E minor — "Malinconia" (Tempo di valse, lento e triste).

Emotional signature: MELANCHOLY -- not grief, but the wistful, autumnal kind.

Memorable elements:
  * THE QUESTION: a melody sung on partials of a C1 fundamental heard in tandem with
    the E bass: 10 -> 16 (a rising minor sixth E-C), then falling 15-14-12-10 through
    the bluish septimal 14th partial.  Its "answer" ends on 9 (D) -- still open.
    In the coda the question is asked one last time and left hanging on the sixth.
  * THE PENDULUM: a slow waltz -- bass on 1, a soft swaying dyad on 2 and 3,
    like a clock in an empty room.
  * THE MEMORY: a brief E-major episode (E + G# in tandem, 4:5) -- a happier time,
    played una corda, as if through glass.

Form (3/4, 84 bars, ~3:40):
  Intro (1-4)    pendulum alone
  A (5-20)       question and answer
  A2 (21-36)     question an octave up, tenor imitation in the left hand
  Memory (37-52) E major, una corda
  Fading (53-64) the waltz falters; keys sink by 15/16; fragments of the question
  A3 (65-76)     the question in full octaves, a last Rachmaninoff surge
  Coda (77-84)   pendulum stops; the unanswered question
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spectral_piano import *  # noqa: E402,F403

E = 41.2034          # E1 bass key
C = E * 4 / 5        # C1: melodic series (its 5th partial = E)
A = E * 4 / 3        # A1
B = E * 3 / 2        # B1
GS = E * 5 / 4       # G#1 (memory)

QUESTION = [(10, 1), (16, 1.5), (15, 0.5), (14, 0.5), (12, 0.5), (10, 2)]
ANSWER = [(12, 1), (15, 1.5), (14, 0.5), (12, 0.5), (10, 0.5), (9, 2)]
MEMORY = [(8, 1), (10, 1), (12, 1), (16, 2), (15, 1), (12, 1.5), (10, 0.5), (9, 1), (10, 3)]

S = marks([("intro", 12), ("A", 48), ("A2", 48), ("memory", 48), ("fading", 36),
           ("A3", 36), ("coda", 24)])

PHRASES = (
    [(12, 70, 0.03, 0.12, 0.08)]
    + [(6, 74, 0.08, 0.14)] * 8
    + [(6, 76, 0.10, 0.12)] * 7 + [(6, 72, 0.06, 0.26)]
    + [(12, 82, 0.08, 0.08)] * 3 + [(12, 78, 0.05, 0.24)]
    + [(12, 64, 0.04, 0.22, 0.10)] * 3
    + [(12, 80, 0.16, 0.10), (12, 84, 0.18, 0.12), (12, 70, 0.06, 0.30)]
    + [(12, 58, 0.02, 0.24), (12, 50, 0.0, 0.40)]
)


def pendulum(f, bars, amp=0.11, una=False, skip=()):
    """Waltz: bass (1+2 partials) on beat 1, a swaying dyad of partials 3+5 / 4+6 on 2 and 3."""
    for b in range(bars):
        chord(hs(f, [1, 2]), amp=amp * 1.6, dur=1.0, hold_dur=3.0, pedal=3.20,
              accent=1.08, una=una, cantabile_top=False)
        for k, d in enumerate(([3, 5], [4, 6])):
            if (b, k) in skip:
                sleep(1.0)
                continue
            chord(hs(f, d), amp=amp * (0.85 if k else 0.95), dur=1.0, hold_dur=2.0 - k,
                  pedal=2.20 - k, una=una, cantabile_top=False)


def sing(f, cells, amp=0.22, mult=1, una=False, octave=False, pedal=4.0, legato=1.38):
    ev = []
    for i, (p, d) in enumerate(cells):
        if p is None:
            ev.append((None, d, 0))
            continue
        x = h(f, p * mult)
        notes = [x / 2, x] if octave else x
        is_peak = p == 16 and d >= 1.5
        a = amp * (1.12 if is_peak else 1.0 if d >= 1.0 else 0.88)
        ev.append((notes, d, a, 1.15 if is_peak else 0.98, 0.02))
    line(ev, pedal=pedal, una=una, legato=legato)


# Explicit phrase-and-harmony damper-pedal plan: (fundamentals, beats, amp[, clears_to_dry_after])
PEDAL_PLAN = (
    # Intro (0-12): solitary una corda waltz pendulum on E
    [(E, 6, 0.044), (E, 6, 0.045)]
    # A (12-60): two 24-beat repeats of (E, E, A, C, B, E, E, E) under QUESTION & ANSWER
    + [
        ([E, C], 6, 0.048), (A, 3, 0.048), (C, 3, 0.048),
        (B, 3, 0.049), (E, 3, 0.048), ([E, C], 6, 0.048),
        ([E, C], 6, 0.050), (A, 3, 0.050), (C, 3, 0.050),
        (B, 3, 0.051), (E, 3, 0.050), ([E, C], 6, 0.050),
    ]
    # A2 (60-108): 6-beat bass + tenor canon answered by 6-beat waltz pendulum; clears into memory
    + [
        (E, 6, 0.044), (A, 6, 0.047),
        (A, 6, 0.044), (B, 6, 0.047),
        (E, 6, 0.044), (C, 6, 0.047),
        (B, 6, 0.044), (E, 6, 0.045, True),
    ]
    # Memory (108-156): E + G# in tandem (4:5) with A on bar 3 of each 4-bar phrase; clears into fading
    + [
        ([E, GS], 6, 0.056), (A, 3, 0.050), ([E, GS], 3, 0.056),
        ([E, GS], 6, 0.057), (A, 3, 0.050), ([E, GS], 3, 0.057),
        ([E, GS], 6, 0.056), (A, 3, 0.050), ([E, GS], 3, 0.055),
        ([E, GS], 6, 0.054), (A, 3, 0.048), ([E, GS], 3, 0.048, True),
    ]
    # Fading (156-192): waltz falters, sinking by 15/16 every 6 beats; clears before A3 surge
    + [(E * (15 / 16) ** (k % 3), 6, 0.045 - 0.001 * k, k == 5) for k in range(6)]
    # A3 (192-228): passionate Rachmaninoff arpeggio surge under octave question; clears into coda
    + [
        ([E, C], 6, 0.072), (A, 3, 0.074), (B, 3, 0.076),
        ([E, C], 6, 0.080), ([E, C], 6, 0.076),
        ([E, C], 6, 0.058), (E, 6, 0.048, True),
    ]
    # Coda (228-252): faltering pendulum, unanswered question on the 6th, and final E+C chord
    + [(E, 3, 0.044), ([E, C], 21, 0.042)]
)
set_pedal_plan(PEDAL_PLAN, coda_beat=228.0, bar_beats=3.0)


with run_track("render/7-malinconia.wav", play_after=False, midi="render/7-malinconia.mid", gain_db=6.4):
    use_time_signature(3)
    use_bpm(74)
    use_tempo_map(rubato_map(PHRASES), curve="cosine")

    with tone(), hall(send=0.30, room=0.86):

        @in_thread(name="piano_pedal")
        def pedal_thread():
            for item in PEDAL_PLAN:
                fs, b, sc = item[0], float(item[1]), float(item[2])
                if fs is None or sc <= 0.0:
                    sleep(b)
                else:
                    resonance(fs, b, amp=sc, attack=1.20 if sc <= 0.054 else 0.65)
            goto(S["_end"][0])

        @in_thread(name="piano_lh")
        def left_hand():
            pendulum(E, 4, amp=0.09, una=True)
            goto(S["A"][0])
            # harmonic rhythm under each 2-bar question: E E | A C | B B | E E ...
            for rep in range(2):
                for f in (E, E, A, C, B, E, E, E):
                    pendulum(f, 1, amp=0.10 + 0.01 * rep)
            goto(S["A2"][0])
            # tenor imitation of the question (C-series partials halved) over the bass
            for f, f2, cells in ((E, A, QUESTION), (A, B, ANSWER), (E, C, QUESTION), (B, E, ANSWER)):
                piano_note(h(f, 1), amp=0.18, dur=6.0, pedal=6.12)
                piano_note(h(f, 2), amp=0.10, dur=6.0, pedal=6.12)
                sleep(1.0)  # canon at the octave below, one beat behind the soprano
                sing(C / 2, cells[:-1] + [(cells[-1][0], cells[-1][1] - 1.0)], amp=0.15, pedal=3.4)
                pendulum(f2, 2, amp=0.08)
            goto(S["memory"][0])
            # Memory: E + G# in tandem, una corda, gentle arpeggiated pendulum
            for b in range(16):
                f = E if b % 4 != 2 else A
                piano_note(h(f, 1), amp=0.13, dur=3.0, pedal=3.12, una=True)
                figure([h(f, 2), h(GS, 2), h(f, 3), h(GS, 3), h(f, 4), h(GS, 2)], 3.0, step=0.5,
                       amp=0.07, una=True, tail=0.14)
            goto(S["fading"][0])
            # Fading: the waltz falters, keys sinking by 15/16
            for k in range(6):
                f = E * (15 / 16) ** (k % 3) if k < 3 else E * (15 / 16) ** (k - 3)
                skips = {(0, 1)} if k % 2 else {(1, 0), (1, 1)}
                pendulum(f, 2, amp=0.09 - 0.004 * k, una=True, skip=skips)
            goto(S["A3"][0])
            # A3: surging arpeggios under the octave question
            for f, n in ((E, 6), (A, 3), (B, 3), (E, 6), (E, 6)):
                piano_note(h(f, 1), amp=0.30, dur=n, pedal=n + 0.14, accent=1.2)
                wave = hs(f, [2, 3, 4, 5, 6, 8, 6, 5, 4, 3, 2, 3])
                sweep(wave[: max(4, 2 * n)], float(n), a0=0.14, a1=0.21, tail=0.16, rubato=0.25)
            sleep(6.0)
            goto(S["coda"][0])
            pendulum(E, 2, amp=0.08, una=True)
            pendulum(E, 1, amp=0.07, una=True, skip={(0, 1)})
            chord(hs(E, [1, 2]) + [h(C, 2)], amp=0.12, dur=15.0, pedal=16.0, roll=0.3, una=True)
            goto(S["_end"][0])

        @in_thread(name="piano_rh")
        def right_hand():
            goto(S["A"][0])
            for rep in range(2):
                sing(C, QUESTION, amp=0.22 + 0.01 * rep)
                sing(C, ANSWER, amp=0.21 + 0.01 * rep)
                sing(C, QUESTION, amp=0.23 + 0.01 * rep)
                sing(C, ANSWER[:-1] + [(10, 2)], amp=0.21)
            goto(S["A2"][0])
            for cells in (QUESTION, ANSWER, QUESTION, ANSWER):
                sing(C, cells, amp=0.24, mult=2)
                sing(C, [(None, 1.0), (12, 1.0), (10, 1.0), (9, 3.0)], amp=0.13, pedal=4.8)
            goto(S["memory"][0])
            # Memory: the major tune on the E series, then again an octave up
            sing(E, MEMORY, amp=0.16, una=True, pedal=4.8)
            sing(E, MEMORY, amp=0.14, una=True, mult=2, pedal=4.8)
            sing(E, [(12, 1), (10, 1), (9, 1), (8, 3), (10, 2), (9, 1), (8, 6)], amp=0.13, una=True, pedal=6.5)
            sleep(3.0)
            goto(S["fading"][0])
            # Fading: question fragments, each softer and lower
            for k in range(6):
                f = (C * (15 / 16) ** (k % 3)) if k < 3 else C * (15 / 16) ** (k - 3)
                if k % 2 == 0:
                    sing(f, [(10, 1), (16, 3), (15, 2)], amp=0.18 - 0.015 * k, una=True, pedal=4.5)
                else:
                    sing(f, [(None, 2), (14, 1), (12, 3)], amp=0.15 - 0.012 * k, una=True, pedal=4.5)
            goto(S["A3"][0])
            sing(C, QUESTION, amp=0.30, octave=True, mult=2, pedal=4.2)
            sing(C, ANSWER, amp=0.29, octave=True, mult=2, pedal=4.2)
            sing(C, [(10, 1), (16, 3), (18, 1), (16, 1), (15, 2), (14, 1), (12, 3)], amp=0.30,
                 octave=True, mult=2, pedal=4.8)
            sing(C, [(10, 1.5), (9, 1.5), (8, 3), (10, 6)], amp=0.24, octave=True, pedal=6.5)
            goto(S["coda"][0])
            sleep(3.0)
            # the last question: up to the sixth -- and no answer
            sing(C, [(10, 1), (16, 8)], amp=0.17, una=True, pedal=11.5)
            sleep(2.0)
            line([(h(C, 14), 4.0, 0.06)], pedal=7.5, una=True)
            goto(S["_end"][0])

    for name in ("intro", "A", "A2", "memory", "fading", "A3", "coda"):
        with section(name, beats=S[name][1] - S[name][0]):
            pass
