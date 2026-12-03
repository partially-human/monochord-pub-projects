"""Prélude Spectral No. 2 in Ab — "Innamorato" (Andante appassionato, con tenerezza).

Emotional signature: BEING IN LOVE -- longing, nervous flutter, doubt, confession, union.

The two lovers are two fundamentals a pure major third apart:
    HE  = Ab (51.91 Hz series, sung in the tenor)
    SHE = C  (5/4 x Ab = 64.89 Hz series, sung in the soprano)
Their harmonic series overlap: his 5th partial *is* her 4th (the note C).

Memorable elements:
  * THE HEART MOTIF: 6 -> 10 (a yearning rising sixth), sighing 9-8, a little turn 9-8-6,
    home on 8.  Both lovers sing the same motif -- each in their own series, so his and hers
    sound a major third apart, like two voices of one feeling.
  * THE HEARTBEAT: an inner "lub-dub" dyad pulse (partials 3+4) that quickens in the duet,
    stumbles in the doubt, and slows to rest at the end.
  * THE SHARED NOTE: the piece closes on the single pitch both series share (5 x Ab = 4 x C).

Form (4/4, 80 bars, ~4:55):
  Alone (1-8)         he sings the heart motif alone over the heartbeat (Ab)
  Encounter (9-16)    she answers in the C-series; fundamentals in tandem
  Duet (17-32)        dialogue and canon, the heartbeat quickens, sweeping waves
  Doubt (33-44)       she drifts to the anxious 11/8 series, he to F minor (5/6);
                      fragments, silences, stumbling heartbeat, una corda
  Confession (45-60)  Ab + C + Eb (4:5:6) together; both motifs in octaves, stretto
  Together (61-80)    the motifs sung at once in thirds; heartbeat slows; the shared note
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spectral_piano import *  # noqa: E402,F403

AB = 51.9131          # Ab1 (him)
C = AB * 5 / 4        # C2  (her)
EB = AB * 3 / 2       # Eb2 (the third voice of union)
D_ANX = AB * 11 / 8   # ~D2-, the anxious 11th-partial key
F = AB * 5 / 6        # F1 (his F-minor shadow)
DB = AB * 4 / 3       # Db2

HEART = [(6, 1.0), (10, 2.0), (9, 0.5), (8, 0.5), (9, 1.0), (8, 0.5), (6, 0.5), (8, 2.0)]
HEART_OPEN = HEART[:5] + [(10, 1.0), (12, 2.0)]   # rising, unresolved variant

S = marks([("alone", 32), ("encounter", 32), ("duet", 64), ("doubt", 48),
           ("confession", 64), ("together", 80)])

PHRASES = (
    [(8, 58, 0.06, 0.12, 0.10)] * 3 + [(8, 56, 0.05, 0.22)]
    + [(8, 62, 0.08, 0.12)] * 3 + [(8, 60, 0.06, 0.24)]
    + [(8, 70, 0.12, 0.10)] * 3 + [(8, 74, 0.14, 0.18)] + [(8, 78, 0.14, 0.10)] * 3 + [(8, 72, 0.08, 0.30)]
    + [(8, 54, 0.10, 0.24, 0.14)] * 5 + [(8, 48, 0.04, 0.40)]
    + [(8, 70, 0.16, 0.10)] * 3 + [(8, 76, 0.18, 0.16)] + [(8, 72, 0.12, 0.10)] * 3 + [(8, 64, 0.06, 0.36)]
    + [(8, 56, 0.06, 0.12)] * 8 + [(8, 50, 0.03, 0.22), (8, 42, 0.0, 0.40)]
)


def heartbeat(f, beats, amp=0.08, una=False, fast=False, stumble=False, bass=True):
    """lub-dub inner pulse on partials 3+4 (+ bass 1+2 every 4 beats)."""
    period = 1.0 if fast else 2.0
    t = 0.0
    n = 0
    while t < beats - 1e-6:
        if bass and abs((t % 4.0)) < 1e-6:
            rem_bar = min(4.0, beats - t)
            piano_note(h(f, 1), amp=amp * 1.9, dur=rem_bar, pedal=rem_bar + 0.35, una=una, accent=1.05)
            piano_note(h(f, 2), amp=amp * 1.1, dur=rem_bar, pedal=rem_bar + 0.35, una=una)
        if stumble and n % 3 == 2:
            sleep(period)  # a skipped beat
        else:
            lub = 0.25 if fast else 0.375
            chord(hs(f, [3, 4]), amp=amp * 0.8, dur=lub, hold_dur=period, pedal=period + 0.35,
                  una=una, cantabile_top=False)
            chord(hs(f, [3, 5]), amp=amp, dur=period - lub, pedal=period - lub + 0.35, una=una,
                  cantabile_top=False, accent=1.05)
        t += period
        n += 1


def sing(f, cells, amp=0.22, mult=1, una=False, octave=False, pan=0.0, pedal=5.0, third=None):
    """Sing a motif on series f; `third` adds a second series' voice (his+hers in thirds)."""
    ev = []
    for i, (p, d) in enumerate(cells):
        if p is None:
            ev.append((None, d, 0))
            continue
        x = h(f, p * mult)
        notes = [x / 2, x] if octave else [x]
        if third is not None:
            notes.insert(0, h(third, p * mult))
        a = amp * (1.12 if p == 10 else 1.0 if d >= 1.0 else 0.88)
        ev.append((notes if len(notes) > 1 else x, d, a, 1.14 if p == 10 else 0.98, 0.02))
    line(ev, pedal=pedal, una=una, legato=1.38)


# Explicit phrase-and-harmony damper-pedal plan: (fundamentals, beats, amp[, clears_to_dry_after])
PEDAL_PLAN = [
    # Alone (0-32): solitary Ab una corda heartbeat & his first motifs
    (AB, 8, 0.045),
    (AB, 8, 0.050),
    (AB, 8, 0.045),
    (AB, 8, 0.052),
    # Encounter (32-64): she enters in C over Ab; they trade 8-beat phrases
    ([AB, C], 8, 0.058),
    (AB, 8, 0.058),
    (C, 8, 0.062),
    (AB, 8, 0.060),
    # Duet (64-128): canon, quickening heartbeat, sweeping C-series flourishes
    ([AB, C], 8, 0.066),
    ([AB, C], 8, 0.070),
    (DB, 8, 0.070),
    ([AB, C], 8, 0.072),
    ([AB, C], 8, 0.074),
    ([C, EB], 8, 0.075),
    ([EB, C], 8, 0.078),
    (AB, 8, 0.072, True),   # Clears cleanly to subito pp una corda at Doubt (128)
    # Doubt (128-176): anxious 11/8 questions (4b), F-minor answers (4b), sighing silences (8b)
    ([F, D_ANX], 4, 0.044),
    (F, 4, 0.046),
    (D_ANX, 8, 0.044),
    ([F, C], 4, 0.045),
    (F, 4, 0.046),
    (C, 8, 0.044),
    ([F, D_ANX], 4, 0.044),
    (F, 4, 0.046),
    (AB, 8, 0.048, True),   # Clears before Confession eruption (176)
    # Confession (176-240): colossal 3-series waves on [AB, C, EB] & [DB, F*2, AB]
    ([AB, C, EB], 8, 0.082),
    ([AB, C, EB], 8, 0.085),
    ([DB, F * 2, AB], 8, 0.084),
    ([AB, C, EB], 8, 0.088),
    ([AB, C, EB], 8, 0.086),
    ([AB, C, EB], 8, 0.088),
    ([DB, F * 2, AB], 8, 0.088),
    ([AB, C, EB], 8, 0.090, True),  # Clears cleanly after fff climax into Together (240)
    # Together (240-320): singing in thirds -> una corda octave -> shared note C (5*Ab = 4*C)
    ([AB, C], 8, 0.060),
    ([AB, C], 8, 0.062),
    ([AB, C], 8, 0.058),
    ([AB, C], 8, 0.055),
    ([AB, C], 8, 0.048),
    (AB, 8, 0.045),
    ([AB, C], 16, 0.048),
    (AB, 16, 0.046),
]
set_pedal_plan(PEDAL_PLAN, coda_beat=288.0)


with run_track("render/2-innamorato.wav", play_after=False, midi="render/2-innamorato.mid", gain_db=3.5):
    use_time_signature(4)
    use_bpm(60)
    use_tempo_map(rubato_map(PHRASES), curve="cosine")

    with tone(), hall(send=0.28, room=0.86):

        @in_thread(name="piano_pedal")
        def pedal_thread():
            pedal_part(PEDAL_PLAN)
            goto(S["_end"][0])

        # ---- the accompanist: bass and heartbeat ------------------------------------
        @in_thread(name="piano_lh")
        def accompaniment():
            heartbeat(AB, 32, amp=0.07, una=True)
            goto(S["encounter"][0])
            heartbeat(AB, 16, amp=0.08)
            heartbeat(C, 8, amp=0.08)
            heartbeat(AB, 8, amp=0.08)
            goto(S["duet"][0])
            for k, f in enumerate((AB, C, DB, AB, AB, C, EB, AB)):
                heartbeat(f, 8, amp=0.09 + 0.004 * k, fast=True)
            goto(S["doubt"][0])
            for k, f in enumerate((F, D_ANX, F, C, F, AB)):
                heartbeat(f, 8, amp=0.07, una=True, stumble=True)
            goto(S["confession"][0])
            # Confession: colossal waves on the union chord
            for k in range(8):
                tri = (AB, C, EB) if k % 4 != 2 else (DB, F * 2, AB)
                chord([h(x, 1) for x in tri] + [h(tri[0], 2)], amp=0.36 + 0.01 * k, dur=1.0,
                      pedal=8.0, roll=0.06, accent=1.25)
                wave = sorted(h(x, n) for x in tri for n in (2, 3, 4))
                sweep(wave + wave[::-1][1:], 7.0, a0=0.13, a1=0.22, tail=1.0, rubato=0.26)
            goto(S["together"][0])
            heartbeat(AB, 32, amp=0.08)
            heartbeat(AB, 16, amp=0.07, una=True)
            heartbeat(AB, 16, amp=0.06, una=True, bass=True)
            chord(hs(AB, [1, 2, 3]) + [h(C, 2)], amp=0.12, dur=16.0, pedal=17.0, roll=0.25, una=True)
            goto(S["_end"][0])

        # ---- HIM: the tenor ---------------------------------------------------------
        @in_thread(name="piano_tenor")
        def him():
            ab_t = AB / 2  # tenor register of his series
            sleep(8.0)
            sing(ab_t, HEART, amp=0.21, pan=-0.08)
            sleep(8.0)
            sing(ab_t, HEART_OPEN, amp=0.22, pan=-0.08)
            goto(S["encounter"][0])
            sleep(8.0)
            sing(ab_t, HEART, amp=0.21, pan=-0.08)   # answering her
            sleep(8.0)
            sing(ab_t, HEART_OPEN, amp=0.22, pan=-0.08)
            goto(S["duet"][0])
            # canon: he enters 2 beats after her, then they trade
            sleep(2.0)
            sing(ab_t, HEART, amp=0.23, pan=-0.08)
            sing(ab_t, HEART_OPEN, amp=0.24, pan=-0.08)
            sleep(6.0)
            sing(DB / 2, HEART, amp=0.25, pan=-0.08)
            sing(ab_t, HEART_OPEN[:-1] + [(12, 1.0)], amp=0.26, pan=-0.08)
            sleep(8.0)
            sing(EB / 2, HEART_OPEN, amp=0.27, pan=-0.08)
            sing(ab_t, HEART, amp=0.26, pan=-0.08)
            goto(S["doubt"][0])
            # Doubt: his F-minor fragments
            for k in range(3):
                sleep(4.0)
                sing(F / 2, [(6, 1.0), (10, 1.5), (9, 1.5)] if k != 2 else
                     [(10, 1.0), (9, 1.0), (8, 2.0)], amp=0.17, una=True, pan=-0.08, pedal=4.5)
                sleep(8.0)
            goto(S["confession"][0])
            # Confession: his motif in octaves, then in stretto with hers
            sing(ab_t, HEART, amp=0.30, octave=True)
            sing(ab_t, HEART_OPEN, amp=0.32, octave=True)
            sleep(16.0)
            sing(ab_t, HEART, amp=0.31, octave=True)
            sing(ab_t, HEART[:-1] + [(8, 6.0)], amp=0.30, octave=True, pedal=8.0)
            goto(S["together"][0])
            sleep(48.0)
            sing(ab_t, [(6, 2.0), (8, 2.0), (10, 8.0)], amp=0.12, una=True, pedal=11.0)
            goto(S["_end"][0])

        # ---- HER: the soprano -------------------------------------------------------
        @in_thread(name="piano_rh")
        def her():
            goto(S["encounter"][0])
            sing(C, HEART, amp=0.22, pan=0.06)
            sleep(8.0)
            sing(C, HEART_OPEN, amp=0.23)
            sleep(8.0)
            goto(S["duet"][0])
            sing(C, HEART, amp=0.24)
            sing(C, HEART_OPEN, amp=0.25)
            sweep(hs(C, [8, 10, 12, 15, 16, 20, 24]), 2.0, a0=0.10, a1=0.18, rubato=0.3, tail=2.0)
            sing(DB, [(8, 2.0), (10, 2.0), (12, 2.0)], amp=0.24)
            sing(C, HEART, amp=0.26)
            sweep(hs(C, [24, 20, 16, 15, 12, 10, 8]), 2.0, a0=0.18, a1=0.10, rubato=0.3, tail=2.0)
            sing(C, [(10, 2.0), (12, 2.0), (16, 2.0)], amp=0.26)
            sing(EB, HEART, amp=0.27)
            sing(C, HEART_OPEN, amp=0.28)
            goto(S["doubt"][0])
            # Doubt: she drifts into the anxious 11/8 series -- questions without answers
            for k in range(3):
                f = D_ANX if k != 1 else C
                sing(f, [(6, 1.0), (10, 2.0), (11, 1.0)] if k != 1 else [(10, 1.0), (11, 1.0), (10, 2.0)],
                     amp=0.18, una=True)
                sleep(4.0)
                line([(h(f, 11), 0.5, 0.10), (h(f, 10), 0.5, 0.08), (None, 7.0, 0)], pedal=3.2, una=True, legato=1.38)
            goto(S["confession"][0])
            # Confession: her motif in octaves answering his, then together, fff
            sleep(16.0)
            sing(C, HEART, amp=0.33, octave=True)
            sing(C, HEART_OPEN, amp=0.35, octave=True)
            sleep(2.0)
            sing(C, HEART[:-1], amp=0.34, octave=True)
            sweep(sorted(set(round(x, 2) for x in hs(C, [8, 10, 12, 16, 20]) + hs(EB, [8, 10, 12, 16]))),
                  4.0, a0=0.22, a1=0.34, tail=2.0, rubato=0.3)
            line([(hs(C, [8, 10, 12, 16]), 2.0, 0.40, 1.3, 0.06)], pedal=4.8)
            goto(S["together"][0])
            # Together: both motifs at once, in thirds (her series over his)
            sing(C, HEART, amp=0.22, third=AB)
            sing(C, HEART_OPEN, amp=0.23, third=AB)
            sing(C, HEART, amp=0.21, third=AB)
            sing(C, HEART[:-1] + [(8, 2.0)], amp=0.19, third=AB)
            sing(C, HEART, amp=0.16, una=True, mult=2)
            sleep(8.0)
            # the shared note: 4 x C == 5 x Ab
            line([(h(C, 8), 8.0, 0.14)], pedal=14.0, una=True)
            goto(S["_end"][0])

    for name in ("alone", "encounter", "duet", "doubt", "confession", "together"):
        with section(name, beats=S[name][1] - S[name][0]):
            pass
