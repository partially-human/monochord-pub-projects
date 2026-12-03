"""Prélude Spectral No. 3 in F# — Vivace brillante ed capriccioso (Solo Piano).

Cast in 3/4 meter with a quicksilver, mercurial, ecstatic scherzando character:
  I.   Vivace scherzando: Single base frequency (F_FS = 46.25 Hz, F#1) —
       playful staccato leaps alternating with shimmering pedaled water-cascades.
  II.  Capriccioso agitato: Sudden dramatic shifts between single base frequencies
       (F_DS = 38.54 Hz relative minor -> F_BB = 57.81 Hz major mediant ->
        F_GS = 52.03 Hz -> F_CS = 69.37 Hz dominant).
  III. Poco meno mosso, luminoso: Two base frequencies sounding simultaneously
       (F_FS + F_CS, F_FS + F_BB, F_DS + F_CS) in flowing 2-against-3 cross-rhythms.
  IV.  Presto scintillante: Three & four simultaneous base frequencies
       (F_FS + F_GS + F_CS and F_FS + F_BB + F_CS + F_E) with dazzling upper-register
       virtuosic bursts, dissolving into a capricious final rocket on F_FS.
"""

import os
import sys

from monochord import *

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import spectral_piano as sp

# Explicit 3/4 damper-pedal spans (start_beat, end_beat, clears_to_dry_after)
_PEDAL_SPANS = [
    (0.0, 3.0, True),       # Bar 1: dry staccato
    (3.0, 9.0, True),       # Bars 2-3: F_FS -> clears to dry Bar 4 (9..12)
    (9.0, 12.0, True),
    (12.0, 24.0, False),    # Bars 5-8: F_FS water-cascade
    (24.0, 30.0, True),     # Bars 9-10: F_FS una corda -> clears to dry Bar 11 (30..33)
    (30.0, 33.0, True),
    (33.0, 36.0, False),    # Bar 12: F_FS -> clears at F_DS shift (36)
    (36.0, 42.0, True),     # Bars 13-14: F_DS -> clears to dry Bar 15 (42..45)
    (42.0, 45.0, True),
    (45.0, 48.0, False),    # Bar 16: F_DS -> clears at F_BB shift (48)
    (48.0, 57.0, True),     # Bars 17-19: F_BB -> clears to dry Bar 20 (57..60)
    (57.0, 60.0, True),
    (60.0, 66.0, False),    # Bars 21-22: F_GS -> clears at F_CS shift (66)
    (66.0, 72.0, False),    # Bars 23-24: F_CS -> clears at [F_FS, F_CS] (72)
    (72.0, 84.0, False),    # Bars 25-28: [F_FS, F_CS] -> clears at [F_FS, F_BB] (84)
    (84.0, 96.0, False),    # Bars 29-32: [F_FS, F_BB] -> clears at [F_DS, F_CS] (96)
    (96.0, 108.0, False),   # Bars 33-36: [F_DS, F_CS] -> clears at 3-series (108)
    (108.0, 117.0, True),   # Bars 37-39: 3-series -> clears to dry Bar 40 (117..120)
    (117.0, 120.0, True),
    (120.0, 132.0, False),  # Bars 41-44: 4-series -> clears at pure F_FS (132)
    (132.0, 141.0, True),   # Bars 45-47: F_FS rocket -> clears to dry Bar 48 (141..144)
    (141.0, 144.0, True),
]
sp.set_pedal_spans(_PEDAL_SPANS, coda_beat=132.0, bar_beats=3.0)

# ============================================================================
# 1. HARMONIC SERIES FUNDAMENTALS (Hz) & HELPERS
# ============================================================================
# Primary base frequency: F#1 / Gb1 = 46.2493 Hz
F_FS = 46.2493
F_DS = F_FS * (5.0 / 6.0)   # 38.5411 Hz (~D#1, shadowy relative minor)
F_GS = F_FS * (9.0 / 8.0)   # 52.0305 Hz (~G#1, bright supertonic)
F_BB = F_FS * (5.0 / 4.0)   # 57.8116 Hz (~A#1/Bb1, radiant major mediant)
F_B = F_FS * (4.0 / 3.0)    # 61.6657 Hz (~B1, subdominant)
F_CS = F_FS * (3.0 / 2.0)   # 69.3740 Hz (~C#2, sparkling dominant)
F_E = F_FS * (7.0 / 4.0)    # 80.9363 Hz (~E2, harmonic seventh)


def h(f0, n):
    """Return the n-th harmonic partial frequency (n * f0) in Hz."""
    return float(f0) * float(n)


def hs(f0, ns):
    """Return a list of harmonic partial frequencies [n * f0 for n in ns]."""
    return [float(f0) * float(n) for n in ns]


def clamp(val, low, high):
    return max(low, min(high, val))


# ============================================================================
# 2. GRAND PIANO SYNTHESIS & DAMPER PEDAL ENGINE (CRISP HAMMER ATTACK)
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
    top_voicing=1.34,
):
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
            voice_w = 1.16
            note_acc = accent * 1.04
        else:
            voice_w = 0.79
            note_acc = max(0.82, accent * 0.94)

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
    amp_start=0.15,
    amp_end=0.26,
    pedal_hold=True,
    extra_tail=1.4,
    una_corda=False,
    accent_every=4,
    surge=1.25,
):
    n = len(freqs)
    if n == 0:
        sleep(total_beats)
        return

    if n >= 4:
        raw_weights = []
        for i in range(n):
            p_pos = i / float(n - 1)
            if i == 0:
                w = 1.24
            elif i == n - 1:
                w = 1.20
            else:
                w = 0.88 + 0.24 * ((p_pos - 0.45) ** 2)
            raw_weights.append(w)
        w_sum = sum(raw_weights)
        steps = [total_beats * (w / w_sum) for w in raw_weights]
        steps[-1] = max(0.001, total_beats - sum(steps[:-1]))
    else:
        step_u = total_beats / float(n)
        steps = [step_u] * n

    elapsed = 0.0
    max_f = max(freqs)
    for i, f in enumerate(freqs):
        step_i = steps[i]
        prog = i / float(max(1, n - 1))
        shaped_prog = prog ** surge if amp_end >= amp_start else 1.0 - ((1.0 - prog) ** surge)
        cur_amp = amp_start + (amp_end - amp_start) * shaped_prog
        if i == 0:
            acc = 1.24 if not una_corda else 1.06
        elif i == n - 1:
            acc = 1.28 if amp_end >= amp_start else 0.96
        elif n <= 8 and abs(f - max_f) < 1e-6:
            acc = 1.32 if not una_corda else 1.12
        elif accent_every and i % accent_every == 0:
            acc = 1.20
        else:
            acc = 1.08 if n <= 8 else 0.92
        rem_in_sweep = max(0.05, total_beats - elapsed)
        tail = (rem_in_sweep + max(float(extra_tail), 2.2)) if pedal_hold else 0.0
        piano_note(
            f,
            amp=cur_amp,
            dur=step_i,
            pedal_tail=tail,
            accent=acc,
            una_corda=una_corda,
            rich_unison=(step_i >= 0.15),
            in_sweep=True,
        )
        sleep(step_i)
        elapsed += step_i


def pedal_resonance_swell(fundamentals, dur_beats, amp=0.050, attack_beats=0.30):
    """Sympathetic open-string resonance when the damper pedal is depressed."""
    sp.resonance(fundamentals, dur_beats, amp=amp, attack=attack_beats)


# ============================================================================
# 3. MAIN COMPOSITION TIMELINE (3/4 METER, 48 BARS = 144 BEATS)
# ============================================================================
with run_track("render/3-capriccioso.wav", play_after=False, midi="render/3-capriccioso.mid", gain_db=3.2):
    use_time_signature(3)
    use_bpm(112)

    # Rachmaninoff-style mercurial, impulsive rubato tempo map across 144 beats (48 bars of 3/4):
    use_tempo_map(
        [
            # Section I: Vivace scherzando on single base frequency F_FS (Beats 0-36)
            (0, 96),     # Crisp poised opening
            (3, 132),    # Impulsive spring into pedaled waltz wave
            (9, 108),
            (12, 82),    # Playful, capricious hesitation on dry staccato leaps
            (15, 148),   # Dazzling headlong rush into the jeweled water-cascade!
            (21, 158),   # Crest of the cascade
            (24, 96),    # Sudden expressive pullback on bell chords
            (27, 84),    # Moody, sensitive una corda reflection on upper primes
            (33, 128),   # Sharp staccato wink
            (35, 68),    # Hushed, suspended breath before Section II
            (36, 134),
            # Section II: Capriccioso agitato — Shifting fundamentals (Beats 36-72)
            (40, 152),   # Dark agitated surge on F_DS
            (45, 94),    # Heavy martellato emphasis
            (48, 142),
            (51, 162),   # Radiant, volcanic major-mediant burst on F_BB!
            (57, 104),   # Broadening on resonant F_BB bells
            (60, 82),    # Capricious dry staccato tiptoe
            (63, 126),   # Urgent climb on F_GS
            (69, 156),   # Sparkling dominant trill acceleration on F_CS
            (72, 74),    # Deep, lingering rubato breath into Section III
            # Section III: Poco meno mosso, luminoso — Dual simultaneous series (Beats 72-108)
            (76, 86),    # Tender, intimate cantabile opening
            (81, 114),   # Passionate rubato swell
            (84, 78),    # Lingering sigh
            (90, 122),   # Luminous 4:5 poly-series blossoming
            (96, 92),    # Expressive tenuto before the surge
            (102, 138),  # Passionate accelerando on F_DS + F_CS
            (108, 158),  # Hurling headlong into the climax!
            # Section IV: Presto scintillante — 3 & 4 simultaneous series + Finale (Beats 108-144)
            (114, 164),  # Blazing triple-series cascade
            (117, 98),   # Crisp, rhythmic scherzando martellato
            (120, 92),   # Broad, colossal 4-series bell proclamations (4:5:6:7!)
            (126, 162),  # Ecstatic 4-series whirlwind burst
            (132, 168),  # Final virtuosic rocket on F_FS!
            (141, 82),   # Sudden poised silence & wink
            (144, 72),
        ],
        curve="cosine",
    )

    with sp.tone(), sp.hall(send=0.26, room=0.84, damp=0.30, trim=0.76):
        # --------------------------------------------------------------------
        # PEDAL THREAD: Crisp staccato gaps alternating with lush pedal washes
        # --------------------------------------------------------------------
        @in_thread(name="piano_pedal")
        def piano_pedal_part():
            # Section I (Beats 0-36): F_FS single fundamental
            sleep(3.0)                                        # Bar 1: dry staccato opening!
            pedal_resonance_swell(F_FS, 6.0, amp=0.050)       # Bars 2-3: shimmering pedal
            sleep(3.0)                                        # Bar 4: dry capricious leaps
            pedal_resonance_swell(F_FS, 12.0, amp=0.064)      # Bars 5-8: long water-cascade pedal!
            pedal_resonance_swell(F_FS, 6.0, amp=0.044)       # Bars 9-10: sensitive una corda
            sleep(3.0)                                        # Bar 11: dry staccato
            pedal_resonance_swell(F_FS, 3.0, amp=0.042)       # Bar 12

            # Section II (Beats 36-72): Shifting fundamentals (F_DS -> F_BB -> F_GS -> F_CS)
            pedal_resonance_swell(F_DS, 6.0, amp=0.060)       # Bars 13-14: shadowy F_DS
            sleep(3.0)                                        # Bar 15: dry martellato
            pedal_resonance_swell(F_DS, 3.0, amp=0.058)       # Bar 16
            pedal_resonance_swell(F_BB, 9.0, amp=0.068)       # Bars 17-19: radiant F_BB cascade!
            sleep(3.0)                                        # Bar 20: dry wink
            pedal_resonance_swell(F_GS, 6.0, amp=0.055)       # Bars 21-22: F_GS
            pedal_resonance_swell(F_CS, 6.0, amp=0.068)       # Bars 23-24: F_CS dominant trill

            # Section III (Beats 72-108): Dual simultaneous fundamentals
            pedal_resonance_swell([F_FS, F_CS], 12.0, amp=0.058)  # Bars 25-28: F_FS + F_CS
            pedal_resonance_swell([F_FS, F_BB], 12.0, amp=0.064)  # Bars 29-32: F_FS + F_BB
            pedal_resonance_swell([F_DS, F_CS], 12.0, amp=0.070)  # Bars 33-36: F_DS + F_CS

            # Section IV (Beats 108-144): 3 & 4 simultaneous fundamentals -> single F_FS
            pedal_resonance_swell([F_FS, F_GS, F_CS], 9.0, amp=0.074)         # Bars 37-39: 3 series
            sleep(3.0)                                                        # Bar 40: dry scherzando
            pedal_resonance_swell([F_FS, F_BB, F_CS, F_E], 12.0, amp=0.078)   # Bars 41-44: 4 series!
            pedal_resonance_swell(F_FS, 9.0, amp=0.060)                       # Bars 45-47: pure F_FS rocket
            sleep(3.0)                                                        # Bar 48: crisp staccato finish!

        # --------------------------------------------------------------------
        # LEFT HAND THREAD: Buoyant 3/4 waltz-arpeggios, ripples & bell bass
        # --------------------------------------------------------------------
        @in_thread(name="piano_lh")
        def piano_lh_part():
            # === SECTION I (Beats 0-36): Single Base Frequency F_FS (46.25 Hz) ===
            # Bar 1 (3 beats): Crisp staccato bass + fifth-sixth chords (pedal UP)
            piano_note(h(F_FS, 2), amp=0.26, dur=0.5, pedal_tail=0.0, accent=1.28)
            sleep(1.0)
            piano_chord(hs(F_FS, [3, 5, 7]), amp=0.23, dur=0.5, pedal_tail=0.0, accent=1.18)
            sleep(0.5)
            piano_chord(hs(F_FS, [4, 6, 9]), amp=0.24, dur=0.5, pedal_tail=0.0, accent=1.22)

            # Bars 2-3 (6 beats): Flowing 6/8 pedaled waltz wave on F_FS (tapered under RH melodic turn)
            play_pedal_sweep(hs(F_FS, [1, 2, 3, 5, 6, 8]), 3.0, amp_start=0.16, amp_end=0.12, extra_tail=2.2)
            play_pedal_sweep(hs(F_FS, [1, 2, 3, 5, 6, 8]), 3.0, amp_start=0.16, amp_end=0.14, extra_tail=2.0)

            # Bar 4 (3 beats): Capricious staccato dialogue
            for p_n in [2, 3, 4, 5, 6, 7]:
                piano_note(h(F_FS, p_n), amp=0.21, dur=0.35, pedal_tail=0.0, accent=1.20)
                sleep(0.5)

            # Bars 5-8 (12 beats): Sparkling water-ripples under RH virtuosic cascade
            for bar_i in range(4):
                play_pedal_sweep(
                    hs(F_FS, [1, 2, 3, 4, 5, 6, 7, 8, 9, 8, 6, 4]),
                    3.0,
                    amp_start=0.16 + 0.018 * bar_i,
                    amp_end=0.25 + 0.018 * bar_i,
                    extra_tail=3.0,
                )

            # Bars 9-12 (12 beats): Darkening upper partials (sensitive una corda) then crisp staccato
            play_pedal_sweep(hs(F_FS, [2, 3, 5, 7, 9, 11]), 3.0, amp_start=0.13, amp_end=0.18, extra_tail=3.0, una_corda=True)
            play_pedal_sweep(hs(F_FS, [1, 3, 4, 6, 7, 10]), 3.0, amp_start=0.12, amp_end=0.17, extra_tail=2.5, una_corda=True)
            # Bar 11 (3 beats): Dry staccato chords (subito scherzando!)
            for ch in [[3, 5, 8], [4, 7, 10], [3, 6, 9]]:
                piano_chord(hs(F_FS, ch), amp=0.25, dur=0.6, pedal_tail=0.0, accent=1.26)
                sleep(0.4)
            # Bar 12 (3 beats): Hushed, sensitive pedaled resolution on [1, 2, 5, 8]
            piano_chord(hs(F_FS, [1, 2, 5, 8]), amp=0.16, dur=3.0, pedal_tail=3.5, roll_beats=0.12, accent=0.88, una_corda=True)

            # === SECTION II (Beats 36-72): Shifting Base Frequencies ===
            # Bars 13-16 (12 beats): SHIFT 1 -> Shadowy relative minor F_DS (38.54 Hz)
            for _ in range(2):
                play_pedal_sweep(hs(F_DS, [1, 2, 3, 4, 6, 7, 9, 7, 4]), 3.0, amp_start=0.19, amp_end=0.28, extra_tail=2.5, surge=1.35)
            # Bar 15 (3 beats): Unpedaled martellato syncopation on F_DS
            for ch in [[2, 5, 7], [3, 6, 9], [4, 7, 11]]:
                piano_chord(hs(F_DS, ch), amp=0.30, dur=0.65, pedal_tail=0.0, accent=1.32)
                sleep(0.35)
            play_pedal_sweep(hs(F_DS, [1, 2, 4, 6, 8, 10]), 3.0, amp_start=0.18, amp_end=0.26, extra_tail=2.5)

            # Bars 17-20 (12 beats): SHIFT 2 -> Radiant major-mediant F_BB (57.81 Hz)
            for _ in range(3):
                play_pedal_sweep(
                    hs(F_BB, [1, 2, 3, 4, 5, 6, 8, 6, 4]),
                    3.0,
                    amp_start=0.18,
                    amp_end=0.27,
                    extra_tail=2.8,
                )
            # Bar 20 (3 beats): Playful dry staccato bass drops (delicate, witty)
            for p_n in [6, 5, 4, 3, 2, 1]:
                piano_note(h(F_BB, p_n), amp=0.18, dur=0.32, pedal_tail=0.0, accent=1.18)
                sleep(0.5)

            # Bars 21-24 (12 beats): SHIFT 3 -> F_GS (52.03 Hz) & Dominant F_CS (69.37 Hz)
            for _ in range(2):
                play_pedal_sweep(hs(F_GS, [1, 2, 3, 4, 5, 7]), 3.0, amp_start=0.17, amp_end=0.25, extra_tail=2.5)
            piano_chord(hs(F_CS, [1, 2, 3]), amp=0.30, dur=1.5, pedal_tail=6.0, roll_beats=0.05, accent=1.28)
            play_pedal_sweep(hs(F_CS, [2, 3, 4, 5, 6, 7, 8, 6, 4]), 4.5, amp_start=0.18, amp_end=0.27, extra_tail=2.5, surge=1.4)

            # === SECTION III (Beats 72-108): Dual Simultaneous Base Frequencies ===
            # Bars 25-28 (12 beats): DUAL SERIES I (F_FS + F_CS — Sensitive cantabile opening)
            for b in range(4):
                wave = [
                    h(F_FS, 1), h(F_FS, 2), h(F_CS, 2),
                    h(F_FS, 4), h(F_CS, 3), h(F_FS, 5),
                    h(F_CS, 4), h(F_FS, 6), h(F_CS, 3),
                ]
                play_pedal_sweep(wave, 3.0, amp_start=0.13 + 0.01 * b, amp_end=0.20 + 0.01 * b, extra_tail=2.8, una_corda=(b < 2))

            # Bars 29-32 (12 beats): DUAL SERIES II (F_FS + F_BB — 4:5 Major-Third Poly-Series)
            for b in range(4):
                wave = [
                    h(F_FS, 1), h(F_BB, 1), h(F_FS, 2),
                    h(F_BB, 2), h(F_FS, 3), h(F_BB, 3),
                    h(F_FS, 4), h(F_BB, 4), h(F_FS, 5),
                ]
                play_pedal_sweep(wave, 3.0, amp_start=0.17, amp_end=0.25, extra_tail=2.8)

            # Bars 33-36 (12 beats): DUAL SERIES III (F_DS + F_CS — Passionate buildup)
            for b in range(4):
                wave = [
                    h(F_DS, 1), h(F_DS, 2), h(F_CS, 2),
                    h(F_DS, 3), h(F_CS, 3), h(F_DS, 4),
                    h(F_CS, 4), h(F_DS, 6), h(F_CS, 5),
                ]
                play_pedal_sweep(wave, 3.0, amp_start=0.19 + 0.01 * b, amp_end=0.29 + 0.01 * b, extra_tail=2.8, surge=1.35)

            # === SECTION IV (Beats 108-144): 3 & 4 Simultaneous Base Frequencies + Finale ===
            # Bars 37-39 (9 beats): TRIPLE SERIES (F_FS + F_GS + F_CS)
            for _ in range(3):
                piano_chord([h(F_FS, 1), h(F_GS, 1), h(F_CS, 1)], amp=0.31, dur=0.75, pedal_tail=3.0, roll_beats=0.05, accent=1.28)
                play_pedal_sweep(
                    [h(F_FS, 2), h(F_GS, 2), h(F_CS, 2), h(F_FS, 3), h(F_GS, 3), h(F_CS, 3), h(F_FS, 4), h(F_GS, 4), h(F_CS, 4)],
                    2.25,
                    amp_start=0.19,
                    amp_end=0.27,
                    extra_tail=2.0,
                )
            # Bar 40 (3 beats): Crisp unpedaled scherzando chords!
            for idx in range(3):
                piano_chord([h(F_FS, 2 + idx), h(F_GS, 2 + idx), h(F_CS, 2)], amp=0.30, dur=0.6, pedal_tail=0.0, accent=1.32)
                sleep(0.4)

            # Bars 41-44 (12 beats): QUADRUPLE SERIES (F_FS + F_BB + F_CS + F_E — 4:5:6:7!)
            for _ in range(4):
                piano_chord([h(F_FS, 1), h(F_BB, 1), h(F_CS, 1), h(F_E, 1)], amp=0.32, dur=1.0, pedal_tail=3.0, roll_beats=0.05, accent=1.34)
                play_pedal_sweep(
                    [h(F_FS, 2), h(F_BB, 2), h(F_CS, 2), h(F_E, 2), h(F_FS, 3), h(F_BB, 3), h(F_CS, 3), h(F_E, 3)],
                    2.0,
                    amp_start=0.20,
                    amp_end=0.28,
                    extra_tail=2.2,
                )

            # Bars 45-48 (12 beats): Return to single fundamental F_FS — Sparkling rocket & staccato wink!
            piano_chord(hs(F_FS, [1, 2, 3]), amp=0.26, dur=3.0, pedal_tail=9.0, roll_beats=0.08, accent=1.20)
            play_pedal_sweep(hs(F_FS, [2, 3, 4, 5, 6, 8, 9, 10, 12]), 6.0, amp_start=0.18, amp_end=0.12, extra_tail=3.0, una_corda=True)
            # Bar 48 (3 beats): Two crisp staccato chords to close!
            sleep(1.0)
            piano_chord(hs(F_FS, [3, 5, 7]), amp=0.19, dur=0.4, pedal_tail=0.0, accent=1.22)
            sleep(0.6)
            piano_chord(hs(F_FS, [1, 2, 4, 6]), amp=0.29, dur=0.5, pedal_tail=0.0, accent=1.38)
            sleep(0.5)

        # --------------------------------------------------------------------
        # RIGHT HAND THREAD: Scherzando leaps, jeweled cascades & bell chords
        # --------------------------------------------------------------------
        @in_thread(name="piano_rh")
        def piano_rh_part():
            # === SECTION I (Beats 0-36): Single Base Frequency F_FS ===
            # Bar 1 (3 beats): Playful staccato scherzando motif (pedal UP)
            for p_n, d, a in [(8, 0.5, 0.24), (10, 0.5, 0.25), (11, 0.5, 0.26), (12, 0.5, 0.27), (14, 0.5, 0.26), (15, 0.5, 0.29)]:
                piano_note(h(F_FS, p_n), amp=a, dur=d * 0.68, pedal_tail=0.0, accent=1.26)
                sleep(d)

            # Bars 2-3 (6 beats): Lush pedaled bell-chords & singing ornamental turn on F_FS
            piano_chord(hs(F_FS, [8, 10, 12, 16]), amp=0.24, dur=1.5, pedal_tail=1.6, roll_beats=0.06, accent=1.16)
            play_pedal_sweep(
                hs(F_FS, [14, 15, 16, 15, 14, 12]),
                1.5,
                amp_start=0.29,
                amp_end=0.33,
                extra_tail=3.0,
                accent_every=2,
                surge=0.85,
            )
            # Bar 3 beat 1 (~0:03): Soft harmony cushion [7, 9, 11] + prominent top note 14!
            piano_chord(hs(F_FS, [7, 9, 11]), amp=0.15, dur=0.05, pedal_tail=2.6, roll_beats=0.04, accent=0.92, top_voicing=1.0)
            piano_note(h(F_FS, 14), amp=0.40, dur=1.45, pedal_tail=3.0, accent=1.48)
            sleep(1.45)
            piano_chord(hs(F_FS, [6, 8, 10, 12]), amp=0.23, dur=1.5, pedal_tail=1.8, roll_beats=0.06, accent=1.08)

            # Bar 4 (3 beats): Capricious staccato zig-zag leaps
            for p_n in [16, 11, 18, 13, 20, 15]:
                piano_note(h(F_FS, p_n), amp=0.24, dur=0.34, pedal_tail=0.0, accent=1.24)
                sleep(0.5)

            # Bars 5-8 (12 beats): VIRTUOSIC JEWELED WATER-CASCADE across partials 8..32 of F_FS!
            cascade_up = hs(F_FS, [8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 22, 24, 26, 28, 30, 32])
            play_pedal_sweep(cascade_up, 4.5, amp_start=0.18, amp_end=0.32, extra_tail=7.5, accent_every=6, surge=1.45)
            cascade_sparkle = hs(
                F_FS,
                [30, 26, 28, 24, 26, 22, 24, 20, 22, 18, 20, 16, 19, 15, 18, 14, 17, 13, 16, 12, 15, 11, 14, 10],
            )
            play_pedal_sweep(cascade_sparkle, 4.5, amp_start=0.30, amp_end=0.20, extra_tail=3.5, accent_every=4)
            piano_chord(hs(F_FS, [9, 11, 14, 18]), amp=0.27, dur=1.5, pedal_tail=3.0, roll_beats=0.06, accent=1.22)
            piano_chord(hs(F_FS, [8, 10, 12, 16]), amp=0.23, dur=1.5, pedal_tail=2.0, roll_beats=0.06, accent=1.10)

            # Bars 9-12 (12 beats): Sensitive, intimate upper-prime inflection (13, 17, 19) -> staccato -> repose
            for ch, d in [([10, 13, 19], 1.5), ([9, 12, 17], 1.5), ([8, 11, 16], 1.5), ([7, 10, 14], 1.5)]:
                piano_chord(hs(F_FS, ch), amp=0.18, dur=d, pedal_tail=2.8, roll_beats=0.08, accent=0.90, una_corda=True)
            # Bar 11 (3 beats): Crisp staccato chords (subito forte!)
            for ch in [[9, 12, 15], [10, 14, 18], [8, 11, 14]]:
                piano_chord(hs(F_FS, ch), amp=0.26, dur=0.58, pedal_tail=0.0, accent=1.28)
                sleep(0.4)
            # Bar 12 (3 beats): Whispered harmonic bell
            piano_chord(hs(F_FS, [8, 10, 12, 15, 20]), amp=0.15, dur=3.0, pedal_tail=3.5, roll_beats=0.15, accent=0.86, una_corda=True)

            # === SECTION II (Beats 36-72): Shifting Base Frequencies ===
            # Bars 13-16 (12 beats): SHIFT 1 -> Shadowy F_DS (38.54 Hz)
            for ch, d, a in [
                ([8, 12, 19], 1.5, 0.27),
                ([9, 13, 18], 1.5, 0.28),
                ([10, 14, 20], 1.5, 0.29),
                ([11, 16, 22], 1.5, 0.31),
            ]:
                piano_chord(hs(F_DS, ch), amp=a, dur=d, pedal_tail=2.8, roll_beats=0.05, accent=1.22)
            # Bar 15 (3 beats): Unpedaled martellato repeated chords & burst
            for ch in [[10, 13, 19], [11, 14, 21], [12, 15, 22]]:
                piano_chord(hs(F_DS, ch), amp=0.31, dur=0.62, pedal_tail=0.0, accent=1.35)
                sleep(0.35)
            play_pedal_sweep(hs(F_DS, [24, 22, 20, 19, 18, 17, 16, 15, 14, 13, 12, 10]), 3.0, amp_start=0.30, amp_end=0.21, extra_tail=2.2)

            # Bars 17-20 (12 beats): SHIFT 2 -> Radiant F_BB (57.81 Hz) — Virtuosic burst!
            bb_burst = hs(
                F_BB,
                [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24, 22, 20, 18, 16, 15, 14, 12, 10, 8],
            )
            play_pedal_sweep(bb_burst, 6.0, amp_start=0.20, amp_end=0.32, extra_tail=4.0, accent_every=4, surge=1.40)
            piano_chord(hs(F_BB, [8, 10, 12, 16]), amp=0.29, dur=1.5, pedal_tail=3.0, roll_beats=0.05, accent=1.25)
            piano_chord(hs(F_BB, [7, 9, 11, 14]), amp=0.26, dur=1.5, pedal_tail=2.5, roll_beats=0.05, accent=1.15)
            # Bar 20 (3 beats): Playful staccato answers in high treble
            for p_n in [18, 16, 15, 14, 12, 10]:
                piano_note(h(F_BB, p_n), amp=0.20, dur=0.32, pedal_tail=0.0, accent=1.22)
                sleep(0.5)

            # Bars 21-24 (12 beats): SHIFT 3 -> F_GS (52.03 Hz) & F_CS (69.37 Hz) dominant trill
            play_pedal_sweep(hs(F_GS, [8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 16, 14]), 6.0, amp_start=0.19, amp_end=0.28, extra_tail=2.5, surge=1.35)
            piano_chord(hs(F_CS, [6, 8, 10, 12]), amp=0.29, dur=1.5, pedal_tail=4.5, roll_beats=0.05, accent=1.24)
            piano_chord(hs(F_CS, [7, 9, 11, 14]), amp=0.31, dur=1.5, pedal_tail=4.0, roll_beats=0.05, accent=1.28)
            # 3-beat sparkling trill on partials 12 <-> 13 of F_CS
            trill_cs = [h(F_CS, 12 if i % 2 == 0 else 13) for i in range(18)]
            play_pedal_sweep(trill_cs, 3.0, amp_start=0.22, amp_end=0.31, extra_tail=2.5, accent_every=6, surge=1.50)

            # === SECTION III (Beats 72-108): Dual Simultaneous Base Frequencies ===
            # Bars 25-28 (12 beats): DUAL SERIES I (F_FS + F_CS) — Sensitive then soaring 3/4 cantabile
            for ch, d, a, uc, acc in [
                ([h(F_FS, 8), h(F_CS, 6), h(F_FS, 12)], 2.0, 0.21, True, 0.94),
                ([h(F_CS, 7), h(F_FS, 11)], 1.0, 0.20, True, 0.92),
                ([h(F_FS, 10), h(F_CS, 8), h(F_FS, 14)], 2.0, 0.26, False, 1.18),
                ([h(F_CS, 9), h(F_FS, 13)], 1.0, 0.25, False, 1.14),
                ([h(F_FS, 12), h(F_CS, 9), h(F_FS, 16)], 2.0, 0.29, False, 1.26),
                ([h(F_CS, 10), h(F_FS, 15)], 1.0, 0.26, False, 1.16),
            ]:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.2, roll_beats=0.06, accent=acc, una_corda=uc)
            play_pedal_sweep(
                [h(F_CS, 12), h(F_FS, 16), h(F_CS, 11), h(F_FS, 15), h(F_CS, 10), h(F_FS, 14), h(F_CS, 9), h(F_FS, 12), h(F_CS, 8)],
                3.0,
                amp_start=0.26,
                amp_end=0.18,
                extra_tail=2.5,
            )

            # Bars 29-32 (12 beats): DUAL SERIES II (F_FS + F_BB — 4:5 Luminous Poly-Series)
            for ch, d, a in [
                ([h(F_FS, 9), h(F_BB, 8), h(F_FS, 14), h(F_BB, 12)], 2.0, 0.27),
                ([h(F_FS, 10), h(F_BB, 9)], 1.0, 0.25),
                ([h(F_FS, 11), h(F_BB, 10), h(F_FS, 16), h(F_BB, 14)], 2.0, 0.29),
                ([h(F_FS, 12), h(F_BB, 11)], 1.0, 0.27),
            ]:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.2, roll_beats=0.06, accent=1.20)
            dual_sparkle = [
                h(F_FS, 10), h(F_BB, 8), h(F_FS, 12), h(F_BB, 10),
                h(F_FS, 14), h(F_BB, 12), h(F_FS, 16), h(F_BB, 14),
                h(F_FS, 18), h(F_BB, 15), h(F_FS, 20), h(F_BB, 16),
                h(F_FS, 22), h(F_BB, 18), h(F_FS, 20), h(F_BB, 15),
                h(F_FS, 16), h(F_BB, 12),
            ]
            play_pedal_sweep(dual_sparkle, 6.0, amp_start=0.20, amp_end=0.30, extra_tail=3.0, accent_every=6, surge=1.35)

            # Bars 33-36 (12 beats): DUAL SERIES III (F_DS + F_CS — Passionate surge to climax)
            for ch, d, a in [
                ([h(F_DS, 10), h(F_CS, 6), h(F_DS, 15), h(F_CS, 9)], 2.0, 0.28),
                ([h(F_DS, 12), h(F_CS, 7)], 1.0, 0.27),
                ([h(F_DS, 14), h(F_CS, 8), h(F_DS, 19), h(F_CS, 11)], 2.0, 0.31),
                ([h(F_DS, 16), h(F_CS, 9)], 1.0, 0.29),
            ]:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.0, roll_beats=0.05, accent=1.26)
            surge_notes = sorted(
                [h(F_DS, n) for n in [10, 12, 14, 16, 18, 20, 22, 24, 26]]
                + [h(F_CS, n) for n in [6, 7, 8, 9, 10, 11, 12, 13, 14]]
            )
            play_pedal_sweep(surge_notes, 6.0, amp_start=0.22, amp_end=0.33, extra_tail=2.8, accent_every=6, surge=1.50)

            # === SECTION IV (Beats 108-144): 3 & 4 Simultaneous Base Frequencies + Finale ===
            # Bars 37-39 (9 beats): TRIPLE SERIES (F_FS + F_GS + F_CS)
            for ch, d in [
                ([h(F_FS, 10), h(F_GS, 9), h(F_CS, 7), h(F_FS, 15)], 1.5),
                ([h(F_FS, 12), h(F_GS, 10), h(F_CS, 8), h(F_FS, 18)], 1.5),
            ]:
                piano_chord(ch, amp=0.31, dur=d, pedal_tail=3.0, roll_beats=0.05, accent=1.32)
            tri_cascade = sorted(
                [h(F_FS, n) for n in [10, 12, 14, 16, 18, 20, 22, 24]]
                + [h(F_GS, n) for n in [9, 11, 13, 15, 17, 19]]
                + [h(F_CS, n) for n in [7, 8, 9, 10, 11, 12, 14]],
                reverse=True,
            )
            play_pedal_sweep(tri_cascade, 6.0, amp_start=0.32, amp_end=0.23, extra_tail=2.5, accent_every=5)

            # Bar 40 (3 beats): Crisp unpedaled scherzando chords!
            for ch in [
                [h(F_FS, 10), h(F_GS, 9), h(F_CS, 7)],
                [h(F_FS, 12), h(F_GS, 11), h(F_CS, 8)],
                [h(F_FS, 14), h(F_GS, 12), h(F_CS, 10)],
            ]:
                piano_chord(ch, amp=0.31, dur=0.58, pedal_tail=0.0, accent=1.36)
                sleep(0.4)

            # Bars 41-44 (12 beats): QUADRUPLE SERIES (F_FS + F_BB + F_CS + F_E — 4:5:6:7!)
            for ch, d, a in [
                ([h(F_FS, 12), h(F_BB, 10), h(F_CS, 8), h(F_E, 7), h(F_FS, 16)], 2.0, 0.32),
                ([h(F_FS, 14), h(F_BB, 11), h(F_CS, 9), h(F_E, 8)], 1.0, 0.30),
                ([h(F_FS, 16), h(F_BB, 12), h(F_CS, 10), h(F_E, 9), h(F_FS, 20)], 2.0, 0.33),
                ([h(F_FS, 15), h(F_BB, 12), h(F_CS, 10), h(F_E, 8)], 1.0, 0.30),
            ]:
                piano_chord(ch, amp=a, dur=d, pedal_tail=3.2, roll_beats=0.05, accent=1.35)
            quad_burst = sorted(
                [h(F_FS, n) for n in [10, 12, 14, 16, 18, 20, 22, 24]]
                + [h(F_BB, n) for n in [8, 10, 12, 14, 16, 18]]
                + [h(F_CS, n) for n in [7, 9, 11, 13, 15]]
                + [h(F_E, n) for n in [6, 8, 10, 12]]
            )
            play_pedal_sweep(quad_burst, 6.0, amp_start=0.22, amp_end=0.33, extra_tail=3.0, accent_every=5, surge=1.45)

            # Bars 45-48 (12 beats): Final capricious rocket on single fundamental F_FS & staccato wink!
            rocket_fs = hs(
                F_FS,
                [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 24, 26, 28, 30, 32],
            )
            play_pedal_sweep(rocket_fs, 9.0, amp_start=0.24, amp_end=0.13, extra_tail=3.0, accent_every=6, una_corda=True)
            # Bar 48 (3 beats): Two crisp staccato winks!
            sleep(1.0)
            piano_chord(hs(F_FS, [10, 12, 15]), amp=0.21, dur=0.4, pedal_tail=0.0, accent=1.24)
            sleep(0.6)
            piano_chord(hs(F_FS, [8, 10, 12, 16, 24]), amp=0.31, dur=0.5, pedal_tail=0.0, accent=1.42)
            sleep(0.5)

        # --------------------------------------------------------------------
        # MAIN TIMELINE SECTION MARKERS (48 bars of 3/4 = 144 beats)
        # --------------------------------------------------------------------
        with section("I_scherzando_single_fundamental", bars=12):
            sleep(bars(12))

        with section("II_capriccioso_shifting_fundamentals", bars=12):
            sleep(bars(12))

        with section("III_luminoso_dual_fundamentals", bars=12):
            sleep(bars(12))

        with section("IV_virtuoso_multi_fundamentals_finale", bars=12):
            sleep(bars(12))
