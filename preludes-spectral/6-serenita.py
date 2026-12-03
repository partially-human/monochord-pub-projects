"""Prélude Spectral No. 6 in F — "Serenità" (Andantino tranquillo, cullando).

Emotional signature: SERENITY.

Memorable elements:
  * THE RIPPLE: an unbroken left-hand 8th-note rocking figure on partials 2-5-6-8-6-5
    (F-A-C-F-C-A), cradle-like, through the whole piece -- whatever key it is in.
  * THE STILL WATER: a long-breathed pentatonic melody 12-10-9-8-9-10 . 12-16 with its
    answer 16-15-12-10-9-8-8, using only the calmest low partials (no 7th or 11th).
  * Fundamentals drift slowly and consonantly: F -> Bb (4/3) -> F + A in tandem (4:5,
    "light on water") -> D (5/6) -> F + C (2:3) -> F.

Form (3/4, 80 bars, ~4:10):
  Intro (1-4)        the ripple alone
  A (5-20)           the still-water melody and its answer
  B (21-36)          F + A in tandem: melody in the A-series, glittering descant
  C (37-52)          deep calm: melody sung in the tenor, high bell chords una corda
  A' (53-68)         melody in octaves over F + C, rising fioritura
  Coda (69-80)       ripple slowing; evening bells on partials 16-20-24
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spectral_piano import *  # noqa: E402,F403

F = 43.6535          # F1
BB = F * 4 / 3       # Bb1
A = F * 5 / 4        # A1 (tandem "light")
C = F * 3 / 2        # C2
D = F * 5 / 6        # D1

RIPPLE = [2, 5, 6, 8, 6, 5]
MEL = [(12, 2), (10, 1), (9, 1.5), (8, 0.5), (9, 1), (10, 3), (12, 1), (16, 2)]
ANS = [(16, 2), (15, 1), (12, 2), (10, 1), (9, 2), (8, 1), (8, 3)]

S = marks([("intro", 12), ("A", 48), ("B", 48), ("C", 48), ("A2", 48), ("coda", 36)])

PHRASES = (
    [(12, 58, 0.03, 0.10, 0.08)]
    + [(12, 62, 0.06, 0.10)] * 3 + [(12, 62, 0.06, 0.18)]
    + [(12, 64, 0.08, 0.08)] * 3 + [(12, 62, 0.07, 0.20)]
    + [(12, 56, 0.05, 0.08)] * 3 + [(12, 54, 0.05, 0.22)]
    + [(12, 64, 0.08, 0.08)] * 3 + [(12, 62, 0.06, 0.20)]
    + [(12, 56, 0.04, 0.12), (12, 50, 0.03, 0.18), (12, 44, 0.02, 0.30)]
)


# Explicit phrase-and-harmony damper-pedal plan in 3/4 (bar_beats=3.0):
# (fundamentals, beats, amp[, clears_to_dry_after])
PEDAL_PLAN = [
    # Intro (0-12): solitary una corda ripple on F (two 2-bar / 6-beat spans)
    (F, 6, 0.044),
    (F, 6, 0.046),
    # A (12-60): the still-water melody and its answer over F -> Bb -> F (intimate, un-smeared)
    (F, 6, 0.046),
    (F, 6, 0.048),
    (F, 6, 0.048),
    (F, 6, 0.046, True),         # Clears cleanly before modulation to Bb (36)
    (BB, 6, 0.048),
    (BB, 6, 0.050, True),        # Clears cleanly before returning to F (48)
    (F, 6, 0.047),
    (F, 6, 0.045, True),         # Clears before tandem [F, A] water-light in B (60)
    # B (60-108): F + A in tandem (4:5 "light on water"), melody in A-series + glittering descant
    ([F, A], 6, 0.051),
    ([F, A], 6, 0.053),
    ([F, A], 6, 0.055),          # Glittering descant sweep (72-75) + high F20 bell (75-78)
    ([F, A], 6, 0.054),          # High A16 and F16 bells (78-84)
    ([F, A], 6, 0.052),
    ([F, A], 6, 0.050),
    ([F, A], 6, 0.049),
    ([F, A], 6, 0.047, True),    # Clears cleanly to subito una corda at C (108)
    # C (108-156): deep calm una corda -- tenor melody and high bells over F -> D -> Bb -> F
    (F, 6, 0.044),
    (F, 6, 0.044, True),         # Clears before D (120)
    (D, 6, 0.043),
    (D, 6, 0.043, True),         # Clears before Bb (132)
    (BB, 6, 0.045),
    (BB, 6, 0.044, True),        # Clears before F (144)
    (F, 6, 0.044),
    (F, 6, 0.043, True),         # Clears before octave return in A2 (156)
    # A2 (156-204): melody in octaves over [F, C] tandem -> Bb -> [F, C], rising fioritura
    ([F, C], 6, 0.052),
    ([F, C], 6, 0.056),          # Rising fioritura sweep on F (166-168)
    ([F, C], 6, 0.054),
    ([F, C], 6, 0.052, True),    # Clears before modulation to Bb (180)
    (BB, 6, 0.053),
    (BB, 6, 0.056, True),        # Rising fioritura sweep on Bb (190-192); clears before [F, C]
    ([F, C], 6, 0.052),
    ([F, C], 6, 0.048, True),    # Clears cleanly into una corda Coda (204)
    # Coda (204-240): ripple slowing, first gesture, and evening bells on partials 16-20-24-32
    (F, 6, 0.045),
    (F, 6, 0.044),
    (F, 6, 0.044),
    (F, 6, 0.046),
    (F, 12, 0.048),              # Final rolled harmonic chord + evening bells (228-240)
]
set_pedal_plan(PEDAL_PLAN, coda_beat=204.0, bar_beats=3.0)


def serenita_pedal(plan):
    """Run slow-attack, upper-partial sympathetic resonance aligned with the 3/4 ripple."""
    for item in plan:
        fs, b = item[0], float(item[1])
        sc = float(item[2]) if len(item) > 2 else 0.048
        if fs is None or sc <= 0.0:
            sleep(b)
            continue
        is_tandem = isinstance(fs, (list, tuple)) and len(fs) > 1
        partials = (5, 6, 8, 10, 12, 16) if is_tandem else (5, 6, 8, 10, 12, 16, 20)
        resonance(fs, b, amp=sc, attack=0.95, partials=partials)


def ripple(f, bars, amp=0.10, amp_end=None, una=False, pattern=None, add=None, span_bars=2):
    """Left-hand 3/4 cradle ripple aligned with 2-bar (6-beat) PEDAL_PLAN spans."""
    pat = hs(f, pattern or RIPPLE)
    if add is not None:  # tandem: weave the second series into the even steps
        pat = [pat[0], h(add, 4), pat[2], pat[3], h(add, 5), pat[5]]
    amp_end = amp if amp_end is None else amp_end
    n_spans = max(1, int(round(bars / float(span_bars))))
    for s_idx in range(n_spans):
        a0 = amp + (amp_end - amp) * (s_idx / float(n_spans))
        a1 = amp + (amp_end - amp) * ((s_idx + 1) / float(n_spans))
        span_beats = 3.0 * span_bars
        piano_note(h(f, 1), amp=a0 * 1.24, dur=span_beats, pedal=span_beats + 0.18,
                   accent=0.96, una=una)
        if add is not None:
            piano_note(h(add, 1), amp=a0 * 0.78, dur=span_beats, pedal=span_beats + 0.18,
                       accent=0.92, una=una)
        figure(pat, span_beats, step=0.5, amp=a0, amp_end=a1, pedal_every=span_beats, una=una,
               accent_every=6, accent=1.05, tail=0.18)


def sing(f, cells, amp=0.22, mult=1, una=False, octave=False, under=None):
    ev = []
    for i, (p, d) in enumerate(cells):
        top = h(f, p * mult)
        notes = [top * 0.5, top] if octave else ([h(under, 6), top] if (under and d >= 2) else top)
        ev.append((notes, d, amp * (1.0 if d >= 1.5 else 0.88), 1.04 if i == 0 else 0.96))
    line(ev, pedal=2.4, una=una, legato=1.25)


with run_track("render/6-serenita.wav", play_after=False, midi="render/6-serenita.mid", gain_db=11.0):
    use_time_signature(3)
    use_bpm(62)
    use_tempo_map(rubato_map(PHRASES), curve="cosine")

    with (
        tone(),
        fx("eq", low_shelf=-1.2, low_freq=180.0, mid_gain=-2.4, mid_freq=380.0, mid_q=0.85,
           high_shelf=2.6, high_freq=2600.0),
        fx("eq", mid_gain=1.8, mid_freq=1650.0, mid_q=0.75, high_shelf=1.4, high_freq=8000.0),
        hall(send=0.26, room=0.86, damp=0.20),
    ):

        @in_thread(name="piano_pedal")
        def pedal_thread():
            serenita_pedal(PEDAL_PLAN)
            goto(S["_end"][0])

        @in_thread(name="piano_lh")
        def left_hand():
            ripple(F, 4, amp=0.08, amp_end=0.10, una=True)
            goto(S["A"][0])
            for f in (F, F, BB, F):
                ripple(f, 4, amp=0.10)
            goto(S["B"][0])
            for k in range(4):
                ripple(F, 4, amp=0.10 + 0.005 * k, add=A)
            goto(S["C"][0])
            # Deep calm: ripple an octave lower (partials 1-3-4-6), tenor melody in RH thread
            for f in (F, D, BB, F):
                ripple(f, 4, amp=0.08, una=True, pattern=[1, 3, 4, 6, 4, 3])
            goto(S["A2"][0])
            for k in range(4):
                ripple(F if k != 2 else BB, 4, amp=0.11, add=C if k != 2 else None)
            goto(S["coda"][0])
            ripple(F, 4, amp=0.09, amp_end=0.07, una=True)
            ripple(F, 4, amp=0.07, amp_end=0.05, una=True)
            chord(hs(F, [1, 2, 3, 4, 5, 6, 8]), amp=0.14, dur=12.0, pedal=14.0, roll=0.6, una=True)
            goto(S["_end"][0])

        @in_thread(name="piano_rh")
        def right_hand():
            goto(S["A"][0])
            sing(F, MEL, amp=0.21)
            sing(F, ANS, amp=0.20)
            sing(BB, MEL, amp=0.22, under=BB)
            sing(F, ANS, amp=0.20, under=F)
            goto(S["B"][0])

            # B: the melody in the A-series (tandem), with a glittering descant
            sing(A, MEL, amp=0.20)
            sweep(hs(A, [16, 20, 24, 32]) + hs(F, [24, 20, 16]), 3.0, a0=0.09, a1=0.13,
                  una=True, rubato=0.4, tail=3.0)
            line([(h(F, 20), 3.0, 0.11), (h(A, 16), 3.0, 0.10), (h(F, 16), 3.0, 0.11)], pedal=3.5, una=True)
            sing(A, ANS, amp=0.20)
            sing(F, MEL[:6] + [(12, 3)], amp=0.20)
            goto(S["C"][0])

            # C: the melody moves down to the tenor (half the partial height), bells above
            for f in (F, D, BB, F):
                cells = MEL if f in (F, BB) else ANS
                ev = []
                for i, (p, d) in enumerate(cells):
                    tenor = h(f, p) / 2
                    if i in (0, 5):
                        ev.append(([tenor, h(f, 16), h(f, 20) if f != D else h(f, 24)], d, 0.18, 1.0, 0.12))
                    else:
                        ev.append((tenor, d, 0.17, 0.98))
                line(ev, pedal=2.6, una=True, legato=1.3)
            goto(S["A2"][0])

            # A': melody in octaves, each phrase ending in an upward fioritura
            sing(F, MEL[:-1], amp=0.27, octave=True)
            sweep(hs(F, [8, 10, 12, 16, 20, 24, 32]), 2.0, a0=0.13, a1=0.19, rubato=0.35, tail=2.0)
            sing(F, ANS, amp=0.25, octave=True)
            sing(BB, MEL[:-1], amp=0.26, octave=True)
            sweep(hs(BB, [8, 10, 12, 16, 20, 24, 32]), 2.0, a0=0.13, a1=0.19, rubato=0.35, tail=2.0)
            sing(F, ANS, amp=0.23, octave=True)
            goto(S["coda"][0])

            # Coda: the melody's first gesture, then evening bells
            sing(F, MEL[:4], amp=0.17, una=True)
            sleep(7.0)
            line([(h(F, 12), 3.0, 0.13), (h(F, 10), 3.0, 0.11), (h(F, 8), 3.0, 0.11)], pedal=4.0, una=True)
            for bell in ([16, 20, 24], [16, 20, 24, 32]):
                chord(hs(F, bell), amp=0.10, dur=4.5, pedal=8.0, roll=0.25, una=True)
            goto(S["_end"][0])

    for name in ("intro", "A", "B", "C", "A2", "coda"):
        with section(name, beats=S[name][1] - S[name][0]):
            pass
