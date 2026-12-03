"""Movement I: Fault Lines & The Tempered Grid (The Eleventh Harmonic).

Duration: ~4:18 | Tempo Arc: 116 -> 119 -> 122 -> 128 BPM
Architecture:
  1. sub_tectonic_pulse_and_hijaz_call (0:00–1:15 | 145.0 beats @ 116 BPM)
     - 36.7 Hz (D1) sub-bass pulse, breath phrasing, and syncopated 7/8 (2+2+3) groove
       (THEME_FRACTURE_7_8) on Oud, Daf, Guqin, Kamancheh, Ney, and Shakuhachi in
       D Phrygian Dominant / Maqam Hijaz-Rast, with a single 3-note 11th-harmonic omen cell.
  2. polymetric_friction_7_8_vs_4_4 (1:15–2:35 | 158.0 beats @ 116 -> 119 -> 122 BPM)
     - Polymetric interplay: 7/8 (3.5-beat) modal lines (Kamancheh, Ney, Shakuhachi, Oud,
       Guqin, Daf) against 4/4 (4.0-beat) 12-TET stabs (Cello, Viola, Violin, Fluid Piano,
       French Horn, Bass Trombone), converging every 14 and 28 beats on tuning-system
       inflections (12-TET F#4 vs JI 5/4, Maqam Rast 11/9, Pythagorean comma, and 11/8).
  3. tempered_grid_overdrive (2:35–4:18 | 212.0 beats @ 128 BPM)
     - Driving 16th-note 12-TET piano/spiccato/pizzicato motor and sidechained string/brass
       open fifths over Taiko and D1 sub-bass impacts, interwoven with 7/8 microtonal
       counterlines before locking into a unison D cliffhanger.
"""

from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from monochord import (
    fx,
    in_thread,
    run_track,
    sample,
    section,
    sleep,
    use_bpm,
)

from palette import (
    D1_HZ,
    D2_HZ,
    D3_HZ,
    D4_HZ,
    PAN_EAST_INNER,
    PAN_EAST_OUTER,
    PAN_ME_INNER,
    PAN_ME_OUTER,
    PAN_WEST,
    SAMPLES_DIR,
    _dry_send_override,
    _sample_instrument_human,
    cents_to_midi,
    hall_bus,
    harmonic_midi,
    modern_master_bus,
    play_bass_trombone,
    play_breath_sample,
    play_bronze_bowl,
    play_cello,
    play_daf,
    play_eleventh_omen_cell,
    play_fluid_piano,
    play_fluid_piano_sustained,
    play_fracture_7_8,
    play_french_horn,
    play_glass_stripped,
    play_guqin,
    play_kamancheh,
    play_kamancheh_rebodied,
    play_natural_harmonic,
    play_ney,
    play_oud,
    play_pizzicato,
    play_shakuhachi,
    play_sheng,
    play_sub_weight,
    play_taiko,
    play_viola,
    play_violin,
    THEME_FRACTURE_7_8_SPEC,
    ratio_to_midi,
    sidechain_bed_bus,
    to_midi,
)

# ---------------------------------------------------------------------------
# Tuning Systems & MIDI Pitch Constants (Centered on D)
# ---------------------------------------------------------------------------
M_D2 = to_midi("D2")   # 38.0
M_G2 = to_midi("G2")   # 43.0
M_A2 = to_midi("A2")   # 45.0
M_D3 = to_midi("D3")   # 50.0
M_G3 = to_midi("G3")   # 55.0
M_A3 = to_midi("A3")   # 57.0
M_D4 = to_midi("D4")   # 62.0
M_E4 = to_midi("E4")   # 64.0
M_A4 = to_midi("A4")   # 69.0
M_D5 = to_midi("D5")   # 74.0

# Western 12-TET grid pitches (exact integer MIDI)
M_TET_FS3 = to_midi("F#3")  # 54.0 (185.00 Hz)
M_TET_G3 = to_midi("G3")    # 55.0 (196.00 Hz)
M_TET_C4 = to_midi("C4")    # 60.0 (261.63 Hz)
M_TET_CS4 = to_midi("C#4")  # 61.0 (277.18 Hz)
M_TET_FS4 = to_midi("F#4")  # 66.0 (370.00 Hz)
M_TET_G4 = to_midi("G4")    # 67.0 (392.00 Hz)
M_TET_BB4 = to_midi("Bb4")  # 70.0 (466.16 Hz)
M_TET_C5 = to_midi("C5")    # 72.0 (523.25 Hz)
M_TET_FS5 = to_midi("F#5")  # 78.0 (739.99 Hz)

# Maqam Hijaz-Rast / Just Intonation / 11th Harmonic fractional MIDI pitches on D3 & D4
M_EB3_HIJAZ = cents_to_midi("Eb3", -10.0)      # Phrygian 2nd on D3
M_FS3_JI = ratio_to_midi(D3_HZ, 5, 4)          # 5/4 Just major 3rd (53.863)
M_FS3_RAST = ratio_to_midi(D3_HZ, 11, 9)       # 11/9 Maqam Rast neutral 3rd (53.474)
M_G3_JI = ratio_to_midi(D3_HZ, 4, 3)           # 4/3 Just 4th (54.980)
M_A3_JI = ratio_to_midi(D3_HZ, 3, 2)           # 3/2 Just 5th (57.020)
M_BB3_RAST = cents_to_midi("Bb3", +50.0)       # Neutral 6th inflection (58.500)
M_C4_JI = ratio_to_midi(D3_HZ, 16, 9)          # 16/9 sub-minor 7th (59.961)

M_EB4_HIJAZ = cents_to_midi("Eb4", -10.0)      # Phrygian 2nd on D4
M_FS4_JI = ratio_to_midi(D4_HZ, 5, 4)          # 5/4 Just major 3rd (65.863 = 367.08 Hz)
M_FS4_RAST = ratio_to_midi(D4_HZ, 11, 9)       # 11/9 Maqam Rast neutral 3rd (65.474 = 358.92 Hz)
M_G4_JI = ratio_to_midi(D4_HZ, 4, 3)           # 4/3 Just 4th (66.980)
M_ELEVENTH_D4 = harmonic_midi(D1_HZ, 11)       # 11th harmonic of D1 (67.513 = 403.79 Hz)
M_A4_JI = ratio_to_midi(D4_HZ, 3, 2)           # 3/2 Just 5th (69.020)
M_BB4_HIJAZ = ratio_to_midi(D4_HZ, 8, 5)       # 8/5 Minor 6th (70.137)
M_BB4_RAST = cents_to_midi("Bb4", +50.0)       # Neutral 6th inflection (70.500)
M_C5_JI = ratio_to_midi(D4_HZ, 16, 9)          # 16/9 7th (71.961)
M_D4_PYTH_COMMA = cents_to_midi("D4", +23.46)  # Pythagorean comma +23.46c clash


# ---------------------------------------------------------------------------
# Close-Mic Acoustic Soloist & Low-Register Anchor Wrappers
# ---------------------------------------------------------------------------
def _focus_solo_pan(pan: float) -> float:
    p = float(pan)
    if abs(p) >= 0.50:
        return -0.28 if p < 0 else 0.28
    if abs(p) >= 0.18:
        return -0.14 if p < 0 else 0.14
    return p


def _play_oud_pure(note, dur: float = 1.0, amp: float = 0.24, pan: float = PAN_ME_OUTER, **kwargs) -> None:
    eff_dur = float(dur)
    m_val = to_midi(note) if isinstance(note, (int, float, str)) else 62.0
    if m_val >= 79.0:
        eff_dur = min(eff_dur, 1.20)
    kwargs.pop("gritty", None)
    kwargs.pop("cutoff", None)
    f_pan = _focus_solo_pan(pan)
    kw = dict(kwargs)
    kw["cutoff"] = 19000.0
    kw.setdefault("attack", 0.002)
    kw.setdefault("sustain", max(0.0, eff_dur * 0.54))
    kw.setdefault("release", max(0.30, eff_dur * 0.58))
    kw.setdefault("velocity", "f")
    kw.setdefault("loop", False)
    send_lvl = 0.03 if m_val < 56.0 else 0.08
    with _dry_send_override(send_lvl):
        _sample_instrument_human("oud", note, dur=eff_dur, amp=amp * 1.06, pan=f_pan, **kw)
        # Traditional double-course octave string shimmer on risha accents (A3_f/G4_f 4-15 kHz plectrum sheen)
        if m_val <= 64.0 and eff_dur >= 0.40 and "target_note" not in kwargs and "slide" not in kwargs:
            _sample_instrument_human(
                "oud",
                m_val + 12.0,
                dur=min(eff_dur * 0.78, 0.95),
                amp=amp * 0.34,
                pan=f_pan * 0.80,
                attack=0.002,
                sustain=max(0.0, eff_dur * 0.34),
                release=0.24,
                cutoff=19500.0,
                velocity="f",
                loop=False,
                humanize_ms=10.0,
            )


def _play_guqin_pure(note, dur: float = 2.0, amp: float = 0.24, pan: float = PAN_EAST_OUTER, **kwargs) -> None:
    eff_dur = float(dur)
    m_val = to_midi(note) if isinstance(note, (int, float, str)) else 62.0
    if m_val >= 80.0:
        eff_dur = min(eff_dur, 1.80)
    kwargs.pop("gritty", None)
    kwargs.pop("cutoff", None)
    f_pan = _focus_solo_pan(pan)
    kw = dict(kwargs)
    kw["cutoff"] = 19000.0
    kw.setdefault("attack", 0.003)
    kw.setdefault("sustain", max(0.0, eff_dur * 0.56))
    kw.setdefault("release", max(0.45, eff_dur * 0.62))
    kw.setdefault("velocity", "f")
    kw.setdefault("loop", False)
    with _dry_send_override(0.035 if m_val < 56.0 else 0.08):
        _sample_instrument_human("guqin", note, dur=eff_dur, amp=amp * 1.10, pan=f_pan, **kw)
        # Upper-octave silk nail harmonic (G#5_f: mono corr=+1.00, 4-10 kHz = -8.0 dB)
        if m_val <= 69.0 and eff_dur >= 0.45 and "target_note" not in kwargs and "slide" not in kwargs:
            _sample_instrument_human(
                "guqin",
                min(80.0, m_val + 12.0),
                dur=min(eff_dur * 0.72, 1.10),
                amp=amp * 0.32,
                pan=f_pan * 0.75,
                attack=0.003,
                sustain=max(0.0, eff_dur * 0.35),
                release=0.32,
                cutoff=19500.0,
                velocity="f",
                loop=False,
                humanize_ms=10.0,
            )


def _play_ney_pure(note, dur: float = 1.5, amp: float = 0.20, pan: float = PAN_ME_OUTER, **kwargs) -> None:
    kwargs.pop("gritty", None)
    kwargs.pop("cutoff", None)
    f_pan = _focus_solo_pan(pan)
    m_val = to_midi(note) if isinstance(note, (int, float, str)) else 62.0
    kw = dict(kwargs)
    kw["cutoff"] = 19000.0
    kw.setdefault("attack", min(0.075, dur * 0.14))
    kw.setdefault("sustain", max(0.0, dur * 0.68))
    kw.setdefault("release", max(0.22, dur * 0.30))
    with _dry_send_override(0.07):
        _sample_instrument_human("ney", note, dur=dur, amp=amp * 0.98, pan=f_pan, **kw)
        # Natural overblown 2nd/4th reed harmonic sheen in 4-16 kHz (zero synthetic formant vowel mud)
        if m_val <= 78.0 and dur >= 0.45 and "target_note" not in kwargs and "slide" not in kwargs:
            _sample_instrument_human(
                "ney",
                min(93.0, m_val + 12.0),
                dur=dur * 0.80,
                amp=amp * 0.34,
                pan=f_pan * 0.65,
                attack=min(0.055, dur * 0.12),
                sustain=max(0.0, dur * 0.50),
                release=0.20,
                cutoff=19500.0,
                humanize_ms=10.0,
            )


def _play_shakuhachi_pure(note, dur: float = 2.0, amp: float = 0.20, pan: float = PAN_EAST_OUTER, **kwargs) -> None:
    kwargs.pop("gritty", None)
    kwargs.pop("cutoff", None)
    f_pan = _focus_solo_pan(pan)
    m_val = to_midi(note) if isinstance(note, (int, float, str)) else 62.0
    kw = dict(kwargs)
    kw["cutoff"] = 19000.0
    kw.setdefault("attack", min(0.085, dur * 0.15))
    kw.setdefault("sustain", max(0.0, dur * 0.65))
    kw.setdefault("release", max(0.25, dur * 0.32))
    with _dry_send_override(0.07):
        _sample_instrument_human("shakuhachi", note, dur=dur, amp=amp * 1.00, pan=f_pan, **kw)
        if m_val <= 78.0 and dur >= 0.45 and "target_note" not in kwargs and "slide" not in kwargs:
            _sample_instrument_human(
                "shakuhachi",
                min(91.0, m_val + 12.0),
                dur=dur * 0.80,
                amp=amp * 0.34,
                pan=f_pan * 0.65,
                attack=min(0.065, dur * 0.12),
                sustain=max(0.0, dur * 0.50),
                release=0.20,
                cutoff=19500.0,
                humanize_ms=10.0,
            )


def _play_kamancheh_04_core(
    note,
    dur: float = 1.5,
    amp: float = 0.20,
    pan: float = -0.28,
    oct_max_midi: float = 79.0,
    oct_amp_ratio: float = 0.54,
    oct_pan_ratio: float = 0.65,
    orig_amp: float | None = None,
    **kwargs,
) -> None:
    play_kamancheh_rebodied(
        note,
        dur=dur,
        amp=amp,
        pan=pan,
        trim=0.871,
        dry_send=0.07,
        oct_max_midi=oct_max_midi,
        oct_amp_ratio=oct_amp_ratio,
        oct_pan_ratio=oct_pan_ratio,
        orig_amp=orig_amp,
        oct_scale_when_dry=False,
        **kwargs,
    )


def _play_kamancheh_pure(note, dur: float = 1.5, amp: float = 0.20, pan: float = PAN_ME_OUTER, **kwargs) -> None:
    _play_kamancheh_04_core(
        note,
        dur=dur,
        amp=amp,
        pan=_focus_solo_pan(pan),
        oct_max_midi=79.0,
        oct_amp_ratio=0.54,
        oct_pan_ratio=0.65,
        orig_amp=float(amp),
        **kwargs,
    )


def _play_breath_pure(kind: str = "in", dur: float = 2.5, amp: float = 0.18, pan: float = 0.0, **kwargs) -> None:
    f_pan = _focus_solo_pan(pan) * 0.65
    is_out = str(kind).strip().lower() in ("out", "exhale")
    note = "D4" if is_out else "G4"
    with _dry_send_override(0.03):
        _sample_instrument_human(
            "breath",
            note,
            dur=dur,
            amp=amp * 0.92,
            pan=f_pan,
            attack=min(0.18, dur * 0.18),
            sustain=max(0.0, dur * 0.42),
            release=max(0.25, dur * 0.30),
            cutoff=19000.0,
            loop=False,
        )


def _play_cello_anchor(note, dur: float = 2.0, amp: float = 0.20, pan: float = -0.02, **kwargs) -> None:
    kwargs.pop("gritty", None)
    kwargs.pop("cutoff", None)
    kwargs.pop("vibrato", None)
    m_val = to_midi(note) if isinstance(note, (int, float, str)) else 38.0
    c_pan = -0.02 if m_val < 52.0 else pan * 0.5
    send_lvl = 0.01 if m_val < 52.0 else 0.06
    kw = dict(kwargs)
    kw["cutoff"] = 16500.0
    kw["velocity"] = "f"
    kw.setdefault("attack", min(0.10, dur * 0.16))
    kw.setdefault("sustain", max(0.0, dur * 0.68))
    kw.setdefault("release", max(0.24, min(0.45, dur * 0.30)))
    with _dry_send_override(send_lvl):
        _sample_instrument_human("cello", note, dur=dur, amp=amp * 1.05, pan=c_pan, **kw)


def _play_trombone_anchor(note, dur: float = 2.5, amp: float = 0.20, pan: float = 0.02, **kwargs) -> None:
    kwargs.pop("cutoff", None)
    m_val = to_midi(note) if isinstance(note, (int, float, str)) else 38.0
    t_pan = 0.02 if m_val < 52.0 else pan * 0.5
    send_lvl = 0.015 if m_val < 52.0 else 0.06
    kw = dict(kwargs)
    kw["cutoff"] = 15000.0
    kw["velocity"] = "f"
    kw.setdefault("attack", min(0.10, dur * 0.16))
    kw.setdefault("sustain", max(0.0, dur * 0.68))
    kw.setdefault("release", max(0.24, min(0.45, dur * 0.30)))
    with _dry_send_override(send_lvl):
        _sample_instrument_human("bass_trombone", note, dur=dur, amp=amp * 0.96, pan=t_pan, **kw)


def _play_taiko_anchor(amp: float = 0.24, dur: float = 1.0, pan: float = 0.0, **kwargs) -> None:
    # Keep sample_instrument(".../taiko", "C2") active on bus so sidechain_bed_bus(trigger="taiko") fires identically!
    with _dry_send_override(0.01):
        _sample_instrument_human(
            "taiko",
            "C2",
            dur=dur,
            amp=amp * 0.62,
            pan=0.0,
            velocity="f",
            attack=0.002,
            sustain=min(0.14, dur * 0.22),
            release=min(0.22, dur * 0.28),
            cutoff=14000.0,
            loop=False,
        )
        # Mono-correlated (<200 Hz corr = +0.99) 73.4 Hz D2 chest punch replacing wide C3_f room mud
        _sample_instrument_human(
            "cello_pizz",
            M_D2,
            dur=min(0.65, dur * 0.65),
            amp=amp * 0.88,
            pan=0.0,
            velocity="f",
            attack=0.001,
            sustain=0.0,
            release=0.22,
            cutoff=12000.0,
            loop=False,
        )
        rim_wav = os.path.join(SAMPLES_DIR, "taiko", "taiko_rim.wav")
        if os.path.isfile(rim_wav):
            sample(
                rim_wav,
                amp=min(0.15, amp * 0.24),
                pan=0.0,
                normalize=True,
                cutoff=18500.0,
                attack=0.001,
                sustain=0.035,
                release=0.08,
            )


def _play_sheng_spire(notes, dur: float = 3.0, amp: float = 0.12, pan: float = 0.10, **kwargs) -> None:
    kwargs.pop("cutoff", None)
    note_list = list(notes) if isinstance(notes, (list, tuple)) else [notes]
    top_m = max(to_midi(n) for n in note_list)
    if top_m <= 86.0:
        note_list = note_list + [min(93.0, top_m + 12.0)]
    f_pan = 0.10 if float(pan) >= 0 else -0.10
    eff_amp = float(amp) * 1.95 / (len(note_list) ** 0.55)
    with _dry_send_override(0.06):
        _sample_instrument_human(
            "sheng",
            note_list,
            dur=dur,
            amp=eff_amp,
            pan=f_pan,
            attack=min(0.20, dur * 0.18),
            sustain=max(0.0, dur * 0.58),
            release=max(0.28, min(0.42, dur * 0.28)),
            cutoff=19500.0,
            velocity="f",
        )


def _play_harmonic_spire(f0_hz: float, node_n: int = 11, dur: float = 3.0, amp: float = 0.12, pan: float = 0.16, **kwargs) -> None:
    kwargs.pop("cutoff", None)
    f_pan = 0.16 if float(pan) >= 0 else -0.16
    play_natural_harmonic(f0_hz, node_n=node_n, dur=min(dur, 3.3), amp=amp * 1.18, pan=f_pan, cutoff=19500.0, **kwargs)


def _play_bowl_pure(note_or_hz, dur: float = 3.4, amp: float = 0.13, pan: float = 0.0, **kwargs) -> None:
    m_val = to_midi(note_or_hz) if isinstance(note_or_hz, (int, float, str)) else 74.0
    eff_d = min(dur, 3.0)
    if m_val < 60.0:
        # Low seismic D3 bowl: mono-centered C3_f (<200 Hz corr = +0.97) with dry send
        with _dry_send_override(0.015):
            _sample_instrument_human(
                "singing_bowls",
                m_val,
                dur=eff_d,
                amp=amp * 0.95,
                pan=0.0,
                velocity="f",
                attack=0.03,
                sustain=max(0.0, eff_d * 0.42),
                release=min(0.45, eff_d * 0.35),
                cutoff=16000.0,
                loop=False,
            )
    else:
        # High shimmer bowl: lift anti-phase D6_p (corr -0.67) up to E7_f / D7 (corr +0.48, -1.2 dB in 4-10 kHz)
        hi_m = m_val + 12.0 if m_val <= 88.0 else m_val
        f_pan = 0.14 if float(pan) >= 0 else -0.14
        with _dry_send_override(0.07):
            _sample_instrument_human(
                "singing_bowls",
                hi_m,
                dur=eff_d,
                amp=amp * 1.15,
                pan=f_pan,
                velocity="f",
                attack=0.025,
                sustain=max(0.0, eff_d * 0.45),
                release=min(0.45, eff_d * 0.35),
                cutoff=19500.0,
                loop=False,
            )


# ---------------------------------------------------------------------------
# Reusable 7/8 (2+2+3 = 3.5-beat bar / 7.0-beat 2-bar cycle) Groove Helpers
# ---------------------------------------------------------------------------
def _play_daf_7_8_cycle(amp: float = 0.14, dense: bool = False, pan: float = -0.32) -> None:
    """Plays a 2-bar 7/8 (7.0 beats total: 3.5 + 3.5) Daf frame-drum groove."""
    # Bar 1 (3.5 beats: 1.0 + 1.0 + 1.5)
    play_daf(amp=amp * 1.05, low=True, dur=0.75, pan=pan)
    sleep(1.0)
    play_daf(amp=amp * 0.78, low=False, dur=0.50, pan=pan + 0.08)
    sleep(1.0)
    play_daf(amp=amp * 0.92, low=True, dur=0.65, pan=pan)
    if dense:
        sleep(0.75)
        play_daf(amp=amp * 0.68, low=False, dur=0.45, pan=pan + 0.10)
        sleep(0.75)
    else:
        sleep(1.5)

    # Bar 2 (3.5 beats: 1.0 + 1.0 + 0.75 + 0.75)
    play_daf(amp=amp * 0.98, low=True, dur=0.75, pan=pan)
    sleep(1.0)
    play_daf(amp=amp * 0.74, low=False, dur=0.50, pan=pan + 0.08)
    sleep(1.0)
    play_daf(amp=amp * 0.85, low=False, dur=0.45, pan=pan - 0.05)
    sleep(0.75)
    play_daf(amp=amp * 0.80, low=True, dur=0.50, pan=pan)
    sleep(0.75)


# ---------------------------------------------------------------------------
# Theme & response VARIATIONS
# Every variant lasts exactly 7.0 beats and keeps the 2+2+3 | 2+2+3 grouping, so
# they drop into any slot of the original form. Steps are
# (pitch_or_None, dur_beats, weight, slide_target_or_None); None pitch = rest.
# Pitches are symbolic degrees resolved per call so Rast/Hijaz inflection still works.
# ---------------------------------------------------------------------------
_FR = {  # Fracture riff degrees (D3 octave), taken from the palette spec
    "D": THEME_FRACTURE_7_8_SPEC[0][0],
    "Eb": THEME_FRACTURE_7_8_SPEC[1][0],
    "F#": THEME_FRACTURE_7_8_SPEC[2][0],
    "G": THEME_FRACTURE_7_8_SPEC[3][0],
    "A": THEME_FRACTURE_7_8_SPEC[4][0],
    "Bb": THEME_FRACTURE_7_8_SPEC[5][0],
    "C": THEME_FRACTURE_7_8_SPEC[7][0],
    "D'": THEME_FRACTURE_7_8_SPEC[0][0] + 12.0,
}

FRACTURE_VARIANTS = {
    # Fragment: bar 1 intact, bar 2 collapses into a held sliding cadence.
    "head_hold": [
        ("D", 0.5, 1.18, None), ("Eb", 0.5, 0.92, None),
        ("F#", 0.5, 1.12, None), ("G", 0.5, 0.96, None),
        ("A", 0.5, 1.22, None), ("Bb", 0.5, 1.04, None), ("A", 0.5, 0.94, None),
        ("C", 1.0, 1.20, "Bb"), ("A", 1.0, 1.02, None), ("D", 1.5, 1.10, "Eb"),
    ],
    # Extension: bar 2 overshoots to the upper octave and tumbles down the whole mode.
    "climb": [
        ("D", 0.5, 1.18, None), ("Eb", 0.5, 0.92, None),
        ("F#", 0.5, 1.12, None), ("G", 0.5, 0.96, None),
        ("A", 0.5, 1.22, None), ("Bb", 0.5, 1.04, None), ("C", 0.5, 1.06, None),
        ("D'", 0.5, 1.28, None), ("C", 0.5, 0.98, None),
        ("Bb", 0.5, 1.10, None), ("A", 0.5, 0.95, None),
        ("G", 0.5, 1.12, None), ("F#", 0.25, 0.96, None), ("Eb", 0.25, 0.94, None), ("D", 0.5, 1.20, None),
    ],
    # Skeleton: only the group-leading notes, sustained (breathing, sparse).
    "skeleton": [
        ("D", 1.0, 1.15, None), ("F#", 1.0, 1.05, None), ("A", 1.5, 1.18, "Bb"),
        ("C", 1.0, 1.20, None), ("A", 1.0, 1.02, None), ("D", 1.5, 1.12, None),
    ],
    # Ornate: mordents and turns on each group head (heterophonic with the original).
    "ornate": [
        ("D", 0.25, 1.18, None), ("Eb", 0.25, 0.86, None), ("D", 0.5, 1.00, None),
        ("F#", 0.5, 1.12, None), ("G", 0.5, 0.96, None),
        ("A", 0.5, 1.22, None), ("Bb", 0.25, 0.94, None), ("C", 0.25, 0.98, None), ("Bb", 0.5, 1.04, "A"),
        ("C", 0.5, 1.24, None), ("D'", 0.25, 1.02, None), ("C", 0.25, 0.92, None),
        ("A", 0.5, 1.14, None), ("G", 0.5, 0.95, None),
        ("F#", 0.25, 1.16, None), ("G", 0.25, 0.92, None), ("F#", 0.25, 0.96, None), ("Eb", 0.25, 1.00, None),
        ("D", 0.5, 1.20, None),
    ],
    # Displaced: an eighth-rest pickup shifts the line against the drums.
    "displaced": [
        (None, 0.5, 0.0, None), ("D", 0.5, 1.20, None),
        ("Eb", 0.5, 0.96, None), ("F#", 0.5, 1.14, None),
        ("G", 0.5, 1.00, None), ("A", 1.0, 1.22, "Bb"),
        ("C", 0.5, 1.24, None), ("Bb", 0.5, 0.96, None),
        ("A", 0.5, 1.14, None), ("G", 0.5, 0.95, None),
        ("F#", 0.5, 1.18, None), ("Eb", 0.25, 1.02, None), ("D", 0.75, 1.20, None),
    ],
    # Mirror: descends first, rises second, ends open on the dominant.
    "mirror": [
        ("A", 0.5, 1.20, None), ("G", 0.5, 0.94, None),
        ("F#", 0.5, 1.12, None), ("Eb", 0.5, 0.96, None),
        ("D", 0.5, 1.22, None), ("Eb", 0.25, 0.90, None), ("F#", 0.25, 0.96, None), ("G", 0.5, 1.00, None),
        ("A", 0.5, 1.22, None), ("Bb", 0.5, 1.00, None),
        ("C", 0.5, 1.16, None), ("Bb", 0.5, 0.96, None),
        ("A", 1.5, 1.14, None),
    ],
}


def _fracture(
    instrument_fn,
    variant: str = "orig",
    transpose: float = 0.0,
    amp: float = 0.22,
    pan: float = 0.0,
    **kwargs,
) -> None:
    """7.0-beat statement of THEME_FRACTURE_7_8 or one of its FRACTURE_VARIANTS."""
    if variant == "orig":
        play_fracture_7_8(instrument_fn, transpose=transpose, amp=amp, pan=pan, **kwargs)
        return
    for deg, dur, weight, slide_to in FRACTURE_VARIANTS[variant]:
        if deg is not None:
            kw = dict(kwargs)
            if slide_to is not None:
                kw["target_note"] = _FR[slide_to] + transpose
                kw["slide_dur"] = dur * 0.6
            instrument_fn(_FR[deg] + transpose, dur=dur, amp=amp * weight, pan=pan, **kw)
        sleep(dur)


# Hijaz-Rast answer degrees (D4 octave); "F#"/"Bb" switch with use_rast_inflection.
ANSWER_VARIANTS = {
    "orig": [
        ("A", 1.0, 0.95, None), ("Bb", 1.0, 0.86, None), ("A", 1.5, 1.02, None),
        ("G", 1.0, 0.90, None), ("F#", 1.0, 0.88, None), ("Eb", 0.75, 0.80, None), ("D", 0.75, 0.96, None),
    ],
    # Heterophonic ornamentation of the original line (safe to stack on "orig").
    "melisma": [
        ("A", 0.5, 0.95, None), ("Bb", 0.25, 0.82, None), ("A", 0.25, 0.84, None),
        ("Bb", 0.5, 0.88, None), ("C", 0.5, 0.92, None),
        ("A", 1.5, 1.04, None),
        ("G", 0.5, 0.92, None), ("A", 0.25, 0.80, None), ("G", 0.25, 0.82, None),
        ("F#", 0.5, 0.90, None), ("G", 0.25, 0.78, None), ("F#", 0.25, 0.80, None),
        ("Eb", 0.5, 0.84, None), ("D", 1.0, 0.98, None),
    ],
    # Half cadence: climbs to the 7th and stays open on A.
    "open": [
        ("A", 1.0, 0.95, None), ("Bb", 1.0, 0.88, None), ("C", 1.5, 1.06, "Bb"),
        ("A", 1.0, 0.92, None), ("G", 1.0, 0.86, None), ("A", 1.5, 1.00, None),
    ],
    # Lament: starts from the high octave and falls with glissandi.
    "lament": [
        ("D'", 1.5, 1.06, "C"), ("Bb", 1.0, 0.92, None), ("A", 1.0, 0.96, None),
        ("G", 0.5, 0.88, None), ("F#", 0.5, 0.86, None), ("Eb", 1.0, 0.84, "D"), ("D", 1.5, 0.94, None),
    ],
    # Sigh: few, long notes; the 6th leans down into the 5th.
    "sigh": [
        ("Bb", 2.0, 0.94, "A"), ("A", 1.5, 0.98, None),
        ("F#", 1.0, 0.88, "G"), ("Eb", 1.0, 0.82, None), ("D", 1.5, 0.92, None),
    ],
    # The 11th harmonic (G half-sharp) intrudes in place of the 6th and 4th.
    "eleventh": [
        ("A", 1.0, 0.95, None), ("11", 1.0, 0.92, None), ("A", 1.5, 1.02, None),
        ("11", 1.0, 0.92, "G"), ("F#", 1.0, 0.88, None), ("Eb", 0.75, 0.80, None), ("D", 0.75, 0.96, None),
    ],
}


def _play_hijaz_answer_7_8(
    instrument_fn,
    octave_shift: float = 0.0,
    amp: float = 0.16,
    pan: float = PAN_ME_OUTER,
    use_rast_inflection: bool = False,
    variant: str = "orig",
) -> None:
    """Plays a 7.0-beat (two 7/8 bars) Maqam Hijaz-Rast answer phrase on D4 (or a variant)."""
    deg = {
        "D": M_D4,
        "Eb": M_EB4_HIJAZ,
        "F#": M_FS4_RAST if use_rast_inflection else M_FS4_JI,
        "G": M_G4_JI,
        "11": M_ELEVENTH_D4,
        "A": M_A4_JI,
        "Bb": M_BB4_RAST if use_rast_inflection else M_BB4_HIJAZ,
        "C": M_C5_JI,
        "D'": M_D5,
    }
    for d, dur, vel, slide_to in ANSWER_VARIANTS[variant]:
        kw = {}
        if slide_to is not None:
            kw["target_note"] = deg[slide_to] + octave_shift
            kw["slide_dur"] = dur * 0.55
        instrument_fn(deg[d] + octave_shift, dur=dur * 0.92, amp=amp * vel, pan=pan, **kw)
        sleep(dur)


# ---------------------------------------------------------------------------
# Section 1: sub_tectonic_pulse_and_hijaz_call (0:00–1:15 = 75.0s, 145 beats @ 116 BPM)
# ---------------------------------------------------------------------------
def compose_section_1() -> None:
    """Section 1 (145.0 beats @ 116 BPM = 75.000s):
    - Cycles 0–3 (0–28b): Intimate subterranean awakening (D1 36.7 Hz sub throb,
      close-mic breath chiff, sparse Oud/Guqin 7/8 Hijaz fracture riff, pp -> mp).
    - Cycles 4–9 (28–70b): Full 7/8 (2+2+3) groove locks in on Daf, Oud, Guqin,
      with Ney & Shakuhachi ornamental Hijaz-Rast calls and a brief 3-note
      play_eleventh_omen_cell flash in Cycle 8 (Beat 56).
    - Cycles 10–17 (70–126b): Tectonic 7/8 climax with Taiko + sub-weight, Kamancheh
      virtuosic Hijaz-Rast lines, and low Cello/Viola drones (mf -> f).
    - Cycles 18–19 + Bridge (126–145b): Sudden fault-line hush (pp) and tectonic
      sub-impact launching Section 2.
    """
    with section("sub_tectonic_pulse_and_hijaz_call", beats=145.0):
        use_bpm(116)

        @in_thread
        def s1_sub_and_taiko() -> None:
            # Cycles 0–3 (28 beats): Sparse, visceral 36.7 Hz D1 sub heartbeat (pp -> mp)
            for cyc in range(4):
                sub_amp = 0.08 + 0.018 * cyc
                play_sub_weight("D1", dur=3.0, amp=sub_amp)
                sleep(3.5)
                play_sub_weight("D1", dur=2.6, amp=sub_amp * 0.78)
                sleep(3.5)

            # Cycles 4–9 (42 beats): 7/8 sub-bass pulse + soft Taiko reinforcement
            for cyc in range(6):
                sub_amp = 0.15 + 0.012 * cyc
                play_sub_weight("D1", dur=2.2, amp=sub_amp)
                if cyc >= 2:
                    play_taiko(amp=0.10 + 0.015 * cyc, dur=1.2, pan=-0.08)
                sleep(2.0)
                play_sub_weight("A1", dur=1.3, amp=sub_amp * 0.72)
                sleep(1.5)
                play_sub_weight("D1", dur=1.8, amp=sub_amp * 0.90)
                sleep(3.5)

            # Cycles 10–17 (56 beats): Full tectonic 7/8 Taiko + D1 sub-weight drive
            for cyc in range(8):
                sub_amp = 0.22 + (0.04 if cyc >= 4 else 0.0)
                tk_amp = 0.20 + (0.05 if cyc >= 4 else 0.0)
                # Bar 1 (2+2+3 = 3.5b)
                play_sub_weight("D1", dur=1.8, amp=sub_amp)
                _play_taiko_anchor(amp=tk_amp, dur=1.1, pan=-0.06)
                sleep(2.0)
                _play_taiko_anchor(amp=tk_amp * 0.78, dur=0.9, pan=0.08)
                sleep(1.5)
                # Bar 2 (2+2+3 = 3.5b)
                play_sub_weight("D1", dur=1.8, amp=sub_amp * 0.94)
                _play_taiko_anchor(amp=tk_amp * 0.88, dur=1.0, pan=-0.06)
                sleep(2.0)
                play_sub_weight("A1", dur=1.2, amp=sub_amp * 0.80)
                _play_taiko_anchor(amp=tk_amp * 0.84, dur=0.9, pan=0.06)
                sleep(1.5)

            # Cycles 18–19 (14 beats): Tectonic fault-line intensification (f -> ff)
            for cyc in range(2):
                sub_amp = 0.26 + 0.03 * cyc
                tk_amp = 0.25 + 0.03 * cyc
                # Bar 1 (3.5b): Driving 2+2+3 Taiko + sub-weight surge
                play_sub_weight("D1", dur=1.6, amp=sub_amp)
                _play_taiko_anchor(amp=tk_amp, dur=1.0, pan=-0.06)
                sleep(1.0)
                _play_taiko_anchor(amp=tk_amp * 0.85, dur=0.8, pan=0.06)
                sleep(1.0)
                play_sub_weight("A1", dur=1.3, amp=sub_amp * 0.88)
                _play_taiko_anchor(amp=tk_amp * 0.92, dur=0.9, pan=0.0)
                sleep(1.5)
                # Bar 2 (3.5b): Accelerating seismic pressure
                play_sub_weight("D1", dur=1.6, amp=sub_amp)
                _play_taiko_anchor(amp=tk_amp * 0.95, dur=1.0, pan=-0.08)
                sleep(1.0)
                _play_taiko_anchor(amp=tk_amp * 0.88, dur=0.8, pan=0.08)
                sleep(1.0)
                play_sub_weight("D1", dur=1.3, amp=sub_amp * 0.95)
                _play_taiko_anchor(amp=tk_amp, dur=0.95, pan=0.0)
                sleep(1.5)

            # Bridge (5.0 beats: 140.0–145.0): Relentless seismic barrage crashing into Section 2
            play_sub_weight("D1", dur=1.4, amp=0.30)
            _play_taiko_anchor(amp=0.29, dur=1.1, pan=-0.08)
            _play_bowl_pure(M_D3, dur=3.5, amp=0.14, pan=0.0)
            sleep(1.5)
            play_sub_weight("A1", dur=1.3, amp=0.28)
            _play_taiko_anchor(amp=0.28, dur=1.0, pan=0.08)
            sleep(1.5)
            play_sub_weight("D1", dur=0.95, amp=0.31)
            _play_taiko_anchor(amp=0.30, dur=0.85, pan=-0.05)
            sleep(1.0)
            play_sub_weight("D1", dur=0.8, amp=0.33)
            _play_taiko_anchor(amp=0.32, dur=0.75, pan=0.0)
            sleep(0.5)

        @in_thread
        def s1_daf_and_breath() -> None:
            # Cycles 0–3 (28 beats): Close-mic breath chiff + ghosted Daf finger-taps
            for cyc in range(4):
                play_breath_sample(
                    "in" if cyc % 2 == 0 else "out",
                    dur=1.6,
                    amp=0.045 + 0.008 * cyc,
                    pan=PAN_ME_OUTER if cyc % 2 == 0 else PAN_EAST_OUTER,
                )
                _play_daf_7_8_cycle(amp=0.06 + 0.018 * cyc, dense=False, pan=-0.28)

            # Cycles 4–9 (42 beats): Syncopated 7/8 Daf groove locks in
            for cyc in range(6):
                if cyc % 2 == 0:
                    _play_breath_pure("in", dur=1.2, amp=0.05, pan=PAN_ME_OUTER)
                _play_daf_7_8_cycle(amp=0.14 + 0.012 * cyc, dense=(cyc >= 2), pan=-0.30)

            # Cycles 10–17 (56 beats): Driving dense 7/8 Daf articulation
            for cyc in range(8):
                _play_daf_7_8_cycle(amp=0.21 + (0.03 if cyc >= 4 else 0.0), dense=True, pan=-0.32)

            # Cycles 18–19 (14 beats): Intensifying 7/8 Daf drive (f -> ff)
            _play_breath_pure("in", dur=1.4, amp=0.06, pan=PAN_EAST_OUTER)
            _play_daf_7_8_cycle(amp=0.24, dense=True, pan=-0.30)
            _play_daf_7_8_cycle(amp=0.26, dense=True, pan=-0.28)

            # Bridge (5.0 beats: 140.0–145.0): Blazing 9-stroke Daf roll launching Section 2
            for step in range(9):
                play_daf(
                    amp=0.18 + 0.014 * step,
                    low=(step in (0, 3, 6, 8)),
                    dur=0.40,
                    pan=-0.26,
                )
                sleep(0.5)

        @in_thread
        def s1_oud_guqin_and_low_strings() -> None:
            # Cycles 0–3 (28 beats): Intimate Oud & Guqin stating THEME_FRACTURE_7_8 (pp -> mp)
            # The theme "emerges": skeleton -> fragment -> first full statement -> ornamented.
            intro_vars = ["skeleton", "head_hold", "orig", "ornate"]
            for cyc in range(4):
                riff_amp = 0.07 + 0.022 * cyc
                if cyc % 2 == 0:
                    _fracture(play_oud, intro_vars[cyc], amp=riff_amp, pan=PAN_ME_OUTER)
                else:
                    _fracture(play_guqin, intro_vars[cyc], amp=riff_amp * 0.95, pan=PAN_EAST_OUTER)

            # Cycles 4–9 (42 beats): Alternating Oud & Guqin 7/8 fracture + Hijaz-Rast answers
            # (Guqin answers in cycles 5/7 pair with the Shakuhachi answers in the winds thread.)
            groove_vars = ["orig", "orig", "displaced", "sigh", "climb", "open"]
            for cyc in range(6):
                riff_amp = 0.15 + 0.012 * cyc
                play_pizzicato(M_D2, body_name="cello", dur=1.2, amp=0.11 + 0.01 * cyc, pan=-0.12)
                if cyc % 2 == 0:
                    _fracture(_play_oud_pure, groove_vars[cyc], amp=riff_amp, pan=PAN_ME_OUTER)
                else:
                    _play_hijaz_answer_7_8(
                        _play_guqin_pure,
                        octave_shift=-12.0,
                        amp=riff_amp,
                        pan=PAN_EAST_OUTER,
                        use_rast_inflection=(cyc == 3),
                        variant=groove_vars[cyc],
                    )

            # Cycles 10–17 (56 beats): Un-mudded 7/8 ostinato + East Asian Sheng upper fifth spire
            # Even cycles: trim Viola mid-drone & full Oud riff collision under Kamancheh lead;
            # at Cycle 12 (cyc == 2, 0:43.4–0:47.1), preserve the 16th-note 'ornate' Oud variation!
            climax_vars = ["orig", "skeleton", "ornate", "head_hold", "climb", "displaced", "orig", "skeleton"]
            for cyc in range(8):
                riff_amp = 0.20 + (0.03 if cyc >= 4 else 0.0)
                drone_root = M_G2 if cyc in (5, 6) else M_D2
                drone_top = M_D3 if cyc in (5, 6) else M_A3_JI
                _play_cello_anchor(drone_root, dur=3.2, amp=0.13, pan=-0.15)
                if cyc % 2 == 0:
                    _play_sheng_spire([M_D5, M_A4_JI + 12.0], dur=3.2, amp=0.075, pan=PAN_EAST_INNER, cutoff=6800)
                    if cyc in (0, 4):
                        _play_harmonic_spire(D2_HZ, node_n=9, dur=3.0, amp=0.09, pan=PAN_EAST_OUTER)
                    if cyc == 2:
                        # 0:43.4–0:47.1 (Cycle 12): Keep the signature 16th-note 'ornate' Oud variation intact!
                        _fracture(_play_oud_pure, "ornate", amp=riff_amp * 1.04, pan=PAN_ME_OUTER)
                    else:
                        _fracture(_play_oud_pure, "skeleton", transpose=12.0, amp=riff_amp * 0.86, pan=PAN_ME_OUTER)
                else:
                    play_viola(drone_top, dur=2.8, amp=0.075, pan=0.15)
                    _fracture(_play_guqin_pure, climax_vars[cyc], transpose=12.0, amp=riff_amp * 0.92, pan=PAN_EAST_OUTER)

            # Cycles 18–19 (14 beats): Un-mudded 7/8 fracture surge + 11th harmonic & Sheng spire
            # Cycle 18: Trim gritty Cello/Viola bow mud so 'mirror' Oud & 'open' Shakuhachi shine over the drums
            play_pizzicato(M_D2, body_name="cello", dur=1.4, amp=0.14, pan=-0.15, snap=True)
            _play_harmonic_spire(D2_HZ, node_n=11, dur=3.5, amp=0.11, pan=PAN_EAST_INNER)
            _fracture(_play_oud_pure, "mirror", amp=0.23, pan=PAN_ME_OUTER)

            # Cycle 19: Cello bow re-enters without Viola low-mid mud + high Sheng [A5, D6] spire
            _play_cello_anchor(M_D2, dur=3.3, amp=0.18, pan=-0.15, gritty=True)
            _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=3.2, amp=0.095, pan=PAN_EAST_INNER, cutoff=7600)
            _fracture(_play_guqin_pure, "orig", transpose=12.0, amp=0.21, pan=PAN_EAST_OUTER)

            # Bridge (5.0 beats: 140.0–145.0): Ascending Hijaz-Rast thrust crowned with D7 Bronze Bowl & Sheng
            _play_cello_anchor(M_D2, dur=1.4, amp=0.21, pan=-0.14, gritty=True)
            _play_oud_pure(M_D3, dur=1.2, amp=0.19, pan=PAN_ME_OUTER)
            _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=3.2, amp=0.105, pan=PAN_EAST_INNER, cutoff=7600)
            _play_bowl_pure(M_D5 + 12.0, dur=3.5, amp=0.13, pan=0.16)
            sleep(1.5)
            _play_cello_anchor(M_A2, dur=1.4, amp=0.22, pan=-0.14, gritty=True)
            _play_oud_pure(M_FS3_RAST, dur=1.2, amp=0.19, pan=PAN_ME_OUTER)
            sleep(1.5)
            _play_cello_anchor(M_D2, dur=0.95, amp=0.23, pan=-0.14, gritty=True)
            _play_harmonic_spire(D2_HZ, node_n=12, dur=1.8, amp=0.11, pan=PAN_EAST_OUTER)
            sleep(1.0)
            _play_cello_anchor(M_D2, dur=0.75, amp=0.25, pan=-0.14, gritty=True)
            _play_oud_pure(M_A4_JI + 12.0, dur=0.75, amp=0.21, pan=PAN_ME_OUTER)
            sleep(0.5)

        @in_thread
        def s1_winds_and_kamancheh() -> None:
            # Silent during intimate opening Cycles 0–3 (28 beats)
            sleep(28.0)

            # Cycles 4–7 (28 beats): Ney & Shakuhachi Maqam Hijaz-Rast calls across stereo field
            # cyc 1 = melisma over the Guqin's plain line (heterophony); cyc 3 doubles the Guqin sigh.
            call_vars = ["orig", "melisma", "open", "sigh"]
            for cyc in range(4):
                w_amp = 0.13 + 0.015 * cyc
                if cyc % 2 == 0:
                    _play_hijaz_answer_7_8(
                        _play_ney_pure,
                        octave_shift=0.0,
                        amp=w_amp,
                        pan=PAN_ME_OUTER,
                        use_rast_inflection=(cyc == 2),
                        variant=call_vars[cyc],
                    )
                else:
                    _play_hijaz_answer_7_8(
                        _play_shakuhachi_pure,
                        octave_shift=0.0,
                        amp=w_amp,
                        pan=PAN_EAST_OUTER,
                        use_rast_inflection=True,
                        variant=call_vars[cyc],
                    )

            # Cycle 8 (7 beats, Beat 56–63): Brief 3-note play_eleventh_omen_cell flash (G+4 -> A4 -> D4)
            play_eleventh_omen_cell(
                _play_ney_pure,
                transpose=2.0,
                dur_scale=1.0,
                amp=0.16,
                pan=PAN_ME_OUTER,
            )
            sleep(1.0)

            # Cycle 9 (7 beats, Beat 63–70): Kamancheh enters on the 7/8 fracture riff
            play_fracture_7_8(_play_kamancheh_pure, transpose=12.0, amp=0.18, pan=PAN_ME_INNER)

            # Cycles 10–17 (56 beats, Beat 70–126): Kamancheh, Ney, Shakuhachi 7/8 fire
            # Even slots: Kamancheh fracture (unison orig / plain over ornate Oud / unison climb / ornate).
            # Odd slots: answers, each a different shape.
            lead_vars = ["orig", "orig", "orig", "lament", "climb", "eleventh", "ornate", "melisma"]
            for cyc in range(8):
                lead_amp = 0.19 + (0.03 if cyc >= 4 else 0.0)
                if cyc % 2 == 0:
                    if cyc == 2:
                        # 0:43.4–0:47.1 (Cycle 12): Pull bowed string (Kamancheh) back to a light, sparse
                        # 'skeleton' shadow so the 16th-note 'ornate' Oud variation shines in the foreground.
                        _fracture(
                            _play_kamancheh_pure,
                            "skeleton",
                            transpose=12.0,
                            amp=lead_amp * 0.45,
                            pan=PAN_ME_OUTER,
                            gritty=False,
                        )
                    else:
                        _fracture(_play_kamancheh_pure, lead_vars[cyc], transpose=12.0, amp=lead_amp, pan=PAN_ME_OUTER)
                else:
                    _play_hijaz_answer_7_8(
                        _play_kamancheh_pure if cyc % 4 == 1 else _play_shakuhachi_pure,
                        octave_shift=0.0,
                        amp=lead_amp,
                        pan=PAN_ME_OUTER if cyc % 4 == 1 else PAN_EAST_OUTER,
                        use_rast_inflection=(cyc >= 5),
                        variant=lead_vars[cyc],
                    )

            # Cycles 18–19 (14 beats): Blazing Kamancheh & Shakuhachi 7/8 escalation
            _play_hijaz_answer_7_8(
                _play_shakuhachi_pure,
                octave_shift=0.0,
                amp=0.22,
                pan=PAN_EAST_OUTER,
                use_rast_inflection=True,
                variant="open",
            )
            play_fracture_7_8(_play_kamancheh_pure, transpose=12.0, amp=0.24, pan=PAN_ME_OUTER, gritty=True)

            # Bridge (5.0 beats: 140.0–145.0): Searing ascending microtonal cry into Section 2
            _play_kamancheh_pure(M_FS4_RAST, dur=1.4, amp=0.22, pan=PAN_ME_OUTER, gritty=True)
            _play_ney_pure(M_D4, dur=1.4, amp=0.20, pan=PAN_ME_INNER, gritty=True)
            sleep(1.5)
            _play_kamancheh_pure(M_ELEVENTH_D4, dur=1.4, amp=0.23, pan=PAN_ME_OUTER, gritty=True)
            _play_shakuhachi_pure(M_ELEVENTH_D4, dur=1.4, amp=0.22, pan=PAN_EAST_OUTER, gritty=True)
            sleep(1.5)
            _play_kamancheh_pure(M_A4_JI, dur=1.75, amp=0.25, pan=PAN_ME_OUTER, gritty=True)
            _play_shakuhachi_pure(M_A4_JI, dur=1.75, amp=0.24, pan=PAN_EAST_OUTER, gritty=True)
            _play_ney_pure(M_BB4_HIJAZ, dur=1.75, amp=0.22, pan=PAN_ME_INNER, gritty=True)
            sleep(1.5)


# ---------------------------------------------------------------------------
# Section 2: polymetric_friction_7_8_vs_4_4 (1:15–2:35 | 158 beats @ 116->119->122 BPM)
# ---------------------------------------------------------------------------
def compose_section_2() -> None:
    """Section 2 (158.0 beats across 116 -> 119 -> 122 BPM):
    - Sub-phase 2A (56.0b @ 116 BPM): Two 28-beat polymetric supercycles
      (16 bars of 7/8 = 14 bars of 4/4). Modal Kamancheh/Ney/Shakuhachi/Oud/Guqin/Daf
      phrases in 7/8 across PAN_ME_OUTER & PAN_EAST_OUTER interlock with 12-TET Cello,
      Viola, Violin & Fluid Piano 4/4 stabs (PAN_WEST) at 14-beat and 28-beat points.
    - Sub-phase 2B (56.0b @ 119 BPM): French Horn, Bass Trombone, Sheng,
      Taiko & sub-weight join the 7/8 vs 4/4 counterpoint (mf -> ff).
    - Sub-phase 2C (46.0b @ 122 BPM): Subterranean dynamic valley (pp) with breath
      phrasing, microtonal comma inflections, and 3-note 11th omen cell, rising to Section 3.
    """
    with section("polymetric_friction_7_8_vs_4_4", beats=158.0):
        # --- Sub-phase 2A: 56.0 beats @ 116 BPM (2x 28-beat polymetric supercycles) ---
        use_bpm(116)

        @in_thread
        def s2a_eastern_daf_7_8() -> None:
            for cyc in range(8):
                _play_daf_7_8_cycle(amp=0.19 + 0.008 * cyc, dense=True, pan=-0.35)

        @in_thread
        def s2a_eastern_melody_7_8() -> None:
            border_vars = ["orig", "melisma", "displaced", "eleventh", "head_hold", "orig", "climb", "open"]
            for cyc in range(8):
                amp_m = 0.17 + 0.008 * cyc
                if cyc % 2 == 0:
                    _play_breath_pure("in", dur=0.9, amp=0.045, pan=PAN_ME_OUTER)
                    _play_oud_pure(M_D3, dur=1.8, amp=amp_m * 0.9, pan=PAN_ME_OUTER, gritty=True)
                    _fracture(_play_kamancheh_pure, border_vars[cyc], transpose=12.0, amp=amp_m, pan=PAN_ME_OUTER, gritty=True)
                else:
                    _play_guqin_pure(M_FS3_JI, dur=2.2, amp=amp_m * 0.9, pan=PAN_EAST_OUTER, gritty=True)
                    _play_shakuhachi_pure(
                        M_ELEVENTH_D4 if cyc in (3, 7) else M_FS4_RAST,
                        dur=2.8,
                        amp=amp_m * 1.04,
                        pan=PAN_EAST_OUTER,
                        gritty=True,
                    )
                    _play_hijaz_answer_7_8(
                        _play_ney_pure,
                        octave_shift=(0.2346 if cyc == 5 else 0.0),
                        amp=amp_m,
                        pan=PAN_ME_OUTER,
                        use_rast_inflection=True,
                        variant=border_vars[cyc],
                    )

        @in_thread
        def s2a_western_4_4_stabs() -> None:
            # 14 bars of 4/4 (14 * 4.0 = 56.0 beats) colliding with 16 bars of 7/8!
            vln_2a_contour = [
                M_D4, M_TET_FS4, M_A4, M_TET_G4,
                M_TET_FS4, M_E4, M_D4, M_A3,
                M_D4, M_TET_FS4, M_TET_G4, M_A4,
                M_TET_C5, M_A4,
            ]
            for bar in range(14):
                w_amp = 0.14 + 0.006 * bar
                is_conv = bar in (0, 3, 7, 10, 13)
                vln_note = vln_2a_contour[bar]
                # Beat 1 of 4/4: Heavy 12-TET stab + Taiko reinforcement
                play_sub_weight("D1", dur=1.6, amp=0.18 + (0.04 if is_conv else 0.0))
                _play_taiko_anchor(amp=0.18 + (0.05 if is_conv else 0.0), dur=1.0, pan=0.06)
                _play_cello_anchor(M_D2, dur=1.5, amp=w_amp * 1.05, pan=-0.12, gritty=True)
                play_viola(M_A3, dur=1.4, amp=w_amp * 0.92, pan=0.12, gritty=True)
                # Violins divisi in octaves: Vn I carries the 4/4 contour an octave up, Vn II keeps it.
                play_violin(vln_note + 12.0, dur=1.2, amp=w_amp * 0.50, pan=-0.24, cutoff=7400, gritty=False)
                play_violin(vln_note, dur=1.2, amp=w_amp * 0.36, pan=-0.10, gritty=True)
                play_fluid_piano([M_D3, M_A3, vln_note], dur=1.2, amp=w_amp * 0.85, pan=PAN_WEST)
                sleep(2.0)
                # Beat 3 of 4/4: Syncopated 12-TET grid answer
                play_pizzicato(M_D3, body_name="viola", dur=0.9, amp=w_amp * 0.88, pan=0.10, snap=True)
                if is_conv or bar % 2 == 1:
                    if is_conv:
                        _play_taiko_anchor(amp=0.17, dur=0.85, pan=-0.06)
                    _play_cello_anchor(M_A2, dur=1.2, amp=w_amp * 0.90, pan=-0.12, gritty=True)
                    play_viola(M_TET_FS3 if bar % 2 == 1 else M_D3, dur=1.1, amp=w_amp * 0.85, pan=0.14, gritty=True)
                    play_fluid_piano([M_A3, M_D4, M_TET_FS4], dur=1.0, amp=w_amp * 0.78, pan=PAN_WEST)
                sleep(2.0)

        sleep(56.0)

        # --- Sub-phase 2B: 56.0 beats @ 119 BPM (Brass & Taiko join the 7/8 vs 4/4 counterpoint) ---
        use_bpm(119)

        @in_thread
        def s2b_modal_7_8_counterline() -> None:
            counter_vars = ["ornate", "sigh", "skeleton", "lament", "climb", "orig", "mirror", "melisma"]
            for cyc in range(8):
                amp_e = 0.19 + 0.008 * cyc
                if cyc % 2 == 1:
                    _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=2.8, amp=amp_e * 0.52, pan=PAN_EAST_OUTER, cutoff=7600)
                    _play_harmonic_spire(D2_HZ, node_n=12, dur=2.6, amp=0.11, pan=PAN_EAST_INNER)
                else:
                    _play_oud_pure(M_D3, dur=1.1, amp=amp_e * 0.72, pan=PAN_ME_OUTER)
                if cyc % 2 == 0:
                    _fracture(_play_kamancheh_pure, counter_vars[cyc], transpose=12.0, amp=amp_e * 1.02, pan=PAN_ME_OUTER, gritty=True)
                else:
                    _play_hijaz_answer_7_8(
                        _play_shakuhachi_pure if cyc % 4 == 1 else _play_ney_pure,
                        octave_shift=0.0,
                        amp=amp_e * 0.98,
                        pan=PAN_EAST_OUTER if cyc % 4 == 1 else PAN_ME_OUTER,
                        use_rast_inflection=True,
                        variant=counter_vars[cyc],
                    )

        @in_thread
        def s2b_daf_7_8_drive() -> None:
            for cyc in range(8):
                _play_daf_7_8_cycle(amp=0.22 + 0.008 * cyc, dense=True, pan=-0.36)

        @in_thread
        def s2b_western_4_4_brass_grid() -> None:
            vln_2b_contour = [
                M_A4, M_TET_G4, M_TET_FS4, M_D4,
                M_E4, M_TET_FS4, M_A4, M_TET_C5,
                M_A4, M_TET_G4, M_TET_FS4, M_E4,
                M_D4, M_A4,
            ]
            for bar in range(14):
                b_amp = 0.17 + 0.006 * bar
                is_conv = bar in (0, 3, 6, 7, 10, 13)
                vln_note = vln_2b_contour[bar]
                high_vln = vln_note + 24.0 if vln_note < M_A4 else vln_note + 12.0
                play_sub_weight("D1", dur=1.7, amp=0.22 + (0.05 if is_conv else 0.0))
                _play_taiko_anchor(amp=0.22 + (0.05 if is_conv else 0.0), dur=1.1, pan=0.0)
                _play_trombone_anchor(M_D2, dur=1.5, amp=b_amp * 0.92, pan=0.20)
                if is_conv:
                    play_french_horn(M_A3, dur=1.3, amp=b_amp * 0.78, pan=-0.20)
                _play_cello_anchor(M_D2, dur=1.5, amp=b_amp * 0.95, pan=-0.12, gritty=True)
                play_violin(high_vln, dur=1.1, amp=b_amp * 0.62, pan=-0.18, cutoff=7400, gritty=False)
                play_fluid_piano(M_D3, dur=1.1, amp=b_amp * 0.88, pan=PAN_WEST)
                play_fluid_piano([M_A4_JI + 12.0, high_vln], dur=1.1, amp=b_amp * 0.45, brightness=0.36, cutoff=3400, attack=0.008, pan=PAN_WEST)
                sleep(2.0)
                _play_taiko_anchor(amp=0.18 + (0.04 if is_conv else 0.0), dur=0.9, pan=0.08)
                play_pizzicato(M_A4_JI + 12.0, body_name="violin", dur=0.75, amp=b_amp * 0.92, pan=0.12, snap=True)
                if is_conv or bar >= 10:
                    play_fluid_piano([M_A4_JI + 12.0, M_D5 + 12.0], dur=0.95, amp=b_amp * 0.44, brightness=0.36, cutoff=3400, attack=0.008, pan=PAN_WEST)
                sleep(2.0)

        sleep(56.0)

        # --- Sub-phase 2C: 46.0 beats @ 122 BPM (28b Coiled Polymetric Standoff + 18b Overdrive Riser) ---
        use_bpm(122)

        @in_thread
        def s2c_daf_and_breath_engine() -> None:
            # Part 1 (28.0 beats = four 7/8 cycles): Relentless 7/8 Daf pulse keeps intensity flowing
            for cyc in range(4):
                if cyc % 2 == 0:
                    _play_breath_pure("in", dur=1.2, amp=0.055, pan=PAN_ME_OUTER)
                _play_daf_7_8_cycle(amp=0.21 + 0.015 * cyc, dense=True, pan=-0.34)

            # Part 2 (18.0 beats: Beats 28.0–46.0): Accelerating polymetric Daf overdrive riser
            for step in range(8):
                d_amp = 0.23 + 0.01 * step
                play_daf(amp=d_amp, low=True, dur=0.55, pan=-0.32)
                sleep(0.75)
                play_daf(amp=d_amp * 0.90, low=False, dur=0.45, pan=-0.26)
                sleep(0.75)
            for step in range(4):
                d_amp = 0.23 + 0.008 * step
                play_daf(amp=d_amp, low=True, dur=0.45, pan=-0.30)
                sleep(0.5)
                play_daf(amp=d_amp * 0.92, low=False, dur=0.40, pan=-0.24)
                sleep(0.5)
            for step in range(3):
                play_daf(amp=0.25, low=(step != 1), dur=0.38, pan=-0.28)
                sleep(0.5)

        @in_thread
        def s2c_taiko_and_sub_engine() -> None:
            # Part 1 (28.0 beats = four 7.0b cycles): Coiled syncopated Taiko & D1/A1 sub-weight heartbeat
            for cyc in range(4):
                t_amp = 0.20 + 0.015 * cyc
                s_amp = 0.22 + 0.015 * cyc
                play_sub_weight("D1", dur=1.6, amp=s_amp)
                _play_taiko_anchor(amp=t_amp, dur=1.0, pan=0.04)
                sleep(2.0)
                _play_taiko_anchor(amp=t_amp * 0.85, dur=0.85, pan=-0.06)
                sleep(1.5)
                play_sub_weight("A1" if cyc % 2 == 0 else "D1", dur=1.4, amp=s_amp * 0.90)
                _play_taiko_anchor(amp=t_amp * 0.92, dur=0.95, pan=0.04)
                sleep(2.0)
                _play_taiko_anchor(amp=t_amp * 0.88, dur=0.85, pan=-0.04)
                sleep(1.5)

            # Part 2 (18.0 beats: Beats 28.0–46.0): Accelerating Taiko + Sub-weight barrage into 128 BPM
            for step in range(8):
                r_amp = 0.21 + 0.008 * step
                play_sub_weight("D1" if step % 2 == 0 else "A1", dur=1.3, amp=r_amp + 0.01)
                _play_taiko_anchor(amp=r_amp * 0.92, dur=0.95, pan=0.0)
                sleep(1.5)
            for step in range(4):
                r_amp = 0.23 + 0.008 * step
                play_sub_weight("D1", dur=0.85, amp=r_amp + 0.01)
                _play_taiko_anchor(amp=r_amp * 0.90, dur=0.80, pan=0.04 if step % 2 == 0 else -0.04)
                sleep(1.0)
            for step in range(3):
                if step in (0, 2):
                    play_sub_weight("D1", dur=0.42, amp=0.25)
                _play_taiko_anchor(amp=0.24, dur=0.42, pan=0.0)
                if step == 2:
                    _play_bowl_pure(M_D3, dur=0.42, amp=0.13, pan=0.0)
                sleep(0.5)

        @in_thread
        def s2c_microtonal_standoff_and_riser() -> None:
            # Part 1 (28.0 beats = four 7/8 cycles): Un-mudded microtonal comma clash & 11th omen over coiled drums
            # Cycle 0 (7.0b): Exposed 3-way comma confrontation (Rast 11/9 vs 12-TET vs Pyth comma) — Cello bow trimmed
            _play_kamancheh_pure(M_FS4_RAST, dur=3.0, amp=0.17, pan=PAN_ME_OUTER, gritty=False)
            play_french_horn(M_TET_FS4, dur=2.8, amp=0.14, pan=-0.20)
            _play_ney_pure(M_D4_PYTH_COMMA, dur=3.0, amp=0.16, pan=PAN_ME_INNER, gritty=False)
            _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=3.2, amp=0.095, pan=PAN_EAST_INNER, cutoff=7600)
            play_pizzicato(M_D2, body_name="cello", dur=1.4, amp=0.12, pan=-0.12, snap=True)
            _fracture(_play_oud_pure, "skeleton", amp=0.17, pan=PAN_ME_OUTER, gritty=False)

            # Cycle 1 (7.0b): Exposed 3-note 11th harmonic omen flash (G+4 -> A4 -> D4) + 11th harmonic + D7 Bronze Bowl
            _play_harmonic_spire(D2_HZ, node_n=11, dur=4.2, amp=0.15, pan=PAN_EAST_INNER)
            _play_bowl_pure(M_D5 + 12.0, dur=4.0, amp=0.11, pan=PAN_EAST_OUTER)
            play_eleventh_omen_cell(
                _play_shakuhachi_pure,
                transpose=2.0,
                dur_scale=1.0,
                amp=0.20,
                pan=PAN_EAST_OUTER,
            )
            _play_oud_pure(M_D3, dur=0.8, amp=0.15, pan=PAN_ME_OUTER)
            sleep(1.0)

            # Cycle 2 (7.0b): High Guqin (A5) & Ney Hijaz-Rast sigh + 12th harmonic (Cello/Viola bow held for Cycle 3)
            _play_guqin_pure(M_A4_JI + 12.0, dur=2.6, amp=0.18, pan=PAN_EAST_OUTER)
            _play_harmonic_spire(D2_HZ, node_n=12, dur=3.2, amp=0.11, pan=PAN_EAST_INNER)
            _play_hijaz_answer_7_8(
                _play_ney_pure,
                octave_shift=0.0,
                amp=0.19,
                pan=PAN_ME_OUTER,
                use_rast_inflection=True,
                variant="sigh",
            )

            # Cycle 3 (7.0b): Kamancheh 7/8 fracture + Brass/String lock launching the riser
            _play_trombone_anchor(M_D2, dur=3.2, amp=0.19, pan=0.20)
            play_french_horn(M_A3, dur=2.8, amp=0.17, pan=-0.20)
            _play_cello_anchor(M_D2, dur=3.2, amp=0.20, pan=-0.12, gritty=True)
            _fracture(_play_kamancheh_pure, "climb", transpose=12.0, amp=0.22, pan=PAN_ME_OUTER, gritty=True)

            # Part 2 (18.0 beats: Beats 28.0–46.0): Escalating Polymetric Riser (f -> ff)
            riser_east = [
                M_D4, M_EB4_HIJAZ, M_FS4_RAST, M_ELEVENTH_D4,
                M_A4_JI, M_BB4_HIJAZ, M_A4_JI, M_ELEVENTH_D4,
            ]
            riser_west = [
                M_D3, M_A3, M_TET_FS3, M_TET_G3,
                M_A3, M_D4, M_TET_FS4, M_A4,
            ]
            for step in range(8):
                r_amp = 0.16 + 0.007 * step
                _play_cello_anchor(M_D2 if step % 2 == 0 else M_A2, dur=1.35, amp=r_amp, pan=-0.12, gritty=True)
                play_viola(riser_west[step], dur=1.35, amp=r_amp * 0.88, pan=0.12, gritty=True)
                play_fluid_piano([M_D3, riser_west[step], M_D4], dur=1.25, amp=r_amp * 0.85, pan=PAN_WEST)
                _play_kamancheh_pure(riser_east[step], dur=1.35, amp=r_amp * 0.98, pan=PAN_ME_OUTER, gritty=True)
                if step >= 2:
                    play_french_horn(M_A3 if step % 2 == 0 else M_D4, dur=1.35, amp=r_amp * 0.90, pan=-0.20)
                    _play_shakuhachi_pure(riser_east[step], dur=1.35, amp=r_amp * 0.94, pan=PAN_EAST_OUTER, gritty=True)
                if step >= 4:
                    _play_trombone_anchor(M_D2, dur=1.35, amp=r_amp * 0.92, pan=0.20)
                sleep(1.5)
            for step in range(4):
                r_amp = 0.20 + 0.008 * step
                _play_cello_anchor(M_D2, dur=0.90, amp=r_amp, pan=-0.12, gritty=True)
                _play_trombone_anchor(M_D2, dur=0.90, amp=r_amp * 0.95, pan=0.20)
                play_french_horn(M_D4, dur=0.90, amp=r_amp * 0.95, pan=-0.20)
                play_fluid_piano([M_D3, M_A3, M_D4, M_A4], dur=0.85, amp=r_amp * 0.86, pan=PAN_WEST)
                _play_kamancheh_pure(
                    M_ELEVENTH_D4 if step % 2 == 0 else M_A4_JI,
                    dur=0.90,
                    amp=r_amp * 0.96,
                    pan=PAN_ME_OUTER,
                    gritty=True,
                )
                _play_shakuhachi_pure(
                    M_A4_JI if step % 2 == 0 else M_D5,
                    dur=0.90,
                    amp=r_amp * 0.96,
                    pan=PAN_EAST_OUTER,
                    gritty=True,
                )
                sleep(1.0)
            _play_cello_anchor(M_D2, dur=1.35, amp=0.22, pan=-0.12, gritty=True)
            _play_trombone_anchor(M_D2, dur=1.35, amp=0.22, pan=0.20)
            play_french_horn(M_A3, dur=1.35, amp=0.21, pan=-0.20)
            _play_kamancheh_pure(M_A4_JI, dur=1.35, amp=0.21, pan=PAN_ME_OUTER, gritty=True)
            _play_shakuhachi_pure(M_ELEVENTH_D4, dur=1.35, amp=0.21, pan=PAN_EAST_OUTER, gritty=True)
            sleep(1.5)


# ---------------------------------------------------------------------------
# Section 3: tempered_grid_overdrive (2:35–4:18 | 212 beats @ 128 BPM)
# ---------------------------------------------------------------------------
def compose_section_3() -> None:
    """Section 3 (212.0 beats = 53 bars of 4/4 @ 128 BPM):
    - Sub-phase 3A (Beats 0–64, 16 bars): 12-TET piano/spiccato/pizzicato motor and
      sidechained Cello/Viola/Violin/French Horn/Bass Trombone open fifths over Taiko + D1 sub.
    - Sub-phase 3B (Beats 64–128, 16 bars): 7/8 microtonal counterlines (Kamancheh,
      Ney, Shakuhachi, Oud, Guqin, Sheng, Daf) weaving against the 4/4 grid.
    - Sub-phase 3C (Beats 128–160, 8 bars): Subterranean breakdown (pp -> f) with
      percussive dialogue, D1 sub pulse, and 3-note 11th-harmonic omen cells.
    - Sub-phase 3D (Beats 160–212, 13 bars): Tutti climax, 8-beat unison D rhythmic lock
      (Beats 200–208), and unison D cliffhanger stab at Beat 208.
    """
    with section("tempered_grid_overdrive", beats=212.0):
        use_bpm(128)

        @in_thread
        def s3_taiko_and_sub_grid() -> None:
            # Sub-phases 3A & 3B (32 bars = 128.0 beats): Heavy 4/4 Taiko + D1 sub-weight drive
            for bar in range(32):
                tk_amp = 0.24 + (0.04 if bar >= 16 else 0.0)
                sub_amp = 0.25 + (0.04 if bar >= 16 else 0.0)
                # Beat 1: Primary downbeat impact (triggers sidechain_bed_bus!)
                play_sub_weight("D1", dur=1.6, amp=sub_amp)
                _play_taiko_anchor(amp=tk_amp, dur=1.1, pan=0.0)
                sleep(2.0)
                # Beat 3: Secondary grid impact
                play_sub_weight("A1" if bar % 4 == 3 else "D1", dur=1.4, amp=sub_amp * 0.88)
                _play_taiko_anchor(amp=tk_amp * 0.90, dur=0.95, pan=0.06)
                if bar % 2 == 1:
                    sleep(1.0)
                    _play_taiko_anchor(amp=tk_amp * 0.82, dur=0.75, pan=-0.06)
                    sleep(1.0)
                else:
                    sleep(2.0)

            # Sub-phase 3C (8 bars = 32.0 beats, Beats 128–160): Syncopated 3+3+2 War-Drum Duel (f -> ff)
            for bar in range(8):
                t_amp = 0.22 + 0.01 * bar
                s_amp = 0.24 + 0.01 * bar
                play_sub_weight("D1", dur=1.4, amp=s_amp)
                _play_taiko_anchor(amp=t_amp, dur=0.95, pan=0.04)
                sleep(1.5)
                play_sub_weight("A1" if bar % 2 == 1 else "D1", dur=1.3, amp=s_amp * 0.90)
                _play_taiko_anchor(amp=t_amp * 0.92, dur=0.90, pan=-0.06)
                sleep(1.5)
                _play_taiko_anchor(amp=t_amp * 0.96, dur=0.80, pan=0.0)
                sleep(1.0)

            # Sub-phase 3D Part 1 (10 bars = 40.0 beats, Beats 160–200): Overdrive tutti climax
            for _ in range(10):
                play_sub_weight("D1", dur=1.5, amp=0.26)
                _play_taiko_anchor(amp=0.24, dur=1.0, pan=0.0)
                sleep(1.5)
                _play_taiko_anchor(amp=0.19, dur=0.75, pan=0.08)
                sleep(0.5)
                play_sub_weight("D1", dur=1.4, amp=0.24)
                _play_taiko_anchor(amp=0.22, dur=0.95, pan=-0.06)
                sleep(1.0)
                play_sub_weight("A1", dur=0.9, amp=0.22)
                _play_taiko_anchor(amp=0.21, dur=0.8, pan=0.06)
                sleep(1.0)

            # Sub-phase 3D Part 2 (Beats 200–208, 8.0 beats): Machine-gun Unison D Lock
            for _ in range(8):
                play_sub_weight("D1", dur=0.85, amp=0.26)
                _play_taiko_anchor(amp=0.24, dur=0.75, pan=0.0)
                sleep(1.0)

            # Final Cliffhanger Stab at Beat 208.0: Pure D1 sub + single dry mono-anchored grid impact (Eastern bronze bowl silenced)
            play_sub_weight("D1", dur=3.4, amp=0.28)
            _play_taiko_anchor(amp=0.24, dur=1.8, pan=0.0)
            sleep(3.5)

        @in_thread
        def s3_daf_percussion_engine() -> None:
            # Sub-phase 3A (16 bars = 64.0 beats): Syncopated 3+3+2 Daf frame-drum groove against 4/4 Taiko
            for bar in range(16):
                d_amp = 0.20 + (0.02 if bar >= 8 else 0.0)
                play_daf(amp=d_amp, low=True, dur=0.5, pan=-0.34)
                sleep(0.5)
                play_daf(amp=d_amp * 0.40, low=False, dur=0.30, pan=-0.22)  # ghost tak (jingle/finger stroke)
                sleep(1.0)
                play_daf(amp=d_amp * 0.88, low=False, dur=0.45, pan=-0.28)
                sleep(1.0)
                play_daf(amp=d_amp * 0.95, low=True, dur=0.5, pan=-0.34)
                sleep(0.5)
                play_daf(amp=d_amp * 0.90, low=False, dur=0.45, pan=-0.26)
                sleep(0.5)
                play_daf(amp=d_amp * 0.46, low=False, dur=0.30, pan=-0.20)  # ghost tak pickup into the bar line
                sleep(0.5)

            # Sub-phase 3B (64.0 beats): 8 full 7/8 Daf cycles (56b) + 2 bars of 8th-note cross-fire (8b)
            for _ in range(8):
                _play_daf_7_8_cycle(amp=0.24, dense=True, pan=-0.35)
            for step in range(8):
                play_daf(amp=0.25, low=(step % 2 == 0), dur=0.45, pan=-0.32)
                sleep(1.0)

            # Sub-phase 3C (8 bars = 32.0 beats, Beats 128–160): Polyrhythmic War-Drum Duel with Taiko
            for bar in range(8):
                d_amp = 0.23 + 0.01 * bar
                play_daf(amp=d_amp, low=True, dur=0.45, pan=-0.34)
                sleep(0.75)
                play_daf(amp=d_amp * 0.90, low=False, dur=0.40, pan=-0.26)
                sleep(0.75)
                play_daf(amp=d_amp * 0.95, low=True, dur=0.45, pan=-0.32)
                sleep(0.75)
                play_daf(amp=d_amp * 0.92, low=False, dur=0.40, pan=-0.24)
                sleep(0.75)
                play_daf(amp=d_amp, low=True, dur=0.42, pan=-0.30)
                sleep(0.5)
                play_daf(amp=d_amp * 0.96, low=False, dur=0.40, pan=-0.24)
                sleep(0.5)

            # Sub-phase 3D Part 1 (10 bars = 40.0 beats, Beats 160–200): Blazing 8th-note Daf overdrive (trimmed backing)
            for _ in range(10):
                for is_low in (True, False, False, True, False, True, False, False):
                    play_daf(
                        amp=(0.26 if is_low else 0.23) * 0.86,
                        low=is_low,
                        dur=0.42,
                        pan=-0.34 if is_low else -0.26,
                    )
                    sleep(0.5)

            # Sub-phase 3D Part 2 (Beats 200–208, 8.0 beats): 6-beat Daf surge, then ABRUPT Eastern cutout at Beat 206!
            for step in range(12):
                play_daf(amp=(0.28 + 0.004 * step) * 0.86, low=(step % 2 == 0), dur=0.38, pan=-0.28)
                sleep(0.5)
            # Beats 206–208 + Final Stab (Beats 208–211.5): Dead silence from Daf — Western 12-TET monument stands alone
            sleep(2.0)
            sleep(3.5)

        @in_thread
        def s3_mechanized_16th_motor() -> None:
            motor_bars = [
                [M_D3, M_A3, M_D4, M_A3, M_TET_FS4, M_D4, M_A4, M_TET_G4],
                [M_D3, M_A3, M_TET_G4, M_TET_FS4, M_E4, M_D4, M_TET_CS4, M_A3],
            ]
            with sidechain_bed_bus(
                trigger="taiko",
                amount=0.32,
                duck_db=-5.5,
                attack=0.008,
                release=0.18,
            ):
                # Sub-phases 3A & 3B (32 bars = 128.0 beats): Glittering presence-tier (880-1760 Hz) Piano/Pizzicato motor (bowed Viola mud trimmed)
                for bar in range(32):
                    m_amp = 0.14 + (0.025 if bar >= 16 else 0.0)
                    pitches = motor_bars[bar % 2]
                    for step, p_midi in enumerate(pitches):
                        accent = 1.15 if step in (0, 4) else 0.88
                        hi_p = p_midi + 24.0 if p_midi < M_A4 else p_midi + 12.0
                        if step % 2 == 0:
                            if step == 0:
                                play_fluid_piano(M_D3, dur=0.38, amp=m_amp * accent, pan=PAN_WEST)
                            play_fluid_piano(hi_p, dur=0.35, amp=m_amp * accent * 0.48, brightness=0.36, cutoff=3400, attack=0.008, pan=PAN_WEST)
                            play_pizzicato(
                                hi_p,
                                body_name="violin",
                                dur=0.32,
                                amp=m_amp * 0.94,
                                pan=-0.15 if step < 4 else 0.15,
                                snap=True,
                            )
                        else:
                            play_fluid_piano(hi_p, dur=0.30, amp=m_amp * accent * 0.42, brightness=0.35, cutoff=3200, attack=0.008, pan=PAN_WEST)
                            play_pizzicato(
                                hi_p,
                                body_name="violin",
                                dur=0.28,
                                amp=m_amp * 0.88,
                                pan=0.16,
                                snap=True,
                            )
                            if bar % 2 == 1 and step in (3, 5):
                                play_violin(
                                    hi_p,
                                    dur=0.30,
                                    amp=m_amp * 0.50,
                                    pan=-0.18,
                                    cutoff=7400,
                                    gritty=False,
                                )
                        sleep(0.5)

                # Sub-phase 3C (8 bars = 32.0 beats, Beats 128–160):
                # Bars 0–3: Crisp upper-octave Violin Pizzicato clock tick over the War-Drum Duel; Bars 4–7: Full presence motor surge
                for bar in range(8):
                    pitches = motor_bars[bar % 2]
                    if bar < 4:
                        s_amp = 0.088 + 0.010 * bar
                        for step, p_midi in enumerate(pitches):
                            hi_p = p_midi + 24.0 if p_midi < M_A4 else p_midi + 12.0
                            play_pizzicato(
                                hi_p,
                                body_name="violin",
                                dur=0.28,
                                amp=s_amp,
                                pan=0.14 if step % 2 == 0 else -0.14,
                                snap=(step in (0, 4)),
                            )
                            if bar == 3 and step % 2 == 0:
                                play_fluid_piano(hi_p, dur=0.30, amp=s_amp * 0.48, brightness=0.36, cutoff=3400, attack=0.008, pan=PAN_WEST)
                            sleep(0.5)
                    else:
                        s_amp = 0.125 + 0.012 * (bar - 4)
                        for step, p_midi in enumerate(pitches):
                            hi_p = p_midi + 24.0 if p_midi < M_A4 else p_midi + 12.0
                            play_pizzicato(
                                hi_p,
                                body_name="violin",
                                dur=0.32,
                                amp=s_amp,
                                pan=0.12 if step % 2 == 0 else -0.12,
                                snap=(step in (0, 3, 6)),
                            )
                            if step == 0:
                                play_fluid_piano(M_D3, dur=0.36, amp=s_amp * 0.95, pan=PAN_WEST)
                            play_fluid_piano(hi_p, dur=0.34, amp=s_amp * 0.50, brightness=0.36, cutoff=3400, attack=0.008, pan=PAN_WEST)
                            if step in (0, 3, 6):
                                play_violin(hi_p, dur=0.32, amp=s_amp * 0.62, pan=-0.16, cutoff=7400, gritty=False)
                            sleep(0.5)

                # Sub-phase 3D Part 1 (10 bars = 40.0 beats, Beats 160–200): Blazing overdrive motor (trimmed backing)
                for bar in range(10):
                    pitches = motor_bars[bar % 2]
                    for step, p_midi in enumerate(pitches):
                        accent = 1.18 if step in (0, 3, 6) else 0.92
                        play_fluid_piano([p_midi, p_midi + 12.0], dur=0.44, amp=0.132 * accent, pan=PAN_WEST)
                        play_pizzicato(p_midi, body_name="violin", dur=0.40, amp=0.118 * accent, pan=-0.14, snap=True)
                        play_viola(p_midi, dur=0.40, amp=0.108 * accent, pan=0.16, gritty=True)
                        sleep(0.5)

                # Sub-phase 3D Part 2 (Beats 200–208, 8.0 beats): At Beat 206 (step >= 12), Eastern voices cut out and 12-TET piano opens to full brilliance!
                for step in range(16):
                    play_fluid_piano(M_D3, dur=0.38, amp=0.148, pan=PAN_WEST)
                    if step < 12:
                        play_fluid_piano([M_A4 + 12.0, M_D5 + 12.0], dur=0.38, amp=0.088, brightness=0.58, attack=0.005, pan=PAN_WEST)
                    else:
                        # Exposed 12-TET crystalline machine hammers after Eastern cutout (Beats 206-208)
                        play_fluid_piano([M_A4 + 12.0, M_D5 + 12.0, M_D5 + 24.0], dur=0.38, amp=0.125, brightness=0.88, attack=0.002, pan=0.06)
                    _sample_instrument_human(
                        "violin_pizz",
                        M_D5 + 12.0 if step < 12 else M_D5 + 24.0,
                        dur=0.34,
                        amp=0.155,
                        pan=-0.12 if step % 2 == 0 else 0.12,
                        velocity="f",
                        attack=0.001,
                        sustain=0.0,
                        release=0.15,
                        cutoff=19500.0,
                        loop=False,
                    )
                    sleep(0.5)

                # Final Unison D Cliffhanger Stab at Beat 208.0: Gleaming Western 12-TET Glass Monument Handoff to Movement II
                play_fluid_piano_sustained(M_D3, dur=3.4, amp=0.182, brightness=0.72, pan=0.02)
                play_fluid_piano_sustained([M_A4 + 12.0, M_D5 + 12.0, M_D5 + 24.0], dur=3.4, amp=0.128, brightness=0.88, pan=0.06)
                play_glass_stripped([M_D5 + 12.0, M_A4 + 24.0, M_D5 + 24.0], dur=3.0, amp=0.105, strip_level=0.78, pan=0.0)
                sleep(3.5)

        @in_thread
        def s3_high_violin_ostinato() -> None:
            # 3A (Beats 0–64, 16 bars): un-ducked violin-harmonic halo (D6 / A5) floating above the pumping grid.
            # The halo is deliberately NOT inside a sidechain bus: the machine bed pumps, the human overtone does not.
            for grp in range(4):
                h_amp = 0.070 + 0.006 * grp
                _play_harmonic_spire(D2_HZ, node_n=16, dur=7.6, amp=h_amp, pan=-0.30)
                sleep(8.0)
                _play_harmonic_spire(D2_HZ, node_n=12, dur=3.8, amp=h_amp * 0.90, pan=-0.24)
                sleep(4.0)
                _play_harmonic_spire(D2_HZ, node_n=16, dur=3.8, amp=h_amp, pan=-0.30)
                sleep(4.0)
            # Silent during Sub-phases 3B and 3C (Beats 64–160; 3B already has the Sheng/11th-harmonic spire)
            sleep(96.0)

            def _bow_ostinato_note(pitch: float, dur_b: float, weight: float, is_short: bool = False) -> None:
                att = 0.015 if is_short else 0.040
                sus = dur_b * (0.62 if is_short else 0.76)
                rel = 0.16 if is_short else 0.34
                vib = not is_short
                base_amp = 0.145
                play_violin(
                    pitch,
                    dur=dur_b * 0.96,
                    amp=base_amp * weight,
                    pan=-0.20,
                    attack=att,
                    sustain=sus,
                    release=rel,
                    cutoff=6200,
                    vibrato=vib,
                    gritty=True,
                )
                # Second desk doubles an octave above (real divisi) instead of a +4.5c detuned unison chorus.
                play_violin(
                    pitch + 12.0,
                    dur=dur_b * 0.96,
                    amp=base_amp * weight * 0.50,
                    pan=0.12,
                    attack=att,
                    sustain=sus,
                    release=rel,
                    cutoff=5900,
                    vibrato=vib,
                    gritty=True,
                )

            # Gentle sidechain (duck_db=-3.2dB instead of -14dB) so the high violin ostinato
            # breathes with the Taiko without losing the Beat 4.0 'A' 8th-note pickup
            with sidechain_bed_bus(
                trigger="taiko",
                amount=0.20,
                duck_db=-3.2,
                attack=0.010,
                release=0.18,
            ):
                # Sub-phase 3D Part 1 (Beats 160–200 = 5 two-bar cycles of 8.0 beats, 03:50–04:08.6):
                # Oct 4->5 Just Intonation (#1): F#4 (3.0b) -> A4 (0.5b) -> C5 (0.5b) -> D5 (4.0b)
                for cyc in range(5):
                    cresc = 1.0 + 0.03 * cyc
                    _bow_ostinato_note(M_FS4_JI, 3.0, 1.02 * cresc, is_short=False)
                    sleep(3.0)
                    _bow_ostinato_note(M_A4_JI, 0.5, 0.96 * cresc, is_short=True)
                    sleep(0.5)
                    _bow_ostinato_note(M_C5_JI, 0.5, 1.04 * cresc, is_short=True)
                    sleep(0.5)
                    _bow_ostinato_note(M_D5, 4.0, 1.10 * cresc, is_short=False)
                    sleep(4.0)

                # Sub-phase 3D Part 2 (Beats 200–208, 8.0 beats): Unison D5->D6 Western string lock opening into cold 19.5 kHz sheen
                _bow_ostinato_note(M_D5, 4.0, 1.12, is_short=False)
                sleep(4.0)
                _sample_instrument_human("violin", M_D5 + 12.0, dur=3.6, amp=0.145, pan=-0.12, attack=0.04, sustain=2.3, release=0.28, cutoff=19500.0, velocity="f")
                _sample_instrument_human("violin_harmonics", M_D5 + 24.0, dur=3.4, amp=0.115, pan=0.12, attack=0.04, sustain=2.1, release=0.28, cutoff=19500.0, loop=False)
                sleep(4.0)

                # Final Unison D Cliffhanger Stab at Beat 208.0: Crystalline 19.5 kHz Violin + D6/A6/D7 Flageolet Harmonics
                _sample_instrument_human("violin", M_D5 + 12.0, dur=2.8, amp=0.155, pan=-0.12, attack=0.03, sustain=1.7, release=0.35, cutoff=19500.0, velocity="f")
                _sample_instrument_human("violin_harmonics", [M_D5 + 12.0, M_A4 + 24.0, M_D5 + 24.0], dur=2.8, amp=0.125, pan=0.10, attack=0.03, sustain=1.7, release=0.38, cutoff=19500.0, loop=False)
                sleep(3.5)

        @in_thread
        def s3_sidechained_grid_beds() -> None:
            vln_bed_line = [
                M_D4, M_TET_FS4, M_A4, M_TET_G4,
                M_TET_FS4, M_E4, M_D4, M_TET_CS4,
            ]
            with sidechain_bed_bus(
                trigger="taiko",
                amount=0.72,
                duck_db=-14.0,
                attack=0.010,
                release=0.25,
            ):
                # Sub-phases 3A & 3B (32 bars = 128.0 beats): Sustained brass & string open fifths
                # In 3B (bar >= 16), odd bars shorten Horn/Violin/Trombone to 1.4b stabs so 7/8 counterlines cut through
                for bar in range(32):
                    bed_amp = 0.135 + (0.025 if bar >= 16 else 0.0)
                    root_m = M_D2 if bar % 4 != 3 else M_D2 + 5.0
                    fifth_m = root_m + 7.0
                    vln_note = vln_bed_line[bar % 8]
                    hi_vln = vln_note + 24.0 if vln_note < M_A4 else vln_note + 12.0
                    is_solo_window = (bar >= 16 and bar % 2 == 1)
                    stab_dur = 1.4 if is_solo_window else 3.6
                    _play_cello_anchor(root_m, dur=3.8, amp=bed_amp * 1.02, pan=-0.14, gritty=True)
                    if bar >= 8:
                        _play_trombone_anchor(root_m, dur=stab_dur, amp=bed_amp * (1.02 if bar < 16 else 0.94), pan=0.22)
                    if bar < 16:
                        play_viola(fifth_m + 12.0, dur=3.4, amp=bed_amp * 0.70, pan=0.14, gritty=True)
                    if not is_solo_window:
                        play_french_horn(fifth_m + 12.0, dur=2.8, amp=bed_amp * 0.82, pan=-0.22)
                    play_violin(hi_vln, dur=stab_dur, amp=bed_amp * 0.56, pan=-0.18, cutoff=7400, gritty=False)
                    sleep(4.0)

                # Sub-phase 3C (8 bars = 32.0 beats, Beats 128–160):
                # Bars 0–3: Heavy bowed beds drop out over the War-Drum Duel, leaving an 11th harmonic + Sheng [A5, D6] halo
                for bar in range(4):
                    if bar % 2 == 0:
                        _play_harmonic_spire(D2_HZ, node_n=11, dur=3.6, amp=0.11, pan=PAN_EAST_INNER)
                        _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=3.4, amp=0.088, pan=PAN_EAST_OUTER, cutoff=7600)
                    play_pizzicato(M_D2, body_name="cello", dur=1.2, amp=0.10 + 0.01 * bar, pan=-0.14, snap=True)
                    sleep(4.0)
                # Bars 4–7: Rhythmic 3+3+2 low brass & string stabs erupt to launch 3D
                for bar in range(4):
                    sw_amp = 0.14 + 0.018 * bar
                    _play_cello_anchor(M_D2, dur=1.35, amp=sw_amp, pan=-0.14, gritty=True)
                    _play_trombone_anchor(M_D2, dur=1.35, amp=sw_amp * 0.94, pan=0.22)
                    sleep(1.5)
                    _play_cello_anchor(M_A2, dur=1.35, amp=sw_amp, pan=-0.14, gritty=True)
                    play_french_horn(M_A4_JI + 12.0, dur=1.25, amp=sw_amp * 0.85, pan=-0.22)
                    sleep(1.5)
                    _play_cello_anchor(M_G2 if bar % 2 == 0 else M_A2, dur=0.90, amp=sw_amp * 1.02, pan=-0.14, gritty=True)
                    if bar >= 1:
                        _play_trombone_anchor(M_D2, dur=0.90, amp=sw_amp * 0.96, pan=0.22)
                        _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=0.85, amp=sw_amp * 0.55, pan=PAN_EAST_INNER, cutoff=7600)
                    sleep(1.0)

                # Sub-phase 3D Part 1 (10 bars = 40.0 beats, Beats 160–200): Maximum pumping brass/string wall (trimmed backing)
                for _ in range(10):
                    _play_cello_anchor(M_D2, dur=3.8, amp=0.172, pan=-0.14, gritty=True)
                    _play_trombone_anchor(M_D2, dur=3.8, amp=0.168, pan=0.22)
                    play_viola(M_A3, dur=3.8, amp=0.132, pan=0.14, gritty=True)
                    play_french_horn(M_A3, dur=3.8, amp=0.148, pan=-0.22)
                    # Sheng lifted to its [A5, D6, A6] spire and raised to a real ceiling layer.
                    _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=3.5, amp=0.24, pan=PAN_EAST_INNER, cutoff=7600)
                    sleep(4.0)

                # Sub-phase 3D Part 2 (Beats 200–208, 8.0 beats): Beats 200-206 East+West lock, then abrupt Sheng/Bowl cutout at Beat 206!
                _play_trombone_anchor(M_D2, dur=3.8, amp=0.175, pan=0.10)
                play_french_horn(M_A4 + 12.0, dur=3.6, amp=0.148, pan=-0.16)
                _play_cello_anchor(M_D2, dur=3.8, amp=0.175, pan=-0.08, gritty=True)
                _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=3.6, amp=0.135, pan=0.12)
                sleep(4.0)
                _play_trombone_anchor(M_D2, dur=3.8, amp=0.180, pan=0.08)
                play_french_horn(M_A4 + 12.0, dur=3.6, amp=0.155, pan=-0.14)
                _play_cello_anchor(M_D2, dur=3.8, amp=0.178, pan=-0.06, gritty=True)
                # Sheng cuts abruptly before Beat 206.0!
                _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=1.5, amp=0.140, pan=0.12)
                sleep(4.0)

                # Final Unison D Cliffhanger Stab at Beat 208.0: Western 12-TET Ensemble Alone Inside Its Glass Monument
                _play_trombone_anchor(M_D2, dur=3.0, amp=0.185, pan=0.06)
                play_french_horn(M_A4 + 12.0, dur=3.0, amp=0.158, pan=-0.12)
                _play_cello_anchor(M_D2, dur=3.0, amp=0.182, pan=-0.06, gritty=True)
                play_glass_stripped([M_D5, M_A4 + 12.0, M_D5 + 12.0], dur=2.6, amp=0.105, strip_level=0.82, pan=0.0)
                # Crystalline high D7 harmonic bell resonance bridging into Movement II (Glass Towers)
                with _dry_send_override(0.07):
                    _sample_instrument_human("singing_bowls", M_D5 + 24.0, dur=2.7, amp=0.135, pan=0.08, velocity="f", attack=0.02, sustain=1.4, release=0.45, cutoff=19500.0, loop=False)
                sleep(3.5)

        @in_thread
        def s3_microtonal_counterlines() -> None:
            # Sub-phase 3A (Beats 0–64): Sparse Oud/Guqin cross-accents every 8 beats
            for _ in range(8):
                sleep(4.5)
                _play_oud_pure(M_FS3_JI, dur=1.6, amp=0.16, pan=PAN_ME_OUTER, gritty=True)
                _play_guqin_pure(M_FS4_RAST, dur=1.8, amp=0.16, pan=PAN_EAST_OUTER, gritty=True)
                sleep(3.5)

            # Sub-phase 3B (Beats 64–128, 64.0 beats): 7/8 microtonal counterlines against the 4/4 grid
            grid_vars = ["orig", "eleventh", "ornate", "lament", "displaced", "melisma", "climb", "open"]
            for cyc in range(8):
                reb_amp = 0.21 + (0.02 if cyc >= 4 else 0.0)
                if cyc % 2 == 0:
                    _play_oud_pure(M_D3, dur=1.1, amp=reb_amp * 0.72, pan=PAN_ME_OUTER)
                    _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=2.6, amp=reb_amp * 0.46, pan=PAN_EAST_INNER, cutoff=7600)
                    _fracture(_play_kamancheh_pure, grid_vars[cyc], transpose=12.0, amp=reb_amp * 1.02, pan=PAN_ME_OUTER, gritty=True)
                else:
                    _play_sheng_spire([M_A4_JI + 12.0, M_D5 + 12.0], dur=2.6, amp=reb_amp * 0.48, pan=PAN_EAST_INNER, cutoff=7600)
                    _play_harmonic_spire(D2_HZ, node_n=11, dur=2.6, amp=0.11, pan=PAN_EAST_OUTER)
                    _play_hijaz_answer_7_8(
                        _play_shakuhachi_pure if cyc % 4 == 1 else _play_ney_pure,
                        octave_shift=0.0,
                        amp=reb_amp * 0.98,
                        pan=PAN_EAST_OUTER if cyc % 4 == 1 else PAN_ME_OUTER,
                        use_rast_inflection=True,
                        variant=grid_vars[cyc],
                    )

            # Remaining 8.0 beats of 3B (Beats 120–128): Searing 11th harmonic & Rast cry
            _play_kamancheh_pure(M_ELEVENTH_D4, dur=3.6, amp=0.22, pan=PAN_ME_OUTER, gritty=True)
            _play_shakuhachi_pure(M_FS4_RAST, dur=3.6, amp=0.21, pan=PAN_EAST_OUTER, gritty=True)
            _play_ney_pure(M_BB4_HIJAZ, dur=3.6, amp=0.20, pan=PAN_ME_INNER, gritty=True)
            sleep(4.0)
            _play_kamancheh_pure(M_A4_JI, dur=3.5, amp=0.22, pan=PAN_ME_OUTER, gritty=True)
            _play_shakuhachi_pure(M_ELEVENTH_D4, dur=3.5, amp=0.22, pan=PAN_EAST_OUTER, gritty=True)
            sleep(4.0)

            # Sub-phase 3C (Beats 128–160, 32.0 beats): Exposed 11th omen exchange over the 3+3+2 War-Drum Duel
            # Cycle 0 (7.0b): Kamancheh 3-note 11th omen cell + clean D3 Oud answer
            _play_breath_pure("in", dur=1.4, amp=0.06, pan=PAN_ME_OUTER)
            play_eleventh_omen_cell(
                _play_kamancheh_pure,
                transpose=2.0,
                dur_scale=1.0,
                amp=0.20,
                pan=PAN_ME_OUTER,
            )
            _play_oud_pure(M_D3, dur=0.8, amp=0.15, pan=PAN_ME_OUTER)
            sleep(1.0)

            # Cycle 1 (7.0b): Ney Hijaz-Rast sigh + high Guqin A5 harmonic
            _play_guqin_pure(M_A4_JI + 12.0, dur=2.4, amp=0.17, pan=PAN_EAST_OUTER)
            _play_hijaz_answer_7_8(
                _play_ney_pure,
                octave_shift=0.0,
                amp=0.19,
                pan=PAN_ME_OUTER,
                use_rast_inflection=True,
                variant="sigh",
            )

            # Cycle 2 (7.0b): Shakuhachi 3-note 11th omen cell + high Guqin A5 answer as brass stabs enter
            play_eleventh_omen_cell(
                _play_shakuhachi_pure,
                transpose=2.0,
                dur_scale=1.0,
                amp=0.21,
                pan=PAN_EAST_OUTER,
            )
            _play_guqin_pure(M_A4_JI + 12.0, dur=0.85, amp=0.18, pan=PAN_EAST_OUTER)
            sleep(1.0)

            # Cycle 3 (7.0b): Kamancheh 7/8 fracture riff + clean D3 Oud
            _play_oud_pure(M_D3, dur=1.4, amp=0.17, pan=PAN_ME_OUTER)
            _fracture(_play_kamancheh_pure, "head_hold", transpose=12.0, amp=0.22, pan=PAN_ME_OUTER, gritty=True)

            # Final 4.0 beats of 3C (Beats 156–160): Searing microtonal launch into 3D tutti
            _play_kamancheh_pure(M_ELEVENTH_D4, dur=1.8, amp=0.24, pan=PAN_ME_OUTER, gritty=True)
            _play_shakuhachi_pure(M_FS4_RAST, dur=1.8, amp=0.23, pan=PAN_EAST_OUTER, gritty=True)
            sleep(2.0)
            _play_kamancheh_pure(M_A4_JI, dur=1.8, amp=0.25, pan=PAN_ME_OUTER, gritty=True)
            _play_shakuhachi_pure(M_ELEVENTH_D4, dur=1.8, amp=0.24, pan=PAN_EAST_OUTER, gritty=True)
            _play_ney_pure(M_BB4_HIJAZ, dur=1.8, amp=0.23, pan=PAN_ME_INNER, gritty=True)
            sleep(2.0)

            # Sub-phase 3D Part 1 (Beats 160–200, 40.0 beats): Pure acoustic soloists -> escalating microtonal surge (Cycles 1-4)
            reb_scale = 0.78
            # Cycle 0 (Beats 160.0-167.0 = 229.82-233.11s): Initial statement on pure acoustic soloists
            _play_oud_pure(M_FS3_JI, dur=1.6, amp=0.22 * reb_scale, pan=PAN_ME_OUTER, gritty=True)
            _play_guqin_pure(M_D4, dur=1.8, amp=0.21 * reb_scale, pan=PAN_EAST_OUTER, gritty=True)
            _fracture(_play_kamancheh_pure, "orig", transpose=12.0, amp=0.24 * reb_scale, pan=PAN_ME_OUTER, gritty=True)

            # Cycles 1–4 (Beats 167.0–195.0): Non-repeating heterophonic escalation
            def _solo_kam_hi(n, dur=0.5, amp=0.20, pan=-0.24, **kw):
                _play_kamancheh_04_core(
                    n,
                    dur=dur,
                    amp=float(amp) * 0.96,
                    pan=float(pan),
                    oct_max_midi=80.0,
                    oct_amp_ratio=0.46,
                    oct_pan_ratio=0.70,
                    orig_amp=max(0.16, float(amp)),
                    **kw,
                )

            def _solo_wind_hi(folder, n, dur=0.8, amp=0.20, pan=0.24, **kw):
                kw.pop("gritty", None)
                d_f = float(dur)
                with _dry_send_override(0.07):
                    _sample_instrument_human(
                        folder,
                        n,
                        dur=d_f,
                        amp=amp * 0.96,
                        pan=pan,
                        attack=min(0.07, d_f * 0.14),
                        sustain=max(0.0, d_f * 0.62),
                        release=min(0.24, d_f * 0.28),
                        cutoff=19500.0,
                        **kw,
                    )

            surge_vars = ["melisma", "displaced", "eleventh", "ornate"]
            for idx_s, var_name in enumerate(surge_vars):
                cresc_r = reb_scale * (0.98 + 0.04 * idx_s)
                with _dry_send_override(0.07):
                    _sample_instrument_human("oud", M_FS3_RAST + 12.0 if idx_s % 2 == 1 else M_A4_JI, dur=1.4, amp=0.19 * cresc_r, pan=-0.24, attack=0.002, sustain=0.65, release=0.35, cutoff=19500.0, velocity="f", loop=False)
                    _sample_instrument_human("guqin", M_A4_JI + 12.0, dur=1.6, amp=0.19 * cresc_r, pan=0.24, attack=0.003, sustain=0.75, release=0.40, cutoff=19500.0, velocity="f", loop=False)
                if idx_s % 2 == 1:
                    _fracture(_solo_kam_hi, var_name, transpose=12.0, amp=0.22 * cresc_r, pan=-0.24)
                else:
                    _play_hijaz_answer_7_8(
                        lambda n, dur=1.0, amp=0.2, pan=0.24, **kw: _solo_wind_hi("shakuhachi" if idx_s == 0 else "ney", n, dur=dur, amp=amp, pan=pan, **kw),
                        octave_shift=12.0,
                        amp=0.21 * cresc_r,
                        pan=0.24 if idx_s == 0 else -0.20,
                        use_rast_inflection=True,
                        variant=var_name,
                    )
            # Beats 195–200: Searing 11th-harmonic + Rast cry right before the rhythmic lock
            _solo_wind_hi("ney", M_ELEVENTH_D4 + 12.0, dur=4.0, amp=0.21 * reb_scale, pan=-0.22)
            _solo_kam_hi(M_A4_JI + 12.0, dur=4.0, amp=0.21 * reb_scale, pan=-0.14)
            _solo_wind_hi("shakuhachi", M_FS4_RAST + 12.0, dur=4.0, amp=0.20 * reb_scale, pan=0.22)
            sleep(5.0)

            # Sub-phase 3D Part 2 (Beats 200–208): 6-beat high D6 microtonal friction, then abrupt cutout at Beat 206
            for _ in range(6):
                _solo_kam_hi(M_D5 + 12.0, dur=0.70, amp=0.20 * reb_scale, pan=-0.24)
                with _dry_send_override(0.07):
                    _sample_instrument_human("oud", M_D4 + 12.0, dur=0.65, amp=0.17 * reb_scale, pan=-0.16, attack=0.002, sustain=0.25, release=0.22, cutoff=19500.0, velocity="f", loop=False)
                    _sample_instrument_human("guqin", M_D5 + 12.0, dur=0.70, amp=0.19 * reb_scale, pan=0.20, attack=0.003, sustain=0.28, release=0.24, cutoff=19500.0, velocity="f", loop=False)
                sleep(1.0)

            # Beats 206–211.5: Silence of modal soloists over final 12-TET unison D stab
            sleep(2.0)
            sleep(3.5)


# ---------------------------------------------------------------------------
# Main Track Runner
# ---------------------------------------------------------------------------
OUTPUT_WAV = os.path.abspath(os.path.join(_HERE, "render", "mvt1_fault_lines.wav"))

with run_track(output_wav=OUTPUT_WAV, play_after=False):
    use_bpm(116)
    with modern_master_bus(
        sub_db=2.6,
        mud_db=-1.0,
        air_db=-0.5,
        sub_hz="62hz",
        air_hz=3600.0,
    ):
        with fx("compressor", threshold_db=-1.8, attack=0.002, release=0.06, limit=True):
            with fx(
                "eq",
                low_shelf=1.6,
                mid_gain=-2.8,
                high_shelf=-1.8,
                low_freq=220.0,
                high_freq=2200.0,
                amp=1.0,
            ):
                with fx("distortion", distort=0.024, mix=0.72, amp=2.12):
                    with hall_bus(send=0.12):
                        with fx("level", amp=0.42):
                            compose_section_1()
                        with fx("level", amp=0.47):
                            compose_section_2()
                        with fx("level", amp=0.56):
                            compose_section_3()
