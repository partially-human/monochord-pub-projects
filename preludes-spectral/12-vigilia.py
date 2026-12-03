"""Prélude Spectral No. 12 in D minor — "Vigilia" (Campane — Corale — Tempesta).

Emotional signature: STORM AND PRAYER -- fear and faith wrestling through a night vigil.

Memorable elements:
  * THE PEAL: a four-note Russian bell motif 16-12-14-8, each note a bell chord
    (partials p/2, p, 3p/2) -- with the septimal 14th partial ringing "out of tune"
    like a real cast bell.  It opens, interrupts, and closes the piece.
  * THE CHORALE: a narrow, stepwise chant (partials 8-9-10-12) in open fourth/fifth
    harmony, prayed una corda in F; in the climax it returns fff over the storm.
  * THE STORM: left-hand triplet waves while the fundamental jolts by 16/15 and 9/8.

Form (4/4, 80 bars, ~5:05):
  Bells (1-8)        the peal fff, its echo pp
  Chorale I (9-24)   the chant on F (6/5), una corda; faint bells above
  Storm I (25-40)    keys jolting D -> Eb -> E -> F -> D; chant fragments in octaves; peal stabs
  Chorale II (41-48) the prayer resumes, shaken: F and E in tandem (16/15 clash)
  Storm II (49-64)   D + F + A, then + C (7/4): the peal in the bass, the chant fff on top
  Dawn (65-80)       D + F# (5/4): the chant in D major; the peal transfigured, pp
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spectral_piano import *  # noqa: E402,F403

D = 36.7081          # D1
F = D * 6 / 5        # F1 (prayer)
EB = D * 16 / 15
E = D * 9 / 8
A = D * 3 / 2
C7 = D * 7 / 4       # harmonic-seventh C
FS = D * 5 / 4       # F#1 (dawn)

PEAL = [(16, 2.0), (12, 2.0), (14, 2.0), (8, 2.0)]
CHANT = [(8, 2), (9, 1), (10, 1), (10, 2), (9, 2), (10, 1), (12, 1), (10, 2), (9, 2), (8, 2)]
CHANT2 = [(10, 2), (12, 1), (10, 1), (9, 2), (10, 2), (9, 1), (8, 1), (9, 2), (8, 4)]
VOICING = {8: [2, 5, 8], 9: [3, 6, 9], 10: [4, 6, 10], 12: [4, 8, 12], 14: [4, 7, 14], 15: [5, 10, 15],
           16: [4, 8, 16], 18: [6, 9, 18]}

S = marks([("bells", 32), ("chorale1", 64), ("storm1", 64), ("chorale2", 32), ("storm2", 64), ("dawn", 64)])

PHRASES = (
    [(16, 48, 0.02, 0.14, 0.0), (16, 46, 0.02, 0.30)]
    + [(16, 52, 0.05, 0.10, 0.08)] * 3 + [(16, 50, 0.04, 0.24)]
    + [(16, 134, 0.08, 0.06), (16, 144, 0.10, 0.08), (16, 150, 0.10, 0.10), (16, 120, 0.06, 0.45)]
    + [(16, 50, 0.04, 0.14, 0.10), (16, 48, 0.03, 0.34)]
    + [(16, 96, 0.08, 0.08), (16, 104, 0.10, 0.10), (16, 84, 0.06, 0.12), (16, 70, 0.04, 0.40)]
    + [(16, 50, 0.04, 0.10)] * 2 + [(16, 48, 0.03, 0.16), (16, 40, 0.0, 0.40)]
)


def peal(f, amp=0.42, aug=1.0, una=False, cells=PEAL, pedal=True):
    tot = sum(float(d) * aug for _, d in cells)
    el = 0.0
    for i, (p, d) in enumerate(cells):
        dur_i = float(d) * aug
        ns = [h(f, p / 2), h(f, p), h(f, p * 3 / 2)]
        rem = max(dur_i, tot - el)
        ped_i = (min(dur_i * 2.6, rem) + 0.55) if pedal else 0.0
        chord(ns, amp=amp * (1.08 if i == 0 else 1.0), dur=dur_i, pedal=ped_i,
              roll=0.012, accent=1.35 if amp > 0.2 else 1.0, una=una, top=1.25)
        el += dur_i


def chorale(f, cells, amp=0.20, una=True, mult=1):
    el = 0.0
    n = len(cells)
    for i, (s, d) in enumerate(cells):
        dur_i = float(d)
        ns = [h(f, x * mult) for x in VOICING[s]]
        phrase_end = (i == n - 1) or (abs((el + dur_i) % 8.0) < 1e-6)
        nxt_s = cells[i + 1][0] if i + 1 < n else s
        if phrase_end:
            ped = dur_i + max(1.60, dur_i * 0.75)
        elif abs(nxt_s - s) != 1:
            ped = dur_i + max(0.95, min(1.50, dur_i * 0.65))
        else:
            ped = dur_i + max(0.75, min(1.35, dur_i * 0.55))
        chord(ns, amp=amp, dur=dur_i, pedal=ped, roll=0.028, una=una, top=1.45,
              accent=1.04 if s >= 10 else 0.96)
        el += dur_i


def storm_bar(f, amp=0.16, beats=4.0, pedal_every=None):
    ped_span = beats if pedal_every is None else float(pedal_every)
    piano_note(h(f, 1), amp=amp * 2.0, dur=beats, pedal=ped_span + 0.10, accent=1.35)
    wave = hs(f, [2, 3, 4, 6, 8, 6])
    figure(wave, beats, step=1.0 / 3.0, amp=amp, amp_end=amp * 1.15, pedal_every=pedal_every,
           accent_every=3, accent=1.18, tail=0.12, rich=False)


# Explicit phrase-and-harmony damper-pedal plan: (fundamentals, beats, amp[, clears_to_dry_after])
PEDAL_PLAN = (
    # Bells (0-32): Russian bell peal on D (16-12-14-8) + lower-octave answer + una corda echoes
    [
        (D, 8, 0.074),
        (D, 8, 0.066),
        (D, 8, 0.050),
        (D, 8, 0.046, True),
    ]
    # Chorale I (32-96): 8-beat una corda prayer phrases on F; light, slow-blooming halo
    + [
        (F, 8, 0.044),
        (F, 8, 0.045),
        (F, 8, 0.044),
        (F, 8, 0.046),
        (F, 8, 0.046),
        (F, 8, 0.047),
        (F, 8, 0.045),
        ([F, D], 8, 0.043, True),
    ]
    # Storm I (96-160): 4-beat spans per key (D, Eb, E, D); cleared during unpedaled stabs/cascade (bar 2)
    + [
        span
        for k, f in enumerate((D, EB, E, D))
        for span in (
            ([f, f * 6 / 5], 4, 0.064 + 0.002 * k, True),
            (None, 4, 0.0, True),
            (f, 4, 0.062 + 0.002 * k),
            (f, 4, 0.068 + 0.002 * k, True),
        )
    ]
    # Chorale II (160-192): shaken una corda prayer in 8-beat phrases (F + E 16/15 clash, D bell)
    + [
        (F, 8, 0.044),
        ([F, E], 8, 0.046),
        ([D, E], 8, 0.047),
        ([E, F], 8, 0.044, True),
    ]
    # Storm II (192-256): 8-beat Russian bell peals + tandem spectral waves on [D, F, A] & [D, F, A, C7]
    + [
        ([D, F, A], 8, 0.072),
        ([D, F, A], 8, 0.074),
        ([D, F, A], 8, 0.076),
        ([D, F, A], 8, 0.078, True),
        ([D, F, A, C7], 8, 0.078),
        ([D, F, A, C7], 8, 0.080),
        ([D, F, A, C7], 8, 0.082),
        ([D, F, A, C7], 8, 0.080, True),
    ]
    # Dawn (256-320): 8-beat una corda phrases in D major ([D, FS]), transfigured bells fading to rest
    + [
        ([D, FS], 8, 0.046),
        ([D, FS], 8, 0.046),
        ([D, FS], 8, 0.045),
        ([D, FS], 8, 0.045),
        ([D, FS], 8, 0.046),
        ([D, FS], 8, 0.044),
        ([D, FS], 8, 0.043),
        ([D, FS], 8, 0.042),
    ]
)
set_pedal_plan(PEDAL_PLAN, coda_beat=256.0, bar_beats=4.0)


with run_track("render/12-vigilia.wav", play_after=False, midi="render/12-vigilia.mid", gain_db=2.4):
    use_time_signature(4)
    use_bpm(52)
    use_tempo_map(rubato_map(PHRASES), curve="cosine")

    with tone(), hall(send=0.30, room=0.90, damp=0.32):

        @in_thread(name="piano_pedal")
        def pedal_thread():
            pedal_part(PEDAL_PLAN)
            goto(S["_end"][0])

        @in_thread(name="piano_lh")
        def left_hand():
            # Bells: the peal in the bass, then its echo
            peal(D, amp=0.46)
            peal(D, amp=0.34, cells=[(8, 2.0), (6, 2.0), (7, 2.0), (4, 2.0)])
            peal(D, amp=0.16, una=True, cells=[(8, 4.0), (6, 4.0)])
            chord(hs(D, [1, 2]), amp=0.13, dur=8.0, pedal=8.0, una=True, cantabile_top=False, accent=0.92)
            goto(S["chorale1"][0])
            # Chorale I: soft una corda F bass support re-articulated on 8-beat phrase boundaries
            for k in range(8):
                chord(hs(F, [1, 2]), amp=0.108 + (0.008 if 4 <= k < 6 else 0.0),
                      dur=8.0, pedal=8.08, una=True, cantabile_top=False, accent=0.92)
            goto(S["storm1"][0])
            for f in (D, EB, E, D):
                for bar in range(4):
                    storm_bar(f, amp=0.15 + 0.01 * bar, pedal_every=2.0 if bar == 1 else None)
            goto(S["chorale2"][0])
            chord(hs(F, [1, 2]), amp=0.108, dur=8.0, pedal=8.08, una=True, cantabile_top=False, accent=0.92)
            chord([h(F, 1), h(E, 1), h(F, 2)], amp=0.112, dur=8.0, pedal=8.08, una=True,
                  cantabile_top=False, accent=0.92)
            peal(D, amp=0.22, cells=[(8, 2.0), (6, 2.0)], aug=1.0)
            chord([h(E, 1), h(F, 2)], amp=0.102, dur=6.0, pedal=6.08, una=True, cantabile_top=False, accent=0.90)
            chord(hs(F, [1, 2]), amp=0.098, dur=6.0, pedal=6.0, una=True, cantabile_top=False, accent=0.90)
            goto(S["storm2"][0])
            # Storm II: the peal in bass octaves, twice augmented, under storm waves
            for tandem in ((D, F, A), (D, F, A, C7)):
                for i, (p, d) in enumerate(PEAL):
                    bell = [h(D, p / 4), h(D, p / 2)] + [h(x, 1) for x in tandem[1:]]
                    chord(bell, amp=0.44, dur=0.5, pedal=8.12, roll=0.02, accent=1.4)
                    wave = sorted(h(x, n) for x in tandem for n in (2, 3, 4))
                    sweep(wave + wave[::-1][1:-1], 3.5, a0=0.15, a1=0.24, tail=1.8, rubato=0.2)
                    sweep(wave + wave[::-1][1:-1], 4.0, a0=0.22, a1=0.16, tail=1.2, rubato=0.2)
            goto(S["dawn"][0])
            # Dawn: gentle open fifths on D + F#, rocking in 8-beat phrases
            for k in range(8):
                piano_note(h(D, 1), amp=0.115 - 0.004 * k, dur=8.0, pedal=8.08, una=True, accent=0.92)
                figure([h(D, 2), h(FS, 2), h(D, 3), h(FS, 3), h(D, 4), h(D, 3)], 8.0, step=4 / 3.0,
                       amp=0.058 - 0.002 * k, una=True, tail=0.14)
            goto(S["_end"][0])

        @in_thread(name="piano_rh")
        def right_hand():
            # Bells: high peal answering the bass one beat later
            sleep(1.0)
            peal(D * 2, amp=0.36, cells=[(16, 2.0), (12, 2.0), (14, 2.0), (8, 1.0)])
            peal(D * 2, amp=0.22, cells=[(16, 2.0), (12, 2.0), (14, 2.0), (8, 2.0)])
            peal(D * 4, amp=0.07, una=True, cells=[(8, 4.0), (6, 4.0), (7, 4.0)])
            goto(S["chorale1"][0])
            chorale(F, CHANT, amp=0.18)
            chorale(F, CHANT2, amp=0.18)
            chorale(F, CHANT, amp=0.20)
            chorale(F, CHANT2[:-1] + [(8, 2)], amp=0.17)
            peal(D * 4, amp=0.05, una=True, cells=[(8, 1.0), (6, 1.0)])
            goto(S["storm1"][0])
            # Storm I: chant fragments in fff octaves, peal stabs, cascades
            for k, f in enumerate((D, EB, E, D)):
                mel = f * 6 / 5  # the chant on each key's minor third
                ev = [([h(mel, p) / 2, h(mel, p)], d * 0.5, 0.30 + 0.02 * k, 1.25) for p, d in CHANT[:6]]
                line(ev, pedal=2.6, legato=1.35)
                peal(f * 2, amp=0.36, cells=[(16, 0.5), (12, 0.5), (14, 0.5), (8, 0.5)], pedal=False)
                sweep(hs(f, [32, 28, 24, 21, 18, 16, 14, 12, 10, 9, 8, 7]), 3.0, a0=0.30, a1=0.18,
                      pedal=False, rubato=0.1)
                line([([h(f, 8), h(f, 12), h(f, 14)], 3.0, 0.36, 1.4)], pedal=4.2)
                goto(S["storm1"][0] + 16.0 * (k + 1))
            goto(S["chorale2"][0])
            # Chorale II: shaken prayer, F and E in tandem
            chorale(F, CHANT, amp=0.16)
            sleep(2.0)
            chorale(E, [(9, 2), (10, 2), (9, 2), (8, 4)], amp=0.15)
            sleep(2.0)
            line([(h(F, 8), 2.0, 0.12)], pedal=4.2, una=True)
            goto(S["storm2"][0])
            # Storm II: the chant fff in full chords on top -- the prayer over the storm
            chorale(F, CHANT, amp=0.40, una=False, mult=2)
            chorale(A, CHANT2, amp=0.42, una=False)
            chorale(F, CHANT, amp=0.44, una=False, mult=2)
            peal(D * 2, amp=0.46, cells=[(16, 2.0), (12, 2.0), (14, 2.0), (16, 10.0)])
            goto(S["dawn"][0])
            # Dawn: the chant in D major (D-series over F# tandem), bells far and calm
            chorale(D, CHANT, amp=0.18, mult=1)
            chorale(D, CHANT2, amp=0.17, mult=1)
            peal(D * 2, amp=0.08, una=True, cells=[(16, 2.0), (12, 2.0), (15, 2.0), (16, 2.0)])
            chorale(D, CHANT[:5] + [(8, 6)], amp=0.14)
            sleep(2.0)
            peal(D * 4, amp=0.05, una=True, cells=[(8, 6.0)])
            goto(S["_end"][0])

    for name in ("bells", "chorale1", "storm1", "chorale2", "storm2", "dawn"):
        with section(name, beats=S[name][1] - S[name][0]):
            pass
