"""
THE ELEVENTH HARMONIC
Movement V: Symbiosis — The Eleventh Harmonic (24-Partial Just Intonation) (19:30 – 25:30)

Duration: 6:00 (360.0 seconds | 120 bars at 80 BPM in 4/4)
Tonal & Spectral Architecture:
  - Section 1: awakening_of_the_sympathetic_canopy (Bars 1–40 | 00:00 – 02:00 | 120s)
      Oud and Ney step forward in the Center Clearing (PAN_ME_INNER = -0.22) singing
      "The Eleventh Song" (`THEME_ELEVENTH_JI`) in pure Just Intonation with Maqam-inflected
      ornaments (grace notes, mordents, and slides into the 11/8 11th Harmonic on Bar 6),
      interwoven with harmonic-series variations spotlighting partials 7, 11, and 13 of C.
      Western strings and French horn answer with warm JI counterpoint as the 64 Overhead
      Sympathetic Strings and Electromagnetic Fluid Piano lock into pure Just ratios.
  - Section 2: polymodal_convergence (Bars 41–100 | 02:00 – 05:00 | 180s)
      Six-Center Just Intonation Counterpoint across a 60-bar Dynamic Just Intonation cycle
      (10 bars per harmonic center: C -> G -> E -> F+ [11th Harmonic] -> D -> C).
      Opens (Bars 41–48) with a full-ensemble Just Intonation statement of "The Eleventh Song"
      (`THEME_CHORALE_JI` + `THEME_ELEVENTH_JI`), and culminates (Bars 91–100, 04:30–05:00) in
      the Suite Apotheosis: an ascending Tri-Polar spectral culmination transforming the 3-note
      11th-Harmonic Omen Cell into a multi-octave lock on the 11th Harmonic (359.73 Hz & 719.47 Hz).
  - Section 3: the_24_partial_horizon (Bars 101–120 | 05:00 – 06:00 | 60s)
      Bars 101–110 (30s): All ensembles, 8 voices, Fluid Piano, and the 64 overhead strings
      ascend into a towering 24-partial spectral chord on C1 (32.703 Hz) with the 11th
      Harmonic (359.73 Hz) shining at the heart of the arch.
      Bars 111–120 (30s): Human performers release their final breath at 05:30; only the
      64 physical strings of the overhead Sympathetic Canopy vibrate across partials 1..24,
      slowly decaying over 30 seconds into resonant silence.
"""

import os
import sys
from contextlib import contextmanager

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from monochord import *
from palette import *
from palette import _dry_send_override, play_kamancheh_rebodied

OUTPUT_WAV = os.path.abspath(os.path.join(os.path.dirname(__file__), "render", "mvt5_symbiosis.wav"))

# Warm Sympathetic Canopy & Fluid Piano wrappers:
# Damps upper-harmonic additive fizz above ~1.05-1.35 kHz so the 64 overhead strings
# and electromagnetic piano glow with warm golden fundamentals rather than 4-10 kHz glare.
_orig_play_sympathetic_canopy = play_sympathetic_canopy
_orig_play_fluid_piano_sustained = play_fluid_piano_sustained
_orig_play_fluid_piano = play_fluid_piano


_orig_play_sheng = play_sheng


def play_sheng(notes, dur=3.0, amp=0.10, pan=PAN_EAST_OUTER, **kwargs):
    kwargs.setdefault("cutoff", 4800)
    return _orig_play_sheng(notes, dur=dur, amp=amp, pan=pan, **kwargs)


def play_sympathetic_canopy(note_or_midi, dur=5.0, amp=0.07, pan=0.0, detune_cents=0.0, **kwargs):
    kwargs.setdefault("partials", (1.0, 0.52, 0.28, 0.15, 0.08, 0.04))
    kwargs.setdefault("cutoff", 3600)
    return _orig_play_sympathetic_canopy(
        note_or_midi,
        dur=dur,
        amp=amp * 0.88,
        pan=pan,
        detune_cents=detune_cents,
        **kwargs,
    )


def play_fluid_piano_sustained(note_or_notes, dur=4.0, amp=0.08, pan=-0.08, edge=0.0, **kwargs):
    edge = max(0.0, min(1.0, float(edge)))
    kwargs.setdefault("cutoff", 1850.0 + 2400.0 * edge)
    if edge > 0.05:
        kwargs.setdefault(
            "partials",
            (
                1.0,
                0.45 + 0.16 * edge,
                0.20 + 0.14 * edge,
                0.08 + 0.10 * edge,
                0.06 * edge,
            ),
        )
    return _orig_play_fluid_piano_sustained(
        note_or_notes,
        dur=dur * (1.0 + 0.45 * edge),
        amp=amp * 0.88,
        pan=pan,
        **kwargs,
    )


def play_fluid_piano(note_or_notes, dur=1.5, amp=0.09, brightness=0.5, pan=-0.08, edge=0.0, **kwargs):
    edge = max(0.0, min(1.0, float(edge)))
    base_bright = min(0.52, float(brightness))
    eff_bright = min(0.88, base_bright + 0.34 * edge)
    kwargs.setdefault("cutoff", 2100.0 + 3700.0 * edge)
    if edge > 0.05:
        kwargs.setdefault("cutoff_peak", 3400.0 + 4800.0 * edge)
        kwargs.setdefault("cutoff_decay", 0.30 + 0.35 * edge)
        kwargs.setdefault("res", 0.20 * edge)
        kwargs.setdefault("noise", 0.07 * edge)
        kwargs.setdefault("noise_cutoff", 5200.0)
        kwargs.setdefault("decay", 0.22 + 0.50 * edge)
        kwargs.setdefault("sustain_level", max(0.55, 1.0 - 0.30 * edge))
        kwargs.setdefault("sustain", max(0.0, dur * (0.45 + 0.30 * edge)))
        kwargs.setdefault("release", max(0.35, dur * (0.75 + 1.65 * edge)))
    res = _orig_play_fluid_piano(
        note_or_notes,
        dur=dur,
        amp=amp * 0.90,
        brightness=eff_bright,
        pan=pan,
        **kwargs,
    )
    if edge > 0.12:
        play(
            note_or_notes,
            synth="fm",
            mod_ratio=2.0,
            mod_index=0.55 + 0.75 * edge,
            mod_index_peak=2.0 + 1.5 * edge,
            mod_decay=0.16 + 0.14 * edge,
            attack=0.003,
            decay=0.30 + 0.45 * edge,
            sustain=max(0.0, dur * 0.35 * edge),
            sustain_level=0.28,
            release=max(0.45, dur * (0.95 + 1.35 * edge)),
            cutoff=3200.0 + 3600.0 * edge,
            detune_cents=kwargs.get("detune_cents", 0.0),
            amp=amp * 0.16 * edge,
            pan=pan,
        )
    return res


def _play_c1_fundamental_pillar(dur=5.2, amp_c1=0.092, amp_c2=0.022):
    """
    Pure phase-locked C1 (32.703 Hz) spectral/organ fundamental pillar (20-60 Hz band)
    with seamless overlapping cosine-like envelope and zero synthetic 60-250 Hz mud.
    """
    att = min(0.85, dur * 0.22)
    sus = max(0.0, dur * 0.56)
    rel = max(0.95, dur * 0.36)
    with _dry_send_override(0.0):
        play_hz(
            float(C1_HZ),
            synth="sine",
            attack=att,
            sustain=sus,
            release=rel,
            amp=amp_c1,
            pan=0.0,
            send=0.0,
        )
        if amp_c2 > 0.0:
            play_hz(
                float(C2_HZ),
                synth="sine",
                attack=att * 1.15,
                sustain=sus * 0.90,
                release=rel,
                amp=amp_c2,
                pan=0.0,
                send=0.0,
            )


def _play_warm_bass_body(f0_hz, dur=3.6, amp=0.12):
    """
    Warm mono-centered 65-200 Hz acoustic bass body reinforcement (60-250 Hz band)
    that complements `play_sub_weight` (20-60 Hz band) without folding below 52 Hz.
    """
    att = min(0.06, dur * 0.14)
    sus = max(0.0, dur * 0.62)
    rel = max(0.18, dur * 0.28)
    play_hz(
        float(f0_hz),
        synth="triangle",
        attack=att,
        sustain=sus,
        release=rel,
        cutoff=175.0,
        amp=amp,
        pan=0.0,
        send=0.0,
    )
    play_hz(
        float(f0_hz) * 2.0,
        synth="sine",
        attack=att * 1.2,
        sustain=sus * 0.9,
        release=rel,
        cutoff=220.0,
        amp=amp * 0.48,
        pan=0.0,
        send=0.0,
    )


# ============================================================================
# HARMONIC MODULATION CYCLE & HELPER PITCH TABLES
# ============================================================================

# Six 10-bar (40-beat) Just Intonation centers for Section 2 (Bars 41-100)
MODULATION_CENTERS = [
    ("C",        C2_HZ * 1.0,          3, 2),   # Bars 41-50: C  (65.406 Hz) -> pivot 3:2 to G
    ("G",        C2_HZ * (3.0 / 2.0),  5, 6),   # Bars 51-60: G  (98.109 Hz) -> pivot 5:6 to E
    ("E",        C2_HZ * (5.0 / 4.0),  11, 10), # Bars 61-70: E  (81.758 Hz) -> pivot 11:10 to F+
    ("F_plus",   C2_HZ * (11.0 / 8.0), 9, 11),  # Bars 71-80: F+ (89.933 Hz, 11th Harmonic!) -> pivot 9:11 to D
    ("D",        C2_HZ * (9.0 / 8.0),  7, 4),   # Bars 81-90: D  (73.582 Hz) -> septimal pivot to C
    ("C_return", C2_HZ * 1.0,          11, 8),  # Bars 91-100: C (65.406 Hz) -> 11:8 keystone bridge to C1 horizon
]

# Balanced macro dynamic progression across the 6 centers of Section 2 (Bars 41-100):
# Keeps Center 5 ("C_return", Bars 91-100, 04:30-05:00) at an unforced, natural dynamic
# level alongside the preceding centers so the composition speaks for itself.
CENTER_DYN_SCALES = (0.64, 0.75, 0.82, 0.88, 0.76, 1.02)


def _s2_arc_scale(c_idx, beat_in_center=0.0):
    """Macro-dynamic breathing across Section 2: gentle opening chorale & Bars 85-90 pre-Apotheosis build."""
    if c_idx == 0:
        return 0.80 + 0.08 * min(1.0, float(beat_in_center) / 32.0)
    if c_idx == 1:
        return 0.88
    if c_idx == 4:
        if beat_in_center >= 32.0:
            return 1.16  # Bars 89-90 (04:24-04:30): surging ensemble drive into the 04:30 Apotheosis
        if beat_in_center >= 24.0:
            return 1.08  # Bars 87-88 (04:18-04:24): already strong & rising even while low brass holds back
        if beat_in_center >= 16.0:
            return 0.98  # Bars 85-86 (04:12-04:18): emerging from meditation wave
        return 0.86
    return 1.0

# Slow wave envelopes between the Fluid Piano and the other elements in the meditation
# passages leading up to the 04:30 climax (0.0 = ensemble foreground, 1.0 = Fluid Piano
# comes to the fore with added edge & decay while other elements recede).
_S1_PIANO_WAVE_WINDOWS = (
    0.00, 0.00, 0.00, 0.00,  # Bars 1-8   (00:00-00:24): Opening Oud & Ney theme
    0.18, 0.55, 0.90, 0.98,  # Bars 9-16  (00:24-00:48): Meditation Wave A rises & crests
    0.72, 0.32, 0.06, 0.00,  # Bars 17-24 (00:48-01:12): Wave A ebbs back to ensemble
    0.00, 0.00, 0.00, 0.00,  # Bars 25-32 (01:12-01:36): Theme restatement with Strings & Voices
    0.38, 0.82, 0.68, 0.22,  # Bars 33-40 (01:36-02:00): Meditation Wave B before Section 2
)

_S2_PIANO_WAVE_WINDOWS = (
    (0.00, 0.00, 0.00, 0.00, 0.45),  # Center 0 (C,  02:00-02:30): Chorale -> Wave 1 rise
    (0.88, 1.00, 0.68, 0.22, 0.00),  # Center 1 (G,  02:30-03:00): Wave 1 crest & ebb
    (0.00, 0.46, 0.92, 1.00, 0.62),  # Center 2 (E,  03:00-03:30): Wave 2 rise & crest
    (0.18, 0.00, 0.00, 0.46, 0.88),  # Center 3 (F+, 03:30-04:00): Ensemble bloom -> Wave 3 rise
    (1.00, 0.82, 0.42, 0.12, 0.00),  # Center 4 (D,  04:00-04:30): Wave 3 crest -> equilibrium
    (0.16, 0.16, 0.20, 0.16, 0.12),  # Center 5 (C,  04:30-05:00): Balanced culmination
)


def _s1_wave_factors(beat_s1):
    """Return (piano_mult, other_mult, bed_mult, piano_edge) at `beat_s1` (0..160)."""
    pos = max(0.0, min(19.999, float(beat_s1) / 8.0))
    idx = int(pos)
    frac = pos - idx
    w0 = _S1_PIANO_WAVE_WINDOWS[idx]
    w1 = _S1_PIANO_WAVE_WINDOWS[min(19, idx + 1)]
    focus = w0 + (w1 - w0) * frac
    return (
        1.0 + 0.36 * focus,
        1.0 - 0.48 * focus,
        1.0 - 0.38 * focus,
        focus,
    )


def _s2_wave_factors(c_idx, beat_in_center=0.0):
    """Return (piano_mult, other_mult, bed_mult, piano_edge) for Section 2 center `c_idx`."""
    flat = [w for row in _S2_PIANO_WAVE_WINDOWS for w in row]
    abs_win_pos = max(0.0, min(29.999, c_idx * 5.0 + float(beat_in_center) / 8.0))
    idx = int(abs_win_pos)
    frac = abs_win_pos - idx
    w0 = flat[idx]
    w1 = flat[min(29, idx + 1)]
    focus = w0 + (w1 - w0) * frac
    if c_idx == 5:
        return (1.0 + 0.10 * focus, 1.0, 1.0, focus)
    return (
        1.0 + 0.38 * focus,
        1.0 - 0.52 * focus,
        1.0 - 0.42 * focus,
        focus,
    )


def p_midi(f0_hz, partial_n):
    """Shortcut for fractional MIDI pitch of the n-th harmonic of `f0_hz`."""
    return harmonic_midi(f0_hz, partial_n)


def r_midi(f0_hz, num, den=1.0):
    """Shortcut for fractional MIDI pitch of Just ratio `f0_hz * (num / den)`."""
    return ratio_to_midi(f0_hz, num, den)


# Ornamented Middle Eastern phrases of "The Eleventh Song" (THEME_ELEVENTH_JI over C4_HZ):
# Format: (midi_pitch, dur_beats, ornament_kind, aux_midi_pitch)
# Phrase 1 (Antecedent, Bars 1-4 = 16.0 beats) & Phrase 2 (Consequent, Bars 5-8 = 16.0 beats,
# climaxing on 11/8 = 359.733 Hz in Bar 6 for 3.0 beats).
_THEME_ME_ANTECEDENT = [
    # Bar 1 (4.0 beats): C4 (1/1) -> D4 (9/8) -> E4 (5/4)
    (r_midi(C4_HZ, 1, 1),  1.5, "none",       r_midi(C4_HZ, 9, 8)),
    (r_midi(C4_HZ, 9, 8),  0.5, "none",       r_midi(C4_HZ, 5, 4)),
    (r_midi(C4_HZ, 5, 4),  2.0, "mordent",    r_midi(C4_HZ, 11, 8)),
    # Bar 2 (4.0 beats): G4 (3/2) -> A4 (5/3) -> G4 (3/2)
    (r_midi(C4_HZ, 3, 2),  1.5, "slide_up",   r_midi(C4_HZ, 5, 4)),
    (r_midi(C4_HZ, 5, 3),  0.5, "none",       r_midi(C4_HZ, 3, 2)),
    (r_midi(C4_HZ, 3, 2),  2.0, "grace",      r_midi(C4_HZ, 5, 3)),
    # Bar 3 (4.0 beats): A4 (5/3) -> C5 (2/1) -> B4 (15/8) -> A4 (5/3)
    (r_midi(C4_HZ, 5, 3),  1.5, "slide_up",   r_midi(C4_HZ, 3, 2)),
    (r_midi(C4_HZ, 2, 1),  0.5, "none",       r_midi(C4_HZ, 15, 8)),
    (r_midi(C4_HZ, 15, 8), 1.0, "grace",      r_midi(C4_HZ, 2, 1)),
    (r_midi(C4_HZ, 5, 3),  1.0, "none",       r_midi(C4_HZ, 3, 2)),
    # Bar 4 (4.0 beats): G4 (3/2) half-cadence -> E4 (5/4) pickup
    (r_midi(C4_HZ, 3, 2),  3.0, "mordent",    r_midi(C4_HZ, 5, 3)),
    (r_midi(C4_HZ, 5, 4),  1.0, "none",       r_midi(C4_HZ, 9, 8)),
]

_THEME_ME_CONSEQUENT = [
    # Bar 5 (4.0 beats): G4 (3/2) -> C5 (2/1) -> D5 (9/4) -> A4 (5/3)
    (r_midi(C4_HZ, 3, 2),  1.0, "none",       r_midi(C4_HZ, 5, 4)),
    (r_midi(C4_HZ, 2, 1),  1.5, "slide_up",   r_midi(C4_HZ, 7, 4)),
    (r_midi(C4_HZ, 9, 4),  0.5, "none",       r_midi(C4_HZ, 2, 1)),
    (r_midi(C4_HZ, 5, 3),  1.0, "grace",      r_midi(C4_HZ, 7, 4)),
    # Bar 6 (4.0 beats): THE CLIMAX — 11th Harmonic (11/8, 359.73 Hz) resolving to G4 (3/2)
    (r_midi(C4_HZ, 11, 8), 3.0, "slide_up",   r_midi(C4_HZ, 5, 4)),
    (r_midi(C4_HZ, 3, 2),  1.0, "none",       r_midi(C4_HZ, 11, 8)),
    # Bar 7 (4.0 beats): Stepwise JI descent E4 (5/4) -> D4 (9/8) -> E4 (5/4) -> D4 (9/8)
    (r_midi(C4_HZ, 5, 4),  1.5, "mordent",    r_midi(C4_HZ, 11, 8)),
    (r_midi(C4_HZ, 9, 8),  0.5, "none",       r_midi(C4_HZ, 5, 4)),
    (r_midi(C4_HZ, 5, 4),  1.0, "grace",      r_midi(C4_HZ, 3, 2)),
    (r_midi(C4_HZ, 9, 8),  1.0, "slide_down", r_midi(C4_HZ, 5, 4)),
    # Bar 8 (4.0 beats): Final luminous tonic resolution on C4 (1/1)
    (r_midi(C4_HZ, 1, 1),  4.0, "none",       r_midi(C4_HZ, 9, 8)),
]


def _play_kamancheh_04(
    note,
    dur: float = 1.5,
    amp: float = 0.20,
    pan: float = PAN_ME_OUTER,
    trim: float = 0.891,
    **kwargs,
) -> None:
    """Rebodied Persian Kamancheh (`kamancheh_rebodied` + octave overtone sheen + post-slide tahrir)."""
    kw = dict(kwargs)
    kw.setdefault("gritty", True)
    dry_s = None if "send" in kw else 0.08
    play_kamancheh_rebodied(note, dur=dur, amp=amp, pan=pan, trim=trim, dry_send=dry_s, **kw)


def _play_ornamented_me_theme_phrase(phrase_spec, with_kamancheh=False, amp_scale=0.92):
    """
    Play an ornamented 16-beat phrase of `THEME_ELEVENTH_JI` on Oud, Ney (and optional Kamancheh)
    with idiomatic grace notes, mordents, and microtonal slides.
    """
    peak_11th = r_midi(C4_HZ, 11, 8)
    for pitch, dur_b, orn, aux_p in phrase_spec:
        is_11th = abs(pitch - peak_11th) < 0.05
        boost = (1.06 if is_11th else 1.0) * amp_scale
        oud_boost = boost * 0.78
        ney_boost = boost * 1.50
        if orn == "grace" and dur_b >= 1.0:
            play_oud(aux_p, dur=0.25, amp=0.095 * oud_boost, pan=PAN_ME_INNER)
            sleep(0.25)
            play_oud(pitch, dur=dur_b - 0.25, amp=0.124 * oud_boost, pan=PAN_ME_INNER)
            play_ney(pitch, dur=dur_b - 0.25, amp=0.108 * ney_boost, pan=PAN_ME_INNER - 0.05)
            sleep(dur_b - 0.25)
        elif orn == "mordent" and dur_b >= 1.5:
            play_oud(pitch, dur=0.25, amp=0.116 * oud_boost, pan=PAN_ME_INNER)
            sleep(0.25)
            play_oud(aux_p, dur=0.25, amp=0.096 * oud_boost, pan=PAN_ME_INNER)
            sleep(0.25)
            play_oud(pitch, dur=dur_b - 0.5, amp=0.126 * oud_boost, pan=PAN_ME_INNER)
            play_ney(pitch, dur=dur_b - 0.5, amp=0.112 * ney_boost, pan=PAN_ME_INNER - 0.05)
            if with_kamancheh and dur_b >= 2.0:
                _play_kamancheh_04(pitch, dur=dur_b - 0.5, amp=0.082 * amp_scale, pan=PAN_ME_INNER - 0.12)
            sleep(dur_b - 0.5)
        elif orn == "slide_up":
            play_oud(aux_p, target_note=pitch, slide_dur=min(0.55, dur_b * 0.35), dur=dur_b, amp=0.124 * oud_boost, pan=PAN_ME_INNER)
            play_ney(aux_p, target_note=pitch, slide_dur=min(0.65, dur_b * 0.40), dur=dur_b, amp=0.112 * ney_boost, pan=PAN_ME_INNER - 0.05)
            if with_kamancheh or is_11th:
                _play_kamancheh_04(pitch, dur=dur_b, amp=0.082 * amp_scale, pan=PAN_ME_INNER - 0.12)
            sleep(dur_b)
        elif orn == "slide_down":
            play_oud(aux_p, target_note=pitch, slide_dur=min(0.55, dur_b * 0.35), dur=dur_b, amp=0.118 * oud_boost, pan=PAN_ME_INNER)
            play_ney(pitch, dur=dur_b, amp=0.108 * ney_boost, pan=PAN_ME_INNER - 0.05)
            sleep(dur_b)
        else:
            play_oud(pitch, dur=dur_b, amp=0.118 * oud_boost, pan=PAN_ME_INNER)
            play_ney(pitch, dur=dur_b, amp=0.106 * ney_boost, pan=PAN_ME_INNER - 0.05)
            if with_kamancheh and dur_b >= 2.0:
                _play_kamancheh_04(pitch, dur=dur_b, amp=0.080 * amp_scale, pan=PAN_ME_INNER - 0.12)
            sleep(dur_b)


def _play_me_trio_theme_note(midi_pitch, dur=1.0, amp=0.10, pan=PAN_ME_INNER, **kwargs):
    """
    Callback for `play_theme(..., version="ji")`: triggers Oud, Ney, and Kamancheh
    in heterophonic Just Intonation with an expressive slide into the Bar 6 11th harmonic.
    """
    peak_11th = r_midi(C4_HZ, 11, 8)
    is_11th = abs(float(midi_pitch) - peak_11th) < 0.05
    if is_11th and dur >= 2.0:
        from_p = r_midi(C4_HZ, 5, 4)
        play_oud(from_p, target_note=midi_pitch, slide_dur=0.55, dur=dur, amp=amp, pan=pan, detune_cents=-1.4)
        play_ney(from_p, target_note=midi_pitch, slide_dur=0.65, dur=dur * 0.96, amp=amp * 0.90, pan=pan - 0.06, detune_cents=1.6)
        _play_kamancheh_04(midi_pitch, dur=dur, amp=amp * 0.72, pan=pan - 0.12, detune_cents=-1.8)
    else:
        play_oud(midi_pitch, dur=dur, amp=amp * 0.98, pan=pan, detune_cents=-1.4)
        play_ney(midi_pitch, dur=dur * 0.95, amp=amp * 0.96, pan=pan - 0.06, detune_cents=1.6)
        if dur >= 1.5:
            _play_kamancheh_04(midi_pitch, dur=dur, amp=amp * 0.76, pan=pan - 0.12, detune_cents=-1.8)


def _play_sheng_bloom(notes, dur=3.0, amp=0.10, pan=PAN_EAST_OUTER, step_b=0.024, **kwargs):
    """Arpeggiate Sheng mouth-organ pipes across `step_b` beats (18ms) and return total beat offset spent."""
    if not isinstance(notes, (list, tuple)) or len(notes) <= 1:
        play_sheng(notes, dur=dur, amp=amp, pan=pan, **kwargs)
        return 0.0
    pipe_scale = len(notes) ** 0.65
    per_pipe_amp = float(amp) / pipe_scale
    spent = 0.0
    for idx_n, n_val in enumerate(notes):
        p_off = -0.04 + 0.08 * (idx_n / max(1, len(notes) - 1))
        play_sheng(n_val, dur=max(0.4, dur - spent), amp=per_pipe_amp, pan=max(-1.0, min(1.0, pan + p_off)), **kwargs)
        if idx_n + 1 < len(notes):
            sleep(step_b)
            spent += step_b
    return spent


def _play_me_theme_staggered(amp=0.086, pan=PAN_ME_INNER):
    """32.0-beat Just Intonation statement of `THEME_ELEVENTH_JI` with natural plectrum->reed->bow bloom."""
    peak_11th = r_midi(C4_HZ, 11, 8)
    weights = [w for (_, _, _, _, _, _, _, _, w) in THEME_ELEVENTH_SPEC]
    for (midi_pitch, dur_b), weight in zip(THEME_ELEVENTH_JI, weights):
        dur = float(dur_b)
        n_amp = float(amp) * float(weight)
        is_11th = abs(float(midi_pitch) - peak_11th) < 0.05
        if is_11th and dur >= 2.0:
            from_p = r_midi(C4_HZ, 5, 4)
            play_oud(from_p, target_note=midi_pitch, slide_dur=0.55, dur=dur, amp=n_amp, pan=pan, detune_cents=-1.4)
            sleep(0.026)
            play_ney(from_p, target_note=midi_pitch, slide_dur=0.65, dur=(dur - 0.026) * 0.96, amp=n_amp * 0.90, pan=pan - 0.06, detune_cents=1.6)
            sleep(0.026)
            _play_kamancheh_04(midi_pitch, dur=dur - 0.052, amp=n_amp * 0.72, pan=pan - 0.12, detune_cents=-1.8)
            sleep(dur - 0.052)
        else:
            play_oud(midi_pitch, dur=dur, amp=n_amp * 0.98, pan=pan, detune_cents=-1.4)
            sleep(0.024)
            play_ney(midi_pitch, dur=(dur - 0.024) * 0.95, amp=n_amp * 0.96, pan=pan - 0.06, detune_cents=1.6)
            used = 0.024
            if dur >= 1.5:
                sleep(0.024)
                _play_kamancheh_04(midi_pitch, dur=dur - 0.048, amp=n_amp * 0.76, pan=pan - 0.12, detune_cents=-1.8)
                used = 0.048
            sleep(dur - used)


def _play_chorale_ji_staggered(amp=0.052, pans=(-0.18, 0.12, -0.10, 0.22)):
    """32.0-beat 4-part Just Intonation Chorale rolling bottom-up (Cello/Tbn -> Horn -> Viola -> Violin)."""
    weights = [w for (_, _, _, _, _, _, _, _, w) in THEME_ELEVENTH_SPEC]
    voice_amp_scales = (1.12, 0.90, 0.88, 1.02)
    # Order bottom-up: Bass (idx 3), Tenor/Horn (idx 2), Alto/Viola (idx 1), Soprano/Violin (idx 0)
    order = (
        (3, _play_cello_trombone_chorale_bass, 0.018),
        (2, play_french_horn, 0.020),
        (1, play_viola, 0.018),
        (0, play_violin, 0.0),
    )
    for chord_tuple, weight in zip(THEME_CHORALE_JI, weights):
        dur = float(chord_tuple[-1])
        pitches = chord_tuple[:-1]
        sleep(0.014)  # Slight 10ms ensemble breath after percussion/oud downbeat
        spent = 0.014
        for v_idx, fn, step_after in order:
            midi_p = to_midi(pitches[v_idx])
            v_amp = float(amp) * float(weight) * voice_amp_scales[v_idx]
            if v_idx == 3:
                play_cello(midi_p, dur=max(0.25, dur - spent), amp=v_amp * 1.24, pan=pans[3], detune_cents=1.4)
                if dur >= 3.0:
                    sleep(0.016)
                    spent += 0.016
                    play_bass_trombone(float(midi_p), dur=max(0.25, (dur - spent) * 0.96), amp=v_amp * 0.92, pan=-0.06, detune_cents=-1.4)
            else:
                fn(midi_p, dur=max(0.25, dur - spent), amp=v_amp, pan=pans[v_idx])
            if step_after > 0.0:
                sleep(step_after)
                spent += step_after
        sleep(dur - spent)


def _play_cello_trombone_chorale_bass(midi_pitch, dur=1.0, amp=0.064, pan=0.08, **kwargs):
    """
    4th-voice bass callback for `play_theme_chorale(..., version="ji")` in Section 2:
    bows Cello solo across lyrical phrases and reserves Bass Trombone for Bar 6 (11/8) & Bar 8 pillars.
    """
    play_cello(midi_pitch, dur=dur, amp=amp * 1.24, pan=pan, detune_cents=1.4)
    if dur >= 3.0:
        play_bass_trombone(float(midi_pitch), dur=dur * 0.96, amp=amp * 0.92, pan=-0.06, detune_cents=-1.4)


@contextmanager
def _mvt5_master_and_hall():
    """
    Multi-stage Master Bus (dual-stage hall bus send=0.14 + staggered 3-band EQs +
    transparent soft-clippers).
    """
    with hall_bus(send=0.14):
        with fx("distortion", distort=0.06, mix=0.92, amp=1.36):
            with fx(
                "eq",
                low_shelf=4.1,
                mid_gain=-2.4,
                high_shelf=-2.4,
                low_freq=235.0,
                high_freq=750.0,
                amp=1.12,
            ):
                with fx(
                    "eq",
                    low_shelf=0.0,
                    mid_gain=0.0,
                    high_shelf=4.6,
                    low_freq=60.0,
                    high_freq=5000.0,
                    amp=1.0,
                ):
                    with modern_master_bus(
                        sub_db=0.0,
                        mud_db=-0.2,
                        air_db=1.2,
                        sub_hz="60hz",
                        air_hz=8400.0,
                    ):
                        with fx("distortion", distort=0.05, mix=0.88, amp=1.74):
                            yield


@contextmanager
def _canopy_sidechain_groove():
    """Sidechain-ducked sympathetic canopy bed triggered by Taiko pulses + human micro-groove."""
    with sidechain_bed_bus(
        trigger="taiko",
        amount=0.58,
        duck_db=-10.5,
        attack=0.015,
        release=0.28,
    ):
        with groove(jitter=0.022, humanize_amp=0.05):
            yield


# ============================================================================
# MAIN TRACK RENDER, MULTI-STAGE MASTER BUS & SHARED HALL BUS
# ============================================================================

with run_track(
    output_wav=OUTPUT_WAV,
    play_after=False,
    length=bars(120),
    tail="fade",
):
    use_bpm(80)

    with _mvt5_master_and_hall():

        # ====================================================================
        # THREAD 1: THE 64-STRING OVERHEAD SYMPATHETIC CANOPY
        # ====================================================================
        @in_thread(name="sympathetic_canopy")
        def sympathetic_canopy_thread():
            with _canopy_sidechain_groove():
                # ----------------------------------------------------------------
                # SECTION 1: Awakening of the Sympathetic Canopy (Bars 1-40 | 160 beats)
                # The AI Neural Spectral Mediator listens to the Oud & Ney and
                # excites matching upper harmonics (7, 8, 9, 10, 11, 12, 13, 14, 16)
                # overhead across the 64 motorized strings.
                # ----------------------------------------------------------------
                canopy_sets_s1 = [
                    (4, 8, 11, 12),
                    (6, 7, 11, 14),
                    (5, 8, 11, 13),
                    (4, 7, 9, 11, 16),
                    (6, 8, 11, 13, 14),
                    (5, 7, 10, 11, 12),
                    (4, 8, 9, 11, 13, 16),
                    (6, 7, 11, 12, 14, 16),
                    (4, 5, 8, 11, 13, 15),
                    (4, 6, 7, 8, 11, 12, 14, 16),
                ]
                with crescendo(0.34, 0.90, beats=160, curve="cosine"):
                    for idx, partial_group in enumerate(canopy_sets_s1):
                        # Each iteration = 4 bars = 16 beats (10 * 16 = 160 beats)
                        _, _, bed_w0, _ = _s1_wave_factors(idx * 16.0)
                        _, _, bed_w1, _ = _s1_wave_factors(idx * 16.0 + 8.0)
                        s1_ch_scale = 1.0 if idx == 0 else (0.46 + 0.24 * ((idx - 1) / 8.0))
                        eff_group = [p for p in partial_group if p != 4] if (1 <= idx <= 6) else partial_group
                        n_strings = len(eff_group)
                        ai_lag = 0.08 if idx == 9 else 0.0
                        if ai_lag > 0.0:
                            sleep(ai_lag)
                        for i, p in enumerate(eff_group):
                            pan_pos = -0.86 + (1.72 * i / max(1, n_strings - 1))
                            shimmer = 1.6 if (i % 2 == 0) else -1.6
                            play_sympathetic_canopy(
                                p_midi(C2_HZ, p),
                                dur=12.0,
                                amp=0.056 * bed_w0 * s1_ch_scale,
                                pan=pan_pos,
                                detune_cents=shimmer,
                            )
                            sleep(0.03)
                        sleep(8.0 - ai_lag - 0.03 * n_strings)
                        if 1 <= idx <= 5:
                            # Chamber transparency in Bars 5-24: save mid-phrase halo until Bar 25 bloom
                            sleep(8.0)
                        else:
                            # Mid-phrase sympathetic halo on the 11th, 13th, and 7th partials
                            for i, (num, den, pan_pos) in enumerate([
                                (11, 4, -0.72),
                                (13, 4, 0.72),
                                (7, 2, -0.48),
                                (11, 2, 0.48),
                            ]):
                                play_sympathetic_canopy(
                                    r_midi(C2_HZ, num, den),
                                    dur=6.4,
                                    amp=0.048 * bed_w1 * s1_ch_scale,
                                    pan=pan_pos,
                                    detune_cents=2.1 if (i % 2 == 0) else -2.1,
                                )
                                sleep(0.03)
                            sleep(7.88)

                # ----------------------------------------------------------------
                # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
                # Recalibrates overhead sympathetic strings across the 6 Just centers
                # with +-1.5 to +-2.5 cents constructive breathing shimmer.
                # ----------------------------------------------------------------
                for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                    c_scale = CENTER_DYN_SCALES[c_idx]
                    # 10 bars = 40 beats per center (5 windows of 8 beats)
                    for win in range(5):
                        _, _, bed_mult, _ = _s2_wave_factors(c_idx, win * 8.0)
                        is_last_s2_win = (c_idx == 5 and win == 4)
                        win_dur = 5.2 if is_last_s2_win else 6.6
                        if c_idx == 5:
                            w_arc = (0.86, 0.90, 0.92, 0.88, 0.84)[win]
                            selected = [
                                [8, 9, 11, 12, 16],
                                [9, 11, 13, 14, 16],
                                [8, 11, 12, 16, 22],
                                [9, 11, 12, 14, 16],
                                [8, 9, 11, 12, 16],
                            ][win]
                        else:
                            w_arc = bed_mult * _s2_arc_scale(c_idx, win * 8.0)
                            partials = [8, 9, 10, 11, 12, 13, 14, 16]
                            selected = partials[win % 2 :: 2]  # 4 upper partials per 2-bar window
                        sleep(0.08)
                        can_spent = 0.08
                        for i, p in enumerate(selected):
                            pan_pos = -0.88 + (1.76 * i / max(1, len(selected) - 1))
                            det = 1.8 if ((i + win) % 2 == 0) else -2.2
                            p_boost = 1.05 if (c_idx == 5 and p == 11) else 1.0
                            play_sympathetic_canopy(
                                p_midi(f0, p),
                                dur=win_dur,
                                amp=0.038 * c_scale * w_arc * p_boost,
                                pan=pan_pos,
                                detune_cents=det,
                            )
                            sleep(0.038)
                            can_spent += 0.038
                        # On window 4 (bars 9-10 of center), pre-illuminate the upper pivot ratio
                        if win == 4 or (c_idx == 5 and win == 2):
                            play_sympathetic_canopy(
                                r_midi(f0, 11, 1) if c_idx == 5 else r_midi(f0, piv_num * 8, piv_den),
                                dur=win_dur,
                                amp=0.038 * c_scale * w_arc,
                                pan=-0.54 if (c_idx % 2 == 0) else 0.54,
                                detune_cents=1.5,
                            )
                            sleep(0.038)
                            can_spent += 0.038
                        sleep(8.0 - can_spent)

                # ----------------------------------------------------------------
                # SECTION 3A: The 24-Partial Horizon — Full Tutti Arch (Bars 101-110 | 40 beats = 30s)
                # The resonant partials of C1 (32.703 Hz) illuminated across the overhead dome
                # in two staggered 5-beat groups per 10-beat wave so the horizon sustains
                # seamlessly without 7.5s dips or simultaneous onset spikes.
                # ----------------------------------------------------------------
                horizon_waves_24 = [
                    ([2, 4, 6, 8, 10, 11, 14, 16], [3, 5, 7, 9, 11, 12, 13, 15]),
                    ([2, 4, 6, 8, 11, 14, 16, 18, 20], [3, 5, 7, 9, 11, 12, 13, 17, 19]),
                    ([2, 4, 6, 8, 10, 11, 14, 16, 18, 20, 22, 24], [3, 5, 7, 9, 11, 12, 13, 15, 17, 19, 21, 23]),
                    ([6, 8, 10, 11, 14, 16, 20, 22], [7, 9, 11, 12, 13, 18, 22, 24]),
                ]
                for wave in range(4):
                    wave_groups = horizon_waves_24[wave]
                    for sub_idx, p_group in enumerate(wave_groups):
                        is_last_sub = (wave == 3 and sub_idx == 1)
                        w_dur = 5.6 if is_last_sub else 7.2
                        w_att = 1.3 if is_last_sub else 1.6
                        w_sus = 2.6 if is_last_sub else 4.2
                        w_rel = 1.9 if is_last_sub else 2.6
                        sleep(0.07)
                        s3_spent = 0.07
                        for p in p_group:
                            pan_pos = -0.90 + (1.80 * ((p * 7 + wave * 2 + sub_idx) % 24) / 23.0)
                            shimmer = 1.7 if ((p + sub_idx) % 2 == 0) else -1.9
                            weight = 1.45 if p in (11, 22) else (1.18 if p in (7, 13, 14, 19, 23) else 0.80)
                            reg_scale = 0.40 if p <= 4 else (0.86 if p <= 16 else (0.78 if p == 22 else 0.58))
                            play_sympathetic_canopy(
                                p_midi(C1_HZ, p),
                                dur=w_dur,
                                attack=w_att,
                                sustain=w_sus,
                                release=w_rel,
                                amp=0.032 * weight * reg_scale,
                                pan=pan_pos,
                                detune_cents=shimmer,
                                cutoff=9200,
                                vibrato_depth=0.0,  # no vibrato: avoids hall-comb L/R wobble on exposed pure tones
                            )
                            sleep(0.035)
                            s3_spent += 0.035
                        sleep(5.0 - s3_spent)

                # ----------------------------------------------------------------
                # SECTION 3B: Fade to the Eleventh (Bars 111-120 | 40 beats = 30s)
                # Beats 0..16 (5:30-5:42): Non-11th partials progressively shed and fade out.
                # Beats 16..40 (5:42-6:00): Only the 11th Harmonic (359.73 Hz & 719.47 Hz)
                # shimmers overhead alongside the solo harmonic voice + pure sine wave,
                # dying smoothly into silence by 6:00.
                # ----------------------------------------------------------------
                shed_sets_3b = [
                    [4, 6, 7, 8, 10, 11, 12, 13, 14, 16, 22],  # Step 0 (5:30-5:33)
                    [6, 8, 10, 11, 12, 14, 22],                # Step 1 (5:33-5:36)
                    [8, 11, 12, 22],                           # Step 2 (5:36-5:39)
                    [11, 22],                                  # Step 3 (5:39-5:42: non-11th gone)
                ]
                for step, active_partials in enumerate(shed_sets_3b):
                    non11_fade = max(0.22, 0.78 - 0.22 * step)
                    sleep(0.05)
                    s3b_spent = 0.05
                    for p in active_partials:
                        is_eleventh = p in (11, 22)
                        hold_dur = 6.2 if is_eleventh else (4.2 if step < 2 else 3.2)
                        pan_pos = -0.78 + (1.56 * ((p * 5 + step) % 24) / 23.0)
                        shimmer = 1.4 if ((p + step) % 2 == 0) else -1.4
                        amp_p = (0.048 if p == 11 else 0.038) if is_eleventh else (0.025 * non11_fade)
                        play_sympathetic_canopy(
                            p_midi(C1_HZ, p),
                            dur=hold_dur,
                            attack=min(1.1, hold_dur * 0.28),
                            sustain=max(0.0, hold_dur * 0.44),
                            release=max(0.8, hold_dur * 0.30),
                            amp=amp_p,
                            pan=pan_pos if not is_eleventh else (-0.18 if p == 11 else 0.18),
                            detune_cents=shimmer,
                            vibrato_depth=0.0,  # no vibrato: avoids hall-comb L/R wobble on exposed pure tones
                        )
                        sleep(0.032)
                        s3b_spent += 0.032
                    sleep(4.0 - s3b_spent)

                # Final 24 beats (5:42-6:00 = 18s): Isolate ONLY the 11th Harmonic (partials 11 & 22 of C1)
                solo_11th_scales = [0.92, 0.72, 0.52, 0.34, 0.18, 0.06]
                for solo_step, s_scale in enumerate(solo_11th_scales):
                    # 6 steps * 4.0 beats = 24.0 beats (16.0 + 24.0 = 40.0 beats total in Section 3B)
                    if solo_step < 5:
                        h_dur = 6.0 if solo_step < 3 else (4.6 if solo_step == 3 else 3.2)
                        play_sympathetic_canopy(
                            p_midi(C1_HZ, 11),  # F+4 = 359.733 Hz (11th harmonic of C1)
                            dur=h_dur,
                            attack=1.1,
                            sustain=max(0.0, h_dur * 0.42),
                            release=max(0.9, h_dur * 0.36),
                            amp=0.046 * s_scale,
                            pan=-0.14 if (solo_step % 2 == 0) else 0.14,
                            detune_cents=1.2 if (solo_step % 2 == 0) else -1.2,
                            vibrato_depth=0.0,  # no vibrato: avoids hall-comb L/R wobble on exposed pure tones
                        )
                        play_sympathetic_canopy(
                            p_midi(C1_HZ, 22),  # F+5 = 719.466 Hz (11th harmonic of C2)
                            dur=h_dur,
                            attack=1.1,
                            sustain=max(0.0, h_dur * 0.42),
                            release=max(0.9, h_dur * 0.36),
                            amp=0.035 * s_scale,
                            pan=0.14 if (solo_step % 2 == 0) else -0.14,
                            detune_cents=-1.2 if (solo_step % 2 == 0) else 1.2,
                            vibrato_depth=0.0,  # no vibrato: avoids hall-comb L/R wobble on exposed pure tones
                        )
                    else:
                        # Final 4 beats (5:57-6:00): Whisper-pure sine filament dying into silence
                        play_hz(
                            C1_HZ * 11.0,
                            synth="sine",
                            attack=0.7,
                            sustain=0.5,
                            release=1.4,
                            amp=0.009,
                            pan=0.0,
                        )
                    sleep(4.0)

        # ====================================================================
        # THREAD 2: THE ELECTROMAGNETIC FLUID PIANO
        # ====================================================================
        @in_thread(name="fluid_piano")
        def fluid_piano_thread():
            # ----------------------------------------------------------------
            # SECTION 1: Awakening (Bars 1-40 | 160 beats)
            # Bars 1-4 (16 beats): Listening in stillness while Oud & Ney begin.
            # Bars 5-40 (144 beats): Dynamically retunes contrapuntal chords in
            # real time to lock into pure 11:8, 13:8, 7:4, 5:4, and 3:2 ratios.
            # ----------------------------------------------------------------
            sleep(16.0)

            s1_chord_ratios = [
                [(1, 1), (3, 2), (11, 4), (3, 1)],         # C + G + F+4 (11th) + G4
                [(1, 1), (5, 4), (7, 4), (11, 4)],         # Just 7th + 11th arch
                [(1, 1), (3, 2), (13, 8), (11, 4)],        # 13th + 11th Maqam bridge
                [(1, 1), (9, 8), (5, 4), (7, 4), (11, 4)], # Pentad of natural resonance
                [(1, 1), (11, 8), (3, 2), (13, 8), (2, 1)],# Suspended 11:8 & 13:8 weave
                [(1, 1), (5, 4), (3, 2), (7, 4), (9, 4)],  # Warm septimal consonance
            ]
            # 18 two-bar phrases = 36 bars = 144 beats
            with crescendo(0.22, 0.48, beats=144, curve="cosine"):
                for phrase_idx in range(18):
                    p_beat_s1 = 16.0 + phrase_idx * 8.0
                    p_mult_c, _, _, p_edge_c = _s1_wave_factors(p_beat_s1)
                    if phrase_idx in (0, 1):
                        # Bars 5-8: Sparse crystalline C4 bell droplets leaving Oud & Ney's 11/8 climax unmasked
                        bell_a = (11, 8) if phrase_idx == 0 else (3, 2)
                        bell_b = (3, 2) if phrase_idx == 0 else (2, 1)
                        sleep(2.0)
                        play_fluid_piano(
                            r_midi(C4_HZ, bell_a[0], bell_a[1]),
                            dur=2.4,
                            amp=0.050 * p_mult_c,
                            brightness=0.46,
                            detune_cents=1.4,
                            pan=-0.08,
                            edge=p_edge_c,
                        )
                        sleep(3.0)
                        play_fluid_piano(
                            r_midi(C4_HZ, bell_b[0], bell_b[1]),
                            dur=2.4,
                            amp=0.046 * p_mult_c,
                            brightness=0.44,
                            detune_cents=-1.4,
                            pan=0.08,
                            edge=p_edge_c,
                        )
                        sleep(3.0)
                        continue
                    ratios = s1_chord_ratios[phrase_idx % len(s1_chord_ratios)][1:]
                    chord_notes = [r_midi(C3_HZ, num, den) for (num, den) in ratios]
                    sleep(0.04)
                    for c_note in chord_notes:
                        play_fluid_piano_sustained(
                            c_note,
                            dur=7.4,
                            amp=0.036 * p_mult_c,
                            detune_cents=1.5 if (phrase_idx % 2 == 0) else -1.5,
                            pan=-0.08,
                            edge=p_edge_c,
                        )
                        sleep(0.03)
                    sleep(1.96 - 0.03 * len(chord_notes))
                    # Delicate contrapuntal retuned arpeggio answering the Oud & Ney (6 beats)
                    arp_ratios = [(5, 4), (11, 8), (3, 2), (13, 8), (7, 4), (11, 4)]
                    for step_i in range(6):
                        p_mult_s, _, _, p_edge_s = _s1_wave_factors(p_beat_s1 + 2.0 + step_i)
                        if p_edge_s < 0.15 and step_i % 2 == 1:
                            sleep(1.0)
                            continue
                        num, den = arp_ratios[(phrase_idx + step_i) % len(arp_ratios)]
                        play_fluid_piano(
                            r_midi(C3_HZ, num, den),
                            dur=1.35,
                            amp=0.056 * p_mult_s,
                            brightness=0.50,
                            detune_cents=-1.5 if (step_i % 2 == 0) else 1.5,
                            pan=-0.12 + (0.04 * step_i),
                            edge=p_edge_s,
                        )
                        sleep(1.0)

            # ----------------------------------------------------------------
            # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
            # Western contrapuntal piano architecture retuned across all 6 centers.
            # ----------------------------------------------------------------
            for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                c_scale = CENTER_DYN_SCALES[c_idx]
                # 10 bars = 40 beats per center (5 two-bar units of 8 beats)
                for bar_pair in range(5):
                    # Contrapuntal 8-beat pattern with sustained actuator glow offset at beat 0.5
                    if c_idx == 5:
                        p_arc = (0.76, 0.80, 0.82, 0.78, 0.74)[bar_pair]
                        pattern_partials = [
                            [9, 11, 12, 14, 11, 12, 14, 16, 11, 13, 14, 16, 12, 14, 16, 22],
                            [10, 11, 13, 16, 11, 12, 14, 18, 11, 13, 16, 20, 12, 14, 16, 22],
                            [11, 12, 14, 16, 12, 14, 16, 22, 11, 14, 16, 22, 16, 14, 12, 11],
                            [11, 12, 13, 16, 12, 13, 16, 22, 16, 14, 12, 11, 14, 12, 11, 9],
                            [16, 14, 12, 11, 14, 12, 11, 9, 12, 11, 9, 8, 11, 9, 11, 12],
                        ][bar_pair]
                        sust_ratios = [
                            [(9, 1), (11, 1), (12, 1)],
                            [(9, 1), (11, 1), (14, 1)],
                            [(8, 1), (11, 1), (16, 1)],
                            [(9, 1), (11, 1), (13, 1)],
                            [(8, 1), (11, 1), (12, 1)],
                        ][bar_pair]
                        sust_notes = [r_midi(f0, rn, rd) for (rn, rd) in sust_ratios]
                    else:
                        p_arc = 0.84 * _s2_arc_scale(c_idx, bar_pair * 8.0)
                        pattern_partials = [8, 9, 10, 11, 12, 13, 14, 16, 18, 16, 14, 13, 12, 11, 10, 9]
                        if c_idx in (2, 4):
                            pattern_partials = pattern_partials[::-1]
                        elif c_idx == 3:
                            pattern_partials = [9, 10, 11, 12, 13, 14, 16, 18, 20, 22, 18, 16, 14, 13, 11, 10]
                        # Tier 4 upper-octave actuator glow (523-1175 Hz), leaving 160-500 Hz to Strings/Horn/Oud
                        sust_notes = [
                            r_midi(f0, 8, 1),
                            r_midi(f0, 11, 1),
                            r_midi(f0, 12, 1),
                        ]
                        if bar_pair == 4:
                            sust_notes.append(r_midi(f0, piv_num * 8, piv_den))

                    for beat_step in range(8):
                        p_mult, _, _, p_edge = _s2_wave_factors(c_idx, bar_pair * 8.0 + beat_step)
                        p_a = (
                            pattern_partials[beat_step * 2]
                            if c_idx == 5
                            else pattern_partials[(bar_pair * 3 + beat_step * 2) % len(pattern_partials)]
                        )
                        p_b = (
                            pattern_partials[beat_step * 2 + 1]
                            if c_idx == 5
                            else pattern_partials[(bar_pair * 3 + beat_step * 2 + 1) % len(pattern_partials)]
                        )
                        sleep(0.022)
                        play_fluid_piano(
                            p_midi(f0, p_a),
                            dur=0.72,
                            amp=0.048 * c_scale * p_arc * p_mult * (1.05 if (c_idx == 5 and p_a == 11) else 1.0),
                            brightness=0.62,
                            detune_cents=1.6,
                            pan=-0.16,
                            edge=p_edge,
                        )
                        sleep(0.478)
                        sn_spent = 0.0
                        if beat_step == 0:
                            is_last_s2_pair = (c_idx == 5 and bar_pair == 4)
                            for sn_note in sust_notes:
                                play_fluid_piano_sustained(
                                    sn_note,
                                    dur=4.8 if is_last_s2_pair else 6.2,
                                    amp=0.020 * c_scale * p_arc * p_mult,
                                    detune_cents=1.8 if (bar_pair % 2 == 0) else -1.8,
                                    pan=-0.06,
                                    edge=p_edge,
                                )
                                sleep(0.032)
                                sn_spent += 0.032
                        # Breathe off-beats whenever ensemble carries the foreground (c_idx == 0 chorale or low p_edge)
                        if (c_idx == 0 and bar_pair < 4) or (p_edge < 0.25 and beat_step % 2 == 1):
                            sleep(0.5 - sn_spent)
                            continue
                        play_fluid_piano(
                            p_midi(f0, p_b),
                            dur=0.72,
                            amp=0.042 * c_scale * p_arc * p_mult * (1.05 if (c_idx == 5 and p_b == 11) else 1.0),
                            brightness=0.58,
                            detune_cents=-1.6,
                            pan=0.14,
                            edge=p_edge,
                        )
                        sleep(0.5 - sn_spent)

            # ----------------------------------------------------------------
            # SECTION 3A: The 24-Partial Horizon (Bars 101-110 | 40 beats = 30s)
            # Sweeping spectral arpeggios and sustained electromagnetic chords on C1.
            # ----------------------------------------------------------------
            with dynamics([(0, 0.72), (24, 0.84), (40, 0.28)], curve="cosine"):
                for arch in range(4):
                    # 4 arches * 10 beats = 40 beats (upper partials 8..24 above C1 pillar)
                    chord_p = [8, 11, 12, 16, 22]
                    arp_p = (
                        [8, 11, 12, 16, 22]
                        if arch == 0
                        else ([9, 11, 12, 13, 14, 16, 18, 20, 22, 24] if arch == 2 else [8, 9, 10, 11, 12, 13, 14, 16, 20, 22])
                    )
                    step_len = 2.0 if arch == 0 else 1.0
                    for step_i, p in enumerate(arp_p):
                        s3p_spent = 0.020
                        sleep(0.020)
                        if step_i == 1:
                            for cp in chord_p:
                                play_fluid_piano_sustained(
                                    p_midi(C1_HZ, cp),
                                    dur=6.2 if arch < 3 else 4.6,
                                    amp=0.024,
                                    detune_cents=1.5 if (arch % 2 == 0) else -1.5,
                                    pan=0.0,
                                )
                                sleep(0.032)
                                s3p_spent += 0.032
                        play_fluid_piano(
                            p_midi(C1_HZ, p),
                            dur=1.05 if arch < 3 else 0.75,
                            amp=0.046 if p != 11 else 0.064,
                            brightness=0.50,
                            detune_cents=-1.4 if (step_i % 2 == 0) else 1.4,
                            pan=-0.20 + (0.40 * step_i / max(1, len(arp_p) - 1)),
                        )
                        sleep(step_len - s3p_spent)

            # ----------------------------------------------------------------
            # SECTION 3B: Coda (Bars 111-120 | 40 beats = 30s) — Human performers silent
            # ----------------------------------------------------------------
            sleep(40.0)

        # ====================================================================
        # THREAD 3: MIDDLE EASTERN ENSEMBLE (OUD, NEY, KAMANCHEH)
        # ====================================================================
        @in_thread(name="middle_east")
        def middle_east_thread():
            # ----------------------------------------------------------------
            # SECTION 1: Awakening of the Sympathetic Canopy (Bars 1-40 | 160 beats)
            # Oud and Ney step forward in the Center Clearing (PAN_ME_INNER = -0.22)
            # singing "The Eleventh Song" (`THEME_ELEVENTH_JI`) with Maqam-inflected
            # grace notes, mordents, and slides (Bars 1-8 and Bars 25-32), interwoven
            # with ornate harmonic-series variations on partials 7, 11, and 13.
            # ----------------------------------------------------------------
            me_phrases_s1 = [
                [(8, 2.0, "none"), (9, 1.5, "grace"), (11, 2.5, "slide_up"), (10, 2.0, "none"),
                 (12, 2.0, "none"), (13, 2.5, "mordent"), (11, 2.0, "slide_down"), (8, 1.5, "none")],
                [(8, 1.5, "none"), (11, 2.5, "slide_up"), (12, 1.5, "grace"), (14, 2.5, "mordent"),
                 (13, 2.0, "slide_down"), (11, 2.5, "none"), (9, 1.5, "grace"), (8, 2.0, "none")],
                [(6, 2.0, "none"), (7, 2.0, "slide_up"), (8, 1.5, "none"), (11, 2.5, "mordent"),
                 (12, 1.5, "grace"), (13, 2.0, "slide_up"), (14, 2.0, "none"), (12, 2.5, "none")],
                [(12, 1.5, "grace"), (14, 2.0, "slide_up"), (16, 2.5, "none"), (13, 2.0, "mordent"),
                 (11, 3.0, "slide_down"), (10, 1.5, "none"), (9, 1.5, "grace"), (8, 2.0, "none")],
                [(8, 2.0, "none"), (10, 1.5, "grace"), (11, 2.5, "mordent"), (13, 2.0, "slide_up"),
                 (12, 2.0, "none"), (11, 2.0, "slide_down"), (7, 2.0, "none"), (8, 2.0, "none")],
            ]

            # Bars 1-8 (32.0 beats): Opening Oud & Ney ornamented statement of "The Eleventh Song" (JI)
            with crescendo(0.38, 0.82, beats=160, curve="cosine"):
                _play_ornamented_me_theme_phrase(_THEME_ME_ANTECEDENT, with_kamancheh=False, amp_scale=0.92)
                _play_ornamented_me_theme_phrase(_THEME_ME_CONSEQUENT, with_kamancheh=False, amp_scale=0.80)

                # Bars 9-24 (64.0 beats) & Bars 25-32 (32.0 beats) & Bars 33-40 (32.0 beats)
                for p_idx in range(2, 10):
                    if p_idx == 6:
                        # Bars 25-32 (32.0 beats): Restate "The Eleventh Song" via `play_theme(..., version="ji")`
                        # as Western Strings and Wordless Voices enter in intimate chamber counterpoint
                        play_theme(
                            _play_me_trio_theme_note,
                            version="ji",
                            amp=0.074,
                            pan=PAN_ME_INNER,
                        )
                        continue
                    if p_idx == 7:
                        # Covered by the 32-beat (8-bar) `play_theme` call at p_idx == 6
                        continue

                    # Bars 33-40 (p_idx 8, 9) previously replayed Bars 9-16 note-for-note.
                    # Now: the unused phrase 1, then phrase 4 as the (Kamancheh-doubled) cadence.
                    phrase = me_phrases_s1[{8: 1, 9: 4}.get(p_idx, p_idx % len(me_phrases_s1))]
                    oud_s1 = (0.78 if p_idx <= 4 else 0.90) * 0.72
                    ney_s1 = (1.50 if p_idx <= 4 else 1.25) * 0.72
                    me_s1_b = p_idx * 16.0
                    for n_idx, (p_num, dur_b, orn) in enumerate(phrase):
                        _, me_w, _, _ = _s1_wave_factors(me_s1_b)
                        me_s1_b += dur_b
                        oud_w = oud_s1 * me_w
                        ney_w = ney_s1 * me_w
                        pitch = p_midi(C2_HZ, p_num)
                        if orn == "grace" and dur_b >= 1.0:
                            grace_p = p_midi(C2_HZ, p_num + 1 if p_num < 16 else p_num - 1)
                            play_oud(grace_p, dur=0.25, amp=0.095 * oud_w, pan=PAN_ME_INNER)
                            sleep(0.25)
                            play_oud(pitch, dur=dur_b - 0.25, amp=0.128 * oud_w, pan=PAN_ME_INNER)
                            play_ney(pitch, dur=dur_b - 0.25, amp=0.112 * ney_w, pan=PAN_ME_INNER - 0.05)
                            sleep(dur_b - 0.25)
                        elif orn == "mordent" and dur_b >= 1.5:
                            aux_p = p_midi(C2_HZ, p_num + 1)
                            play_oud(pitch, dur=0.25, amp=0.12 * oud_w, pan=PAN_ME_INNER)
                            sleep(0.25)
                            play_oud(aux_p, dur=0.25, amp=0.10 * oud_w, pan=PAN_ME_INNER)
                            sleep(0.25)
                            play_oud(pitch, dur=dur_b - 0.5, amp=0.132 * oud_w, pan=PAN_ME_INNER)
                            play_ney(pitch, dur=dur_b - 0.5, amp=0.118 * ney_w, pan=PAN_ME_INNER - 0.05)
                            sleep(dur_b - 0.5)
                        elif orn == "slide_up":
                            from_p = p_midi(C2_HZ, max(4, p_num - 1))
                            play_oud(from_p, target_note=pitch, slide_dur=min(0.6, dur_b * 0.35), dur=dur_b, amp=0.128 * oud_w, pan=PAN_ME_INNER)
                            play_ney(from_p, target_note=pitch, slide_dur=min(0.7, dur_b * 0.4), dur=dur_b, amp=0.118 * ney_w, pan=PAN_ME_INNER - 0.05)
                            if p_idx >= 4:
                                play_kamancheh(pitch, dur=dur_b, amp=0.088 * me_w, pan=PAN_ME_INNER - 0.12)
                            sleep(dur_b)
                        elif orn == "slide_down":
                            from_p = p_midi(C2_HZ, p_num + 1)
                            play_oud(from_p, target_note=pitch, slide_dur=min(0.6, dur_b * 0.35), dur=dur_b, amp=0.122 * oud_w, pan=PAN_ME_INNER)
                            play_ney(pitch, dur=dur_b, amp=0.112 * ney_w, pan=PAN_ME_INNER - 0.05)
                            sleep(dur_b)
                        else:
                            play_oud(pitch, dur=dur_b, amp=0.122 * oud_w, pan=PAN_ME_INNER)
                            me_s1_st = 0.024 if p_idx == 9 else 0.0
                            if me_s1_st > 0.0:
                                sleep(me_s1_st)
                            play_ney(pitch, dur=dur_b - me_s1_st, amp=0.110 * ney_w, pan=PAN_ME_INNER - 0.05)
                            if (p_idx >= 5 and p_num in (7, 11, 13)) or (p_idx == 9 and dur_b >= 2.0):
                                if p_idx == 9:
                                    sleep(0.024)
                                    me_s1_st += 0.024
                                play_kamancheh(pitch, dur=dur_b - me_s1_st, amp=0.088 * me_w, pan=PAN_ME_INNER - 0.12)
                            sleep(dur_b - me_s1_st)

            # ----------------------------------------------------------------
            # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
            # Ecstatic modal melody across the 6 harmonic centers (40 beats each)
            # by Oud, Ney, and Kamancheh. On Center 0 ("C", Bars 41-48) and
            # Center 5 ("C_return", Bars 91-98, Apotheosis), leads the full-ensemble
            # Just Intonation statement of "The Eleventh Song" (`THEME_ELEVENTH_JI`).
            # ----------------------------------------------------------------
            modal_cell = [
                (8, 1.5), (9, 1.0), (11, 2.0), (10, 1.5), (12, 2.0),
                (13, 2.0), (11, 1.5), (14, 2.0), (12, 1.5), (11, 1.0),
            ]  # Sum = 16.0 beats
            modal_cell_b = [
                (12, 1.5), (14, 1.5), (16, 2.0), (13, 1.5), (11, 2.5),
                (10, 1.5), (9, 1.5), (7, 2.0), (8, 2.0),
            ]  # Sum = 16.0 beats
            modal_pivot_c = [
                (8, 1.5), (11, 2.0), (13, 1.5), (12, 1.5), (11, 1.5),
            ]  # Sum = 8.0 beats -> 16 + 16 + 8 = 40.0 beats per center!

            for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                c_scale = CENTER_DYN_SCALES[c_idx]
                if c_idx == 0:
                    # 32.0 beats (8 bars): Full-ensemble JI statement with natural plectrum->reed->bow bloom
                    _play_me_theme_staggered(amp=0.072, pan=PAN_ME_INNER)
                    full_center_line = modal_pivot_c
                    center_b_offset = 32.0
                elif c_idx == 5:
                    # 40.0 beats (10 bars, 04:30-05:00): Suite Culmination — The Apotheosis of the 11th Harmonic.
                    # Transforms the 3-note 11th-Harmonic Omen Cell into a soaring upper-register
                    # Maqam-overtone ascent (partials 8..18 of C2), crowning both octaves of the
                    # 11th Harmonic (359.73 Hz & 719.47 Hz) across Bars 96-100 without repeating the hymn.
                    apotheosis_me_spec = [
                        # Bar 91 (4.0b): Inverted Omen Fanfare (C5 [8] -> G5 [12] -> F+5 [11th Harmonic!])
                        (8,  1, 1.0, "none",       9,  1, 6,  1),
                        (12, 1, 1.0, "slide_up",   10, 1, 8,  1),
                        (11, 1, 2.0, "slide_up",   10, 1, 11, 2),
                        # Bar 92 (4.0b): 13th & 11th Harmonic Maqam illumination
                        (13, 1, 1.5, "mordent",    14, 1, 9,  1),
                        (12, 1, 0.5, "none",       11, 1, 8,  1),
                        (11, 1, 1.0, "grace",      12, 1, 11, 2),
                        (12, 1, 1.0, "slide_up",   11, 1, 9,  1),
                        # Bar 93 (4.0b): Septimal & Undecimal spiral (Bb-5 [14] -> Ab+5 [13] -> G5 -> F+5 [11])
                        (14, 1, 1.5, "slide_up",   12, 1, 11, 1),
                        (13, 1, 0.5, "none",       14, 1, 10, 1),
                        (12, 1, 1.0, "grace",      13, 1, 9,  1),
                        (11, 1, 1.0, "slide_down", 12, 1, 11, 2),
                        # Bar 94 (4.0b): Gathering momentum toward the summit
                        (10, 1, 1.5, "mordent",    11, 1, 7,  1),
                        (9,  1, 0.5, "none",       10, 1, 6,  1),
                        (11, 1, 1.0, "slide_up",   9,  1, 8,  1),
                        (12, 1, 1.0, "none",       11, 1, 9,  1),
                        # Bar 95 (4.0b): Ecstatic reach to the high octave (Bb-5 [14] -> C6 [16] -> D6 [18] -> Ab+5 [13])
                        (14, 1, 1.0, "slide_up",   12, 1, 11, 1),
                        (16, 1, 1.5, "slide_up",   14, 1, 12, 1),
                        (18, 1, 0.5, "none",       16, 1, 14, 1),
                        (13, 1, 1.0, "grace",      14, 1, 10, 1),
                        # Bar 96 (4.0b): THE APEX — Multi-octave lock on the 11th Harmonic (719.47 Hz & 359.73 Hz)
                        (11, 1, 3.0, "apex_11th",  10, 1, 11, 2),
                        (13, 1, 1.0, "slide_up",   11, 1, 9,  1),
                        # Bar 97 (4.0b): High Undecimal Halo (celebrating in the upper register)
                        (14, 1, 1.5, "mordent",    16, 1, 11, 1),
                        (12, 1, 1.0, "grace",      13, 1, 9,  1),
                        (11, 1, 1.5, "slide_up",   10, 1, 11, 2),
                        # Bar 98 (4.0b): Luminous 9 : 11 : 12 crown
                        (9,  1, 1.0, "none",       10, 1, 6,  1),
                        (10, 1, 1.0, "slide_up",   9,  1, 7,  1),
                        (11, 1, 2.0, "mordent",    12, 1, 9,  1),
                        # Bar 99 (4.0b): The Keystone Bridge (stepwise overtone descent)
                        (12, 1, 1.5, "grace",      13, 1, 8,  1),
                        (10, 1, 1.0, "none",       11, 1, 6,  1),
                        (9,  1, 1.5, "slide_down", 10, 1, 7,  1),
                        # Bar 100 (4.0b): Final 11th-Harmonic suspension bridging into the 05:00 C1 horizon
                        (11, 2, 2.5, "slide_up",   5,  1, 11, 1),
                        (8,  1, 1.5, "none",       6,  1, 11, 2),
                    ]
                    me_elapsed_b = 0.0
                    for m_num, m_den, dur_b, orn, a_num, a_den, k_num, k_den in apotheosis_me_spec:
                        win_i = min(4, int(me_elapsed_b // 8.0))
                        me_arc = (0.82, 0.86, 0.88, 0.85, 0.80)[win_i]
                        me_elapsed_b += dur_b
                        mel_p = r_midi(f0, m_num, m_den)
                        aux_p = r_midi(f0, a_num, a_den)
                        kam_p = r_midi(f0, k_num, k_den)
                        is_11 = (m_num == 11 or k_num == 11)
                        w_amp = c_scale * me_arc * (1.03 if is_11 else 1.0)
                        if orn == "apex_11th":
                            # 3.0-beat climax: Ney & Kamancheh lock onto both octaves of the 11th Harmonic
                            # while Oud cascades across the pure 11:9:6:11/4 undecimal chord
                            oud_apex_notes = [
                                (11, 2), (9, 2), (11, 1), (12, 1), (11, 1), (11, 2),
                            ]
                            for o_step, (onum, oden) in enumerate(oud_apex_notes):
                                play_oud(
                                    r_midi(f0, onum, oden),
                                    dur=0.85,
                                    amp=0.098 * w_amp * (1.05 if o_step in (0, 2, 4) else 0.90),
                                    pan=PAN_ME_INNER if (o_step % 2 == 0) else PAN_ME_OUTER * 0.6,
                                    detune_cents=-1.4,
                                )
                                if o_step == 0:
                                    sleep(0.018)
                                    play_ney(aux_p, target_note=mel_p, slide_dur=0.65, dur=dur_b - 0.018, amp=0.096 * w_amp, pan=PAN_ME_INNER - 0.06, detune_cents=1.6)
                                    sleep(0.018)
                                    play_kamancheh(r_midi(f0, 5, 1), target_note=kam_p, slide_dur=0.55, dur=dur_b - 0.036, amp=0.086 * w_amp, pan=PAN_ME_INNER - 0.12, detune_cents=-1.8)
                                    sleep(0.018)
                                    play_kamancheh(mel_p, dur=dur_b - 0.054, amp=0.072 * w_amp, pan=PAN_ME_OUTER * 0.65, detune_cents=1.8)
                                    sleep(0.5 - 0.054)
                                else:
                                    sleep(0.5)
                        elif orn == "grace" and dur_b >= 1.0:
                            play_oud(aux_p, dur=0.25, amp=0.082 * w_amp, pan=PAN_ME_INNER)
                            sleep(0.25)
                            play_oud(mel_p, dur=dur_b - 0.25, amp=0.098 * w_amp, pan=PAN_ME_INNER, detune_cents=-1.5)
                            play_ney(mel_p, dur=dur_b - 0.25, amp=0.092 * w_amp, pan=PAN_ME_INNER - 0.08, detune_cents=1.8)
                            play_kamancheh(kam_p, dur=dur_b - 0.25, amp=0.078 * w_amp, pan=PAN_ME_OUTER * 0.65, detune_cents=-2.0)
                            sleep(dur_b - 0.25)
                        elif orn == "mordent" and dur_b >= 1.5:
                            play_oud(mel_p, dur=0.25, amp=0.095 * w_amp, pan=PAN_ME_INNER)
                            sleep(0.25)
                            play_oud(aux_p, dur=0.25, amp=0.082 * w_amp, pan=PAN_ME_INNER)
                            sleep(0.25)
                            play_oud(mel_p, dur=dur_b - 0.5, amp=0.100 * w_amp, pan=PAN_ME_INNER, detune_cents=-1.5)
                            play_ney(mel_p, dur=dur_b - 0.5, amp=0.094 * w_amp, pan=PAN_ME_INNER - 0.08, detune_cents=1.8)
                            play_kamancheh(kam_p, target_note=mel_p if is_11 else kam_p, slide_dur=0.45, dur=dur_b - 0.5, amp=0.080 * w_amp, pan=PAN_ME_OUTER * 0.65, detune_cents=-2.0)
                            sleep(dur_b - 0.5)
                        elif orn in ("slide_up", "slide_down"):
                            play_oud(aux_p, target_note=mel_p, slide_dur=min(0.55, dur_b * 0.38), dur=dur_b, amp=0.100 * w_amp, pan=PAN_ME_INNER, detune_cents=-1.5)
                            sleep(0.022)
                            play_ney(aux_p, target_note=mel_p, slide_dur=min(0.65, dur_b * 0.42), dur=max(0.25, (dur_b - 0.022) * 0.96), amp=0.094 * w_amp, pan=PAN_ME_INNER - 0.08, detune_cents=1.8)
                            sleep(0.024)
                            play_kamancheh(kam_p, dur=max(0.25, dur_b - 0.046), amp=0.080 * w_amp, pan=PAN_ME_OUTER * 0.65, detune_cents=-2.0)
                            sleep(dur_b - 0.046)
                        else:
                            play_oud(mel_p, dur=dur_b, amp=0.096 * w_amp, pan=PAN_ME_INNER, detune_cents=-1.5)
                            sleep(0.022)
                            play_ney(mel_p, dur=max(0.25, (dur_b - 0.022) * 0.95), amp=0.090 * w_amp, pan=PAN_ME_INNER - 0.08, detune_cents=1.8)
                            sleep(0.024)
                            play_kamancheh(kam_p, dur=max(0.25, dur_b - 0.046), amp=0.078 * w_amp, pan=PAN_ME_OUTER * 0.65, detune_cents=-2.0)
                            sleep(dur_b - 0.046)
                    continue
                else:
                    # Centers 1-4 used to replay the same 40-beat line transposed four times.
                    # Each center now has its own version of the same cells:
                    #   G  (1): plain statement, lean texture (no low Oud, sparse Kamancheh)
                    #   E  (2): halves swapped (cell B leads), normal texture
                    #   F+ (3): the 11th-Harmonic center = intensified: Oud grace notes,
                    #           low Oud on every note, Kamancheh sliding on every note
                    #   D  (4): cell A in retrograde, settling toward the return
                    if c_idx == 2:
                        full_center_line = modal_cell_b + modal_cell + modal_pivot_c
                    elif c_idx == 4:
                        full_center_line = modal_cell[::-1] + modal_cell_b + modal_pivot_c
                    else:
                        full_center_line = modal_cell + modal_cell_b + modal_pivot_c
                    center_b_offset = 0.0

                me_lean = (c_idx == 1)
                me_intense = (c_idx == 3)
                me_c_elapsed = center_b_offset
                for step_i, (p_num, dur_b) in enumerate(full_center_line):
                    _, other_mult, _, _ = _s2_wave_factors(c_idx, me_c_elapsed)
                    eff_me_scale = c_scale * other_mult * _s2_arc_scale(c_idx, me_c_elapsed)
                    me_c_elapsed += dur_b
                    mel_pitch = p_midi(f0, p_num)
                    oud_low = p_midi(f0, max(3, p_num // 2))
                    if me_intense and dur_b >= 1.5:
                        # Maqam grace note from the partial above (Ney & Kamancheh enter with it)
                        play_oud(p_midi(f0, p_num + 1), dur=0.25, amp=0.084 * eff_me_scale, pan=PAN_ME_INNER)
                        sleep(0.25)
                        play_oud(mel_pitch, dur=dur_b - 0.25, amp=0.108 * eff_me_scale, pan=PAN_ME_INNER, detune_cents=-1.5)
                        grace_used = 0.25
                    else:
                        grace_used = 0.0
                        play_oud(mel_pitch, dur=dur_b, amp=(0.098 if me_lean else 0.105) * eff_me_scale, pan=PAN_ME_INNER, detune_cents=-1.5)
                    me_st = 0.0
                    if me_intense and step_i in (0, 10, 19):
                        sleep(0.016)
                        me_st += 0.016
                        play_oud(oud_low, dur=dur_b * 1.1, amp=0.068 * eff_me_scale, pan=PAN_ME_OUTER * 0.6)
                    sleep(0.022)
                    me_st += 0.022
                    play_ney(
                        mel_pitch,
                        dur=max(0.25, dur_b * 0.95 - grace_used - me_st),
                        amp=0.095 * eff_me_scale,
                        pan=PAN_ME_INNER - 0.08,
                        detune_cents=1.8,
                    )
                    kam_partial = 11 if p_num in (8, 12, 16) else (13 if p_num == 11 else p_num)
                    if step_i % 3 == 0 or me_intense:
                        sleep(0.024)
                        me_st += 0.024
                        (_play_kamancheh_04 if c_idx in (0, 1, 4) else play_kamancheh)(
                            p_midi(f0, kam_partial),
                            target_note=mel_pitch,
                            slide_dur=min(0.5, dur_b * 0.35),
                            dur=max(0.25, dur_b - grace_used - me_st),
                            amp=(0.092 if me_intense else 0.088) * eff_me_scale,
                            pan=PAN_ME_OUTER * 0.65,
                            detune_cents=-2.0,
                        )
                    elif not me_lean:
                        sleep(0.024)
                        me_st += 0.024
                        (_play_kamancheh_04 if c_idx in (0, 1, 4) else play_kamancheh)(
                            p_midi(f0, kam_partial),
                            dur=max(0.25, dur_b - me_st),
                            amp=0.082 * eff_me_scale,
                            pan=PAN_ME_OUTER * 0.65,
                            detune_cents=-2.0,
                        )
                    sleep(dur_b - grace_used - me_st)

            # ----------------------------------------------------------------
            # SECTION 3A: The 24-Partial Horizon (Bars 101-110 | 40 beats = 30s)
            # Kamancheh bows the 11th Harmonic (359.73 Hz = p_midi(C1_HZ, 11)) at the
            # heart of the spectral arch while Ney and Oud illuminate partials 7, 11, 13, 14, 22
            # with staggered entries so the arch sustains seamlessly without 10-beat dips.
            # ----------------------------------------------------------------
            with dynamics([(0, 0.78), (24, 0.90), (40, 0.28)], curve="cosine"):
                for wave in range(4):
                    # 4 waves * 10 beats = 40 beats
                    dur_hold = 7.4 if wave < 3 else 6.0
                    play_kamancheh(
                        p_midi(C1_HZ, 22),
                        dur=dur_hold,
                        amp=0.082,
                        pan=PAN_ME_INNER,
                        detune_cents=-1.5,
                    )
                    ney_p = 22 if wave % 2 == 0 else (26 if wave % 3 == 1 else 32)
                    oud_line = [16, 22, 24, 26, 22] if wave == 2 else [11, 14, 16, 22, 24]
                    for o_idx, oud_p in enumerate(oud_line):
                        if o_idx == 1:
                            # Stagger Ney entry to beat 2.0 of each wave
                            play_ney(
                                p_midi(C1_HZ, ney_p),
                                dur=6.8 if wave < 3 else 4.8,
                                amp=0.062,
                                pan=PAN_ME_INNER - 0.10,
                                detune_cents=1.6,
                            )
                        if wave > 0:
                            play_oud(
                                p_midi(C1_HZ, oud_p),
                                dur=1.6,
                                amp=0.058 if wave != 2 else 0.052,
                                pan=PAN_ME_INNER,
                            )
                        sleep(2.0)

            # ----------------------------------------------------------------
            # SECTION 3B: Coda (Bars 111-120 | 40 beats = 30s) — 05:30 final human exhale into silence
            # ----------------------------------------------------------------
            play_breath_sample("out", dur=3.4, amp=0.068, pan=PAN_ME_INNER, cutoff=8600)
            sleep(40.0)

        # ====================================================================
        # THREAD 4: EAST ASIAN ENSEMBLE (SHENG, GUQIN, SHAKUHACHI)
        # ====================================================================
        @in_thread(name="east_asia")
        def east_asia_thread():
            # ----------------------------------------------------------------
            # SECTION 1: Awakening of the Sympathetic Canopy (Bars 1-40 | 160 beats)
            # Bars 1-8 (32 beats): Guqin natural harmonics punctuate the space.
            # Bars 9-40 (128 beats): Sheng luminous clusters, Guqin plucks, and
            # Shakuhachi breath enter in the Center Clearing (PAN_EAST_INNER = 0.22).
            # ----------------------------------------------------------------
            with crescendo(0.36, 0.78, beats=160, curve="cosine"):
                for intro_bar in range(4):
                    node = [4, 6, 7, 11][intro_bar]
                    intro_amp = 0.088 if intro_bar < 2 else 0.066
                    play_natural_harmonic(C2_HZ, node_n=node, dur=6.8, amp=intro_amp, pan=PAN_EAST_INNER)
                    sleep(8.0)

                # Remaining 32 bars = 128 beats (16 phrases of 8 beats)
                sheng_clusters_s1 = [
                    [8, 11, 12],
                    [7, 11, 14],
                    [8, 10, 13, 16],
                    [6, 9, 11, 12],
                    [7, 11, 13, 15],
                    [8, 11, 12, 16],
                ]
                sheng_clusters_s1_upper = [
                    [11, 12, 16, 22],
                    [10, 12, 14, 18],
                    [11, 13, 16, 22],
                    [9, 11, 16, 20],
                ]
                for ph in range(16):
                    _, ea_w0, _, _ = _s1_wave_factors(32.0 + ph * 8.0)
                    _, ea_w1, _, _ = _s1_wave_factors(32.0 + ph * 8.0 + 4.0)
                    # Bars 25-32 (ph = 8..11): Re-voice Sheng into upper harmonic spire (partials 11..22)
                    ea_ch = 0.60 if ph < 8 else 0.66
                    if 8 <= ph <= 11:
                        raw_p = sheng_clusters_s1_upper[ph - 8][-3:]
                        sh_amp = 0.062 * ea_w0 * ea_ch
                        sh_cut = 5400
                    else:
                        base_p = sheng_clusters_s1[ph % len(sheng_clusters_s1)]
                        raw_p = base_p[-2:] if ph < 8 else base_p
                        sh_amp = 0.050 * ea_w0 * ea_ch
                        sh_cut = 4800
                    cluster = [p_midi(C2_HZ, p) for p in raw_p]
                    ea_s1_spent = 0.0
                    if ph >= 14:
                        sleep(0.018)
                        ea_s1_spent += 0.018
                        ea_s1_spent += _play_sheng_bloom(
                            cluster,
                            dur=7.5,
                            amp=sh_amp,
                            pan=PAN_EAST_INNER + 0.08,
                            detune_cents=1.8 if (ph % 2 == 0) else -1.8,
                            cutoff=sh_cut,
                        )
                    else:
                        play_sheng(
                            cluster,
                            dur=7.5,
                            amp=sh_amp,
                            pan=PAN_EAST_INNER + 0.08,
                            detune_cents=1.8 if (ph % 2 == 0) else -1.8,
                            cutoff=sh_cut,
                        )
                    g_p1 = [6, 7, 8, 9, 11, 12][ph % 6]
                    g_p2 = [11, 13, 14, 12, 9, 8][ph % 6]
                    play_guqin(p_midi(C2_HZ, g_p1), dur=3.8, amp=0.092 * ea_w0 * ea_ch, pan=PAN_EAST_INNER)
                    if ph >= 6:
                        if ph >= 14:
                            sleep(0.026)
                            ea_s1_spent += 0.026
                        play_shakuhachi(
                            p_midi(C2_HZ, g_p2),
                            dur=3.6 - ea_s1_spent,
                            amp=0.080 * ea_w0 * ea_ch,
                            pan=PAN_EAST_INNER + 0.05,
                            detune_cents=2.0,
                        )
                    sleep(4.0 - ea_s1_spent)
                    play_natural_harmonic(C2_HZ, node_n=g_p2, dur=3.8, amp=0.072 * ea_w1 * ea_ch, pan=PAN_EAST_INNER)
                    if ph >= 8:
                        play_guqin(p_midi(C2_HZ, g_p2), dur=3.6, amp=0.084 * ea_w1 * ea_ch, pan=PAN_EAST_INNER)
                    sleep(4.0)

            # ----------------------------------------------------------------
            # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
            # Luminous vertical Sheng clusters, Guqin harmonics & glissandi, and
            # living Shakuhachi breath across all 6 Just centers.
            # ----------------------------------------------------------------
            for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                c_scale = CENTER_DYN_SCALES[c_idx]
                # 5 windows of 8 beats = 40 beats per center
                for win in range(5):
                    _, other_mult, _, _ = _s2_wave_factors(c_idx, win * 8.0)
                    is_last_s2_win = (c_idx == 5 and win == 4)
                    ea_arc = (0.84, 0.88, 0.90, 0.86, 0.82)[win] if c_idx == 5 else (other_mult * _s2_arc_scale(c_idx, win * 8.0))
                    if c_idx == 5:
                        sh_partials = [
                            [11, 12, 16, 22],
                            [11, 13, 16, 22],
                            [11, 12, 16, 22, 24],
                            [11, 13, 16, 22],
                            [11, 12, 16, 22],
                        ][win]
                    elif c_idx == 0:
                        sh_partials = [11, 12, 16, 22] if (win % 2 == 0) else [11, 13, 16, 20]
                    else:
                        sh_partials = [9, 11, 12, 16] if (win % 2 == 0) else [11, 13, 14, 18]
                    sh_boost = 1.22 if c_idx in (0, 5) else 0.96
                    sleep(0.018)
                    ea_s2_head = 0.018 + _play_sheng_bloom(
                        [p_midi(f0, p) for p in sh_partials],
                        dur=5.6 if is_last_s2_win else 6.8,
                        amp=(0.044 if c_idx in (0, 5) else 0.040) * c_scale * ea_arc * sh_boost,
                        pan=PAN_EAST_OUTER * 0.65,
                        detune_cents=2.0 if (win % 2 == 0) else -2.0,
                        cutoff=5800 if c_idx == 5 else 5400,
                    )
                    shak_p_a = [11, 12, 14, 13, 11][win] if c_idx == 5 else [9, 11, 13, 14, 11][win]
                    shak_p_b = [12, 14, 11, 11, 9][win] if c_idx == 5 else [11, 12, 11, 16, 12][win]
                    sleep(0.024)
                    ea_s2_head += 0.024
                    play_shakuhachi(
                        p_midi(f0, shak_p_a),
                        target_note=p_midi(f0, shak_p_b),
                        slide_dur=0.9,
                        dur=3.8 - ea_s2_head,
                        amp=0.078 * c_scale * ea_arc,
                        pan=PAN_EAST_INNER,
                        detune_cents=1.8,
                    )
                    guqin_win_partials = (
                        [
                            [8, 9, 11, 12],
                            [9, 11, 12, 13],
                            [9, 11, 12, 16],
                            [9, 11, 13, 12],
                            [11, 9, 8, 12],
                        ][win]
                        if c_idx == 5
                        else [8 + (win % 2), 9 + (win % 2), 11 + (win % 2), 12 + (win % 2)]
                    )
                    for g_step, g_p in enumerate(guqin_win_partials):
                        _, g_other, _, _ = _s2_wave_factors(c_idx, win * 8.0 + g_step * 2.0)
                        g_arc = ea_arc if c_idx == 5 else (g_other * _s2_arc_scale(c_idx, win * 8.0 + g_step * 2.0))
                        g_spent = ea_s2_head if g_step == 0 else 0.012
                        if g_step > 0:
                            sleep(0.012)
                        play_guqin(
                            p_midi(f0, g_p),
                            dur=1.6,
                            amp=0.088 * c_scale * g_arc,
                            pan=PAN_EAST_INNER + 0.06,
                        )
                        if g_step == 2:
                            if c_idx == 5:
                                sleep(0.024)
                                g_spent += 0.024
                                shak_p_c = [11, 13, 11, 12, 11][win]
                                shak_p_d = [12, 11, 13, 11, 8][win]
                                play_shakuhachi(
                                    p_midi(f0, shak_p_c),
                                    target_note=p_midi(f0, shak_p_d),
                                    slide_dur=0.8,
                                    dur=2.6 if is_last_s2_win else 3.6,
                                    amp=0.086 * c_scale * g_arc,
                                    pan=PAN_EAST_INNER + 0.04,
                                    detune_cents=-1.6,
                                )
                            sleep(0.020)
                            g_spent += 0.020
                            play_natural_harmonic(
                                f0,
                                node_n=11 if (c_idx == 5 or win in (2, 3)) else 7,
                                dur=2.2 if is_last_s2_win else 3.2,
                                amp=0.068 * c_scale * g_arc * (1.04 if c_idx == 5 else 1.0),
                                pan=PAN_EAST_INNER,
                            )
                        sleep(2.0 - g_spent)

            # ----------------------------------------------------------------
            # SECTION 3A: The 24-Partial Horizon (Bars 101-110 | 40 beats = 30s)
            # Sheng plays the Keystone 11th Harmonic cluster (partials 8, 11, 12, 14, 16, 22),
            # while Guqin and Shakuhachi sustain natural harmonics of C1 with staggered entries.
            # ----------------------------------------------------------------
            with dynamics([(0, 0.78), (24, 0.88), (40, 0.26)], curve="cosine"):
                for wave in range(4):
                    # 4 waves * 10 beats = 40 beats
                    # Voice Sheng, Shakuhachi & Guqin in the true upper partials
                    # (partials 16, 22, 24, 28, 32, 44 of C1 = 523 Hz to 1439 Hz + reed harmonics)
                    dur_hold = 7.2 if wave < 3 else 5.8
                    sheng_horizon = (
                        [p_midi(C1_HZ, p) for p in (16, 22, 24, 32, 44)]
                        if (wave % 2 == 0)
                        else [p_midi(C1_HZ, p) for p in (16, 22, 26, 28, 44)]
                    )
                    sleep(0.020)
                    ea_s3_head = 0.020 + _play_sheng_bloom(
                        sheng_horizon,
                        dur=dur_hold,
                        amp=0.068,
                        pan=PAN_EAST_INNER,
                        detune_cents=1.8,
                        cutoff=5800,
                    )
                    for n_idx, node_n in enumerate([11, 12, 16, 22, 24]):
                        n_spent = ea_s3_head if n_idx == 0 else 0.014
                        if n_idx > 0:
                            sleep(0.014)
                        if n_idx == 2:
                            play_shakuhachi(
                                p_midi(C1_HZ, 22 if wave % 2 == 0 else 28),
                                dur=5.6 if wave < 3 else 3.8,
                                amp=0.078,
                                pan=PAN_EAST_INNER + 0.08,
                                detune_cents=-1.7,
                            )
                            sleep(0.022)
                            n_spent += 0.022
                        play_guqin(
                            p_midi(C1_HZ, node_n),
                            dur=1.6,
                            amp=0.076,
                            pan=PAN_EAST_INNER,
                        )
                        sleep(0.020)
                        n_spent += 0.020
                        play_natural_harmonic(
                            C2_HZ,
                            node_n=11 if (n_idx % 2 == 0) else 16,
                            dur=1.8,
                            amp=0.068,
                            pan=PAN_EAST_INNER,
                        )
                        sleep(2.0 - n_spent)

            # ----------------------------------------------------------------
            # SECTION 3B: Coda (Bars 111-120 | 40 beats = 30s) — 05:30 staggered Shakuhachi exhale
            # ----------------------------------------------------------------
            sleep(0.16)
            play_breath_sample("out", dur=3.6, amp=0.064, pan=PAN_EAST_INNER, cutoff=8600)
            sleep(39.84)

        # ====================================================================
        # THREAD 5: WESTERN STRINGS & BRASS (VN I/II, VLA, VC, HORN, TROMBONE)
        # ====================================================================
        @in_thread(name="western_strings_brass")
        def western_strings_brass_thread():
            # ----------------------------------------------------------------
            # SECTION 1: Awakening of the Sympathetic Canopy (Bars 1-40 | 160 beats)
            # Bars 1-16 (64 beats): Deep Cello natural harmonic & pedal C2 support.
            # Bars 17-40 (96 beats): String Quartet and French Horn gently join in
            # Adaptive Just Intonation (5:4, 3:2, 7:4, 11:8), offering lyrical
            # JI counterpoint to the Oud/Ney restatement of "The Eleventh Song"
            # in Bars 25-32 (`w_idx = 4..7`).
            # ----------------------------------------------------------------
            for b_idx in range(8):
                vc_intro_s = 1.0 if b_idx < 2 else 0.72
                play_cello(p_midi(C2_HZ, 1), dur=7.6, amp=0.042 * vc_intro_s, pan=0.08, vibrato=False)
                play_natural_harmonic(C2_HZ, node_n=3 if (b_idx % 2 == 0) else 5, dur=6.0, amp=0.032 * vc_intro_s, pan=0.18)
                sleep(8.0)

            # Bars 17-40 (12 windows of 8 beats = 96 beats)
            with crescendo(0.24, 0.50, beats=96, curve="cosine"):
                for w_idx in range(12):
                    _, ws_w0, _, _ = _s1_wave_factors(64.0 + w_idx * 8.0)
                    _, ws_w1, _, _ = _s1_wave_factors(64.0 + w_idx * 8.0 + 4.0)
                    vc_p = 1 if (w_idx % 3 != 2) else 3
                    vc_scale = 0.68 if w_idx in (4, 5, 6, 7) else 1.0
                    play_cello(
                        p_midi(C2_HZ if vc_p == 1 else C1_HZ, vc_p),
                        dur=7.6,
                        amp=0.105 * ws_w0 * vc_scale,
                        pan=0.08,
                    )
                    # During w_idx = 4..7 (Bars 25-32), shape Viola, Violin, and Horn
                    # with Violin I lifted into the luminous upper octave (partials 14, 16, 18, 22)
                    if w_idx in (4, 5, 6, 7):
                        t_step = w_idx - 4
                        vla_p = [8, 9, 11, 8][t_step]
                        vn_p = [14, 16, 16, 14][t_step]
                        vn_p2 = [16, 18, 22, 16][t_step]  # Locks onto 22nd partial (F+5, 719.5 Hz) on Bar 6 of theme!
                    else:
                        vla_p = [5, 6, 7, 5, 11, 6][w_idx % 6]
                        vn_p = [10, 11, 12, 13, 14, 16][w_idx % 6]
                        vn_p2 = [11, 12, 14, 11, 16, 13][w_idx % 6]

                    ws_s1_st = 0.0
                    if w_idx >= 10:
                        sleep(0.018)
                        ws_s1_st += 0.018
                    play_viola(
                        p_midi(C2_HZ, vla_p),
                        dur=7.5 - ws_s1_st,
                        amp=0.075 * ws_w0,
                        pan=0.12,
                        detune_cents=1.5,
                    )
                    if w_idx >= 10:
                        sleep(0.018)
                        ws_s1_st += 0.018
                    play_violin(
                        p_midi(C2_HZ, vn_p),
                        dur=3.8 - ws_s1_st,
                        amp=0.075 * ws_w0,
                        pan=-0.18,
                        detune_cents=-1.5,
                    )
                    if w_idx >= 8:
                        if w_idx >= 10:
                            sleep(0.020)
                            ws_s1_st += 0.020
                        hn_p = [6, 7, 8, 11, 9, 12][w_idx % 6]
                        play_french_horn(
                            p_midi(C2_HZ, hn_p),
                            dur=7.2 - ws_s1_st,
                            amp=0.070 * ws_w0,
                            pan=-0.10,
                        )
                    sleep(4.0 - ws_s1_st)
                    play_violin(
                        p_midi(C2_HZ, vn_p2),
                        dur=3.8,
                        amp=0.078 * ws_w1,
                        pan=-0.18,
                        detune_cents=1.6,
                    )
                    sleep(4.0)

            # ----------------------------------------------------------------
            # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
            # Full Western contrapuntal architecture across the 6 Just centers.
            # On Center 0 ("C", Bars 41-48) and Center 5 ("C_return", Bars 91-98,
            # Apotheosis), states the full 4-part Just Intonation Chorale
            # (`THEME_CHORALE_JI`) via `play_theme_chorale(..., version="ji")`,
            # locking into partials 2 : 6 : 9 : 11 (`11/8`) on Bar 6 of the theme!
            # ----------------------------------------------------------------
            for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                c_scale = CENTER_DYN_SCALES[c_idx]
                # 10 bars = 40 beats per center (5 windows of 8 beats)
                bass_walk_ratios = (
                    [(1, 1), (5, 4), (11, 8), (3, 2), (1, 1)]
                    if c_idx == 5
                    else [
                        (1, 1),
                        (3, 2),
                        (5, 4),
                        (7, 4),
                        (piv_num, piv_den),
                    ]
                )
                if c_idx == 0:
                    # First 8 bars (32.0 beats): Full Just Intonation Chorale rolled bottom-up across the string/brass choir
                    _play_chorale_ji_staggered(amp=0.043, pans=(-0.18, 0.12, -0.10, 0.22))
                    win_range = [4]  # Remaining 2 pivot bars (8.0 beats) -> 32.0 + 8.0 = 40.0 beats
                else:
                    win_range = range(5)

                for win in win_range:
                    _, other_mult, _, _ = _s2_wave_factors(c_idx, win * 8.0)
                    is_last_s2_win = (c_idx == 5 and win == 4)
                    ws_arc = (0.84, 0.88, 0.90, 0.86, 0.82)[win] if c_idx == 5 else (other_mult * _s2_arc_scale(c_idx, win * 8.0))
                    b_num, b_den = bass_walk_ratios[win]
                    tb_scale = 0.72 if c_idx == 5 else 0.86
                    ws_head = 0.0
                    if (c_idx == 5 or win in (0, 2, 4)) and not (c_idx == 4 and win >= 3):
                        sleep(0.014)
                        ws_head += 0.014
                        play_bass_trombone(
                            r_midi(f0 * 0.5, b_num, b_den),
                            dur=5.6 if is_last_s2_win else 6.8,
                            amp=0.076 * c_scale * ws_arc * tb_scale,
                            pan=0.15,
                            detune_cents=-1.4,
                        )
                    horn_p1 = [8, 9, 11, 11, 12][win] if c_idx == 5 else [4, 5, 6, 7, 8][win]
                    horn_p2 = [11, 12, 11, 13, 11][win] if c_idx == 5 else [6, 7, 8, 11, 9][win]
                    sleep(0.020)
                    ws_head += 0.020
                    play_french_horn(
                        p_midi(f0, horn_p1),
                        dur=3.6 if c_idx == 5 else 3.4,
                        amp=0.068 * c_scale * ws_arc,
                        pan=-0.10,
                        detune_cents=1.5,
                    )
                    if c_idx == 5:
                        vc_steps = [
                            [(1, 1), (9, 8), (5, 4), (11, 8)],
                            [(5, 4), (11, 8), (3, 2), (7, 4)],
                            [(3, 2), (7, 4), (11, 8), (11, 8)],
                            [(11, 8), (13, 8), (3, 2), (9, 8)],
                            [(11, 8), (5, 4), (3, 2), (1, 1)],
                        ][win]
                        vla_partials = [
                            [6, 8, 9, 11],
                            [7, 9, 11, 10],
                            [8, 9, 11, 11],
                            [9, 11, 10, 9],
                            [11, 9, 8, 6],
                        ][win]
                        # Lift Apotheosis Violin descant into upper spectral crown (partials 11..24)
                        vn_win_seq = [
                            [11, 12, 14, 16, 16, 14, 16, 22],
                            [12, 14, 16, 18, 16, 18, 20, 22],
                            [14, 16, 18, 22, 22, 16, 22, 24],
                            [16, 18, 16, 22, 18, 16, 14, 16],
                            [16, 14, 12, 11, 14, 12, 11, 16],
                        ][win]
                    else:
                        vc_steps = [(1, 1), (9, 8), (5, 4), (3, 2)]
                        vla_partials = [5, 6, 7, 8] if (win % 2 == 0) else [6, 7, 11, 9]
                        vn_partials = (
                            [10, 11, 12, 13, 14, 16, 18, 16]   # F+: violins reach higher
                            if c_idx == 3
                            else ([16, 14, 13, 12, 11, 10, 9, 8] if c_idx in (2, 4) else [8, 9, 10, 11, 12, 13, 14, 16])
                        )
                    for step_q in range(4):
                        _, q_other, _, _ = _s2_wave_factors(c_idx, win * 8.0 + step_q * 2.0)
                        q_arc = ws_arc if c_idx == 5 else (q_other * _s2_arc_scale(c_idx, win * 8.0 + step_q * 2.0))
                        q_spent = ws_head if step_q == 0 else 0.012
                        if step_q > 0:
                            sleep(0.012)
                        if step_q == 2:
                            play_french_horn(
                                p_midi(f0, horn_p2),
                                dur=(2.6 if is_last_s2_win else 3.6) if c_idx == 5 else 3.4,
                                amp=0.068 * c_scale * q_arc * (1.04 if (c_idx == 5 and horn_p2 == 11) else 1.0),
                                pan=-0.10,
                                detune_cents=-1.5,
                            )
                        vc_n, vc_d = vc_steps[step_q] if c_idx == 5 else vc_steps[(win + step_q) % 4]
                        sleep(0.016)
                        q_spent += 0.016
                        play_cello(
                            r_midi(f0, vc_n, vc_d),
                            dur=1.5 if (is_last_s2_win and step_q == 3) else 1.8,
                            amp=0.082 * c_scale * q_arc * (1.03 if c_idx == 5 else 1.0),
                            pan=0.22,
                            detune_cents=1.5,
                        )
                        sleep(0.018)
                        q_spent += 0.018
                        play_viola(
                            p_midi(f0, vla_partials[step_q]),
                            dur=1.5 if (is_last_s2_win and step_q == 3) else 1.8,
                            amp=0.072 * c_scale * q_arc * (1.03 if c_idx == 5 else 1.0),
                            pan=0.12,
                            detune_cents=-1.8,
                        )
                        vn1_p = (
                            vn_win_seq[step_q * 2]
                            if c_idx == 5
                            else vn_partials[(win * 2 + step_q * 2) % len(vn_partials)]
                        )
                        vn2_p = (
                            vn_win_seq[step_q * 2 + 1]
                            if c_idx == 5
                            else vn_partials[(win * 2 + step_q * 2 + 1) % len(vn_partials)]
                        )
                        if c_idx == 5:
                            vn_dur = 0.80 if (is_last_s2_win and step_q == 3) else 0.96
                            sleep(0.018)
                            q_spent += 0.018
                            play_violin(
                                p_midi(f0, vn1_p),
                                target_note=p_midi(f0, 11) if (win == 2 and step_q == 2) else None,
                                slide_dur=0.45 if (win == 2 and step_q == 2) else None,
                                dur=1.85 if (win == 2 and step_q == 2) else vn_dur,
                                amp=0.078 * c_scale * q_arc * (1.04 if vn1_p == 11 else 1.0),
                                pan=-0.18,
                                detune_cents=1.8,
                            )
                            sleep(0.018)
                            q_spent += 0.018
                            play_violin(
                                r_midi(f0, 11, 2) if (win in (2, 3) and step_q == 2) else p_midi(f0, max(6, vn2_p - 2)),
                                dur=1.5 if (is_last_s2_win and step_q == 3) else 1.8,
                                amp=0.068 * c_scale * q_arc,
                                pan=-0.08,
                                detune_cents=-1.8,
                            )
                            sleep(1.0 - q_spent)
                            if not (win == 2 and step_q == 2):
                                sleep(0.018)
                                play_violin(
                                    p_midi(f0, vn2_p),
                                    dur=vn_dur,
                                    amp=0.074 * c_scale * q_arc * (1.04 if vn2_p == 11 else 1.0),
                                    pan=-0.18,
                                    detune_cents=1.6,
                                )
                                sleep(0.982)
                            else:
                                sleep(1.0)
                            continue
                        vn_legato = c_idx in (1, 2, 3, 4)
                        sleep(0.018)
                        q_spent += 0.018
                        play_violin(
                            p_midi(f0, vn1_p),
                            dur=1.90 if vn_legato else 0.90,
                            amp=0.072 * c_scale * q_arc,
                            pan=-0.18,
                            detune_cents=1.8,
                        )
                        sleep(1.0 - q_spent)
                        play_violin(
                            p_midi(f0, vn2_p),
                            dur=(0.90 if (win == 4 and step_q == 3) else 1.90) if vn_legato else (0.75 if (is_last_s2_win and step_q == 3) else 0.90),
                            amp=0.068 * c_scale * q_arc,
                            pan=-0.08,
                            detune_cents=-1.8,
                        )
                        sleep(1.0)

            # ----------------------------------------------------------------
            # SECTION 3A: The 24-Partial Horizon (Bars 101-110 | 40 beats = 30s)
            # Towering 24-partial spectral chord built on C1 (32.703 Hz).
            # Staggered in two overlapping 5-beat groups per 10-beat wave so the
            # orchestral horizon breathes continuously without 7.5-second dips.
            # ----------------------------------------------------------------
            with dynamics([(0, 0.76), (24, 0.88), (40, 0.26)], curve="cosine"):
                for wave in range(4):
                    # 4 waves * 10 beats = 40 beats (split into 5.0 + 5.0 beats)
                    dur_low = 6.8 if wave < 3 else 5.8
                    dur_high = 6.8 if wave < 3 else 3.6
                    # Voice Violas, Horns & Violins in partials 11, 14, 16, 22, 24, 28, 32, 44 of C1,
                    # while the bass floor spells partials 1-2-3 (sub C1, Cello C2, Trombone G2).
                    sleep(0.016)
                    play_bass_trombone(p_midi(C1_HZ, 3), dur=dur_low, amp=0.036, pan=0.15)
                    sleep(0.020)
                    play_cello(p_midi(C1_HZ, 2), dur=dur_low, amp=0.032, pan=0.22, detune_cents=1.2)
                    sleep(0.022)
                    play_viola(p_midi(C1_HZ, 11), dur=dur_low, amp=0.064, pan=0.12, detune_cents=1.5)
                    sleep(0.022)
                    play_viola(p_midi(C1_HZ, 16), dur=dur_low, amp=0.058, pan=0.08, detune_cents=-1.5)
                    sleep(0.024)
                    play_violin(p_midi(C1_HZ, 22), dur=dur_low, amp=0.068, pan=-0.16, detune_cents=1.4)
                    sleep(0.024)
                    play_violin(p_midi(C1_HZ, 32), dur=dur_low, amp=0.054, pan=-0.24, detune_cents=-1.4)
                    sleep(5.0 - 0.128)
                    # Sub-wave B (beat 5.0): staggered bottom-up across Horns & Violins
                    sleep(0.018)
                    play_french_horn(p_midi(C1_HZ, 11), dur=dur_high, amp=0.054, pan=-0.10, detune_cents=1.4)
                    sleep(0.022)
                    play_french_horn(p_midi(C1_HZ, 14), dur=dur_high, amp=0.048, pan=-0.06, detune_cents=-1.4)
                    sleep(0.022)
                    play_violin(p_midi(C1_HZ, 20), dur=dur_high, amp=0.062, pan=-0.18, detune_cents=1.6)
                    sleep(0.022)
                    play_violin(p_midi(C1_HZ, 24), dur=dur_high, amp=0.062, pan=-0.12, detune_cents=-1.6)
                    sleep(0.024)
                    play_violin(p_midi(C1_HZ, 28 if wave % 2 == 0 else 32), dur=dur_high, amp=0.058, pan=-0.22, detune_cents=1.8)
                    sleep(0.024)
                    play_violin(p_midi(C1_HZ, 44), dur=dur_high, amp=0.048, pan=-0.28, detune_cents=-1.2)
                    sleep(5.0 - 0.132)

            # ----------------------------------------------------------------
            # SECTION 3B: Coda (Bars 111-120 | 40 beats = 30s) — Human performers silent
            # ----------------------------------------------------------------
            sleep(40.0)

        # ====================================================================
        # THREAD 6: THE 8 WORDLESS VOICES (VOCAL CONSORT & KHOOMEI SINGERS)
        # ====================================================================
        @in_thread(name="vocal_consort")
        def vocal_consort_thread():
            # ----------------------------------------------------------------
            # SECTION 1: Awakening of the Sympathetic Canopy (Bars 1-40 | 160 beats)
            # Bars 1-24 (96 beats): Quiet rest as soloists & canopy converse.
            # Bars 25-40 (64 beats): Wordless voices enter in the Center Clearing,
            # illuminating vowels u -> o -> a -> e -> i on partials 4, 7, 8, 11.
            # ----------------------------------------------------------------
            sleep(96.0)

            vowel_pairs_s1 = [("u", "o"), ("o", "a"), ("a", "e"), ("e", "i")]
            with crescendo(0.22, 0.48, beats=64, curve="cosine"):
                for v_idx in range(8):
                    _, vc_w, _, _ = _s1_wave_factors(96.0 + v_idx * 8.0)
                    v_start, v_end = vowel_pairs_s1[v_idx % 4]
                    vc_s1_lag = 0.05 if v_idx >= 6 else 0.0
                    if vc_s1_lag > 0.0:
                        sleep(vc_s1_lag)
                    v_voices = [(11, 0.08), (16, -0.16)] if v_idx < 4 else [(7, 0.15), (8, -0.12), (11, 0.08), (16, -0.16)]
                    for p, pan_v in v_voices:
                        play_vocal_consort(
                            p_midi(C2_HZ, p),
                            dur=7.5,
                            vowel=v_start,
                            target_vowel=v_end,
                            amp=(0.040 if p not in (11, 16) else 0.056) * vc_w,
                            pan=pan_v,
                            detune_cents=1.5 if pan_v > 0 else -1.5,
                        )
                        sleep(0.03)
                    kh_lag = 0.0
                    if v_idx >= 5 and v_idx % 2 == 1:
                        if v_idx >= 6:
                            sleep(0.03)
                            kh_lag = 0.03
                        play_khoomei(
                            f0_hz=C2_HZ,
                            harmonic_n=11,
                            dur=7.5,
                            vowel=v_start,
                            target_vowel=v_end,
                            amp=0.052 * vc_w,
                            pan=0.0,
                        )
                    sleep(8.0 - 0.03 * len(v_voices) - vc_s1_lag - kh_lag)

            # ----------------------------------------------------------------
            # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
            # 8 Wordless Voices sing radiant polyphonic vowel arches across all
            # 6 harmonic centers, joined by Tuvan Khoomei overtone singers.
            # ----------------------------------------------------------------
            vowels_cycle = [("u", "o"), ("o", "a"), ("a", "e"), ("e", "i"), ("i", "o")]
            for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                c_scale = CENTER_DYN_SCALES[c_idx]
                # 5 windows of 8 beats = 40 beats per center
                for win in range(5):
                    _, other_mult, _, _ = _s2_wave_factors(c_idx, win * 8.0)
                    v1, v2 = (
                        [("o", "a"), ("a", "e"), ("a", "o"), ("o", "i"), ("i", "o")][win]
                        if c_idx == 5
                        else vowels_cycle[win]
                    )
                    is_last_s2_win = (c_idx == 5 and win == 4)
                    vc_arc = (0.82, 0.86, 0.90, 0.86, 0.80)[win] if c_idx == 5 else (other_mult * _s2_arc_scale(c_idx, win * 8.0))
                    if c_idx == 5:
                        consort_partials = [
                            [(8, -0.24, 0.040), (11, -0.10, 0.060), (16, 0.16, 0.054)],
                            [(9, -0.24, 0.042), (11, -0.10, 0.062), (16, 0.16, 0.056)],
                            [(8, -0.26, 0.042), (11, 0.24, 0.064), (16, -0.12, 0.052), (22, 0.14, 0.054)],
                            [(9, -0.24, 0.042), (11, -0.10, 0.062), (16, 0.16, 0.054)],
                            [(8, -0.24, 0.040), (11, -0.10, 0.060), (16, 0.16, 0.050)],
                        ][win]
                    elif c_idx == 0:
                        consort_partials = [
                            (8, -0.22, 0.038),
                            (11, 0.10, 0.056),
                            (12 if win % 2 == 0 else 16, 0.22, 0.042),
                        ]
                    else:
                        # Tier 3 open upper JI vocal triads (partials 8, 9/12, 11, 16), clearing 250-500 Hz
                        consort_partials = [
                            (8, -0.24, 0.038),
                            (12 if win % 2 == 0 else 9, 0.24, 0.040),
                            (11, 0.10, 0.056),
                        ]
                    sleep(0.048)
                    vc_s2_spent = 0.048
                    for p_num, pan_v, amp_v in consort_partials:
                        play_vocal_consort(
                            p_midi(f0, p_num),
                            dur=5.4 if is_last_s2_win else 6.8,
                            vowel=v1,
                            target_vowel=v2,
                            amp=amp_v * c_scale * vc_arc,
                            pan=pan_v,
                            detune_cents=1.6 if pan_v > 0 else -1.6,
                        )
                        sleep(0.038)
                        vc_s2_spent += 0.038
                    if c_idx in (0, 3, 5) and win in (0, 2):
                        play_khoomei(
                            f0_hz=f0,
                            harmonic_n=11,
                            dur=5.4 if is_last_s2_win else 6.4,
                            vowel=v1,
                            target_vowel=v2,
                            amp=0.046 * c_scale * vc_arc,
                            pan=0.0,
                        )
                    sleep(8.0 - vc_s2_spent)

            # ----------------------------------------------------------------
            # SECTION 3A: The 24-Partial Horizon (Bars 101-110 | 40 beats = 30s)
            # The 8 voices and Khoomei singers crown the 24-partial chord on C1,
            # staggered in two overlapping 5-beat choirs across each 10-beat wave so
            # the vocal arch sustains seamlessly without 7.5-second dips.
            # ----------------------------------------------------------------
            horizon_vowels = [("u", "o"), ("o", "a"), ("a", "e"), ("e", "i")]
            with dynamics([(0, 0.82), (24, 0.96), (40, 0.32)], curve="cosine"):
                for wave in range(4):
                    # 4 waves * 10 beats = 40 beats (split into 5.0 + 5.0 beats)
                    dur_a = 6.8 if wave < 3 else 5.8
                    dur_b = 6.6 if wave < 3 else 3.6
                    v1, v2 = horizon_vowels[wave]
                    # Voice Section 3A Vocal Consort across partials 11, 14, 16, 22, 24, 32 of C1 (359-1046 Hz)
                    vocal_group_a = [
                        (11, -0.24, 0.058),
                        (16, 0.22, 0.054),
                        (22, 0.0, 0.068),  # Heart of the chord: 11th Harmonic (719.5 Hz & 359.7 Hz)
                    ]
                    vocal_group_b = [
                        (14, -0.22, 0.048),
                        (24, 0.22, 0.052),
                        (32, -0.10, 0.046),
                    ]
                    sleep(0.045)
                    vca_spent = 0.045
                    for p_num, pan_v, amp_v in vocal_group_a:
                        play_vocal_consort(
                            p_midi(C1_HZ, p_num),
                            dur=dur_a,
                            vowel=v1,
                            target_vowel=v2,
                            amp=amp_v,
                            pan=pan_v,
                            detune_cents=1.5 if pan_v >= 0 else -1.5,
                        )
                        sleep(0.036)
                        vca_spent += 0.036
                    sleep(5.0 - vca_spent)
                    sleep(0.045)
                    vcb_spent = 0.045
                    for p_num, pan_v, amp_v in vocal_group_b:
                        play_vocal_consort(
                            p_midi(C1_HZ, p_num),
                            dur=dur_b,
                            vowel=v1,
                            target_vowel=v2,
                            amp=amp_v,
                            pan=pan_v,
                            detune_cents=1.5 if pan_v >= 0 else -1.5,
                        )
                        sleep(0.036)
                        vcb_spent += 0.036
                    play_khoomei(
                        f0_hz=C2_HZ,
                        harmonic_n=11,
                        dur=dur_b,
                        vowel=v1,
                        target_vowel=v2,
                        amp=0.048,
                        pan=-0.04,
                    )
                    sleep(5.0 - vcb_spent)

            # ----------------------------------------------------------------
            # SECTION 3B: Fade to the Eleventh (Bars 111-120 | 40 beats = 30s)
            # A solo harmonic voice and pure sinusoidal 11th-harmonic whistle hold
            # ONLY the 11th harmonic (F+4 = 359.733 Hz & F+5 = 719.466 Hz) alongside
            # the overhead sympathetic string, crossfading and dying into silence by 6:00.
            # ----------------------------------------------------------------
            # Beats 0..16 (5:30-5:42): Solo voice on F+4 (359.73 Hz) + pure F+5 (719.47 Hz) overtone
            for v_step, (v_amp, s_amp) in enumerate([(0.044, 0.034), (0.032, 0.030)]):
                play_vocal_consort(
                    p_midi(C1_HZ, 11),
                    dur=8.8,
                    vowel="o" if v_step == 0 else "u",
                    target_vowel="u",
                    amp=v_amp,
                    pan=0.0,
                    detune_cents=0.0,
                    send=0.035,  # light hall: choir_ooh natural vibrato pumps the reverb (default 0.14)
                )
                play_hz(
                    C2_HZ * 11.0,
                    synth="sine",
                    attack=1.8,
                    sustain=4.5,
                    release=2.8,
                    vibrato_rate=4.0,
                    vibrato_depth=0.0,  # no vibrato: avoids hall-comb L/R wobble on exposed pure sine
                    vibrato_delay=0.3,
                    amp=s_amp,
                    pan=0.0,
                )
                sleep(8.0)

            # Beats 16..28 (5:42-5:51 = 12 beats): Solo voice dissolves into pure 11th-harmonic sine
            play_vocal_consort(
                p_midi(C1_HZ, 11),
                dur=9.2,
                vowel="u",
                target_vowel="u",
                amp=0.020,
                pan=0.0,
                detune_cents=0.0,
                send=0.035,  # light hall: choir_ooh natural vibrato pumps the reverb (default 0.14)
            )
            play_hz(
                C1_HZ * 11.0,
                synth="sine",
                attack=2.2,
                sustain=6.4,
                release=4.0,
                vibrato_rate=3.6,
                vibrato_depth=0.0,  # no vibrato: avoids hall-comb L/R wobble on exposed pure sine
                amp=0.026,
                pan=-0.04,
            )
            play_hz(
                C2_HZ * 11.0,
                synth="sine",
                attack=2.2,
                sustain=6.4,
                release=4.0,
                vibrato_rate=3.8,
                vibrato_depth=0.0,  # no vibrato: avoids hall-comb L/R wobble on exposed pure sine
                amp=0.024,
                pan=0.04,
            )
            sleep(12.0)

            # Beats 28..40 (5:51-6:00 = 12 beats): Pure sine 11th harmonic dying into -inf dBFS silence
            play_hz(
                C1_HZ * 11.0,
                synth="sine",
                attack=1.8,
                sustain=3.0,
                release=4.0,
                amp=0.015,
                pan=0.0,
            )
            play_hz(
                C2_HZ * 11.0,
                synth="sine",
                attack=1.8,
                sustain=2.6,
                release=4.0,
                amp=0.012,
                pan=0.0,
            )
            sleep(12.0)

        # ====================================================================
        # THREAD 7: PERCUSSION & RESONANT BELLS (DAF, TAIKO, BRONZE BOWLS)
        # ====================================================================
        @in_thread(name="percussion_pulse")
        def percussion_pulse_thread():
            # ----------------------------------------------------------------
            # SECTION 1: Awakening of the Sympathetic Canopy (Bars 1-40 | 160 beats)
            # Sparse, ceremonial Bronze Singing Bowls tuned to the 8th and 11th
            # harmonics of C2, joined by quiet Daf & Taiko heartbeat in Bars 25-40.
            # ----------------------------------------------------------------
            with crescendo(0.36, 0.76, beats=160, curve="cosine"):
                for b_idx in range(12):
                    _, pc_w, _, _ = _s1_wave_factors(b_idx * 8.0)
                    bowl_s = 1.0 if b_idx < 2 else 0.68
                    bowl_p = 8 if (b_idx % 2 == 0) else 11
                    play_bronze_bowl(
                        p_midi(C2_HZ, bowl_p),
                        dur=7.5,
                        amp=0.056 * pc_w * bowl_s,
                        pan=PAN_EAST_INNER + 0.10,
                    )
                    sleep(8.0)

                # Bars 25-40 (8 two-bar units = 64 beats): gentle pulse awakening
                for b_idx in range(8):
                    _, pc_w, _, _ = _s1_wave_factors(96.0 + b_idx * 8.0)
                    pc_ch = pc_w * (0.58 if b_idx < 4 else 0.68)
                    if b_idx >= 4:
                        play_taiko(amp=0.066 * pc_ch, pan=PAN_EAST_INNER + 0.15)
                    if b_idx % 2 == 0:
                        play_bronze_bowl(p_midi(C2_HZ, 11), dur=7.5, amp=0.048 * pc_ch, pan=PAN_EAST_INNER)
                    # First 4 units: heartbeat only (dum, no tak) so the pulse is born bare;
                    # last 4 units: full dum-tak; final unit ends with a tak pickup into Bar 41.
                    bare = b_idx < 4
                    sleep(1.0)
                    play_daf(amp=0.068 * pc_ch, low=True, pan=PAN_ME_INNER - 0.15)
                    sleep(2.0)
                    if not bare:
                        play_daf(amp=0.056 * pc_ch, low=False, pan=PAN_ME_INNER - 0.15)
                    sleep(1.0)
                    play_daf(amp=0.066 * pc_ch, low=True, pan=PAN_ME_INNER - 0.15)
                    sleep(2.0)
                    if b_idx == 7:
                        for f_i, f_amp in enumerate((0.048, 0.054, 0.060, 0.068)):
                            play_daf(amp=f_amp * pc_ch, low=(f_i == 3), pan=PAN_ME_INNER - 0.15)
                            sleep(0.5)
                    else:
                        if not bare:
                            play_daf(amp=0.052 * pc_ch, low=False, pan=PAN_ME_INNER - 0.15)
                        sleep(2.0)

            # ----------------------------------------------------------------
            # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
            # Middle Eastern Daf iq'a rhythmic cycle (8-beat Maqsum/Masmoudi weave)
            # + East Asian Taiko pillars and Tuned Bronze Bowls on each Just center.
            # ----------------------------------------------------------------
            for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                c_scale = CENTER_DYN_SCALES[c_idx]
                # 5 two-bar cycles of 8 beats = 40 beats per center
                for cyc in range(5):
                    _, other_mult, _, _ = _s2_wave_factors(c_idx, cyc * 8.0)
                    p_scale = c_scale * ((0.82, 0.85, 0.86, 0.84, 0.80)[cyc] if c_idx == 5 else (other_mult * _s2_arc_scale(c_idx, cyc * 8.0)))
                    # Beat 0.0: Taiko on cycles 0, 2, 4 (plus cycle 1, 3 in c_idx == 5 Apotheosis), resting in Bars 89-90 hush
                    if (cyc in (0, 2, 4) or c_idx == 5) and not (c_idx == 4 and cyc == 4):
                        play_taiko(amp=0.095 * p_scale, pan=PAN_EAST_OUTER * 0.7)
                    else:
                        play_daf(amp=0.088 * p_scale, low=True, pan=PAN_ME_OUTER * 0.6)
                    if c_idx == 5:
                        bowl_p = [11, 9, 11, 12, 11][cyc]
                        play_bronze_bowl(
                            p_midi(f0, bowl_p),
                            dur=7.5 if cyc < 4 else 5.8,
                            amp=0.056 * p_scale,
                            pan=PAN_EAST_OUTER * 0.65 if (cyc % 2 == 0) else -PAN_EAST_OUTER * 0.55,
                        )
                        if cyc == 2:
                            play_bronze_bowl(
                                r_midi(f0, 11, 2),
                                dur=7.5,
                                amp=0.052 * p_scale,
                                pan=0.0,
                            )
                    elif cyc in (0, 3):
                        bowl_partial = 8 if cyc == 0 else 11
                        play_bronze_bowl(
                            p_midi(f0, bowl_partial),
                            dur=7.5,
                            amp=0.054 * p_scale,
                            pan=PAN_EAST_OUTER * 0.65,
                        )
                    # Density follows the center arc instead of 25 identical cycles:
                    #   C (0, under the chorale): dums only, plain
                    #   G (1) / D (4): standard iqa'
                    #   E (2): + ghost taks
                    #   F+ (3, 11th-Harmonic center) & C_return (5): + ghost taks + 16th tak runs
                    # The last cycle of each center (pivot bars) closes with a tak-run fill.
                    plain = (c_idx == 0 and cyc < 4)
                    ghosts = c_idx in (2, 3, 5)
                    runs = c_idx in (3, 5)
                    pivot_fill = (cyc == 4 and c_idx < 5)
                    sleep(0.5)
                    if ghosts:
                        play_daf(amp=0.038 * p_scale, low=False, pan=PAN_ME_OUTER * 0.6)
                    sleep(0.5)
                    # Beat 1.0: Dum (1.0)
                    play_daf(amp=0.082 * p_scale, low=True, pan=PAN_ME_OUTER * 0.6)
                    sleep(1.0)
                    # Beat 2.0: Tak (1.0)
                    if not plain:
                        play_daf(amp=0.070 * p_scale, low=False, pan=PAN_ME_OUTER * 0.6)
                    sleep(1.0)
                    # Beat 3.0: Tak (0.5) + Tak (0.5)  [16th run on intensified centers]
                    if runs:
                        for r_i in range(4):
                            play_daf(amp=(0.058 - 0.004 * r_i) * p_scale, low=False, pan=PAN_ME_OUTER * 0.6)
                            sleep(0.25)
                    else:
                        if not plain:
                            play_daf(amp=0.062 * p_scale, low=False, pan=PAN_ME_OUTER * 0.6)
                        sleep(0.5)
                        if not plain:
                            play_daf(amp=0.056 * p_scale, low=False, pan=PAN_ME_OUTER * 0.6)
                        sleep(0.5)
                    # Beat 4.0: Dum (1.5) (reinforced by Taiko at the Bar 96 Apex!)
                    if c_idx == 5 and cyc == 2:
                        play_taiko(amp=0.072 * p_scale, pan=PAN_EAST_OUTER * 0.7)
                    play_daf(amp=0.085 * p_scale, low=True, pan=PAN_ME_OUTER * 0.6)
                    sleep(1.5)
                    # Beat 5.5: Tak (0.5)
                    if not plain:
                        play_daf(amp=0.065 * p_scale, low=False, pan=PAN_ME_OUTER * 0.6)
                    sleep(0.5)
                    # Beat 6.0: Dum (1.0)
                    play_daf(amp=0.078 * p_scale, low=True, pan=PAN_ME_OUTER * 0.6)
                    sleep(1.0)
                    # Beat 7.0: Tak (1.0)  |  pivot bars: crescendo tak run into the new center
                    if pivot_fill:
                        for f_i in range(4):
                            play_daf(amp=(0.050 + 0.008 * f_i) * p_scale, low=(f_i == 3), pan=PAN_ME_OUTER * 0.6)
                            sleep(0.25)
                    else:
                        if not plain:
                            play_daf(amp=0.068 * p_scale, low=False, pan=PAN_ME_OUTER * 0.6)
                        sleep(1.0)

            # ----------------------------------------------------------------
            # SECTION 3A: The 24-Partial Horizon (Bars 101-110 | 40 beats = 30s)
            # Ceremonial Taiko downbeats and shimmering Bronze Bowls tuned to
            # partials 11 and 16 of C1, staggered cleanly across each 10-beat wave.
            # ----------------------------------------------------------------
            for wave in range(4):
                # 4 waves * 10 beats = 40 beats
                amp_scale = (0.78, 0.86, 0.92, 0.40)[wave]
                play_taiko(amp=0.085 * amp_scale, pan=PAN_EAST_INNER + 0.15)
                sleep(2.0)
                play_bronze_bowl(
                    p_midi(C1_HZ, 11),
                    dur=8.0 if wave < 3 else 5.5,
                    amp=0.052 * amp_scale,
                    pan=PAN_EAST_INNER,
                )
                sleep(4.0)
                if wave < 3:
                    play_daf(amp=0.068 * amp_scale, low=True, pan=PAN_ME_INNER - 0.15)
                    play_bronze_bowl(
                        p_midi(C1_HZ, 16),
                        dur=4.5,
                        amp=0.042 * amp_scale,
                        pan=-PAN_EAST_INNER,
                    )
                sleep(4.0)

            # ----------------------------------------------------------------
            # SECTION 3B: Coda (Bars 111-120 | 40 beats = 30s) — Human performers silent
            # ----------------------------------------------------------------
            sleep(40.0)

        # ====================================================================
        # THREAD 8: PHASE-LOCKED SUB-BASS & WARM FUNDAMENTAL FOUNDATION
        # ====================================================================
        @in_thread(name="sub_bass_foundation")
        def sub_bass_foundation_thread():
            # ----------------------------------------------------------------
            # SECTION 1: Awakening of the Sympathetic Canopy (Bars 1-40 | 160 beats)
            # Bars 1-24 (96 beats): Deep C1 (32.703 Hz) & C2 (65.406 Hz) sub-pedal
            # emerging from pp stillness.
            # Bars 25-40 (64 beats): Locks into the Taiko & Daf heartbeat.
            # ----------------------------------------------------------------
            for b_idx in range(12):
                _, _, bed_w, _ = _s1_wave_factors(b_idx * 8.0)
                s1a_amp = (0.024 + 0.003 * b_idx) * bed_w
                if b_idx < 2:
                    play_sub_weight(C1_HZ, dur=7.6, amp=s1a_amp, cutoff=90.0)
                    _play_warm_bass_body(C2_HZ, dur=7.4, amp=s1a_amp * 1.45)
                else:
                    # Chamber intimacy (Bars 5-24): whisper C1 sub-air only, leaving acoustic Cello C2 unmasked
                    play_sub_weight(C1_HZ, dur=7.6, amp=s1a_amp * 0.42, cutoff=86.0)
                sleep(8.0)

            for b_idx in range(8):
                _, _, bed_w, _ = _s1_wave_factors(96.0 + b_idx * 8.0)
                s1b_amp = (0.056 + 0.004 * b_idx) * bed_w * 0.48
                play_sub_weight(C1_HZ, dur=3.8, amp=s1b_amp * 0.85, cutoff=90.0)
                _play_warm_bass_body(C2_HZ, dur=3.6, amp=s1b_amp * 0.45)
                sleep(4.0)
                play_sub_weight(C1_HZ * 1.5 if (b_idx % 2 == 1) else C1_HZ, dur=3.6, amp=s1b_amp * 0.72, cutoff=90.0)
                sleep(4.0)

            # ----------------------------------------------------------------
            # SECTION 2: Polymodal Convergence (Bars 41-100 | 240 beats)
            # Tracks the 6 Just Intonation modulation centers (C -> G -> E -> F+ [11/8] -> D -> C)
            # in the 32-49 Hz sub-bass octave (f0 * 0.5) and 65-98 Hz bass octave (f0),
            # surging at the Bars 91-98 Grand Apotheosis.
            # ----------------------------------------------------------------
            for c_idx, (c_name, f0, piv_num, piv_den) in enumerate(MODULATION_CENTERS):
                c_scale = CENTER_DYN_SCALES[c_idx]
                sub_f0 = f0 * 0.5  # 32.7-49.1 Hz sub-fundamental (20-60 Hz band)
                bass_f0 = f0       # 65.4-98.1 Hz bass fundamental (60-250 Hz band)
                for cyc in range(5):
                    # 5 two-bar cycles * 8.0 beats = 40.0 beats per center
                    _, _, bed_mult, _ = _s2_wave_factors(c_idx, cyc * 8.0)
                    if c_idx == 5:
                        apotheosis_boost = (0.84, 0.88, 0.90, 0.86, 0.82)[cyc]
                    elif c_idx == 4 and cyc >= 3:
                        # Hold sub-bass slightly back in Bars 87-90 (04:18-04:30) while upper/mid ensemble surges
                        apotheosis_boost = bed_mult * (0.78 if cyc == 3 else 0.70)
                    else:
                        apotheosis_boost = bed_mult * _s2_arc_scale(c_idx, cyc * 8.0)
                    eff_scale = c_scale * apotheosis_boost
                    # Tier 1: trim synthetic triangle/sine bass body to a whisper so bowed Cello & Trombone speak purely
                    body_trim = 0.20 if c_idx == 0 else (0.24 if c_idx == 5 else 0.22)
                    if c_idx == 5:
                        # Harmonic bass progression for the 04:30-05:00 Culmination:
                        # C -> E (5/4) -> G (3/2) & F+ (11/8 Apex!) -> F+ (11/8) & G (3/2) -> C (1/1)
                        b_mult_1 = (1.0, 1.25, 1.5, 1.375, 1.375)[cyc]
                        b_mult_2 = (1.25, 1.375, 1.375, 1.5, 1.0)[cyc]
                    else:
                        b_mult_1 = 1.0
                        b_mult_2 = 1.25 if cyc % 2 == 1 else 1.0
                    # Beat 0.0 (4.0 beats)
                    play_sub_weight(sub_f0 * b_mult_1, dur=3.85, amp=(0.078 if c_idx in (0, 5) else 0.082) * eff_scale, cutoff=95.0)
                    _play_warm_bass_body(bass_f0 * b_mult_1, dur=3.65, amp=0.135 * eff_scale * body_trim)
                    sleep(4.0)
                    # Beat 4.0 (4.0 beats)
                    play_sub_weight(sub_f0 * b_mult_2, dur=3.75, amp=(0.070 if c_idx in (0, 5) else 0.074) * eff_scale, cutoff=95.0)
                    _play_warm_bass_body(
                        bass_f0 * b_mult_2,
                        dur=3.55,
                        amp=0.120 * eff_scale * body_trim,
                    )
                    sleep(4.0)

            # ----------------------------------------------------------------
            # SECTION 3A: The 24-Partial Horizon (Bars 101-110 | 40 beats = 30s)
            # Pure phase-locked C1 = 32.703 Hz spectral/organ fundamental pillar anchoring
            # all 24 harmonics in 20-60 Hz without muddying 60-250 Hz or 250-800 Hz.
            # ----------------------------------------------------------------
            for wave in range(4):
                w_scale = (0.94, 1.00, 1.06, 0.74)[wave]
                _play_c1_fundamental_pillar(dur=5.4, amp_c1=0.098 * w_scale, amp_c2=0.018 * w_scale)
                sleep(5.0)
                _play_c1_fundamental_pillar(dur=5.4, amp_c1=0.092 * w_scale, amp_c2=0.015 * w_scale)
                sleep(5.0)

            # ----------------------------------------------------------------
            # SECTION 3B: Fade to the Eleventh (Bars 111-120 | 40 beats = 30s)
            # Long resonant C1 fundamental decay supporting the overhead Sympathetic Canopy.
            # ----------------------------------------------------------------
            for f_scale in (0.62, 0.44, 0.28, 0.15, 0.05):
                _play_c1_fundamental_pillar(dur=8.4, amp_c1=0.088 * f_scale, amp_c2=0.012 * f_scale)
                sleep(8.0)

        # ====================================================================
        # MAIN TIMELINE: THREE-SECTION NARRATIVE FORM (120 BARS = 360.0s)
        # ====================================================================
        with section("awakening_of_the_sympathetic_canopy", bars=40):
            sleep(bars(40))

        with section("polymodal_convergence", bars=60):
            sleep(bars(60))

        with section("the_24_partial_horizon", bars=20):
            sleep(bars(20))
