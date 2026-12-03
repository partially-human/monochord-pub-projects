"""
The Eleventh Harmonic — Movement III: The Algorithmic Mirror
============================================================
Duration: 4:12.5 (252.5s | 454.0 beats across 96 -> 108 -> 112 -> 112.5 BPM)

Architecture:
  1. The Doppelgangers & Uncanny Clones (0:00–0:57.5 | Beats 0.0–92.0 @ 96 BPM)
     - 1A (Beats 0.0–72.0): Glassy tritone remnant (`C5 / F#5`) from Movement II
       decaying into close-mic breath, solo weeping Kamancheh, Cello-Kamancheh
       microtonal dialogue, and chamber trio answered by uncanny AI clones and
       electromagnetic Fluid Piano microtonal bends.
     - 1B (Beats 72.0–92.0): Sub-drop transition into shimmering microtonal eighth-note
       Fluid Piano arpeggios, flanger-modulated AI clones, and digital grain flickers.
  2. Polyrhythmic Swarm & Recursive Overfitting (0:57.5–2:52.5 | Beats 92.0–304.0 @ 108 -> 112 BPM)
     - Polyrhythmic Fluid Piano tuplets (`5..11` notes per 4-beat bar), microtonal canon
       escalation across the human soloists, recursive AI swarms (`bitcrusher`, `slicer`,
       Shepard-Risset spiral), sub-bass weight, Taiko & Daf impacts, and a hushed dynamic
       valley (`Beats 276.0–296.0`) before surging into Section 3.
  3. The False Utopia & Power-Relay Cutoff (2:52.5–4:12.5 | Beats 304.0–454.0 @ 112.5 BPM)
     - 3A (Beats 304.0–334.0): Quantization snap onto a rigid 12-TET grid while live
       players gasp for breath underneath.
     - 3B (Beats 334.0–452.0): Sterile Consonance — hyper-polished auto-tuned synthetic
       choir and orchestral wall, glittering 16th-note piano toccata, and deep synthetic
       sub-foundation while live musicians strain in microtonal resistance underneath.
     - 3C (Beats 452.0–454.0): Physical power-relay switch cutoff at `Beat 452.0`,
       leaving ~1.07s of unamplified room ring and human breath.
"""

import math
import os
import sys
from contextlib import contextmanager

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from monochord import *
from palette import *
from palette import _dry_send_override, _sample_instrument_human, _INST_GAIN_SCALES, play_kamancheh_rebodied


def breath(beats=1.0, amp=0.05, cutoff=2400.0, pan=0.0, **kwargs):
    """Non-blocking filtered breath noise swell over `beats`."""
    b = max(0.05, float(beats))
    play(
        "C4",
        synth="pink_noise",
        body="voice",
        attack=b * 0.35,
        sustain=b * 0.35,
        release=b * 0.30,
        cutoff=float(cutoff),
        amp=float(amp),
        pan=float(pan),
        **kwargs,
    )


def riser(beats=8.0, start_freq=200.0, end_freq=3000.0, curve="exponential", resonance=0.5, amp=0.08, pan=0.0, **kwargs):
    """Non-blocking filter-swept noise and harmonic riser over `beats`."""
    b = max(0.2, float(beats))
    f0 = max(30.0, float(start_freq))
    f1 = max(60.0, float(end_freq))
    f_mid = math.sqrt(f0 * f1) if curve == "exponential" else 0.5 * (f0 + f1)
    cut_env = [(0.0, f0), (b * 0.5, f_mid), (b, f1)]
    play(
        "C4",
        synth="pink_noise",
        attack=b * 0.65,
        sustain=b * 0.30,
        release=0.05,
        cutoff=cut_env,
        res=min(0.85, max(0.0, float(resonance))),
        amp=float(amp) * 0.65,
        pan=float(pan),
        **kwargs,
    )
    play_hz(
        f0,
        target_hz=f1,
        slide_dur=b * 0.96,
        synth="saw",
        attack=b * 0.60,
        sustain=b * 0.35,
        release=0.05,
        cutoff=cut_env,
        res=min(0.80, max(0.0, float(resonance) * 0.75)),
        amp=float(amp) * 0.38,
        pan=float(pan),
        **kwargs,
    )

live_thread = in_thread

OUTPUT_WAV = os.path.abspath(os.path.join(_HERE, "render", "mvt3_algorithmic_mirror.wav"))

# Spatial stage positions for Movement III soloists & ensemble
PAN_KAMA = -0.42
PAN_SHAKU = 0.42
PAN_NEY = -0.34
PAN_VN1 = -0.26
PAN_VLA = 0.24
PAN_VC = 0.16
PAN_OUD = -0.52
PAN_GUQIN = 0.52
PAN_SHENG = 0.36
PAN_PIANO_L = -0.32
PAN_PIANO_R = 0.32
PAN_MARIMBA = -0.28
PAN_DAF = -0.18

# Focused center-stage human soloist consortium (contrasting wide synthetic AI clones)
PAN_HUMAN_KAMA = -0.16
PAN_HUMAN_SHAKU = 0.16
PAN_HUMAN_NEY = -0.10
PAN_HUMAN_VN1 = -0.20
PAN_HUMAN_VLA = 0.18
PAN_HUMAN_VC = 0.10
PAN_HUMAN_OUD = -0.24
PAN_HUMAN_GUQIN = 0.24
PAN_HUMAN_HORN = -0.14


def play_pure_kamancheh(note, dur=1.5, amp=0.20, pan=PAN_HUMAN_KAMA, **kwargs):
    """Pure un-synthesized close-mic Kamancheh multisample (zero formant synth grit or distortion, open 1-6 kHz bow sheen)."""
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", min(0.085, float(dur) * 0.14))
    kwargs.setdefault("sustain", max(0.0, float(dur) * 0.70))
    kwargs.setdefault("release", max(0.24, float(dur) * 0.35))
    _sample_instrument_human(
        "kamancheh",
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["kamancheh"] * 1.18,
        cutoff=12500.0,
        **kwargs,
    )


def _play_pure_kamancheh_04(
    note,
    dur: float = 1.5,
    amp: float = 0.20,
    pan: float = PAN_HUMAN_KAMA,
    **kwargs,
) -> None:
    """Rebodied Persian Kamancheh (`kamancheh_rebodied` + octave overtone sheen + post-slide tahrir)."""
    play_kamancheh_rebodied(note, dur=dur, amp=amp, pan=pan, trim=1.189, dry_send=None, **kwargs)


def play_pure_shakuhachi(note, dur=2.0, amp=0.20, pan=PAN_HUMAN_SHAKU, **kwargs):
    """Pure un-synthesized close-mic Shakuhachi multisample with natural bamboo breath presence."""
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", min(0.09, float(dur) * 0.14))
    kwargs.setdefault("sustain", max(0.0, float(dur) * 0.68))
    kwargs.setdefault("release", max(0.28, float(dur) * 0.36))
    _sample_instrument_human(
        "shakuhachi",
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["shakuhachi"] * 1.22,
        cutoff=12800.0,
        **kwargs,
    )


def play_pure_ney(note, dur=1.5, amp=0.20, pan=PAN_HUMAN_NEY, **kwargs):
    """Pure un-synthesized close-mic Ney reed flute multisample with open breath edge."""
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", min(0.08, float(dur) * 0.14))
    kwargs.setdefault("sustain", max(0.0, float(dur) * 0.68))
    kwargs.setdefault("release", max(0.24, float(dur) * 0.35))
    _sample_instrument_human(
        "ney",
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["ney"] * 1.15,
        cutoff=12800.0,
        **kwargs,
    )


def play_pure_violin(note, dur=1.5, amp=0.18, pan=PAN_HUMAN_VN1, **kwargs):
    """Pure un-synthesized close-mic Violin multisample with open upper-harmonic sheen."""
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", min(0.09, float(dur) * 0.15))
    kwargs.setdefault("sustain", max(0.0, float(dur) * 0.70))
    kwargs.setdefault("release", max(0.22, float(dur) * 0.35))
    _sample_instrument_human(
        "violin",
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["violin"] * 1.15,
        cutoff=13000.0,
        **kwargs,
    )


def play_pure_viola(note, dur=1.5, amp=0.18, pan=PAN_HUMAN_VLA, **kwargs):
    """Pure un-synthesized close-mic Viola multisample with woody C/G-string body."""
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", min(0.10, float(dur) * 0.16))
    kwargs.setdefault("sustain", max(0.0, float(dur) * 0.68))
    kwargs.setdefault("release", max(0.24, float(dur) * 0.35))
    _sample_instrument_human(
        "viola",
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["viola"] * 1.08,
        cutoff=11500.0,
        **kwargs,
    )


def play_pure_cello(note, dur=2.0, amp=0.22, pan=PAN_HUMAN_VC, **kwargs):
    """Pure un-synthesized close-mic Cello multisample with un-muffled bow rosin articulation."""
    user_cut = kwargs.pop("cutoff", None)
    eff_cut = max(8200.0, float(user_cut)) if user_cut is not None else 9600.0
    kwargs.setdefault("attack", min(0.11, float(dur) * 0.16))
    kwargs.setdefault("sustain", max(0.0, float(dur) * 0.68))
    kwargs.setdefault("release", max(0.28, float(dur) * 0.35))
    _sample_instrument_human(
        "cello",
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["cello"] * 1.02,
        cutoff=eff_cut,
        **kwargs,
    )


def play_pure_french_horn(note, dur=2.0, amp=0.18, pan=PAN_HUMAN_HORN, **kwargs):
    """Pure un-synthesized acoustic French Horn multisample with natural bell overtones."""
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", min(0.12, float(dur) * 0.17))
    kwargs.setdefault("sustain", max(0.0, float(dur) * 0.68))
    kwargs.setdefault("release", max(0.26, float(dur) * 0.35))
    _sample_instrument_human(
        "french_horn",
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["french_horn"] * 1.08,
        cutoff=10500.0,
        **kwargs,
    )


def play_pure_oud(note, dur=1.0, amp=0.24, pan=PAN_HUMAN_OUD, **kwargs):
    """Pure un-synthesized close-mic fretless Oud multisample (natural risha pluck, zero synth layer)."""
    eff_dur = float(dur)
    if isinstance(note, (int, float, str)) and not (isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
        if to_midi(note) >= 79.0:
            eff_dur = min(eff_dur, 1.20)
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", 0.003)
    kwargs.setdefault("sustain", max(0.0, eff_dur * 0.58))
    kwargs.setdefault("release", max(0.35, eff_dur * 0.65))
    kwargs.setdefault("velocity", "mf")
    kwargs.setdefault("loop", False)
    _sample_instrument_human(
        "oud",
        note,
        dur=eff_dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["oud"] * 1.05,
        cutoff=11500.0,
        **kwargs,
    )


def play_pure_guqin(note, dur=2.0, amp=0.24, pan=PAN_HUMAN_GUQIN, **kwargs):
    """Pure un-synthesized close-mic silk-string Guqin multisample (natural nail/wood resonance, zero synth layer)."""
    eff_dur = float(dur)
    if isinstance(note, (int, float, str)) and not (isinstance(note, str) and note.strip().lower() in ("r", "rest", ":r", ":rest", "_")):
        if to_midi(note) >= 80.0:
            eff_dur = min(eff_dur, 1.80)
    kwargs.pop("cutoff", None)
    kwargs.setdefault("attack", 0.004)
    kwargs.setdefault("sustain", max(0.0, eff_dur * 0.62))
    kwargs.setdefault("release", max(0.55, eff_dur * 0.70))
    kwargs.setdefault("loop", False)
    _sample_instrument_human(
        "guqin",
        note,
        dur=eff_dur,
        amp=amp,
        pan=pan,
        amp_scale=_INST_GAIN_SCALES["guqin"] * 1.05,
        cutoff=11800.0,
        **kwargs,
    )


play_piano = play_fluid_piano
_palette_play_sub_weight = play_sub_weight


def play_sub_weight(
    note,
    dur=2.0,
    amp=0.22,
    attack=0.04,
    release=0.18,
    send=0.04,
):
    """
    Phase-locked mono (`pan=0.0`) sub-bass & upper-bass foundation: balances
    `<60 Hz` sub fundamental with `73–165 Hz` 2nd/3rd harmonic chest weight.
    """
    _palette_play_sub_weight(
        note,
        dur=dur,
        amp=float(amp) * 0.72,
        attack=attack,
        release=release,
        harmonic2_ratio=0.55,
        send=send,
    )
    f0 = float(midi_to_hz(to_midi(note)))
    while f0 > 66.0:
        f0 *= 0.5
    while f0 < 31.5:
        f0 *= 2.0
    total_dur = max(0.15, float(dur))
    att = min(float(attack), total_dur * 0.25)
    rel = min(float(release), total_dur * 0.35)
    sus = max(0.04, total_dur - att - rel)
    # 2nd harmonic (73–110 Hz) mono bass body
    play_hz(
        f0 * 2.0,
        synth="sine",
        attack=att * 1.1,
        sustain=sus,
        release=rel,
        vibrato_depth=0.0,
        amp=float(amp) * 0.34,
        pan=0.0,
        send=send * 0.5,
    )
    # 3rd harmonic (110–165 Hz) warm mono low-register saturation
    play_hz(
        f0 * 3.0,
        synth="tri",
        cutoff=210.0,
        attack=att * 1.2,
        sustain=sus * 0.9,
        release=rel,
        vibrato_depth=0.0,
        amp=float(amp) * 0.16,
        pan=0.0,
        send=send * 0.4,
    )


def play_marimba(note, dur=1.0, amp=0.14, pan=PAN_MARIMBA, send=0.10):
    """Wooden marimba / pizzicato punctuation for polyrhythmic tuplet accents."""
    play_pizzicato(note, body_name="viola", dur=min(0.65, float(dur)), amp=amp, pan=pan, snap=True, send=send)


def play_timpani(note, dur=1.4, amp=0.22, pan=0.0, send=0.08):
    """Deep tuned orchestral timpani / low brass reinforcement impact."""
    play_bass_trombone(note, dur=min(1.6, float(dur)), amp=amp * 0.75, pan=pan, attack=0.015, send=send)



# ============================================================================
# BUS HELPERS & MICROTONAL / QUANTIZATION UTILITIES
# ============================================================================

@contextmanager
def center_ai_bus(low_shelf=-4.5, mid_gain=-0.8, high_shelf=-1.8):
    """
    Cold, clinical spectral bus for the uncanny AI clone voices (`center_ai_bus`).
    Attenuates sub-220 Hz energy so low-end stereo correlation stays mono-tight,
    and opens 2.5-6 kHz formant clarity without harsh digital fizz.
    """
    with fx(
        "eq",
        low_shelf=low_shelf,
        mid_gain=mid_gain,
        high_shelf=high_shelf,
        low_freq=220.0,
        high_freq=3200.0,
    ):
        yield


def m_pitch(note_str, cents=0.0):
    """Return fractional MIDI pitch for a note string plus microtonal cents offset."""
    return cents_to_midi(note_str, cents)


def quantize_pitch(midi_val, factor=0.5):
    """
    Quantize a microtonal fractional MIDI pitch toward the rigid 12-TET integer grid.
    factor=0.0 -> pure human microtonal inflection
    factor=0.5 -> uncanny half-quantized quarter-tone valley
    factor=1.0 -> rigid 12-TET integer snap
    """
    nearest_12tet = round(float(midi_val))
    return float(midi_val) + (nearest_12tet - float(midi_val)) * float(factor)


def sleep_staggered(total_dur, staggered_amount):
    """Advance clock by remaining duration after staggered multi-voice onsets."""
    rem = float(total_dur) - float(staggered_amount)
    if rem > 1e-6:
        sleep(rem)


def play_cold_ai_clone_note(
    midi_pitch,
    dur=1.5,
    amp=0.11,
    pan=0.0,
    quant_factor=0.65,
    vowel="i",
    send=0.10,
):
    """
    Uncanny AI clone voice: cold formant-filtered additive/FM hybrid with zero human
    vibrato, mechanical envelope, and fractional 12-TET pitch quantization.
    Uses a 0.025-beat (~14 ms) internal layer offset to avoid 10 ms onset stacking.
    """
    qp = quantize_pitch(midi_pitch, quant_factor)
    d = max(0.12, float(dur))
    att = 0.014
    rel = min(0.14, d * 0.25)
    sus = max(0.03, d - att - rel)
    c_hz = min(5400.0, max(1250.0, midi_to_hz(qp) * 5.8))

    play(
        qp,
        synth="formant",
        vowel=vowel,
        attack=att,
        sustain=sus,
        release=rel,
        cutoff=c_hz,
        vibrato_depth=0.0,
        amp=float(amp) * 0.68,
        pan=float(pan),
        send=send,
    )
    play(
        qp,
        synth="fm",
        mod_ratio=2.0,
        mod_index=1.28,
        attack=0.008,
        decay=min(0.12, d * 0.3),
        sustain=sus * 0.75,
        release=rel,
        cutoff=min(6200.0, c_hz * 1.28),
        vibrato_depth=0.0,
        amp=float(amp) * 0.48,
        pan=float(pan) * 0.85,
        send=send * 0.8,
    )


def play_imitating_clone_note(
    midi_pitch,
    dur=1.5,
    amp=0.11,
    pan=0.0,
    quant_factor=0.65,
    vowel="i",
    send=0.10,
    humanity=1.0,
):
    """Section 1A clone that still imitates the live players: breath-like bloom
    attack and a faint vibrato, both scaled by `humanity` (1.0 -> 0.0 drains into the
    cold `play_cold_ai_clone_note` articulation used from Phase 1B on)."""
    h = max(0.0, min(1.0, float(humanity)))
    qp = quantize_pitch(midi_pitch, quant_factor)
    d = max(0.12, float(dur))
    att = 0.014 + (d * 0.24 - 0.014) * h
    rel = min(0.14, d * 0.25) + d * 0.12 * h
    sus = max(0.03, d - att - rel)
    c_hz = min(3800.0, max(900.0, midi_to_hz(qp) * 4.8))
    play(
        qp,
        synth="formant",
        vowel=vowel,
        attack=att,
        sustain=sus,
        release=rel,
        cutoff=c_hz,
        vibrato_rate=5.3,
        vibrato_depth=0.16 * h,
        vibrato_delay=d * 0.18,
        vibrato_onset=d * 0.25,
        amp=float(amp) * 0.62,
        pan=float(pan),
        send=send,
    )
    play(
        qp,
        synth="fm",
        mod_ratio=2.0,
        mod_index=1.18 - 0.45 * h,
        attack=0.008 + (att * 0.8 - 0.008) * h,
        decay=min(0.12, d * 0.3),
        sustain=sus * 0.75,
        release=rel,
        cutoff=min(4500.0, c_hz * 1.25),
        vibrato_depth=0.0,
        amp=float(amp) * 0.44,
        pan=-float(pan) * 0.6,
        send=send * 0.8,
    )


# ============================================================================
# MAQAM SABA / BAYATI PHRASE TABLES & VARIATIONS
# ============================================================================

# 1. Solo Kamancheh opening phrase (24.0 beats total):
# Format: (note_str, cents, dur_beats, amp, slide_target_tuple_or_None, slide_dur)
KAMANCHEH_PHRASE_1 = [
    ("D4",    0.0, 3.5, 0.22, ("Eb4", +35.0), 1.2),
    ("Eb4", +35.0, 2.5, 0.24, ("F4",  -14.0), 0.8),
    ("F4",  -14.0, 3.0, 0.25, ("Gb4", -10.0), 1.0),
    ("Gb4", -10.0, 2.0, 0.27, ("F4",  -14.0), 0.7),
    ("Eb4", +35.0, 2.5, 0.23, ("D4",    0.0), 0.9),
    ("D4",   -4.0, 3.5, 0.21, None,           0.0),
    ("A4",  -18.0, 2.5, 0.26, ("Gb4", -10.0), 0.9),
    ("F4",  -14.0, 2.0, 0.23, ("Eb4", +35.0), 0.7),
    ("D4",    0.0, 2.5, 0.20, None,           0.0),
]

# 2. Cello-Kamancheh microtonal duet (22.0 beats total):
# Format: (vc_note, vc_cents, km_note, km_cents, dur_beats, vc_slide, km_slide, oud_note_or_None)
CELLO_KAMANCHEH_DUET = [
    ("D2",   0.0, "A4",  -18.0, 3.0, ("A2",  +2.0), ("Bb4", -12.0), "D3"),
    ("A2",  +2.0, "Bb4", -12.0, 2.5, ("F3", -14.0), ("G4",  -35.0), "A3"),
    ("F3", -14.0, "G4",  -35.0, 2.5, ("E3",  -4.0), ("F4",  -14.0), None),
    ("E3",  -4.0, "F4",  -14.0, 3.0, ("Eb3", +35.0), ("Eb4", +35.0), "F3"),
    ("Eb3", +35.0, "Eb4", +35.0, 2.5, ("D3",   0.0), ("D4",    0.0), None),
    ("D3",   0.0, "C4",  -20.0, 2.5, ("A2",  +2.0), ("D4",    0.0), "D3"),
    ("G2",  -4.0, "Eb4", +35.0, 3.0, ("A2",  +2.0), ("F4",  -14.0), "G3"),
    ("D2",   0.0, "D4",    0.0, 3.0, None,          None,           "D3"),
]

# 3. Chamber trio phrase (20.0 beats total):
# Format: (shaku_n, shaku_c, shaku_tgt, vc_n, vc_c, km_n, km_c, oud_n, guqin_n, dur_beats)
TRIO_PHRASE = [
    ("A4",   0.0, ("C5", -31.0), "D3",  0.0, "F4",  -14.0, "D3", "A3", 3.0),
    ("C5", -31.0, ("D5",   0.0), "F3", -14.0, "A4",  -18.0, "F3", None, 2.5),
    ("D5",   0.0, ("F5", +51.0), "G3",  -4.0, "Bb4", -12.0, None, "G3", 2.5),
    ("F5", +51.0, ("E5", -14.0), "A3",  +2.0, "D5",    0.0, "A2", "D4", 3.5),
    ("E5", -14.0, ("D5",   0.0), "G3",  -4.0, "C5",   -4.0, "G2", None, 2.5),
    ("D5",   0.0, ("A4",   0.0), "F3", -14.0, "A4",   +2.0, None, "F3", 3.0),
    ("A4",   0.0, None,          "D2",  0.0, "D4",    0.0, "D3", "A3", 3.0),
]

# 4. Phase 1B melodic cells (20.0 beats total = 5 bars of 4/4):
# Format: (km_n, vc_n, sh_n, cents, dur_beats)
MELODIC_CELLS_1B = [
    ("D4",  "A2",  "F5",  +51.0, 2.5),
    ("Eb4", "Bb2", "Eb5", +35.0, 2.5),
    ("Gb4", "C3",  "D5",  -14.0, 3.0),
    ("G4",  "D3",  "C5",  -31.0, 2.0),
    ("A4",  "E3",  "Bb4",   0.0, 2.5),
    ("Bb4", "F3",  "A4",  -18.0, 2.5),
    ("G4",  "Eb3", "G4",  +35.0, 2.5),
    ("F4",  "D3",  "F4",  -14.0, 2.5),
]

# 5. Swarm human progression (22.0 beats per cycle):
# Format: (km_n, vc_n, sh_n, dur_beats, cents)
SWARM_PROGRESSION = [
    ("A4",  "D2",  "F5",  3.0, +51.0),
    ("Bb4", "Eb2", "G5",  2.5, +35.0),
    ("C#5", "F#2", "A5",  2.5, -22.0),
    ("D5",  "G2",  "Bb5", 3.0,   0.0),
    ("Eb5", "Ab2", "F5",  2.5, +35.0),
    ("C5",  "F2",  "Eb5", 2.5, -31.0),
    ("A4",  "Eb2", "D5",  3.0, -14.0),
    ("F#4", "D2",  "A4",  3.0,   0.0),
]

# 6. Section 2 Shepard-Risset / Octatonic-Tritone Spiral Pitch Ring:
SPIRAL_CLONE_RING = [
    ("C4",    0.0),
    ("D4",    0.0),
    ("Eb4", +35.0),
    ("F4",  +51.0),
    ("F#4", -22.0),
    ("Ab4", +41.0),
    ("A4",   +2.0),
    ("B4",  -14.0),
    ("C5",  -31.0),
    ("Eb5", +35.0),
    ("F5",  +51.0),
    ("A5",    0.0),
]

# 6. Polyrhythmic Fluid Piano Tuplet Pitch Pool (Maqam Saba + 11th Harmonic Inflections):
SABA_TUPLET_PITCHES = [
    m_pitch("D3",    0.0),
    m_pitch("A3",   +2.0),
    m_pitch("D4",    0.0),
    m_pitch("Eb4", +35.0),
    m_pitch("F4",  -14.0),
    m_pitch("Gb4", -10.0),
    m_pitch("A4",   +2.0),
    m_pitch("Bb4", -12.0),
    m_pitch("C5",   -4.0),
    m_pitch("D5",    0.0),
    float(hz_to_midi(ELEVENTH_HARMONIC_D_HZ)),  # G+4 (11/8 over D)
]


# ============================================================================
# MASTER TRACK EXECUTION (454.0 BEATS = 252.500 SECONDS)
# ============================================================================

# Macro dynamic arc (absolute beats -> gain multiplier, inherited by every thread).
# The swarm (Sec 2) used to sit on a flat ~100 s plateau that was louder than the
# "deafening" False Utopia wall. Now: Sec 1 untouched; the Sec 2 downbeat lands
# full, settles back, then overfits upward into the valley at 276; 3B swells
# continuously so the wall is at its loudest, not fading, when the relay cuts at 452.
MOVEMENT_ARC = [
    (0.0, 1.0),
    (92.0, 1.0),     # Sec 2 arrival lands at full weight
    (100.0, 0.95),
    (116.0, 0.68),   # swarm settles back (~-3.3 dB)...
    (268.0, 0.94),   # ...and escalates recursively to the pre-valley peak
    (276.0, 0.94),   # dynamic valley 276-296 (already composed into the parts)
    (304.0, 1.0),    # Sec 3A Quantization Snap
    (334.0, 1.0),    # 3B Sterile Consonance begins
    (420.0, 1.16),
    (451.98, 1.30),  # wall at full force (+2.3 dB) as the power is pulled
    (452.0, 1.0),    # room ring & breath after the cut at natural level
    (454.0, 1.0),
]

with run_track(output_wav=OUTPUT_WAV, play_after=False, length=454.0, tail="cut"):
    # Sample-accurate multi-thread tempo map across all 3 sections:
    #   Sec 1 (Beats   0..92,  23 bars @   96.0 BPM) =  57.500s (0:00.0 -> 0:57.5)
    #   Sec 2 (Beats  92..164, 18 bars @  108.0 BPM) =  40.000s (0:57.5 -> 1:37.5)
    #         (Beats 164..304, 35 bars @  112.0 BPM) =  75.000s (1:37.5 -> 2:52.5) [Sec 2 = 115.000s]
    #   Sec 3 (Beats 304..454, 150 beats @ 112.5 BPM) =  80.000s (2:52.5 -> 4:12.5) [Sec 3 =  80.000s]
    #   Total = 454.0 beats = 252.500s (4:12.5)
    use_tempo_map(
        [
            (0.0, 96.0),
            (92.0, 108.0),
            (164.0, 112.0),
            (304.0, 112.5),
            (454.0, 112.5),
        ],
        curve="step",
    )

    # Multi-stage Master Bus (staggered 5-zone crossover + transparent soft-clipper):
    with modern_master_bus(
        sub_db=1.8,
        mud_db=-0.6,
        air_db=6.8,
        sub_hz="62hz",
        air_hz=8600.0,
    ):
        with fx("distortion", distort=0.075, mix=0.92, amp=1.14):
            with fx(
                "eq",
                low_shelf=2.4,
                mid_gain=-4.0,
                high_shelf=-2.6,
                low_freq=240.0,
                high_freq=850.0,
                amp=1.14,
            ):
                with hall_bus(send=0.14), dynamics(MOVEMENT_ARC):

                    # ========================================================
                    # THREAD 1: HUMAN SOLOISTS — KAMANCHEH, SHAKUHACHI, NEY,
                    #           VIOLIN, VIOLA & REAL HUMAN BREATH (Offset 0.00)
                    # ========================================================
                    @live_thread
                    def human_soloists_saba_lament():
                        # ----------------------------------------------------
                        # SECTION 1 (Beats 0.0 -> 92.0 | 0:00 -> 0:57.5):
                        # The Doppelgangers & Uncanny Clones
                        # ----------------------------------------------------
                        # Beats 0.0 -> 6.0 (6.0 beats): Emerging out of fractured silence
                        # (Movement II faint glassy tritone remnant C5 / F#5 + close-mic human breath)
                        play(
                            "F#5",
                            synth="additive",
                            partials=(1.0, 0.0, 0.25, 0.0, 0.12),
                            inharmonicity=0.001,
                            attack=0.02,
                            sustain=1.5,
                            release=3.5,
                            amp=0.055,
                            pan=-0.30,
                            send=0.22,
                        )
                        sleep(0.025)
                        play(
                            "C5",
                            synth="additive",
                            partials=(1.0, 0.0, 0.20, 0.0, 0.10),
                            inharmonicity=0.001,
                            attack=0.02,
                            sustain=1.2,
                            release=3.0,
                            amp=0.048,
                            pan=0.30,
                            send=0.22,
                        )
                        sleep(2.475)
                        play_breath_sample(dur=2.2, amp=0.10, pan=PAN_KAMA, send=0.14)
                        sleep(3.5)

                        # Beats 6.0 -> 30.0 (24.0 beats): Solo human Kamancheh weeping phrase (`KAMANCHEH_PHRASE_1`)
                        for n_str, cents, dur, amp_v, slide_tgt, s_dur in KAMANCHEH_PHRASE_1:
                            p_midi = m_pitch(n_str, cents)
                            t_midi = m_pitch(slide_tgt[0], slide_tgt[1]) if slide_tgt else None
                            play_pure_kamancheh(
                                p_midi,
                                dur=dur * 0.96,
                                amp=amp_v * 0.48,
                                pan=PAN_HUMAN_KAMA,
                                target_note=t_midi,
                                slide_dur=s_dur if t_midi else None,
                                gritty=True,
                                send=0.15,
                            )
                            sleep(dur)

                        # Beats 30.0 -> 52.0 (22.0 beats): `CELLO_KAMANCHEH_DUET` (Kamancheh upper line with slides)
                        for idx_d, (_, _, km_n, km_c, dur, _, km_slide, _) in enumerate(CELLO_KAMANCHEH_DUET):
                            if idx_d == 4:
                                play_breath_sample(dur=1.4, amp=0.08, pan=PAN_HUMAN_NEY, send=0.14)
                                play_pure_ney(
                                    m_pitch("D4", 0.0),
                                    dur=dur * 0.90,
                                    amp=0.075,
                                    pan=PAN_HUMAN_NEY,
                                    gritty=False,
                                    send=0.15,
                                )
                            t_km = m_pitch(km_slide[0], km_slide[1]) if km_slide else None
                            play_pure_kamancheh(
                                m_pitch(km_n, km_c),
                                dur=dur * 0.94,
                                amp=0.115,
                                pan=PAN_HUMAN_KAMA,
                                target_note=t_km,
                                slide_dur=(dur * 0.40) if t_km else None,
                                gritty=True,
                                send=0.15,
                            )
                            sleep(dur)

                        # Beats 52.0 -> 72.0 (20.0 beats): `TRIO_PHRASE` (Shakuhachi lead + sparse Kamancheh harmony)
                        for idx_t, (sh_n, sh_c, sh_tgt, _, _, km_n, km_c, _, _, dur) in enumerate(TRIO_PHRASE):
                            if idx_t in (0, 3, 5):
                                play_breath_sample(dur=1.2, amp=0.09, pan=PAN_HUMAN_SHAKU, send=0.14)
                            t_sh = m_pitch(sh_tgt[0], sh_tgt[1]) if sh_tgt else None
                            play_pure_shakuhachi(
                                m_pitch(sh_n, sh_c),
                                dur=dur * 0.92,
                                amp=0.13,
                                pan=PAN_HUMAN_SHAKU,
                                target_note=t_sh,
                                slide_dur=(dur * 0.38) if t_sh else None,
                                gritty=(idx_t % 2 == 0),
                                send=0.16,
                            )
                            if idx_t in (0, 2, 3, 4, 6):  # Continuous inner Kamancheh line
                                sleep(0.03)
                                _play_pure_kamancheh_04(
                                    m_pitch(km_n, km_c),
                                    dur=dur * 0.90,
                                    amp=0.10 if idx_t in (0, 3, 6) else 0.085,
                                    pan=PAN_HUMAN_KAMA,
                                    gritty=False,
                                    send=0.15,
                                )
                                sleep_staggered(dur, 0.03)
                            else:
                                sleep(dur)

                        # Beats 72.0 -> 92.0 (20.0 beats): Phase 1B `MELODIC_CELLS_1B` escalation into Section 2
                        # Unmasked human presence: Kamancheh lead reinforced by upper-octave Violin harmonic shadow
                        # on surging odd cells and Shakuhachi/Ney cadential breath responses
                        for idx_m, (km_n, _, sh_n, cents, dur) in enumerate(MELODIC_CELLS_1B):
                            if idx_m in (2, 4, 6):
                                play_breath_sample(dur=1.1, amp=0.095, pan=PAN_HUMAN_SHAKU, send=0.14)
                            play_pure_kamancheh(
                                m_pitch(km_n, cents),
                                dur=dur * 0.94,
                                amp=0.155 + 0.006 * idx_m,
                                pan=PAN_HUMAN_KAMA,
                                target_note=m_pitch(transpose(km_n, 1), 0.0),
                                slide_dur=dur * 0.35,
                                gritty=True,
                                send=0.15,
                            )
                            stag_1b_s = 0.0
                            if idx_m in (1, 3, 5, 7):
                                sleep(0.024)
                                stag_1b_s += 0.024
                                play_pure_violin(
                                    m_pitch(km_n, cents) + 12.0,
                                    dur=dur * 0.88,
                                    amp=0.082 + 0.005 * idx_m,
                                    pan=PAN_HUMAN_VN1,
                                    target_note=m_pitch(transpose(km_n, 1), 0.0) + 12.0,
                                    slide_dur=dur * 0.35,
                                    gritty=False,
                                    send=0.15,
                                )
                            if idx_m in (2, 6):
                                sleep(0.024)
                                stag_1b_s += 0.024
                                play_pure_shakuhachi(
                                    m_pitch(sh_n, -cents * 0.7),
                                    dur=dur * 0.92,
                                    amp=0.140 + 0.005 * idx_m,
                                    pan=PAN_HUMAN_SHAKU,
                                    gritty=(idx_m >= 4),
                                    send=0.15,
                                )
                            elif idx_m in (4, 7):
                                sleep(0.024)
                                stag_1b_s += 0.024
                                play_pure_ney(
                                    m_pitch(sh_n, -cents * 0.5) + 12.0,
                                    dur=dur * 0.88,
                                    amp=0.105,
                                    pan=PAN_HUMAN_NEY,
                                    gritty=False,
                                    send=0.15,
                                )
                            sleep_staggered(dur, stag_1b_s)

                        # ----------------------------------------------------
                        # SECTION 2 (Beats 92.0 -> 304.0 | 0:57.5 -> 2:52.5):
                        # Polyrhythmic Swarm & Endless Escalator
                        # ----------------------------------------------------
                        # Sub-Phase 2A (Beats 92.0 -> 164.0 | 72.0 beats = 40.0s @ 108 BPM | 0:57.5 -> 1:37.5):
                        # 1. Beats 92.0 -> 108.0 (16.0 beats): Single statement of `THEME_SABA_LAMENT`
                        #    on solo Kamancheh paired with a delicate heterophonic Ney breath shadow
                        play_breath_sample(dur=1.4, amp=0.15, pan=PAN_HUMAN_KAMA, send=0.14)
                        for s_i, (s_pitch, s_dur, s_w, s_tgt) in enumerate(THEME_SABA_LAMENT_SPEC):
                            t_note = float(s_tgt) if s_tgt is not None else None
                            play_pure_kamancheh(
                                float(s_pitch),
                                dur=float(s_dur),
                                amp=0.28 * float(s_w),
                                pan=PAN_HUMAN_KAMA,
                                target_note=t_note,
                                slide_dur=(float(s_dur) * 0.68) if t_note is not None else None,
                                gritty=True,
                                send=0.14,
                            )
                            if s_i in (2, 3, 4, 6, 7):
                                play_pure_ney(
                                    float(s_pitch) + (12.0 if s_i in (3, 6) else 0.0),
                                    dur=float(s_dur) * 0.92,
                                    amp=0.14 * float(s_w),
                                    pan=PAN_HUMAN_NEY,
                                    target_note=(t_note + (12.0 if s_i in (3, 6) else 0.0)) if t_note is not None else None,
                                    slide_dur=(float(s_dur) * 0.65) if t_note is not None else None,
                                    gritty=False,
                                    send=0.15,
                                )
                            sleep(float(s_dur))

                        # 2. Beats 108.0 -> 152.0 (44.0 beats = 2 cycles x 22.0 beats):
                        #    `SWARM_PROGRESSION` (long 2.5–3.0 beat microtonal
                        #    glides across Kamancheh/Violin, Viola, and Shakuhachi/Ney)
                        for cycle_2a in range(2):
                            lead_fn = _play_pure_kamancheh_04 if cycle_2a == 0 else play_pure_violin
                            lead_pan = PAN_HUMAN_KAMA if cycle_2a == 0 else PAN_HUMAN_VN1
                            wind_fn = play_pure_shakuhachi if cycle_2a == 0 else play_pure_ney
                            wind_pan = PAN_HUMAN_SHAKU if cycle_2a == 0 else PAN_HUMAN_NEY
                            wind_oct = 0.0 if cycle_2a == 0 else -12.0
                            for idx_v, (km_n, vc_n, sh_n, dur, cents) in enumerate(SWARM_PROGRESSION):
                                lead_fn(
                                    m_pitch(km_n, cents),
                                    dur=dur * 0.94,
                                    amp=0.23 + 0.02 * cycle_2a,
                                    pan=lead_pan,
                                    target_note=m_pitch(transpose(km_n, -1), 0.0),
                                    slide_dur=dur * 0.40,
                                    gritty=(cycle_2a == 1),
                                    send=0.14,
                                )
                                sleep(0.028)
                                play_pure_viola(
                                    m_pitch(vc_n, cents * 0.4) + 12.0,
                                    dur=dur * 0.92,
                                    amp=0.19 + 0.02 * cycle_2a,
                                    pan=PAN_HUMAN_VLA,
                                    gritty=(cycle_2a == 1),
                                    send=0.14,
                                )
                                if idx_v in (0, 3, 6):
                                    sleep(0.028)
                                    wind_fn(
                                        m_pitch(sh_n, cents) + wind_oct,
                                        dur=dur * 0.90,
                                        amp=0.20,
                                        pan=wind_pan,
                                        gritty=(cycle_2a == 1),
                                        send=0.14,
                                    )
                                    sleep_staggered(dur, 0.056)
                                else:
                                    sleep_staggered(dur, 0.028)

                        # 3. Beats 152.0 -> 164.0 (12.0 beats = 4 x 3.0 beats):
                        #    Ascending Shakuhachi & Viola glissando phrases
                        for sh_p, sh_c in (("G4", -31.0), ("Bb4", -31.0), ("C#5", -31.0), ("F5", +51.0)):
                            play_pure_shakuhachi(
                                m_pitch(sh_p, sh_c),
                                dur=2.8,
                                amp=0.25,
                                pan=PAN_HUMAN_SHAKU,
                                target_note=m_pitch(transpose(sh_p, 1), 0.0),
                                slide_dur=2.2,
                                gritty=True,
                                send=0.14,
                            )
                            sleep(0.028)
                            play_pure_viola(
                                m_pitch(sh_p, sh_c * 0.5) - 12.0,
                                dur=2.8,
                                amp=0.20,
                                pan=PAN_HUMAN_VLA,
                                target_note=m_pitch(transpose(sh_p, 2), 0.0) - 12.0,
                                slide_dur=2.2,
                                gritty=True,
                                send=0.14,
                            )
                            sleep_staggered(3.0, 0.028)

                        # Sub-Phase 2B (Beats 164.0 -> 276.0 | 112.0 beats = 60.0s @ 112 BPM | 1:37.5 -> 2:37.5):
                        # *The Endless Escalator* (submerged upward-sliding
                        # octatonic/diminished bow & wind lines inside the Shepard-Risset centrifuge)
                        # 1. Beats 164.0 -> 224.0 (60.0 beats = 2 blocks x 30.0 beats):
                        escalator_bow_blocks = (
                            (("D3", -45.0), ("F3", -31.0), ("Ab3", +35.0), ("B3", +51.0), ("D4", -31.0), ("F4", +51.0)),
                            (("F3", -31.0), ("Ab3", +35.0), ("B3", +51.0), ("D4", -45.0), ("F4", +35.0), ("Ab4", +51.0)),
                        )
                        escalator_wind_blocks = (
                            (("G4", -31.0), ("Bb4", -31.0), ("C#5", -31.0), ("F5", +51.0)),
                            (("A4", -31.0), ("C5", -31.0), ("E5", -14.0), ("F5", +51.0)),
                        )
                        for blk_i in range(2):
                            bow_lead_fn = _play_pure_kamancheh_04 if blk_i == 0 else play_pure_violin
                            bow_lead_pan = PAN_HUMAN_KAMA if blk_i == 0 else PAN_HUMAN_VN1
                            # 18.0 beats (6 x 3.0 beats) of submerged acoustic bow fragments sliding upward
                            for sub_i, (base_n, b_cents) in enumerate(escalator_bow_blocks[blk_i]):
                                if sub_i == 0:
                                    play_breath_sample(dur=1.1, amp=0.16, pan=PAN_HUMAN_SHAKU, send=0.12)
                                bow_lead_fn(
                                    m_pitch(base_n, b_cents) + 12.0,
                                    dur=2.85,
                                    amp=0.28 + 0.02 * blk_i,
                                    pan=bow_lead_pan,
                                    target_note=m_pitch(transpose(base_n, 2), 0.0) + 12.0,
                                    slide_dur=2.5,
                                    gritty=True,
                                    send=0.13,
                                )
                                if sub_i in (0, 4):
                                    sleep(0.028)
                                    play_pure_viola(
                                        m_pitch(base_n, b_cents * 0.5),
                                        dur=2.65,
                                        amp=0.18,
                                        pan=PAN_HUMAN_VLA,
                                        target_note=m_pitch(transpose(base_n, 2), 0.0),
                                        slide_dur=2.3,
                                        gritty=False,
                                        send=0.13,
                                    )
                                    sleep_staggered(3.0, 0.028)
                                elif sub_i in (2, 5):
                                    sleep(0.028)
                                    play_pure_violin(
                                        m_pitch(base_n, b_cents) + 24.0,
                                        dur=2.65,
                                        amp=0.17 + 0.02 * blk_i,
                                        pan=PAN_HUMAN_VN1 if blk_i == 0 else PAN_HUMAN_KAMA,
                                        target_note=m_pitch(transpose(base_n, 2), 0.0) + 24.0,
                                        slide_dur=2.3,
                                        gritty=True,
                                        send=0.14,
                                    )
                                    sleep_staggered(3.0, 0.028)
                                else:
                                    sleep(3.0)
                            # 12.0 beats (4 x 3.0 beats) of high woodwind phrases trying to hold a steady pulse
                            for w_i, (sh_p, sh_c) in enumerate(escalator_wind_blocks[blk_i]):
                                play_pure_shakuhachi(
                                    m_pitch(sh_p, sh_c),
                                    dur=2.85,
                                    amp=0.28 + 0.02 * blk_i,
                                    pan=PAN_HUMAN_SHAKU,
                                    target_note=m_pitch(transpose(sh_p, 1), 0.0),
                                    slide_dur=2.2,
                                    gritty=True,
                                    send=0.13,
                                )
                                if w_i % 2 == 0:
                                    sleep(0.028)
                                    play_pure_ney(
                                        m_pitch(sh_p, sh_c * 0.5) + 5.0,
                                        dur=2.85,
                                        amp=0.22,
                                        pan=PAN_HUMAN_NEY,
                                        send=0.13,
                                    )
                                    sleep_staggered(3.0, 0.028)
                                else:
                                    sleep(3.0)

                        # 2. Beats 224.0 -> 240.0 (16.0 beats | 2:09.6 -> 2:18.2):
                        #    High-register statement of `THEME_SABA_LAMENT` on Violin (`transpose=12.0`)
                        #    reinforced by heterophonic Kamancheh & soaring Ney/Shakuhachi harmonic descant!
                        for s_i, (s_pitch, s_dur, s_w, s_tgt) in enumerate(THEME_SABA_LAMENT_SPEC):
                            if s_i in (0, 6):
                                play_breath_sample(dur=1.1, amp=0.16, pan=PAN_HUMAN_SHAKU, send=0.13)
                            p_hi = float(s_pitch) + 12.0
                            t_hi = (float(s_tgt) + 12.0) if s_tgt is not None else None
                            play_pure_violin(
                                p_hi,
                                dur=float(s_dur),
                                amp=0.33 * float(s_w),
                                pan=PAN_HUMAN_VN1,
                                target_note=t_hi,
                                slide_dur=(float(s_dur) * 0.68) if t_hi is not None else None,
                                gritty=True,
                                send=0.13,
                            )
                            if s_i in (1, 2, 3, 4, 6, 7, 8):
                                _play_pure_kamancheh_04(
                                    p_hi,
                                    dur=float(s_dur) * 0.94,
                                    amp=0.25 * float(s_w),
                                    pan=PAN_HUMAN_KAMA,
                                    target_note=t_hi,
                                    slide_dur=(float(s_dur) * 0.65) if t_hi is not None else None,
                                    gritty=True,
                                    send=0.13,
                                )
                            if s_i in (0, 3, 6, 10, 12):
                                wind_fn_c4 = play_pure_ney if (s_i % 2 == 0) else play_pure_shakuhachi
                                wind_pan_c4 = PAN_HUMAN_NEY if (s_i % 2 == 0) else PAN_HUMAN_SHAKU
                                wind_fn_c4(
                                    p_hi,
                                    dur=float(s_dur) * 0.92,
                                    amp=0.22 * float(s_w),
                                    pan=wind_pan_c4,
                                    target_note=t_hi,
                                    slide_dur=(float(s_dur) * 0.65) if t_hi is not None else None,
                                    gritty=(s_i in (3, 6)),
                                    send=0.14,
                                )
                            sleep(float(s_dur))

                        # 3. Beats 240.0 -> 262.0 (22.0 beats | 2:18.2 -> 2:30.0):
                        #    Peak cycle of `SWARM_PROGRESSION` straining against the centrifuge
                        for idx_v, (km_n, vc_n, sh_n, dur, cents) in enumerate(SWARM_PROGRESSION):
                            _play_pure_kamancheh_04(
                                m_pitch(km_n, cents),
                                dur=dur * 0.94,
                                amp=0.28,
                                pan=PAN_HUMAN_KAMA,
                                target_note=m_pitch(transpose(km_n, -1), 0.0),
                                slide_dur=dur * 0.40,
                                gritty=True,
                                send=0.13,
                            )
                            sleep(0.028)
                            play_pure_viola(
                                m_pitch(vc_n, cents * 0.4) + 12.0,
                                dur=dur * 0.92,
                                amp=0.24,
                                pan=PAN_HUMAN_VLA,
                                gritty=True,
                                send=0.13,
                            )
                            if idx_v % 2 == 0:
                                sleep(0.028)
                                play_pure_shakuhachi(
                                    m_pitch(sh_n, cents),
                                    dur=dur * 0.90,
                                    amp=0.25,
                                    pan=PAN_HUMAN_SHAKU,
                                    gritty=True,
                                    send=0.13,
                                )
                                sleep_staggered(dur, 0.056)
                            else:
                                sleep_staggered(dur, 0.028)

                        # 4. Beats 262.0 -> 268.0 (6.0 beats = 2 x 3.0 beats | 2:30.0 -> 2:33.2):
                        #    High 11th-harmonic glissando climb (`D5 -> F5+51c`) reinforced by soaring Ney breath glide
                        for p_hi, c_hi, t_hi in (("D5", 0.0, "Eb5"), ("F5", +51.0, "G5")):
                            play_pure_violin(
                                m_pitch(p_hi, c_hi),
                                dur=2.85,
                                amp=0.31,
                                pan=PAN_HUMAN_VN1,
                                target_note=m_pitch(t_hi, +35.0),
                                slide_dur=2.3,
                                gritty=True,
                                send=0.13,
                            )
                            sleep(0.024)
                            _play_pure_kamancheh_04(
                                m_pitch(p_hi, c_hi),
                                dur=2.85,
                                amp=0.26,
                                pan=PAN_HUMAN_KAMA,
                                target_note=m_pitch(t_hi, +35.0),
                                slide_dur=2.3,
                                gritty=True,
                                send=0.13,
                            )
                            sleep(0.024)
                            play_pure_ney(
                                m_pitch(p_hi, c_hi),
                                dur=2.80,
                                amp=0.21,
                                pan=PAN_HUMAN_NEY,
                                target_note=m_pitch(t_hi, +35.0),
                                slide_dur=2.2,
                                gritty=False,
                                send=0.14,
                            )
                            sleep_staggered(3.0, 0.048)

                        # 5. Beats 268.0 -> 276.0 (8.0 beats | 2:33.2 -> 2:37.5):
                        #    SUBLIMINAL OMEN FLASH #2 (`play_eleventh_omen_cell`: 6.0 beats + 2.0-beat breath gasp)
                        #    Crowned with a shimmering Violin natural 11th-harmonic halo (`G5+51c`)
                        play_pure_violin(
                            m_pitch("G5", +51.0),
                            dur=5.6,
                            amp=0.145,
                            pan=PAN_HUMAN_VN1,
                            target_note=m_pitch("A5", 0.0),
                            slide_dur=4.5,
                            gritty=False,
                            send=0.15,
                        )
                        _play_pure_kamancheh_04(
                            m_pitch("D5", 0.0),
                            dur=5.4,
                            amp=0.125,
                            pan=PAN_HUMAN_KAMA,
                            target_note=m_pitch("G5", +51.0),
                            slide_dur=4.2,
                            gritty=False,
                            send=0.14,
                        )
                        play_eleventh_omen_cell(
                            play_pure_shakuhachi,
                            transpose=2.0,
                            dur_scale=1.0,
                            amp=0.335,
                            pan=PAN_HUMAN_SHAKU,
                            gritty=True,
                            send=0.14,
                        )
                        play_breath_sample(dur=1.8, amp=0.20, pan=PAN_HUMAN_KAMA, send=0.12)
                        sleep(2.0)

                        # Sub-Phase 2C (Beats 352.0 -> 380.0 | 28.0 beats = 7 bars):
                        # TENSE DYNAMIC VALLEY (Beats 352.0 -> 372.0, 20.0 beats) + Crisis Surge (8.0 beats)
                        play_breath_sample(dur=2.4, amp=0.09, pan=PAN_HUMAN_KAMA, send=0.16)
                        sleep(4.0)
                        # Bare, fragile solo Kamancheh whispering `THEME_SABA_LAMENT` (`amp=0.07`)
                        play_saba_lament(
                            _play_pure_kamancheh_04,
                            transpose=0.0,
                            dur_scale=1.0,
                            amp=0.07,
                            pan=PAN_HUMAN_KAMA,
                            gritty=True,
                            send=0.16,
                        )
                        # Beats 372.0 -> 380.0 (8.0 beats): Desperate upward microtonal cry into Section 3
                        play_breath_sample(dur=1.6, amp=0.20, pan=PAN_HUMAN_SHAKU, send=0.14)
                        _play_pure_kamancheh_04(
                            m_pitch("D4", 0.0),
                            dur=3.8,
                            amp=0.28,
                            pan=PAN_HUMAN_KAMA,
                            target_note=m_pitch("Gb4", -10.0),
                            slide_dur=3.2,
                            gritty=True,
                            send=0.14,
                        )
                        sleep(4.0)
                        play_pure_shakuhachi(
                            m_pitch("A4", -18.0),
                            dur=3.8,
                            amp=0.32,
                            pan=PAN_HUMAN_SHAKU,
                            target_note=m_pitch("D5", 0.0),
                            slide_dur=3.2,
                            gritty=True,
                            send=0.14,
                        )
                        sleep(4.0)

                        # ----------------------------------------------------
                        # SECTION 3: THE FALSE UTOPIA (Beats 304.0 -> 454.0 | 2:52.5 -> 4:12.5)
                        # ----------------------------------------------------
                        # 3A (Beats 304.0 -> 334.0 | 30.0 beats): The Quantization Snap
                        # Live players gasp for breath as the AI snaps onto its rigid 12-TET wall
                        for _ in range(5):
                            play_breath_sample("in", dur=0.5, amp=0.15, pan=0.0, send=0.12, humanize_ms=0)
                            breath(beats=0.5, amp=0.06, cutoff=2800)
                            sleep(0.5)
                            play_pure_viola(
                                "C4",
                                dur=5.2,
                                amp=0.155,
                                pan=PAN_HUMAN_VLA,
                                detune_cents=+35.0,
                                target_note="B3",
                                slide_dur=3.8,
                                gritty=True,
                                send=0.14,
                            )
                            # Gritty low Cello C2 bowing under the 12-TET snap (human bass vs sine C1)
                            play_pure_cello(
                                "C2",
                                dur=5.3,
                                amp=0.15,
                                pan=PAN_HUMAN_VC,
                                cutoff=3400,
                                gritty=True,
                                send=0.12,
                            )
                            sleep(0.028)
                            _play_pure_kamancheh_04(
                                "F#4",
                                dur=5.4,
                                amp=0.195,
                                pan=PAN_HUMAN_KAMA,
                                detune_cents=-49.0,  # Fighting to stay on pure 11th harmonic (551c) against 600c F#4!
                                target_note="F4",
                                slide_dur=4.0,
                                gritty=True,
                                send=0.15,
                            )
                            sleep(0.028)
                            play_pure_shakuhachi(
                                "F5",
                                dur=5.2,
                                amp=0.165,
                                pan=PAN_HUMAN_SHAKU,
                                detune_cents=+51.0,
                                target_note="E5",
                                slide_dur=3.8,
                                gritty=True,
                                send=0.15,
                            )
                            sleep_staggered(5.5, 0.056)
                        # Now at Beat 334.0

                        # 3B (Beats 334.0 -> 452.0 | 118.0 beats): THE CLIMAX
                        # Beneath the hyper-polished auto-tuned AI wall, live musicians bow and blow
                        # with raw, gritty physical struggle (rosin scratch, overblown breath, microtonal bends)
                        struggle_phrases = [
                            # (km_pitch, vc_pitch, sh_pitch, horn_pitch, dur, cents_clash)
                            # Cello C2-G2 below the wall, French Horn G3/D3
                            ("F4", "C2", "F5", "G3", 4.0, 51.0),     # Pure 11th harmonic (551c) clashing against 12-TET E4/F4/F#4
                            ("Eb4", "G2", "Eb5", "Bb3", 4.0, 35.0),  # Maqam Rast neutral 3rd (355c) fighting 12-TET E4
                            ("A4", "D2", "A5", "D3", 4.0, -31.0),    # Septimal inflection
                            ("Ab4", "F2", "Ab5", "C4", 4.0, 41.0),   # 13th harmonic (841c)
                            ("F#4", "C2", "F5", "G3", 4.0, -49.0),   # Pulling F#4 down toward 11th harmonic
                        ]  # 20 beats per cycle x 5 cycles = 100.0 beats (Beats 334.0 -> 434.0)
                        for cycle in range(5):
                            intensity = 1.0 + 0.08 * cycle
                            for km_p, vc_p, sh_p, hn_p, dur, c_clash in struggle_phrases:
                                # Audible physical intake of breath before wind attack
                                play_breath_sample("in", dur=0.35, amp=0.13 * intensity, pan=0.1, send=0.10, humanize_ms=0)
                                breath(beats=0.35, amp=0.055 * intensity, cutoff=2800)
                                sleep(0.35)
                                rem_dur = dur - 0.35
                                play_pure_kamancheh(
                                    km_p,
                                    dur=rem_dur,
                                    amp=0.195 * intensity,
                                    pan=PAN_HUMAN_KAMA,
                                    detune_cents=c_clash,
                                    target_note=transpose(km_p, 1),
                                    slide_dur=rem_dur * 0.6,
                                    gritty=True,
                                    send=0.13,
                                )
                                sleep(0.026)
                                play_pure_cello(
                                    vc_p,
                                    dur=rem_dur,
                                    amp=0.145 * intensity,
                                    pan=PAN_HUMAN_VC,
                                    detune_cents=c_clash * 0.3,
                                    cutoff=3400,
                                    gritty=True,
                                    send=0.10,
                                )
                                sleep(0.026)
                                play_pure_shakuhachi(
                                    sh_p,
                                    dur=rem_dur,
                                    amp=0.165 * intensity,
                                    pan=PAN_HUMAN_SHAKU,
                                    detune_cents=c_clash,
                                    target_note=transpose(sh_p, -1),
                                    slide_dur=rem_dur * 0.5,
                                    gritty=True,
                                    send=0.13,
                                )
                                sleep(0.026)
                                # Live French Horn straining in natural overtones
                                play_pure_french_horn(
                                    hn_p,
                                    dur=rem_dur,
                                    amp=0.185 * intensity,
                                    pan=PAN_HUMAN_HORN,
                                    detune_cents=c_clash * 0.5,
                                    send=0.12,
                                )
                                sleep_staggered(rem_dur, 0.078)
                        # Now at Beat 434.0

                        # Final 18 beats before the relay cutoff (Beats 434.0 -> 452.0 | 4:01.8 -> 4:11.4):
                        # Desperate, gritty acoustic struggle (real Kamancheh, Violin, Shakuhachi, Ney, French Horn)
                        # straining on the pure 11th harmonic (F4+51c / F5+51c) right up to the hard cutoff at Beat 452.0!
                        climax_struggle_cells = [
                            ("F4",  "F5",  "F5",  "G4",  +51.0, "F#4", "G5"),
                            ("Gb4", "Gb5", "Eb5", "Bb4", -10.0, "F4",  "F5"),
                            ("A4",  "A5",  "G5",  "D4",  -18.0, "Bb4", "Ab5"),
                            ("F4",  "F5",  "F5",  "G4",  +51.0, "G4",  "G5"),
                            ("Ab4", "Ab5", "F5",  "C5",  +41.0, "G4",  "F#5"),
                            ("F4",  "F5",  "F5",  "G4",  +51.0, "F#4", "F#5"),
                        ]
                        for step_i, (km_f, vn_f, sh_f, hn_f, c_cl, km_t, vn_t) in enumerate(climax_struggle_cells):
                            # 6 bars of 3 beats = 18.0 beats (434.0 -> 452.0)
                            is_last = step_i == 5
                            dur = 3.0
                            s_send = 0.0 if step_i >= 4 else 0.09
                            env_kw = (
                                {"attack": 0.04, "sustain": 1.85, "release": 0.01, "loop": False, "humanize_ms": 0, "send": 0.0}
                                if is_last
                                else {"humanize_ms": 0, "send": s_send}
                            )
                            note_d = 2.05 if is_last else 2.65
                            with _dry_send_override(s_send):
                                if step_i % 2 == 0 and not is_last:
                                    play_breath_sample("in", dur=0.35, amp=0.165, pan=PAN_HUMAN_SHAKU, send=s_send, humanize_ms=0)
                                # Kamancheh plays its own written line (km_f -> km_t), an octave under the Violin
                                play_pure_kamancheh(
                                    km_f,
                                    dur=note_d,
                                    amp=0.285 + 0.012 * step_i,
                                    pan=PAN_HUMAN_KAMA,
                                    detune_cents=c_cl,
                                    target_note=km_t,
                                    slide_dur=note_d * 0.65,
                                    gritty=True,
                                    **env_kw,
                                )
                                sleep(0.018)
                                play_pure_violin(
                                    vn_f,
                                    dur=note_d,
                                    amp=0.280 + 0.012 * step_i,
                                    pan=PAN_HUMAN_VN1,
                                    detune_cents=c_cl,
                                    target_note=vn_t,
                                    slide_dur=note_d * 0.65,
                                    gritty=True,
                                    **env_kw,
                                )
                                sleep(0.018)
                                play_pure_shakuhachi(
                                    sh_f,
                                    dur=note_d,
                                    amp=0.265 + 0.010 * step_i,
                                    pan=PAN_HUMAN_SHAKU,
                                    detune_cents=c_cl,
                                    target_note=transpose(sh_f, -1),
                                    slide_dur=note_d * 0.60,
                                    gritty=True,
                                    **env_kw,
                                )
                                sleep(0.018)
                                # Gritty Cello C2 pedal anchoring the acoustic struggle
                                play_pure_cello(
                                    "C2",
                                    dur=note_d,
                                    amp=0.20 + 0.010 * step_i,
                                    pan=PAN_HUMAN_VC,
                                    cutoff=3400,
                                    gritty=True,
                                    **env_kw,
                                )
                                sleep(0.018)
                                play_pure_french_horn(
                                    hn_f,
                                    dur=note_d,
                                    amp=0.215 + 0.008 * step_i,
                                    pan=PAN_HUMAN_HORN,
                                    detune_cents=c_cl * 0.5,
                                    **env_kw,
                                )
                                sleep_staggered(dur, 0.072)
                        # Now at exact Beat 452.0!

                        # 3C (Beats 528.0 -> 530.0 | ~1.07s after relay cutoff):
                        # Eerie unamplified room ring & human breath after the relay switch cut!
                        sleep(0.12)
                        # Unamplified acoustic sympathetic string remnant & naked human breath in the silent hall
                        play_hz(
                            359.7,  # 11th harmonic of C2 lingering faintly in the physical strings
                            synth="sine",
                            attack=0.02,
                            sustain=0.90,
                            release=0.88,
                            amp=0.012,
                            pan=0.0,
                            send=0.0,
                        )
                        play_hz(
                            130.81,  # C3 natural string resonance
                            synth="sine",
                            attack=0.02,
                            sustain=0.90,
                            release=0.88,
                            amp=0.015,
                            pan=-0.15,
                            send=0.0,
                        )
                        breath(beats=1.80, amp=0.014, cutoff=1600)
                        sleep(1.88)

                    # ========================================================
                    # THREAD 2: CHAMBER STRINGS & PLUCKS — CELLO, OUD, GUQIN,
                    #           VIOLA & FLUID PIANO (Offset 0.035 beats = ~20 ms)
                    # ========================================================
                    @live_thread
                    def chamber_strings_and_plucks():
                        sleep(0.035)
                        # ----------------------------------------------------
                        # SECTION 1 (Beats 0.0 -> 92.0 | 0:00 -> 0:57.5):
                        # ----------------------------------------------------
                        # Beats 0.0 -> 16.0 (16.0 beats): Intimate `pp` Cello drone + Oud & Guqin punctuation
                        for idx_op, (vc_n, vc_c, oud_n, gq_n, dur, vc_a) in enumerate((
                            ("D2", 0.0, "D3", "A3", 8.0, 0.052),
                            ("D2", 0.0, "F3", "D4", 8.0, 0.058),
                        )):
                            vc_fn_op = play_cello if idx_op == 0 else play_pure_cello
                            oud_fn_op = play_oud if idx_op == 0 else play_pure_oud
                            gq_fn_op = play_guqin if idx_op == 0 else play_pure_guqin
                            vc_fn_op(
                                m_pitch(vc_n, vc_c),
                                dur=dur * 0.90,
                                amp=vc_a,
                                pan=PAN_VC if idx_op == 0 else PAN_HUMAN_VC,
                                gritty=False,
                                send=0.15,
                            )
                            oud_fn_op(
                                m_pitch(oud_n, 0.0),
                                dur=dur * 0.45,
                                amp=0.068,
                                pan=PAN_OUD if idx_op == 0 else PAN_HUMAN_OUD,
                                send=0.14,
                            )
                            sleep(dur * 0.5)
                            gq_fn_op(
                                m_pitch(gq_n, 0.0),
                                dur=dur * 0.45,
                                amp=0.068,
                                pan=PAN_GUQIN if idx_op == 0 else PAN_HUMAN_GUQIN,
                                send=0.15,
                            )
                            sleep(dur * 0.5)

                        # Beats 16.0 -> 30.0 (14.0 beats): Sparse electromagnetic actuator Fluid Piano
                        # notes bending in microtones above hushed non-gritty Cello & Guqin
                        actuator_piano_1a = [
                            ("Eb4", +35.0, "D4",  3.5, "Eb2", +35.0, "Bb3"),
                            ("F4",  -14.0, "Gb4", 3.5, None,    0.0, None),
                            ("A4",  -18.0, "G4",  3.5, "D2",    0.0, "A3"),
                            ("D4",    0.0, "Eb4", 3.5, None,    0.0, None),
                        ]
                        for idx_ap, (p_n, p_c, p_tgt, dur, vc_n, vc_c, gq_n) in enumerate(actuator_piano_1a):
                            if vc_n:
                                play_pure_cello(
                                    m_pitch(vc_n, vc_c),
                                    dur=4.2,
                                    amp=0.050,
                                    pan=PAN_HUMAN_VC,
                                    gritty=False,
                                    send=0.15,
                                )
                            if gq_n:
                                play_pure_guqin(
                                    m_pitch(gq_n, 0.0),
                                    dur=3.0,
                                    amp=0.072,
                                    pan=PAN_HUMAN_GUQIN,
                                    send=0.15,
                                )
                            play_piano(
                                p_n,
                                dur=dur * 0.95,
                                amp=0.105,
                                brightness=0.68,
                                detune_cents=p_c,
                                target_note=p_tgt,
                                slide_dur=2.2,
                                pan=PAN_PIANO_L if (idx_ap % 2 == 0) else PAN_PIANO_R,
                                send=0.16,
                            )
                            sleep(dur)

                        # Beats 30.0 -> 52.0 (22.0 beats):
                        # `CELLO_KAMANCHEH_DUET` (Cello lower line with slides + Oud + upper-register Fluid Piano bends)
                        duet_piano_bends = ("D4", "A4", "F4", "Eb4", "D5", "A4", "G4", "D5")
                        for idx_d, (vc_n, vc_c, _, km_c, dur, vc_slide, _, oud_n) in enumerate(CELLO_KAMANCHEH_DUET):
                            t_vc = m_pitch(vc_slide[0], vc_slide[1]) if vc_slide else None
                            play_pure_cello(
                                m_pitch(vc_n, vc_c),
                                dur=dur * 0.92,
                                amp=0.105,
                                pan=PAN_HUMAN_VC,
                                target_note=t_vc,
                                slide_dur=(dur * 0.35) if t_vc else None,
                                gritty=(idx_d % 2 == 1),
                                send=0.15,
                            )
                            stag_d = 0.0
                            if oud_n:
                                sleep(0.025)
                                stag_d += 0.025
                                play_pure_oud(
                                    m_pitch(oud_n, 0.0),
                                    dur=dur * 0.65,
                                    amp=0.085,
                                    pan=PAN_HUMAN_OUD,
                                    send=0.14,
                                )
                            if idx_d % 2 == 0:
                                sleep(0.025)
                                stag_d += 0.025
                                p_bend = duet_piano_bends[idx_d]
                                play_piano(
                                    p_bend,
                                    dur=dur * 0.90,
                                    amp=0.095,
                                    brightness=0.66,
                                    detune_cents=km_c * 0.5,
                                    target_note=transpose(p_bend, 1 if (idx_d % 4 == 0) else -1),
                                    slide_dur=2.0,
                                    pan=PAN_PIANO_L if (idx_d % 4 == 0) else PAN_PIANO_R,
                                    send=0.15,
                                )
                            sleep_staggered(dur, stag_d)

                        # Beats 52.0 -> 72.0 (20.0 beats):
                        # `TRIO_PHRASE` (Cello + Oud + Guqin + microtonal Fluid Piano bends)
                        for idx_t, (_, sh_c, _, vc_n, vc_c, km_n, _, oud_n, gq_n, dur) in enumerate(TRIO_PHRASE):
                            play_pure_cello(
                                m_pitch(vc_n, vc_c),
                                dur=dur * 0.94,
                                amp=0.12,
                                pan=PAN_HUMAN_VC,
                                gritty=True,
                                send=0.15,
                            )
                            stag_t = 0.0
                            if oud_n:
                                sleep(0.025)
                                stag_t += 0.025
                                play_pure_oud(
                                    m_pitch(oud_n, 0.0),
                                    dur=dur * 0.60,
                                    amp=0.095,
                                    pan=PAN_HUMAN_OUD,
                                    send=0.14,
                                )
                            if idx_t in (1, 3, 5):
                                sleep(0.025)
                                stag_t += 0.025
                                play_piano(
                                    km_n,
                                    dur=dur * 0.85,
                                    amp=0.09,
                                    brightness=0.60,
                                    detune_cents=sh_c,
                                    target_note=transpose(km_n, -1),
                                    slide_dur=1.8,
                                    pan=PAN_PIANO_R if idx_t == 3 else PAN_PIANO_L,
                                    send=0.15,
                                )
                            sleep(dur * 0.5 - stag_t)
                            if gq_n:
                                play_pure_guqin(
                                    m_pitch(gq_n, 0.0),
                                    dur=dur * 0.48,
                                    amp=0.095,
                                    pan=PAN_HUMAN_GUQIN,
                                    send=0.15,
                                )
                            sleep(dur * 0.5)

                        # Beats 72.0 -> 92.0 (20.0 beats = 5 bars of 4/4):
                        # Shimmering microtonal eighth-note Fluid Piano arpeggios
                        # + Cello, Oud, and Guqin in `MELODIC_CELLS_1B`
                        notes_bar_1b = ("D4", "Eb4", "F4", "A4", "Bb4", "C5", "D5", "F5")
                        detunes_1b = (-31.0, 0.0, +35.0, +51.0, -14.0, +35.0, 0.0, -18.0)
                        arp_step = 0
                        for c_idx, (km_n, vc_n, _, cents, dur) in enumerate(MELODIC_CELLS_1B):
                            play_pure_cello(
                                m_pitch(vc_n, cents * 0.5),
                                dur=dur * 0.94,
                                amp=0.14 + 0.004 * c_idx,
                                pan=PAN_HUMAN_VC,
                                gritty=True,
                                send=0.14,
                            )
                            if c_idx % 2 == 0:
                                play_pure_oud(
                                    m_pitch(vc_n, 0.0) + 12.0,
                                    dur=dur * 0.75,
                                    amp=0.11,
                                    pan=PAN_HUMAN_OUD,
                                    send=0.14,
                                )
                            else:
                                play_pure_guqin(
                                    m_pitch(km_n, cents),
                                    dur=dur * 0.75,
                                    amp=0.105,
                                    pan=PAN_HUMAN_GUQIN,
                                    send=0.14,
                                )
                            n_eighths = int(round(dur / 0.5))
                            for _ in range(n_eighths):
                                n_p = notes_bar_1b[(c_idx + arp_step) % len(notes_bar_1b)]
                                d_c = detunes_1b[(arp_step + c_idx) % len(detunes_1b)]
                                # Shift alternate low-mid 8th notes up +1 octave to clear 293-440 Hz for Kamancheh
                                n_p_voiced = transpose(n_p, 12) if (arp_step % 2 == 1 and to_midi(n_p) < 72.0) else n_p
                                play_piano(
                                    n_p_voiced,
                                    dur=0.42,
                                    amp=(0.074 if (arp_step % 2 == 1) else 0.082) + 0.0008 * arp_step,
                                    brightness=0.70 if (arp_step % 2 == 1) else 0.64,
                                    sustain=0.28,
                                    release=0.48,
                                    detune_cents=d_c,
                                    pan=-0.21 + 0.06 * (arp_step % 8),
                                    send=0.13,
                                )
                                arp_step += 1
                                sleep(0.5)

                        # ----------------------------------------------------
                        # SECTION 2 (Beats 92.0 -> 304.0):
                        # Polyrhythmic Swarm — Fluid Piano Tuplets
                        # (`5, 6, 7, 8, 9, 10, 11` notes per 4-beat bar) + Plucks!
                        # ----------------------------------------------------
                        # Sub-Phase 2A & 2B: 46 bars of 4/4 (Beats 92.0 -> 276.0 = 184.0 beats)
                        for bar_idx in range(46):
                            div = [5, 6, 7, 8, 9, 10, 11][bar_idx % 7]
                            step_b = 4.0 / float(div)
                            is_2b = bar_idx >= 18
                            is_intro_lament = bar_idx < 4          # Bars 0..3 (Beats 92..108): Solo Kamancheh Saba lament
                            is_violin_climax = 33 <= bar_idx <= 36 # Bars 33..36 (Beats 224..240): High Violin Saba climax
                            is_omen2_spot = bar_idx in (44, 45)    # Bars 44..45 (Beats 268..276): Subliminal 11th Omen #2 spotlight

                            # Anchoring Cello accent on even bars (and Bar 0 arrival), avoiding continuous 46-bar low-mid wall
                            bass_root = ("D2", "Eb2", "F2", "Gb2", "A2", "G2", "C2")[bar_idx % 7]
                            has_even_vc = False
                            if bar_idx == 0:
                                play_pure_cello(
                                    m_pitch(bass_root, 0.0),
                                    dur=1.6,
                                    amp=0.14,
                                    pan=PAN_HUMAN_VC,
                                    gritty=False,
                                    send=0.12,
                                )
                            elif not is_intro_lament and not is_omen2_spot and (bar_idx % 2 == 0) and bar_idx not in (34, 36):
                                has_even_vc = True
                                play_pure_cello(
                                    m_pitch(bass_root, 0.0),
                                    dur=1.45,
                                    amp=0.18 if not is_2b else 0.21,
                                    pan=PAN_HUMAN_VC,
                                    gritty=(bar_idx % 4 == 0),
                                    send=0.12,
                                )

                            for k in range(div):
                                p_midi = SABA_TUPLET_PITCHES[(bar_idx * 3 + k * 2) % len(SABA_TUPLET_PITCHES)]
                                if is_intro_lament:
                                    # Bars 0..3 (Beats 92..108): Solo Saba lament intro shadow
                                    p_voiced = (p_midi + 12.0 if p_midi < 72.0 else p_midi)
                                    acc = 1.16 if k == 0 else (1.02 if (k % 2 == 0) else 0.88)
                                    play_piano(
                                        p_voiced,
                                        dur=step_b * 0.95,
                                        amp=0.085 * acc,
                                        brightness=0.72,
                                        pan=(PAN_PIANO_L * 0.55) if (k % 2 == 0) else (PAN_PIANO_R * 0.55),
                                        send=0.11,
                                    )
                                    if k == 0 and bar_idx == 0:
                                        oud_p = p_midi if p_midi >= 50.0 else (p_midi + 12.0)
                                        play_pure_oud(oud_p, dur=step_b * 1.6, amp=0.11, pan=PAN_HUMAN_OUD, send=0.12)
                                    elif k == div // 2:
                                        play_pure_guqin(p_voiced, dur=step_b * 1.6, amp=0.10, pan=PAN_HUMAN_GUQIN, send=0.12)
                                    sleep(step_b)
                                    continue

                                # Bars 4..45 (Beat 108.0 = 66.39s onward): lift <F4 tuplets into upper-mid pocket
                                # and compose asymmetrical breathing rests so polyrhythmic groupings leap out cleanly!
                                p_voiced = (
                                    (p_midi + 12.0 if p_midi < (74.0 if is_omen2_spot else 72.0) else p_midi)
                                    if (is_omen2_spot or (k % 2 == 1) or p_midi < 65.0)
                                    else p_midi
                                )
                                is_group_accent = k in (0, div // 2) or (div >= 8 and k == (div * 3) // 4)
                                acc = 1.22 if k == 0 else (1.08 if is_group_accent else 0.82)
                                base_p_amp = (
                                    0.082
                                    if is_omen2_spot
                                    else ((0.155 if not is_2b else 0.185) * (0.74 if is_violin_climax else 1.0))
                                )
                                p_amp = base_p_amp * acc
                                skip_tuplet_note = (
                                    (k % 2 == 1 and k != div // 2)
                                    if is_omen2_spot
                                    else (
                                        (div >= 7 and k in (div // 3, div - 2) and k != div // 2)
                                        or (bar_idx % 4 == 3 and k >= div - 2 and k != div // 2)
                                        or (div <= 6 and (bar_idx % 2 == 1) and k == div - 1)
                                    )
                                )
                                stag_k = 0.0
                                if k == 0 and has_even_vc:
                                    sleep(0.022)
                                    stag_k += 0.022
                                if not skip_tuplet_note:
                                    play_piano(
                                        p_voiced,
                                        dur=step_b * 0.72,
                                        sustain=step_b * 0.28,
                                        release=min(0.22, step_b * 0.42),
                                        amp=p_amp,
                                        brightness=0.78 if is_omen2_spot else (0.75 if is_2b else 0.69),
                                        pan=(PAN_PIANO_L * 0.55) if (k % 2 == 0) else (PAN_PIANO_R * 0.55),
                                        send=0.09,
                                    )
                                if k == 0 and not is_omen2_spot:
                                    sleep(0.022)
                                    stag_k += 0.022
                                    oud_p = p_midi if p_midi >= 55.0 else (p_midi + 12.0)
                                    play_pure_oud(
                                        oud_p,
                                        dur=step_b * 1.45,
                                        amp=0.165 if not is_2b else 0.20,
                                        pan=PAN_HUMAN_OUD,
                                        send=0.11,
                                    )
                                elif k == div // 2:
                                    if not skip_tuplet_note:
                                        sleep(0.020)
                                        stag_k += 0.020
                                    play_pure_guqin(
                                        p_voiced,
                                        dur=step_b * 1.5,
                                        amp=0.088 if is_omen2_spot else (0.165 if not is_2b else 0.20),
                                        pan=PAN_HUMAN_GUQIN,
                                        send=0.11,
                                    )
                                elif is_2b and not is_omen2_spot and k == div - 1:
                                    if not skip_tuplet_note:
                                        sleep(0.020)
                                        stag_k += 0.020
                                    play_marimba(
                                        p_voiced,
                                        dur=step_b * 1.2,
                                        amp=0.165,
                                        pan=PAN_MARIMBA,
                                        send=0.09,
                                    )
                                sleep_staggered(step_b, stag_k)

                        # Sub-Phase 2C (Beats 352.0 -> 380.0 | 28.0 beats = 7 bars):
                        # Tense Dynamic Valley (Beats 352.0 -> 372.0, 20.0 beats): whisper-quiet Oud & Guqin
                        valley_plucks = [
                            ("D3",  0.0, "A3",   +2.0, 5.0),
                            ("Eb3", +35.0, "Gb4", -10.0, 5.0),
                            ("F3",  -14.0, "D4",    0.0, 5.0),
                            ("A2",   +2.0, "Eb4", +35.0, 5.0),
                        ]
                        for o_n, o_c, g_n, g_c, v_dur in valley_plucks:
                            play_pure_oud(m_pitch(o_n, o_c), dur=v_dur * 0.7, amp=0.06, pan=PAN_HUMAN_OUD, send=0.15)
                            sleep(v_dur * 0.5)
                            play_pure_guqin(m_pitch(g_n, g_c), dur=v_dur * 0.7, amp=0.06, pan=PAN_HUMAN_GUQIN, send=0.15)
                            sleep(v_dur * 0.5)
                        # Beats 372.0 -> 380.0 (8.0 beats): Tremolo Cello & Viola surge into Section 3
                        # Real measured 32nd-note bowed tremolo, crescendo through both bars
                        trem_blocks = (
                            (m_pitch("D2", 0.0), m_pitch("A3", +2.0), 0.28, 0.24, 0.55, 0.85),
                            (m_pitch("A2", +2.0), m_pitch("Eb4", +35.0), 0.34, 0.28, 0.85, 1.15),
                        )
                        for blk_t, (vc_tp, va_tp, vc_ta, va_ta, g0, g1) in enumerate(trem_blocks):
                            n_strokes = 32
                            for st in range(n_strokes):
                                g = g0 + (g1 - g0) * (st / (n_strokes - 1.0))
                                stroke_kw = {"attack": 0.012, "sustain": 0.07, "release": 0.07, "loop": False, "humanize_ms": 6.0}
                                play_pure_cello(vc_tp, dur=0.15, amp=vc_ta * g, pan=PAN_HUMAN_VC, gritty=True, send=0.12, **stroke_kw)
                                sleep(0.024)
                                play_pure_viola(va_tp, dur=0.15, amp=va_ta * g, pan=PAN_HUMAN_VLA, gritty=True, send=0.12, **stroke_kw)
                                is_last_stroke = blk_t == 1 and st == n_strokes - 1
                                # Compensate 0.024 stagger + initial 0.035 offset to exact 0.012-beat micro-offset in Section 3
                                sleep((0.125 - 0.024 - 0.035 + 0.012) if is_last_stroke else (0.125 - 0.024))

                        # ----------------------------------------------------
                        # SECTION 3: HYPER-QUANTIZED MECHANICAL OSTINATO &
                        #            GLITTERING 12-TET PIANO TOCCATA (Beats 304.0 -> 454.0)
                        # ----------------------------------------------------
                        with fx("eq", low_shelf=-3.0, mid_gain=2.0, high_shelf=4.0, low_freq=260.0, high_freq=1400.0):
                            with fx("distortion", distort=0.18, mix=0.25):
                                # 3A (Beats 304.0 -> 334.0 | 30.0 beats): Rigid 16th-note 12-TET quantization grid
                                grid_notes_3a = ["C4", "G4", "E5", "B4", "D5", "F#5", "A4", "E4"]
                                for step in range(120):
                                    # 120 * 0.25 = 30.0 beats
                                    p_3a = step / 119.0
                                    n_p = grid_notes_3a[step % len(grid_notes_3a)]
                                    pan_3a = -0.26 + (step % 5) * 0.13
                                    play(
                                        n_p,
                                        synth="piano",
                                        brightness=0.82 + 0.08 * p_3a,
                                        sustain=0.12,
                                        release=0.15,
                                        cutoff=3200.0 + 1200.0 * p_3a,
                                        cutoff_peak=4200.0 + 1200.0 * p_3a,
                                        cutoff_decay=0.09,
                                        res=0.20 + 0.06 * p_3a,
                                        noise=0.03 + 0.05 * p_3a,
                                        noise_cutoff=3200.0 + 1200.0 * p_3a,
                                        amp=0.115 + 0.025 * p_3a,
                                        pan=pan_3a,
                                        send=0.13,
                                    )
                                    play(
                                        to_midi(n_p) + 12.0,
                                        synth="saw",
                                        attack=0.003,
                                        sustain=0.08,
                                        release=0.08,
                                        cutoff=2400.0 + 1400.0 * p_3a,
                                        cutoff_peak=3200.0 + 1600.0 * p_3a,
                                        cutoff_decay=0.07,
                                        res=0.20 + 0.08 * p_3a,
                                        noise=0.02 + 0.04 * p_3a,
                                        noise_cutoff=2800.0 + 1400.0 * p_3a,
                                        amp=0.008 + 0.015 * p_3a,
                                        pan=pan_3a,
                                        send=0.10,
                                    )
                                    sleep(0.25)
                                # Now at Beat 410.012

                                # 3B (Beats 410.0 -> 528.0 | 118.0 beats): Glittering, relentless 12-TET piano toccata
                                # Filter cutoff, resonance, brightness, and actuator noise progressively open toward the end.
                                # Starting around 4:25 (Beat 464.0, step 216), note decay/tail gradually lengthens for extra intensity.
                                utopia_arp = ["C4", "E4", "G4", "B4", "D5", "E5", "F#5", "G5", "B5", "G5", "F#5", "E5", "D5", "B4", "G4", "E4"]
                                # First 110.0 beats (440 sixteenth-notes from 410.0 -> 520.0)
                                for step in range(440):
                                    p_3b = step / 439.0
                                    # Decay ramp begins at ~4:25 (Beat 464.0 = step 216 of 3B)
                                    p_dec = max(0.0, (step - 216) / (439.0 - 216.0))
                                    n_p = utopia_arp[step % len(utopia_arp)]
                                    pan_3b = -0.315 + (step % 8) * 0.09
                                    p_send_3b = 0.0 if step >= 432 else (0.11 + 0.07 * p_dec)
                                    s_send_3b = 0.0 if step >= 432 else (0.09 + 0.06 * p_dec)
                                    play(
                                        n_p,
                                        synth="piano",
                                        brightness=0.82 + 0.16 * p_3b,
                                        sustain=0.10 + 0.32 * p_dec,
                                        release=0.14 + 0.76 * p_dec,
                                        cutoff=2800.0 + 3400.0 * (p_3b ** 1.15),
                                        cutoff_peak=3500.0 + 4100.0 * (p_3b ** 1.15),
                                        cutoff_decay=0.09 + 0.36 * p_dec,
                                        res=0.24 + 0.24 * p_3b,
                                        noise=0.06 + 0.26 * (p_3b ** 1.20),
                                        noise_cutoff=2700.0 + 3500.0 * (p_3b ** 1.15),
                                        amp=0.135 + 0.079 * p_3b,
                                        pan=pan_3b,
                                        send=p_send_3b,
                                    )
                                    play(
                                        n_p,
                                        synth="saw",
                                        attack=0.003,
                                        sustain=0.085 + 0.235 * p_dec,
                                        release=0.085 + 0.565 * p_dec,
                                        cutoff=1050.0 + 4000.0 * (p_3b ** 1.20),
                                        cutoff_peak=1450.0 + 4800.0 * (p_3b ** 1.20),
                                        cutoff_decay=0.07 + 0.31 * p_dec,
                                        res=0.26 + 0.26 * p_3b,
                                        noise=0.05 + 0.32 * (p_3b ** 1.20),
                                        noise_cutoff=1600.0 + 4500.0 * (p_3b ** 1.20),
                                        amp=0.022 + 0.056 * (p_3b ** 1.15),
                                        pan=pan_3b,
                                        send=s_send_3b,
                                    )
                                    sleep(0.25)
                                # Final 8.0 beats (Beats 520.0 -> 528.0 | 32 steps of 0.25): Zero reverb send, hard stop at 528.0!
                                for step in range(32):
                                    is_final_note = step == 31
                                    p_fin = step / 31.0
                                    n_p = utopia_arp[step % len(utopia_arp)]
                                    pan_fin = -0.315 + (step % 8) * 0.09
                                    # Ensure lengthening decay never bleeds past Beat 528.0
                                    rem_beats = (32 - step) * 0.25 - 0.015
                                    p_sus = 0.20 if is_final_note else min(0.42 + 0.10 * p_fin, rem_beats * 0.45)
                                    p_rel = 0.004 if is_final_note else min(0.90 + 0.25 * p_fin, max(0.004, rem_beats - p_sus))
                                    s_sus = 0.20 if is_final_note else min(0.32 + 0.08 * p_fin, rem_beats * 0.45)
                                    s_rel = 0.004 if is_final_note else min(0.65 + 0.20 * p_fin, max(0.004, rem_beats - s_sus))
                                    play(
                                        n_p,
                                        synth="piano",
                                        brightness=0.98,
                                        sustain=p_sus,
                                        release=p_rel,
                                        cutoff=6200.0 + 1000.0 * p_fin,
                                        cutoff_peak=7600.0 + 1000.0 * p_fin,
                                        cutoff_decay=0.45 + 0.15 * p_fin,
                                        res=0.48 + 0.06 * p_fin,
                                        noise=0.32 + 0.08 * p_fin,
                                        noise_cutoff=6200.0 + 1000.0 * p_fin,
                                        amp=0.214 + 0.016 * p_fin,
                                        pan=pan_fin,
                                        send=0.0,
                                    )
                                    play(
                                        n_p,
                                        synth="saw",
                                        attack=0.003,
                                        sustain=s_sus,
                                        release=s_rel,
                                        cutoff=5050.0 + 1350.0 * p_fin,
                                        cutoff_peak=6250.0 + 1350.0 * p_fin,
                                        cutoff_decay=0.38 + 0.12 * p_fin,
                                        res=0.52 + 0.05 * p_fin,
                                        noise=0.37 + 0.08 * p_fin,
                                        noise_cutoff=6100.0 + 1100.0 * p_fin,
                                        amp=0.078 + 0.010 * p_fin,
                                        pan=pan_fin,
                                        send=0.0,
                                    )
                                    sleep((0.25 - 0.012) if is_final_note else 0.25)
                        # Now at Beat 528.0 -> silent to 530.0
                        sleep(2.0)

                    # ========================================================
                    # THREAD 3: UNCANNY AI CLONES (`center_ai_bus`) & RECURSIVE
                    #           OVERFITTING SWARM (Offset 0.070 beats = ~40 ms)
                    # ========================================================
                    @live_thread
                    def ai_doppelganger_mirror():
                        with center_ai_bus():
                            sleep(0.070)
                            vowels_cycle = ("i", "e", "u", "a", "o")
                            # ------------------------------------------------
                            # SECTION 1 (Beats 0.0 -> 92.0 | 0:00 -> 0:57.5):
                            # Ghostly AI clones, canonical 2/3-voice halos &
                            # flanger-modulated spatial clone multiplication
                            # ------------------------------------------------
                            # Wait 10 beats while glassy tritone decays and solo human Kamancheh begins its lament
                            sleep(10.0)

                            # Beats 10.0 -> 31.0 (21.0 beats = 6 x 3.5 beats):
                            # Sparse, non-thematic spectral overtone halos (no immediate echo of Kamancheh!)
                            early_clone_notes = [
                                ("A4",  3.5,   +2.0,  0.42, "e"),
                                ("C5",  3.5,  -31.0, -0.48, "o"),
                                ("F5",  3.5,  +51.0,  0.52, "u"),
                                ("E4",  3.5,  -14.0, -0.55, "i"),
                                ("A4",  3.5,   +2.0,  0.46, "a"),
                                ("D5",  3.5,    0.0, -0.50, "o"),
                            ]
                            for pitch_s, dur, cents, pan_pos, v_ch in early_clone_notes:
                                p_m = m_pitch(pitch_s, cents)
                                play_imitating_clone_note(
                                    p_m,
                                    dur=dur * 0.85,
                                    amp=0.068,
                                    pan=pan_pos * 0.5,
                                    quant_factor=0.50,
                                    vowel=v_ch,
                                    send=0.12,
                                    humanity=1.0,
                                )
                                sleep(0.025)
                                play(
                                    p_m + 12.0,
                                    synth="additive",
                                    partials=(1.0, 0.45, 0.30, 0.18, 0.10),
                                    inharmonicity=0.0006,
                                    attack=dur * 0.22,
                                    sustain=dur * 0.42,
                                    release=dur * 0.45,
                                    detune_cents=-5.0,
                                    cutoff=4600.0,
                                    amp=0.038,
                                    pan=-pan_pos * 0.6,
                                    send=0.14,
                                )
                                sleep_staggered(dur, 0.025)

                            # Beats 31.0 -> 72.0 (41.0 beats = 8 x 5.0 + 1.0):
                            # Slow, atmospheric 2-voice and 3-voice harmonic fifth/fourth drones
                            canon_clone_pitches = (
                                ("A4",   +2.0), ("C5", -31.0), ("G4",   -4.0), ("F5", +51.0),
                                ("E4",  -14.0), ("A4",  +2.0), ("C5",  -31.0), ("D5",   0.0),
                            )
                            for i_c, (base_p, cents) in enumerate(canon_clone_pitches):
                                dur = 5.0
                                q_fac = 0.60 + 0.20 * (i_c / 7.0)
                                n_clones = 2 if i_c < 4 else 3
                                stag_c = 0.0
                                for clone_idx in range(n_clones):
                                    c_pan = (-0.38 + 0.76 * clone_idx) if n_clones == 2 else (-0.48 + 0.48 * clone_idx)
                                    semi_off = (0 if clone_idx == 0 else -5) if n_clones == 2 else (clone_idx * 7 - 7)
                                    play_imitating_clone_note(
                                        m_pitch(base_p, cents) + semi_off,
                                        dur=dur * 0.86,
                                        amp=0.056 if n_clones == 2 else 0.050,
                                        pan=c_pan,
                                        quant_factor=q_fac,
                                        vowel=vowels_cycle[(i_c + clone_idx) % len(vowels_cycle)],
                                        send=0.11,
                                        humanity=0.85 * (1.0 - i_c / 8.0),  # drains as the clone quantizes
                                    )
                                    if clone_idx == 0:
                                        play(
                                            m_pitch(base_p, cents) + 12.0,
                                            synth="additive",
                                            partials=(1.0, 0.42, 0.24, 0.12),
                                            inharmonicity=0.0005,
                                            attack=dur * 0.20,
                                            sustain=dur * 0.45,
                                            release=dur * 0.35,
                                            cutoff=4800.0,
                                            amp=0.028,
                                            pan=-c_pan * 0.7,
                                            send=0.13,
                                        )
                                    sleep(0.025)
                                    stag_c += 0.025
                                sleep_staggered(dur, stag_c)
                            sleep(1.0)

                            # Beats 72.0 -> 92.0 (20.0 beats):
                            # Phase 1B — Lush, seductive multiplication across the dome with flanger
                            p_set_1b = ("D4", "A3", "Eb4", "F4", "Gb4", "G4", "A4", "Bb4", "C5", "D5", "F5")
                            c_set_1b = (0.0, +2.0, +35.0, -14.0, -10.0, -4.0, -18.0, -12.0, -31.0, 0.0, +51.0)
                            with fx("flanger", phase=3.0, depth=0.0016, mix=0.12):
                                for step in range(20):
                                    q_1b = 0.82 + 0.18 * (step / 19.0)
                                    stag_1b = 0.0
                                    for c_i in range(2):
                                        idx_p = (step * 3 + c_i * 5) % len(p_set_1b)
                                        p_m_raw = m_pitch(p_set_1b[idx_p], c_set_1b[idx_p])
                                        # Voice 2nd clone reflection +1 octave when in low-mids to open 800-2500 Hz presence
                                        p_m = (p_m_raw + 12.0) if (c_i == 1 and p_m_raw < 72.0) else p_m_raw
                                        angle = step * 0.32 + c_i * 2.09
                                        pan_val = 0.28 * math.sin(angle)
                                        play_cold_ai_clone_note(
                                            p_m,
                                            dur=0.88,
                                            amp=(0.058 if c_i == 0 else 0.052) + 0.0014 * step,
                                            pan=pan_val,
                                            quant_factor=q_1b,
                                            vowel=vowels_cycle[(step + c_i) % len(vowels_cycle)],
                                            send=0.10,
                                        )
                                        sleep(0.025)
                                        stag_1b += 0.025
                                    sleep_staggered(1.0, stag_1b)

                            # ------------------------------------------------
                            # SECTION 2 (Beats 92.0 -> 304.0):
                            # Shepard-Risset Clone Spiral (`fx("bitcrusher")` & `fx("slicer")`)
                            # ------------------------------------------------
                            # Sub-Phase 2A (Beats 92.0 -> 164.0 | 72.0 beats = 36 steps x 2.0 beats):
                            # Shepard-Risset ascending octatonic/tritone clone spiral
                            with fx("bitcrusher", bits=10, sample_rate=16000, mix=0.34):
                                for step_2a in range(36):
                                    pn, pc = SPIRAL_CLONE_RING[step_2a % len(SPIRAL_CLONE_RING)]
                                    # Hushed shadow during Bars 0..3 (step_2a < 8, Beats 92..108) so solo Kamancheh Saba lament shines
                                    c_amp_2a = (0.072 + 0.008 * step_2a) if step_2a < 8 else 0.155
                                    play_cold_ai_clone_note(
                                        m_pitch(pn, pc),
                                        dur=1.75,
                                        amp=c_amp_2a,
                                        pan=0.22 * ((-1) ** step_2a),
                                        quant_factor=1.0,
                                        vowel=vowels_cycle[step_2a % len(vowels_cycle)],
                                        send=0.08,
                                    )
                                    sleep(2.0)

                            # Sub-Phase 2B (Beats 164.0 -> 276.0 | 112.0 beats = 112 steps x 1.0 beat):
                            # Accelerating Shepard-Risset octatonic/tritone clone spiral with `fx("slicer")`
                            with fx("bitcrusher", bits=9, sample_rate=13500, mix=0.38):
                                with fx("slicer", phase=0.25, wave="square", pulse_width=0.55, mix=0.42):
                                    for step_2b in range(112):
                                        pn, pc = SPIRAL_CLONE_RING[(step_2b * 2 + (step_2b // 12)) % len(SPIRAL_CLONE_RING)]
                                        # Duck mid-register clone chatter during Violin climax (60..75) and Subliminal Omen #2 spotlight (104..111)
                                        c_amp_2b = 0.082 if (step_2b >= 104) else (0.135 if (60 <= step_2b < 76) else 0.18)
                                        p_2b_m = m_pitch(pn, pc)
                                        if step_2b >= 98 and p_2b_m < 69.0:
                                            p_2b_m += 12.0
                                        play_cold_ai_clone_note(
                                            p_2b_m,
                                            dur=0.92,
                                            amp=c_amp_2b,
                                            pan=0.28 * ((-1) ** step_2b),
                                            quant_factor=1.0,
                                            vowel=vowels_cycle[step_2b % len(vowels_cycle)],
                                            send=0.07,
                                        )
                                        sleep(1.0)

                            # Sub-Phase 2C (Beats 352.0 -> 380.0 | 28.0 beats):
                            # Dynamic Valley (Beats 352.0 -> 372.0): Eerie whispered AI clone shadow
                            sleep(2.0)
                            for s_idx, (s_pitch, s_dur, s_w, _) in enumerate(THEME_SABA_LAMENT_SPEC):
                                play_cold_ai_clone_note(
                                    s_pitch,
                                    dur=s_dur * 0.85,
                                    amp=0.038 * s_w,
                                    pan=0.10 * ((-1) ** s_idx),
                                    quant_factor=1.0,
                                    vowel="u",
                                    send=0.12,
                                )
                                sleep(s_dur)
                            # Beats 370.0 -> 380.0 (10.0 beats): Rising 12-TET arpeggiated lock into Section 3
                            riser_notes = ["D4", "F#4", "A4", "C5", "D5", "F#5", "A5", "C6", "D6", "F#5"]
                            for r_i, r_n in enumerate(riser_notes):
                                play_cold_ai_clone_note(
                                    to_midi(r_n),
                                    dur=0.92,
                                    amp=0.11 + 0.009 * r_i,
                                    pan=0.22 * ((-1) ** r_i),
                                    quant_factor=1.0,
                                    vowel="a",
                                    send=0.08,
                                )
                                sleep((1.0 - 0.070) if r_i == 9 else 1.0)

                        # ----------------------------------------------------
                        # SECTION 3: AUTO-TUNED SYNTHETIC CHOIR CLONES (Beats 304.0 -> 454.0)
                        # ----------------------------------------------------
                        # 3A (Beats 304.0 -> 334.0 | 30.0 beats): Clones snap to zero-vibrato 12-TET chords
                        snap_chords = [
                            ["C4", "E4", "G4", "B4"],
                            ["D4", "F#4", "A4", "C#5"],
                            ["E4", "G#4", "B4", "D#5"],
                            ["F#4", "A#4", "C#5", "F5"],
                            ["G4", "B4", "D5", "F#5"],
                            ["C4", "E4", "G4", "B4", "D5"],
                        ]
                        for ch in snap_chords:
                            stag_3a = 0.0
                            for n_i, n_p in enumerate(ch):
                                play(
                                    n_p,
                                    synth="formant",
                                    vowel="a",
                                    attack=0.05,
                                    sustain=4.2 - stag_3a,
                                    release=0.75,
                                    cutoff=2850.0,
                                    vibrato_depth=0.0,  # Perfectly flat auto-tuned sterility
                                    amp=0.22 / len(ch),
                                    pan=-0.32 + (0.64 * n_i / max(1, len(ch) - 1)),
                                    send=0.18,
                                )
                                sleep(0.025)
                                stag_3a += 0.025
                            sleep_staggered(5.0, stag_3a)
                        # Now at Beat 334.0

                        # 3B (Beats 334.0 -> 452.0 | 118.0 beats): Sterile, hyper-polished clone choir wall
                        utopia_prog = [
                            (["C4", "E4", "G4", "B4", "D5"], "a", 8.0),
                            (["A3", "C#4", "E4", "G#4", "B4"], "o", 8.0),
                            (["F4", "A4", "C5", "E5", "G5"], "e", 8.0),
                            (["D4", "F#4", "A4", "C#5", "E5"], "a", 8.0),
                            (["G3", "B3", "D4", "F#4", "A4"], "u", 8.0),
                        ]  # 40 beats x 2 = 80.0 beats (334.0 -> 414.0)
                        for _ in range(2):
                            for notes_list, v_char, dur in utopia_prog:
                                stag_u = 0.0
                                for n_i, n_p in enumerate(notes_list):
                                    play(
                                        n_p,
                                        synth="formant",
                                        vowel=v_char,
                                        attack=0.04,
                                        sustain=dur * 0.88 - stag_u,
                                        release=dur * 0.12,
                                        cutoff=2850.0,
                                        vibrato_depth=0.0,
                                        amp=0.054,
                                        pan=-0.36 + 0.18 * n_i,
                                        send=0.15,
                                    )
                                    sleep(0.025)
                                    stag_u += 0.025
                                sleep_staggered(dur, stag_u)
                        # Now at Beat 414.0

                        # Final 38.0 beats to the relay cutoff (Beats 414.0 -> 452.0):
                        # Towering synthetic vowel-wall building to peak saturation at Beat 452.0, then hard cut!
                        final_wall_steps = [
                            (["C4", "E4", "G4", "B4", "D5", "F#5"], 10.0, 0.054, 0.12, 0.2),
                            (["D4", "F#4", "A4", "C#5", "E5", "G#5"], 10.0, 0.058, 0.10, 0.2),
                            (["B4", "D#5", "F#5", "A#5", "C#6"], 10.0, 0.056, 0.05, 0.2),
                            # Final 8.0-beat block (444.0 -> 452.0): zero reverb send, hard cutoff at 452.0!
                            (["G4", "B4", "D5", "F#5", "A5", "C6"], 8.0, 0.056, 0.0, 0.005),
                        ]
                        for ch_notes, dur, v_amp, s_val, rel_val in final_wall_steps:
                            stag_f = 0.0
                            for idx_n, n_p in enumerate(ch_notes):
                                sus_val = max(0.05, (dur - stag_f) - 0.02 - rel_val)
                                play(
                                    n_p,
                                    synth="formant",
                                    vowel="a" if idx_n % 2 == 0 else "o",
                                    attack=0.02,
                                    sustain=sus_val,
                                    release=rel_val,
                                    cutoff=3200.0,
                                    vibrato_depth=0.0,
                                    amp=v_amp,
                                    pan=-0.38 + (0.76 * idx_n / max(1, len(ch_notes) - 1)),
                                    send=s_val,
                                )
                                sleep(0.025)
                                stag_f += 0.025
                            sleep_staggered(dur, stag_f)
                        # Now at Beat 452.0 -> silent during 452.0 - 454.0!
                        sleep(2.0)

                    # ========================================================
                    # THREAD 4: SIDECHAINED HARMONIC BEDS, SHEPARD-RISSET
                    #           SPIRAL & WIDE STEREO FALSE UTOPIA WALL
                    #           (Offset 0.105 beats = ~60 ms)
                    # ========================================================
                    @live_thread
                    def sidechained_sheng_and_utopia_wall():
                        with sidechain_bed_bus(trigger="taiko", amount=0.58, attack=0.008, release=0.22):
                            sleep(0.105)
                            # ------------------------------------------------
                            # SECTION 1 (Beats 0.0 -> 92.0 | 0:00 -> 0:57.5):
                            # Subtle Sheng breath clusters entering at Beat 30.0
                            # ------------------------------------------------
                            sleep(30.0)
                            # Beats 30.0 -> 92.0 (62.0 beats)
                            saba_sheng_clusters = [
                                (m_pitch("D4", 0.0), m_pitch("A4", +2.0)),
                                (m_pitch("Eb4", +35.0), m_pitch("Bb4", -12.0)),
                                (m_pitch("F4", -14.0), m_pitch("C5", -4.0)),
                                (m_pitch("Gb4", -10.0), m_pitch("D5", 0.0)),
                                (m_pitch("D4", 0.0), float(hz_to_midi(ELEVENTH_HARMONIC_D_HZ))),
                            ]
                            sheng_sec1_durs = (7.5, 7.5, 7.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0)
                            for sh_i, sh_dur in enumerate(sheng_sec1_durs):
                                p_lo, p_hi = saba_sheng_clusters[sh_i % len(saba_sheng_clusters)]
                                sh_amp = (0.032 + 0.002 * sh_i) if sh_i < 7 else (0.052 + 0.005 * (sh_i - 7))
                                play_sheng(p_lo, dur=sh_dur * 0.92, amp=sh_amp, pan=PAN_SHENG - 0.12, send=0.14)
                                sleep(0.03)
                                play_sheng(p_hi, dur=sh_dur * 0.92, amp=sh_amp * 0.85, pan=PAN_SHENG + 0.12, send=0.14)
                                sleep_staggered(sh_dur, 0.03)

                            # ------------------------------------------------
                            # SECTION 2 (Beats 92.0 -> 304.0):
                            # Endless Shepard-Risset Barberpole Illusion Spiral
                            # + Sheng Microtonal Friction Clusters
                            # ------------------------------------------------
                            # Sub-Phase 2A & 2B (Beats 92.0 -> 276.0 = 184.0 beats = 23 steps x 8.0 beats)
                            shepard_pans = (-0.36, 0.36, -0.24, 0.24, -0.14, 0.14)
                            for step_sr in range(23):
                                frac_pos = (step_sr * 0.18) % 1.0
                                is_2b_sr = step_sr >= 9
                                is_intro_sr = step_sr in (0, 1)      # Beats 92..108: Solo Kamancheh Saba lament
                                is_climax_sr = step_sr in (16, 17)   # Beats 220..236: High Violin Saba climax
                                is_omen2_sr = step_sr in (21, 22)    # Beats 260..276: High Glissando + Subliminal 11th Omen #2
                                sr_duck = 0.48 if is_intro_sr else (0.55 if is_omen2_sr else (0.68 if is_climax_sr else 1.0))

                                # 4 mid-high Shepard octave partials (starting at 220 Hz to clear 146-200 Hz low-mid mud)
                                for oct_k in range(4):
                                    oct_pos = (oct_k + frac_pos) / 4.0
                                    freq_start = 220.0 * (2.0 ** (oct_pos * 3.2))
                                    freq_end = freq_start * (2.0 ** (0.18 * 0.8))
                                    bell_w = 0.5 * (1.0 - math.cos(2.0 * math.pi * oct_pos))
                                    v_amp = (0.072 if not is_2b_sr else 0.095) * bell_w * sr_duck
                                    if v_amp > 0.005:
                                        play_hz(
                                            freq_start,
                                            target_hz=freq_end,
                                            slide_dur=7.8,
                                            attack=0.08,
                                            sustain=7.5,
                                            release=0.25,
                                            synth="sine" if (oct_k % 2 == 0) else "tri",
                                            cutoff=3400.0,
                                            vibrato_depth=0.0,
                                            amp=v_amp,
                                            pan=shepard_pans[(step_sr + oct_k) % len(shepard_pans)],
                                            send=0.12,
                                        )
                                        sleep(0.025)
                                    else:
                                        sleep(0.025)
                                # Add Sheng microtonal reed dyad with opened upper-mid/brilliance cutoff
                                p_lo, p_hi = saba_sheng_clusters[step_sr % len(saba_sheng_clusters)]
                                sh_base_amp = 0.065 if is_intro_sr else (0.078 if is_omen2_sr else (0.115 if not is_2b_sr else 0.145))
                                play_sheng(
                                    [p_lo, p_hi],
                                    dur=7.4,
                                    amp=sh_base_amp,
                                    cutoff=4800.0,
                                    pan=PAN_SHENG,
                                    send=0.12,
                                )
                                sleep_staggered(8.0, 0.025 * 4)

                            # Sub-Phase 2C (Beats 352.0 -> 380.0 | 28.0 beats):
                            # Dynamic Valley (20.0 beats): barely audible ghost harmonic
                            play_sheng(m_pitch("D4", 0.0), dur=18.5, amp=0.025, pan=PAN_SHENG, send=0.15)
                            sleep(20.0)
                            # Beats 372.0 -> 380.0 (8.0 beats): Swelling chord riser into Section 3 Wall
                            for r_v, r_n in enumerate(("D3", "A3", "D4", "F#4")):
                                play(
                                    r_n,
                                    synth="dsaw",
                                    detune=10.0,
                                    attack=1.2,
                                    sustain=6.2,
                                    release=0.4,
                                    cutoff=1450.0,
                                    vibrato_depth=0.0,
                                    amp=0.075,
                                    pan=shepard_pans[r_v % len(shepard_pans)],
                                    send=0.12,
                                )
                                sleep(0.025)
                            # Compensate initial 0.105 offset so Section 3 starts at exact Beat 380.000
                            sleep_staggered(8.0 - 0.105, 0.025 * 4)

                        # ----------------------------------------------------
                        # SECTION 3: THE FALSE UTOPIA WALL (Beats 304.0 -> 454.0)
                        # ----------------------------------------------------
                        with fx("eq", low_shelf=-4.0, mid_gain=-0.2, high_shelf=2.2, low_freq=260.0, high_freq=2400.0):
                            wall_pans = (-0.42, 0.42, -0.33, 0.33, -0.24, 0.24, -0.15, 0.15)
                            # --- SECTION 3A (Beats 304.0 -> 334.0 | 30.0 beats): Building the Plastic Wall ---
                            riser(beats=30.0, start_freq=260.0, end_freq=3400.0, curve="exponential", resonance=0.55, amp=0.105)
                            c4_maj7 = chord("C4", "major7")
                            for step in range(6):
                                # 6 * 5.0 = 30.0 beats
                                stag_3a = 0.0
                                for v_i, n_str in enumerate(c4_maj7):
                                    play(
                                        n_str,
                                        synth="dsaw",
                                        detune=10,
                                        attack=0.05,
                                        sustain=4.2 - stag_3a,
                                        release=0.75,
                                        cutoff=midi_to_hz(90 + step * 3),
                                        vibrato_depth=0.0,
                                        amp=0.048,
                                        pan=wall_pans[v_i % len(wall_pans)],
                                        send=0.16,
                                    )
                                    sleep(0.025)
                                    stag_3a += 0.025
                                sleep_staggered(5.0, stag_3a)
                            # Now at Beat 334.0

                            # --- SECTION 3B (Beats 334.0 -> 452.0 | 118.0 beats): THE STERILE CONSONANCE ---
                            # Deafening, hyper-polished, "perfectly auto-tuned" wall of orchestral sound:
                            # Smooth, plastic supersaw strings + drawbar organ brass + zero-imperfection sheen
                            # (Low F2/G2/A2/C3 wide-panned dsaw notes trimmed so low-end stereo correlation stays clean)
                            wall_chords = [
                                (["G3", "B3", "E4", "G4", "B4", "D5", "F#5"], 8.0),
                                (["E3", "A3", "C#4", "E4", "A4", "B4", "C#5"], 8.0),
                                (["F3", "A3", "C4", "E4", "G4", "B4", "D5"], 8.0),
                                (["A3", "D4", "F#4", "A4", "C#5", "E5", "F#5"], 8.0),
                                (["G3", "B3", "D4", "F#4", "A4", "B4", "D5"], 8.0),
                            ]  # 40 beats x 2 = 80.0 beats (334.0 -> 414.0)
                            for cycle in range(2):
                                for ch_pitches, dur in wall_chords:
                                    n_v = len(ch_pitches)
                                    stag_w = 0.0
                                    for v_i, n_str in enumerate(ch_pitches):
                                        v_pan = wall_pans[v_i % len(wall_pans)]
                                        sus_w = dur * 0.90 - stag_w
                                        # Plastic supersaw string wall
                                        play(
                                            n_str,
                                            synth="dsaw",
                                            detune=12,
                                            attack=0.03,
                                            sustain=sus_w,
                                            release=dur * 0.10,
                                            cutoff=2600.0 + cycle * 350.0,
                                            vibrato_depth=0.0,  # Mathematically sanitized
                                            amp=(0.35 + 0.03 * cycle) / n_v,
                                            pan=v_pan,
                                            send=0.14,
                                        )
                                        sleep(0.012)
                                        stag_w += 0.012
                                        # Sanitized additive orchestral brass/organ sheen
                                        play(
                                            to_midi(n_str) + 12.0,
                                            synth="additive",
                                            partials=(1.0, 0.85, 0.7, 0.55, 0.4, 0.3, 0.2, 0.15),
                                            inharmonicity=0.0,  # Zero natural inharmonicity
                                            attack=0.02,
                                            sustain=sus_w - 0.012,
                                            release=dur * 0.10,
                                            cutoff=3400.0 + cycle * 400.0,
                                            amp=(0.27 + 0.02 * cycle) / n_v,
                                            pan=v_pan * 0.82,
                                            send=0.12,
                                        )
                                        sleep(0.018)
                                        stag_w += 0.018
                                    sleep_staggered(dur, stag_w)
                            # Now at Beat 414.0

                            # Beats 414.0 -> 452.0 (38.0 beats): Peak decibel saturation climb right up to Beat 452.0!
                            # Notice how the final 8-beat block (444.0 -> 452.0) sets send=0.0 and release=0.004
                            # so the entire wall cuts off with razor-sharp precision at exact Beat 452.0!
                            climax_blocks = [
                                (["G3", "C4", "E4", "G4", "B4", "D5", "F#5", "A5"], 10.0, 0.41, 0.10, 0.15),
                                (["A3", "D4", "F#4", "A4", "C#5", "E5", "G#5", "B5"], 10.0, 0.44, 0.07, 0.15),
                                (["B3", "B4", "D#5", "F#5", "A#5", "C#6"], 10.0, 0.43, 0.03, 0.12),
                                (["G3", "G4", "B4", "D5", "F#5", "A5", "C6"], 8.0, 0.45, 0.0, 0.004),
                            ]
                            for ch_p, dur, tot_amp, s_val, rel_v in climax_blocks:
                                n_v = len(ch_p)
                                stag_c = 0.0
                                for v_i, n_lo in enumerate(ch_p):
                                    v_pan = wall_pans[v_i % len(wall_pans)]
                                    sus_v = max(0.05, (dur - stag_c) - 0.02 - rel_v)
                                    play(
                                        n_lo,
                                        synth="dsaw",
                                        detune=14,
                                        attack=0.02,
                                        sustain=sus_v,
                                        release=rel_v,
                                        cutoff=3400.0,
                                        vibrato_depth=0.0,
                                        amp=tot_amp / n_v,
                                        pan=v_pan,
                                        send=s_val,
                                    )
                                    sleep(0.012)
                                    stag_c += 0.012
                                    play(
                                        to_midi(n_lo) + 12.0,
                                        synth="additive",
                                        partials=(1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3),
                                        inharmonicity=0.0,
                                        attack=0.02,
                                        sustain=max(0.04, sus_v - 0.012),
                                        release=rel_v,
                                        cutoff=4600.0,
                                        amp=(tot_amp * 0.72) / n_v,
                                        pan=v_pan * 0.82,
                                        send=s_val,
                                    )
                                    sleep(0.016)
                                    stag_c += 0.016
                                sleep_staggered(dur, stag_c)
                            # Now at Beat 528.0 -> silent to 530.0
                            sleep(2.0)

                    # ========================================================
                    # THREAD 5: TAIKO, DAF, TIMPANI, SUB WEIGHT FOUNDATION &
                    #           POWER-RELAY SWITCH CUTOFF AT BEAT 452.0
                    #           (Named `taiko_...` to trigger `sidechain_bed_bus`)
                    # ========================================================
                    @live_thread
                    def taiko_percussion_and_sub_foundation():
                        # ----------------------------------------------------
                        # SECTION 1 (Beats 0.0 -> 92.0 | 0:00 -> 0:57.5):
                        # Subtle phase-locked mono `play_sub_weight` (D1=36.71 Hz,
                        # Eb1=38.89 Hz, A1=55.00 Hz), Beat 72 transition sub-drop,
                        # and Daf & Taiko heartbeat pulses
                        # ----------------------------------------------------
                        sec1_sub_roots = [
                            # Beats 0.0 -> 30.0 (30.0 beats): Silent sub during solo Kamancheh & hushed Cello/Oud/Guqin opening
                            ("D1",  6.0, 0.000, False, False),
                            ("D1",  8.0, 0.000, False, False),
                            ("Eb1", 8.0, 0.000, False, False),
                            ("D1",  8.0, 0.000, False, False),
                            # Beats 30.0 -> 52.0 (22.0 beats): Soft phrase-anchoring sub pulses under Cello-Kamancheh duet
                            ("D1",  6.0, 0.048, False, False),
                            ("A1",  5.5, 0.052, False, False),
                            ("F1",  5.5, 0.055, False, False),
                            ("D1",  5.0, 0.060, False, False),
                            # Beats 52.0 -> 72.0 (20.0 beats = 4 x 5.0): `p -> mp` with soft Daf under Trio
                            ("D1",  5.0, 0.085, True,  False),
                            ("G1",  5.0, 0.095, True,  False),
                            ("A1",  5.0, 0.105, True,  False),
                            ("D1",  5.0, 0.115, True,  False),
                            # Beats 72.0 -> 92.0 (20.0 beats = 5 x 4.0): `mp -> mf` + Taiko & Daf build into Section 2
                            ("D1",  4.0, 0.145, True,  True),
                            ("Eb1", 4.0, 0.155, True,  False),
                            ("G1",  4.0, 0.170, True,  True),
                            ("A1",  4.0, 0.185, True,  False),
                            ("D1",  4.0, 0.205, True,  True),
                        ]
                        for s_idx, (sub_n, s_dur, sub_a, with_daf, with_taiko) in enumerate(sec1_sub_roots):
                            if s_idx == 12:
                                # Transition sub-drop pulse into Phase 1B at Beat 72.0 (from v1 `ai_utopia_wall`)
                                play_hz(
                                    110.0,
                                    target_hz=38.0,
                                    slide_dur=3.5,
                                    synth="sine",
                                    attack=0.03,
                                    sustain=2.6,
                                    release=0.8,
                                    amp=0.10,
                                    pan=0.0,
                                    send=0.0,
                                )
                            if sub_a > 0.001:
                                sub_d_mult = 0.55 if s_idx < 8 else 0.72
                                play_sub_weight(sub_n, dur=s_dur * sub_d_mult, amp=sub_a, send=0.04)
                            if with_daf:
                                half_d = s_dur * 0.5
                                play_daf(dur=1.1, amp=0.095 if not with_taiko else 0.12, low=True, pan=PAN_DAF, send=0.10)
                                sleep(half_d)
                                if with_taiko:
                                    play_taiko(dur=1.6, amp=0.17, pan=0.0, send=0.08)
                                else:
                                    play_daf(dur=0.8, amp=0.08, low=False, pan=PAN_DAF, send=0.08)
                                sleep(s_dur - half_d)
                            else:
                                sleep(s_dur)

                        # ----------------------------------------------------
                        # SECTION 2 (Beats 92.0 -> 304.0 | 0:57.5 -> 2:52.5):
                        # Driving `play_sub_weight` (D1=36.71 Hz, C1=32.70 Hz,
                        # E1=41.20 Hz, A1=55.00 Hz) + Taiko & Daf Industrial Impacts
                        # ----------------------------------------------------
                        sec2_sub_cycle = ("D1", "C1", "E1", "A1", "D1", "Eb1", "G1", "A1")
                        # Sub-Phase 2A & 2B: 46 bars of 4/4 (Beats 92.0 -> 276.0 = 184.0 beats)
                        for b2 in range(46):
                            sub_n = sec2_sub_cycle[b2 % len(sec2_sub_cycle)]
                            is_intense = b2 >= 18
                            is_intro_b2 = b2 < 4            # Bars 0..3 (Beats 92..108): Solo Kamancheh Saba lament
                            is_climax_b2 = (33 <= b2 <= 36) or (44 <= b2 <= 45)  # Violin Saba climax & Subliminal Omen #2 spotlight

                            if is_intro_b2:
                                # Keep full Taiko slams & Daf groove across Bars 0..3 (Beats 92..108) while keeping sub-weight tight
                                play_sub_weight(sub_n, dur=2.1, amp=0.24, send=0.04)
                                play_taiko(dur=1.6, amp=0.30, pan=0.0, send=0.08)
                                sleep(1.5)
                                play_daf(dur=0.7, amp=0.19, low=False, pan=PAN_DAF, send=0.08)
                                sleep(1.0)
                                play_daf(dur=0.9, amp=0.20, low=True, pan=PAN_DAF, send=0.08)
                                sleep(1.5)
                                continue

                            # Beat 1 of bar: micro-stagger Sub Weight -> Taiko by 0.028b (~15 ms) to clear 10ms onset collisions
                            play_sub_weight(
                                sub_n,
                                dur=2.1,
                                amp=(0.24 if not is_intense else 0.30) * (0.82 if is_climax_b2 else 1.0),
                                send=0.04,
                            )
                            sleep(0.028)
                            play_taiko(
                                dur=1.5,
                                amp=(0.28 if not is_intense else 0.35) * (0.85 if is_climax_b2 else 1.0),
                                pan=0.0,
                                send=0.08,
                            )
                            sleep_staggered(1.5, 0.028)
                            # Beat 2.5: Syncopated Daf tak
                            play_daf(
                                dur=0.7,
                                amp=0.19 if not is_intense else 0.25,
                                low=False,
                                pan=PAN_DAF,
                                send=0.08,
                            )
                            sleep(1.0)
                            # Beat 3.5: Secondary Taiko / Timpani drive (staggered by 0.028b)
                            stag_35 = 0.0
                            if is_climax_b2:
                                play_daf(dur=0.8, amp=0.22, low=False, pan=PAN_DAF, send=0.08)
                            elif is_intense:
                                play_taiko(dur=1.2, amp=0.31, pan=0.0, send=0.07)
                                if b2 % 4 == 3:
                                    sleep(0.028)
                                    stag_35 += 0.028
                                    play_timpani(transpose(sub_n, 12), dur=1.3, amp=0.22, pan=0.0, send=0.08)
                            else:
                                play_daf(dur=0.9, amp=0.19, low=True, pan=PAN_DAF, send=0.08)
                            sleep_staggered(1.5, stag_35)

                        # Sub-Phase 2C (Beats 276.0 -> 304.0 | 28.0 beats = 7 bars):
                        # Tense Dynamic Valley (Beats 276.0 -> 296.0 = 20.0 beats): whisper heartbeat D1
                        for v_b in range(5):
                            play_sub_weight("D1", dur=3.5, amp=0.06, send=0.04)
                            if v_b == 4:
                                sleep(0.028)
                                play_daf(dur=1.0, amp=0.08, low=True, pan=PAN_DAF, send=0.08)
                                sleep_staggered(4.0, 0.028)
                            else:
                                sleep(4.0)
                        # Beats 296.0 -> 304.0 (8.0 beats): Micro-staggered Sub -> Taiko -> Timpani surge!
                        play_sub_weight("D1", dur=3.8, amp=0.38, send=0.04)
                        for t_i in range(4):
                            sleep(0.026)
                            play_taiko(dur=0.9, amp=0.28 + 0.04 * t_i, pan=0.0, send=0.08)
                            sleep_staggered(1.0, 0.026)
                        play_sub_weight("A1", dur=3.8, amp=0.45, send=0.04)
                        for t_i in range(4):
                            sleep(0.026)
                            play_taiko(dur=0.8, amp=0.36 + 0.04 * t_i, pan=0.0, send=0.08)
                            sleep(0.026)
                            play_timpani("A1", dur=0.9, amp=0.28 + 0.03 * t_i, pan=0.0, send=0.08)
                            sleep_staggered(1.0, 0.052)

                        # ----------------------------------------------------
                        # SECTION 3 (Beats 304.0 -> 454.0 | 2:52.5 -> 4:12.5):
                        # Sub-Harmonic Lock, Deep Synthetic Sub-Foundation &
                        # Physical Power Relay Switch Cutoff at Beat 452.0
                        # ----------------------------------------------------
                        # 3A (Beats 304.0 -> 334.0 | 30.0 beats): Riser and clean mono sub-harmonic lock into wall
                        riser(beats=30.0, start_freq=130.8, end_freq=2200.0, curve="exponential", resonance=0.55, amp=0.075)
                        for _ in range(6):
                            play("C1", synth="sine", attack=0.04, sustain=3.8, release=0.5, amp=0.072, pan=0.0, send=0.03)
                            sleep(0.024)
                            play_hz(
                                65.41,
                                synth="tri",
                                attack=0.12,
                                sustain=3.8,
                                release=0.5,
                                cutoff=145.0,
                                amp=0.044,
                                pan=0.0,
                                send=0.04,
                            )
                            sleep_staggered(5.0, 0.024)
                        # Now at Beat 334.0

                        # 3B (Beats 334.0 -> 452.0 | 118.0 beats): Deep synthetic sub-foundation under the False Utopia wall
                        # Trimmed redundant C2 tri & G2 saw layers so sub_20_60 and bass_60_250 stay clean and punchy
                        bass_roots = [
                            ("C1", "C2", 8.0),
                            ("A1", "A2", 8.0),
                            ("F1", "F2", 8.0),
                            ("D1", "D2", 8.0),
                            ("G1", "G2", 8.0),
                        ]  # 40 beats x 2 = 80.0 beats (334.0 -> 414.0)
                        for _ in range(2):
                            for r1, r2, dur in bass_roots:
                                play(
                                    r1,
                                    synth="sine",
                                    attack=0.03,
                                    sustain=dur * 0.86,
                                    release=dur * 0.1,
                                    amp=0.082,
                                    pan=0.0,
                                    send=0.03,
                                )
                                sleep(0.024)
                                play(
                                    r2,
                                    synth="dsaw",
                                    detune=8,
                                    attack=0.04,
                                    sustain=dur * 0.86 - 0.024,
                                    release=dur * 0.1,
                                    cutoff=165.0,
                                    amp=0.105,
                                    pan=0.0,
                                    send=0.04,
                                )
                                sleep_staggered(dur, 0.024)
                        # Beats 414.0 -> 452.0 (38.0 beats): Focused pedal C1/C2 swelling to hard cutoff at 452.0
                        for d_step, s_lvl, r_lvl in [(10.0, 0.05, 0.1), (10.0, 0.04, 0.1), (10.0, 0.02, 0.1), (8.0, 0.0, 0.005)]:
                            sus_v = d_step - 0.02 - r_lvl
                            play(
                                "C1",
                                synth="sine",
                                attack=0.02,
                                sustain=sus_v,
                                release=r_lvl,
                                amp=0.092,
                                pan=0.0,
                                send=s_lvl,
                            )
                            sleep(0.024)
                            play(
                                "C2",
                                synth="dsaw",
                                detune=10,
                                attack=0.02,
                                sustain=sus_v - 0.024,
                                release=r_lvl,
                                cutoff=175.0,
                                amp=0.115,
                                pan=0.0,
                                send=s_lvl,
                            )
                            sleep_staggered(d_step, 0.024)

                        # ====================================================
                        # EXACT BEAT 528.0 (298.93s ≈ 4:59.0):
                        # THE MAIN POWER RELAY IS CUT OFF WITH A SINGLE PHYSICAL SWITCH!
                        # (All sample rates strictly within ±5 st [0.75..1.33])
                        # ====================================================
                        # 1. Heavy mechanical breaker switch snap (dry, in-room physical transient)
                        sample("clap", amp=0.20, rate=1.32, cutoff=midi_to_hz(116), pan=0.0, send=0.0)
                        sample("hat_closed", amp=0.16, rate=0.76, cutoff=midi_to_hz(104), pan=-0.1, send=0.0)
                        # 2. Power transformer inductive collapse thump (150Hz -> 28Hz in 25ms)
                        play_hz(
                            150.0,
                            target_hz=28.0,
                            slide_dur=0.05,
                            attack=0.001,
                            sustain=0.015,
                            release=0.06,
                            synth="sine",
                            amp=0.34,
                            pan=0.0,
                            send=0.0,
                        )
                        # 3. Metallic knife-switch spring clunk
                        play_hz(
                            940.0,
                            target_hz=620.0,
                            slide_dur=0.03,
                            synth="fm",
                            mod_ratio=2.85,
                            mod_index=3.5,
                            attack=0.001,
                            sustain=0.01,
                            release=0.045,
                            amp=0.16,
                            pan=0.05,
                            send=0.0,
                        )
                        # 1.07s (2.0 beats) of stunned silence after the relay switch cutoff to 5:00.0 (Beat 530.0)
                        sleep(2.0)

                    # ========================================================
                    # THREAD 6: CRYSTALLINE DIGITAL SHIMMER DUST (Section 1B & 3)
                    # ========================================================
                    @live_thread
                    def granular_cloud():
                        # Silent during Phase 1A (Beats 0.0 -> 72.0)
                        sleep(72.0)
                        # Phase 1B (Beats 72.0 -> 92.0 = 5 bars x 4.0 beats):
                        # Sparse high-frequency 32nd-note digital grain flickers
                        grain_freqs_1b = (
                            880.0, 1320.0, 1760.0, 2420.0, 1980.0, 2936.6,
                            1174.7, 1613.3, 2200.0, 3226.6, 1468.3, 2640.0,
                        )
                        for bar_1b in range(5):
                            sleep(2.5)
                            for g_i in range(12):
                                g_freq = grain_freqs_1b[(bar_1b * 3 + g_i) % len(grain_freqs_1b)]
                                is_fm = g_i % 2 == 0
                                g_kw = {"mod_ratio": 2.718, "mod_index": 2.0} if is_fm else {"partials": (1.0, 0.5, 0.25)}
                                play_hz(
                                    g_freq,
                                    synth="fm" if is_fm else "additive",
                                    attack=0.003,
                                    sustain=0.04,
                                    release=0.05,
                                    cutoff=3600.0,
                                    amp=0.024 + 0.003 * bar_1b,
                                    pan=0.30 * math.sin(bar_1b * 1.1 + g_i * 0.75),
                                    send=0.14,
                                    **g_kw,
                                )
                                sleep(0.125)
                        # Section 2A (Beats 92.0 -> 164.0 = 72.0 beats): silent while acoustic swarm builds
                        sleep(72.0)
                        # Section 2B (Beats 164.0 -> 276.0 = 112.0 beats = 28 bars x 4.0 beats):
                        # Micro-quantized 32nd-note algorithmic granular bursts across the dome
                        grain_freqs_2b = (
                            1760.0, 2349.3, 2936.6, 3520.0, 4186.0, 4698.6,
                            1975.5, 2637.0, 3226.6, 3951.1, 4978.0, 5873.3,
                        )
                        for bar_2b in range(28):
                            sleep(2.5)
                            is_vln_climax_g = 15 <= bar_2b <= 18
                            g_amp_base = (0.015 if is_vln_climax_g else (0.022 + 0.0007 * bar_2b))
                            for g_i in range(12):
                                g_freq = grain_freqs_2b[(bar_2b * 5 + g_i * 2) % len(grain_freqs_2b)]
                                is_fm = (g_i + bar_2b) % 2 == 0
                                g_kw = {"mod_ratio": 2.718, "mod_index": 2.1} if is_fm else {"partials": (1.0, 0.55, 0.30)}
                                play_hz(
                                    g_freq,
                                    synth="fm" if is_fm else "additive",
                                    attack=0.002,
                                    sustain=0.038,
                                    release=0.045,
                                    cutoff=5600.0,
                                    amp=g_amp_base,
                                    pan=0.32 * math.sin(bar_2b * 0.9 + g_i * 0.82),
                                    send=0.12,
                                    **g_kw,
                                )
                                sleep(0.125)
                        # Section 2C Dynamic Valley (Beats 276.0 -> 304.0 = 28.0 beats)
                        sleep(28.0)
                        # --- SECTION 3: CRYSTALLINE DIGITAL SHIMMER DUST (Beats 304.0 -> 452.0 | 148.0 beats) ---
                        # High-register quantized 32nd-note crystalline shimmer on top of the False Utopia wall,
                        # gradually rising in level, brightness, density, and (after ~4:25 / Beat 464.0) grain decay
                        shimmer_pitches = ["C6", "E6", "G6", "B6", "D6", "F#6", "A6", "B5"]
                        # First 140.0 beats (380.0 -> 520.0): 1120 steps of 0.125 beat
                        for s_idx in range(1120):
                            p_sh_env = s_idx / 1119.0
                            # Longer grain decay ramp starting at ~4:25 (Beat 464.0 = s_idx 672)
                            p_sh_dec = max(0.0, (s_idx - 672) / (1119.0 - 672.0))
                            base_sh_amp = 0.016 + 0.032 * (p_sh_env ** 1.15)
                            sh_cut = 2800.0 + 2400.0 * p_sh_env
                            sh_send = 0.0 if s_idx >= 1104 else (0.10 + 0.05 * p_sh_dec)
                            if s_idx % 2 == 0:
                                p_sh = shimmer_pitches[(s_idx // 2) % len(shimmer_pitches)]
                                is_sine = s_idx % 4 == 0
                                sh_kw = {} if is_sine else {"partials": (1.0, 0.45, 0.20), "cutoff": sh_cut}
                                play(
                                    p_sh,
                                    synth="sine" if is_sine else "additive",
                                    attack=0.002,
                                    sustain=0.05 + 0.09 * p_sh_dec,
                                    release=0.06 + 0.22 * p_sh_dec,
                                    amp=base_sh_amp,
                                    pan=0.32 * math.sin(s_idx * 0.35),
                                    send=sh_send,
                                    **sh_kw,
                                )
                            elif s_idx >= 640:
                                # Gradually fade in the odd 32nd-note grains over the second half of 3B
                                odd_fade = (s_idx - 640) / 479.0
                                p_sh = shimmer_pitches[s_idx % len(shimmer_pitches)]
                                play(
                                    p_sh,
                                    synth="additive",
                                    partials=(1.0, 0.4, 0.15),
                                    attack=0.002,
                                    sustain=0.045 + 0.08 * p_sh_dec,
                                    release=0.055 + 0.19 * p_sh_dec,
                                    cutoff=sh_cut,
                                    amp=base_sh_amp * 0.85 * odd_fade,
                                    pan=0.32 * math.sin(s_idx * 0.35),
                                    send=sh_send * 0.8,
                                )
                            sleep(0.125)
                        # Final 8.0 beats (520.0 -> 528.0): Dense 32nd-note shimmer with send=0.0 cutting off at 528.0!
                        for s_idx in range(64):
                            is_last_grain = s_idx == 63
                            p_fin_sh = s_idx / 63.0
                            p_sh = shimmer_pitches[s_idx % len(shimmer_pitches)]
                            rem_sh_beats = (64 - s_idx) * 0.125 - 0.006
                            g_sus = 0.10 if is_last_grain else min(0.14 + 0.04 * p_fin_sh, rem_sh_beats * 0.45)
                            g_rel = 0.004 if is_last_grain else min(0.28 + 0.10 * p_fin_sh, max(0.004, rem_sh_beats - g_sus))
                            play(
                                p_sh,
                                synth="additive",
                                partials=(1.0, 0.55, 0.28),
                                attack=0.002,
                                sustain=g_sus,
                                release=g_rel,
                                cutoff=5200.0 + 800.0 * p_fin_sh,
                                amp=0.048 + 0.010 * p_fin_sh,
                                pan=0.32 * math.cos(s_idx * 0.5),
                                send=0.0,
                            )
                            sleep(0.125)
                        # Now at Beat 528.0 -> silent to 530.0
                        sleep(2.0)

                    # ========================================================
                    # MAIN TIMELINE CONDUCTOR SECTIONS (454.0 Beats = 252.5s)
                    # ========================================================
                    with section("1_the_doppelgangers_and_uncanny_clones", beats=92):
                        sleep(92)

                    with section("2_polyrhythmic_swarm_and_recursive_overfitting", beats=212):
                        sleep(212)

                    with section("3_the_false_utopia_and_power_relay_cutoff", beats=150):
                        sleep(150)
