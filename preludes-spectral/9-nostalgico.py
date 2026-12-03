"""
Harmonic Preludes, Op. 1 — No. 9 in Eb (38.89 Hz)
"Andante cantabile, nostalgico — Più mosso, estatico — Maestoso trionfale"
==========================================================================
A poetic, deeply nostalgic, and ultimately transcendent Romantic solo piano
prelude inspired by Chopin's "Raindrop" Prelude Op. 28 No. 15 and
Rachmaninoff's Preludes Op. 23 No. 4 in D major & Op. 23 No. 6 in Eb major.

Every pitch is generated strictly from pure natural harmonic series (n * f0):
  - Section I   (Bars 1-8):   Single Base Frequency F_EB = 38.8909 Hz (Eb1).
                              Hypnotic "Raindrop" inner-partial pedal pulse on
                              partials 6 (233.3 Hz) & 8 (311.1 Hz), warm cello-register
                              cantabile melody in the left hand (partials 3..10), and
                              luminous upper-partial fioritura in the right hand.
  - Section II  (Bars 9-16):  Quick Dramatic & Impulsive Shifts of Single Base Frequency:
                              Shadowy plunge to F_C = 32.4091 Hz (5/6 * F_EB) with a sudden
                              virtuosic burst; warm blossoming into F_AB = 51.8545 Hz
                              (4/3 * F_EB) with unpedaled staccato sparkles; urgent stretto
                              on F_BB = 58.3364 Hz (3/2 * F_EB); and a shimmering fioritura
                              return to F_EB.
  - Section III (Bars 17-24): Dual Simultaneous Base Frequencies (2 at once):
                              Poly-spectral romance pairing F_EB + F_AB (ratio 3:4), then
                              F_EB + F_G (ratio 4:5, 48.61 Hz) and F_EB + F_BB (ratio 2:3)
                              in surging Rachmaninoff waves.
  - Section IV  (Bars 25-32): Maestoso Trionfale (3 & 4 Simultaneous Series) & Benediction:
                              3 simultaneous fundamentals (F_EB + F_G + F_BB, ratio 4:5:6),
                              expanding to 4 simultaneous fundamentals (F_EB + F_F + F_G + F_BB,
                              ratio 8:9:10:12) with a celestial 24-note cascade, before
                              dissolving into a serene final "Raindrop" benediction on F_EB.
"""

import math
import os
import sys

from monochord import *
from monochord.dsl.api import get_current_clock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import spectral_piano as sp

sp.set_pedal_spans([])


def clamp(val, low, high):
    return max(low, min(high, val))


_PEDAL_SPANS = [
    (0.0, 4.0, False),      # Bar 1: F_EB Raindrop cantabile (arch 1a)
    (4.0, 8.0, False),      # Bar 2: F_EB Raindrop cantabile (arch 1b)
    (8.0, 12.0, False),     # Bar 3: F_EB Raindrop cantabile (arch 2a)
    (12.0, 16.0, False),    # Bar 4: F_EB Raindrop cantabile (arch 2b)
    (16.0, 20.0, False),    # Bar 5: F_EB arpeggio wave 1
    (20.0, 24.0, False),    # Bar 6: F_EB arpeggio wave 2
    (24.0, 28.0, False),    # Bar 7: F_EB arpeggio wave 3 + 16-note fioritura
    (28.0, 32.0, False),    # Bar 8: F_EB cadence -> clears at F_C shift (32)
    (32.0, 36.0, False),    # Bar 9: F_C ominous Raindrop
    (36.0, 40.0, False),    # Bar 10: F_C lightning burst -> clears at F_AB shift (40)
    (40.0, 44.0, True),     # Bar 11: F_AB lyrical chords -> clears strictly before Bar 12 staccato (44..48)
    (44.0, 48.0, True),     # Bar 12: F_AB unpedaled staccato sparkles
    (48.0, 52.0, False),    # Bar 13: F_BB urgent stretto
    (52.0, 56.0, False),    # Bar 14: F_BB passionate cascade -> clears at F_EB shift (56)
    (56.0, 60.0, False),    # Bar 15: F_EB fioritura garland (part 1)
    (60.0, 64.0, False),    # Bar 16: F_EB fioritura garland (part 2) -> clears at [F_EB, F_AB] (64)
    (64.0, 68.0, False),    # Bar 17: [F_EB, F_AB] nocturnal duet (F_EB bass)
    (68.0, 72.0, False),    # Bar 18: [F_EB, F_AB] nocturnal duet (F_AB bass)
    (72.0, 76.0, False),    # Bar 19: [F_EB, F_AB] nocturnal duet (F_EB bass)
    (76.0, 80.0, False),    # Bar 20: [F_EB, F_AB] nocturnal duet (F_AB bass) -> clears at [F_EB, F_G] (80)
    (80.0, 84.0, False),    # Bar 21: [F_EB, F_G] major-third wave 1
    (84.0, 88.0, False),    # Bar 22: [F_EB, F_G] major-third wave 2 -> clears at [F_EB, F_BB] (88)
    (88.0, 92.0, False),    # Bar 23: [F_EB, F_BB] dominant climb 1
    (92.0, 96.0, False),    # Bar 24: [F_EB, F_BB] dominant climb 2 -> clears at 3-series (96)
    (96.0, 100.0, False),   # Bar 25: [F_EB, F_G, F_BB] 3-series apotheosis 1
    (100.0, 104.0, False),  # Bar 26: [F_EB, F_G, F_BB] 3-series apotheosis 2 -> clears at 4-series (104)
    (104.0, 108.0, False),  # Bar 27: [F_EB, F_F, F_G, F_BB] 4-series cathedral bells
    (108.0, 112.0, True),   # Bar 28: 4-series cascade -> clears strictly before hushed Coda (112)
    (112.0, 116.0, False),  # Bar 29: Coda Raindrop pulse (phrase 1)
    (116.0, 120.0, False),  # Bar 30: Coda Raindrop pulse (phrase 2)
    (120.0, 128.0, False),  # Bars 31-32: Final Eb natural overtone chord
]


def _compute_pedal_hold(b0, dur, pedal, freq, in_sweep=False):
    if not pedal or (isinstance(pedal, (int, float)) and not isinstance(pedal, bool) and pedal <= 0.0):
        return 0.0
    if isinstance(pedal, bool):
        req = 8.0 if (in_sweep or b0 >= 120.0) else max(dur * 1.85, 3.8 if freq < 110.0 else 2.6)
    else:
        req = float(pedal)
    for s_start, s_end, strict_clear in _PEDAL_SPANS:
        if s_start - 1e-6 <= b0 < s_end - 1e-6:
            catch = 0.0 if strict_clear else 0.18
            rem_span = max(0.05, (s_end - b0) + catch)
            if in_sweep or b0 >= 120.0:
                return min(req, rem_span)
            bar_end = min(s_end, (math.floor(b0 / 4.0 + 1e-9) + 1.0) * 4.0)
            bar_catch = 0.0 if (bar_end >= s_end - 1e-6 and strict_clear) else 0.14
            rem_bar = max(0.05, (bar_end - b0) + bar_catch)
            if freq < 110.0:
                return min(req, rem_span if dur >= 1.8 else rem_bar)
            if freq < 220.0:
                return min(req, max(dur * 1.75, min(dur + 1.35, rem_bar)), rem_span)
            if dur < 0.35:
                return min(req, max(dur * 3.6, 1.10), rem_bar, rem_span)
            if dur < 0.95:
                return min(req, max(dur * 2.6, 1.75), rem_bar, rem_span)
            if dur <= 1.65:
                return min(req, max(dur * 2.1, 2.85), rem_bar, rem_span)
            return min(req, max(dur * 1.65, rem_bar), rem_span)
    return min(req, max(dur * 1.8, 2.4))

# ============================================================================
# HARMONIC SERIES ENGINE & FUNDAMENTALS
# ============================================================================
# Primary Base Frequency: Eb1 (38.8909 Hz)
F_EB = 38.8909

# Related base frequencies in pure integer ratios to F_EB
F_C  = F_EB * (5.0 / 6.0)   # 32.4091 Hz (~C1, shadowy relative-minor fundamental)
F_F  = F_EB * (9.0 / 8.0)   # 43.7523 Hz (~F1, major-second supertonic fundamental)
F_G  = F_EB * (5.0 / 4.0)   # 48.6136 Hz (~G1, pure major-third mediant fundamental)
F_AB = F_EB * (4.0 / 3.0)   # 51.8545 Hz (~Ab1, warm subdominant fundamental)
F_BB = F_EB * (3.0 / 2.0)   # 58.3364 Hz (~Bb1, radiant dominant fundamental)


def h(base_freq, partial):
    """Return exact frequency (Hz) of the n-th harmonic partial (n * base_freq)."""
    return float(base_freq) * float(partial)


def h_chord(base_freq, partials):
    """Return list of frequencies (Hz) for multiple partials of a single base_freq."""
    return [h(base_freq, p) for p in partials]


def detune_hz(freq, cents):
    """Apply subtle unison string detuning in cents directly in Hz."""
    return float(freq) * (2.0 ** (float(cents) / 1200.0))


# ============================================================================
# EXPRESSIVE CONCERT GRAND PIANO + SUSTAIN PEDAL ENGINE (NATIVE PIANO SYNTH)
# ============================================================================
def piano_note(
    freq_or_list,
    amp=0.14,
    dur=1.0,
    pedal=True,
    pan=0.0,
    vel_bright=1.0,
    spread=0.0,
    accent=1.0,
    in_sweep=False,
):
    """
    Play a Julius Blüthner Concert Grand piano note or chord at exact harmonic frequency(s)
    via the shared `spectral_piano` engine.
    """
    raw_freqs = freq_or_list if isinstance(freq_or_list, (list, tuple)) else [freq_or_list]
    freqs = sorted(float(x) for x in raw_freqs)
    n_notes = max(1, len(freqs))
    base_per_note_amp = amp / (n_notes ** 0.70)

    for idx, f in enumerate(freqs):
        if f < 20.0 or f > 10500.0:
            continue

        # Rachmaninoff outer-voice bell projection (soprano and deep bass ring above inner voices)
        if n_notes > 1 and idx == n_notes - 1:
            voice_w = 1.34
            note_acc = accent * 1.08
        elif n_notes > 2 and idx == 0:
            voice_w = 1.18
            note_acc = accent * 1.04
        elif n_notes > 1:
            voice_w = 0.78
            note_acc = max(0.82, accent * 0.94)
        else:
            voice_w = 1.0
            note_acc = accent

        is_sensitive = (vel_bright <= 0.94 and note_acc <= 1.0 and not in_sweep)
        una_corda = (vel_bright <= 0.80)

        clock = get_current_clock()
        b0 = clock.logical_beats if clock is not None else 0.0
        eff_pedal = _compute_pedal_hold(b0, dur, pedal, f, in_sweep=in_sweep)

        sp.piano_note(
            f,
            amp=base_per_note_amp * voice_w,
            dur=dur,
            pedal=eff_pedal,
            accent=note_acc,
            una=una_corda,
            cantabile=is_sensitive,
            rich=True,
            in_sweep=in_sweep,
        )

        if spread > 0.0 and idx < n_notes - 1:
            sleep(spread)


def harmonic_sweep(
    freqs,
    total_beats,
    amp_start=0.13,
    amp_end=0.18,
    pedal=True,
    extra_tail=1.8,
    pan_start=-0.24,
    pan_end=0.36,
    vel_bright=1.18,
    accent_every=4,
    rubato=0.22,
    surge=1.25,
):
    """Play a rubato-shaped arpeggio wave or fioritura cascade summing strictly to `total_beats`,
    marking all notes with `in_sweep=True` so harmonic partials accumulate across the pedal span."""
    n = len(freqs)
    if n == 0:
        sleep(total_beats)
        return

    raw_weights = []
    for i in range(n):
        prog = i / float(max(1, n - 1))
        if n >= 4 and rubato > 0.0:
            w = 1.0 - rubato * 0.30 * math.sin(math.pi * prog)
            if i == 0:
                w += rubato * 0.34
            elif i == n - 1:
                w += rubato * 0.28
        else:
            w = 1.0
        raw_weights.append(max(0.45, w))

    w_sum = sum(raw_weights)
    steps = [(w / w_sum) * total_beats for w in raw_weights]
    steps[-1] = max(0.001, total_beats - sum(steps[:-1]))

    elapsed = 0.0
    for i, f in enumerate(freqs):
        prog = i / float(max(1, n - 1))
        shaped_prog = prog ** surge if amp_end >= amp_start else 1.0 - ((1.0 - prog) ** surge)
        cur_amp = amp_start + (amp_end - amp_start) * shaped_prog
        cur_pan = pan_start + (pan_end - pan_start) * prog

        if i == 0:
            acc = 1.20
        elif i == n - 1:
            acc = 1.28 if amp_end >= amp_start else 1.10
        elif accent_every and i % accent_every == 0:
            acc = 1.20
        else:
            acc = 0.94

        step_i = steps[i]
        rem_in_sweep = max(0.05, total_beats - elapsed)
        ped_hold = (rem_in_sweep + max(float(extra_tail), 2.0)) if pedal else 0.0
        piano_note(
            f,
            amp=cur_amp,
            dur=step_i,
            pedal=ped_hold,
            pan=cur_pan,
            vel_bright=vel_bright,
            accent=acc,
            in_sweep=True,
        )
        sleep(step_i)
        elapsed += step_i


def pedal_resonance_swell(base_freqs, partials=None, amp=0.048, dur=4.0, pan=0.0, attack_beats=0.55):
    """Sympathetic open-string resonance when the damper pedal is held down; advances `dur` beats."""
    sp.resonance(base_freqs, dur, amp=amp, attack=attack_beats, partials=partials)


# ============================================================================
# MAIN COMPOSITION: PRELUDE NO. 4 IN Eb (38.89 Hz)
# ============================================================================
with run_track("render/9-nostalgico.wav", play_after=False, midi="render/9-nostalgico.mid", gain_db=9.6):
    use_bpm(92)
    use_time_signature(4)

    # Rachmaninoff-style breathing, impulsive, deeply sensitive rubato tempo map across 128 beats (32 bars of 4/4):
    use_tempo_map(
        [
            # Section I: Andante cantabile, nostalgico — Single Base Frequency F_EB (Beats 0-32)
            (0, 68),     # Poised, intimate Raindrop pulse opening
            (4, 84),     # Warm cello cantabile blossoming
            (8, 64),     # Sensitive, lingering rubato sigh at phrase end
            (12, 90),    # Second cello arch swelling toward partial 8
            (16, 70),    # Gentle breath before the Rachmaninoff Op. 23 No. 6 arpeggio waves
            (22, 108),   # Passionate lyrical surge in the flowing waves
            (26, 128),   # Sparkling 16-note upper-partial fioritura acceleration!
            (30, 68),    # Broadening into the tender cadence
            (32, 60),    # Hushed, suspended breath before Section II
            # Section II: Quick Dramatic & Impulsive Shifts (Beats 32-64)
            (34, 78),    # Shadowy, ominous Raindrop pulse on F_C (32.41 Hz)
            (36, 152),   # Subito Presto! Impulsive 16-note virtuosic lightning burst on F_C!
            (40, 72),    # Subito meno mosso: warm, lyrical blossoming into F_AB (51.85 Hz)
            (44, 122),   # Capricious, unpedaled staccato crystalline sparkles on F_AB
            (48, 136),   # Urgent dominant stretto on F_BB (58.34 Hz)
            (52, 158),   # Passionate 16-note cascade on F_BB!
            (56, 142),   # Shimmering 32-note Chopin/Rachmaninoff fioritura garland on F_EB
            (62, 74),    # Expressive broadening at the end of the garland
            (64, 66),    # Deep rubato breath into Section III
            # Section III: Dual Simultaneous Base Frequencies — Poly-Romance (Beats 64-96)
            (68, 86),    # Soaring poly-harmonic duet (F_EB + F_AB, 3:4)
            (72, 68),    # Tender, sensitive rubato inflection
            (76, 102),   # Second soaring arch reaching partial 20
            (80, 128),   # Ecstatic major-third fundamental dialogue (F_EB + F_G, 4:5)
            (88, 112),   # Passionate Rachmaninoff chordal climb (F_EB + F_BB, 2:3)
            (94, 138),   # Surge toward the summit!
            (96, 72),    # Allargando maestoso into the climax
            # Section IV: Maestoso Trionfale (3 & 4 Series) & Benediction (Beats 96-128)
            (100, 86),   # Glorious Maestoso trionfale 3-series bell apotheosis (4:5:6)
            (104, 74),   # Colossal 4-series cathedral bells (8:9:10:12)
            (108, 144),  # Celestial 16-note cascade across all 4 simultaneous series!
            (112, 54),   # Subito tranquillo, come una preghiera: whispered Raindrop pulse returns
            (120, 46),   # Farewell cello-register benediction
            (128, 36),   # Dying away into luminous silence
        ],
        curve="cosine",
    )

    with sp.tone(), sp.hall(send=0.24, room=0.82, damp=0.38, trim=0.64):

        # ====================================================================
        # LEFT HAND THREAD: Cello Cantabile, Raindrop Bass & Poly-Series Waves
        # ====================================================================
        @in_thread(name="piano_lh")
        def left_hand():
            # ----------------------------------------------------------------
            # SECTION I (Bars 1-8 = 32 beats): SINGLE BASE FREQUENCY (F_EB)
            # Andante cantabile, nostalgico — Cello-register melody + warm bass
            # ----------------------------------------------------------------

            # Bars 1-4 (16 beats): Warm low Eb1 foundation + singing cello line on partials 3..8
            lh_cantabile_1 = [
                # Bar 1 (4 beats)
                ([h(F_EB, 1), h(F_EB, 2)], 1.0, 0.16, 0.96, 1.06),
                (h(F_EB, 3), 1.0, 0.12, 0.90, 0.95),
                (h(F_EB, 4), 1.0, 0.13, 0.95, 1.02),
                (h(F_EB, 5), 1.0, 0.16, 1.08, 1.14),
                # Bar 2 (4 beats)
                ([h(F_EB, 2), h(F_EB, 6)], 1.5, 0.16, 1.10, 1.16),
                (h(F_EB, 5), 0.5, 0.12, 0.92, 0.94),
                (h(F_EB, 4), 1.0, 0.13, 0.94, 0.98),
                (h(F_EB, 3), 1.0, 0.11, 0.88, 0.90),
                # Bar 3 (4 beats)
                ([h(F_EB, 1), h(F_EB, 2)], 1.0, 0.17, 1.04, 1.10),
                (h(F_EB, 4), 1.0, 0.14, 0.98, 1.04),
                (h(F_EB, 6), 1.0, 0.16, 1.12, 1.18),
                (h(F_EB, 7), 1.0, 0.17, 1.16, 1.22),
                # Bar 4 (4 beats)
                ([h(F_EB, 2), h(F_EB, 8)], 2.0, 0.18, 1.18, 1.24),
                (h(F_EB, 6), 1.0, 0.13, 0.96, 0.98),
                (h(F_EB, 5), 1.0, 0.12, 0.90, 0.92),
            ]
            for freqs, d, a, vb, acc in lh_cantabile_1:
                if isinstance(freqs, list) and freqs[-1] > 110.0:
                    # Bass partial sustains across the bar while cello peak sings with warm half-pedal overlap
                    piano_note(freqs[0], amp=a * 0.62, dur=3.8, pedal=4.0, pan=-0.38, vel_bright=vb * 0.92, accent=acc * 0.96)
                    piano_note(freqs[1], amp=a * 0.84, dur=d, pedal=d + max(0.85, d * 0.65), pan=-0.24, vel_bright=vb, accent=acc)
                elif isinstance(freqs, list):
                    # Deep Eb1+Eb2 bass octave sustains across the 4-beat bar
                    piano_note(freqs, amp=a, dur=3.8, pedal=4.0, pan=-0.38, vel_bright=vb, accent=acc)
                else:
                    # Stepwise cello cantabile: warm half-pedal legato within the bar
                    piano_note(freqs, amp=a, dur=d, pedal=d + max(0.85, d * 0.65), pan=-0.26, vel_bright=vb, accent=acc)
                sleep(d)

            # Bars 5-8 (16 beats): Flowing Rachmaninoff Op. 23 No. 6 arpeggio waves in F_EB
            lh_waves_eb = [
                [1, 2, 3, 4, 5, 6, 8, 6],
                [2, 3, 4, 5, 6, 7, 9, 6],
                [1, 2, 4, 5, 6, 8, 10, 8],
                [2, 3, 4, 6, 5, 4, 3, 2],
            ]
            for w_idx, bar_w in enumerate(lh_waves_eb):
                scale_w = 1.06 if w_idx in (1, 2) else 0.94
                piano_note(
                    [h(F_EB, 1), h(F_EB, bar_w[0])],
                    amp=0.18 * scale_w,
                    dur=3.8,
                    pedal=4.0,
                    pan=-0.42,
                    vel_bright=1.14,
                    accent=1.18,
                )
                sleep(0.5)
                harmonic_sweep(
                    [h(F_EB, p) for p in bar_w[1:]],
                    total_beats=3.5,
                    amp_start=0.11 * scale_w,
                    amp_end=0.135 * scale_w,
                    pedal=True,
                    extra_tail=2.2,
                    pan_start=-0.30,
                    pan_end=-0.16,
                    vel_bright=0.98,
                    accent_every=5,
                    rubato=0.16,
                )

            # ----------------------------------------------------------------
            # SECTION II (Bars 9-16 = 32 beats): QUICK DRAMATIC SHIFTS
            # Bars 9-10: F_C (32.41 Hz) | Bars 11-12: F_AB (51.85 Hz)
            # Bars 13-14: F_BB (58.34 Hz) | Bars 15-16: F_EB (38.89 Hz)
            # ----------------------------------------------------------------
            # Bars 9-10 (8 beats): Sudden dark shift to F_C (32.41 Hz, C1)
            for _ in range(2):
                piano_note([h(F_C, 1), h(F_C, 2), h(F_C, 4)], amp=0.21, dur=3.6, pedal=4.0, pan=-0.48, vel_bright=1.35, accent=1.28)
                sleep(1.5)
                piano_note(h_chord(F_C, [3, 6, 7, 9]), amp=0.17, dur=0.42, pedal=False, pan=-0.32, vel_bright=1.32, accent=1.20)
                sleep(0.5)
                harmonic_sweep(
                    [h(F_C, p) for p in [4, 6, 7, 8]],
                    total_beats=2.0,
                    amp_start=0.12,
                    amp_end=0.145,
                    pedal=True,
                    extra_tail=1.8,
                    pan_start=-0.30,
                    pan_end=-0.18,
                    vel_bright=1.15,
                    rubato=0.15,
                )

            # Bars 11-12 (8 beats): Warm blossoming shift to F_AB (51.85 Hz, Ab1)
            for bar_ab in range(2):
                is_pedaled_bar = bar_ab == 0
                piano_note(
                    [h(F_AB, 1), h(F_AB, 2)],
                    amp=0.17 if is_pedaled_bar else 0.18,
                    dur=3.6 if is_pedaled_bar else 0.42,
                    pedal=4.0 if is_pedaled_bar else False,
                    pan=-0.44,
                    vel_bright=1.05 if is_pedaled_bar else 1.24,
                    accent=1.12,
                )
                sleep(0.5)
                if is_pedaled_bar:
                    harmonic_sweep(
                        [h(F_AB, p) for p in [3, 4, 5, 6, 8, 6, 4]],
                        total_beats=3.5,
                        amp_start=0.105,
                        amp_end=0.125,
                        pedal=True,
                        extra_tail=1.6,
                        pan_start=-0.28,
                        pan_end=-0.16,
                        vel_bright=0.96,
                        rubato=0.18,
                    )
                else:
                    for p in [3, 4, 5, 6, 8, 6, 4]:
                        piano_note(
                            h(F_AB, p),
                            amp=0.13,
                            dur=0.32,
                            pedal=False,
                            pan=-0.24,
                            vel_bright=1.32,
                            accent=1.18,
                        )
                        sleep(0.5)

            # Bars 13-14 (8 beats): Urgent dominant shift to F_BB (58.34 Hz, Bb1) — Stretto!
            for _ in range(2):
                piano_note([h(F_BB, 1), h(F_BB, 2), h(F_BB, 3)], amp=0.21, dur=3.5, pedal=4.0, pan=-0.46, vel_bright=1.38, accent=1.28)
                sleep(1.0)
                harmonic_sweep(
                    [h(F_BB, p) for p in [4, 5, 6, 7, 8, 9]],
                    total_beats=3.0,
                    amp_start=0.13,
                    amp_end=0.155,
                    pedal=True,
                    extra_tail=2.0,
                    pan_start=-0.30,
                    pan_end=-0.16,
                    vel_bright=1.24,
                    rubato=0.18,
                )

            # Bars 15-16 (8 beats): Return to F_EB under the shimmering Chopin fioritura
            piano_note([h(F_EB, 1), h(F_EB, 2), h(F_EB, 4)], amp=0.19, dur=3.8, pedal=4.0, pan=-0.45, vel_bright=1.20, accent=1.16)
            sleep(4.0)
            piano_note(h_chord(F_EB, [2, 3, 4, 5, 6, 8]), amp=0.16, dur=3.8, pedal=4.0, pan=-0.32, vel_bright=1.05, spread=0.03, in_sweep=True)
            sleep(4.0 - 0.03 * 5)

            # ----------------------------------------------------------------
            # SECTION III (Bars 17-24 = 32 beats): TWO SIMULTANEOUS SERIES
            # Bars 17-20: F_EB + F_AB (ratio 3:4)
            # Bars 21-24: F_EB + F_G (ratio 4:5) -> F_EB + F_BB (ratio 2:3)
            # ----------------------------------------------------------------
            # Bars 17-20 (16 beats): Lush poly-harmonic waves combining F_EB and F_AB
            lh_eb_ab_pairs = [
                (F_EB, 1), (F_EB, 2), (F_AB, 2), (F_EB, 3), (F_AB, 3), (F_EB, 4), (F_AB, 4), (F_EB, 5),
                (F_AB, 1), (F_AB, 2), (F_EB, 3), (F_AB, 3), (F_EB, 4), (F_AB, 5), (F_EB, 6), (F_AB, 6),
                (F_EB, 1), (F_AB, 2), (F_EB, 3), (F_AB, 3), (F_EB, 5), (F_AB, 4), (F_EB, 6), (F_AB, 5),
                (F_AB, 1), (F_EB, 2), (F_AB, 3), (F_EB, 4), (F_AB, 4), (F_EB, 6), (F_AB, 6), (F_EB, 8),
            ]
            for idx, (bf, p) in enumerate(lh_eb_ab_pairs):
                is_bar_start = idx % 8 == 0
                piano_note(
                    [h(bf, 1), h(bf, p)] if is_bar_start else h(bf, p),
                    amp=0.18 if is_bar_start else 0.12,
                    dur=3.6 if is_bar_start else 1.8,
                    pedal=4.0 if is_bar_start else True,
                    pan=-0.38 if bf == F_EB else -0.20,
                    vel_bright=1.18 if is_bar_start else 0.98,
                    accent=1.20 if is_bar_start else 0.94,
                    in_sweep=not is_bar_start,
                )
                sleep(0.5)

            # Bars 21-22 (8 beats): F_EB + F_G (ratio 4:5) — Ecstatic major-third fundamental glow
            for _ in range(2):
                piano_note([h(F_EB, 1), h(F_G, 1), h(F_EB, 2), h(F_G, 2)], amp=0.20, dur=3.6, pedal=4.0, pan=-0.46, vel_bright=1.30, accent=1.24)
                sleep(1.0)
                harmonic_sweep(
                    [h(bf, p) for bf, p in [(F_EB, 3), (F_G, 3), (F_EB, 4), (F_G, 4), (F_EB, 5), (F_G, 5)]],
                    total_beats=3.0,
                    amp_start=0.125,
                    amp_end=0.145,
                    pedal=True,
                    extra_tail=2.0,
                    pan_start=-0.30,
                    pan_end=-0.18,
                    vel_bright=1.18,
                    rubato=0.16,
                )

            # Bars 23-24 (8 beats): F_EB + F_BB (ratio 2:3) — Surging dominant preparation for climax
            for bar_k in range(2):
                piano_note([h(F_EB, 1), h(F_BB, 1), h(F_EB, 2), h(F_BB, 2)], amp=0.21, dur=3.6, pedal=4.0, pan=-0.48, vel_bright=1.38, accent=1.30)
                sleep(1.0)
                harmonic_sweep(
                    [h(bf, p) for bf, p in [(F_EB, 3), (F_BB, 3), (F_EB, 4), (F_BB, 4), (F_EB, 6), (F_BB, 5)]],
                    total_beats=3.0,
                    amp_start=0.135 + 0.012 * bar_k,
                    amp_end=0.155 + 0.012 * bar_k,
                    pedal=True,
                    extra_tail=2.0,
                    pan_start=-0.30,
                    pan_end=-0.18,
                    vel_bright=1.25,
                    rubato=0.18,
                )

            # ----------------------------------------------------------------
            # SECTION IV (Bars 25-32 = 32 beats): 3 & 4 SIMULTANEOUS SERIES & BENEDICTION
            # ----------------------------------------------------------------
            # Bars 25-26 (8 beats): 3 Simultaneous Base Frequencies (F_EB + F_G + F_BB, 4:5:6)
            for _ in range(2):
                piano_note(
                    [h(F_EB, 1), h(F_G, 1), h(F_BB, 1), h(F_EB, 2), h(F_BB, 2)],
                    amp=0.22,
                    dur=3.8,
                    pedal=4.0,
                    pan=-0.50,
                    vel_bright=1.45,
                    accent=1.32,
                    spread=0.02,
                )
                sleep(1.0 - 0.02 * 4)
                harmonic_sweep(
                    [h(bf, p) for bf, p in [(F_EB, 3), (F_G, 3), (F_BB, 3), (F_EB, 4), (F_G, 4), (F_BB, 4)]],
                    total_beats=3.0,
                    amp_start=0.14,
                    amp_end=0.165,
                    pedal=True,
                    extra_tail=2.2,
                    pan_start=-0.32,
                    pan_end=-0.18,
                    vel_bright=1.30,
                    rubato=0.18,
                )

            # Bars 27-28 (8 beats): 4 Simultaneous Base Frequencies (F_EB + F_F + F_G + F_BB, 8:9:10:12)
            piano_note(
                [h(F_EB, 1), h(F_F, 1), h(F_G, 1), h(F_BB, 1), h(F_EB, 2)],
                amp=0.22,
                dur=3.8,
                pedal=4.0,
                pan=-0.50,
                vel_bright=1.48,
                accent=1.35,
                spread=0.02,
            )
            sleep(4.0 - 0.02 * 4)
            piano_note(
                [h(F_EB, 2), h(F_F, 2), h(F_G, 2), h(F_BB, 2), h(F_EB, 3), h(F_G, 3)],
                amp=0.21,
                dur=3.8,
                pedal=4.0,
                pan=-0.42,
                vel_bright=1.40,
                accent=1.26,
            )
            sleep(4.0)

            # Bars 29-32 (16 beats): CODA (Tranquillo, come una preghiera) — Pure F_EB
            # Bars 29-30 (8 beats): Gentle farewell cello-register dialogue on partials 1, 2, 3, 4, 5, 6
            for p, d, a in [([1, 2], 2.0, 0.14), (3, 1.0, 0.10), (4, 1.0, 0.10), (5, 2.0, 0.11), (6, 2.0, 0.10)]:
                freqs = h_chord(F_EB, p) if isinstance(p, list) else h(F_EB, p)
                is_bass = isinstance(p, list)
                piano_note(
                    freqs,
                    amp=a,
                    dur=3.8 if is_bass else d,
                    pedal=4.0 if is_bass else (d + max(1.0, d * 0.75)),
                    pan=-0.34,
                    vel_bright=0.80,
                    accent=0.88,
                )
                sleep(d)
            # Bars 31-32 (8 beats): Final deep Eb1 harmonic foundation chord
            piano_note(
                h_chord(F_EB, [1, 2, 3, 4, 5, 6]),
                amp=0.14,
                dur=7.8,
                pedal=8.0,
                pan=-0.38,
                vel_bright=0.82,
                accent=0.90,
                spread=0.05,
            )
            sleep(8.0 - 0.05 * 5)

        # ====================================================================
        # RIGHT HAND THREAD: Raindrop Inner Pulse, Lyrical Fioritura & Bell Climax
        # ====================================================================
        @in_thread(name="piano_rh")
        def right_hand():
            # ----------------------------------------------------------------
            # SECTION I (Bars 1-8 = 32 beats): SINGLE BASE FREQUENCY (F_EB)
            # Hypnotic "Raindrop" pulse on partial 6 & 8 + soaring upper partials
            # ----------------------------------------------------------------
            # Bars 1-4 (16 beats): Chopin "Raindrop" repeated eighth-note pulse on partial 6 (233.3 Hz)
            # crowned by singing upper-partial melody notes (partials 8, 9, 10, 11, 12, 14, 15, 16)
            raindrop_melody_bars_1_4 = [
                # (upper_partial_or_None, raindrop_partial, amp_mel, amp_rain)
                (10, 6, 0.15, 0.08), (None, 6, 0.0, 0.07), (9, 6, 0.13, 0.07), (None, 6, 0.0, 0.07),
                (8, 6, 0.14, 0.08),  (None, 6, 0.0, 0.07), (10, 6, 0.15, 0.07), (11, 6, 0.16, 0.07),
                (12, 6, 0.18, 0.08), (None, 6, 0.0, 0.07), (10, 6, 0.14, 0.07), (None, 6, 0.0, 0.07),
                (9, 6, 0.13, 0.07),  (None, 6, 0.0, 0.07), (8, 6, 0.12, 0.07),  (None, 6, 0.0, 0.06),
                (10, 6, 0.16, 0.08), (None, 6, 0.0, 0.07), (12, 6, 0.17, 0.07), (None, 6, 0.0, 0.07),
                (14, 8, 0.18, 0.08), (None, 8, 0.0, 0.07), (15, 8, 0.19, 0.08), (16, 8, 0.20, 0.08),
                (14, 8, 0.16, 0.08), (None, 8, 0.0, 0.07), (12, 6, 0.15, 0.07), (None, 6, 0.0, 0.07),
                (10, 6, 0.14, 0.07), (None, 6, 0.0, 0.07), (9, 6, 0.12, 0.06),  (8, 6, 0.11, 0.06),
            ]
            n_rd = len(raindrop_melody_bars_1_4)
            for idx, (mel_p, rain_p, a_mel, a_rain) in enumerate(raindrop_melody_bars_1_4):
                # Subtle inner "raindrop" repeated note with soft acoustic ring into the next drop
                piano_note(h(F_EB, rain_p), amp=a_rain, dur=0.48, pedal=0.92, pan=0.08, vel_bright=0.76, accent=0.88)
                # Singing upper melody note with warm half-pedal sustain over the Raindrop pulse
                if mel_p is not None:
                    steps_to_next = 1
                    while idx + steps_to_next < n_rd and raindrop_melody_bars_1_4[idx + steps_to_next][0] is None:
                        steps_to_next += 1
                    mel_dur = 0.5 * steps_to_next
                    piano_note(
                        h(F_EB, mel_p),
                        amp=a_mel,
                        dur=mel_dur,
                        pedal=mel_dur + (max(1.15, mel_dur * 0.75) if mel_dur >= 1.0 else 0.75),
                        pan=0.32,
                        vel_bright=1.12,
                        accent=1.16 if mel_p >= 12 else 1.04,
                    )
                sleep(0.5)

            # Bars 5-8 (16 beats): Lyrical expansion with luminous chords & delicate fioritura
            # Bars 5-6 (8 beats):
            for p_chord, d, acc in [
                ([8, 10, 12], 1.5, 1.14),
                ([9, 11, 14], 0.5, 1.04),
                ([10, 12, 15], 1.5, 1.22),
                ([10, 12, 16], 0.5, 1.16),
                ([12, 15, 18], 2.0, 1.28),
                ([10, 14, 16], 1.0, 1.14),
                ([9, 12, 15], 1.0, 1.06),
            ]:
                piano_note(h_chord(F_EB, p_chord), amp=0.18, dur=d * 1.15, pedal=d + max(1.10, d * 0.65), pan=0.28, vel_bright=1.18, accent=acc, spread=0.02)
                sleep(d - 0.02 * 2)

            # Bars 7-8 (8 beats): Sparkling 16-note upper-partial fioritura + gentle cadence
            fioritura_1 = [20, 19, 18, 16, 15, 14, 13, 12, 14, 15, 16, 18, 16, 15, 14, 12]
            harmonic_sweep(
                [h(F_EB, p) for p in fioritura_1],
                total_beats=4.0,
                amp_start=0.13,
                amp_end=0.15,
                pedal=True,
                extra_tail=2.0,
                pan_start=0.32,
                pan_end=0.42,
                vel_bright=1.14,
                accent_every=4,
                rubato=0.22,
            )
            for p_chord, d, acc in [([8, 10, 12, 15], 2.0, 1.02), ([6, 8, 10, 12], 2.0, 0.90)]:
                piano_note(h_chord(F_EB, p_chord), amp=0.15, dur=d * 1.15, pedal=d + 1.35, pan=0.25, vel_bright=0.92, accent=acc, spread=0.025)
                sleep(d - 0.025 * 3)

            # ----------------------------------------------------------------
            # SECTION II (Bars 9-16 = 32 beats): QUICK DRAMATIC SHIFTS
            # ----------------------------------------------------------------
            # Bars 9-10 (8 beats): Shadowy shift to F_C (32.41 Hz) — Ominous Raindrop + Virtuosic Burst!
            # Bar 9 (4 beats): Ominous repeated partial 6 & singing melody in F_C
            for p_mel in [11, 12, 13, 11, 14, 13, 11, 9]:
                piano_note(h(F_C, 6), amp=0.09, dur=0.48, pedal=0.90, pan=0.12, vel_bright=1.08, accent=0.96)
                piano_note(h(F_C, p_mel), amp=0.15, dur=0.55, pedal=1.25, pan=0.30, vel_bright=1.26, accent=1.18)
                sleep(0.5)
            # Bar 10 (4 beats): Sudden impulsive 16-note virtuosic lightning burst across F_C partials 8..24!
            burst_c = [8, 9, 11, 12, 13, 14, 16, 17, 19, 21, 22, 24, 21, 19, 16, 13]
            harmonic_sweep(
                [h(F_C, p) for p in burst_c],
                total_beats=4.0,
                amp_start=0.14,
                amp_end=0.185,
                pedal=True,
                extra_tail=2.2,
                pan_start=0.20,
                pan_end=0.46,
                vel_bright=1.42,
                accent_every=4,
                rubato=0.24,
                surge=1.35,
            )

            # Bars 11-12 (8 beats): Warm shift to F_AB (51.85 Hz) — Sensitive lyrical glow then crisp staccato!
            # Bar 11 (4 beats): Lush pedaled singing chords in F_AB (clears strictly at 44.0)
            for p_ch, d in [([6, 8, 10, 12], 1.5), ([7, 9, 11, 14], 0.5), ([8, 10, 12, 15], 2.0)]:
                piano_note(h_chord(F_AB, p_ch), amp=0.16, dur=d * 1.15, pedal=d + max(1.05, d * 0.65), pan=0.28, vel_bright=0.96, accent=0.96, spread=0.025)
                sleep(d - 0.025 * 3)
            # Bar 12 (4 beats): Playful unpedaled staccato crystalline sparkles in F_AB!
            for p in [16, 15, 14, 12, 15, 14, 12, 10]:
                piano_note([h(F_AB, p), h(F_AB, p // 2)], amp=0.16, dur=0.32, pedal=False, pan=0.35, vel_bright=1.35, accent=1.22)
                sleep(0.5)

            # Bars 13-14 (8 beats): Urgent dominant shift to F_BB (58.34 Hz) — Stretto & cascade
            piano_note(h_chord(F_BB, [6, 8, 10, 12, 14]), amp=0.21, dur=1.5, pedal=2.3, pan=0.32, vel_bright=1.40, accent=1.28)
            sleep(1.5)
            piano_note(h_chord(F_BB, [7, 9, 11, 15]), amp=0.20, dur=0.45, pedal=False, pan=0.34, vel_bright=1.42, accent=1.24)
            sleep(0.5)
            piano_note(h_chord(F_BB, [8, 10, 12, 16]), amp=0.22, dur=1.9, pedal=3.0, pan=0.36, vel_bright=1.45, accent=1.32)
            sleep(2.0)
            # Bar 14 (4 beats): 16-note passionate cascade in F_BB
            harmonic_sweep(
                [h(F_BB, p) for p in [18, 16, 15, 14, 13, 12, 11, 10, 9, 8, 10, 12, 14, 15, 16, 18]],
                total_beats=4.0,
                amp_start=0.15,
                amp_end=0.175,
                pedal=True,
                extra_tail=2.2,
                pan_start=0.40,
                pan_end=0.22,
                vel_bright=1.35,
                accent_every=4,
                rubato=0.22,
            )

            # Bars 15-16 (8 beats): Shimmering 32-note Chopin fioritura garland returning to F_EB
            garland_eb_1 = [24, 22, 20, 19, 18, 16, 15, 14, 16, 18, 19, 20, 22, 20, 19, 18]
            garland_eb_2 = [16, 15, 14, 12, 11, 10, 9, 8, 10, 12, 14, 15, 16, 18, 19, 20]
            harmonic_sweep(
                [h(F_EB, p) for p in garland_eb_1],
                total_beats=4.0,
                amp_start=0.125,
                amp_end=0.148,
                pedal=True,
                extra_tail=2.2,
                pan_start=0.44,
                pan_end=0.26,
                vel_bright=1.18,
                accent_every=4,
                rubato=0.22,
            )
            harmonic_sweep(
                [h(F_EB, p) for p in garland_eb_2],
                total_beats=4.0,
                amp_start=0.145,
                amp_end=0.125,
                pedal=True,
                extra_tail=2.2,
                pan_start=0.26,
                pan_end=0.12,
                vel_bright=1.16,
                accent_every=4,
                rubato=0.24,
            )

            # ----------------------------------------------------------------
            # SECTION III (Bars 17-24 = 32 beats): TWO SIMULTANEOUS SERIES
            # Bars 17-20: F_EB + F_AB (ratio 3:4)
            # Bars 21-22: F_EB + F_G (ratio 4:5) | Bars 23-24: F_EB + F_BB (ratio 2:3)
            # ----------------------------------------------------------------
            # Bars 17-20 (16 beats): Soaring poly-harmonic duet combining F_EB and F_AB
            eb_ab_duet = [
                ([h(F_EB, 10), h(F_AB, 8)], 1.5, 0.17, 1.12),
                ([h(F_EB, 9),  h(F_AB, 7)], 0.5, 0.14, 0.94),
                ([h(F_EB, 12), h(F_AB, 9)], 1.0, 0.18, 1.16),
                ([h(F_EB, 14), h(F_AB, 10)], 1.0, 0.19, 1.20),
                ([h(F_EB, 15), h(F_AB, 12)], 2.0, 0.21, 1.26),
                ([h(F_EB, 12), h(F_AB, 10)], 1.0, 0.16, 1.02),
                ([h(F_EB, 10), h(F_AB, 8)],  1.0, 0.14, 0.92),
                ([h(F_EB, 12), h(F_AB, 9)],  1.5, 0.18, 1.16),
                ([h(F_EB, 14), h(F_AB, 11)], 0.5, 0.17, 1.10),
                ([h(F_EB, 16), h(F_AB, 12)], 1.0, 0.20, 1.24),
                ([h(F_EB, 18), h(F_AB, 14)], 1.0, 0.21, 1.28),
                ([h(F_EB, 20), h(F_AB, 15)], 2.0, 0.22, 1.32),
                ([h(F_EB, 16), h(F_AB, 12)], 2.0, 0.18, 1.10),
            ]
            for freqs, d, a, acc in eb_ab_duet:
                piano_note(freqs, amp=a, dur=d * 1.12, pedal=d + max(1.05, d * 0.70), pan=0.30, vel_bright=1.22, accent=acc, spread=0.02)
                sleep(d - 0.02)

            # Bars 21-22 (8 beats): F_EB + F_G (ratio 4:5) — Ecstatic upper-partial dialogue
            for _ in range(2):
                piano_note([h(F_EB, 10), h(F_G, 8), h(F_EB, 15), h(F_G, 12)], amp=0.21, dur=1.2, pedal=4.0, pan=0.32, vel_bright=1.35, accent=1.26)
                sleep(1.0)
                harmonic_sweep(
                    [
                        h(bf, p)
                        for bf, p in [
                            (F_EB, 12), (F_G, 10), (F_EB, 14), (F_G, 12),
                            (F_EB, 16), (F_G, 14), (F_EB, 18), (F_G, 15),
                            (F_EB, 20), (F_G, 16), (F_EB, 16), (F_G, 12),
                        ]
                    ],
                    total_beats=3.0,
                    amp_start=0.135,
                    amp_end=0.155,
                    pedal=True,
                    extra_tail=2.2,
                    pan_start=0.30,
                    pan_end=0.42,
                    vel_bright=1.28,
                    accent_every=4,
                    rubato=0.20,
                )

            # Bars 23-24 (8 beats): F_EB + F_BB (ratio 2:3) — Passionate Rachmaninoff chordal climb
            climb_eb_bb = [
                ([h(F_EB, 8),  h(F_BB, 6),  h(F_EB, 12), h(F_BB, 9)],  1.0, 1.20),
                ([h(F_EB, 10), h(F_BB, 7),  h(F_EB, 14), h(F_BB, 10)], 1.0, 1.24),
                ([h(F_EB, 12), h(F_BB, 8),  h(F_EB, 15), h(F_BB, 11)], 1.0, 1.28),
                ([h(F_EB, 14), h(F_BB, 9),  h(F_EB, 16), h(F_BB, 12)], 1.0, 1.32),
                ([h(F_EB, 15), h(F_BB, 10), h(F_EB, 18), h(F_BB, 13)], 1.5, 1.36),
                ([h(F_EB, 16), h(F_BB, 11), h(F_EB, 20), h(F_BB, 14)], 0.5, 1.34),
                ([h(F_EB, 18), h(F_BB, 12), h(F_EB, 22), h(F_BB, 15)], 2.0, 1.42),
            ]
            for freqs, d, acc in climb_eb_bb:
                piano_note(freqs, amp=0.21, dur=d * 1.15, pedal=d + max(1.10, d * 0.70), pan=0.34, vel_bright=1.42, accent=acc, spread=0.018)
                sleep(d - 0.018 * 3)

            # ----------------------------------------------------------------
            # SECTION IV (Bars 25-32 = 32 beats): 3 & 4 SIMULTANEOUS SERIES & BENEDICTION
            # ----------------------------------------------------------------
            # Bars 25-26 (8 beats): 3 Simultaneous Base Frequencies (F_EB + F_G + F_BB, 4:5:6)
            # Glorious Maestoso trionfale bell chords + cascading fills
            tri_apotheosis = [
                ([h(F_EB, 8),  h(F_G, 8),  h(F_BB, 6),  h(F_EB, 15), h(F_BB, 10)], 1.5, 1.38),
                ([h(F_EB, 10), h(F_G, 9),  h(F_BB, 8),  h(F_EB, 16), h(F_G, 12)],  0.5, 1.30),
                ([h(F_EB, 12), h(F_G, 10), h(F_BB, 9),  h(F_EB, 18), h(F_BB, 12)], 2.0, 1.42),
                ([h(F_EB, 14), h(F_G, 11), h(F_BB, 10), h(F_EB, 20), h(F_G, 15)],  1.5, 1.40),
                ([h(F_EB, 15), h(F_G, 12), h(F_BB, 11), h(F_EB, 22), h(F_BB, 14)], 0.5, 1.34),
                ([h(F_EB, 16), h(F_G, 14), h(F_BB, 12), h(F_EB, 24), h(F_G, 16)],  2.0, 1.46),
            ]
            for freqs, d, acc in tri_apotheosis:
                piano_note(freqs, amp=0.22, dur=d * 1.15, pedal=d + max(1.20, d * 0.75), pan=0.30, vel_bright=1.46, accent=acc, spread=0.02)
                sleep(d - 0.02 * 4)

            # Bar 27 (4 beats): 4 Simultaneous Base Frequencies (F_EB + F_F + F_G + F_BB, 8:9:10:12)
            for freqs, d, acc in [
                ([h(F_EB, 10), h(F_F, 9),  h(F_G, 8),  h(F_BB, 8),  h(F_EB, 16)], 2.0, 1.42),
                ([h(F_EB, 12), h(F_F, 10), h(F_G, 10), h(F_BB, 10), h(F_EB, 20)], 2.0, 1.48),
            ]:
                piano_note(freqs, amp=0.22, dur=2.2, pedal=3.6, pan=0.28, vel_bright=1.50, accent=acc, spread=0.02)
                sleep(d - 0.02 * 4)

            # Bar 28 (4 beats): Celestial 16-note cascade across all 4 simultaneous series
            quad_cascade_eb = [
                (F_BB, 16), (F_G, 18), (F_F, 20), (F_EB, 22),
                (F_BB, 14), (F_G, 16), (F_F, 18), (F_EB, 20),
                (F_BB, 12), (F_G, 14), (F_F, 16), (F_EB, 18),
                (F_BB, 10), (F_G, 12), (F_F, 14), (F_EB, 15),
            ]
            harmonic_sweep(
                [h(bf, p) for bf, p in quad_cascade_eb],
                total_beats=4.0,
                amp_start=0.175,
                amp_end=0.145,
                pedal=True,
                extra_tail=2.2,
                pan_start=0.46,
                pan_end=0.14,
                vel_bright=1.34,
                accent_every=4,
                rubato=0.24,
            )

            # Bars 29-32 (16 beats): CODA (Tranquillo, come una preghiera) — Pure F_EB
            # Bars 29-30 (8 beats): Return of the gentle "Raindrop" pulse on partial 6 & 8 with tender upper melody
            coda_raindrop = [
                (12, 6, 0.12), (None, 6, 0.0), (10, 6, 0.11), (None, 6, 0.0),
                (9,  6, 0.10), (None, 6, 0.0), (8,  6, 0.10), (None, 6, 0.0),
                (10, 6, 0.11), (None, 6, 0.0), (12, 8, 0.11), (None, 8, 0.0),
                (15, 8, 0.11), (None, 8, 0.0), (16, 8, 0.10), (None, 8, 0.0),
            ]
            for mel_p, rain_p, a_mel in coda_raindrop:
                piano_note(h(F_EB, rain_p), amp=0.06, dur=0.50, pedal=0.98, pan=0.08, vel_bright=0.72, accent=0.84)
                if mel_p is not None:
                    piano_note(h(F_EB, mel_p), amp=a_mel, dur=1.0, pedal=2.15, pan=0.30, vel_bright=0.88, accent=0.92)
                sleep(0.5)

            # Bars 31-32 (8 beats): Final luminous Eb natural overtone chord (partials 6, 8, 10, 12, 15, 16, 20)
            piano_note(
                h_chord(F_EB, [6, 8, 10, 12, 15, 16, 20]),
                amp=0.14,
                dur=7.8,
                pedal=8.0,
                pan=0.25,
                vel_bright=0.84,
                accent=0.90,
                spread=0.06,
            )
            sleep(8.0 - 0.06 * 6)

        # ====================================================================
        # DAMPER PEDAL SYMPATHETIC RESONANCE THREAD (128 BEATS)
        # ====================================================================
        @in_thread(name="piano_pedal")
        def damper_pedal():
            # Section I (32 beats): Single Base Frequency F_EB
            # Bars 1-4 (16 beats): Subtle, restrained resonance over cello cantabile & Raindrop pulse
            pedal_resonance_swell(F_EB, [3, 4, 5, 6, 8], amp=0.044, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_EB, [3, 4, 5, 6, 8], amp=0.046, dur=8.0, pan=-0.12)
            # Bars 5-8 (16 beats): Luminous upper spectral resonance in surging Rachmaninoff arpeggio waves
            pedal_resonance_swell(F_EB, [3, 4, 5, 6, 7, 8, 10, 12, 16], amp=0.060, dur=8.0, pan=-0.10)
            pedal_resonance_swell(F_EB, [3, 4, 5, 6, 8, 10, 12, 16], amp=0.064, dur=8.0, pan=-0.10)

            # Section II (32 beats): F_C (8b) -> F_AB (4b pedaled + 4b staccato) -> F_BB (8b) -> F_EB (8b)
            pedal_resonance_swell(F_C, [3, 4, 5, 6, 8, 10], amp=0.048, dur=4.0, pan=-0.15)
            pedal_resonance_swell(F_C, [3, 4, 6, 8, 10, 12, 16], amp=0.064, dur=4.0, pan=-0.12)
            pedal_resonance_swell(F_AB, [3, 4, 5, 6, 8], amp=0.046, dur=4.0, pan=-0.12)
            sleep(4.0)  # Bar 12: PEDAL UP for dry staccato crystalline sparkles!
            pedal_resonance_swell(F_BB, [3, 4, 5, 6, 8, 10, 12, 16], amp=0.066, dur=8.0, pan=-0.10)
            pedal_resonance_swell(F_EB, [3, 4, 5, 6, 8, 10, 12, 16], amp=0.060, dur=8.0, pan=-0.10)

            # Section III (32 beats): F_EB + F_AB (16b) -> F_EB + F_G (8b) -> F_EB + F_BB (8b)
            # Bars 17-20 (16 beats): Restrained nocturnal duet resonance
            pedal_resonance_swell([F_EB, F_AB], [3, 4, 5, 6, 8], amp=0.048, dur=8.0, pan=-0.12)
            pedal_resonance_swell([F_EB, F_AB], [3, 4, 5, 6, 8, 10], amp=0.050, dur=8.0, pan=-0.12)
            # Bars 21-24 (16 beats): Surging dual-series Rachmaninoff waves with luminous upper partials
            pedal_resonance_swell([F_EB, F_G], [3, 4, 5, 6, 8, 10, 12, 16], amp=0.064, dur=8.0, pan=-0.10)
            pedal_resonance_swell([F_EB, F_BB], [3, 4, 5, 6, 8, 10, 12, 16], amp=0.068, dur=8.0, pan=-0.10)

            # Section IV (32 beats): 3-series (8b) -> 4-series (8b) -> Coda F_EB (16b)
            # Bars 25-28 (16 beats): Maestoso Trionfale 3- & 4-series climax
            pedal_resonance_swell([F_EB, F_G, F_BB], [3, 4, 5, 6, 8, 10, 12, 16], amp=0.072, dur=8.0, pan=-0.08)
            pedal_resonance_swell([F_EB, F_F, F_G, F_BB], [3, 4, 5, 6, 8, 10, 12, 16], amp=0.074, dur=8.0, pan=-0.08)
            # Bars 29-32 (16 beats): Whispered Raindrop benediction
            pedal_resonance_swell(F_EB, [3, 4, 5, 6, 8], amp=0.042, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_EB, [3, 4, 5, 6, 8, 10], amp=0.044, dur=8.0, pan=-0.12)

        # ====================================================================
        # MASTER TIMELINE SECTIONS (32 Bars = 128 Beats @ 92 BPM = ~83.5s)
        # ====================================================================
        with section("I_raindrop_cantabile_single_eb", bars=8):
            sleep(bars(8))

        with section("II_moody_shifts_and_impulsive_bursts", bars=8):
            sleep(bars(8))

        with section("III_dual_series_poly_romance", bars=8):
            sleep(bars(8))

        with section("IV_maestoso_trionfale_and_benediction", bars=8):
            sleep(bars(8))
