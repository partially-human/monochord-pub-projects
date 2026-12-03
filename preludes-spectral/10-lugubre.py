"""Prélude Spectral No. 10 in B — Grave, lugubre e molto rubato (Solo Piano).

Cast in a deeply slow, brooding, cavernous tempo (base 46 BPM, rubato 32–108 BPM) inspired
by Rachmaninoff's Preludes Op. 32 No. 10 in B minor ("The Return") and Op. 23 No. 1 in F# minor:
  I.   Grave, lugubre ed intimo: Single base frequency (F_B = 30.87 Hz, B0) —
       deep Russian funeral bells alternating with whispered, trembling una corda
       sensitivity and a sudden impulsive 32nd-note fioritura outcry.
  II.  Impulsivo e drammatico: Sudden dramatic shifts between single base frequencies
       (F_G = 24.69 Hz abyssal 4/5 -> F_D = 37.04 Hz minor-third 6/5 ->
        F_E = 41.16 Hz subdominant 4/3 -> F_FS = 46.30 Hz dominant 3/2 with
        razor-sharp martellato stabs and a sweeping dominant cadenza).
  III. Andante teneramente, poi appassionatissimo: Two base frequencies sounding simultaneously
       (F_B + F_FS, F_B + F_DS, F_G + F_FS) — intimate una corda nocturne swelling into
       an impassioned poly-spectral stretto.
  IV.  Largo maestoso, campane colossali: Three & four simultaneous base frequencies
       (F_B + F_D + F_FS and F_B + F_DS + F_FS + F_A) with a volcanic 32-note
       cross-series cascade.
  V.   Lento estinto: Spectral dissolution back to the solitary B0 fundamental (ppp perdendosi).
"""

import os
import sys

from monochord import *

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import spectral_piano as sp

# Explicit 4/4 damper-pedal spans (start_beat, end_beat, clears_strictly_at_end)
_PEDAL_SPANS = [
    (0.0, 8.0, True),       # Bars 1-2: funeral bells -> clears before subito una corda (8)
    (8.0, 16.0, False),     # Bars 3-4: una corda
    (16.0, 24.0, True),     # Bars 5-6: ff outburst -> clears before subito una corda (24)
    (24.0, 32.0, False),    # Bars 7-8: receding sigh -> clears at F_G shift (32)
    (32.0, 40.0, True),     # Bars 9-10: F_G -> clears before subito ppp una corda F_D (40)
    (40.0, 44.0, False),    # Bar 11: whispered F_D
    (44.0, 48.0, False),    # Bar 12: ff F_D -> clears at F_E shift (48)
    (48.0, 56.0, True),     # Bars 13-14: F_E -> clears to dry martellato Bar 15a (56..58)
    (56.0, 58.0, True),     # Bar 15a: dry martellato
    (58.0, 64.0, True),     # Bars 15b-16: F_FS cadenza -> clears before una corda Section III (64)
    (64.0, 72.0, False),    # Bars 17-18: [F_B, F_FS] -> clears at [F_B, F_DS] (72)
    (72.0, 80.0, False),    # Bars 19-20: [F_B, F_DS] -> clears at [F_G, F_FS] (80)
    (80.0, 88.0, False),    # Bars 21-22: [F_G, F_FS] -> clears at 3-series (88)
    (88.0, 96.0, False),    # Bars 23-24: [F_B, F_D, F_FS] -> clears at 4-series (96)
    (96.0, 104.0, False),   # Bars 25-26: [F_B, F_DS, F_FS, F_A] -> clears at [F_B, F_E, F_FS, F_A] (104)
    (104.0, 112.0, True),   # Bars 27-28: 4-series cascade -> clears before ppp Coda (112)
    (112.0, 120.0, False),  # Bars 29-30: F_B Coda
    (120.0, 128.0, False),  # Bars 31-32: Final B0 bell
]
sp.set_pedal_spans(_PEDAL_SPANS, coda_beat=120.0, bar_beats=4.0)

# ============================================================================
# 1. HARMONIC SERIES FUNDAMENTALS (Hz) & HELPERS
# ============================================================================
# Primary base frequency: B0 = 30.8677 Hz (deepest sub-bass B on the concert grand)
F_B = 30.8677

# Related base frequencies derived by pure integer ratios to F_B:
F_G = F_B * (4.0 / 5.0)     # 24.6942 Hz (~G0, abyssal sub-contra sixth fundamental)
F_D = F_B * (6.0 / 5.0)     # 37.0412 Hz (~D1, dark minor-third fundamental)
F_DS = F_B * (5.0 / 4.0)    # 38.5846 Hz (~D#1, luminous major-third fundamental)
F_E = F_B * (4.0 / 3.0)     # 41.1569 Hz (~E1, tragic subdominant fundamental)
F_FS = F_B * (3.0 / 2.0)    # 46.3016 Hz (~F#1, commanding dominant fundamental)
F_A = F_B * (7.0 / 4.0)     # 54.0185 Hz (~A1, natural seventh fundamental)


def h(f0, n):
    """Return the n-th harmonic partial frequency (n * f0) in Hz."""
    return float(f0) * float(n)


def hs(f0, ns):
    """Return a list of harmonic partial frequencies [n * f0 for n in ns]."""
    return [float(f0) * float(n) for n in ns]


def clamp(val, low, high):
    return max(low, min(high, val))


# ============================================================================
# 2. RACHMANINOFF GRAND PIANO SYNTHESIS & DAMPER PEDAL ENGINE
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
    via the shared `spectral_piano` engine."""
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
    amp=0.25,
    dur=1.0,
    pedal_tail=0.0,
    roll_beats=0.0,
    accent=1.0,
    una_corda=False,
    top_voicing=1.35,
):
    """Play a resonant Rachmaninoff piano chord with luminous soprano & bass bell projection."""
    notes = sorted(float(f) for f in freqs)
    n = len(notes)
    if n == 0:
        sleep(dur)
        return

    per_note_amp = amp / (n ** 0.68)
    max_roll = min(roll_beats, dur * 0.45) if n > 1 else 0.0
    step = (max_roll / (n - 1)) if (n > 1 and max_roll > 0.0) else 0.0

    elapsed = 0.0
    for idx, f in enumerate(notes):
        if idx == n - 1 and n > 1:
            voice_w = top_voicing
            note_acc = accent * 1.08
        elif idx == 0 and n > 2:
            voice_w = 1.18
            note_acc = accent * 1.05
        else:
            voice_w = 0.78
            note_acc = max(0.80, accent * 0.94)

        rem_dur = max(0.04, dur - elapsed)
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
    amp_end=0.25,
    pedal_hold=True,
    extra_tail=1.8,
    una_corda=False,
    accent_every=4,
    surge=1.35,
):
    """Play a sweeping Rachmaninoff arpeggio or cadenza with micro-rubato timing
    (tenuto hesitation on first note, impulsive rush in middle, broadening on arrival)."""
    n = len(freqs)
    if n == 0:
        sleep(total_beats)
        return

    if n >= 4:
        raw_weights = []
        for i in range(n):
            p_pos = i / float(n - 1)
            if i == 0:
                w = 1.28
            elif i == n - 1:
                w = 1.22
            else:
                w = 0.86 + 0.26 * ((p_pos - 0.45) ** 2)
            raw_weights.append(w)
        w_sum = sum(raw_weights)
        steps = [total_beats * (w / w_sum) for w in raw_weights]
        steps[-1] = max(0.001, total_beats - sum(steps[:-1]))
    else:
        step_u = total_beats / float(n)
        steps = [step_u] * n

    elapsed = 0.0
    for i, f in enumerate(freqs):
        step_i = steps[i]
        prog = i / float(max(1, n - 1))
        shaped_prog = prog ** surge if amp_end >= amp_start else 1.0 - ((1.0 - prog) ** surge)
        cur_amp = amp_start + (amp_end - amp_start) * shaped_prog
        if i == 0:
            acc = 1.24 if not una_corda else 1.04
        elif i == n - 1:
            acc = 1.30 if amp_end >= amp_start else 0.96
        elif accent_every and i % accent_every == 0:
            acc = 1.18 if not una_corda else 1.06
        else:
            acc = 0.90
        rem_in_sweep = max(0.05, total_beats - elapsed)
        tail = (rem_in_sweep + max(float(extra_tail), 2.2)) if pedal_hold else 0.0
        piano_note(
            f,
            amp=cur_amp,
            dur=step_i,
            pedal_tail=tail,
            accent=acc,
            una_corda=una_corda,
            rich_unison=(step_i >= 0.16),
            in_sweep=True,
        )
        sleep(step_i)
        elapsed += step_i


def pedal_resonance_swell(fundamentals, dur_beats, amp=0.052, attack_beats=0.55):
    """Sympathetic open-string soundboard resonance when the damper pedal is depressed."""
    sp.resonance(fundamentals, dur_beats, amp=amp, attack=attack_beats)


# ============================================================================
# 3. MAIN COMPOSITION TIMELINE (4/4 METER, 32 BARS = 128 BEATS, SLOW TEMPO)
# ============================================================================
with run_track("render/10-lugubre.wav", play_after=False, midi="render/10-lugubre.mid", gain_db=2.4):
    use_time_signature(4)
    use_bpm(46)

    # Deeply slow, brooding, volatile Rachmaninoff rubato tempo map (32–108 BPM):
    use_tempo_map(
        [
            # Section I: Grave, lugubre ed intimo — Single Base Frequency F_B (Beats 0-32)
            (0, 42),     # Cavernous Russian funeral-bell toll on B0 (30.87 Hz)
            (4, 48),     # Second solemn toll
            (8, 36),     # Subito una corda: hushed, weeping nocturnal meditation
            (13, 46),    # Gentle rubato breathing
            (16, 38),    # Poised stillness before the storm
            (18, 96),    # Subito stringendo ed appassionato! Impulsive Rachmaninoff outcry!
            (22, 108),   # Rapid 24-note harmonic fioritura surge across partials 6..28
            (24, 42),    # Sudden heartbroken pullback (una corda)
            (28, 36),    # Trembling, sensitive echo
            (32, 34),    # Suspended silence at the cliff-edge
            # Section II: Impulsivo e drammatico — Shifting Fundamentals (Beats 32-64)
            (34, 48),    # Abyssal plunge to F_G (24.69 Hz, 4/5 * F_B)
            (38, 64),    # Dark bronze cascade on F_G
            (40, 36),    # Subito ppp una corda on F_D (37.04 Hz, 6/5 * F_B)
            (44, 98),    # Violent subito ff eruption & lightning sweep on F_D!
            (48, 76),    # Passionate, anguished octave melody on F_E (41.16 Hz, 4/3 * F_B)
            (54, 88),    # Surging subdominant climax
            (56, 84),    # Razor-sharp unpedaled martellato stabs on dominant F_FS (46.30 Hz)
            (58, 106),   # Blazing 24-note dominant cadenza sweep on F_FS!
            (63, 44),    # Deep rubato broadening into Section III
            (64, 38),
            # Section III: Andante teneramente, poi appassionatissimo — Dual Series (Beats 64-88)
            (68, 46),    # Velvet una corda nocturne pairing F_B + F_FS (2:3)
            (72, 38),    # Lingering, intimate sigh
            (76, 56),    # Warm, luminous 4:5 poly-series blossoming (F_B + F_DS)
            (80, 72),    # Passionate stretto awakening (F_G + F_FS)
            (86, 98),    # Feverish cross-series surge to the summit!
            (88, 44),    # Allargando maestoso into the cathedral climax!
            # Section IV: Largo maestoso, campane colossali — 3 & 4 Series (Beats 88-112)
            (92, 52),    # Colossal 3-series Russian cathedral bells (F_B + F_D + F_FS, 10:12:15)
            (96, 42),    # Titanic 4-series apotheosis (F_B + F_DS + F_FS + F_A, 4:5:6:7!)
            (102, 48),   # Towering 4-series chordal proclamations
            (104, 102),  # Volcanic 32-note cross-series cascade across all 4 fundamentals!
            (111, 44),   # Exhausted collapse of the cascade
            (112, 36),   # Subito Lento estinto (una corda)
            # Section V: Lento estinto — Solitary F_B Coda (Beats 112-128)
            (118, 34),   # Ghostly fragments of the weeping theme
            (124, 32),   # Final B0 harmonic bell
            (128, 30),   # Dying away into eternal silence (perdendosi)
        ],
        curve="cosine",
    )

    with sp.tone(), sp.hall(send=0.28, room=0.89, damp=0.30, trim=0.72):
        # --------------------------------------------------------------------
        # PEDAL THREAD: Sympathetic open-string resonance & crisp dry gaps
        # --------------------------------------------------------------------
        @in_thread(name="piano_pedal")
        def piano_pedal_part():
            # Section I (Beats 0-32): Solitary F_B (30.87 Hz)
            pedal_resonance_swell(F_B, 8.0, amp=0.056)        # Bars 1-2: deep funeral bells
            pedal_resonance_swell(F_B, 8.0, amp=0.038)        # Bars 3-4: hushed una corda
            pedal_resonance_swell(F_B, 8.0, amp=0.068)        # Bars 5-6: impulsive outburst
            pedal_resonance_swell(F_B, 8.0, amp=0.036)        # Bars 7-8: receding sigh

            # Section II (Beats 32-64): Shifting single fundamentals (F_G -> F_D -> F_E -> F_FS)
            pedal_resonance_swell(F_G, 8.0, amp=0.064)        # Bars 9-10: abyssal F_G
            pedal_resonance_swell(F_D, 4.0, amp=0.036)        # Bar 11: whispered F_D
            pedal_resonance_swell(F_D, 4.0, amp=0.068)        # Bar 12: volcanic F_D eruption
            pedal_resonance_swell(F_E, 8.0, amp=0.064)        # Bars 13-14: passionate F_E
            sleep(2.0)                                        # Bar 15 (beats 1-2): dry martellato!
            pedal_resonance_swell(F_FS, 6.0, amp=0.068)       # Bars 15-16 (6 beats): F_FS cadenza

            # Section III (Beats 64-88): Dual simultaneous fundamentals
            pedal_resonance_swell([F_B, F_FS], 8.0, amp=0.042)   # Bars 17-18: intimate una corda
            pedal_resonance_swell([F_B, F_DS], 4.0, amp=0.046)   # Bar 19: tender poly-series chords
            pedal_resonance_swell([F_B, F_DS], 4.0, amp=0.060)   # Bar 20: luminous 4:5 shimmer sweep
            pedal_resonance_swell([F_G, F_FS], 8.0, amp=0.068)   # Bars 21-22: passionate surge

            # Section IV (Beats 88-112): 3 & 4 simultaneous fundamentals
            pedal_resonance_swell([F_B, F_D, F_FS], 8.0, amp=0.074)          # Bars 23-24: 3 series
            pedal_resonance_swell([F_B, F_DS, F_FS, F_A], 8.0, amp=0.078)    # Bars 25-26: 4 series (4:5:6:7)
            pedal_resonance_swell([F_B, F_E, F_FS, F_A], 8.0, amp=0.076)     # Bars 27-28: 4 series cascade

            # Section V (Beats 112-128): Solitary F_B Coda
            pedal_resonance_swell(F_B, 8.0, amp=0.036)        # Bars 29-30: ghostly farewell
            pedal_resonance_swell(F_B, 8.0, amp=0.030)        # Bars 31-32: dying away

        # --------------------------------------------------------------------
        # LEFT HAND THREAD: Russian Funeral Bells, Cello Waves & Cathedral Bass
        # --------------------------------------------------------------------
        @in_thread(name="piano_lh")
        def piano_lh_part():
            # === SECTION I (Beats 0-32): Single Base Frequency F_B (30.87 Hz) ===
            # Bars 1-2 (8 beats): Deep, solemn Russian funeral bell tolls on B0
            for bar_i in range(2):
                piano_chord(hs(F_B, [1, 2, 3]), amp=0.25 + 0.02 * bar_i, dur=1.5, pedal_tail=4.0, roll_beats=0.06, accent=1.24)
                piano_chord(hs(F_B, [2, 4, 6]), amp=0.16, dur=0.5, pedal_tail=2.0, accent=0.94)
                piano_chord(hs(F_B, [1, 2, 4, 7]), amp=0.23, dur=2.0, pedal_tail=3.5, roll_beats=0.08, accent=1.16)

            # Bars 3-4 (8 beats): Subito una corda — sensitive, velvety undulating cello waves
            for _ in range(2):
                play_pedal_sweep(
                    hs(F_B, [1, 2, 3, 4, 6, 7, 6, 4]),
                    4.0,
                    amp_start=0.10,
                    amp_end=0.15,
                    extra_tail=3.5,
                    una_corda=True,
                )

            # Bars 5-6 (8 beats): Impulsive Rachmaninoff outburst! Deep bass thunder + surging wave
            piano_chord(hs(F_B, [1, 2, 3, 4]), amp=0.29, dur=1.5, pedal_tail=6.5, roll_beats=0.05, accent=1.34)
            play_pedal_sweep(hs(F_B, [2, 3, 4, 6, 7, 8, 9, 11, 9, 7]), 2.5, amp_start=0.18, amp_end=0.27, extra_tail=4.0, surge=1.45)
            play_pedal_sweep(hs(F_B, [1, 2, 3, 4, 6, 7, 8, 9, 10, 12, 9, 6]), 4.0, amp_start=0.22, amp_end=0.15, extra_tail=3.5)

            # Bars 7-8 (8 beats): Receding una corda sigh
            play_pedal_sweep(hs(F_B, [1, 2, 3, 4, 6, 7, 4, 3]), 4.0, amp_start=0.12, amp_end=0.09, extra_tail=3.5, una_corda=True)
            piano_chord(hs(F_B, [1, 2, 4, 6]), amp=0.13, dur=4.0, pedal_tail=4.5, roll_beats=0.14, accent=0.86, una_corda=True)

            # === SECTION II (Beats 32-64): Impulsive Shifts Between Single Fundamentals ===
            # Bars 9-10 (8 beats): SHIFT 1 -> Abyssal F_G (24.69 Hz, G0)
            piano_chord(hs(F_G, [1, 2, 3, 4]), amp=0.28, dur=2.0, pedal_tail=6.0, roll_beats=0.06, accent=1.30)
            play_pedal_sweep(hs(F_G, [2, 3, 4, 5, 6, 7, 8, 6]), 2.0, amp_start=0.17, amp_end=0.24, extra_tail=4.0)
            play_pedal_sweep(hs(F_G, [1, 2, 3, 4, 6, 7, 9, 7, 6, 4]), 4.0, amp_start=0.20, amp_end=0.26, extra_tail=3.5, surge=1.35)

            # Bars 11-12 (8 beats): SHIFT 2 -> Minor-third F_D (37.04 Hz) — Subito ppp then subito ff!
            # Bar 11 (4 beats): Whispered una corda wave
            play_pedal_sweep(hs(F_D, [1, 2, 3, 4, 6, 7, 6, 4]), 4.0, amp_start=0.10, amp_end=0.14, extra_tail=3.5, una_corda=True)
            # Bar 12 (4 beats): Violent subito ff eruption!
            piano_chord(hs(F_D, [1, 2, 3, 4]), amp=0.30, dur=1.5, pedal_tail=4.0, roll_beats=0.04, accent=1.38)
            play_pedal_sweep(hs(F_D, [2, 3, 4, 6, 7, 9, 11, 8]), 2.5, amp_start=0.21, amp_end=0.29, extra_tail=3.0, surge=1.50)

            # Bars 13-14 (8 beats): SHIFT 3 -> Subdominant F_E (41.16 Hz) — Passionate waves
            for b_e in range(2):
                play_pedal_sweep(
                    hs(F_E, [1, 2, 3, 4, 6, 7, 9, 11, 8, 6]),
                    4.0,
                    amp_start=0.18 + 0.02 * b_e,
                    amp_end=0.27 + 0.02 * b_e,
                    extra_tail=3.5,
                    surge=1.40,
                )

            # Bars 15-16 (8 beats): SHIFT 4 -> Dominant F_FS (46.30 Hz) — Martellato & Cadenza foundation
            # Bar 15 beats 1-2 (2.0 beats): Razor-sharp unpedaled martellato chords!
            for ch in [[2, 3, 5], [2, 4, 7], [3, 5, 8], [2, 4, 9]]:
                piano_chord(hs(F_FS, ch), amp=0.29, dur=0.34, pedal_tail=0.0, accent=1.36)
                sleep(0.16)
            # Bar 15 beat 3 to Bar 16 beat 4 (6.0 beats): Deep pedaled F_FS foundation under RH cadenza
            piano_chord(hs(F_FS, [1, 2, 3, 4]), amp=0.29, dur=2.0, pedal_tail=6.0, roll_beats=0.05, accent=1.32)
            play_pedal_sweep(hs(F_FS, [2, 3, 4, 5, 6, 7, 8, 6]), 4.0, amp_start=0.20, amp_end=0.15, extra_tail=3.5)

            # === SECTION III (Beats 64-88): Dual Simultaneous Base Frequencies ===
            # Bars 17-18 (8 beats): DUAL SERIES I (F_B + F_FS) — Intimate una corda nocturne
            for _ in range(2):
                wave_bfs = [
                    h(F_B, 1), h(F_B, 2), h(F_FS, 2), h(F_B, 3),
                    h(F_FS, 3), h(F_B, 4), h(F_FS, 4), h(F_B, 6),
                ]
                play_pedal_sweep(wave_bfs, 4.0, amp_start=0.11, amp_end=0.16, extra_tail=3.5, una_corda=True)

            # Bars 19-20 (8 beats): DUAL SERIES II (F_B + F_DS — 4:5 Major-Third Poly-Series)
            for b_i in range(2):
                wave_bds = [
                    h(F_B, 1), h(F_DS, 1), h(F_B, 2), h(F_DS, 2),
                    h(F_B, 3), h(F_DS, 3), h(F_B, 4), h(F_DS, 4),
                    h(F_B, 6), h(F_DS, 5),
                ]
                play_pedal_sweep(wave_bds, 4.0, amp_start=0.15 + 0.02 * b_i, amp_end=0.23 + 0.02 * b_i, extra_tail=3.5)

            # Bars 21-22 (8 beats): DUAL SERIES III (F_G + F_FS — Passionate stretto surge)
            for b_i in range(2):
                wave_gfs = [
                    h(F_G, 1), h(F_G, 2), h(F_FS, 2), h(F_G, 4),
                    h(F_FS, 3), h(F_G, 6), h(F_FS, 4), h(F_G, 7),
                    h(F_FS, 5), h(F_G, 9),
                ]
                play_pedal_sweep(wave_gfs, 4.0, amp_start=0.19 + 0.02 * b_i, amp_end=0.29 + 0.02 * b_i, extra_tail=3.5, surge=1.45)

            # === SECTION IV (Beats 88-112): 3 & 4 Simultaneous Base Frequencies ===
            # Bars 23-24 (8 beats): TRIPLE SERIES (F_B + F_D + F_FS — 10:12:15 Minor Triad of Fundamentals!)
            for _ in range(2):
                piano_chord([h(F_B, 1), h(F_D, 1), h(F_FS, 1), h(F_B, 2)], amp=0.31, dur=1.5, pedal_tail=4.5, roll_beats=0.05, accent=1.35)
                play_pedal_sweep(
                    [h(F_B, 2), h(F_D, 2), h(F_FS, 2), h(F_B, 3), h(F_D, 3), h(F_FS, 3), h(F_B, 4), h(F_D, 4)],
                    2.5,
                    amp_start=0.20,
                    amp_end=0.28,
                    extra_tail=3.0,
                )

            # Bars 25-26 (8 beats): QUADRUPLE SERIES I (F_B + F_DS + F_FS + F_A — 4:5:6:7!)
            for _ in range(2):
                piano_chord([h(F_B, 1), h(F_DS, 1), h(F_FS, 1), h(F_A, 1)], amp=0.32, dur=1.5, pedal_tail=4.5, roll_beats=0.06, accent=1.38)
                play_pedal_sweep(
                    [h(F_B, 2), h(F_DS, 2), h(F_FS, 2), h(F_A, 2), h(F_B, 3), h(F_DS, 3), h(F_FS, 3), h(F_A, 3)],
                    2.5,
                    amp_start=0.21,
                    amp_end=0.29,
                    extra_tail=3.0,
                )

            # Bars 27-28 (8 beats): QUADRUPLE SERIES II (F_B + F_E + F_FS + F_A) under volcanic cascade
            piano_chord([h(F_B, 1), h(F_E, 1), h(F_FS, 1), h(F_A, 1), h(F_B, 2)], amp=0.32, dur=4.0, pedal_tail=8.0, roll_beats=0.06, accent=1.36)
            play_pedal_sweep(
                [h(F_B, 2), h(F_E, 2), h(F_FS, 2), h(F_A, 2), h(F_B, 3), h(F_E, 3), h(F_FS, 3), h(F_B, 4)],
                4.0,
                amp_start=0.22,
                amp_end=0.15,
                extra_tail=4.0,
            )

            # === SECTION V (Beats 112-128): Lento estinto — Solitary F_B Coda ===
            # Bars 29-30 (8 beats): Hushed una corda funeral toll
            piano_chord(hs(F_B, [1, 2, 3, 4]), amp=0.14, dur=4.0, pedal_tail=8.0, roll_beats=0.14, accent=0.86, una_corda=True)
            play_pedal_sweep(hs(F_B, [2, 3, 4, 6, 4, 3]), 4.0, amp_start=0.10, amp_end=0.07, extra_tail=5.0, una_corda=True)
            # Bars 31-32 (8 beats): Final abyssal B0 harmonic foundation chord (ppp -> niente)
            piano_chord(hs(F_B, [1, 2, 3, 4, 6]), amp=0.12, dur=8.0, pedal_tail=9.0, roll_beats=0.18, accent=0.82, una_corda=True)

        # --------------------------------------------------------------------
        # RIGHT HAND THREAD: Weeping Una Corda Melody, Fioritura Bursts & Bells
        # --------------------------------------------------------------------
        @in_thread(name="piano_rh")
        def piano_rh_part():
            # === SECTION I (Beats 0-32): Single Base Frequency F_B ===
            # Bars 1-2 (8 beats): Dark Russian bell answers to the LH tolls
            for ch_p, acc in [([6, 8, 11, 15], 1.20), ([7, 9, 12, 19], 1.24)]:
                sleep(1.5)
                piano_chord(hs(F_B, ch_p), amp=0.23, dur=2.5, pedal_tail=3.5, roll_beats=0.07, accent=acc)

            # Bars 3-4 (8 beats): Intimate, weeping una corda melody on partials 11, 10, 9, 7, 13, 15, 14, 11
            weeping_melody = [
                ([7, 11], 1.5, 0.15, 0.94),
                ([6, 10], 0.5, 0.13, 0.88),
                ([6, 9],  1.0, 0.14, 0.92),
                ([5, 7],  1.0, 0.12, 0.86),
                ([8, 13], 1.5, 0.16, 0.98),
                ([9, 15], 0.5, 0.17, 1.02),
                ([8, 14], 1.0, 0.15, 0.94),
                ([7, 11], 1.0, 0.13, 0.88),
            ]
            for ch_p, d, a, acc in weeping_melody:
                piano_chord(hs(F_B, ch_p), amp=a, dur=d, pedal_tail=3.0, roll_beats=0.06, accent=acc, una_corda=True)

            # Bars 5-6 (8 beats): Sudden impulsive Rachmaninoff outburst!
            # Bar 5 (4 beats): Anguished ff bell proclamations
            piano_chord(hs(F_B, [8, 11, 13, 16]), amp=0.27, dur=1.5, pedal_tail=4.0, roll_beats=0.05, accent=1.30)
            piano_chord(hs(F_B, [9, 12, 15, 19]), amp=0.29, dur=1.0, pedal_tail=3.5, roll_beats=0.04, accent=1.34)
            piano_chord(hs(F_B, [11, 14, 18, 22]), amp=0.31, dur=1.5, pedal_tail=4.5, roll_beats=0.04, accent=1.38)
            # Bar 6 (4 beats): Rapid 24-note 32nd-note harmonic fioritura sweep up to partial 28 and down!
            fioritura_b = hs(
                F_B,
                [8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 21, 22, 24, 26, 28, 24, 21, 19, 16, 14, 13, 11, 9],
            )
            play_pedal_sweep(fioritura_b, 4.0, amp_start=0.20, amp_end=0.31, extra_tail=3.5, accent_every=6, surge=1.45)

            # Bars 7-8 (8 beats): Sudden heartbroken pullback (una corda)
            for ch_p, d, a in [([8, 11, 15], 2.0, 0.15), ([7, 10, 13], 2.0, 0.13), ([6, 9, 11], 2.0, 0.12), ([6, 8, 12], 2.0, 0.11)]:
                piano_chord(hs(F_B, ch_p), amp=a, dur=d, pedal_tail=3.5, roll_beats=0.10, accent=0.88, una_corda=True)

            # === SECTION II (Beats 32-64): Impulsive Shifts Between Single Fundamentals ===
            # Bars 9-10 (8 beats): SHIFT 1 -> Abyssal F_G (24.69 Hz) — Dark bronze bells & cascade
            piano_chord(hs(F_G, [8, 10, 12, 15, 19]), amp=0.27, dur=2.0, pedal_tail=5.0, roll_beats=0.06, accent=1.28)
            piano_chord(hs(F_G, [9, 11, 14, 18, 22]), amp=0.29, dur=2.0, pedal_tail=4.5, roll_beats=0.06, accent=1.32)
            play_pedal_sweep(
                hs(F_G, [24, 22, 20, 19, 18, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6]),
                4.0,
                amp_start=0.28,
                amp_end=0.18,
                extra_tail=3.0,
                accent_every=4,
            )

            # Bars 11-12 (8 beats): SHIFT 2 -> Minor-third F_D (37.04 Hz) — Subito ppp vs Subito ff!
            # Bar 11 (4 beats): Whispered una corda plea
            for ch_p, d in [([7, 9, 11, 14], 2.0), ([6, 8, 11, 13], 2.0)]:
                piano_chord(hs(F_D, ch_p), amp=0.14, dur=d, pedal_tail=3.5, roll_beats=0.10, accent=0.88, una_corda=True)
            # Bar 12 (4 beats): Impulsive 16-note ff lightning sweep on F_D!
            play_pedal_sweep(
                hs(F_D, [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 21, 22, 24]),
                4.0,
                amp_start=0.20,
                amp_end=0.32,
                extra_tail=3.5,
                accent_every=4,
                surge=1.50,
            )

            # Bars 13-14 (8 beats): SHIFT 3 -> Subdominant F_E (41.16 Hz) — Anguished octave melody
            for ch_p, d, a, acc in [
                ([8, 11, 16], 1.5, 0.26, 1.26),
                ([7, 10, 14], 0.5, 0.22, 1.12),
                ([9, 13, 18], 2.0, 0.29, 1.32),
                ([10, 14, 20], 1.5, 0.30, 1.36),
                ([9, 12, 19], 0.5, 0.25, 1.18),
                ([8, 11, 16], 2.0, 0.28, 1.28),
            ]:
                piano_chord(hs(F_E, ch_p), amp=a, dur=d, pedal_tail=3.5, roll_beats=0.05, accent=acc)

            # Bars 15-16 (8 beats): SHIFT 4 -> Dominant F_FS (46.30 Hz) — Martellato & 24-note Cadenza
            # Bar 15 beats 1-2 (2.0 beats): Razor-sharp unpedaled martellato chords!
            for ch in [[8, 11, 16], [9, 12, 18], [10, 13, 19], [11, 15, 22]]:
                piano_chord(hs(F_FS, ch), amp=0.30, dur=0.34, pedal_tail=0.0, accent=1.38)
                sleep(0.16)
            # Bar 15 beat 3 to Bar 16 beat 4 (6.0 beats): Dazzling 24-note dominant cadenza sweep!
            cadenza_fs = hs(
                F_FS,
                [24, 22, 20, 19, 18, 16, 15, 14, 13, 12, 11, 10, 8, 9, 10, 11, 12, 14, 15, 16, 18, 19, 15, 12],
            )
            play_pedal_sweep(cadenza_fs, 6.0, amp_start=0.30, amp_end=0.17, extra_tail=3.5, accent_every=6)

            # === SECTION III (Beats 64-88): Dual Simultaneous Base Frequencies ===
            # Bars 17-18 (8 beats): DUAL SERIES I (F_B + F_FS) — Tender una corda duet
            dual_nocturne = [
                ([h(F_B, 9),  h(F_FS, 6),  h(F_B, 12)], 2.0, 0.16, 0.92),
                ([h(F_B, 11), h(F_FS, 7),  h(F_B, 15)], 2.0, 0.18, 0.98),
                ([h(F_B, 12), h(F_FS, 8),  h(F_FS, 11)], 2.0, 0.19, 1.04),
                ([h(F_B, 10), h(F_FS, 6),  h(F_B, 14)], 2.0, 0.15, 0.90),
            ]
            for ch, d, a, acc in dual_nocturne:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.8, roll_beats=0.08, accent=acc, una_corda=True)

            # Bars 19-20 (8 beats): DUAL SERIES II (F_B + F_DS — 4:5 Luminous Poly-Series)
            piano_chord([h(F_B, 8), h(F_DS, 7), h(F_B, 12), h(F_DS, 10)], amp=0.24, dur=2.0, pedal_tail=3.8, roll_beats=0.06, accent=1.18)
            piano_chord([h(F_B, 10), h(F_DS, 8), h(F_B, 15), h(F_DS, 12)], amp=0.26, dur=2.0, pedal_tail=3.8, roll_beats=0.06, accent=1.24)
            shimmer_bds = [
                h(F_B, 10), h(F_DS, 8), h(F_B, 12), h(F_DS, 10),
                h(F_B, 14), h(F_DS, 12), h(F_B, 16), h(F_DS, 14),
                h(F_B, 19), h(F_DS, 15), h(F_B, 22), h(F_DS, 18),
                h(F_B, 19), h(F_DS, 15), h(F_B, 15), h(F_DS, 12),
            ]
            play_pedal_sweep(shimmer_bds, 4.0, amp_start=0.19, amp_end=0.28, extra_tail=3.2, accent_every=4, surge=1.35)

            # Bars 21-22 (8 beats): DUAL SERIES III (F_G + F_FS — Passionate stretto climb)
            piano_chord([h(F_G, 10), h(F_FS, 6), h(F_G, 15), h(F_FS, 9)], amp=0.28, dur=2.0, pedal_tail=3.5, roll_beats=0.05, accent=1.28)
            piano_chord([h(F_G, 12), h(F_FS, 7), h(F_G, 19), h(F_FS, 11)], amp=0.30, dur=2.0, pedal_tail=3.5, roll_beats=0.05, accent=1.34)
            surge_gfs = sorted(
                [h(F_G, n) for n in [12, 14, 16, 18, 20, 22, 24, 28]]
                + [h(F_FS, n) for n in [7, 8, 9, 10, 11, 12, 14, 16]]
            )
            play_pedal_sweep(surge_gfs, 4.0, amp_start=0.22, amp_end=0.33, extra_tail=3.5, accent_every=4, surge=1.50)

            # === SECTION IV (Beats 88-112): 3 & 4 Simultaneous Base Frequencies ===
            # Bars 23-24 (8 beats): TRIPLE SERIES (F_B + F_D + F_FS — Colossal Russian Cathedral Bells!)
            for ch, d, acc in [
                ([h(F_B, 8),  h(F_D, 7),  h(F_FS, 6),  h(F_B, 12), h(F_D, 11)], 2.0, 1.36),
                ([h(F_B, 10), h(F_D, 9),  h(F_FS, 7),  h(F_B, 15), h(F_FS, 10)], 2.0, 1.34),
                ([h(F_B, 11), h(F_D, 10), h(F_FS, 8),  h(F_B, 16), h(F_D, 14)], 2.0, 1.40),
                ([h(F_B, 12), h(F_D, 11), h(F_FS, 9),  h(F_B, 19), h(F_FS, 12)], 2.0, 1.38),
            ]:
                piano_chord(ch, amp=0.31, dur=d, pedal_tail=4.0, roll_beats=0.05, accent=acc)

            # Bars 25-26 (8 beats): QUADRUPLE SERIES I (F_B + F_DS + F_FS + F_A — 4:5:6:7!)
            for ch, d, acc in [
                ([h(F_B, 10), h(F_DS, 8),  h(F_FS, 7),  h(F_A, 6),  h(F_B, 16)], 2.0, 1.38),
                ([h(F_B, 12), h(F_DS, 10), h(F_FS, 8),  h(F_A, 7),  h(F_DS, 15)], 2.0, 1.40),
                ([h(F_B, 14), h(F_DS, 11), h(F_FS, 9),  h(F_A, 8),  h(F_B, 19)], 2.0, 1.42),
                ([h(F_B, 16), h(F_DS, 12), h(F_FS, 10), h(F_A, 9),  h(F_FS, 15)], 2.0, 1.45),
            ]:
                piano_chord(ch, amp=0.32, dur=d, pedal_tail=4.5, roll_beats=0.06, accent=acc)

            # Bars 27-28 (8 beats): QUADRUPLE SERIES II — Volcanic 32-note Cross-Series Cascade!
            quad_cascade_b = sorted(
                [h(F_B, n) for n in [8, 10, 12, 14, 16, 19, 22, 24, 28]]
                + [h(F_E, n) for n in [6, 8, 10, 12, 14, 16, 18, 20]]
                + [h(F_FS, n) for n in [6, 7, 9, 10, 11, 12, 14, 16]]
                + [h(F_A, n) for n in [5, 6, 7, 8, 9, 10, 12]],
                reverse=True,
            )
            play_pedal_sweep(quad_cascade_b, 8.0, amp_start=0.33, amp_end=0.18, extra_tail=4.5, accent_every=4)

            # === SECTION V (Beats 112-128): Lento estinto — Solitary F_B Coda ===
            # Bars 29-30 (8 beats): Fragile, weeping una corda fragments (partials 15, 13, 11, 9)
            for p_ch, d, a in [([9, 15], 2.5, 0.13), ([8, 13], 1.5, 0.11), ([7, 11], 2.0, 0.10), ([6, 9], 2.0, 0.09)]:
                piano_chord(hs(F_B, p_ch), amp=a, dur=d, pedal_tail=4.5, roll_beats=0.10, accent=0.86, una_corda=True)

            # Bars 31-32 (8 beats): Final spectral bell + solitary partial 24 disappearing into silence
            piano_chord(hs(F_B, [8, 10, 12, 15, 19, 24]), amp=0.12, dur=4.0, pedal_tail=8.0, roll_beats=0.18, accent=0.84, una_corda=True)
            piano_note(h(F_B, 24), amp=0.07, dur=4.0, pedal_tail=6.0, accent=0.80, una_corda=True)
            sleep(4.0)

        # --------------------------------------------------------------------
        # MAIN TIMELINE SECTION MARKERS (32 bars of 4/4 = 128 beats)
        # --------------------------------------------------------------------
        with section("I_grave_lugubre_single_fundamental", bars=8):
            sleep(bars(8))

        with section("II_impulsivo_shifting_fundamentals", bars=8):
            sleep(bars(8))

        with section("III_intimo_ed_appassionato_dual_fundamentals", bars=6):
            sleep(bars(6))

        with section("IV_campane_colossali_multi_fundamentals", bars=6):
            sleep(bars(6))

        with section("V_lento_estinto_coda", bars=4):
            sleep(bars(4))
