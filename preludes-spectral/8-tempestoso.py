"""
Harmonic Preludes, Op. 1 — No. 8 in C (32.70 Hz)
"Appassionato e tempestoso — Largo funebre — Presto agitato"
=============================================================
A dark, volcanic, tragic Romantic solo piano prelude inspired by Chopin's
Prelude Op. 28 No. 24 in D minor / No. 16 in Bb minor and Rachmaninoff's
Preludes Op. 23 No. 2 & Op. 32 No. 10.

Every pitch is generated strictly from pure natural harmonic series (n * f0):
  - Section I   (Bars 1-10):  Single Base Frequency F_C = 32.7032 Hz (C1).
                              Ferocious left-hand storm ostinato and tragic
                              right-hand octave proclamations leaning heavily
                              into dark upper partials (7, 11, 13, 16, 17, 19, 21).
  - Section II  (Bars 11-20): Impulsive Dramatic Shifts between Single Base Frequencies:
                              Sudden plunge to ultra-deep F_AB = 26.1626 Hz (Ab0, 4/5 * F_C)
                              for a heavy dotted funeral march (Largo funebre) interrupted by
                              razor-sharp unpedaled martellato lightning bursts; then urgent
                              surges to F_F = 43.6043 Hz (F1, 4/3 * F_C) and
                              F_G = 49.0548 Hz (G1, 3/2 * F_C), returning to F_C with a
                              sweeping storm cadenza.
  - Section III (Bars 21-28): Dual Simultaneous Base Frequencies (2 at once):
                              Haunted nocturnal dialogue pairing F_C + F_EB (ratio 5:6,
                              32.70 Hz + 39.24 Hz, C + Eb minor-third fundamental clash),
                              then F_AB + F_C (ratio 4:5) in a brooding stretto climb.
  - Section IV  (Bars 29-40): Cataclysmic Climax (3 & 4 Simultaneous Base Frequencies) & Coda:
                              3 simultaneous series (F_C + F_EB + F_G, ratio 10:12:15 minor
                              triad of fundamentals), expanding to 4 simultaneous series
                              (F_AB + F_C + F_EB + F_G, ratio 8:10:12:15) with a volcanic
                              32-note cross-series cascade, collapsing into a desolate
                              solitary C1 coda.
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
    (0.0, 16.0, False),     # Bars 1-4: F_C opening storm waves & Bar 4 lightning cascade
    (16.0, 24.0, False),    # Bars 5-6: F_C second surge & Bar 6 bell tremolos
    (24.0, 25.5, True),     # Clears strictly for syncopated dry chord at 25.5
    (25.5, 26.0, True),     # Syncopated dry chord at 25.5
    (26.0, 29.5, True),     # Clears strictly for syncopated dry chord at 29.5
    (29.5, 30.0, True),     # Syncopated dry chord at 29.5
    (30.0, 40.0, True),     # Bar 8c & Bars 9-10 rocket -> clears at subito Largo funebre F_AB (40)
    (40.0, 48.0, True),     # F_AB funeral march -> clears to dry Presto martellato Bar 13 (48..52)
    (48.0, 52.0, True),     # Bar 13: unpedaled Presto martellato lightning strikes
    (52.0, 64.0, False),    # Bars 14-16: F_F -> clears at F_G shift (64)
    (64.0, 72.0, False),    # Bars 17-18: F_G -> clears at F_C shift (72)
    (72.0, 80.0, True),     # Bars 19-20: F_C cadenza -> clears before hushed Section III (80)
    (80.0, 96.0, False),    # Bars 21-24: [F_C, F_EB] -> clears at [F_AB, F_C] (96)
    (96.0, 112.0, False),   # Bars 25-28: [F_AB, F_C] -> clears at 3-series (112)
    (112.0, 128.0, False),  # Bars 29-32: 3-series -> clears at 4-series (128)
    (128.0, 144.0, True),   # Bars 33-36: 4-series -> clears before Lento desolato Coda (144)
    (144.0, 152.0, False),  # Bars 37-38: Coda solitary F_C ghostly fragments
    (152.0, 160.0, False),  # Bars 39-40: Coda final F_C harmonic chord
]


def _compute_pedal_hold(b0, dur, pedal, freq, in_sweep=False):
    if not pedal or (not isinstance(pedal, bool) and float(pedal) <= 0.0):
        return 0.0
    if isinstance(pedal, bool):
        if in_sweep:
            req = max(dur * 2.4, 8.0)
        elif freq < 150.0 or b0 >= 144.0:
            req = max(dur * 1.6, 6.0)
        else:
            req = max(dur * 1.5, 4.0)
    else:
        req = float(pedal)

    for s_start, s_end, strict_clear in _PEDAL_SPANS:
        if s_start - 1e-6 <= b0 < s_end - 1e-6:
            catch = 0.0 if strict_clear else 0.18
            rem_span = max(0.05, (s_end - b0) + catch)
            bar_end = min(s_end, (math.floor(b0 / 4.0 + 1e-9) + 1.0) * 4.0)
            bar_catch = 0.0 if (bar_end >= s_end - 1e-6 and strict_clear) else 0.16
            rem_bar = max(0.05, (bar_end - b0) + bar_catch)

            if in_sweep:
                # Keep damper pedal open across the harmonic span / bar so swept partials
                # accumulate into a true spectral chord.
                if (32.0 - 1e-6 <= b0 < 40.0) or (72.0 - 1e-6 <= b0 < 80.0) or (136.0 - 1e-6 <= b0 < 144.0):
                    eff = min(req, rem_span)
                else:
                    min_sweep_hold = (
                        rem_bar
                        if (bar_end >= s_end - 1e-6 and strict_clear)
                        else max(rem_bar, min(rem_span, max(dur * 1.85, 1.65)))
                    )
                    eff = min(req, min_sweep_hold, rem_span)
            elif freq < 150.0 or b0 >= 144.0:
                eff = min(req, rem_bar if dur <= 4.2 else rem_span, rem_span)
            else:
                # Melodic RH proclamations & Section III nocturnal lines:
                # clean finger-legato / moderate pedal without smearing across bars
                if dur < 0.35:
                    eff = min(req, max(dur * 2.6, 0.50), rem_span)
                elif dur < 0.95:
                    eff = min(req, max(dur * 1.70, 1.15), rem_bar, rem_span)
                elif dur <= 1.65:
                    eff = min(req, max(dur * 1.48, 1.85), max(dur * 1.35, rem_bar), rem_span)
                else:
                    eff = min(req, max(dur * 1.32, rem_bar), rem_span)
            return eff
    return min(req, max(dur * 1.5, 2.0))

# ============================================================================
# HARMONIC SERIES ENGINE & FUNDAMENTALS
# ============================================================================
# Primary Base Frequency: C1 (32.7032 Hz)
F_C = 32.7032

# Dramatically contrasted & poly-spectral base frequencies (pure ratios to F_C)
F_AB = F_C * (4.0 / 5.0)    # 26.1626 Hz (~Ab0, sub-bass funeral march fundamental)
F_EB = F_C * (6.0 / 5.0)    # 39.2438 Hz (~Eb1, dark minor-third fundamental)
F_F  = F_C * (4.0 / 3.0)    # 43.6043 Hz (~F1, subdominant tempest fundamental)
F_G  = F_C * (3.0 / 2.0)    # 49.0548 Hz (~G1, dominant tension fundamental)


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
    base_per_note_amp = amp / (n_notes ** 0.72)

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

        is_sensitive = (vel_bright <= 0.92 and note_acc <= 1.0 and not in_sweep)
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
    step_dur=0.25,
    amp_start=0.18,
    amp_end=0.16,
    dur=1.4,
    pedal=True,
    pan_start=0.45,
    pan_end=0.10,
    vel_bright_start=1.40,
    vel_bright_end=1.20,
    accent_indices=(),
    accent_every=None,
    accent_val=1.28,
    base_accent=0.96,
):
    """Play a pedaled harmonic-series cascade or storm wave where all partials ring together (`in_sweep=True`)."""
    n = len(freqs)
    if n == 0:
        return
    for i, f_item in enumerate(freqs):
        prog = i / float(max(1, n - 1))
        cur_amp = amp_start + (amp_end - amp_start) * prog
        cur_pan = pan_start + (pan_end - pan_start) * prog
        cur_vb = vel_bright_start + (vel_bright_end - vel_bright_start) * prog
        if i in accent_indices or (accent_every and i % accent_every == 0):
            acc = accent_val
        else:
            acc = base_accent
        piano_note(
            f_item,
            amp=cur_amp,
            dur=dur,
            pedal=pedal,
            pan=cur_pan,
            vel_bright=cur_vb,
            accent=acc,
            in_sweep=True,
        )
        sleep(step_dur)


def pedal_resonance_swell(base_freqs, partials=None, amp=0.055, dur=4.0, pan=0.0, attack=0.50):
    """Sympathetic open-string resonance when the damper pedal is held down; advances `dur` beats."""
    sp.resonance(base_freqs, dur, amp=amp, attack=attack, partials=partials)


# ============================================================================
# MAIN COMPOSITION: PRELUDE NO. 8 IN C (32.70 Hz)
# ============================================================================
with run_track("render/8-tempestoso.wav", play_after=False, midi="render/8-tempestoso.mid", gain_db=8.6):
    use_bpm(132)
    use_time_signature(4)

    # Rachmaninoff-style volcanic, impulsive, deeply rubato tempo map across 160 beats (40 bars of 4/4):
    use_tempo_map(
        [
            # Section I: Appassionato e tempestoso — Single Base Frequency F_C (Beats 0-40)
            (0, 92),     # Heavy, menacing pesante downbeat toll on C1
            (3, 142),    # Impulsive surge into the roaring LH storm wave
            (8, 118),    # Broadening for the tragic RH octave proclamation
            (12, 98),    # Expressive weeping rubato through partials 19 -> 17 -> 16 -> 13 -> 11
            (16, 158),   # Headlong lightning cascade down the overtone series!
            (20, 122),   # Second ecstatic surge
            (24, 154),   # Brilliant upper-partial bell tremolos
            (28, 102),   # Heavy, rhetorical Rachmaninoff syncopated chordal dialogue
            (32, 134),   # Gathering fury
            (38, 168),   # Blazing 32-note presto rocket to the cliff-edge!
            (40, 54),    # Subito Largo funebre! Abyssal plunge to F_AB (26.16 Hz)
            # Section II: Largo funebre & Impulsive Shifts (Beats 40-80)
            (44, 58),    # Heavy dotted Russian funeral brass chords
            (48, 52),    # Crushing tragic weight
            (52, 152),   # Subito Presto martellato! Razor-sharp unpedaled lightning strikes!
            (56, 124),   # Passionate outcry on F_F (43.60 Hz)
            (60, 138),   # Rising turbulence
            (64, 156),   # Swirling 16-note wave on F_F
            (68, 166),   # Stretto furioso on dominant F_G (49.05 Hz)!
            (72, 172),   # Feverish peak of the stretto
            (75, 86),    # Colossal broadening on the return of F_C
            (77, 164),   # Sweeping 24-note tempest cadenza
            (80, 62),    # Sudden hushed, haunted stillness into Section III
            # Section III: Haunted Poly-Nocturne & Stretto — Dual Series (Beats 80-112)
            (84, 68),    # Intimate, weeping nocturne pairing F_C + F_EB (5:6 clash)
            (88, 78),    # Gentle expressive swell
            (92, 60),    # Lingering, sensitive sigh
            (96, 94),    # Brooding stretto climb on F_AB + F_C (4:5 sub-bass clash)
            (102, 128),  # Accelerando stringendo
            (108, 156),  # Furious rush toward the cataclysm
            (112, 82),   # Titanic broadening for the 3-series apotheosis!
            # Section IV: Cataclysmic Climax (3 & 4 Series) & Lento Desolato Coda (Beats 112-160)
            (116, 96),   # Massive minor-spectral bells with swirling filigree
            (122, 88),   # Second colossal 3-series wave
            (128, 76),   # Allargando grandioso: 4 simultaneous series (8:10:12:15)!
            (136, 168),  # Volcanic 32-note cross-series cascade across all 4 fundamentals!
            (143, 72),   # Collapse of the storm
            (144, 46),   # Lento desolato: cold, ghostly fragments over solitary C1
            (152, 42),   # Final tragic low C1 toll
            (160, 36),   # Dying away into abyssal silence (niente)
        ],
        curve="cosine",
    )

    with sp.tone(), sp.hall(send=0.24, room=0.82, damp=0.38, trim=0.64):

        # ====================================================================
        # LEFT HAND THREAD: Tempest Ostinato, Funeral March & Poly-Series Bass
        # ====================================================================
        @in_thread(name="piano_lh")
        def left_hand():
            # ----------------------------------------------------------------
            # SECTION I (Bars 1-10 = 40 beats): SINGLE BASE FREQUENCY (F_C)
            # Appassionato e tempestoso — Roaring Chopin Op. 28 No. 24 ostinato
            # ----------------------------------------------------------------
            # Bars 1-2 (8 beats): Thundering low C1 octave + dark wave (partials 1, 2, 3, 4, 6, 7)
            for _ in range(2):
                piano_note([h(F_C, 1), h(F_C, 2)], amp=0.22, dur=4.0, pedal=True, pan=-0.50, vel_bright=1.40, accent=1.32)
                sleep(0.5)
                for p, a in [(3, 0.11), (4, 0.12), (6, 0.13), (7, 0.16), (8, 0.17), (7, 0.14), (6, 0.11)]:
                    piano_note(h(F_C, p), amp=a, dur=1.6, pedal=True, pan=-0.30, vel_bright=1.15, in_sweep=True)
                    sleep(0.5)

            # Bars 3-6 (16 beats): Continuous surging storm arpeggios leaning into partials 7 & 11
            lh_storm_patterns = [
                [1, 2, 3, 4, 6, 7, 8, 6],
                [2, 3, 4, 6, 7, 8, 11, 8],
                [1, 2, 4, 6, 7, 9, 11, 7],
                [2, 3, 6, 7, 8, 11, 13, 8],
            ]
            for bar_idx, pat in enumerate(lh_storm_patterns):
                for step_i, p in enumerate(pat):
                    is_downbeat = step_i == 0
                    piano_note(
                        [h(F_C, 1), h(F_C, p)] if is_downbeat else h(F_C, p),
                        amp=0.20 if is_downbeat else 0.11 + 0.009 * bar_idx,
                        dur=3.5 if is_downbeat else 1.4,
                        pedal=True,
                        pan=-0.46 if is_downbeat else -0.26,
                        vel_bright=1.35 if is_downbeat else 1.08,
                        accent=1.26 if is_downbeat else (1.12 if step_i == 6 else 0.95),
                        in_sweep=(not is_downbeat),
                    )
                    sleep(0.5)

            # Bars 7-8 (8 beats): Heavy syncopated tragic chords on dark partials (4, 7, 9, 11)
            for _ in range(2):
                piano_note([h(F_C, 1), h(F_C, 2), h(F_C, 3)], amp=0.21, dur=1.5, pedal=True, pan=-0.48, vel_bright=1.35, accent=1.24)
                sleep(1.5)
                piano_note(h_chord(F_C, [4, 7, 9, 11]), amp=0.19, dur=0.45, pedal=False, pan=-0.22, vel_bright=1.42, accent=1.28)
                sleep(0.5)
                piano_note(h_chord(F_C, [4, 6, 8, 11]), amp=0.19, dur=2.0, pedal=True, pan=-0.25, vel_bright=1.28, accent=1.16)
                sleep(2.0)

            # Bars 9-10 (8 beats): Furious crescendo ostinato preparing the cliff-edge shift
            for i, p in enumerate([1, 2, 3, 4, 6, 7, 8, 9, 2, 3, 4, 6, 7, 9, 11, 13]):
                piano_note(
                    h(F_C, p),
                    amp=0.11 + 0.006 * i,
                    dur=1.4,
                    pedal=True,
                    pan=-0.35 + 0.015 * i,
                    vel_bright=1.12 + 0.028 * i,
                    accent=1.24 if i % 4 == 0 else 0.96,
                    in_sweep=True,
                )
                sleep(0.5)

            # ----------------------------------------------------------------
            # SECTION II (Bars 11-20 = 40 beats): DRAMATIC SHIFTS OF BASE FREQ
            # F_AB (26.16 Hz) Funeral March -> F_F (43.60 Hz) -> F_G (49.05 Hz) -> F_C
            # ----------------------------------------------------------------
            # Bars 11-12 (8 beats): Sudden plunge to F_AB (26.16 Hz, Ab0) — Largo funebre!
            for _ in range(2):
                piano_note([h(F_AB, 1), h(F_AB, 2), h(F_AB, 4)], amp=0.22, dur=1.5, pedal=True, pan=-0.52, vel_bright=1.32, accent=1.30)
                sleep(1.5)
                piano_note([h(F_AB, 2), h(F_AB, 3), h(F_AB, 6)], amp=0.14, dur=0.45, pedal=False, pan=-0.42, vel_bright=1.18, accent=1.12)
                sleep(0.5)
                piano_note(h_chord(F_AB, [2, 4, 6, 7, 9]), amp=0.20, dur=2.0, pedal=True, pan=-0.35, vel_bright=1.25, accent=1.20)
                sleep(2.0)

            # Bar 13 (4 beats): Razor-sharp unpedaled martellato lightning strikes in F_AB!
            for p_pair in [[2, 4], [3, 6], [4, 7], [4, 8], [3, 7], [4, 9], [6, 11], [4, 8]]:
                piano_note(h_chord(F_AB, p_pair), amp=0.18, dur=0.32, pedal=False, pan=-0.32, vel_bright=1.48, accent=1.28)
                sleep(0.5)

            # Bars 14-16 (12 beats): Impulsive shift to F_F (43.60 Hz, F1) — Agitato!
            for bar_f in range(3):
                piano_note([h(F_F, 1), h(F_F, 2)], amp=0.21, dur=3.5, pedal=True, pan=-0.48, vel_bright=1.35, accent=1.26)
                sleep(0.5)
                for p in [3, 4, 6, 7, 8, 9, 6]:
                    piano_note(h(F_F, p), amp=0.12 + 0.012 * bar_f, dur=1.4, pedal=True, pan=-0.26, vel_bright=1.18, in_sweep=True)
                    sleep(0.5)

            # Bars 17-18 (8 beats): Shift to F_G (49.05 Hz, G1) — Stretto furioso!
            for _ in range(2):
                piano_note([h(F_G, 1), h(F_G, 2), h(F_G, 3)], amp=0.22, dur=2.0, pedal=True, pan=-0.48, vel_bright=1.45, accent=1.30)
                sleep(1.0)
                for p in [4, 6, 7, 8, 9, 11]:
                    piano_note(h(F_G, p), amp=0.15, dur=0.85, pedal=False, pan=-0.25, vel_bright=1.38, accent=1.14)
                    sleep(0.5)

            # Bars 19-20 (8 beats): Colossal return of F_C (32.70 Hz) under the storm cadenza
            piano_note([h(F_C, 1), h(F_C, 2), h(F_C, 4)], amp=0.23, dur=7.5, pedal=True, pan=-0.52, vel_bright=1.45, accent=1.35)
            sleep(4.0)
            piano_note(h_chord(F_C, [2, 3, 4, 6, 7]), amp=0.19, dur=4.0, pedal=True, pan=-0.35, vel_bright=1.25, accent=1.15)
            sleep(4.0)

            # ----------------------------------------------------------------
            # SECTION III (Bars 21-28 = 32 beats): TWO SIMULTANEOUS SERIES
            # Bars 21-24: F_C + F_EB (5:6 dark minor clash)
            # Bars 25-28: F_AB + F_C (4:5 sub-bass + tonic clash)
            # ----------------------------------------------------------------
            # Bars 21-24 (16 beats): Haunted, sensitive nocturne weaving F_C and F_EB in the left hand
            lh_dual_c_eb = [
                (F_C, 1, 0.14), (F_C, 2, 0.10), (F_EB, 2, 0.11), (F_C, 3, 0.10),
                (F_EB, 3, 0.11), (F_C, 4, 0.10), (F_EB, 4, 0.11), (F_C, 6, 0.09),
                (F_EB, 1, 0.14), (F_EB, 2, 0.10), (F_C, 3, 0.10), (F_EB, 3, 0.11),
                (F_C, 4, 0.10), (F_EB, 4, 0.11), (F_C, 7, 0.11), (F_EB, 6, 0.10),
                (F_C, 1, 0.15), (F_EB, 2, 0.11), (F_C, 3, 0.10), (F_EB, 3, 0.11),
                (F_C, 6, 0.11), (F_EB, 5, 0.11), (F_C, 7, 0.12), (F_EB, 6, 0.11),
                (F_EB, 1, 0.15), (F_C, 2, 0.11), (F_EB, 3, 0.11), (F_C, 4, 0.11),
                (F_EB, 4, 0.12), (F_C, 6, 0.12), (F_EB, 6, 0.12), (F_C, 8, 0.12),
            ]
            for bf, p, a in lh_dual_c_eb:
                piano_note(h(bf, p), amp=a, dur=2.2, pedal=True, pan=-0.34 if bf == F_C else -0.18, vel_bright=0.88, accent=0.92, in_sweep=True)
                sleep(0.5)

            # Bars 25-28 (16 beats): F_AB + F_C simultaneous bass climb toward the cataclysm
            for bar_climb in range(4):
                amp_scale = 1.0 + 0.12 * bar_climb
                piano_note(
                    [h(F_AB, 1), h(F_C, 1), h(F_AB, 2), h(F_C, 2)],
                    amp=0.19 * amp_scale,
                    dur=3.2,
                    pedal=True,
                    pan=-0.48,
                    vel_bright=1.18 + 0.09 * bar_climb,
                    accent=1.24,
                )
                sleep(1.0)
                for bf, p in [(F_AB, 3), (F_C, 3), (F_AB, 4), (F_C, 4), (F_AB, 6), (F_C, 7)]:
                    piano_note(h(bf, p), amp=0.13 * amp_scale, dur=1.4, pedal=True, pan=-0.28, vel_bright=1.15 + 0.07 * bar_climb, in_sweep=True)
                    sleep(0.5)

            # ----------------------------------------------------------------
            # SECTION IV (Bars 29-40 = 48 beats): 3 & 4 SIMULTANEOUS SERIES & CODA
            # ----------------------------------------------------------------
            # Bars 29-32 (16 beats): 3 Simultaneous Base Frequencies (F_C + F_EB + F_G, 10:12:15)
            for _ in range(2):
                piano_note(
                    [h(F_C, 1), h(F_EB, 1), h(F_G, 1), h(F_C, 2), h(F_G, 2)],
                    amp=0.23,
                    dur=4.0,
                    pedal=True,
                    pan=-0.50,
                    vel_bright=1.48,
                    accent=1.34,
                    spread=0.02,
                )
                sleep(0.92)
                for bf, p in [(F_C, 3), (F_EB, 3), (F_G, 3), (F_C, 4), (F_EB, 4), (F_G, 4)]:
                    piano_note(h(bf, p), amp=0.15, dur=2.0, pedal=True, pan=-0.30, vel_bright=1.32, in_sweep=True)
                    sleep(0.5)
                piano_note(
                    [h(F_C, 2), h(F_EB, 2), h(F_G, 2), h(F_C, 4), h(F_EB, 4)],
                    amp=0.21,
                    dur=3.5,
                    pedal=True,
                    pan=-0.42,
                    vel_bright=1.38,
                    accent=1.24,
                )
                sleep(2.0)
                for bf, p in [(F_C, 6), (F_EB, 5), (F_G, 4), (F_C, 7)]:
                    piano_note(h(bf, p), amp=0.15, dur=1.6, pedal=True, pan=-0.25, vel_bright=1.32, in_sweep=True)
                    sleep(0.5)

            # Bars 33-36 (16 beats): 4 Simultaneous Base Frequencies (F_AB + F_C + F_EB + F_G, 8:10:12:15)
            piano_note(
                [h(F_AB, 1), h(F_C, 1), h(F_EB, 1), h(F_G, 1), h(F_C, 2)],
                amp=0.23,
                dur=5.5,
                pedal=True,
                pan=-0.52,
                vel_bright=1.52,
                accent=1.36,
                spread=0.025,
            )
            sleep(3.9)
            piano_note(
                [h(F_AB, 2), h(F_C, 2), h(F_EB, 2), h(F_G, 2), h(F_C, 3), h(F_G, 3)],
                amp=0.22,
                dur=5.0,
                pedal=True,
                pan=-0.45,
                vel_bright=1.45,
                accent=1.28,
            )
            sleep(4.0)
            # Sustained 4-series foundation under the volcanic RH cadenza (8 beats)
            piano_note(
                [h(F_AB, 1), h(F_C, 1), h(F_C, 2), h(F_EB, 2), h(F_G, 2), h(F_C, 4)],
                amp=0.23,
                dur=8.0,
                pedal=True,
                pan=-0.48,
                vel_bright=1.45,
                accent=1.30,
            )
            sleep(8.0)

            # Bars 37-40 (16 beats): CODA (Lento desolato) — Solitary F_C (32.70 Hz)
            # Bar 37-38 (8 beats): Hushed, ghostly funeral toll on C1 + C2 + G2 + C3
            piano_note([h(F_C, 1), h(F_C, 2), h(F_C, 3), h(F_C, 4)], amp=0.13, dur=7.5, pedal=True, pan=-0.42, vel_bright=0.80, accent=0.88)
            sleep(8.0)
            # Bar 39-40 (8 beats): Final tragic low C1 octave strike
            piano_note([h(F_C, 1), h(F_C, 2), h(F_C, 4)], amp=0.18, dur=7.8, pedal=True, pan=-0.45, vel_bright=1.18, accent=1.18)
            sleep(8.0)

        # ====================================================================
        # RIGHT HAND THREAD: Tragic Octave Theme, Storm Cascades & Poly-Series Bells
        # ====================================================================
        @in_thread(name="piano_rh")
        def right_hand():
            # ----------------------------------------------------------------
            # SECTION I (Bars 1-10 = 40 beats): SINGLE BASE FREQUENCY (F_C)
            # ----------------------------------------------------------------
            # Bar 1 (4 beats): Brooding silence over roaring LH wave, then incisive tragic pickup
            sleep(3.0)
            piano_note([h(F_C, 6), h(F_C, 12)], amp=0.19, dur=1.0, pedal=True, pan=0.25, vel_bright=1.32, accent=1.22)
            sleep(1.0)

            # Bars 2-4 (12 beats): Impassioned octave melody emphasizing partials 7, 11, 13, 16, 17, 19
            # Bar 2 (4 beats):
            piano_note([h(F_C, 8), h(F_C, 16)], amp=0.22, dur=1.5, pedal=True, pan=0.30, vel_bright=1.40, accent=1.28)
            sleep(1.5)
            piano_note([h(F_C, 7), h(F_C, 14)], amp=0.18, dur=0.5, pedal=True, pan=0.26, vel_bright=1.25, accent=1.10)
            sleep(0.5)
            piano_note([h(F_C, 11), h(F_C, 22)], amp=0.23, dur=2.0, pedal=True, pan=0.38, vel_bright=1.45, accent=1.34)
            sleep(2.0)

            # Bar 3 (4 beats): Descending weeping figure through partials 19 -> 17 -> 16 -> 13 -> 11
            for p, d, a, acc in [(19, 1.0, 0.22, 1.24), (17, 0.5, 0.17, 1.02), (16, 0.5, 0.17, 1.04), (13, 1.0, 0.19, 1.16), (11, 1.0, 0.17, 1.05)]:
                piano_note([h(F_C, p), h(F_C, max(4, p // 2))], amp=a, dur=d, pedal=True, pan=0.32, vel_bright=1.32, accent=acc)
                sleep(d)

            # Bar 4 (4 beats): Virtuosic 16-note descending lightning cascade (partials 24 down to 6)
            storm_cascade_1 = [h(F_C, p) for p in [24, 22, 21, 19, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6]]
            harmonic_sweep(
                storm_cascade_1,
                step_dur=0.25,
                amp_start=0.19,
                amp_end=0.145,
                dur=1.1,
                pedal=True,
                pan_start=0.48,
                pan_end=0.105,
                vel_bright_start=1.45,
                vel_bright_end=1.225,
                accent_indices=(0, 4, 8, 12),
                accent_val=1.28,
                base_accent=0.96,
            )

            # Bars 5-6 (8 beats): Second ecstatic surge reaching partial 26 & 28
            for p, d, acc in [(8, 1.0, 1.15), (11, 1.0, 1.22), (13, 1.0, 1.28), (16, 0.5, 1.22), (19, 0.5, 1.35)]:
                piano_note([h(F_C, p), h(F_C, p * 2 if p <= 13 else p)], amp=0.20, dur=d, pedal=True, pan=0.35, vel_bright=1.40, accent=acc)
                sleep(d)
            # Bar 6 (4 beats): Brilliant upper-partial bell tremolos (partials 16, 19, 21, 24, 26)
            bell_trem_c = [h(F_C, p) for p in [21, 19, 24, 19, 26, 21, 24, 19, 22, 17, 19, 16, 17, 13, 16, 12]]
            harmonic_sweep(
                bell_trem_c,
                step_dur=0.25,
                amp_start=0.15,
                amp_end=0.1875,
                dur=1.2,
                pedal=True,
                pan_start=0.40,
                pan_end=0.40,
                vel_bright_start=1.38,
                vel_bright_end=1.38,
                accent_every=4,
                accent_val=1.20,
                base_accent=0.94,
            )

            # Bars 7-8 (8 beats): Tragic Rachmaninoff chordal answers to LH syncopations
            for _ in range(2):
                sleep(0.5)
                piano_note(h_chord(F_C, [8, 11, 13, 16]), amp=0.21, dur=1.0, pedal=True, pan=0.32, vel_bright=1.40, accent=1.26)
                sleep(1.0)
                piano_note(h_chord(F_C, [9, 11, 14, 19]), amp=0.21, dur=0.38, pedal=False, pan=0.36, vel_bright=1.48, accent=1.32)
                sleep(0.5)
                piano_note(h_chord(F_C, [8, 12, 16, 19]), amp=0.21, dur=2.0, pedal=True, pan=0.34, vel_bright=1.35, accent=1.20)
                sleep(2.0)

            # Bars 9-10 (8 beats): Furious ascending 32-note presto rocket across partials 6..29
            rocket_c = [
                h(F_C, p)
                for p in [
                    6, 7, 8, 9, 10, 11, 12, 13,
                    11, 12, 13, 14, 15, 16, 17, 19,
                    14, 16, 17, 19, 21, 22, 24, 26,
                    19, 21, 22, 24, 26, 27, 28, 29,
                ]
            ]
            harmonic_sweep(
                rocket_c,
                step_dur=0.25,
                amp_start=0.11,
                amp_end=0.2278,
                dur=1.1,
                pedal=True,
                pan_start=0.12,
                pan_end=0.554,
                vel_bright_start=1.15,
                vel_bright_end=1.584,
                accent_indices=(0, 8, 16, 24, 31),
                accent_val=1.30,
                base_accent=0.96,
            )

            # ----------------------------------------------------------------
            # SECTION II (Bars 11-20 = 40 beats): DRAMATIC SHIFTS OF BASE FREQ
            # ----------------------------------------------------------------
            # Bars 11-12 (8 beats): F_AB (26.16 Hz) — Largo funebre dotted funeral brass chords
            for bar_ab in range(2):
                top_p = 19 if bar_ab == 0 else 21
                piano_note(
                    h_chord(F_AB, [8, 10, 12, 16, top_p]),
                    amp=0.22,
                    dur=1.5,
                    pedal=True,
                    pan=0.26,
                    vel_bright=1.32,
                    accent=1.28,
                    spread=0.02,
                )
                sleep(1.42)
                piano_note(h_chord(F_AB, [7, 11, 14, 17]), amp=0.15, dur=0.45, pedal=False, pan=0.22, vel_bright=1.22, accent=1.12)
                sleep(0.5)
                piano_note(h_chord(F_AB, [8, 12, 15, 19]), amp=0.21, dur=2.0, pedal=True, pan=0.30, vel_bright=1.28, accent=1.22)
                sleep(2.0)

            # Bar 13 (4 beats): Razor-sharp unpedaled martellato lightning octaves in F_AB!
            for i, p in enumerate([16, 15, 14, 13, 17, 16, 19, 21]):
                piano_note(
                    [h(F_AB, p), h(F_AB, p // 2)],
                    amp=0.20,
                    dur=0.30,
                    pedal=False,
                    pan=0.25 + (i % 3) * 0.08,
                    vel_bright=1.50,
                    accent=1.32 if i % 2 == 0 else 1.12,
                )
                sleep(0.5)

            # Bars 14-16 (12 beats): Shift to F_F (43.60 Hz) — Urgent passionate outcry & cascades
            # Bar 14 (4 beats):
            piano_note(h_chord(F_F, [8, 11, 13, 16]), amp=0.22, dur=1.5, pedal=True, pan=0.30, vel_bright=1.38, accent=1.26)
            sleep(1.5)
            for p in [14, 13, 11, 9, 8]:
                piano_note(h(F_F, p), amp=0.16, dur=1.2, pedal=True, pan=0.28, vel_bright=1.25, in_sweep=True)
                sleep(0.5)
            # Bar 15 (4 beats):
            piano_note(h_chord(F_F, [9, 12, 15, 19]), amp=0.23, dur=1.5, pedal=True, pan=0.34, vel_bright=1.42, accent=1.30)
            sleep(1.5)
            for p in [17, 16, 14, 13, 11]:
                piano_note(h(F_F, p), amp=0.17, dur=1.2, pedal=True, pan=0.32, vel_bright=1.30, in_sweep=True)
                sleep(0.5)
            # Bar 16 (4 beats): Rapid 16-note turbulent wave in F_F
            for i, p in enumerate([8, 9, 11, 12, 13, 14, 16, 17, 19, 17, 16, 14, 13, 11, 9, 8]):
                piano_note(
                    h(F_F, p),
                    amp=0.14 + 0.002 * (8 - abs(8 - i)),
                    dur=1.0,
                    pedal=True,
                    pan=0.35,
                    vel_bright=1.32,
                    accent=1.22 if i in (0, 8) else 0.96,
                    in_sweep=True,
                )
                sleep(0.25)

            # Bars 17-18 (8 beats): Shift to F_G (49.05 Hz) — Stretto furioso!
            for _ in range(2):
                piano_note(h_chord(F_G, [8, 11, 14, 16]), amp=0.23, dur=1.8, pedal=True, pan=0.36, vel_bright=1.48, accent=1.32)
                sleep(1.0)
                for i, p in enumerate([19, 17, 16, 14, 13, 12, 11, 9, 12, 14, 16, 19]):
                    piano_note(h(F_G, p), amp=0.16, dur=0.68, pedal=False, pan=0.38, vel_bright=1.42, accent=1.20 if i % 4 == 0 else 0.96)
                    sleep(0.25)

            # Bars 19-20 (8 beats): Return to F_C — 24-note Tempest Cadenza sweeping partials 28..4
            cadenza_c = [
                28, 27, 26, 24, 22, 21, 19, 18,
                17, 16, 15, 14, 13, 12, 11, 10,
                9, 8, 7, 6, 8, 11, 13, 16,
            ]
            for i, p in enumerate(cadenza_c):
                dur_step = 0.25 if i < 16 else 0.50
                piano_note(
                    [h(F_C, p), h(F_C, max(3, p // 2))] if i >= 20 else h(F_C, p),
                    amp=0.20 - 0.002 * i if i < 16 else 0.16,
                    dur=1.6,
                    pedal=True,
                    pan=0.50 - 0.02 * i,
                    vel_bright=1.42 - 0.015 * i,
                    accent=1.30 if i in (0, 8, 20, 23) else 0.96,
                    in_sweep=(i < 20),
                )
                sleep(dur_step)

            # ----------------------------------------------------------------
            # SECTION III (Bars 21-28 = 32 beats): TWO SIMULTANEOUS SERIES
            # Bars 21-24: F_C + F_EB (5:6 dark minor clash)
            # Bars 25-28: F_AB + F_C (4:5 sub-bass + tonic clash)
            # ----------------------------------------------------------------
            # Bars 21-24 (16 beats): Haunted, weeping una-corda nocturne melody in F_EB over F_C shimmer
            rh_dual_melody = [
                ([h(F_EB, 8), h(F_C, 10)], 2.0, 0.14, 0.94),
                ([h(F_EB, 9), h(F_C, 11)], 1.0, 0.13, 0.90),
                ([h(F_EB, 10), h(F_C, 12)], 1.0, 0.15, 0.96),
                ([h(F_EB, 11), h(F_C, 13)], 2.5, 0.17, 1.08),
                ([h(F_EB, 10), h(F_C, 11)], 1.5, 0.13, 0.90),
                ([h(F_EB, 12), h(F_C, 14)], 1.5, 0.17, 1.06),
                ([h(F_EB, 13), h(F_C, 16)], 1.5, 0.18, 1.12),
                ([h(F_EB, 11), h(F_C, 13)], 1.0, 0.14, 0.94),
                ([h(F_EB, 9), h(F_C, 11)], 2.0, 0.14, 0.92),
                ([h(F_EB, 8), h(F_C, 9)], 2.0, 0.12, 0.86),
            ]
            for freqs, d, a, acc in rh_dual_melody:
                piano_note(freqs, amp=a, dur=d, pedal=True, pan=0.28, vel_bright=0.92, accent=acc, spread=0.025)
                sleep(d - 0.025)

            # Bars 25-28 (16 beats): F_AB + F_C simultaneous urgent stretto climb
            for bar_idx in range(4):
                p_base = 8 + bar_idx * 2
                # Beat 1: Cross-series bell dyad
                piano_note(
                    [h(F_AB, p_base + 2), h(F_C, p_base), h(F_AB, p_base + 6), h(F_C, p_base + 4)],
                    amp=0.18 + 0.015 * bar_idx,
                    dur=1.4,
                    pedal=True,
                    pan=0.30,
                    vel_bright=1.22 + 0.08 * bar_idx,
                    accent=1.26,
                )
                sleep(1.0)
                # Beats 2-4: Interlocking 12-note sextuplet wave alternating F_AB and F_C
                for step_k in range(12):
                    bf = F_AB if step_k % 2 == 0 else F_C
                    part_num = p_base + (step_k // 2) + (2 if bf == F_AB else 0)
                    piano_note(
                        h(bf, part_num),
                        amp=0.12 + 0.010 * bar_idx,
                        dur=1.1,
                        pedal=True,
                        pan=0.18 + 0.03 * step_k,
                        vel_bright=1.20 + 0.07 * bar_idx,
                        accent=1.18 if step_k % 4 == 0 else 0.94,
                        in_sweep=True,
                    )
                    sleep(0.25)

            # ----------------------------------------------------------------
            # SECTION IV (Bars 29-40 = 48 beats): 3 & 4 SIMULTANEOUS SERIES & CODA
            # ----------------------------------------------------------------
            # Bars 29-32 (16 beats): 3 Simultaneous Base Frequencies (F_C + F_EB + F_G)
            # Massive Rachmaninoff minor-spectral bell chords + cascading fills
            tri_bell_voicings = [
                ([h(F_C, 8), h(F_EB, 8), h(F_G, 6), h(F_C, 12), h(F_EB, 10)], 2.0, 1.36),
                ([h(F_C, 9), h(F_EB, 9), h(F_G, 7), h(F_C, 14), h(F_G, 10)], 2.0, 1.30),
                ([h(F_C, 11), h(F_EB, 10), h(F_G, 8), h(F_C, 16), h(F_EB, 13)], 2.0, 1.40),
                ([h(F_C, 12), h(F_EB, 12), h(F_G, 9), h(F_C, 19), h(F_G, 12)], 2.0, 1.36),
            ]
            for _ in range(2):
                for freqs, d, acc in tri_bell_voicings:
                    piano_note(freqs, amp=0.23, dur=2.2, pedal=True, pan=0.28, vel_bright=1.48, accent=acc, spread=0.018)
                    sleep(1.0 - 0.018 * 4)
                    # Swirling 4-note upper-partial filigree across the 3 series
                    for bf, p in [(F_G, 12), (F_EB, 14), (F_C, 17), (F_EB, 16)]:
                        piano_note(h(bf, p), amp=0.14, dur=1.2, pedal=True, pan=0.42, vel_bright=1.35, in_sweep=True)
                        sleep(0.25)

            # Bars 33-34 (8 beats): 4 Simultaneous Base Frequencies (F_AB + F_C + F_EB + F_G)
            quad_chords = [
                ([h(F_AB, 10), h(F_C, 8), h(F_EB, 8), h(F_G, 6), h(F_C, 16)], 2.0, 1.40),
                ([h(F_AB, 12), h(F_C, 10), h(F_EB, 9), h(F_G, 8), h(F_EB, 14)], 2.0, 1.36),
                ([h(F_AB, 14), h(F_C, 11), h(F_EB, 10), h(F_G, 9), h(F_C, 19)], 2.0, 1.42),
                ([h(F_AB, 16), h(F_C, 13), h(F_EB, 12), h(F_G, 10), h(F_G, 14)], 2.0, 1.46),
            ]
            for freqs, d, acc in quad_chords:
                piano_note(freqs, amp=0.23, dur=2.4, pedal=True, pan=0.26, vel_bright=1.52, accent=acc, spread=0.02)
                sleep(d - 0.02 * 4)

            # Bars 35-36 (8 beats): Volcanic 32-note Cross-Series Cascade across all 4 fundamentals
            quad_cascade_freqs = [
                h(bf, p)
                for bf, p in [
                    (F_G, 18), (F_EB, 20), (F_C, 24), (F_AB, 28),
                    (F_G, 16), (F_EB, 19), (F_C, 22), (F_AB, 26),
                    (F_G, 15), (F_EB, 17), (F_C, 21), (F_AB, 24),
                    (F_G, 14), (F_EB, 16), (F_C, 19), (F_AB, 22),
                    (F_G, 12), (F_EB, 14), (F_C, 17), (F_AB, 20),
                    (F_G, 11), (F_EB, 13), (F_C, 16), (F_AB, 19),
                    (F_G, 9),  (F_EB, 11), (F_C, 13), (F_AB, 16),
                    (F_G, 8),  (F_EB, 9),  (F_C, 11), (F_AB, 12),
                ]
            ]
            harmonic_sweep(
                quad_cascade_freqs,
                step_dur=0.25,
                amp_start=0.20,
                amp_end=0.138,
                dur=1.6,
                pedal=True,
                pan_start=0.52,
                pan_end=-0.255,
                vel_bright_start=1.48,
                vel_bright_end=1.108,
                accent_every=4,
                accent_val=1.30,
                base_accent=0.96,
            )

            # Bars 37-40 (16 beats): CODA (Lento desolato) — Solitary F_C (32.70 Hz)
            # Bars 37-38 (8 beats): Cold, ghostly una-corda fragments of the tragic theme (partials 11, 13, 8, 7)
            for p, d, a in [(11, 2.5, 0.12), (13, 1.5, 0.11), (8, 2.0, 0.10), (7, 2.0, 0.09)]:
                piano_note([h(F_C, p), h(F_C, p * 2)], amp=a, dur=d, pedal=True, pan=0.25, vel_bright=0.78, accent=0.86)
                sleep(d)

            # Bars 39-40 (8 beats): Final dark C harmonic chord & solitary high overtone flash
            piano_note(
                h_chord(F_C, [4, 6, 8, 12, 16]),
                amp=0.17,
                dur=7.5,
                pedal=True,
                pan=0.20,
                vel_bright=1.15,
                accent=1.16,
                spread=0.05,
            )
            sleep(3.8)
            piano_note(h(F_C, 24), amp=0.07, dur=4.0, pedal=True, pan=0.45, vel_bright=0.72, accent=0.82)
            sleep(4.0)

        # ====================================================================
        # DAMPER PEDAL SYMPATHETIC RESONANCE THREAD (160 BEATS)
        # ====================================================================
        @in_thread(name="piano_pedal")
        def damper_pedal():
            # Section I (40 beats): Single Base Frequency F_C (aligned with _PEDAL_SPANS & dry syncopations)
            pedal_resonance_swell(F_C, [3, 4, 5, 6, 7, 8, 10, 12], amp=0.054, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_C, [3, 4, 6, 7, 8, 9, 11, 12, 16], amp=0.056, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_C, [3, 4, 6, 7, 8, 11, 13, 16], amp=0.058, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_C, [3, 4, 6, 8, 11, 12], amp=0.052, dur=1.5, pan=-0.12)
            sleep(0.5)  # Syncopated dry chord at beat 25.5
            pedal_resonance_swell(F_C, [3, 4, 6, 8, 11, 12], amp=0.054, dur=3.5, pan=-0.12)
            sleep(0.5)  # Syncopated dry chord at beat 29.5
            pedal_resonance_swell(F_C, [3, 4, 6, 8, 12, 16], amp=0.054, dur=2.0, pan=-0.12)
            pedal_resonance_swell(F_C, [3, 4, 6, 7, 8, 9, 11, 13, 16], amp=0.062, dur=8.0, pan=-0.12)

            # Section II (40 beats): F_AB (8b) -> martellato dry (4b) -> F_F (12b) -> F_G (8b) -> F_C (8b)
            pedal_resonance_swell(F_AB, [4, 5, 6, 7, 8, 10, 12, 16], amp=0.054, dur=8.0, pan=-0.15)
            sleep(4.0)  # Bar 13: dry Presto martellato lightning strikes!
            pedal_resonance_swell(F_F, [3, 4, 6, 7, 8, 9, 12, 16], amp=0.056, dur=6.0, pan=-0.12)
            pedal_resonance_swell(F_F, [3, 4, 6, 7, 8, 11, 13, 16], amp=0.060, dur=6.0, pan=-0.12)
            pedal_resonance_swell(F_G, [3, 4, 6, 7, 8, 9, 11, 14, 16], amp=0.058, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_C, [3, 4, 6, 7, 8, 10, 12, 14, 16], amp=0.062, dur=8.0, pan=-0.12)

            # Section III (32 beats): F_C + F_EB (16b) -> F_AB + F_C (16b)
            pedal_resonance_swell([F_C, F_EB], [3, 4, 5, 6, 8, 10], amp=0.046, dur=8.0, pan=-0.12)
            pedal_resonance_swell([F_C, F_EB], [3, 4, 5, 6, 8, 10, 12], amp=0.048, dur=8.0, pan=-0.12)
            pedal_resonance_swell([F_AB, F_C], [3, 4, 6, 7, 8, 10, 12], amp=0.056, dur=8.0, pan=-0.12)
            pedal_resonance_swell([F_AB, F_C], [3, 4, 6, 7, 8, 10, 12, 14], amp=0.060, dur=8.0, pan=-0.12)

            # Section IV (48 beats): 3-series (16b) -> 4-series (16b) -> Coda F_C (16b)
            pedal_resonance_swell([F_C, F_EB, F_G], [3, 4, 6, 8, 10, 12], amp=0.064, dur=8.0, pan=-0.12)
            pedal_resonance_swell([F_C, F_EB, F_G], [3, 4, 6, 8, 10, 12, 14], amp=0.066, dur=8.0, pan=-0.12)
            pedal_resonance_swell([F_AB, F_C, F_EB, F_G], [3, 4, 6, 8, 10, 12], amp=0.068, dur=8.0, pan=-0.12)
            pedal_resonance_swell([F_AB, F_C, F_EB, F_G], [3, 4, 6, 8, 10, 12, 16], amp=0.070, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_C, [3, 4, 6, 7, 8, 11, 12], amp=0.042, dur=8.0, pan=-0.12)
            pedal_resonance_swell(F_C, [3, 4, 6, 8, 12, 16], amp=0.044, dur=8.0, pan=-0.12)

        # ====================================================================
        # MASTER TIMELINE SECTIONS (40 Bars = 160 Beats @ 132 BPM = ~72.7s)
        # ====================================================================
        with section("I_tempestoso_single_c", bars=10):
            sleep(bars(10))

        with section("II_funebre_and_dramatic_shifts", bars=10):
            sleep(bars(10))

        with section("III_poly_nocturne_dual_series", bars=8):
            sleep(bars(8))

        with section("IV_cataclysm_quad_series_and_coda", bars=12):
            sleep(bars(12))
