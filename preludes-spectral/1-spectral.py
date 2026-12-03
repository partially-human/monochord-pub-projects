"""Prélude Spectral (After Chopin & Rachmaninoff) — Solo Piano on the Harmonic Series.

A Romantic solo piano prelude built entirely from pure integer partials (n * f0)
of the natural harmonic series:
  I.   Lento misterioso - Impetuoso: Single base frequency (F_D = 36.71 Hz, D1)
  II.  Agitato ed appassionato: Rapid dramatic shifts between single base frequencies
       (F_BB = 29.37 Hz -> F_F = 44.05 Hz -> F_EB = 39.16 Hz -> F_A = 55.06 Hz)
  III. Andante estatico, rubato: Two base frequencies sounding simultaneously
       (F_D + F_A, F_D + F_FS, F_F + F_A, F_BB + F_A)
  IV.  Presto con fuoco - Grandioso: Three & four simultaneous base frequencies
       (F_D + F_F + F_A minor bell triad; F_D + F_FS + F_A + F_C 4:5:6:7 tetrad)
       with virtuosic bursts and cadenza cascades
  V.   Lento - Smorzando: Dissolving back to the solitary fundamental F_D = 36.71 Hz
"""

import math
import os
import sys

from monochord import *

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import spectral_piano as sp

# Explicit damper-pedal spans (start_beat, end_beat, clears_to_dry_after)
_PEDAL_SPANS = [
    (0.0, 8.0, False),
    (8.0, 12.0, False),
    (12.0, 16.0, False),
    (16.0, 28.0, True),     # Clears to dry martellato Bar 8 (28..32)
    (28.0, 32.0, True),
    (32.0, 40.0, False),    # Clears at F_BB shift (40)
    (40.0, 46.0, False),
    (46.0, 52.0, False),    # Clears at F_F shift (52)
    (52.0, 56.0, True),     # Clears to dry martellato Bar 15a (56..57.5)
    (56.0, 57.5, True),
    (57.5, 60.0, False),    # Clears at F_EB shift (60)
    (60.0, 68.0, False),    # Clears at F_G shift (68)
    (68.0, 70.0, False),    # Clears at F_FS shift (70)
    (70.0, 72.0, False),    # Clears at F_A shift (72)
    (72.0, 80.0, False),    # Clears at Section III [F_D, F_A] (80)
    (80.0, 88.0, False),
    (88.0, 96.0, False),    # Clears at [F_D, F_FS] (96)
    (96.0, 102.0, False),
    (102.0, 108.0, False),  # Clears at [F_F, F_A] (108)
    (108.0, 114.0, False),  # Clears at [F_BB, F_A] (114)
    (114.0, 120.0, False),  # Clears at Section IV [F_D, F_F, F_A] (120)
    (120.0, 128.0, True),   # Clears to dry Bar 33a (128..130)
    (128.0, 130.0, True),
    (130.0, 136.0, False),  # Clears at 4-series Grandioso (136)
    (136.0, 144.0, False),
    (144.0, 152.0, False),
    (152.0, 161.0, True),   # Clears at Beat 161 cut-off polychord & silence
    (161.0, 164.0, True),
    (164.0, 168.0, False),  # Bar 42 [F_D, F_F] -> clears at Bar 43 pure F_D (168)
    (168.0, 172.0, False),
    (172.0, 192.0, False),
]
sp.set_pedal_spans(_PEDAL_SPANS, coda_beat=172.0, bar_beats=4.0)

# ============================================================================
# 1. HARMONIC SERIES FUNDAMENTALS (Hz) & HELPERS
# ============================================================================
# Primary base frequency: D1 = 36.7081 Hz (deep concert grand bass fundamental)
F_D = 36.7081
# Related base frequencies (derived by pure harmonic ratios from F_D):
F_BB = F_D * (4.0 / 5.0)    # 29.3665 Hz (~Bb0, sub-major third / tragic flat-VI)
F_EB = F_D * (16.0 / 15.0)  # 39.1553 Hz (~Eb1, dark Neapolitan flat-II)
F_F = F_D * (6.0 / 5.0)     # 44.0497 Hz (~F1, stormy minor third)
F_FS = F_D * (5.0 / 4.0)    # 45.8851 Hz (~F#1, luminous major third)
F_G = F_D * (4.0 / 3.0)     # 48.9441 Hz (~G1, subdominant fourth)
F_A = F_D * (3.0 / 2.0)     # 55.0622 Hz (~A1, dominant fifth)
F_C = F_D * (7.0 / 4.0)     # 64.2392 Hz (~C2, harmonic seventh)


def h(f0, n):
    """Return the n-th harmonic partial frequency (n * f0) in Hz."""
    return float(f0) * float(n)


def hs(f0, ns):
    """Return a list of harmonic partial frequencies [n * f0 for n in ns]."""
    return [float(f0) * float(n) for n in ns]


def clamp(val, low, high):
    return max(low, min(high, val))


# ============================================================================
# 2. GRAND PIANO SYNTHESIS & DAMPER PEDAL ENGINE
# ============================================================================
def piano_note(
    freq,
    amp=0.22,
    dur=0.5,
    pedal_tail=0.0,
    accent=1.0,
    pan_offset=0.0,
    una_corda=False,
    rich_unison=True,
    in_sweep=False,
):
    """Play a resonant Julius Blüthner Concert Grand note at exact frequency `freq` (Hz)
    via the shared `spectral_piano` engine.
    """
    sp.piano_note(
        freq,
        amp=amp,
        dur=dur,
        pedal=pedal_tail,
        accent=accent,
        una=una_corda,
        pan_offset=pan_offset,
        rich=rich_unison,
        in_sweep=in_sweep,
    )


def piano_chord(
    freqs,
    amp=0.26,
    dur=1.0,
    pedal_tail=0.0,
    roll_beats=0.0,
    accent=1.0,
    una_corda=False,
    top_voicing=1.34,
):
    """Play a multi-note piano chord (optionally rolled/arpeggiated) advancing time by `dur`.

    Voices the top soprano melody and deep bass bell with Rachmaninoff concert projection
    while keeping inner voices translucent, and forwards hammer accent bite.
    """
    notes = sorted(float(f) for f in freqs)
    n = len(notes)
    if n == 0:
        sleep(dur)
        return

    # Scale per-voice amplitude gently for chord density
    per_note_amp = amp / (n ** 0.68)
    max_roll = min(roll_beats, dur * 0.45) if n > 1 else 0.0
    step = (max_roll / (n - 1)) if (n > 1 and max_roll > 0.0) else 0.0

    elapsed = 0.0
    for idx, f in enumerate(notes):
        # Voice outer notes (bass bell + soprano melody) prominently like Rachmaninoff
        if idx == n - 1 and n > 1:
            voice_w = top_voicing
            note_acc = accent * 1.08
        elif idx == 0 and n > 2:
            voice_w = 1.18
            note_acc = accent * 1.04
        else:
            voice_w = 0.78
            note_acc = max(0.88, accent * 0.92)

        rem_dur = max(0.05, dur - elapsed)
        rem_pedal = max(0.0, pedal_tail - elapsed) if pedal_tail > 0.0 else 0.0
        piano_note(
            f,
            amp=per_note_amp * voice_w,
            dur=rem_dur,
            pedal_tail=rem_pedal,
            accent=note_acc,
            una_corda=una_corda,
            rich_unison=(n <= 4),
        )
        if step > 0.0 and idx < n - 1:
            sleep(step)
            elapsed += step

    sleep(max(0.0, dur - elapsed))


def play_pedal_sweep(
    freqs,
    total_beats,
    amp_start=0.14,
    amp_end=0.26,
    pedal_hold=True,
    extra_tail=1.5,
    una_corda=False,
    accent_every=4,
    rubato=0.28,
    surge=1.35,
):
    """Play an impulsive, rubato-shaped arpeggio or virtuosic burst summing to `total_beats`.

    Imitates Rachmaninoff's agogic phrasing: a slight tenuto hesitation on the initial anchor
    note, an impulsive rush through the middle of the figure, and a singing arrival on the peak,
    paired with non-linear dynamic surging and crisp structural accents.
    """
    n = len(freqs)
    if n == 0:
        sleep(total_beats)
        return

    # Compute micro-rubato step weights that sum strictly to total_beats
    raw_weights = []
    for i in range(n):
        prog = i / float(max(1, n - 1))
        if n >= 4 and rubato > 0.0:
            w = 1.0 - rubato * 0.32 * math.sin(math.pi * prog)
            if i == 0:
                w += rubato * 0.38  # agogic tenuto on first note
            elif i == n - 1:
                w += rubato * 0.30  # expressive broadening on arrival note
        else:
            w = 1.0
        raw_weights.append(max(0.45, w))

    w_sum = sum(raw_weights)
    steps = [(w / w_sum) * total_beats for w in raw_weights]

    elapsed = 0.0
    for i, f in enumerate(freqs):
        prog = i / float(max(1, n - 1))
        # Non-linear impulsive dynamic curve
        shaped_prog = prog ** surge if amp_end >= amp_start else 1.0 - ((1.0 - prog) ** surge)
        cur_amp = amp_start + (amp_end - amp_start) * shaped_prog

        if i == 0:
            acc = 1.22
        elif i == n - 1:
            acc = 1.32 if amp_end >= amp_start else 1.12
        elif accent_every and i % accent_every == 0:
            acc = 1.24
        else:
            acc = 0.90

        step = steps[i]
        rem_in_sweep = max(0.05, total_beats - elapsed)
        tail = (rem_in_sweep + max(float(extra_tail), 2.2)) if pedal_hold else 0.0
        piano_note(
            f,
            amp=cur_amp,
            dur=step,
            pedal_tail=tail,
            accent=acc,
            una_corda=una_corda,
            rich_unison=(step >= 0.16),
            in_sweep=True,
        )
        sleep(step)
        elapsed += step


def pedal_resonance_swell(fundamentals, dur_beats, amp=0.055, attack_beats=0.35):
    """Sympathetic open-string resonance when the damper pedal is depressed."""
    sp.resonance(fundamentals, dur_beats, amp=amp, attack=attack_beats)


# ============================================================================
# 3. MAIN COMPOSITION TIMELINE
# ============================================================================
with run_track("render/1-spectral.wav", play_after=False, midi="render/1-spectral.mid", gain_db=1.8):
    use_time_signature(4)
    use_bpm(72)

    # Continuous Rachmaninoff rubato conductor map spanning all 192 beats (48 bars):
    # Extreme agogic elasticity: lingering sensitive hesitations, impulsive stretto surges,
    # sudden ritenuto breaths before climactic downbeats, and thunderous bell expansions.
    use_tempo_map(
        [
            # Section I: Lento misterioso -> Impulsive Rachmaninoff burst -> Subito lento (Beats 0-40)
            (0, 50),
            (3, 68),    # Swell into grace-note sigh
            (5, 48),    # Sensitive agogic hesitation on mordent
            (8, 76),    # Passionate push through ascending sixths
            (12, 64),
            (15, 46),   # Dark brooding pullback on prime partials 19 -> 17 -> 16
            (16, 108),  # Sudden impulsive springboard!
            (20, 146),  # Blazing virtuosic harmonic burst!
            (24, 96),   # Momentary crest expansion
            (27, 138),  # Second impulsive rush
            (28, 62),   # Subito pesante for dry martellato hammer chords!
            (31, 44),   # Breathless silence
            (32, 46),   # Intimate whispered una corda sensitivity
            (37, 58),
            (39, 48),   # Agogic pause before Section II eruption
            (40, 114),
            # Section II: Agitato ed appassionato — impulsive dramatic shifts (Beats 40-80)
            (44, 138),  # Surge on F_BB octaves
            (47, 94),   # Tenuto broadening on high partial 26
            (48, 144),  # Impulsive triplet turn rush
            (52, 118),  # Shift to F_F
            (56, 134),  # Crisp martellato chords
            (58, 158),  # Blazing 20-note descending cascade!
            (60, 52),   # Subito meno mosso, intimo on dark Neapolitan F_EB!
            (64, 64),
            (67, 46),   # Whispered hesitation before dominant storm
            (68, 104),  # Impulsive accelerando on F_G -> F_FS -> F_A
            (72, 136),
            (75, 156),  # Sparkling trill climax
            (79, 72),   # Grand broadening into Section III
            (80, 74),
            # Section III: Andante estatico, molto rubato — Dual base frequencies (Beats 80-120)
            (84, 98),   # Passionate vocal swell
            (88, 68),   # Sensitive lingering on peak chord
            (92, 106),  # Second ecstatic arch
            (95, 72),   # Delicate fioritura rubato
            (96, 82),   # Luminous 4:5 poly-series (F_D + F_FS)
            (100, 128), # Sparkling dual-series cascade rush
            (104, 76),  # Lush resolving breadth
            (108, 92),  # Stringendo buildup (F_F + F_A -> F_BB + F_A)
            (114, 124),
            (118, 152), # Torrential rush into climax!
            (119.5, 84),# Agogic cliff-edge breath before Section IV!
            (120, 138),
            # Section IV: Presto con fuoco -> Grandioso 3 & 4 series -> Cadenza (Beats 120-164)
            (124, 154), # Blazing Russian bell runs
            (128, 108), # Sharp martellato syncopation
            (132, 158), # Sweeping 3-series torrent
            (135.5, 78),# Titanic breath before 4-series Grandioso!
            (136, 86),  # Broad Rachmaninoff Grandioso on 4 simultaneous series (4:5:6:7)
            (141, 104),
            (144, 78),  # Colossal bell-chord weight
            (148, 118), # Ecstatic 4-series cascade
            (151, 82),  # Coiling for cadenza
            (152, 156), # Virtuosic cadenza eruption!
            (157, 168), # Blistering spectral tremolo & plunge
            (161, 64),  # Violent cut-off polychord!
            (164, 52),
            # Section V: Lento - Smorzando — Dissolution to single fundamental (Beats 164-192)
            (170, 56),
            (176, 48),
            (184, 42),
            (192, 36),
        ],
        curve="cosine",
    )

    with sp.tone(), sp.hall(send=0.28, room=0.86, damp=0.28, trim=0.78):
        # --------------------------------------------------------------------
        # PEDAL THREAD: Sympathetic open-string resonance & pedal changes
        # --------------------------------------------------------------------
        @in_thread(name="piano_pedal")
        def piano_pedal_part():
            # --- SECTION I (Beats 0-40): Single base frequency F_D ---
            pedal_resonance_swell(F_D, 8.0, amp=0.055)   # Bars 1-2: deep D1 pedal
            pedal_resonance_swell(F_D, 4.0, amp=0.050)   # Bar 3
            pedal_resonance_swell(F_D, 4.0, amp=0.055)   # Bar 4
            pedal_resonance_swell(F_D, 12.0, amp=0.070)  # Bars 5-7: long pedal for harmonic burst!
            sleep(4.0)                                   # Bar 8: PEDAL UP (secco martellato!)
            pedal_resonance_swell(F_D, 8.0, amp=0.045)   # Bars 9-10: una corda mystery

            # --- SECTION II (Beats 40-80): Shifting base frequencies ---
            pedal_resonance_swell(F_BB, 6.0, amp=0.065)  # Bars 11-12a: F_BB (29.37 Hz)
            pedal_resonance_swell(F_BB, 6.0, amp=0.070)  # Bars 12b-13: F_BB
            pedal_resonance_swell(F_F, 4.0, amp=0.068)   # Bar 14: shift to F_F (44.05 Hz)
            sleep(1.5)                                   # Bar 15a: dry staccato burst
            pedal_resonance_swell(F_F, 2.5, amp=0.072)   # Bar 15b: cadenza sweep pedal
            pedal_resonance_swell(F_EB, 8.0, amp=0.050)  # Bars 16-17: dark F_EB (39.16 Hz)
            pedal_resonance_swell(F_G, 2.0, amp=0.060)   # Bar 18a: F_G
            pedal_resonance_swell(F_FS, 2.0, amp=0.065)  # Bar 18b: F_FS
            pedal_resonance_swell(F_A, 8.0, amp=0.075)   # Bars 19-20: Dominant F_A pedal

            # --- SECTION III (Beats 80-120): Two simultaneous base frequencies ---
            pedal_resonance_swell([F_D, F_A], 8.0, amp=0.065)    # Bars 21-22: F_D + F_A
            pedal_resonance_swell([F_D, F_A], 8.0, amp=0.070)    # Bars 23-24: F_D + F_A
            pedal_resonance_swell([F_D, F_FS], 6.0, amp=0.068)   # Bars 25-26a: F_D + F_FS
            pedal_resonance_swell([F_D, F_FS], 6.0, amp=0.072)   # Bars 26b-27: F_D + F_FS
            pedal_resonance_swell([F_F, F_A], 6.0, amp=0.072)    # Bars 28-29a: F_F + F_A
            pedal_resonance_swell([F_BB, F_A], 6.0, amp=0.078)   # Bars 29b-30: F_BB + F_A

            # --- SECTION IV (Beats 120-164): 3 & 4 simultaneous base frequencies ---
            pedal_resonance_swell([F_D, F_F, F_A], 8.0, amp=0.082)           # Bars 31-32: 3 series
            sleep(2.0)                                                       # Bar 33a: dry rhythmic chords
            pedal_resonance_swell([F_D, F_F, F_A], 6.0, amp=0.085)           # Bars 33b-34: 3 series torrent
            pedal_resonance_swell([F_D, F_FS, F_A, F_C], 8.0, amp=0.090)     # Bars 35-36: 4 series grandioso!
            pedal_resonance_swell([F_D, F_FS, F_A, F_C], 8.0, amp=0.090)     # Bars 37-38: 4 series climax!
            pedal_resonance_swell([F_D, F_FS, F_A, F_C], 9.0, amp=0.085)     # Bars 39-41a: cadenza pedal
            sleep(3.0)                                                       # Bar 41b: cut-off & dramatic silence!

            # --- SECTION V (Beats 164-192): Dissolution to single base frequency F_D ---
            pedal_resonance_swell([F_D, F_F], 4.0, amp=0.048)    # Bar 42: fading ghost of F_F
            pedal_resonance_swell(F_D, 4.0, amp=0.045)           # Bar 43: pure F_D returns
            pedal_resonance_swell(F_D, 20.0, amp=0.052)          # Bars 44-48: unbroken 20-beat pedal

        # --------------------------------------------------------------------
        # LEFT HAND THREAD: Deep bass fundamentals, rolling waves, octaves
        # --------------------------------------------------------------------
        @in_thread(name="piano_lh")
        def piano_lh_part():
            # === SECTION I (Beats 0-40): Single Base Frequency F_D ===
            # Bar 1 (4 beats): Deep solitary fundamental octave [1, 2] + fifth [3, 4]
            piano_chord(hs(F_D, [1, 2]), amp=0.28, dur=2.0, pedal_tail=8.0, roll_beats=0.08)
            play_pedal_sweep(hs(F_D, [2, 3, 4, 6]), 2.0, amp_start=0.14, amp_end=0.20, extra_tail=6.0)

            # Bar 2 (4 beats): Undulating low partials 1..8
            play_pedal_sweep(hs(F_D, [1, 2, 3, 4, 6, 8, 6, 4]), 4.0, amp_start=0.15, amp_end=0.21, extra_tail=4.0)

            # Bar 3 (4 beats): Bringing out the 5th and 7th partials in tenor/bass
            piano_chord(hs(F_D, [1, 2, 3]), amp=0.22, dur=1.0, pedal_tail=4.0)
            play_pedal_sweep(hs(F_D, [3, 4, 5, 6, 7, 6]), 3.0, amp_start=0.14, amp_end=0.20, extra_tail=2.0)

            # Bar 4 (4 beats): Darker upper-bass partials (6, 7, 9, 10, 12)
            piano_chord(hs(F_D, [2, 3, 6]), amp=0.22, dur=1.0, pedal_tail=4.0)
            play_pedal_sweep(hs(F_D, [4, 6, 7, 9, 10, 8]), 3.0, amp_start=0.15, amp_end=0.21, extra_tail=2.0)

            # Bars 5-7 (12 beats): Impulsive surge! Deep fz octave then rolling Chopin waves
            piano_chord(hs(F_D, [1, 2, 3, 4]), amp=0.34, dur=1.5, pedal_tail=12.0, roll_beats=0.06)
            play_pedal_sweep(
                hs(F_D, [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 10, 8, 6, 4]),
                4.5,
                amp_start=0.18,
                amp_end=0.28,
                extra_tail=7.5,
            )
            play_pedal_sweep(
                hs(F_D, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 9, 7, 6, 4, 3, 2]),
                6.0,
                amp_start=0.22,
                amp_end=0.18,
                extra_tail=2.5,
            )

            # Bar 8 (4 beats): Sudden dramatic shift — PEDAL UP! Three dry martellato chords
            for ch in [[3, 7, 10], [4, 7, 11], [3, 6, 9]]:
                piano_chord(hs(F_D, ch), amp=0.31, dur=0.75, pedal_tail=0.0, accent=1.28)
                sleep(0.25)
            sleep(1.0)  # Dramatic breath pause

            # Bars 9-10 (8 beats): Subito pp una corda — floating harmonics over [1, 2]
            piano_chord(hs(F_D, [1, 2]), amp=0.13, dur=2.0, pedal_tail=8.0, una_corda=True)
            play_pedal_sweep(
                hs(F_D, [3, 4, 5, 7, 8, 7, 5, 4, 3, 2, 3, 4]),
                6.0,
                amp_start=0.09,
                amp_end=0.13,
                una_corda=True,
                extra_tail=2.0,
                rubato=0.35,
            )

            # === SECTION II (Beats 40-80): Shifting Single Base Frequencies ===
            # Bars 11-13 (12 beats): SHIFT 1 -> F_BB (29.37 Hz, Bb0) — Revolutionary rolling waves
            for bar_i in range(3):
                piano_chord(hs(F_BB, [1, 2, 3]), amp=0.32, dur=0.75, pedal_tail=4.0, roll_beats=0.04, accent=1.22)
                play_pedal_sweep(
                    hs(F_BB, [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 9, 7, 5]),
                    3.25,
                    amp_start=0.18 + 0.02 * bar_i,
                    amp_end=0.27 + 0.02 * bar_i,
                    extra_tail=1.5,
                    rubato=0.32,
                )

            # Bars 14-15 (8 beats): SHIFT 2 -> F_F (44.05 Hz, F1) — Fiery syncopated bass & burst
            piano_chord(hs(F_F, [1, 2, 3]), amp=0.33, dur=1.0, pedal_tail=4.0, accent=1.24)
            play_pedal_sweep(hs(F_F, [2, 3, 4, 5, 6, 7, 8, 9, 7, 5, 4, 3]), 3.0, amp_start=0.20, amp_end=0.28, extra_tail=1.5)
            # Bar 15a (1.5 beats): Unpedaled martellato bursts!
            for ch in [[2, 5, 7], [3, 6, 9], [2, 4, 7]]:
                piano_chord(hs(F_F, ch), amp=0.31, dur=0.5, pedal_tail=0.0, accent=1.30)
            # Bar 15b (2.5 beats): Deep bass anchor under RH cadenza burst
            piano_chord(hs(F_F, [1, 2, 3, 4]), amp=0.34, dur=2.5, pedal_tail=3.0, roll_beats=0.05, accent=1.25)

            # Bars 16-17 (8 beats): SHIFT 3 -> Subito pp on dark Neapolitan F_EB (39.16 Hz)
            piano_chord(hs(F_EB, [1, 2]), amp=0.13, dur=2.0, pedal_tail=8.0, una_corda=True)
            piano_chord(hs(F_EB, [3, 5, 7]), amp=0.12, dur=2.0, pedal_tail=6.0, roll_beats=0.14, una_corda=True)
            piano_chord(hs(F_EB, [1, 3, 4]), amp=0.13, dur=2.0, pedal_tail=4.0, una_corda=True)
            play_pedal_sweep(hs(F_EB, [2, 3, 5, 7, 8, 7, 5, 3]), 2.0, amp_start=0.10, amp_end=0.14, una_corda=True, extra_tail=1.5, rubato=0.36)

            # Bars 18-20 (12 beats): SHIFT 4 -> Rapid dominant buildup (F_G -> F_FS -> F_A)
            play_pedal_sweep(hs(F_G, [1, 2, 3, 4, 5, 6, 7, 8]), 2.0, amp_start=0.20, amp_end=0.26, extra_tail=1.0)
            play_pedal_sweep(hs(F_FS, [1, 2, 3, 4, 5, 6, 7, 9]), 2.0, amp_start=0.22, amp_end=0.28, extra_tail=1.0)
            # Bars 19-20 (8 beats): Thunderous dominant pedal on F_A (55.06 Hz)
            piano_chord(hs(F_A, [1, 2, 3]), amp=0.33, dur=1.5, pedal_tail=8.0, roll_beats=0.05)
            play_pedal_sweep(
                hs(F_A, [2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 7, 6, 4]),
                4.5,
                amp_start=0.20,
                amp_end=0.28,
                extra_tail=3.5,
            )
            piano_chord(hs(F_A, [1, 2, 4, 7]), amp=0.28, dur=2.0, pedal_tail=2.5, roll_beats=0.08)

            # === SECTION III (Beats 80-120): Dual Simultaneous Base Frequencies ===
            # Bars 21-24 (16 beats): DUAL SERIES I (F_D + F_A simultaneously)
            # LH weaves wide Chopin arpeggio waves on F_D while cross-tolling F_A
            for b in range(4):
                f_base = F_D if b % 2 == 0 else F_A
                f_comp = F_A if b % 2 == 0 else F_D
                piano_chord([h(F_D, 1), h(F_D, 2), h(F_A, 1)], amp=0.24, dur=0.75, pedal_tail=4.0, roll_beats=0.06)
                wave = [
                    h(f_base, 2), h(f_base, 3), h(f_comp, 2), h(f_base, 4),
                    h(f_base, 5), h(f_comp, 3), h(f_base, 6), h(f_base, 7),
                    h(f_comp, 4), h(f_base, 8), h(f_base, 6), h(f_comp, 3),
                    h(f_base, 4),
                ]
                play_pedal_sweep(wave, 3.25, amp_start=0.15, amp_end=0.22, extra_tail=1.5)

            # Bars 25-27 (12 beats): DUAL SERIES II (F_D + F_FS — 4:5 Major-Third Poly-Series)
            for b in range(3):
                piano_chord([h(F_D, 1), h(F_FS, 1), h(F_D, 2)], amp=0.25, dur=0.75, pedal_tail=4.0, roll_beats=0.05)
                wave = [
                    h(F_D, 2), h(F_FS, 2), h(F_D, 3), h(F_FS, 3),
                    h(F_D, 4), h(F_FS, 4), h(F_D, 5), h(F_FS, 5),
                    h(F_D, 6), h(F_FS, 6), h(F_D, 5), h(F_FS, 4),
                    h(F_D, 3),
                ]
                play_pedal_sweep(wave, 3.25, amp_start=0.16, amp_end=0.24, extra_tail=1.5)

            # Bars 28-30 (12 beats): DUAL SERIES III (F_F + F_A, then F_BB + F_A crescendo)
            for f_low in [F_F, F_BB, F_BB]:
                piano_chord([h(f_low, 1), h(F_A, 1), h(f_low, 2)], amp=0.28, dur=0.75, pedal_tail=4.0, roll_beats=0.05)
                wave = [
                    h(f_low, 2), h(F_A, 2), h(f_low, 3), h(F_A, 3),
                    h(f_low, 4), h(F_A, 4), h(f_low, 5), h(F_A, 5),
                    h(f_low, 6), h(F_A, 6), h(f_low, 7), h(F_A, 5),
                    h(f_low, 4),
                ]
                play_pedal_sweep(wave, 3.25, amp_start=0.19, amp_end=0.28, extra_tail=1.5)

            # === SECTION IV (Beats 120-164): 3 & 4 Simultaneous Base Frequencies + Virtuoso Climax ===
            # Bars 31-32 (8 beats): TRIPLE SERIES (F_D + F_F + F_A) — Minor-Bell Polychord Storm
            for _ in range(2):
                piano_chord([h(F_D, 1), h(F_F, 1), h(F_A, 1), h(F_D, 2)], amp=0.34, dur=1.0, pedal_tail=4.0, roll_beats=0.05)
                tri_wave = [
                    h(F_D, 2), h(F_F, 2), h(F_A, 2), h(F_D, 3),
                    h(F_F, 3), h(F_A, 3), h(F_D, 4), h(F_F, 4),
                    h(F_A, 4), h(F_D, 5), h(F_F, 5), h(F_A, 5),
                ]
                play_pedal_sweep(tri_wave, 3.0, amp_start=0.20, amp_end=0.28, extra_tail=1.5)

            # Bar 33a (2 beats): Unpedaled interlocking rhythmic hammer chords across 3 series!
            for idx in range(4):
                piano_chord(
                    [h(F_D, 2 + (idx % 2)), h(F_F, 2 + (idx % 2)), h(F_A, 2)],
                    amp=0.31,
                    dur=0.5,
                    pedal_tail=0.0,
                    accent=1.18,
                )
            # Bars 33b-34 (6 beats): Sweeping bass ascent across all 3 series
            piano_chord([h(F_D, 1), h(F_F, 1), h(F_A, 1)], amp=0.34, dur=1.0, pedal_tail=6.0)
            play_pedal_sweep(
                [
                    h(F_D, 2), h(F_F, 2), h(F_A, 2), h(F_D, 3), h(F_F, 3),
                    h(F_A, 3), h(F_D, 4), h(F_F, 4), h(F_A, 4), h(F_D, 5),
                    h(F_F, 5), h(F_A, 5), h(F_D, 6), h(F_F, 6), h(F_A, 6),
                    h(F_D, 4), h(F_F, 3), h(F_A, 2), h(F_D, 2), h(F_D, 1),
                ],
                5.0,
                amp_start=0.20,
                amp_end=0.29,
                extra_tail=2.0,
            )

            # Bars 35-38 (16 beats): QUADRUPLE SERIES GRANDIOSO (F_D + F_FS + F_A + F_C — 4:5:6:7!)
            # Massive Rachmaninoff bell-tolling bass & multi-series arpeggios
            for bar_k in range(4):
                piano_chord(
                    [h(F_D, 1), h(F_FS, 1), h(F_A, 1), h(F_C, 1)],
                    amp=0.35,
                    dur=1.0,
                    pedal_tail=4.0,
                    roll_beats=0.06,
                )
                piano_chord(
                    [h(F_D, 2), h(F_FS, 2), h(F_A, 2), h(F_C, 2)],
                    amp=0.28,
                    dur=1.0,
                    pedal_tail=3.0,
                    roll_beats=0.05,
                )
                quad_arp = [
                    h(F_D, 3), h(F_FS, 3), h(F_A, 3), h(F_C, 3),
                    h(F_D, 4), h(F_FS, 4), h(F_A, 4), h(F_C, 4),
                ]
                play_pedal_sweep(quad_arp, 2.0, amp_start=0.20, amp_end=0.27, extra_tail=1.5)

            # Bars 39-41 (12 beats): Virtuosic Cadenza Bass Foundation & Sudden Cut-off!
            piano_chord(
                [h(F_D, 1), h(F_FS, 1), h(F_A, 1), h(F_C, 1), h(F_D, 2)],
                amp=0.35,
                dur=3.0,
                pedal_tail=10.5,
                roll_beats=0.08,
            )
            play_pedal_sweep(
                sorted([
                    h(F_D, 2), h(F_FS, 2), h(F_A, 2), h(F_C, 2),
                    h(F_D, 3), h(F_FS, 3), h(F_A, 3), h(F_C, 3),
                    h(F_D, 4), h(F_FS, 4), h(F_A, 4), h(F_C, 4),
                    h(F_D, 5), h(F_FS, 5), h(F_A, 5), h(F_C, 5),
                ]),
                6.0,
                amp_start=0.18,
                amp_end=0.28,
                extra_tail=4.5,
            )
            # Beat 161: Final violent polychord, snapped off cleanly at beat 162.5!
            piano_chord(
                [h(F_D, 1), h(F_F, 2), h(F_A, 2), h(F_C, 3)],
                amp=0.34,
                dur=1.5,
                pedal_tail=0.0,
                accent=1.20,
            )
            sleep(1.5)  # Breathtaking silence before Coda!

            # === SECTION V (Beats 164-192): Dissolution to Solitary Base Frequency F_D ===
            # Bar 42 (4 beats): Faint farewell to dual series [F_D, F_F]
            piano_chord([h(F_D, 1), h(F_F, 1), h(F_D, 2)], amp=0.16, dur=4.0, pedal_tail=4.0, roll_beats=0.12, una_corda=True)
            # Bar 43 (4 beats): F_F vanishes; only F_D remains
            piano_chord(hs(F_D, [1, 2, 3]), amp=0.16, dur=4.0, pedal_tail=4.0, roll_beats=0.12, una_corda=True)
            # Bars 44-48 (20 beats): Final unbroken 20-beat pedal on F_D
            piano_chord(hs(F_D, [1, 2]), amp=0.20, dur=4.0, pedal_tail=20.0, roll_beats=0.10, una_corda=True)
            play_pedal_sweep(
                hs(F_D, [2, 3, 4, 5, 6, 7, 8, 9, 10, 12]),
                8.0,
                amp_start=0.14,
                amp_end=0.10,
                una_corda=True,
                extra_tail=12.0,
            )
            piano_chord(hs(F_D, [1, 2, 4, 6, 8]), amp=0.12, dur=8.0, pedal_tail=8.0, roll_beats=0.25, una_corda=True)

        # --------------------------------------------------------------------
        # RIGHT HAND THREAD: Cantabile melodies, ecstatic chords, virtuosic bursts
        # --------------------------------------------------------------------
        @in_thread(name="piano_rh")
        def piano_rh_part():
            # === SECTION I (Beats 0-40): Single Base Frequency F_D ===
            # Bar 1 (4 beats): Awaken out of the bass resonance on partials 8, 9, 10, 11
            sleep(1.5)
            piano_note(h(F_D, 8), amp=0.18, dur=0.75, pedal_tail=6.5)
            sleep(0.75)
            # Chopin grace-note inflection 9 -> 10
            piano_note(h(F_D, 9), amp=0.15, dur=0.12, pedal_tail=5.75)
            sleep(0.12)
            piano_note(h(F_D, 10), amp=0.22, dur=0.88, pedal_tail=5.6)
            sleep(0.88)
            piano_note(h(F_D, 11), amp=0.24, dur=0.75, pedal_tail=4.7)
            sleep(0.75)

            # Bar 2 (4 beats): Mordent on partial 10 -> 11 -> 10, settling on [6, 9, 12]
            piano_note(h(F_D, 10), amp=0.21, dur=0.15, pedal_tail=4.0)
            sleep(0.15)
            piano_note(h(F_D, 11), amp=0.18, dur=0.15, pedal_tail=3.85)
            sleep(0.15)
            piano_note(h(F_D, 10), amp=0.22, dur=0.70, pedal_tail=3.7)
            sleep(0.70)
            piano_chord(hs(F_D, [7, 9, 12]), amp=0.22, dur=1.5, pedal_tail=3.0, roll_beats=0.08)
            piano_chord(hs(F_D, [6, 8, 10]), amp=0.19, dur=1.5, pedal_tail=1.8, roll_beats=0.08)

            # Bar 3 (4 beats): Ascending expressive sixths [8,11] -> [9,12] -> [10,13] -> [11,14]
            for pair, d, a in [
                ([8, 11], 1.0, 0.21),
                ([9, 12], 0.75, 0.23),
                ([10, 13], 0.75, 0.25),
                ([11, 14], 1.5, 0.26),
            ]:
                piano_chord(hs(F_D, pair), amp=a, dur=d, pedal_tail=3.5, roll_beats=0.05)

            # Bar 4 (4 beats): Dark upper-prime partials (13, 15, 16, 17, 19 — minor/Phrygian color!)
            piano_chord(hs(F_D, [10, 12, 19]), amp=0.26, dur=1.25, pedal_tail=3.8, roll_beats=0.06)
            piano_note(h(F_D, 17), amp=0.23, dur=0.5, pedal_tail=2.5)
            sleep(0.5)
            piano_note(h(F_D, 16), amp=0.22, dur=0.75, pedal_tail=2.0)
            sleep(0.75)
            piano_chord(hs(F_D, [9, 11, 14, 15]), amp=0.22, dur=1.5, pedal_tail=1.8, roll_beats=0.08)

            # Bars 5-7 (12 beats): IMPULSIVE VIRTUOSIC BURST across the harmonic series of F_D!
            # Bar 5 (4 beats): Explosive upward sweep from partial 6 to partial 28
            burst_up = hs(F_D, [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 22, 24, 26, 28, 30, 32])
            play_pedal_sweep(burst_up, 4.0, amp_start=0.18, amp_end=0.30, extra_tail=8.0, accent_every=5)

            # Bar 6 (4 beats): Glittering Chopin zig-zag cascade from partial 32 down to 10
            burst_zigzag = hs(
                F_D,
                [32, 27, 30, 24, 28, 22, 26, 20, 24, 18, 22, 16, 20, 15, 19, 14, 17, 13, 16, 12, 15, 11, 14, 10],
            )
            play_pedal_sweep(burst_zigzag, 4.0, amp_start=0.28, amp_end=0.22, extra_tail=4.5, accent_every=4)

            # Bar 7 (4 beats): Second impulsive wave cresting on [12, 16, 20, 24] -> receding
            play_pedal_sweep(hs(F_D, [8, 10, 11, 13, 14, 16, 18, 20, 22, 24]), 2.0, amp_start=0.20, amp_end=0.29, extra_tail=3.0)
            piano_chord(hs(F_D, [10, 12, 16, 20]), amp=0.27, dur=1.0, pedal_tail=2.5, roll_beats=0.06)
            piano_chord(hs(F_D, [8, 11, 14, 17]), amp=0.22, dur=1.0, pedal_tail=1.5, roll_beats=0.06)

            # Bar 8 (4 beats): SUDDEN DRAMATIC SHIFT — Pedal UP! Sharp staccato/martellato chords
            for ch in [[10, 14, 19], [11, 15, 21], [9, 13, 17]]:
                piano_chord(hs(F_D, ch), amp=0.32, dur=0.75, pedal_tail=0.0, accent=1.32)
                sleep(0.25)
            sleep(1.0)  # Dramatic silence

            # Bars 9-10 (8 beats): Subito pp — ethereal questioning phrase on upper partials
            piano_chord(hs(F_D, [8, 10, 12, 19]), amp=0.13, dur=2.5, pedal_tail=7.5, roll_beats=0.18, una_corda=True)
            for p_n, d in [(17, 0.75), (16, 0.75), (14, 1.0), (13, 1.0), (11, 2.0)]:
                piano_note(h(F_D, p_n), amp=0.12, dur=d, pedal_tail=4.0, una_corda=True)
                sleep(d)

            # === SECTION II (Beats 40-80): Shifting Single Base Frequencies ===
            # Bars 11-13 (12 beats): SHIFT 1 -> F_BB (29.37 Hz) — Passionate Rachmaninoff octaves
            rh_bb_phrase = [
                ([8, 12, 16], 1.5, 0.29, 1.24),
                ([9, 18], 0.5, 0.25, 1.08),
                ([10, 14, 20], 1.25, 0.31, 1.28),
                ([11, 22], 0.75, 0.28, 1.15),
                ([13, 16, 26], 1.5, 0.34, 1.34),
                ([12, 24], 0.5, 0.28, 1.12),
                ([11, 15, 22], 1.0, 0.28, 1.18),
                ([10, 20], 1.0, 0.26, 1.12),
            ]
            for ch, d, a, acc in rh_bb_phrase:
                piano_chord(hs(F_BB, ch), amp=a, dur=d, pedal_tail=3.0, roll_beats=0.04, accent=acc)
            # Bar 13 (4 beats): Rapid triplet turn & passionate ascent on F_BB
            play_pedal_sweep(
                hs(F_BB, [10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 22, 24, 26, 24, 20, 16]),
                4.0,
                amp_start=0.21,
                amp_end=0.33,
                extra_tail=2.0,
                rubato=0.34,
            )

            # Bars 14-15 (8 beats): SHIFT 2 -> F_F (44.05 Hz) — Impulsive chords & cadenza run
            for ch, d in [([6, 8, 12], 1.0), ([7, 10, 14], 0.75), ([8, 11, 16], 0.75), ([9, 12, 18], 1.5)]:
                piano_chord(hs(F_F, ch), amp=0.30, dur=d, pedal_tail=3.0, roll_beats=0.04, accent=1.22)
            # Bar 15a (1.5 beats): Crisp unpedaled martellato chords!
            for ch in [[8, 11, 14], [9, 13, 17], [10, 12, 19]]:
                piano_chord(hs(F_F, ch), amp=0.33, dur=0.5, pedal_tail=0.0, accent=1.34)
            # Bar 15b (2.5 beats): Blazing 20-note virtuosic cascade on F_F from partial 28 down to 6!
            play_pedal_sweep(
                hs(F_F, [28, 26, 24, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6]),
                2.5,
                amp_start=0.32,
                amp_end=0.22,
                extra_tail=2.5,
                accent_every=5,
                rubato=0.32,
            )

            # Bars 16-17 (8 beats): SHIFT 3 -> Subito Meno Mosso on F_EB (39.16 Hz) — Moody recitative
            for p_n, d, a in [
                (12, 1.0, 0.13), (13, 0.5, 0.12), (14, 0.5, 0.13),
                (19, 1.5, 0.16), (17, 0.5, 0.14), (16, 1.0, 0.13),
                (15, 0.75, 0.12), (14, 0.75, 0.12), (11, 1.5, 0.11),
            ]:
                piano_note(h(F_EB, p_n), amp=a, dur=d, pedal_tail=3.5, una_corda=True)
                sleep(d)

            # Bars 18-20 (12 beats): SHIFT 4 -> Breathless dominant escalation (F_G -> F_FS -> F_A)
            play_pedal_sweep(hs(F_G, [8, 9, 10, 11, 12, 13, 14, 16]), 2.0, amp_start=0.20, amp_end=0.27, extra_tail=1.2)
            play_pedal_sweep(hs(F_FS, [8, 9, 10, 11, 12, 14, 15, 18]), 2.0, amp_start=0.22, amp_end=0.29, extra_tail=1.2)
            # Bar 19 (4 beats): Dominant chords + glittering Chopin trill on partials 14 <-> 15 of F_A
            piano_chord(hs(F_A, [6, 8, 10, 12]), amp=0.29, dur=1.0, pedal_tail=4.0, roll_beats=0.05)
            piano_chord(hs(F_A, [7, 9, 11, 14]), amp=0.31, dur=1.0, pedal_tail=4.0, roll_beats=0.05)
            # 2-beat rapid trill between partials 14 and 15 of F_A
            trill_notes = [h(F_A, 14 if i % 2 == 0 else 15) for i in range(16)]
            play_pedal_sweep(trill_notes, 2.0, amp_start=0.24, amp_end=0.30, extra_tail=3.0, accent_every=4)
            # Bar 20 (4 beats): Virtuosic dominant arabesque resolving into Section III
            play_pedal_sweep(
                hs(F_A, [16, 18, 20, 22, 24, 22, 20, 18, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5]),
                4.0,
                amp_start=0.30,
                amp_end=0.19,
                extra_tail=2.5,
            )

            # === SECTION III (Beats 80-120): Dual Simultaneous Base Frequencies ===
            # Bars 21-24 (16 beats): DUAL SERIES I (F_D + F_A) — Soaring ecstatic cantabile
            # RH plays luminous melody & poly-spectral chords combining F_A and F_D partials!
            dual_1_melody = [
                ([h(F_D, 8), h(F_A, 6), h(F_A, 8)], 1.5, 0.25),
                ([h(F_A, 9)], 0.5, 0.24),
                ([h(F_D, 10), h(F_A, 7), h(F_A, 10)], 1.5, 0.27),
                ([h(F_A, 11)], 0.5, 0.25),
                ([h(F_D, 12), h(F_A, 9), h(F_A, 12)], 2.0, 0.29),
                ([h(F_D, 11), h(F_A, 10)], 1.0, 0.26),
                ([h(F_D, 9), h(F_A, 8)], 1.0, 0.24),
                # Second 8-beat arch (Bars 23-24): climbing to higher ecstasy
                ([h(F_D, 10), h(F_A, 8), h(F_D, 16)], 1.5, 0.27),
                ([h(F_A, 11)], 0.5, 0.26),
                ([h(F_D, 12), h(F_A, 10), h(F_A, 13)], 1.5, 0.29),
                ([h(F_A, 14)], 0.5, 0.28),
                ([h(F_D, 16), h(F_A, 12), h(F_A, 16)], 2.0, 0.31),
            ]
            for freqs_ch, d, a in dual_1_melody:
                piano_chord(freqs_ch, amp=a, dur=d, pedal_tail=3.8, roll_beats=0.06)
            # Delicate 2-beat Chopin ornamental fioritura combining F_D & F_A partials
            play_pedal_sweep(
                [
                    h(F_A, 15), h(F_D, 22), h(F_A, 14), h(F_D, 20),
                    h(F_A, 12), h(F_D, 18), h(F_A, 11), h(F_D, 16),
                    h(F_A, 10), h(F_D, 14), h(F_A, 8), h(F_D, 12),
                ],
                2.0,
                amp_start=0.25,
                amp_end=0.19,
                extra_tail=2.5,
            )

            # Bars 25-27 (12 beats): DUAL SERIES II (F_D + F_FS — 4:5 Major-Third Poly-Series)
            # Radiant Scriabin/Chopin bell chords & interlocking dual-series runs
            for ch, d, a in [
                ([h(F_D, 8), h(F_FS, 7), h(F_D, 11), h(F_FS, 10)], 1.5, 0.26),
                ([h(F_D, 9), h(F_FS, 8), h(F_D, 12), h(F_FS, 11)], 1.5, 0.28),
                ([h(F_D, 10), h(F_FS, 9), h(F_D, 14), h(F_FS, 12)], 1.0, 0.29),
            ]:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.5, roll_beats=0.07)
            # Bar 26 (4 beats): Sparkling dual-series cascade alternating F_D and F_FS partials!
            dual_cascade = [
                h(F_D, 10), h(F_FS, 8), h(F_D, 12), h(F_FS, 10),
                h(F_D, 14), h(F_FS, 12), h(F_D, 16), h(F_FS, 14),
                h(F_D, 18), h(F_FS, 15), h(F_D, 20), h(F_FS, 16),
                h(F_D, 22), h(F_FS, 18), h(F_D, 24), h(F_FS, 20),
                h(F_D, 22), h(F_FS, 16), h(F_D, 18), h(F_FS, 14),
            ]
            play_pedal_sweep(dual_cascade, 4.0, amp_start=0.20, amp_end=0.29, extra_tail=3.5, accent_every=4)
            # Bar 27 (4 beats): Lush resolving chords across F_D + F_FS
            for ch, d in [
                ([h(F_D, 12), h(F_FS, 10), h(F_D, 18), h(F_FS, 15)], 1.5),
                ([h(F_D, 11), h(F_FS, 9), h(F_D, 16), h(F_FS, 13)], 1.5),
                ([h(F_D, 10), h(F_FS, 8), h(F_D, 14), h(F_FS, 11)], 1.0),
            ]:
                piano_chord(ch, amp=0.27, dur=d, pedal_tail=3.0, roll_beats=0.06)

            # Bars 28-30 (12 beats): DUAL SERIES III (F_F + F_A, then F_BB + F_A stringendo!)
            for ch, d, a in [
                ([h(F_F, 7), h(F_A, 6), h(F_F, 10), h(F_A, 9)], 1.5, 0.27),
                ([h(F_F, 8), h(F_A, 7), h(F_F, 12), h(F_A, 10)], 1.5, 0.29),
                ([h(F_F, 9), h(F_A, 8), h(F_F, 14), h(F_A, 11)], 1.0, 0.30),
                ([h(F_BB, 10), h(F_A, 6), h(F_BB, 15), h(F_A, 9)], 1.5, 0.30),
                ([h(F_BB, 12), h(F_A, 7), h(F_BB, 18), h(F_A, 10)], 1.5, 0.31),
                ([h(F_BB, 14), h(F_A, 8), h(F_BB, 20), h(F_A, 11)], 1.0, 0.32),
            ]:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.2, roll_beats=0.05)
            # Bar 30 (4 beats): Explosive dual-series ascending torrent into the Section IV climax!
            climb_dual = sorted([
                h(F_BB, 12), h(F_A, 7), h(F_BB, 14), h(F_A, 8),
                h(F_BB, 16), h(F_A, 9), h(F_BB, 18), h(F_A, 10),
                h(F_BB, 20), h(F_A, 11), h(F_BB, 22), h(F_A, 12),
                h(F_BB, 24), h(F_A, 13), h(F_BB, 26), h(F_A, 14),
                h(F_BB, 28), h(F_A, 15), h(F_BB, 30), h(F_A, 16),
            ])
            play_pedal_sweep(climb_dual, 4.0, amp_start=0.22, amp_end=0.33, extra_tail=3.0, accent_every=4)

            # === SECTION IV (Beats 120-164): 3 & 4 Simultaneous Base Frequencies + Virtuoso Climax ===
            # Bars 31-32 (8 beats): TRIPLE SERIES (F_D + F_F + F_A) — Blazing Russian Bell Chords & Runs
            for ch, d in [
                ([h(F_D, 10), h(F_F, 9), h(F_A, 8), h(F_D, 16)], 1.0),
                ([h(F_D, 12), h(F_F, 10), h(F_A, 9), h(F_F, 16)], 1.0),
            ]:
                piano_chord(ch, amp=0.33, dur=d, pedal_tail=3.5, roll_beats=0.04)
            tri_run_1 = sorted(
                [h(F_D, n) for n in [10, 12, 14, 16, 18, 20, 22]]
                + [h(F_F, n) for n in [9, 11, 13, 15, 17, 19]]
                + [h(F_A, n) for n in [7, 9, 11, 13, 15]],
                reverse=True,
            )
            play_pedal_sweep(tri_run_1, 2.0, amp_start=0.31, amp_end=0.24, extra_tail=2.5, accent_every=4)

            for ch, d in [
                ([h(F_D, 11), h(F_F, 10), h(F_A, 9), h(F_A, 14)], 1.0),
                ([h(F_D, 14), h(F_F, 12), h(F_A, 10), h(F_D, 20)], 1.0),
            ]:
                piano_chord(ch, amp=0.33, dur=d, pedal_tail=3.5, roll_beats=0.04)
            tri_run_2 = sorted(
                [h(F_D, n) for n in [12, 15, 18, 21, 24, 27]]
                + [h(F_F, n) for n in [10, 12, 15, 18, 20, 22]]
                + [h(F_A, n) for n in [8, 10, 12, 14, 16, 18]]
            )
            play_pedal_sweep(tri_run_2, 2.0, amp_start=0.24, amp_end=0.33, extra_tail=2.5, accent_every=4)

            # Bar 33a (2 beats): Unpedaled fiery martellato syncopation across all 3 series!
            for ch in [
                [h(F_D, 12), h(F_F, 11), h(F_A, 9)],
                [h(F_D, 13), h(F_F, 12), h(F_A, 10)],
                [h(F_D, 15), h(F_F, 13), h(F_A, 11)],
                [h(F_D, 16), h(F_F, 14), h(F_A, 12)],
            ]:
                piano_chord(ch, amp=0.33, dur=0.5, pedal_tail=0.0, accent=1.22)

            # Bars 33b-34 (6 beats): Sweeping 3-series virtuosic wave
            tri_wave_rh = [
                h(F_D, 24), h(F_A, 15), h(F_F, 18), h(F_D, 20),
                h(F_A, 13), h(F_F, 16), h(F_D, 18), h(F_A, 11),
                h(F_F, 14), h(F_D, 16), h(F_A, 10), h(F_F, 12),
                h(F_D, 14), h(F_A, 9), h(F_F, 11), h(F_D, 16),
                h(F_F, 14), h(F_A, 11), h(F_D, 18), h(F_F, 16),
                h(F_A, 13), h(F_D, 22), h(F_F, 18), h(F_A, 16),
            ]
            play_pedal_sweep(tri_wave_rh, 6.0, amp_start=0.25, amp_end=0.33, extra_tail=3.0, accent_every=4)

            # Bars 35-38 (16 beats): QUADRUPLE SERIES GRANDIOSO (F_D + F_FS + F_A + F_C — 4:5:6:7!)
            # Massive Rachmaninoff bell chords where every chord voices all 4 harmonic series!
            quad_chords = [
                ([h(F_D, 12), h(F_FS, 10), h(F_A, 9), h(F_C, 8), h(F_D, 18)], 1.5, 0.35, 1.28),
                ([h(F_D, 14), h(F_FS, 11), h(F_A, 10), h(F_C, 9)], 0.5, 0.30, 1.12),
                ([h(F_D, 16), h(F_FS, 12), h(F_A, 11), h(F_C, 10), h(F_D, 20)], 1.5, 0.36, 1.32),
                ([h(F_D, 15), h(F_FS, 12), h(F_A, 10), h(F_C, 9)], 0.5, 0.30, 1.12),
                ([h(F_D, 18), h(F_FS, 14), h(F_A, 12), h(F_C, 10), h(F_D, 22)], 1.5, 0.36, 1.34),
                ([h(F_D, 16), h(F_FS, 13), h(F_A, 11), h(F_C, 9)], 0.5, 0.31, 1.14),
                ([h(F_D, 20), h(F_FS, 16), h(F_A, 13), h(F_C, 11), h(F_D, 24)], 2.0, 0.37, 1.38),
            ]
            for ch, d, a, acc in quad_chords:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.8, roll_beats=0.05, accent=acc)

            # Bars 37-38 (8 beats): Ecstatic descending & ascending 4-series bell cascades!
            quad_cascade_1 = sorted(
                [h(F_D, n) for n in [12, 16, 20, 24, 28]]
                + [h(F_FS, n) for n in [10, 14, 18, 22]]
                + [h(F_A, n) for n in [9, 12, 15, 18]]
                + [h(F_C, n) for n in [8, 10, 12, 14]],
                reverse=True,
            )
            play_pedal_sweep(quad_cascade_1, 4.0, amp_start=0.34, amp_end=0.25, extra_tail=3.5, accent_every=4, rubato=0.32)
            for ch, d, acc in [
                ([h(F_D, 14), h(F_FS, 12), h(F_A, 10), h(F_C, 9), h(F_D, 21)], 1.5, 1.28),
                ([h(F_D, 16), h(F_FS, 14), h(F_A, 12), h(F_C, 10), h(F_D, 24)], 1.5, 1.32),
                ([h(F_D, 18), h(F_FS, 15), h(F_A, 13), h(F_C, 11), h(F_D, 27)], 1.0, 1.36),
            ]:
                piano_chord(ch, amp=0.35, dur=d, pedal_tail=3.5, roll_beats=0.05, accent=acc)

            # Bars 39-41 (12 beats): VIRTUOSIC CADENZA BURST across all 4 base frequencies!
            # 1) Blazing 24-note upward sweep (3.5 beats)
            cadenza_up = sorted(
                [h(F_D, n) for n in [8, 11, 14, 17, 20, 24, 28, 32]]
                + [h(F_FS, n) for n in [7, 10, 13, 16, 19, 22, 26]]
                + [h(F_A, n) for n in [6, 9, 12, 15, 18, 21]]
                + [h(F_C, n) for n in [6, 9, 12, 15, 18]]
            )
            play_pedal_sweep(cadenza_up, 3.5, amp_start=0.19, amp_end=0.35, extra_tail=6.0, accent_every=5, rubato=0.35)

            # 2) Shimmering upper-register spectral tremolo (2.0 beats)
            trem_pool = [h(F_D, 28), h(F_C, 16), h(F_A, 18), h(F_FS, 22)]
            trem_notes = [trem_pool[i % 4] for i in range(16)]
            play_pedal_sweep(trem_notes, 2.0, amp_start=0.29, amp_end=0.35, extra_tail=4.5, accent_every=4, rubato=0.20)

            # 3) Plunging 24-note cascade from high treble down into the final polychord (3.5 beats)
            cadenza_down = list(reversed(cadenza_up[:24]))
            play_pedal_sweep(cadenza_down, 3.5, amp_start=0.34, amp_end=0.24, extra_tail=2.5, accent_every=4, rubato=0.32)

            # 4) Beat 161: Dramatic cut-off polychord (pedal snapped UP at beat 162.5!)
            piano_chord(
                [h(F_D, 9), h(F_F, 9), h(F_A, 8), h(F_C, 7), h(F_D, 15)],
                amp=0.36,
                dur=1.5,
                pedal_tail=0.0,
                accent=1.38,
            )
            sleep(1.5)  # Dramatic silence!

            # === SECTION V (Beats 164-192): Dissolution to Solitary Base Frequency F_D ===
            # Bar 42 (4 beats): Whispered reminiscence with ghost of F_F
            piano_chord([h(F_D, 8), h(F_F, 7), h(F_D, 11)], amp=0.13, dur=2.0, pedal_tail=4.0, roll_beats=0.15, una_corda=True)
            piano_chord([h(F_D, 9), h(F_F, 8), h(F_D, 12)], amp=0.12, dur=2.0, pedal_tail=3.0, roll_beats=0.15, una_corda=True)

            # Bar 43 (4 beats): Only F_D remains — solitary nostalgia
            for p_n, d in [(10, 1.0), (11, 1.0), (9, 1.0), (8, 1.0)]:
                piano_note(h(F_D, p_n), amp=0.12, dur=d, pedal_tail=3.5, una_corda=True)
                sleep(d)

            # Bars 44-48 (20 beats): Unbroken 20-beat sustain pedal — Pure Overtone Ascent into Infinity
            farewell_partials = hs(
                F_D,
                [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24, 28, 32],
            )
            play_pedal_sweep(
                farewell_partials,
                13.0,
                amp_start=0.13,
                amp_end=0.07,
                una_corda=True,
                extra_tail=7.0,
                accent_every=6,
                rubato=0.36,
            )
            # Final luminous spectral bell chord [8, 10, 12, 16, 24] dying away (perdendosi)
            piano_chord(
                hs(F_D, [8, 10, 12, 16, 24]),
                amp=0.10,
                dur=7.0,
                pedal_tail=7.0,
                roll_beats=0.40,
                una_corda=True,
            )

        # --------------------------------------------------------------------
        # MAIN TIMELINE SECTION MARKERS (Advances 192 beats = 48 bars)
        # --------------------------------------------------------------------
        with section("I_intro_single_fundamental", bars=10):
            sleep(bars(10))

        with section("II_agitato_shifting_fundamentals", bars=10):
            sleep(bars(10))

        with section("III_estatico_dual_fundamentals", bars=10):
            sleep(bars(10))

        with section("IV_climax_multi_fundamentals_virtuoso", bars=11):
            sleep(bars(11))

        with section("V_coda_spectral_dissolution", bars=7):
            sleep(bars(7))
