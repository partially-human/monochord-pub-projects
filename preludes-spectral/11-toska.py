"""Prélude Spectral No. 11 in G minor — "Toska" (Lento, con desiderio).

Emotional signature: TOSKA -- the Russian yearning for something distant and unreachable;
longing mixed with nostalgia, restlessness and hope.

Two harmonic keys sound in tandem throughout:
    HOME = G1 (49.0 Hz)  -- the near, earthly series
    FAR  = 7/4 x G       -- the septimal "far" series, a pitch the 12-tone piano does not own
Memorable elements:
  * THE REACHING LINE: a melody that climbs partial by partial (8-9-10-11-12 ... 13-14-15),
    always toward the octave 16, and always falls back before arriving.
  * THE FAR BELL: a soft high bell (partials 4+6 of the FAR series) tolling every two bars,
    out of tune with home in a way that sounds like distance.
  * THE STEPPE: wide left-hand arpeggios 1-3-5-8-10-8-5-3, open and vast.

Form (4/4, 60 bars, ~4:05):
  Steppe (1-8)       the steppe arpeggio and the far bell
  Reaching I (9-20)  the line climbs to 12, then 14, falls back; G <-> Eb (4/5)
  Dream (21-32)      the music *arrives* in the far key: una corda, the line reaches 16
  Reaching II (33-44) three keys at once (G + FAR + D); the climb to 15, collapse
  Return (45-52)     steppe and bell again
  Coda (53-60)       the last reach -- 16 attained, ppp, over both series
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spectral_piano import *  # noqa: E402,F403

G = 48.9994          # G1 home
FAR = G * 7 / 4      # septimal far key (~F2 -31 cents)
FAR_LO = FAR / 2
EB = G * 4 / 5       # Eb1
D = G * 3 / 2        # D2
C = G * 4 / 3        # C2

STEPPE = [1, 3, 5, 8, 10, 8, 5, 3]
REACH_A = [(8, 1), (9, 0.5), (10, 1.5), (9, 0.5), (10, 0.5), (11, 1), (12, 3), (11, 0.5),
           (10, 0.5), (9, 1), (8, 4), (None, 2)]
REACH_B = [(10, 1), (11, 0.5), (12, 1.5), (11, 0.5), (12, 0.5), (13, 1), (14, 3), (13, 0.5),
           (12, 0.5), (11, 1), (10, 4), (None, 2)]
REACH_C = [(12, 1), (13, 0.5), (14, 1.5), (13, 0.5), (14, 0.5), (15, 1.5), (14, 0.5), (15, 2.0),
           (None, 0.5), (15, 1.0), (14, 1.0), (12, 1.0), (10, 1.0), (8, 3.5)]

S = marks([("steppe", 32), ("reach1", 48), ("dream", 48), ("reach2", 48), ("return", 32), ("coda", 32)])

PHRASES = (
    [(16, 54, 0.04, 0.10, 0.08), (16, 54, 0.04, 0.16)]
    + [(16, 60, 0.12, 0.14)] * 2 + [(16, 62, 0.14, 0.24)]
    + [(16, 50, 0.06, 0.12, 0.10), (16, 52, 0.08, 0.10), (16, 48, 0.04, 0.26)]
    + [(16, 70, 0.14, 0.10), (16, 78, 0.18, 0.10), (16, 70, 0.10, 0.42)]
    + [(16, 52, 0.04, 0.10), (16, 50, 0.04, 0.20)]
    + [(16, 46, 0.03, 0.18), (16, 40, 0.0, 0.40)]
)


def steppe(f, beats, amp=0.10, bass=None, una=False, add=None):
    pat = hs(f, STEPPE)
    if add is not None:
        pat[4] = h(add, 3)
        pat[2] = h(add, 2)
    bass_amp = (amp * 1.72) if bass is None else float(bass)
    arch_weights = (0.94, 0.94, 0.98, 1.04, 0.96, 0.90, 0.88)
    nbars = max(1, int(round(float(beats) / 4.0)))
    for b_idx in range(nbars):
        even_bar = (b_idx % 2 == 0)
        piano_note(
            pat[0],
            amp=bass_amp * (1.04 if even_bar else 0.94),
            dur=3.5,
            pedal=4.16,
            accent=1.10 if even_bar else 1.02,
            una=una,
        )
        if even_bar:
            piano_note(
                h(f, 2),
                amp=bass_amp * 0.34,
                dur=3.4,
                pedal=4.16,
                accent=0.95,
                una=una,
            )
        sleep(0.5)
        for j in range(1, 8):
            rem_bar = 4.0 - j * 0.5
            ped = rem_bar + 0.16
            acc = 1.05 if j == 4 else 0.94
            piano_note(
                pat[j],
                amp=amp * arch_weights[j - 1],
                dur=0.5,
                pedal=ped,
                accent=acc,
                una=una,
                rich=True,
                in_sweep=(j in (2, 4)),
            )
            sleep(0.5)


def far_bell(amp=0.07, f=FAR):
    piano_note(h(f, 4), amp=amp, dur=4.0, pedal=6.2, una=True)
    piano_note(h(f, 6), amp=amp * 0.76, dur=3.5, pedal=5.2, una=True)


def reach(f, cells, amp=0.22, una=False, octave=False, harmony=None, pedal=5.0):
    ev = []
    top_p = max(p for p, _ in cells if p is not None)
    for i, (p, d) in enumerate(cells):
        if p is None:
            ev.append((None, d, 0))
            continue
        x = h(f, p)
        rise = (p - 8) / max(1.0, top_p - 8)
        a = amp * (0.82 + 0.30 * rise)
        notes = [x / 2, x] if octave else [x]
        if harmony is not None and d >= 3:
            notes.insert(0, h(harmony, 6))
        ev.append((notes if len(notes) > 1 else x, d, a, 1.12 if p == top_p else 0.98, 0.03))
    line(ev, pedal=pedal, una=una, legato=1.38)


# Explicit phrase-and-harmony damper-pedal plan: (fundamentals, beats, amp[, clears_to_dry_after])
PEDAL_PLAN = [
    # Steppe (0-32): two-bar spans matching the far_bell tolls over 4-beat steppe bars
    ([G, FAR], 8, 0.044),
    ([G, FAR], 8, 0.045),
    ([G, FAR], 8, 0.046),
    ([G, FAR], 8, 0.044, True),
    # Reaching I (32-80): three 16-beat reaches (G -> Eb -> G), clearing cleanly at each key change
    ([G, FAR], 8, 0.047),
    (G, 8, 0.046, True),
    ([EB, FAR], 8, 0.047),
    (EB, 8, 0.046, True),
    ([G, FAR], 8, 0.049),
    (G, 8, 0.047, True),
    # Dream (80-128): six 8-beat una corda rocking waves in the septimal FAR key
    (FAR, 8, 0.042),
    (FAR, 8, 0.044),
    (FAR, 8, 0.043),
    (FAR, 8, 0.044),
    (FAR, 8, 0.045),
    (FAR, 8, 0.042, True),
    # Reaching II (128-176): six 8-beat surging 3-series waves, clearing into Return
    ([G, FAR], 8, 0.056),
    ([G, D, FAR], 8, 0.058, True),
    ([G, D], 8, 0.059),
    ([G, D, FAR], 8, 0.060, True),
    ([EB, FAR], 8, 0.062),
    ([EB, D, FAR], 8, 0.058, True),
    # Return (176-208): steppe and far bell return in four 8-beat spans, clearing into Coda
    ([G, FAR], 8, 0.044),
    ([G, FAR], 8, 0.046),
    ([G, FAR], 8, 0.045),
    ([G, FAR], 8, 0.043, True),
    # Coda (208-240): una corda last reach to partial 16 and final tandem chord
    ([G, FAR], 8, 0.042),
    ([G, FAR], 8, 0.044),
    ([G, FAR], 16, 0.042),
]
set_pedal_plan(PEDAL_PLAN, coda_beat=208.0, bar_beats=4.0)


with run_track("render/11-toska.wav", play_after=False, midi="render/11-toska.mid", gain_db=5.5):
    use_time_signature(4)
    use_bpm(56)
    use_tempo_map(rubato_map(PHRASES), curve="cosine")

    with tone(), hall(send=0.32, room=0.90, damp=0.30):

        @in_thread(name="piano_pedal")
        def pedal_thread():
            for item in PEDAL_PLAN:
                fs, b, sc = item[0], float(item[1]), float(item[2])
                if fs is None or sc <= 0.0:
                    sleep(b)
                elif sc <= 0.054:
                    # Slow attack on upper singing partials so low bass keys never swell ~1s after onset
                    resonance(fs, b, amp=sc, attack=1.10, partials=(6, 8, 10, 12, 16))
                else:
                    resonance(fs, b, amp=sc, attack=0.95, partials=(6, 7, 8, 10, 12, 14, 16))
            goto(S["_end"][0])

        @in_thread(name="piano_bell")
        def bell():
            # the far bell tolls every 2 bars except in the dream (where we *are* far)
            def toll(n, amp):
                for _ in range(n):
                    far_bell(amp)
                    sleep(8.0)
            toll(4, 0.075)
            goto(S["reach1"][0])
            toll(6, 0.062)
            goto(S["reach2"][0])
            toll(6, 0.092)
            toll(4, 0.065)
            toll(3, 0.05)
            far_bell(0.06)
            goto(S["_end"][0])

        @in_thread(name="piano_lh")
        def left_hand():
            steppe(G, 32, amp=0.085, bass=0.155)
            goto(S["reach1"][0])
            for f in (G, EB, G):
                steppe(f, 16, amp=0.094, bass=0.17)
            goto(S["dream"][0])
            # Dream: the far key becomes home; gentle rocking chords, una corda
            for k in range(6):
                chord(hs(FAR_LO, [1, 2]), amp=0.115, dur=1.0, hold_dur=7.4, pedal=7.8, roll=0.12, una=True)
                figure(hs(FAR_LO, [3, 4, 5, 6, 8, 6, 5]), 7.0, step=1.0, amp=0.066, una=True, tail=0.14)
            goto(S["reach2"][0])
            # Reaching II: three keys at once, surging in 8-beat waves
            for k, (f, add) in enumerate(((G, FAR_LO), (G, D / 2), (EB, FAR_LO))):
                chord([h(f, 1), h(f, 2), h(add, 2)], amp=0.29 + 0.025 * k, dur=1.0, pedal=7.8,
                      roll=0.06, accent=1.18)
                wave = sorted(set(round(x, 2) for x in hs(f, [2, 3, 4, 5, 6, 8]) + hs(add, [2, 3, 4])))
                sweep(wave + wave[::-1][1:-1], 7.0, a0=0.12, a1=0.205, tail=1.8)
                chord([h(f, 1), h(D / 2, 2), h(f, 2), h(FAR_LO, 2)], amp=0.32 + 0.025 * k, dur=1.0,
                      pedal=7.8, roll=0.05, accent=1.22)
                sweep(sorted(wave)[::-1], 7.0, a0=0.205, a1=0.13, tail=1.8)
            goto(S["return"][0])
            steppe(G, 32, amp=0.085, bass=0.15, add=FAR_LO)
            goto(S["coda"][0])
            steppe(G, 16, amp=0.068, bass=0.118, una=True, add=FAR_LO)
            chord(hs(G, [1, 2, 3]) + [h(FAR_LO, 2)], amp=0.12, dur=16.0, pedal=18.0, roll=0.4, una=True)
            goto(S["_end"][0])

        @in_thread(name="piano_rh")
        def right_hand():
            sleep(16.0)
            line([(h(G, 8), 4.0, 0.12), (h(G, 9), 2.0, 0.11), (h(G, 10), 6.0, 0.13), (None, 4.0, 0)],
                 pedal=7.5, una=True)
            goto(S["reach1"][0])
            reach(G, REACH_A, amp=0.22, harmony=G)
            reach(EB * 5 / 4, REACH_A, amp=0.23, harmony=EB)   # same contour on G's major-third partner
            reach(G, REACH_B, amp=0.26, harmony=G)
            goto(S["dream"][0])
            # Dream: in the far key the line finally reaches 16 -- softly, una corda
            reach(FAR_LO * 2, [(8, 1), (9, 0.5), (10, 1.5), (12, 1.0), (14, 1.0), (15, 1.0), (16, 6), (None, 4)],
                  amp=0.17, una=True, pedal=6.8)
            reach(FAR_LO * 2, [(16, 2), (15, 1), (12, 1), (10, 2), (12, 2), (16, 4), (None, 4)],
                  amp=0.15, una=True, pedal=6.8)
            sweep(hs(FAR_LO, [16, 20, 24, 28, 32, 28, 24, 20]), 4.0, a0=0.06, a1=0.08, una=True, rubato=0.4, tail=2.4)
            line([(hs(FAR_LO, [12, 16]), 4.0, 0.10)], pedal=5.8, una=True)
            sleep(8.0)
            goto(S["reach2"][0])
            # Reaching II: in octaves, climbing to 15 -- and the fall
            reach(G, REACH_A[:-1] + [(None, 2)], amp=0.28, octave=True, pedal=4.8)
            reach(G, REACH_B, amp=0.31, octave=True, pedal=4.8)
            reach(G, REACH_C, amp=0.34, octave=True, pedal=4.8)
            goto(S["return"][0])
            sleep(8.0)
            reach(G, REACH_A, amp=0.18, pedal=4.8)
            sleep(8.0)
            goto(S["coda"][0])
            # the last reach: 16, at last, ppp
            reach(G, [(8, 2), (10, 2), (12, 2), (14, 1), (15, 1), (16, 12), (None, 12)],
                  amp=0.13, una=True, pedal=15.5)
            goto(S["_end"][0])

    for name in ("steppe", "reach1", "dream", "reach2", "return", "coda"):
        with section(name, beats=S[name][1] - S[name][0]):
            pass
