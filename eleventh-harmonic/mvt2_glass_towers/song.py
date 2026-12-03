"""Movement II: Glass Towers (The Eleventh Harmonic).

Duration: 4:00 (240.0s = 496.0 beats = 124 bars of 4/4 @ 124 BPM)
Architecture:
  1. cold_arpeggio_engine (0:00–1:21.3 = 81.29s, 168.0 beats = 42 bars @ 124 BPM)
     - Interlocking 16th-note post-minimalist passacaglia in F# Minor / C Tritone Shadow
       (F#m – Dmaj7 – Bm9 – C#7/G) on glass-filtered Piano, metallic Guqin harmonics,
       and close-mic sul ponticello Viola, Violin, and Cello over deep mono sub-bass
       and Daf/breath pulses.
  2. doppler_hockets_and_spectral_glitch (1:21.3–2:46.5 = 85.16s, 176.0 beats = 44 bars @ 124 BPM)
     - Long-lined Kamancheh, Shakuhachi, Ney, and Sheng melodies floating over the
       16th-note arpeggio engine with microtonal tension against the C tritone shadow,
       progressively chopped and quantized by stereo Doppler hockets, slicer, and bitcrusher.
  3. glass_vertigo (2:46.5–4:00.0 = 73.55s, 152.0 beats = 38 bars @ 124 BPM)
     - Sub-bass tritone plunge (F#1 -> C1 / C#1) with Taiko/Daf impacts sidechaining
       sustained string, brass, and Sheng glass beds, building to a fractured digital
       freeze at 4:00.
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
    section,
    sleep,
    use_bpm,
)

from palette import (
    C1_HZ,
    C2_HZ,
    C3_HZ,
    C4_HZ,
    D2_HZ,
    D3_HZ,
    ELEVENTH_HARMONIC_C_HZ,
    PAN_EAST_INNER,
    PAN_EAST_OUTER,
    PAN_ME_INNER,
    PAN_ME_OUTER,
    PAN_WEST,
    THEME_GLASS_ARPEGGIO_CHORDS,
    cents_to_midi,
    hall_bus,
    modern_master_bus,
    play_bass_trombone,
    play_breath_sample,
    play_bronze_bowl,
    play_cello,
    play_daf,
    play_eleventh_omen_cell,
    play_fluid_piano,
    play_fluid_piano_sustained,
    play_french_horn,
    play_glass_arpeggio,
    play_glass_stripped,
    play_guqin,
    play_kamancheh,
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
    ratio_to_midi,
    sidechain_bed_bus,
    to_midi,
)

# ---------------------------------------------------------------------------
# Pitch & Frequency Constants for Movement II (F# Minor / C Tritone Shadow)
# ---------------------------------------------------------------------------
FS1_HZ = 46.249
D1_SUB_HZ = 36.708
B1_SUB_HZ = 61.735
G1_SUB_HZ = 48.999
CS1_SUB_HZ = 34.648
C1_SUB_HZ = C1_HZ  # 32.703 Hz
A1_SUB_HZ = 55.000
E1_SUB_HZ = 41.203
GS1_SUB_HZ = 51.913

M_C2 = to_midi("C2")    # 36.0
M_CS2 = to_midi("C#2")  # 37.0
M_D2 = to_midi("D2")    # 38.0
M_E2 = to_midi("E2")    # 40.0
M_FS2 = to_midi("F#2")  # 42.0
M_G2 = to_midi("G2")    # 43.0
M_GS2 = to_midi("G#2")  # 44.0
M_A2 = to_midi("A2")    # 45.0
M_B2 = to_midi("B2")    # 47.0

M_C3 = to_midi("C3")    # 48.0
M_CS3 = to_midi("C#3")  # 49.0
M_D3 = to_midi("D3")    # 50.0
M_E3 = to_midi("E3")    # 52.0
M_F3 = to_midi("F3")    # 53.0
M_FS3 = to_midi("F#3")  # 54.0
M_G3 = to_midi("G3")    # 55.0
M_GS3 = to_midi("G#3")  # 56.0
M_A3 = to_midi("A3")    # 57.0
M_B3 = to_midi("B3")    # 59.0

M_C4 = to_midi("C4")    # 60.0
M_CS4 = to_midi("C#4")  # 61.0
M_D4 = to_midi("D4")    # 62.0
M_E4 = to_midi("E4")    # 64.0
M_F4 = to_midi("F4")    # 65.0
M_FS4 = to_midi("F#4")  # 66.0
M_G4 = to_midi("G4")    # 67.0
M_GS4 = to_midi("G#4")  # 68.0
M_A4 = to_midi("A4")    # 69.0
M_B4 = to_midi("B4")    # 71.0

M_C5 = to_midi("C5")    # 72.0
M_CS5 = to_midi("C#5")  # 73.0
M_D5 = to_midi("D5")    # 74.0
M_E5 = to_midi("E5")    # 76.0
M_F5 = to_midi("F5")    # 77.0
M_FS5 = to_midi("F#5")  # 78.0
M_A5 = to_midi("A5")    # 81.0
M_C6 = to_midi("C6")    # 84.0

# Microtonal & Just Intonation Inflections against the F#m / C Grid
M_ELEVENTH_C4 = ratio_to_midi(C4_HZ, 11, 8)     # 65.513 (359.73 Hz — sits inside the F4/F#4 crack)
M_A4_JI = cents_to_midi("A4", -14.0)            # 68.860 (pure minor 3rd 6/5 above F#4)
M_C5_SEPT = cents_to_midi("C5", -31.0)          # 71.690 (septimal 7/5 tritone above F#4)
M_D5_JI = cents_to_midi("D5", -12.0)            # 73.880 (just minor 6th above F#4)
M_G4_PHRYG = cents_to_midi("G4", -18.0)         # 66.820 (low Phrygian 2nd above F#4)

# Precomputed MIDI arpeggio bars (4 bars x 16 sixteenth-notes)
_ARP_BARS_MIDI = [
    [to_midi(n) for n in bar_tuple]
    for bar_tuple in THEME_GLASS_ARPEGGIO_CHORDS
]

# A-Part "Registral Surge" variant: same passacaglia, but the second half of every bar
# blooms up an octave (steps 10–14) before falling back — used on the 3rd consecutive
# A-cycle of Phase 1C (Bars 29–32) and on the climactic A-return (Bars 99–102) so the
# repeat intensifies instead of restating the cycle verbatim.
_ARP_BARS_A_SURGE_MIDI = [
    [p + (12.0 if 10 <= i <= 14 else 0.0) for i, p in enumerate(bar)]
    for bar in _ARP_BARS_MIDI
]

# Passacaglia 4-bar root progression: (sub_hz, cello_midi, viola_fifth_midi, upper_pedal_midi)
_PASSACAGLIA_ROOTS = [
    (FS1_HZ,    M_FS2, M_CS3, M_FS4),  # Bar 1: F#m(add9)
    (D1_SUB_HZ, M_D2,  M_A2,  M_FS4),  # Bar 2: Dmaj7(#11)
    (B1_SUB_HZ, M_B2,  M_FS3, M_D4),   # Bar 3: Bm9
    (G1_SUB_HZ, M_G2,  M_CS3, M_F4),   # Bar 4: C#7/G (tritone shadow)
]

# B-Part Cycle 1 (Bars 17–20): Departure & Descent into Shadow (Amaj7(add9) – Em9 – Cmaj7(#11) – G#m7(b5)/C#7(b9))
_THEME_GLASS_ARPEGGIO_B_CHORDS = [
    # Bar 17: Amaj7(add9) — luminous relative-major glass lift (A3-E4-G#4-B4-C#5 / F#4)
    ("A3",  "E4",  "G#4", "B4",  "C#5", "B4",  "G#4", "E4",
     "A3",  "E4",  "F#4", "B4",  "C#5", "B4",  "F#4", "E4"),
    # Bar 18: Em9 — modal Dorian/Aeolian prism (G#4 -> G4 inflection over E3-B3-D4-F#4)
    ("E3",  "B3",  "D4",  "F#4", "G#4", "F#4", "D4",  "B3",
     "E3",  "B3",  "D4",  "F#4", "G4",  "F#4", "D4",  "B3"),
    # Bar 19: Cmaj7(#11) — crystalline C-tritone counterweight (C3-G3-B3-E4/D4-F#4)
    ("C3",  "G3",  "B3",  "E4",  "F#4", "E4",  "B3",  "G3",
     "C3",  "G3",  "B3",  "D4",  "F#4", "D4",  "B3",  "G3"),
    # Bar 20: G#m7(b5) -> C#7(b9) — tension turnaround pulling into the B2 climb
    ("G#2", "D3",  "F#3", "B3",  "D4",  "F#4", "B3",  "F#3",
     "C#3", "G#3", "B3",  "D4",  "F4",  "D4",  "B3",  "G#3"),
]

_ARP_BARS_B_MIDI = [
    [to_midi(n) for n in bar_tuple]
    for bar_tuple in _THEME_GLASS_ARPEGGIO_B_CHORDS
]

# B-Part Cycle 1 roots (Bars 17–20): (sub_hz, cello_midi, viola_fifth_midi, upper_pedal_midi)
_PASSACAGLIA_ROOTS_B = [
    (A1_SUB_HZ,  M_A2,  M_E3, M_GS4),  # Bar 17: Amaj7(add9)
    (E1_SUB_HZ,  M_E2,  M_B2, M_G4),   # Bar 18: Em9
    (C1_SUB_HZ,  M_C2,  M_E3, M_FS4),  # Bar 19: Cmaj7(#11)
    (GS1_SUB_HZ, M_GS2, M_D3, M_F4),   # Bar 20: G#m7(b5) -> C#7(b9)
]

# A-Part Climax Cycle (Bars 33–36, 1:01.9): A-Part progression (F#m(add9) – Dmaj7(#11) – Bm9 – C#7/G)
# whose second half surges upward in register before fracturing into Bar 37's pp glass hush
_THEME_GLASS_ARPEGGIO_A_CLIMAX_CHORDS = [
    # Bar 33: F#m(add9) — driving tonic passacaglia with C5 tritone shadow surging to C#5
    ("F#3", "C#4", "F#4", "A4",  "C#5", "A4",  "F#4", "C#4",
     "F#3", "C#4", "F#4", "A4",  "C5",  "C#5", "A4",  "F#4"),
    # Bar 34: Dmaj7(#11) — luminous D3-A3-C#4-F#4-G#4 prism reaching up to B4 over G#4 (#11)
    ("D3",  "A3",  "C#4", "F#4", "A4",  "F#4", "C#4", "A3",
     "D3",  "A3",  "C#4", "F#4", "G#4", "B4",  "G#4", "F#4"),
    # Bar 35: Bm9 — aching B2-F#3-A3-D4-F#4 suspension peaking on B4 -> A4
    ("B2",  "F#3", "A3",  "D4",  "F#4", "B4",  "F#4", "D4",
     "B2",  "F#3", "A3",  "C#4", "F#4", "A4",  "F#4", "C#4"),
    # Bar 36: C#7/G — tritone-bass dominant turnaround surging to G#4 -> C#5 into Bar 37's F#5 glass hush
    ("G2",  "C#3", "F3",  "B3",  "C#4", "G#4", "F4",  "B3",
     "G2",  "C#3", "G#3", "B3",  "F4",  "C#5", "F4",  "B3"),
]

_ARP_BARS_A_CLIMAX_MIDI = [
    [to_midi(n) for n in bar_tuple]
    for bar_tuple in _THEME_GLASS_ARPEGGIO_A_CLIMAX_CHORDS
]

# B-Part Cycle 2 (Bars 91–94): Descending-Thirds Dorian/Phrygian Glass Mirror (Dmaj7(#11) – Bm9 – Gmaj7(#11) – Em9/C#7(b9))
_THEME_GLASS_ARPEGGIO_B2_CHORDS = [
    # Bar 91: Dmaj7(#11) — deceptive half-step bass lift from Bar 90's C#7(b9), inflecting A4 -> G#4 (#11)
    ("D3",  "A3",  "C#4", "F#4", "A4",  "F#4", "C#4", "A3",
     "D3",  "A3",  "C#4", "F#4", "G#4", "F#4", "C#4", "A3"),
    # Bar 92: Bm9 — descending minor third (D -> B), lyrical arch B4 -> A4 over D4 -> C#4 inner motion
    ("B2",  "F#3", "A3",  "D4",  "F#4", "B4",  "F#4", "D4",
     "B2",  "F#3", "A3",  "C#4", "F#4", "A4",  "F#4", "C#4"),
    # Bar 93: Gmaj7(#11) — descending major third (B -> G, Phrygian bII prism), inflecting A4 -> G4 against F#4
    ("G2",  "D3",  "A3",  "B3",  "F#4", "A4",  "F#4", "B3",
     "G2",  "D3",  "A3",  "B3",  "F#4", "G4",  "F#4", "B3"),
    # Bar 94: Em9 -> C#7(b9) — descending minor third (G -> E) pivoting into the octatonic C#7(b9) turnaround
    ("E3",  "B3",  "D4",  "F#4", "G4",  "F#4", "D4",  "B3",
     "C#3", "G#3", "B3",  "D4",  "F4",  "D4",  "B3",  "G#3"),
]

_ARP_BARS_B2_MIDI = [
    [to_midi(n) for n in bar_tuple]
    for bar_tuple in _THEME_GLASS_ARPEGGIO_B2_CHORDS
]

# B-Part Cycle 2 roots (Bars 91–94): descending-thirds bass (D -> B -> G -> E/C#)
_PASSACAGLIA_ROOTS_B2 = [
    (D1_SUB_HZ, M_D2, M_A2,  M_FS4),  # Bar 91: Dmaj7(#11)
    (B1_SUB_HZ, M_B2, M_FS3, M_D4),   # Bar 92: Bm9
    (G1_SUB_HZ, M_G2, M_D3,  M_FS4),  # Bar 93: Gmaj7(#11)
    (E1_SUB_HZ, M_E2, M_B2,  M_F4),   # Bar 94: Em9 -> C#7(b9)
]

# B-Part Cycle 3 (Bars 95–98): Tritone Abyss & Urgent Ascent Home (Cmaj7(#11) – Bm9 – Dmaj7(#11) – C#7(b9)/G)
_THEME_GLASS_ARPEGGIO_B3_CHORDS = [
    # Bar 95: Cmaj7(#11) — deceptive half-step plunge from C#1 into the 32.7 Hz C1 tritone abyss (peaks B4 -> A4)
    ("C3",  "G3",  "B3",  "E4",  "F#4", "B4",  "F#4", "E4",
     "C3",  "G3",  "B3",  "D4",  "F#4", "A4",  "F#4", "D4"),
    # Bar 96: Bm9 — dark minor pivot holding B-D-F#-A common tones while reaching to C#5 -> B4
    ("B2",  "F#3", "A3",  "D4",  "F#4", "C#5", "F#4", "D4",
     "B2",  "F#3", "A3",  "D4",  "F#4", "B4",  "F#4", "D4"),
    # Bar 97: Dmaj7(#11) — rising minor third (B -> D), luminous B4 -> G#4 (#11) tension
    ("D3",  "A3",  "C#4", "F#4", "B4",  "F#4", "C#4", "A3",
     "D3",  "A3",  "C#4", "F#4", "G#4", "F#4", "C#4", "A3"),
    # Bar 98: C#7(b9)/G -> C#7(b9) — tritone-bass dominant turnaround surging to C#5 into Bar 99 F#m(add9)
    ("G2",  "C#3", "F3",  "B3",  "D4",  "G#4", "D4",  "B3",
     "C#3", "G#3", "B3",  "D4",  "F4",  "C#5", "F4",  "D4"),
]

_ARP_BARS_B3_MIDI = [
    [to_midi(n) for n in bar_tuple]
    for bar_tuple in _THEME_GLASS_ARPEGGIO_B3_CHORDS
]

# B-Part Cycle 3 roots (Bars 95–98): C1 tritone plunge & ascent (C -> B -> D -> G/C#)
_PASSACAGLIA_ROOTS_B3 = [
    (C1_SUB_HZ, M_C2, M_G2,  M_FS4),  # Bar 95: Cmaj7(#11) (Tritone Abyss)
    (B1_SUB_HZ, M_B2, M_FS3, M_D4),   # Bar 96: Bm9
    (D1_SUB_HZ, M_D2, M_A2,  M_FS4),  # Bar 97: Dmaj7(#11)
    (G1_SUB_HZ, M_G2, M_CS3, M_F4),   # Bar 98: C#7(b9)/G -> C#1
]



# ---------------------------------------------------------------------------
# Close-Mic Acoustic & Crystalline Orchestration Wrappers
# ---------------------------------------------------------------------------
from palette import _dry_send_override, _sample_instrument_human, midi_to_hz, play_kamancheh_rebodied
from monochord import play, play_hz


def _play_real_glass_piano(
    note,
    dur: float = 0.28,
    amp: float = 0.14,
    brightness: float = 0.75,
    detune_cents: float = 0.0,
    pan: float = 0.0,
    **kwargs,
) -> None:
    """Concert-grand multisample piano (`samples/piano`) replacing dull `synth='piano'`.
    Centers and dries `<200 Hz` notes (`< MIDI 55`) while opening `4-14 kHz` hammer/string brilliance.
    """
    eff_dur = max(0.10, float(dur))
    cutoff_hz = min(15000.0, 9600.0 + 4800.0 * float(brightness))
    notes_list = list(note) if isinstance(note, (list, tuple)) else [note]
    min_m = min(float(to_midi(n)) for n in notes_list)
    eff_pan = float(pan) * 0.18 if min_m < 55.0 else max(-0.78, min(0.78, float(pan) * 0.82))
    vel = min(0.96, max(0.38, 0.48 + 0.42 * float(brightness)))
    send_lvl = 0.025 if min_m < 55.0 else 0.09
    with _dry_send_override(send_lvl):
        _sample_instrument_human(
            "piano",
            note,
            dur=eff_dur,
            amp=float(amp),
            pan=eff_pan,
            detune_cents=detune_cents,
            amp_scale=1.92,
            humanize_ms=9.0,
            amp_jitter=0.05,
            velocity=vel,
            attack=0.002,
            sustain=max(0.05, eff_dur * 0.45),
            release=max(0.20, eff_dur * 0.68),
            cutoff=cutoff_hz,
            loop=False,
        )


def _play_crystalline_glass_prism(
    note,
    dur: float = 0.45,
    amp: float = 0.08,
    strip_level: float = 0.85,
    pan: float = 0.0,
    **kwargs,
) -> None:
    """Genuine crystalline glass harmonics (`violin_harmonics`/`viola_harmonics` + delicate FM celesta bell)
    replacing `play_glass_stripped`'s near-sine `350-900 Hz` fundamental droplet.
    """
    m = float(to_midi(note))
    eff_dur = max(0.14, float(dur))
    eff_pan = max(-0.72, min(0.72, float(pan) * 0.72))
    harm_m = m + 12.0 if m < 64.0 else m
    folder = "violin_harmonics" if harm_m >= 67.0 else "viola_harmonics"
    with _dry_send_override(0.11):
        _sample_instrument_human(
            folder,
            harm_m,
            dur=eff_dur,
            amp=float(amp),
            pan=eff_pan,
            amp_scale=3.25,
            humanize_ms=8.0,
            amp_jitter=0.05,
            velocity=0.86,
            attack=min(0.014, eff_dur * 0.08),
            sustain=max(0.10, eff_dur * 0.56),
            release=max(0.32, eff_dur * 0.78),
            cutoff=15000.0,
            loop=False,
        )
        # Specular 4-12 kHz quartz bell transient (no 250-800 Hz body bloat)
        f_bell = float(midi_to_hz(harm_m))
        play_hz(
            f_bell,
            synth="fm",
            mod_ratio=3.0,
            mod_index=0.28 + 0.18 * (1.0 - float(strip_level)),
            mod_index_peak=1.55,
            mod_decay=min(0.09, eff_dur * 0.25),
            attack=0.002,
            decay=min(0.14, eff_dur * 0.35),
            sustain=max(0.02, eff_dur * 0.22),
            sustain_level=0.14,
            release=max(0.18, eff_dur * 0.45),
            cutoff=12800.0,
            amp=float(amp) * 0.34,
            pan=eff_pan * 0.85,
        )


def _play_real_piano_sustained(
    notes,
    dur: float = 3.4,
    amp: float = 0.09,
    pan: float = 0.0,
    **kwargs,
) -> None:
    """Open-voiced concert grand pedal + upper flageolet halo (eliminating 250-600 Hz cluster mud)."""
    chd = sorted(float(to_midi(n)) for n in (notes if isinstance(notes, (list, tuple)) else [notes]))
    low_m = chd[0]
    hi_notes = [n for n in chd[1:] if n >= 59.0]
    if not hi_notes:
        hi_notes = [chd[-1] + 12.0]
    # Dry, phase-centered bass root (<200 Hz mono anchor)
    with _dry_send_override(0.02):
        _sample_instrument_human(
            "piano",
            low_m,
            dur=dur,
            amp=float(amp) * 0.92,
            pan=0.0 if low_m < 55.0 else float(pan) * 0.35,
            amp_scale=1.90,
            humanize_ms=6.0,
            amp_jitter=0.04,
            velocity=0.76,
            attack=0.003,
            sustain=max(0.4, dur * 0.58),
            release=max(0.5, dur * 0.65),
            cutoff=11500.0,
            loop=False,
        )
    # Luminous upper chord tone(s) + whispered natural string harmonic resonance
    _play_real_glass_piano(hi_notes, dur=dur * 0.95, amp=float(amp) * 0.84, brightness=0.82, pan=float(pan) * 0.65)
    _play_crystalline_glass_prism(hi_notes[-1] + 12.0, dur=dur * 0.90, amp=float(amp) * 0.46, strip_level=0.86, pan=-float(pan) * 0.55)


def _play_pure_cello(note, dur: float = 1.8, amp: float = 0.16, pan: float = 0.0, vibrato: bool = True, **kwargs) -> None:
    """Pure multisampled Cello without synthetic formant-mud layer; centered & dry below 200 Hz."""
    m = float(to_midi(note[0][1] if isinstance(note, (list, tuple)) and isinstance(note[0], (list, tuple)) else note))
    eff_pan = float(pan) * 0.15 if m < 55.0 else float(pan) * 0.65
    send_lvl = 0.025 if m < 55.0 else 0.08
    with _dry_send_override(send_lvl):
        _sample_instrument_human(
            "cello",
            note,
            dur=dur,
            amp=amp,
            pan=eff_pan,
            amp_scale=1.84,
            humanize_ms=14.0,
            amp_jitter=0.07,
            attack=min(0.10, dur * 0.15),
            sustain=max(0.05, dur * 0.68),
            release=max(0.22, dur * 0.34),
            cutoff=10800.0,
            **kwargs,
        )


def _play_pure_viola(note, dur: float = 1.2, amp: float = 0.14, pan: float = 0.14, vibrato: bool = True, **kwargs) -> None:
    """Pure multisampled Viola with open 12 kHz bow rosin sheen and zero 250-800 Hz formant synth."""
    with _dry_send_override(0.09):
        _sample_instrument_human(
            "viola",
            note,
            dur=dur,
            amp=amp,
            pan=float(pan) * 0.78,
            amp_scale=1.92,
            humanize_ms=13.0,
            amp_jitter=0.07,
            attack=min(0.08, dur * 0.15),
            sustain=max(0.04, dur * 0.66),
            release=max(0.18, dur * 0.32),
            cutoff=12000.0,
            **kwargs,
        )


def _play_pure_violin(note, dur: float = 1.5, amp: float = 0.15, pan: float = -0.20, vibrato: bool = True, **kwargs) -> None:
    """Pure multisampled Violin with open 13.8 kHz bow sheen and zero synthetic formant mud."""
    with _dry_send_override(0.10):
        _sample_instrument_human(
            "violin",
            note,
            dur=dur,
            amp=amp,
            pan=float(pan) * 0.78,
            amp_scale=1.72,
            humanize_ms=13.0,
            amp_jitter=0.07,
            attack=min(0.07, dur * 0.14),
            sustain=max(0.04, dur * 0.68),
            release=max(0.20, dur * 0.35),
            cutoff=13800.0,
            **kwargs,
        )


def _play_pure_kamancheh(note, dur: float = 1.8, amp: float = 0.17, pan: float = -0.44, **kwargs) -> None:
    """Pure multisampled Kamancheh (`cutoff=13 kHz`, focused solo stage, zero 250-800 Hz formant synth)."""
    eff_pan = max(-0.56, min(0.56, float(pan) * 0.68))
    with _dry_send_override(0.10):
        _sample_instrument_human(
            "kamancheh",
            note,
            dur=dur,
            amp=amp,
            pan=eff_pan,
            amp_scale=2.02,
            humanize_ms=16.0,
            amp_jitter=0.08,
            attack=min(0.08, dur * 0.14),
            sustain=max(0.05, dur * 0.68),
            release=max(0.22, dur * 0.35),
            cutoff=13000.0,
            **kwargs,
        )


def _play_pure_kamancheh_04(note, dur: float = 1.8, amp: float = 0.17, pan: float = -0.44, **kwargs) -> None:
    """Rebodied Persian Kamancheh (`kamancheh_rebodied` + octave overtone sheen + post-slide tahrir)."""
    eff_pan = max(-0.56, min(0.56, float(pan) * 0.68))
    play_kamancheh_rebodied(note, dur=dur, amp=amp, pan=eff_pan, trim=1.096, dry_send=0.10, **kwargs)


def _play_pure_shakuhachi(note, dur: float = 1.8, amp: float = 0.16, pan: float = 0.44, **kwargs) -> None:
    """Pure multisampled Shakuhachi (`cutoff=12.8 kHz`, airy bamboo chiff, zero formant body mud)."""
    eff_pan = max(-0.56, min(0.56, float(pan) * 0.68))
    with _dry_send_override(0.10):
        _sample_instrument_human(
            "shakuhachi",
            note,
            dur=dur,
            amp=amp,
            pan=eff_pan,
            amp_scale=1.34,
            humanize_ms=16.0,
            amp_jitter=0.08,
            attack=min(0.09, dur * 0.15),
            sustain=max(0.05, dur * 0.66),
            release=max(0.24, dur * 0.36),
            cutoff=12800.0,
            **kwargs,
        )


def _play_pure_ney(note, dur: float = 1.8, amp: float = 0.16, pan: float = -0.34, **kwargs) -> None:
    """Pure multisampled reed Ney (`cutoff=12.8 kHz`, focused center-left image, zero formant mud)."""
    eff_pan = max(-0.52, min(0.52, float(pan) * 0.68))
    with _dry_send_override(0.10):
        _sample_instrument_human(
            "ney",
            note,
            dur=dur,
            amp=amp,
            pan=eff_pan,
            amp_scale=2.42,
            humanize_ms=16.0,
            amp_jitter=0.08,
            attack=min(0.08, dur * 0.14),
            sustain=max(0.05, dur * 0.66),
            release=max(0.22, dur * 0.34),
            cutoff=12800.0,
            **kwargs,
        )


def _play_pure_oud(note, dur: float = 1.1, amp: float = 0.15, pan: float = -0.44, **kwargs) -> None:
    """Pure multisampled Oud (`cutoff=13.5 kHz`, phase-centered & dry when `< MIDI 55`)."""
    m = float(to_midi(note))
    eff_pan = float(pan) * 0.14 if m < 55.0 else max(-0.54, min(0.54, float(pan) * 0.68))
    send_lvl = 0.025 if m < 55.0 else 0.08
    with _dry_send_override(send_lvl):
        _sample_instrument_human(
            "oud",
            note,
            dur=dur,
            amp=amp,
            pan=eff_pan,
            amp_scale=2.42,
            humanize_ms=13.0,
            amp_jitter=0.07,
            attack=0.004,
            sustain=max(0.06, dur * 0.46),
            release=max(0.22, dur * 0.56),
            cutoff=13500.0,
            loop=False,
            **kwargs,
        )


def _play_pure_guqin(note, dur: float = 1.2, amp: float = 0.15, pan: float = 0.44, **kwargs) -> None:
    """Pure multisampled silk-string Guqin (`cutoff=13.5 kHz`, phase-centered & dry when `< MIDI 55`)."""
    m = float(to_midi(note))
    eff_pan = float(pan) * 0.14 if m < 55.0 else max(-0.54, min(0.54, float(pan) * 0.68))
    send_lvl = 0.025 if m < 55.0 else 0.08
    with _dry_send_override(send_lvl):
        _sample_instrument_human(
            "guqin",
            note,
            dur=dur,
            amp=amp,
            pan=eff_pan,
            amp_scale=1.68,
            humanize_ms=13.0,
            amp_jitter=0.07,
            attack=0.005,
            sustain=max(0.08, dur * 0.50),
            release=max(0.26, dur * 0.60),
            cutoff=13500.0,
            loop=False,
            **kwargs,
        )


def _play_open_sheng_prism(notes, dur: float = 3.4, amp: float = 0.09, pan: float = 0.30, **kwargs) -> None:
    """Unclamped crystalline Sheng mouth-organ prism (`cutoff=12000 Hz` vs `palette.py`'s `2600 Hz` clamp),
    automatically lifting murky `< F#4` cluster voices into open upper-register reed fifths/octaves.
    """
    kwargs.pop("cutoff", None)
    raw_list = list(notes) if isinstance(notes, (list, tuple)) else [notes]
    open_notes = sorted({(float(to_midi(n)) + 12.0 if float(to_midi(n)) < 65.0 else float(to_midi(n))) for n in raw_list})
    eff_pan = max(-0.48, min(0.48, float(pan) * 0.75))
    with _dry_send_override(0.10):
        _sample_instrument_human(
            "sheng",
            open_notes,
            dur=dur,
            amp=amp,
            pan=eff_pan,
            amp_scale=0.80,
            humanize_ms=12.0,
            amp_jitter=0.06,
            attack=min(0.14, dur * 0.16),
            sustain=max(0.12, dur * 0.66),
            release=max(0.28, dur * 0.36),
            cutoff=12000.0,
            **kwargs,
        )

# ---------------------------------------------------------------------------
# Reusable Passacaglia & Hocket Helpers
# ---------------------------------------------------------------------------
def _play_glass_arpeggio_bars(
    instrument_fn,
    arp_bars: list[list[float]],
    transpose: float = 0.0,
    dur_scale: float = 1.0,
    amp: float = 0.16,
    pan: float = 0.0,
    shimmer_lvl: float = 0.0,
    shimmer_strip: float = 0.86,
    pan_spread: float = 0.08,
    **kwargs,
) -> None:
    """Plays a 4-bar (64 sixteenth-note) arpeggio cycle from `arp_bars` with optional glass shimmer."""
    idx = 0
    d = 0.25 * float(dur_scale)
    wave_pans = (-1.0, -0.35, 0.35, 1.0, 0.35, -0.35)
    for bar_idx, bar_notes in enumerate(arp_bars):
        for step_idx, pitch in enumerate(bar_notes):
            accent = 1.15 if (idx % 4 == 0) else (0.96 if (idx % 2 == 0) else 0.84)
            eff_pan = max(-0.95, min(0.95, float(pan) + pan_spread * wave_pans[idx % len(wave_pans)]))
            eff_pitch = float(pitch) + float(transpose)
            instrument_fn(
                eff_pitch,
                dur=d * 1.15,
                amp=float(amp) * accent,
                pan=eff_pan,
                **kwargs,
            )
            if shimmer_lvl > 0.0 and (
                (shimmer_lvl < 0.5 and step_idx in (4, 12))
                or (0.5 <= shimmer_lvl < 0.85 and step_idx % 4 == 2)
                or (shimmer_lvl >= 0.85 and step_idx in (2, 6, 10, 13, 14))
            ):
                play_glass_stripped(
                    eff_pitch + 12.0,
                    dur=d * 1.65,
                    amp=float(amp) * shimmer_lvl * 0.52,
                    strip_level=shimmer_strip,
                    pan=-eff_pan * 1.25 if abs(eff_pan) > 0.05 else (0.24 if (bar_idx + step_idx) % 2 == 0 else -0.24),
                )
            sleep(d)
            idx += 1


def _play_sub_passacaglia_cycle(
    sub_amp: float = 0.20,
    with_daf: bool = False,
    daf_amp: float = 0.12,
    daf_density: int = 2,
    with_taiko: bool = False,
    taiko_amp: float = 0.18,
    taiko_density: int = 2,
    tritone_plunge: bool = False,
    roots: list[tuple[float, float, float, float]] | None = None,
) -> None:
    """Plays one 4-bar (16.0-beat) sub-bass & percussive passacaglia cycle with progressive density."""
    eff_roots = _PASSACAGLIA_ROOTS if roots is None else roots
    is_b_roots = eff_roots is not _PASSACAGLIA_ROOTS
    for bar_idx, (sub_hz, _, _, _) in enumerate(eff_roots):
        eff_hz = C1_SUB_HZ if (tritone_plunge and not is_b_roots and bar_idx == 3) else sub_hz
        second_hz = (
            eff_hz
            if (eff_roots is _PASSACAGLIA_ROOTS_B2 and bar_idx == 3)
            else (CS1_SUB_HZ if bar_idx == 3 else (C1_SUB_HZ if (tritone_plunge and not is_b_roots and bar_idx == 0) else eff_hz))
        )
        # Beat 1 (2.0 beats)
        play_sub_weight(eff_hz, dur=1.85, amp=sub_amp)
        if with_taiko and (taiko_density >= 2 or bar_idx in (0, 3)):
            play_taiko(amp=taiko_amp * (1.08 if bar_idx in (0, 3) else 0.92), dur=1.1, pan=0.0)
        if with_daf:
            play_daf(amp=daf_amp, low=True, dur=0.65, pan=-0.28)
        sleep(1.5)
        if with_daf and (daf_density >= 2 or bar_idx == 3):
            play_daf(amp=daf_amp * 0.72, low=False, dur=0.40, pan=0.24)
        sleep(0.5)

        # Beat 3 (2.0 beats)
        play_sub_weight(second_hz, dur=1.75, amp=sub_amp * 0.92)
        if with_taiko and (
            (taiko_density >= 3 and (bar_idx in (1, 2, 3) or tritone_plunge))
            or (taiko_density == 2 and (bar_idx in (1, 3) or tritone_plunge))
            or (taiko_density == 1 and bar_idx == 3)
        ):
            play_taiko(amp=taiko_amp * 0.86, dur=0.95, pan=0.06)
        if with_daf:
            play_daf(amp=daf_amp * 0.88, low=(bar_idx % 2 == 0), dur=0.55, pan=-0.24)
        sleep(1.0)
        if with_daf and daf_density >= 2:
            play_daf(amp=daf_amp * 0.76, low=False, dur=0.40, pan=0.26)
        if with_taiko and taiko_density >= 3 and bar_idx == 3:
            play_taiko(amp=taiko_amp * 0.74, dur=0.70, pan=-0.08)
        sleep(1.0)


def _play_sul_pont_hocket_cycle(
    amp: float = 0.14,
    strip_lvl: float = 0.65,
    dense: bool = False,
    stage: int = 1,
    arp_bars: list[list[float]] | None = None,
    roots: list[tuple[float, float, float, float]] | None = None,
) -> None:
    """Plays one 4-bar (16.0-beat) interlocking sul ponticello string & pizzicato cycle.
    `stage=0` undresses the first cycle (Viola + Pizzicato with Violin & Cello emerging gradually);
    `stage=1` locks in the full 4-voice hocket + stripped glass;
    `stage=2` adds warm French Horn / Bass Trombone dovetail swells in the second half.
    """
    eff_arp = _ARP_BARS_MIDI if arp_bars is None else arp_bars
    eff_roots = _PASSACAGLIA_ROOTS if roots is None else roots
    for bar_idx, bar_notes in enumerate(eff_arp):
        _, vc_m, vla_m, _ = eff_roots[bar_idx]
        if stage >= 2 and bar_idx >= 2:
            play_french_horn(vla_m + 12.0, dur=3.4, amp=amp * (0.68 if bar_idx == 2 else 0.82), pan=-0.20)
            if bar_idx == 3:
                play_bass_trombone(vc_m, dur=3.4, amp=amp * 0.76, pan=0.20)
        # 8 eighth-note steps per bar (8 * 0.5 = 4.0 beats)
        for step8 in range(8):
            p_low = bar_notes[step8 * 2]
            p_hi = bar_notes[step8 * 2 + 1]
            if step8 % 2 == 0:
                play_viola(p_low, dur=0.42, amp=amp * 0.95, pan=0.18, vibrato=False, gritty=(stage >= 1 or bar_idx >= 2))
                if stage >= 1 or step8 in (0, 4) or bar_idx >= 2:
                    play_pizzicato(
                        p_hi,
                        body_name="violin" if step8 % 4 == 0 else "viola",
                        dur=0.36,
                        amp=amp * 0.85,
                        pan=-0.22,
                        snap=(step8 == 0),
                    )
            else:
                if stage >= 1 or step8 >= 3 or bar_idx >= 1:
                    play_violin(p_hi, dur=0.40, amp=amp * 0.92, pan=-0.22, vibrato=False, gritty=(stage >= 1))
                if dense and (stage >= 2 or step8 in (3, 7)):
                    play_glass_stripped(p_low + 12.0, dur=0.38, amp=amp * 0.58, strip_level=strip_lvl, pan=0.25)
            if step8 == 0 or (step8 == 4 and (stage >= 1 or bar_idx >= 2)):
                play_cello(vc_m, dur=1.8, amp=amp * 1.04, pan=0.12, vibrato=False, gritty=(stage >= 1))
            sleep(0.5)


def _play_doppler_hocket_cycle(
    amp: float = 0.14,
    transpose_oct: float = 0.0,
    stage: int = 1,
    crescendo_step: float = 0.0,
) -> None:
    """Hard-panned stereo Doppler hockets (L=-0.85 <-> R=+0.85) across 16.0 beats (4 bars) with stage evolution."""
    doppler_pans = (-0.85, 0.85, -0.68, 0.68, -0.85, 0.85, -0.52, 0.52)
    pan_scale = 0.72 if stage == 0 else (0.88 if stage == 1 else 1.0)
    bright = 0.72 if stage == 0 else (0.77 if stage == 1 else 0.82)
    for bar_idx, bar_notes in enumerate(_ARP_BARS_MIDI):
        bar_amp = amp + crescendo_step * bar_idx
        bar_oct = (
            12.0
            if (stage == 3 and bar_idx in (1, 3))
            else transpose_oct
        )
        for idx, p_midi in enumerate(bar_notes):
            raw_pan = doppler_pans[idx % len(doppler_pans)] * pan_scale
            vel = 1.14 if idx % 4 == 0 else (0.94 if idx % 2 == 0 else 0.78)
            step_oct = 12.0 if (stage >= 2 and idx in (4, 6, 12, 14)) else 0.0
            pitch = p_midi + bar_oct + step_oct
            pan_pos = raw_pan * 0.22 if pitch < 56.0 else raw_pan
            if idx % 2 == 0:
                play_fluid_piano(pitch, dur=0.22, amp=bar_amp * vel, brightness=bright, pan=pan_pos)
                if (stage == 0 and idx in (0, 8)) or (stage == 1 and idx % 4 == 0) or (stage >= 2 and idx % 4 in (0, 2)):
                    pizz_pitch = pitch + (12.0 if stage >= 2 else 0.0)
                    play_pizzicato(
                        pizz_pitch,
                        body_name="violin" if (stage >= 2 or idx % 4 == 0) else "viola",
                        dur=0.20,
                        amp=bar_amp * (0.86 if idx % 4 == 0 else 0.72),
                        pan=-raw_pan * (0.22 if pizz_pitch < 56.0 else 1.0),
                        snap=(idx % 4 == 0),
                    )
            else:
                shimmer_oct = (24.0 if idx % 4 == 3 else 12.0) if stage >= 2 else 0.0
                sh_pitch = pitch + shimmer_oct
                play_glass_stripped(
                    sh_pitch,
                    dur=0.22,
                    amp=bar_amp * vel * (0.78 if shimmer_oct == 0.0 else 0.68),
                    strip_level=0.80 if stage == 0 else (0.86 if stage == 1 else 0.92),
                    pan=raw_pan * (0.22 if sh_pitch < 56.0 else 1.0),
                )
            sleep(0.25)


# ---------------------------------------------------------------------------
# Section 1: cold_arpeggio_engine (0:00–1:21.3 = 81.29s, 168.0 beats = 42 bars @ 124 BPM)
# ---------------------------------------------------------------------------
def compose_section_1() -> None:
    """Section 1 (168.0 beats = 42 bars @ 124 BPM = 81.290s):
    - Phase 1A (Bars 1–8, 32.0b, pp -> mp): Intimate glass-piano & stripped-glass
      arpeggio awakening over deep mono play_sub_weight roots and close-mic breath.
    - Phase 1B (Bars 9–20, 48.0b, mp -> mf): Close-mic sul ponticello Viola, Violin,
      Cello, and Guqin harmonics lock into the 16th-note passacaglia engine; on Bar 17
      (0:31.0, cyc 2) the progression lifts into the B-Part (Amaj7 – Em9 – Cmaj7#11 – G#m7b5/C#7b9).
    - Phase 1C (Bars 21–36, 64.0b, mf -> f): Full Neon Passacaglia propulsion with
      Taiko/Daf heartbeat, Bass Trombone/Cello pedal foundations, and Oud/Guqin counter-lines;
      returns to F#m – Dmaj7 – Bm9 – C#7/G across Bars 21–36 (cyc 0–3), surging into the
      heightened A-Part climax (F#m – Dmaj7 – Bm9 – C#7/G) at Bar 33 (1:01.9, cyc 3).
    - Phase 1D (Bars 37–42, 24.0b, pp hush -> pickup): Sudden architectural glass hush
      with a single 3-note play_eleventh_omen_cell flash on Shakuhachi before Section 2.
    """
    with section("cold_arpeggio_engine", beats=168.0):
        use_bpm(124)

        @in_thread
        def s1_glass_piano_engine() -> None:
            # Phase 1A (32.0b = 2 cycles of 4 bars): Intimate glass piano + stripped shimmer (pp -> mp)
            # Cycle 0 is undressed pure piano; Cycle 1 adds delicate stripped-glass upper droplets
            for cyc in range(2):
                p_amp = 0.072 + 0.026 * cyc
                _play_glass_arpeggio_bars(
                    play_fluid_piano,
                    _ARP_BARS_MIDI,
                    transpose=0.0,
                    amp=p_amp,
                    pan=-0.14 if cyc == 0 else 0.14,
                    shimmer_lvl=0.0 if cyc == 0 else 0.38,
                    shimmer_strip=0.90,
                    pan_spread=0.06 + 0.04 * cyc,
                    brightness=0.62 + 0.06 * cyc,
                )

            # Phase 1B (48.0b = 3 cycles): Fluid Piano arpeggio engine (mp -> mf; cyc 2 enters B-Part)
            for cyc in range(3):
                p_amp = 0.112 + 0.016 * cyc
                active_bars = _ARP_BARS_B_MIDI if cyc == 2 else _ARP_BARS_MIDI
                if cyc == 2:
                    # Luminous sustained actuator pedal on B-Part downbeat (Amaj7 lift)
                    play_fluid_piano_sustained([M_A2, M_E3, M_CS4], dur=3.6, amp=0.065, pan=PAN_WEST)
                _play_glass_arpeggio_bars(
                    play_fluid_piano,
                    active_bars,
                    transpose=0.0,
                    amp=p_amp,
                    pan=-0.08 if cyc == 0 else (0.08 if cyc == 1 else PAN_WEST),
                    shimmer_lvl=0.25 if cyc == 0 else (0.55 if cyc == 1 else 0.72),
                    shimmer_strip=0.86 - 0.04 * cyc,
                    pan_spread=0.10 + 0.03 * cyc,
                    brightness=0.68 + 0.03 * cyc,
                )

            # Phase 1C (64.0b = 4 cycles): Full driving glass arpeggio engine (cyc 1-2 open to A-Surge; cyc 3 enters A-Part climax)
            for cyc in range(4):
                p_amp = 0.144 + 0.008 * cyc
                pan_pos = -0.12 if cyc % 2 == 0 else 0.12
                active_bars = (
                    _ARP_BARS_A_CLIMAX_MIDI
                    if cyc == 3
                    else (_ARP_BARS_A_SURGE_MIDI if cyc >= 1 else _ARP_BARS_MIDI)
                )
                if cyc == 0:
                    _play_real_piano_sustained([M_FS2, M_FS4], dur=3.2, amp=0.058, pan=-pan_pos)
                elif cyc >= 2:
                    # Open-voiced bass + upper octave prism (clearing 250-600 Hz C#3/F#3/A3 cluster mud off the Solo Cello)
                    root_chd = [M_FS2, M_A4, M_CS5] if cyc == 3 else [M_FS2, M_FS4, M_A4]
                    _play_real_piano_sustained(root_chd, dur=3.5, amp=0.068 + 0.012 * (cyc - 2), pan=-pan_pos)
                _play_glass_arpeggio_bars(
                    play_fluid_piano,
                    active_bars,
                    transpose=0.0,
                    amp=p_amp,
                    pan=pan_pos,
                    shimmer_lvl=0.38 if cyc == 0 else (0.62 if cyc == 1 else (0.82 if cyc == 2 else 0.94)),
                    shimmer_strip=0.82 if cyc < 2 else 0.76,
                    pan_spread=0.12 + 0.02 * cyc,
                    brightness=0.73 + 0.02 * cyc,
                )

            # Phase 1D (23.5b = 6 bars): Sparse crystalline droplets in Bars 37–40 (16.0b) + 2-bar crescendoing 16th-note pickup (7.5b)
            for bar_idx in range(4):
                notes = _ARP_BARS_MIDI[bar_idx]
                play_glass_stripped(notes[0] + 12.0, dur=1.8, amp=0.044, strip_level=0.94, pan=-0.38 if bar_idx % 2 == 0 else 0.38)
                sleep(1.5)
                play_fluid_piano(notes[4] + 12.0, dur=0.85, amp=0.042, brightness=0.76, pan=0.32 if bar_idx % 2 == 0 else -0.32)
                sleep(1.25)
                play_glass_stripped(notes[12] + 12.0, dur=0.95, amp=0.038, strip_level=0.96, pan=-0.24 if bar_idx % 2 == 0 else 0.24)
                sleep(1.25)
            # Final 7.5 beats (Bars 41–42): Continuous crescendoing 16th-note arpeggio pickup driving into Section 2
            for idx, pitch in enumerate(_ARP_BARS_MIDI[0]):
                step_amp = 0.068 + 0.002 * idx
                play_fluid_piano(pitch, dur=0.28, amp=step_amp, brightness=0.68 + 0.004 * idx, pan=-0.22 + 0.015 * idx)
                sleep(0.25)
            play_fluid_piano_sustained([M_FS3, M_CS4, M_FS4, M_C5], dur=3.2, amp=0.115, pan=PAN_WEST)
            for idx, pitch in enumerate(_ARP_BARS_MIDI[3][:14]):
                step_amp = 0.100 + 0.0024 * idx
                play_fluid_piano(pitch, dur=0.28, amp=step_amp, brightness=0.74 + 0.005 * idx, pan=0.18 if idx % 2 == 0 else -0.18)
                if idx >= 6 and idx % 2 == 0:
                    play_glass_stripped(pitch + 12.0, dur=0.32, amp=step_amp * 0.48, strip_level=0.88, pan=-0.36 if idx % 4 == 0 else 0.36)
                sleep(0.25)

        @in_thread
        def s1_sub_and_percussion() -> None:
            # Phase 1A (32.0b): Deep mono sub-weight pulse + close-mic breath chiff (pp -> mp)
            for cyc in range(2):
                play_breath_sample(
                    "in" if cyc == 0 else "out",
                    dur=2.0,
                    amp=0.045,
                    pan=PAN_ME_OUTER if cyc == 0 else PAN_EAST_OUTER,
                )
                _play_sub_passacaglia_cycle(
                    sub_amp=0.105 + 0.035 * cyc,
                    with_daf=(cyc == 1),
                    daf_amp=0.065,
                    daf_density=1,
                    with_taiko=False,
                )

            # Phase 1B (48.0b): Sub-bass passacaglia + progressive Daf pulse (mp -> mf; cyc 2 enters B-Part)
            for cyc in range(3):
                _play_sub_passacaglia_cycle(
                    sub_amp=0.165 + 0.022 * cyc,
                    with_daf=True,
                    daf_amp=0.095 + 0.018 * cyc,
                    daf_density=1 if cyc == 0 else 2,
                    with_taiko=(cyc == 2),
                    taiko_amp=0.125,
                    taiko_density=1,
                    roots=_PASSACAGLIA_ROOTS_B if cyc == 2 else _PASSACAGLIA_ROOTS,
                )

            # Phase 1C (64.0b): 4-stage sub-bass + Taiko & Daf architectural build (cyc 3 enters A-Part climax)
            for cyc in range(4):
                _play_sub_passacaglia_cycle(
                    sub_amp=0.22 + 0.015 * cyc,
                    with_daf=True,
                    daf_amp=0.135 + 0.010 * cyc,
                    daf_density=2,
                    with_taiko=True,
                    taiko_amp=0.155 + 0.016 * cyc,
                    taiko_density=1 if cyc == 0 else (2 if cyc <= 2 else 3),
                    tritone_plunge=(cyc >= 2),
                    roots=_PASSACAGLIA_ROOTS,
                )

            # Phase 1D (23.5b): Tense pp sub shadow (16b) + accelerating Taiko/Daf pickup (7.5b)
            play_breath_sample("out", dur=2.4, amp=0.05, pan=PAN_ME_OUTER)
            play_sub_weight(FS1_HZ, dur=3.5, amp=0.08)
            sleep(8.0)
            play_sub_weight(C1_SUB_HZ, dur=3.5, amp=0.09)
            sleep(8.0)
            # Bars 41–42 (7.5b): Accelerating pickup pulse into Section 2
            play_sub_weight(FS1_HZ, dur=2.2, amp=0.135)
            play_daf(amp=0.085, low=True, dur=0.6, pan=-0.25)
            sleep(2.5)
            play_daf(amp=0.095, low=False, dur=0.45, pan=0.24)
            sleep(1.5)
            play_sub_weight(CS1_SUB_HZ, dur=2.8, amp=0.195)
            play_taiko(amp=0.155, dur=1.2, pan=0.0)
            play_daf(amp=0.120, low=True, dur=0.6, pan=-0.25)
            sleep(1.5)
            play_daf(amp=0.132, low=False, dur=0.45, pan=0.25)
            sleep(1.0)
            play_taiko(amp=0.175, dur=0.95, pan=0.06)
            play_daf(amp=0.145, low=True, dur=0.50, pan=-0.25)
            sleep(1.0)

        @in_thread
        def s1_sul_pont_strings_and_brass() -> None:
            # Phase 1A (32.0b): Sparse icy pizzicato & natural harmonics (cyc=0) -> awakening bowed & 8th-note bridge (cyc=1)
            for cyc in range(2):
                for bar_idx in range(4):
                    _, root_m, vla_m, top_m = _PASSACAGLIA_ROOTS[bar_idx]
                    p_amp = 0.068 + 0.022 * cyc
                    play_pizzicato(root_m if cyc == 1 else root_m + 12.0, body_name="cello", dur=0.6, amp=p_amp, pan=0.14)
                    if cyc == 0:
                        if bar_idx % 2 == 1:
                            play_glass_stripped(top_m, dur=2.4, amp=0.055, strip_level=0.84, pan=-0.20)
                        sleep(4.0)
                    else:
                        # Cycle 1 (Bars 5–8): Add answering viola pizzicato, sul ponticello breath, and Bar 8 8th-note bridge into Phase 1B
                        if bar_idx >= 1:
                            play_viola(vla_m + 12.0, dur=2.6, amp=p_amp * 0.82, pan=0.18, vibrato=False, gritty=False)
                        sleep(2.0)
                        play_pizzicato(vla_m + 12.0, body_name="viola", dur=0.45, amp=p_amp * 0.85, pan=-0.18)
                        if bar_idx % 2 == 1:
                            play_glass_stripped(top_m, dur=1.8, amp=0.068, strip_level=0.78, pan=-0.20)
                        if bar_idx == 3:
                            # Bar 8 Beats 3–4: 8th-note hocket pickup smoothly launching Phase 1B
                            bar4_notes = _ARP_BARS_MIDI[3]
                            for s_idx in range(4):
                                play_violin(
                                    bar4_notes[8 + s_idx * 2],
                                    dur=0.38,
                                    amp=0.078 + 0.008 * s_idx,
                                    pan=-0.22,
                                    vibrato=False,
                                    gritty=False,
                                )
                                sleep(0.5)
                        else:
                            sleep(2.0)

            # Phase 1B (48.0b): Interlocking sul ponticello Viola, Violin, Cello & Pizzicato (cyc 2 enters B-Part + brass dovetail)
            for cyc in range(3):
                _play_sul_pont_hocket_cycle(
                    amp=0.108 + 0.018 * cyc,
                    strip_lvl=0.72 - 0.04 * cyc,
                    dense=(cyc >= 1),
                    stage=cyc,
                    arp_bars=_ARP_BARS_B_MIDI if cyc == 2 else _ARP_BARS_MIDI,
                    roots=_PASSACAGLIA_ROOTS_B if cyc == 2 else _PASSACAGLIA_ROOTS,
                )

            # Phase 1C (64.0b): Pure-acoustic Solo Cello spotlight + tiered octave registers & Violin flageolet crown
            for cyc in range(4):
                s_amp = 0.142 + 0.010 * cyc
                active_roots = _PASSACAGLIA_ROOTS
                active_arp = (
                    _ARP_BARS_A_CLIMAX_MIDI
                    if cyc == 3
                    else (_ARP_BARS_A_SURGE_MIDI if cyc >= 1 else _ARP_BARS_MIDI)
                )
                for bar_idx in range(4):
                    _, vc_m, vla_m, vn_m = active_roots[bar_idx]
                    # Accepted Solo Cello counter-melody preserved 100% on pure centered wood (zero 250-800 Hz formant synth)
                    _play_pure_cello(vc_m, dur=1.9, amp=s_amp * 1.12, pan=0.02, vibrato=True)
                    # Dry, centered Bass Trombone marcato pillar (1.10b on Bars 1 & 4 only, clearing Beat-2/3 tenor mud)
                    if bar_idx in (0, 3):
                        with _dry_send_override(0.025):
                            play_bass_trombone(vc_m, dur=1.10, amp=s_amp * (0.66 if cyc == 0 else 0.74), pan=0.02)
                    # Soaring Octave-5 pure Violin cantabile + natural string harmonic crown on Cycles 2-3
                    if cyc >= 1 or bar_idx >= 2:
                        vn_pitch = (
                            (M_A5 if bar_idx == 1 else (M_FS5 if bar_idx in (0, 2) else M_CS5))
                            if cyc == 3
                            else (M_C5 if (bar_idx == 3 and cyc == 2) else vn_m + 12.0)
                        )
                        _play_pure_violin(
                            vn_pitch,
                            dur=3.5,
                            amp=s_amp * (0.82 if cyc == 0 else 0.92),
                            pan=-0.22,
                            vibrato=True,
                        )
                        if cyc >= 2:
                            _play_crystalline_glass_prism(
                                vn_pitch + (12.0 if vn_pitch <= M_FS5 else 0.0),
                                dur=3.1,
                                amp=s_amp * 0.38,
                                strip_level=0.84,
                                pan=0.24,
                            )
                    for step8 in range(8):
                        # Punctuate French Horn only on turnaround Bars 2 & 4 (1.50b), freeing 250-550 Hz for Solo Cello
                        if step8 == 2 and ((cyc == 0 and bar_idx == 3) or (cyc >= 1 and bar_idx in (1, 3))):
                            play_french_horn(vla_m + 12.0, dur=1.50, amp=s_amp * 0.66, pan=-0.16)
                        # Singing Solo Cello fifth/octave tenor answer on Beat 3 (step8 == 4)
                        if step8 == 4:
                            vc_ans = vc_m + (7.0 if bar_idx in (0, 2) else 12.0)
                            _play_pure_cello(vc_ans, dur=1.8, amp=s_amp * 0.98, pan=0.04, vibrato=True)
                        p_note = active_arp[bar_idx][step8 * 2 + 1]
                        if step8 == 0 or (cyc >= 2 and step8 == 4):
                            # Concise slurred pure Viola sigh on Beat 1 (and Beat 3 in cyc >= 2), removing 6-eighth mid-band clutter
                            v_targ = active_arp[bar_idx][step8 * 2 + 2] if abs(active_arp[bar_idx][step8 * 2 + 2] - p_note) <= 2.5 else None
                            _play_pure_viola(
                                p_note + (12.0 if p_note < M_C4 else 0.0),
                                dur=0.62,
                                amp=s_amp * 0.78,
                                pan=0.16,
                                vibrato=True,
                                target_note=(v_targ + (12.0 if p_note < M_C4 else 0.0)) if v_targ else None,
                                slide_dur=0.38 if v_targ else None,
                            )
                        if cyc >= 2 and step8 in (1, 5):
                            # Cycles 2-3: Upper-octave Violin inner hocket on Beats 1.5 and 3.5 (lifted above Cello tenor)
                            vn_hk = active_arp[bar_idx][step8 * 2]
                            _play_pure_violin(
                                vn_hk + (12.0 if vn_hk < M_FS4 else 0.0),
                                dur=0.40,
                                amp=s_amp * 0.68,
                                pan=-0.16,
                                vibrato=True,
                            )
                        if step8 in (0, 4):
                            pizz_n = active_arp[bar_idx][step8 * 2]
                            play_pizzicato(
                                pizz_n + (12.0 if step8 == 4 and pizz_n < M_D4 else 0.0),
                                body_name="violin" if step8 == 4 else "viola",
                                dur=0.34,
                                amp=s_amp * 0.78,
                                pan=0.10 if step8 == 0 else -0.14,
                                snap=(step8 == 0 and bar_idx % 2 == 0),
                            )
                        sleep(0.5)

            # Phase 1D (23.5b): Whispered natural harmonics & warm sul tasto C-tritone shadow -> dovetail into Section 2
            play_natural_harmonic(D2_HZ, node_n=5, dur=5.5, amp=0.06, pan=PAN_EAST_INNER)
            sleep(8.0)
            play_viola(M_C4, dur=5.0, amp=0.056, pan=0.16, vibrato=True, gritty=False)
            sleep(8.0)
            play_cello(M_FS2, dur=3.6, amp=0.092, pan=0.12, vibrato=True, gritty=False)
            play_violin(M_C5, dur=3.5, amp=0.088, pan=-0.20, vibrato=True, target_note=M_CS5, slide_dur=2.4, gritty=False)
            sleep(4.0)
            # Final 3.5b of Bar 42: Sheng, Cello & Viola swell anticipating Section 2's sliced Sheng & Kamancheh entry
            play_sheng([M_FS4, M_A4, M_CS5], dur=3.2, amp=0.062, pan=PAN_EAST_INNER)
            play_cello(M_CS3, dur=3.2, amp=0.088, pan=0.10, vibrato=True, gritty=False)
            play_viola(M_F4, dur=3.2, amp=0.084, pan=-0.18, vibrato=True, target_note=M_FS4, slide_dur=2.2, gritty=False)
            sleep(3.5)

        @in_thread
        def s1_guqin_oud_and_omen() -> None:
            # Phase 1A (32.0b): Undressed Guqin silk-string plucks (cyc=0) -> adding harmonics & first Oud whisper (cyc=1)
            for cyc in range(2):
                for bar_idx in range(4):
                    root_m = _PASSACAGLIA_ROOTS[bar_idx][1] + 12.0
                    g_amp = 0.075 + 0.022 * cyc
                    play_guqin(root_m, dur=2.8, amp=g_amp, pan=PAN_EAST_OUTER)
                    sleep(2.0)
                    if cyc == 0:
                        if bar_idx % 2 == 1:
                            play_natural_harmonic(D2_HZ, node_n=4 + bar_idx, dur=1.8, amp=0.058, pan=PAN_EAST_INNER)
                        sleep(2.0)
                    else:
                        play_natural_harmonic(D2_HZ, node_n=4 + bar_idx, dur=1.6, amp=0.064, pan=PAN_EAST_INNER)
                        sleep(1.0)
                        if bar_idx >= 1:
                            # Introduce soft Oud pickup on Beat 4 of Bars 6–8 to foreshadow Phase 1B
                            play_oud(_ARP_BARS_MIDI[bar_idx][12], dur=0.95, amp=g_amp * 0.78, pan=PAN_ME_OUTER, gritty=False)
                        sleep(1.0)

            # Phase 1B (48.0b): Evolving Guqin & Oud counter-arpeggios (cyc=0 sparse -> cyc=1 ornamented -> cyc=2 B-Part with Sheng breath)
            for cyc in range(3):
                g_amp = 0.115 + 0.016 * cyc
                active_arp = _ARP_BARS_B_MIDI if cyc == 2 else _ARP_BARS_MIDI
                for bar_idx in range(4):
                    notes = active_arp[bar_idx]
                    if cyc == 2 and bar_idx >= 2:
                        # Subtle Sheng chord halo in Bars 19–20 dovetailing into Phase 1C
                        play_sheng([notes[0] + 12.0, notes[3]], dur=3.4, amp=g_amp * 0.42, pan=PAN_EAST_INNER)
                    play_guqin(notes[0], dur=1.4, amp=g_amp, pan=PAN_EAST_OUTER, gritty=(cyc >= 1))
                    sleep(1.5)
                    play_oud(
                        notes[6],
                        dur=1.3,
                        amp=g_amp * 0.92,
                        pan=PAN_ME_OUTER,
                        target_note=notes[8] if (cyc >= 1 and bar_idx % 2 == 1) else None,
                        gritty=(cyc >= 1),
                    )
                    sleep(1.5)
                    if cyc == 0:
                        if bar_idx % 2 == 1:
                            play_guqin(notes[12], dur=0.9, amp=g_amp * 0.90, pan=PAN_EAST_OUTER)
                        sleep(1.0)
                    elif cyc == 1:
                        play_guqin(notes[12], dur=0.9, amp=g_amp * 0.95, pan=PAN_EAST_OUTER, gritty=True)
                        sleep(0.5)
                        if bar_idx % 2 == 1:
                            play_oud(notes[14], dur=0.45, amp=g_amp * 0.78, pan=PAN_ME_OUTER, gritty=True)
                        sleep(0.5)
                    else:
                        play_guqin(notes[12], dur=0.9, amp=g_amp * 0.95, pan=PAN_EAST_OUTER, gritty=True)
                        sleep(0.5)
                        play_oud(notes[14], dur=0.45, amp=g_amp * 0.84, pan=PAN_ME_OUTER, gritty=True)
                        sleep(0.5)

            # Phase 1C (64.0b): Upper-octave pure silk/gut Guqin & Oud filigree + open 12 kHz Sheng prism
            for cyc in range(4):
                g_amp = 0.142 + 0.010 * cyc
                active_arp = (
                    _ARP_BARS_A_CLIMAX_MIDI
                    if cyc == 3
                    else (_ARP_BARS_A_SURGE_MIDI if cyc >= 1 else _ARP_BARS_MIDI)
                )
                for bar_idx in range(4):
                    notes = active_arp[bar_idx]
                    if (cyc == 1 and bar_idx in (0, 2)) or (cyc >= 2):
                        sh_chd = [notes[0] + 12.0, notes[3] + 12.0] if cyc < 3 else [notes[0] + 12.0, notes[3] + 12.0, notes[4] + 12.0]
                        _play_open_sheng_prism(sh_chd, dur=3.3, amp=g_amp * (0.50 if cyc == 1 else 0.58), pan=PAN_EAST_INNER)
                    if cyc == 2 and bar_idx == 3:
                        _play_pure_ney(M_F4 + 12.0, dur=1.8, amp=g_amp * 0.60, pan=PAN_ME_INNER, target_note=M_E4 + 12.0, slide_dur=1.1)
                    elif cyc == 3 and bar_idx == 3:
                        _play_pure_shakuhachi(M_F4 + 12.0, dur=2.6, amp=g_amp * 0.64, pan=PAN_EAST_INNER, target_note=M_FS4 + 12.0, slide_dur=1.6)
                    if cyc == 0:
                        # Cycle 0 (Bars 21-24): Lift plucked filigree into Octave 4-5 above the Solo Cello
                        g_n0 = notes[0] + (12.0 if notes[0] < M_FS4 else 0.0)
                        o_n6 = notes[6] + (12.0 if notes[6] < M_FS4 else 0.0)
                        o_t5 = (notes[5] + (12.0 if notes[6] < M_FS4 else 0.0)) if abs(notes[5] - notes[6]) <= 2.5 else None
                        g_n12 = notes[12] + (12.0 if notes[12] < M_FS4 else 0.0)
                        _play_pure_guqin(g_n0, dur=1.35, amp=g_amp * 0.94, pan=PAN_EAST_OUTER)
                        sleep(1.5)
                        _play_pure_oud(o_n6, dur=1.30, amp=g_amp * 0.88, pan=PAN_ME_OUTER, target_note=o_t5, slide_dur=0.65 if o_t5 else None)
                        sleep(1.5)
                        _play_pure_guqin(g_n12, dur=0.90, amp=g_amp * 0.90, pan=PAN_EAST_OUTER)
                        sleep(1.0)
                    elif cyc == 1:
                        for q in range(4):
                            raw_p = notes[q * 4 + (2 if q % 2 == 1 else 0)]
                            n_pick = raw_p + (12.0 if raw_p < M_FS4 else 0.0)
                            if q % 2 == 0:
                                _play_pure_guqin(n_pick, dur=0.9, amp=g_amp * 0.94, pan=PAN_EAST_OUTER)
                            else:
                                _play_pure_oud(n_pick, dur=0.9, amp=g_amp * 0.90, pan=PAN_ME_OUTER)
                            sleep(1.0)
                    else:
                        g_n0 = notes[0] + (12.0 if notes[0] < M_FS4 else 0.0)
                        o_n6 = notes[6] + (12.0 if notes[6] < M_FS4 else 0.0)
                        _play_pure_guqin(g_n0, dur=0.9, amp=g_amp * 0.94, pan=PAN_EAST_OUTER)
                        sleep(1.0)
                        _play_pure_oud(o_n6, dur=0.9, amp=g_amp * 0.90, pan=PAN_ME_OUTER)
                        sleep(1.0)
                        if cyc == 2 and bar_idx == 3:
                            _play_pure_ney(M_D5, dur=1.6, amp=g_amp * 0.58, pan=PAN_ME_INNER, target_note=M_CS5, slide_dur=1.0)
                        for e_step in range(4):
                            raw_e = notes[8 + e_step * 2 + (1 if cyc == 3 and e_step >= 2 else 0)]
                            e_pitch = raw_e + (12.0 if raw_e < M_FS4 else 0.0)
                            if e_step % 2 == 0:
                                _play_pure_guqin(e_pitch, dur=0.46, amp=g_amp * 0.88, pan=PAN_EAST_OUTER)
                            else:
                                _play_pure_oud(e_pitch, dur=0.46, amp=g_amp * 0.84, pan=PAN_ME_OUTER)
                            sleep(0.5)

            # Phase 1D (23.5b): Clear 3-note 11th-Harmonic Omen Cell on Shakuhachi (6.0b) + 2-step Kamancheh pickup
            sleep(4.0)
            play_eleventh_omen_cell(
                play_shakuhachi,
                transpose=6.0,  # Centered on F#4 (C5+ -> C#5 -> F#4)
                dur_scale=1.0,
                amp=0.096,
                pan=PAN_EAST_OUTER,
            )
            play_bronze_bowl(M_FS4, dur=5.0, amp=0.068, pan=PAN_EAST_INNER)
            sleep(6.0)
            play_guqin(M_C4, dur=3.2, amp=0.092, pan=PAN_EAST_OUTER, gritty=False)
            play_oud(M_FS3, dur=3.2, amp=0.092, pan=PAN_ME_OUTER, gritty=False)
            sleep(4.0)
            # Final 3.5b of Bar 42: Two-step cantabile Kamancheh pickup (A4_JI -> B4 -> C#5, avoiding 4.14st sample clamp!)
            play_kamancheh(M_A4_JI, dur=1.45, amp=0.092, pan=PAN_ME_OUTER, target_note=M_B4, slide_dur=0.95, gritty=False)
            sleep(1.5)
            play_kamancheh(M_B4, dur=1.85, amp=0.112, pan=PAN_ME_OUTER, target_note=M_CS5, slide_dur=1.25, gritty=False)
            sleep(2.0)


# ---------------------------------------------------------------------------
# Section 2: doppler_hockets_and_spectral_glitch (1:21.3–2:46.5 = 85.16s, 176.0 beats @ 124 BPM)
# ---------------------------------------------------------------------------
def compose_section_2() -> None:
    """Section 2 (176.0 beats = 44 bars @ 124 BPM = 85.161s):
    - Phase 2A (Bars 43–58, 64.0b = 4 passacaglia cycles, mf -> f):
      Haunting, long-lined Kamancheh, Shakuhachi, Ney, and Sheng melody over the
      16th-note arpeggio engine, paired with hard-panned stereo Doppler hockets
      (L=-0.85 vs R=+0.85) and vectorized fx("slicer") rhythmic gating.
    - Phase 2B (Bars 59–74, 64.0b = 4 passacaglia cycles, f -> ff):
      Real-time spectral glitch: vectorized fx("bitcrusher") and 32nd/16th-note
      fx("slicer") progressively chop and quantize the acoustic soloists and
      strings over driving Taiko + Daf + sub-weight passacaglia roots.
    - Phase 2C (Bars 75–86, 48.0b = 12 bars):
      * Beats 0–32 (8 bars, pp Dynamic Valley): Cold isolated bit-crushed glass
        shards, close-mic breath, deep F#1/C1 sub shadow, and a 3-note
        play_eleventh_omen_cell whisper.
      * Beats 32–48 (4 bars, pp -> ff Riser): Accelerating Doppler hocket & tritone
        stabs plunging into Section 3.
    """
    with section("doppler_hockets_and_spectral_glitch", beats=176.0):
        use_bpm(124)

        @in_thread
        def s2_sub_and_perc_engine() -> None:
            # Phase 2A (64.0b = 4 cycles): Progressive passacaglia sub-weight + Daf & Taiko build
            for cyc in range(4):
                _play_sub_passacaglia_cycle(
                    sub_amp=0.185 + 0.016 * cyc,
                    with_daf=True,
                    daf_amp=0.11 + 0.012 * cyc,
                    daf_density=1 if cyc == 0 else 2,
                    with_taiko=(cyc >= 1),
                    taiko_amp=0.135 + 0.016 * cyc,
                    taiko_density=1 if cyc == 1 else (2 if cyc == 2 else 3),
                    tritone_plunge=(cyc == 3),
                )

            # Phase 2B (64.0b = 4 cycles): 4-stage glitch-locked Taiko, Daf, and tritone sub-weight
            for cyc in range(4):
                _play_sub_passacaglia_cycle(
                    sub_amp=0.24 + 0.014 * cyc,
                    with_daf=True,
                    daf_amp=0.15 + 0.012 * cyc,
                    daf_density=1 if cyc == 0 else 2,
                    with_taiko=True,
                    taiko_amp=0.185 + 0.018 * cyc,
                    taiko_density=1 if cyc == 0 else (2 if cyc <= 2 else 3),
                    tritone_plunge=(cyc >= 2),
                )

            # Phase 2C Part 1 (Beats 128–160, 32.0b = 8 bars): Tense pp Dynamic Valley
            # First 4 bars (16.0b): Isolated sub shadow & breath
            play_breath_sample("in", dur=2.4, amp=0.045, pan=PAN_ME_OUTER)
            play_sub_weight(FS1_HZ, dur=3.6, amp=0.075)
            sleep(8.0)
            play_breath_sample("out", dur=2.6, amp=0.045, pan=PAN_EAST_OUTER)
            play_sub_weight(C1_SUB_HZ, dur=3.6, amp=0.070)
            sleep(8.0)
            # Second 4 bars (16.0b): Sub shadow + awakening Daf finger-pulse preparing the riser
            play_sub_weight(FS1_HZ, dur=3.4, amp=0.075)
            sleep(6.0)
            play_daf(amp=0.048, low=False, dur=0.40, pan=-0.24)
            sleep(2.0)
            play_breath_sample("in", dur=2.2, amp=0.050, pan=0.0)
            play_sub_weight(C1_SUB_HZ, dur=3.4, amp=0.085)
            sleep(4.0)
            play_daf(amp=0.058, low=True, dur=0.50, pan=-0.26)
            sleep(2.0)
            play_daf(amp=0.068, low=False, dur=0.42, pan=0.26)
            sleep(2.0)

            # Phase 2C Part 2 (Beats 160–176, 16.0b = 4 bars): Tritone Riser peaking & clearing into Section 3's B1 atrium
            for step in range(8):
                # Crest on step 6 (Bar 86 Beat 1), then poise on step 7 (Bar 86 Beat 3 C#1 turnaround) into Section 3's Amaj7
                r_amp = (0.09 + 0.026 * step) if step < 7 else 0.145
                sub_f = CS1_SUB_HZ if step == 7 else (C1_SUB_HZ if step % 2 == 1 else FS1_HZ)
                play_sub_weight(sub_f, dur=1.6, amp=(0.12 + 0.024 * step) if step < 7 else 0.155)
                if step < 7:
                    play_taiko(amp=r_amp, dur=0.95, pan=0.0)
                else:
                    play_bronze_bowl(M_CS4, dur=3.2, amp=0.072, pan=PAN_EAST_INNER)
                play_daf(amp=r_amp * 0.90, low=(step % 2 == 0), dur=0.55, pan=-0.28 if step % 2 == 0 else 0.28)
                sleep(2.0)

        @in_thread
        def s2_doppler_stereo_hockets() -> None:
            # Phase 2A (64.0b = 4 cycles): Evolving stereo Doppler hockets (L=-0.85 <-> R=+0.85)
            for cyc in range(4):
                _play_doppler_hocket_cycle(
                    amp=0.108 + 0.011 * cyc,
                    transpose_oct=0.0,
                    stage=0 if cyc == 0 else (1 if cyc == 1 else 2),
                    # Cycle 3 (Bars 55–58) no longer restates Cycle 2 verbatim: bar-by-bar swell into Phase 2B
                    crescendo_step=0.007 if cyc == 3 else 0.0,
                )

            # Phase 2B (64.0b = 4 cycles): Progressive Bit-crushed & octave-jumping stereo Doppler hockets
            with fx("bitcrusher", bits=7.5, sample_rate=8800.0, mix=0.40):
                for cyc in range(2):
                    _play_doppler_hocket_cycle(
                        amp=0.130 + 0.010 * cyc,
                        transpose_oct=0.0,
                        stage=1 if cyc == 0 else 3,
                    )
            with fx("bitcrusher", bits=6.5, sample_rate=7200.0, mix=0.54):
                for cyc in range(2):
                    _play_doppler_hocket_cycle(
                        amp=0.146 + 0.010 * cyc,
                        transpose_oct=(12.0 if cyc == 1 else 0.0),
                        stage=2 if cyc == 0 else 3,
                    )

            # Phase 2C Part 1 (32.0b Valley): Sparse isolated bit-crushed glass shards (first 4 bars) -> double-echo crystallization (second 4 bars)
            with fx("bitcrusher", bits=6.0, sample_rate=5600.0, mix=0.62):
                shard_notes = [M_FS5, M_C5, M_ELEVENTH_C4 + 12.0, M_CS5, M_F5, M_C5, M_FS4, M_C5]
                for idx, s_midi in enumerate(shard_notes):
                    pan_lr = -0.85 if idx % 2 == 0 else 0.85
                    play_glass_stripped(s_midi, dur=1.4, amp=0.044 + 0.004 * idx, strip_level=0.95, pan=pan_lr)
                    play_pizzicato(s_midi - 12.0, body_name="violin", dur=0.35, amp=0.046 + 0.004 * idx, pan=-pan_lr)
                    if idx < 4:
                        sleep(4.0)
                    else:
                        # Second half of valley (Bars 79–82): Add crystalline offbeat reflection on Beat 2.5
                        sleep(2.5)
                        play_fluid_piano(s_midi - 12.0, dur=0.45, amp=0.052 + 0.006 * (idx - 4), brightness=0.74, pan=-pan_lr * 0.7)
                        sleep(1.5)

            # Phase 2C Part 2 (16.0b Riser): Ascending upper-octave Doppler glass hocket crescendo into Section 3
            _play_doppler_hocket_cycle(amp=0.094, transpose_oct=12.0, stage=2, crescendo_step=0.018)

        @in_thread
        def s2_kamancheh_and_winds_melody() -> None:
            # Phase 2A (64.0b = 4 cycles of 16.0b): Haunting, long-lined Kamancheh, Shakuhachi & Ney melody
            # Cycle 1 (16.0b): Solo Kamancheh soaring over F#m - Dmaj7 - Bm9 - C#7/G with microtonal slides
            melody_2a_1 = [
                (M_CS5, 2.5, M_D5_JI, 1.00),
                (M_A4_JI, 1.5, None, 0.92),
                (M_FS4, 2.5, M_G4_PHRYG, 0.96),
                (M_CS4, 1.5, None, 0.86),
                (M_D4, 2.0, M_FS4, 0.94),
                (M_A4_JI, 2.0, M_C5_SEPT, 1.05),
                (M_C5, 2.5, M_B4, 1.12),
                (M_GS4, 1.5, M_FS4, 0.95),
            ]
            for m_pitch, dur, targ, vel in melody_2a_1:
                _play_pure_kamancheh(
                    m_pitch,
                    dur=dur * 0.94,
                    amp=0.165 * vel,
                    pan=PAN_ME_OUTER,
                    target_note=targ,
                    slide_dur=dur * 0.65 if targ else None,
                    gritty=True,
                )
                sleep(dur)

            # Cycle 2 (16.0b): Shakuhachi & Ney microtonal dialogue touching the 11th harmonic of C (65.513)
            melody_2a_2 = [
                (M_FS4, 2.0, M_A4_JI, 0.96, _play_pure_shakuhachi, PAN_EAST_OUTER),
                (M_C5_SEPT, 2.0, M_CS5, 1.06, _play_pure_shakuhachi, PAN_EAST_OUTER),
                (M_A4, 2.5, M_FS4, 0.98, _play_pure_ney, PAN_ME_OUTER),
                (M_ELEVENTH_C4, 1.5, M_F4, 1.04, _play_pure_ney, PAN_ME_OUTER),
                (M_FS4, 2.0, M_D5_JI, 1.08, _play_pure_kamancheh, PAN_ME_INNER),
                (M_CS5, 2.0, M_A4_JI, 1.00, _play_pure_kamancheh, PAN_ME_INNER),
                (M_G4_PHRYG, 2.5, M_FS4, 1.05, _play_pure_shakuhachi, PAN_EAST_OUTER),
                (M_F4, 1.5, M_CS4, 0.92, _play_pure_ney, PAN_ME_OUTER),
            ]
            for m_pitch, dur, targ, vel, fn, pan_p in melody_2a_2:
                fn(
                    m_pitch,
                    dur=dur * 0.94,
                    amp=0.175 * vel,
                    pan=pan_p,
                    target_note=targ,
                    slide_dur=dur * 0.65 if targ else None,
                    gritty=True,
                )
                sleep(dur)

            # Cycle 3 of 2A (16.0b): Sine-sliced Kamancheh + upper-octave Shakuhachi crystal duet
            with fx("slicer", phase=0.25, pulse_width=0.60, wave="sine", mix=0.44):
                for m_pitch, dur, targ, vel in melody_2a_1:
                    _play_pure_kamancheh(
                        m_pitch,
                        dur=dur * 0.94,
                        amp=0.172 * vel,
                        pan=-0.65,
                        target_note=targ,
                        gritty=False,
                    )
                    if dur >= 2.0:
                        _play_pure_shakuhachi(
                            m_pitch + (12.0 if m_pitch < M_B4 else 0.0),
                            dur=dur * 0.90,
                            amp=0.138 * vel,
                            pan=0.65,
                            gritty=False,
                        )
                    sleep(dur)

            # Cycle 4 of 2A (16.0b): Square-sliced Kamancheh + Octave-5 counter-wind & lifted Oud pickups
            with fx("slicer", phase=0.25, pulse_width=0.54, wave="square", mix=0.56):
                for idx_m, (m_pitch, dur, targ, vel, fn, pan_p) in enumerate(melody_2a_2):
                    hi_shift = 12.0 if idx_m in (1, 3, 5, 6) else 0.0
                    fn(
                        m_pitch + hi_shift,
                        dur=dur * 0.94,
                        amp=0.178 * vel,
                        pan=-pan_p,
                        target_note=(targ + hi_shift) if targ else None,
                        slide_dur=dur * 0.65 if targ else None,
                        gritty=False,
                    )
                    if dur >= 2.0:
                        counter_fn = _play_pure_ney if fn is _play_pure_shakuhachi else _play_pure_shakuhachi
                        counter_fn(
                            m_pitch + 12.0,
                            dur=dur * 0.88,
                            amp=0.132 * vel,
                            pan=pan_p,
                            gritty=False,
                        )
                    else:
                        _play_pure_oud(m_pitch + 12.0 if m_pitch < M_FS4 else m_pitch, dur=1.1, amp=0.128 * vel, pan=PAN_ME_OUTER, gritty=False)
                    sleep(dur)

            # Phase 2B (64.0b = 4 cycles): 4-Stage Progressive Bitcrusher + Fast Slicer Glitch on Soloists
            # Stage 1 (Cycles 0–1, 32.0b): Cycle 0 undressed Kamancheh/Shakuhachi -> Cycle 1 adds Ney & Oud
            with fx("bitcrusher", bits=7.0, sample_rate=7400.0, mix=0.48):
                with fx("slicer", phase=0.125, pulse_width=0.54, wave="square", mix=0.58):
                    for cyc in range(2):
                        g_vel = 0.182 + 0.012 * cyc
                        for bar_idx in range(4):
                            _, _, _, top_m = _PASSACAGLIA_ROOTS[bar_idx]
                            lead_n = M_C5 if bar_idx == 3 else (M_D5_JI if bar_idx == 1 else top_m + 12.0)
                            _play_pure_kamancheh(
                                lead_n,
                                dur=1.85,
                                amp=g_vel,
                                pan=-0.78 if bar_idx % 2 == 0 else 0.78,
                                target_note=M_ELEVENTH_C4 + 12.0 if bar_idx == 0 else M_FS4,
                                gritty=True,
                            )
                            if cyc == 1 or bar_idx in (1, 3):
                                _play_pure_ney(
                                    top_m,
                                    dur=1.80,
                                    amp=g_vel * 0.86,
                                    pan=0.78 if bar_idx % 2 == 0 else -0.78,
                                    gritty=True,
                                )
                            sleep(2.0)
                            _play_pure_shakuhachi(
                                M_C5_SEPT if bar_idx % 2 == 0 else M_A4_JI,
                                dur=1.85,
                                amp=g_vel * 0.94,
                                pan=PAN_EAST_OUTER,
                                gritty=True,
                            )
                            if cyc == 1:
                                _play_pure_oud(
                                    _ARP_BARS_MIDI[bar_idx][0],
                                    dur=1.6,
                                    amp=g_vel * 0.88,
                                    pan=PAN_ME_OUTER,
                                    gritty=True,
                                )
                            sleep(2.0)

            # Stage 2 (Cycles 2–3, 32.0b): Upper-register microtonal glitch leaps & crystalline harmonic hockets
            with fx("bitcrusher", bits=6.2, sample_rate=6400.0, mix=0.58):
                with fx("slicer", phase=0.125, pulse_width=0.48, wave="square", mix=0.68):
                    for cyc in range(2):
                        g_vel = 0.194 + 0.010 * cyc
                        for bar_idx in range(4):
                            _, _, _, top_m = _PASSACAGLIA_ROOTS[bar_idx]
                            lead_n = M_FS5 if (cyc == 1 and bar_idx == 0) else (M_CS5 if bar_idx == 2 else (M_C5 if bar_idx == 3 else M_D5_JI))
                            _play_pure_kamancheh(
                                lead_n,
                                dur=1.80,
                                amp=g_vel,
                                pan=-0.82 if bar_idx % 2 == 0 else 0.82,
                                target_note=M_C5_SEPT if bar_idx == 3 else (M_ELEVENTH_C4 + 12.0 if bar_idx == 0 else M_A4_JI),
                                gritty=False,
                            )
                            _play_pure_ney(
                                M_ELEVENTH_C4 + 12.0 if bar_idx % 2 == 1 else top_m + 12.0,
                                dur=1.75,
                                amp=g_vel * 0.84,
                                pan=0.82 if bar_idx % 2 == 0 else -0.82,
                                gritty=False,
                            )
                            sleep(1.0)
                            if bar_idx % 2 == 0:
                                _play_pure_guqin(_ARP_BARS_MIDI[bar_idx][4] + 12.0, dur=0.85, amp=g_vel * 0.82, pan=PAN_EAST_OUTER, gritty=False)
                            sleep(1.0)
                            _play_pure_shakuhachi(
                                M_FS5 if (cyc == 1 and bar_idx == 1) else (M_C5_SEPT + 12.0 if bar_idx % 2 == 0 else M_D5_JI),
                                dur=1.80,
                                amp=g_vel * 0.90,
                                pan=PAN_EAST_OUTER,
                                target_note=M_A4_JI if bar_idx % 2 == 1 else None,
                                gritty=False,
                            )
                            if bar_idx % 2 == 1:
                                _play_pure_oud(
                                    _ARP_BARS_MIDI[bar_idx][6] + 12.0,
                                    dur=1.35,
                                    amp=g_vel * 0.85,
                                    pan=PAN_ME_OUTER,
                                    gritty=False,
                                )
                            sleep(1.0)
                            play_natural_harmonic(C2_HZ, node_n=11 + (bar_idx % 2), dur=0.95, amp=0.105, pan=PAN_EAST_INNER)
                            sleep(1.0)

            # Phase 2C Part 1 (32.0b Valley): Subliminal 3-note 11th-Harmonic Omen Cell in the glitch void with 11th harmonic & C6 bowl
            sleep(10.0)
            play_eleventh_omen_cell(
                _play_pure_ney,
                transpose=0.0,  # F+4 (11/8) -> G4 (3/2) -> C4 (1/1)
                dur_scale=1.0,
                amp=0.088,
                pan=PAN_ME_INNER,
            )
            play_natural_harmonic(C2_HZ, node_n=11, dur=5.6, amp=0.068, pan=PAN_EAST_INNER)
            play_bronze_bowl(M_C6, dur=5.2, amp=0.056, pan=-0.24)
            sleep(6.0)
            _play_pure_kamancheh(M_FS5, dur=4.2, amp=0.062, pan=PAN_ME_OUTER, target_note=M_C5, gritty=False)
            sleep(6.0)
            # Crystalline upper Guqin harmonic pickup in Bar 82 leading into the riser
            _play_pure_guqin(M_FS4, dur=3.0, amp=0.072, pan=PAN_EAST_OUTER, gritty=False)
            sleep(4.0)

            # Phase 2C Part 2 (16.0b Riser): Octave-5/6 Kamancheh, Shakuhachi & Harmonic tritone blaze into Section 3
            for step in range(4):
                r_amp = (0.108 + 0.030 * step) if step < 3 else 0.135
                if step < 3:
                    _play_pure_kamancheh(M_FS5 if step % 2 == 0 else M_C5, dur=3.4, amp=r_amp * 0.94, pan=PAN_ME_OUTER, gritty=False)
                    _play_pure_shakuhachi(M_C5 if step % 2 == 0 else M_FS5, dur=3.4, amp=r_amp * 0.92, pan=PAN_EAST_OUTER, gritty=False)
                    play_natural_harmonic(C2_HZ, node_n=12 if step % 2 == 1 else 11, dur=3.0, amp=0.075 + 0.015 * step, pan=PAN_EAST_INNER)
                else:
                    # Bar 86: Glide from F4/B4 into E4/G#4 to dovetail seamlessly into Section 3's B1 (Amaj7) chamber opening
                    _play_pure_kamancheh(M_F4, dur=3.4, amp=r_amp * 0.88, pan=PAN_ME_OUTER, target_note=M_E4, slide_dur=2.6, gritty=False)
                    _play_pure_ney(M_B4, dur=3.4, amp=r_amp * 0.82, pan=PAN_ME_INNER, target_note=M_GS4, slide_dur=2.6, gritty=False)
                    _play_pure_oud(M_CS4, dur=2.8, amp=r_amp * 0.82, pan=PAN_ME_OUTER, gritty=False)
                sleep(3.8 if step == 3 else 4.0)

        @in_thread
        def s2_sheng_and_sliced_strings() -> None:
            # Phase 2A (64.0b): Slicer-modulated Sheng & sul ponticello string prism with 4-cycle orchestration growth
            with fx("slicer", phase=0.25, pulse_width=0.55, wave="sine", mix=0.55):
                for cyc in range(4):
                    sh_amp = 0.105 + 0.012 * cyc
                    for bar_idx in range(4):
                        _, vc_m, vla_m, vn_m = _PASSACAGLIA_ROOTS[bar_idx]
                        if cyc < 2:
                            if cyc == 1 or bar_idx % 2 == 0:
                                _play_open_sheng_prism(
                                    [vla_m + 12.0, vn_m] if cyc == 0 else [vla_m + 12.0, vn_m, M_C5 if bar_idx == 3 else M_CS5],
                                    dur=3.7,
                                    amp=sh_amp * 0.68,
                                    pan=PAN_EAST_INNER,
                                )
                            _play_pure_cello(vc_m, dur=3.7, amp=sh_amp * 1.05, pan=0.06, vibrato=False, gritty=(cyc >= 1))
                            _play_pure_guqin(_ARP_BARS_MIDI[bar_idx][0], dur=2.2, amp=sh_amp * 0.95, pan=PAN_EAST_OUTER)
                            if cyc == 0:
                                sleep(4.0)
                            else:
                                sleep(2.0)
                                if bar_idx % 2 == 1:
                                    _play_pure_guqin(_ARP_BARS_MIDI[bar_idx][8], dur=1.6, amp=sh_amp * 0.82, pan=PAN_EAST_OUTER)
                                sleep(2.0)
                        else:
                            # Cycles 2–3 of 2A: Trim continuous gritty Viola & Horn low-mid walls; lift Sheng & Violin to Octave 5-6
                            _play_open_sheng_prism(
                                [vn_m + 12.0, (M_C5 if bar_idx == 3 else M_CS5) + 12.0],
                                dur=3.6,
                                amp=sh_amp * 0.72,
                                pan=PAN_EAST_INNER,
                                cutoff=6800,
                            )
                            _play_pure_cello(vc_m, dur=3.6, amp=sh_amp * 0.95, pan=0.05, vibrato=False, gritty=False)
                            _play_pure_violin(vn_m + 12.0, dur=3.5, amp=sh_amp * 0.86, pan=-0.24, vibrato=False, gritty=False)
                            _play_pure_guqin(_ARP_BARS_MIDI[bar_idx][0] + 12.0, dur=1.9, amp=sh_amp * 0.86, pan=PAN_EAST_OUTER, gritty=False)
                            sleep(2.0)
                            if bar_idx % 2 == 1:
                                _play_pure_oud(_ARP_BARS_MIDI[bar_idx][6] + 12.0, dur=1.5, amp=sh_amp * 0.82, pan=PAN_ME_OUTER, gritty=False)
                            else:
                                _play_crystalline_glass_prism(vn_m + 24.0, dur=1.5, amp=sh_amp * 0.56, strip_level=0.92, pan=0.35)
                            sleep(2.0)

            # Phase 2B (64.0b): 4-Stage bit-crushed & square-sliced string/brass/sheng glitch bed
            with fx("bitcrusher", bits=7.0, sample_rate=7200.0, mix=0.50):
                with fx("slicer", phase=0.25, pulse_width=0.46, wave="square", mix=0.68):
                    for cyc in range(4):
                        b_amp = 0.132 + 0.014 * cyc
                        for bar_idx in range(4):
                            _, vc_m, vla_m, vn_m = _PASSACAGLIA_ROOTS[bar_idx]
                            if cyc <= 1:
                                _play_pure_cello(vc_m, dur=3.7, amp=b_amp * 1.08, pan=0.06, vibrato=False, gritty=True)
                                play_french_horn(vla_m + 12.0, dur=3.6, amp=b_amp * 0.90, pan=-0.22)
                                if cyc >= 1 or bar_idx == 3:
                                    play_bass_trombone(vc_m, dur=3.6, amp=b_amp * 0.92, pan=0.08)
                                if cyc >= 1:
                                    _play_pure_violin(vn_m + 12.0, dur=3.6, amp=b_amp * 0.95, pan=-0.24, vibrato=False, gritty=True)
                                else:
                                    _play_pure_viola(vn_m, dur=3.6, amp=b_amp * 0.88, pan=0.18, vibrato=False, gritty=True)
                                sh_notes = [vn_m, M_C5, M_FS5]
                                _play_open_sheng_prism(sh_notes, dur=3.6, amp=b_amp * 0.62, pan=PAN_EAST_OUTER)
                                sleep(4.0)
                            else:
                                # Stage 2 (Cycles 2–3 of 2B): Interlocking 1.7b glitch stabs & high Sheng/Violin prism
                                _play_pure_cello(vc_m, dur=1.7, amp=b_amp * 0.98, pan=0.05, vibrato=False, gritty=False)
                                if bar_idx in (0, 3):
                                    play_bass_trombone(vc_m, dur=1.7, amp=b_amp * 0.86, pan=0.08)
                                _play_pure_violin(vn_m + 12.0, dur=1.75, amp=b_amp * 0.96, pan=-0.24, vibrato=False, gritty=False)
                                sh_hi = [M_FS5, M_C6, M_FS5 + 12.0] if cyc == 2 else [M_ELEVENTH_C4 + 12.0, M_FS5, M_C6, M_FS5 + 12.0]
                                _play_open_sheng_prism(sh_hi, dur=3.4, amp=b_amp * 0.68, pan=PAN_EAST_OUTER, cutoff=6800)
                                sleep(2.0)
                                play_pizzicato(vn_m + 12.0, body_name="violin", dur=0.42, amp=b_amp * 0.92, pan=0.18, snap=True)
                                _play_crystalline_glass_prism(M_C6 if bar_idx % 2 == 0 else M_FS5 + 12.0, dur=1.5, amp=b_amp * 0.64, strip_level=0.92, pan=-0.38)
                                if cyc == 3:
                                    _play_pure_violin(M_C6 if bar_idx % 2 == 0 else M_FS5, dur=1.6, amp=b_amp * 0.88, pan=0.22, vibrato=False, gritty=False)
                                sleep(2.0)

            # Phase 2C Part 1 (32.0b Valley): Crystalline harmonics & high glass breath preparing the riser
            play_natural_harmonic(C2_HZ, node_n=11, dur=6.5, amp=0.058, pan=PAN_EAST_INNER)
            sleep(16.0)
            play_bronze_bowl(M_C5, dur=6.0, amp=0.062, pan=-0.20)
            sleep(8.0)
            # Bar 81–82 (final 8.0b of Valley): Luminous high Sheng & Violin harmonic veil
            _play_open_sheng_prism([M_FS5, M_C6], dur=6.4, amp=0.058, pan=PAN_EAST_INNER, cutoff=6800)
            _play_pure_violin(M_FS5, dur=6.4, amp=0.058, pan=-0.18, vibrato=False, gritty=False)
            sleep(8.0)

            # Phase 2C Part 2 (16.0b Riser): Trim gritty Viola/Horn low-mid wall & add ascending Octave-5/6 Violin/Sheng tritone blaze
            for step in range(4):
                r_amp = (0.10 + 0.032 * step) if step < 3 else 0.125
                if step < 3:
                    _play_pure_cello(M_C2 if step % 2 == 1 else M_FS2, dur=3.5, amp=r_amp * 0.96, pan=0.05, gritty=False)
                    play_bass_trombone(M_C2 if step % 2 == 1 else M_FS2, dur=3.5, amp=r_amp * 0.88, pan=0.08)
                    if step == 2:
                        play_french_horn(M_C4, dur=3.4, amp=r_amp * 0.78, pan=-0.20)
                    _play_pure_violin(M_C6 if step % 2 == 1 else M_FS5, dur=3.5, amp=r_amp * 0.96, pan=-0.22, vibrato=False, gritty=False)
                    _play_open_sheng_prism([M_FS5, M_C6], dur=3.4, amp=r_amp * 0.62, pan=PAN_EAST_INNER, cutoff=6800)
                else:
                    # Bar 86: Poised dominant C#2/G#3/B3/F4 suspension softening into Section 3's transparent B1 (Amaj7) duo
                    _play_pure_cello(M_CS2, dur=3.5, amp=r_amp * 0.95, pan=0.05, vibrato=False, gritty=False)
                    play_french_horn(M_GS3, dur=3.2, amp=r_amp * 0.80, pan=-0.20)
                    _play_pure_viola(M_B3, dur=3.5, amp=r_amp * 0.88, pan=0.16, vibrato=False, gritty=False)
                    _play_pure_violin(M_F4, dur=3.4, amp=r_amp * 0.82, pan=-0.22, target_note=M_E4, vibrato=False, gritty=False)
                sleep(3.8 if step == 3 else 4.0)


# ---------------------------------------------------------------------------
# Section 3: glass_vertigo (2:46.5–4:00.0 = 73.55s, 152.0 beats = 38 bars @ 124 BPM)
# ---------------------------------------------------------------------------
def compose_section_3() -> None:
    """Section 3 (152.0 beats = 38 bars @ 124 BPM = 73.548s):
    - Phase 3A (Bars 87–102, 64.0b = 16 bars, f -> ff):
      Sub-bass drops to 32.7–34.6 Hz (C1 / C#1 tritone plunge against F#1) via
      play_sub_weight + heavy Taiko/Daf impacts, while sidechain_bed_bus(trigger="taiko")
      pumps sustained string/horn/trombone/sheng tritone beds and distorted 16th-note
      arpeggio engines slash overhead.
    - Phase 3B (Bars 103–114, 48.0b = 12 bars, ff):
      Crystal harmonic shards, hard-panned stereo Doppler hockets, and microtonal
      Kamancheh/Shakuhachi tritone cries over the relentless sidechained sub-bass pulse.
    - Phase 3C (Bars 115–124, 40.0b = 10 bars):
      * Bars 115–120 (24.0b): Full vertigo overdrive.
      * Bars 121–122 (8.0b, Beats 136–144): Machine-gun interlocking F# vs C tritone stabs.
      * Bars 123–124 (8.0b, Beats 144–152): High-tension bit-crushed & sliced Digital Freeze
        crystallizing into an icy F#5/C6 filament at 4:00.
    """
    with section("glass_vertigo", beats=152.0):
        use_bpm(124)

        @in_thread
        def s3_sub_plunge_and_taiko() -> None:
            # Phase 3A (64.0b = 16 bars = 4 cycles):
            # Bars 87–98 (cyc 0–2, B1 -> B2 -> B3): Start with stripped, intimate sub pulse on B1,
            # ignite the syncopated Daf/Taiko passacaglia motor on B2, and plunge into C1 (32.7 Hz) on B3.
            # Cycle 0 (B1, Bars 87–90): Warm, un-percussive sub foundation; gentle breath & Daf heartbeat in Bars 89–90
            play_breath_sample("out", dur=2.2, amp=0.042, pan=PAN_ME_OUTER)
            for bar_idx, (sub_hz, _, _, _) in enumerate(_PASSACAGLIA_ROOTS_B):
                s_amp = 0.130 + 0.008 * bar_idx
                second_hz = CS1_SUB_HZ if bar_idx == 3 else sub_hz
                play_sub_weight(sub_hz, dur=1.85, amp=s_amp)
                if bar_idx >= 2:
                    play_daf(amp=0.070 + 0.010 * (bar_idx - 2), low=True, dur=0.60, pan=-0.28)
                sleep(2.0)
                play_sub_weight(second_hz, dur=1.75, amp=s_amp * 0.90)
                if bar_idx == 3:
                    play_daf(amp=0.075, low=False, dur=0.50, pan=0.24)
                sleep(2.0)

            # Cycle 1 (B2, Bars 91–94): Descending-thirds sub-weight (D1 -> B1 -> G1 -> E1/C#1) + syncopated Daf & Taiko motor
            for bar_idx, (sub_hz, _, _, _) in enumerate(_PASSACAGLIA_ROOTS_B2):
                s_amp = 0.172 + 0.014 * bar_idx
                d_amp = 0.100 + 0.010 * bar_idx
                second_hz = CS1_SUB_HZ if bar_idx == 3 else sub_hz
                play_sub_weight(sub_hz, dur=1.85, amp=s_amp)
                if bar_idx >= 1:
                    play_taiko(amp=0.125 + 0.020 * bar_idx, dur=1.05, pan=0.0)
                play_daf(amp=d_amp, low=True, dur=0.65, pan=-0.28)
                sleep(1.5)
                play_daf(amp=d_amp * 0.74, low=False, dur=0.40, pan=0.24)
                sleep(0.5)
                play_sub_weight(second_hz, dur=1.75, amp=s_amp * 0.92)
                if bar_idx >= 2:
                    play_taiko(amp=0.130 + 0.020 * (bar_idx - 1), dur=0.95, pan=0.06)
                play_daf(amp=d_amp * 0.88, low=(bar_idx % 2 == 0), dur=0.55, pan=-0.24)
                sleep(1.0)
                play_daf(amp=d_amp * 0.76, low=False, dur=0.40, pan=0.26)
                sleep(1.0)

            # Cycle 2 (B3, Bars 95–98): 32.7 Hz C1 tritone plunge & full Taiko/Daf passacaglia crescendo into Bar 99
            for bar_idx, (sub_hz, _, _, _) in enumerate(_PASSACAGLIA_ROOTS_B3):
                s_amp = 0.235 + 0.018 * bar_idx  # Reaches 0.289 at Bar 98
                d_amp = 0.142 + 0.010 * bar_idx  # Reaches 0.172 at Bar 98
                t_amp = 0.190 + 0.023 * bar_idx  # Reaches 0.259 at Bar 98
                second_hz = CS1_SUB_HZ if bar_idx == 3 else sub_hz
                play_sub_weight(sub_hz, dur=1.85, amp=s_amp)
                play_taiko(amp=t_amp * (1.08 if bar_idx in (0, 3) else 0.92), dur=1.1, pan=0.0)
                play_daf(amp=d_amp, low=True, dur=0.65, pan=-0.28)
                sleep(1.5)
                play_daf(amp=d_amp * 0.74, low=False, dur=0.40, pan=0.24)
                sleep(0.5)
                play_sub_weight(second_hz, dur=1.75, amp=s_amp * 0.92)
                play_taiko(amp=t_amp * 0.86, dur=0.95, pan=0.06)
                play_daf(amp=d_amp * 0.88, low=(bar_idx % 2 == 0), dur=0.55, pan=-0.24)
                sleep(1.0)
                play_daf(amp=d_amp * 0.78, low=False, dur=0.40, pan=0.26)
                sleep(1.0)

            # Cycle 3 (A-Part return, Bars 99–102): Full tritone plunge + Taiko sidechain triggers
            _play_sub_passacaglia_cycle(
                sub_amp=0.275,
                with_daf=True,
                daf_amp=0.155,
                with_taiko=True,
                taiko_amp=0.235,
                tritone_plunge=True,
                roots=_PASSACAGLIA_ROOTS,
            )

            # Phase 3B (48.0b = 12 bars = 3 cycles): 3-Stage 32.7 Hz C1 & 46.2 Hz F#1 sub & percussion escalation
            for cyc in range(3):
                s_amp = 0.245 + 0.012 * cyc
                t_amp = 0.198 + 0.015 * cyc
                d_amp = 0.140 + 0.013 * cyc
                for bar_idx in range(4):
                    f_sub = C1_SUB_HZ if bar_idx in (1, 3) else (CS1_SUB_HZ if bar_idx == 2 else FS1_HZ)
                    if cyc == 2 and bar_idx in (0, 3):
                        play_bronze_bowl(M_C3 if bar_idx == 3 else M_FS3, dur=3.4, amp=0.076, pan=PAN_EAST_INNER)
                    # Beat 1
                    play_sub_weight(f_sub, dur=1.7, amp=s_amp)
                    play_taiko(amp=t_amp, dur=1.05, pan=0.0)
                    play_daf(amp=d_amp, low=True, dur=0.65, pan=-0.28)
                    if cyc == 0:
                        sleep(2.0)
                    else:
                        sleep(1.5)
                        play_daf(amp=d_amp * 0.76, low=False, dur=0.40, pan=0.24)
                        sleep(0.5)
                    # Beat 3
                    play_sub_weight(C1_SUB_HZ if f_sub == FS1_HZ else FS1_HZ, dur=1.6, amp=s_amp * 0.93)
                    play_taiko(amp=t_amp * 0.88, dur=0.95, pan=0.06)
                    play_daf(amp=d_amp * 0.90, low=False, dur=0.50, pan=0.28)
                    sleep(1.0)
                    if cyc >= 1 and (cyc == 2 or bar_idx in (1, 3)):
                        play_taiko(amp=t_amp * 0.78, dur=0.75, pan=-0.06)
                    if cyc == 2:
                        play_daf(amp=d_amp * 0.82, low=True, dur=0.45, pan=-0.26)
                    sleep(1.0)

            # Phase 3C Part 1 (24.0b = 6 bars, Beats 112–136): 3-pair Vertigo overdrive sub + Taiko acceleration
            for bar_idx in range(6):
                pair_idx = bar_idx // 2  # 0 (Bars 115-116), 1 (Bars 117-118), 2 (Bars 119-120)
                s_amp = 0.258 + 0.007 * pair_idx
                t_amp = 0.220 + 0.010 * pair_idx
                d_amp = 0.160 + 0.010 * pair_idx
                f_sub = C1_SUB_HZ if bar_idx % 2 == 1 else FS1_HZ
                play_sub_weight(f_sub, dur=1.6, amp=s_amp)
                play_taiko(amp=t_amp, dur=1.0, pan=0.0)
                play_daf(amp=d_amp, low=True, dur=0.6, pan=-0.30)
                if pair_idx == 0:
                    sleep(2.0)
                else:
                    sleep(1.5)
                    play_taiko(amp=t_amp * 0.78, dur=0.75, pan=0.08)
                    if pair_idx == 2:
                        play_daf(amp=d_amp * 0.85, low=False, dur=0.42, pan=0.28)
                    sleep(0.5)
                play_sub_weight(CS1_SUB_HZ if bar_idx % 2 == 1 else C1_SUB_HZ, dur=1.5, amp=s_amp * 0.94)
                play_taiko(amp=t_amp * 0.92, dur=0.9, pan=-0.06)
                play_daf(amp=d_amp * 0.92, low=False, dur=0.5, pan=0.30)
                if pair_idx < 2:
                    sleep(2.0)
                else:
                    # Pair 2 (Bars 119–120): Add Beat-4 Taiko/Daf drive bridging into the 1-beat machine-gun stabs
                    sleep(1.0)
                    play_taiko(amp=t_amp * 0.86, dur=0.75, pan=0.06)
                    play_daf(amp=d_amp * 0.88, low=True, dur=0.48, pan=-0.26)
                    sleep(1.0)

            # Phase 3C Part 2 (8.0b = 2 bars, Beats 136–144): Machine-gun F#1 / C1 tritone lock with crescendo
            for step in range(8):
                m_amp = 0.252 + 0.004 * step
                play_sub_weight(C1_SUB_HZ if step % 2 == 1 else FS1_HZ, dur=0.85, amp=m_amp)
                play_taiko(amp=m_amp * 0.88, dur=0.75, pan=0.0)
                play_daf(amp=0.168 + 0.004 * step, low=(step % 2 == 0), dur=0.55, pan=-0.25 if step % 2 == 0 else 0.25)
                sleep(1.0)

            # Phase 3C Part 3 (8.0b = 2 bars, Beats 144–152): The Digital Freeze Impact & Sub Decay
            play_sub_weight(C1_SUB_HZ, dur=4.5, amp=0.275)
            play_taiko(amp=0.255, dur=2.2, pan=0.0)
            play_bronze_bowl(M_C3, dur=5.5, amp=0.115, pan=0.0)
            sleep(7.5)

        @in_thread
        def s3_distorted_arpeggio_and_shards() -> None:
            # Phase 3A (64.0b = 4 cycles):
            # Cycle 0 (B1, Bars 87–90): Luminous Amaj7 downbeat bloom + crystalline Fluid Piano arpeggio with stripped-glass upper halo (mp)
            play_fluid_piano_sustained([M_A2, M_E3, M_CS4], dur=3.8, amp=0.082, pan=PAN_WEST)
            play_natural_harmonic(A1_SUB_HZ * 2.0, node_n=4, dur=4.2, amp=0.055, pan=PAN_EAST_INNER)
            for bar_idx, bar_notes in enumerate(_ARP_BARS_B_MIDI):
                p_amp = 0.102 + 0.005 * bar_idx
                for idx, pitch in enumerate(bar_notes):
                    accent = 1.15 if (idx % 4 == 0) else (0.96 if (idx % 2 == 0) else 0.84)
                    play_fluid_piano(
                        pitch,
                        dur=0.28,
                        amp=p_amp * accent,
                        pan=-0.16 if bar_idx % 2 == 0 else 0.16,
                        brightness=0.70,
                    )
                    if idx in (4, 12):
                        play_glass_stripped(
                            pitch + 12.0,
                            dur=0.65,
                            amp=p_amp * 0.42,
                            strip_level=0.88,
                            pan=0.28 if idx == 4 else -0.28,
                        )
                    sleep(0.25)

            # Cycle 1 (B2, Bars 91–94): Interlocking Fluid Piano & stripped-glass prism over descending thirds (mp -> mf)
            with fx("distortion", distort=0.10, mix=0.16):
                for bar_idx, bar_notes in enumerate(_ARP_BARS_B2_MIDI):
                    p_amp = 0.122 + 0.006 * bar_idx
                    for idx, pitch in enumerate(bar_notes):
                        accent = 1.15 if (idx % 4 == 0) else (0.96 if (idx % 2 == 0) else 0.84)
                        play_fluid_piano(
                            pitch,
                            dur=0.28,
                            amp=p_amp * accent,
                            pan=0.18 if bar_idx % 2 == 0 else -0.18,
                            brightness=0.74,
                        )
                        if idx % 4 == 2:
                            play_glass_stripped(
                                pitch + 12.0,
                                dur=0.36,
                                amp=p_amp * 0.48,
                                strip_level=0.78,
                                pan=-0.34 if (idx // 4) % 2 == 0 else 0.34,
                            )
                        sleep(0.25)

            # Cycle 2 (B3, Bars 95–98): Stereo Doppler arpeggio hockets & Cycle 3 (A, Bars 99–102): Full shimmering A-Part climax
            with fx("distortion", distort=0.26, mix=0.36):
                doppler_pans = (-0.72, 0.72, -0.54, 0.54, -0.78, 0.78, -0.46, 0.46)
                for bar_idx, bar_notes in enumerate(_ARP_BARS_B3_MIDI):
                    d_amp = 0.144 + 0.007 * bar_idx  # Reaches 0.165 at Bar 98
                    for idx, pitch in enumerate(bar_notes):
                        pan_pos = doppler_pans[idx % len(doppler_pans)]
                        vel = 1.14 if idx % 4 == 0 else (0.95 if idx % 2 == 0 else 0.82)
                        play_fluid_piano(
                            pitch,
                            dur=0.26,
                            amp=d_amp * vel,
                            brightness=0.79,
                            pan=pan_pos * 0.45,
                        )
                        if idx % 2 == 1:
                            play_glass_stripped(
                                pitch,
                                dur=0.22,
                                amp=d_amp * vel * 0.62,
                                strip_level=0.84,
                                pan=pan_pos,
                            )
                        elif idx % 4 == 0:
                            play_pizzicato(
                                pitch,
                                body_name="violin",
                                dur=0.20,
                                amp=d_amp * 0.74,
                                pan=-pan_pos,
                                snap=True,
                            )
                        sleep(0.25)
                # Cycle 3 (A-Part arrival, Bars 99–102): Maintain wide stereo shimmer + high stripped-glass prism
                play_fluid_piano_sustained([M_FS2, M_CS3, M_FS3, M_A3], dur=3.6, amp=0.11, pan=PAN_WEST)
                _play_glass_arpeggio_bars(
                    play_fluid_piano,
                    _ARP_BARS_A_SURGE_MIDI,
                    transpose=0.0,
                    amp=0.172,
                    pan=0.0,
                    shimmer_lvl=0.88,
                    shimmer_strip=0.78,
                    pan_spread=0.24,
                    brightness=0.81,
                )

            # Phase 3B (48.0b = 3 cycles): 3-Stage High-frequency crystal shards & Doppler hocket vertigo
            with fx("distortion", distort=0.24, mix=0.32):
                for cyc in range(3):
                    if cyc == 2:
                        play_fluid_piano_sustained([M_FS3, M_C4, M_FS4, M_C5], dur=3.5, amp=0.115, pan=PAN_WEST)
                    _play_doppler_hocket_cycle(
                        amp=0.140 + 0.010 * cyc,
                        transpose_oct=0.0,
                        stage=cyc + 1,
                    )

            # Phase 3C Part 1 (24.0b = 6 bars, Beats 112–136): Blazing distorted arpeggio overdrive escalating across 3 pairs
            with fx("distortion", distort=0.30, mix=0.40):
                # Pair 0 (Bars 115–116): Base octave with moderate shimmer
                _play_glass_arpeggio_bars(
                    play_fluid_piano,
                    _ARP_BARS_MIDI[:2],
                    transpose=0.0,
                    amp=0.158,
                    pan=-0.10,
                    shimmer_lvl=0.45,
                    pan_spread=0.18,
                    brightness=0.80,
                )
                # Pair 1 (Bars 117–118): Bars 3–4 of progression with dense upper-octave shimmer & sustained tritone grip
                play_fluid_piano_sustained([M_B2, M_FS3, M_D4], dur=3.5, amp=0.11, pan=0.15)
                _play_glass_arpeggio_bars(
                    play_fluid_piano,
                    _ARP_BARS_MIDI[2:],
                    transpose=0.0,
                    amp=0.168,
                    pan=0.10,
                    shimmer_lvl=0.88,
                    pan_spread=0.24,
                    brightness=0.82,
                )
                # Pair 2 (Bars 119–120): Octave-high overdrive + quarter-note pizzicato snaps preparing the machine-gun stabs
                for bar_idx in range(2):
                    bar_notes = _ARP_BARS_MIDI[bar_idx]
                    for idx, pitch in enumerate(bar_notes):
                        accent = 1.16 if (idx % 4 == 0) else (0.96 if (idx % 2 == 0) else 0.84)
                        play_fluid_piano(
                            pitch + 12.0,
                            dur=0.26,
                            amp=0.158 * accent,
                            pan=-0.22 if idx % 2 == 0 else 0.22,
                            brightness=0.84,
                        )
                        if idx % 4 == 0:
                            play_pizzicato(
                                pitch,
                                body_name="violin" if idx % 8 == 0 else "viola",
                                dur=0.24,
                                amp=0.135,
                                pan=0.28 if idx % 8 == 0 else -0.28,
                                snap=True,
                            )
                        sleep(0.25)

            # Phase 3C Part 2 (8.0b = Beats 136–144): Machine-gun F# vs C tritone chords with crescendo & upper octave expansion
            for step in range(16):
                s_amp = 0.152 + 0.002 * step
                chd = (
                    [M_FS3, M_C4, M_FS4, M_C5, M_FS5]
                    if (step >= 8 and step % 2 == 0)
                    else ([M_FS3, M_C4, M_FS4, M_C5] if step % 2 == 0 else [M_C3, M_FS3, M_C4, M_FS4])
                )
                play_fluid_piano(chd, dur=0.42, amp=s_amp, brightness=0.84, pan=-0.35 if step % 2 == 0 else 0.35)
                play_pizzicato(
                    M_FS4 if step % 2 == 0 else M_C5,
                    body_name="violin",
                    dur=0.36,
                    amp=0.125 + 0.002 * step,
                    pan=0.35 if step % 2 == 0 else -0.35,
                    snap=True,
                )
                sleep(0.5)

            # Phase 3C Part 3 (8.0b = Beats 144–152): High-Tension Digital Freeze!
            with fx("bitcrusher", bits=5.5, sample_rate=5200.0, mix=0.68):
                with fx("slicer", phase=0.125, pulse_width=0.42, wave="square", mix=0.78):
                    play_fluid_piano_sustained([M_C3, M_FS3, M_C4, M_FS4, M_C5], dur=4.2, amp=0.18, pan=PAN_WEST)
                    play_glass_stripped(M_FS5, dur=5.8, amp=0.11, strip_level=0.98, pan=-0.55)
                    play_glass_stripped(M_C6, dur=5.8, amp=0.09, strip_level=0.98, pan=0.55)
                    sleep(7.5)

        @in_thread
        def s3_sidechained_tritone_beds() -> None:
            with sidechain_bed_bus(
                trigger="taiko",
                amount=0.62,
                duck_db=-12.5,
                attack=0.015,
                release=0.30,
            ):
                # Phase 3A (64.0b = 16 bars): Progressive orchestration & rhythmic hocket build across B1 -> B2 -> B3 (Bars 87–98), full on A (Bars 99–102)
                # Cycle 0 (B1, Bars 87–90): Intimate, transparent Cello & Viola duo with delicate Violin pizzicato/harmonic breath on Beat 3
                for bar_idx in range(4):
                    _, vc_m, _, vn_m = _PASSACAGLIA_ROOTS_B[bar_idx]
                    bed_amp = 0.095 + 0.005 * bar_idx
                    tritone_m = _ARP_BARS_B_MIDI[bar_idx][2]
                    play_cello(vc_m, dur=3.8, amp=bed_amp * 1.05, pan=0.14, vibrato=False, gritty=False)
                    play_viola(tritone_m, dur=3.7, amp=bed_amp * 0.88, pan=0.16, vibrato=False, gritty=False)
                    sleep(2.0)
                    if bar_idx % 2 == 0:
                        play_pizzicato(vn_m, body_name="violin", dur=0.55, amp=bed_amp * 0.72, pan=-0.22, snap=False)
                    else:
                        play_violin(vn_m, dur=1.7, amp=bed_amp * 0.68, pan=-0.22, vibrato=False, gritty=False)
                    sleep(2.0)

                # Cycle 1 (B2, Bars 91–94): Interlocking 8th-note sul ponticello Viola, Violin & Pizzicato hockets over Cello/Horn pillars
                for bar_idx, bar_notes in enumerate(_ARP_BARS_B2_MIDI):
                    _, vc_m, vla_m, _ = _PASSACAGLIA_ROOTS_B2[bar_idx]
                    bed_amp = 0.120 + 0.008 * bar_idx
                    if bar_idx >= 1:
                        play_french_horn(vla_m + 12.0, dur=3.6, amp=bed_amp * 0.86, pan=-0.20)
                    if bar_idx == 3:
                        play_bass_trombone(vc_m, dur=3.6, amp=bed_amp * 0.88, pan=0.22)
                    for step8 in range(8):
                        p_low = bar_notes[step8 * 2]
                        p_hi = bar_notes[step8 * 2 + 1]
                        if step8 in (0, 4):
                            play_cello(vc_m, dur=1.85, amp=bed_amp * 1.06, pan=0.14, vibrato=False, gritty=(bar_idx >= 1))
                        if step8 % 2 == 0:
                            play_viola(p_low, dur=0.42, amp=bed_amp * 0.90, pan=0.18, vibrato=False, gritty=True)
                            play_pizzicato(
                                p_hi,
                                body_name="violin" if step8 % 4 == 0 else "viola",
                                dur=0.35,
                                amp=bed_amp * 0.78,
                                pan=-0.22,
                                snap=(step8 == 0),
                            )
                        else:
                            play_violin(p_hi, dur=0.40, amp=bed_amp * 0.88, pan=-0.22, vibrato=False, gritty=True)
                        sleep(0.5)

                # Cycle 2 (B3, Bars 95–98): Pumping C1/B1/D1/G1 Brass, Cello & Sheng pillars + driving 8th-note sul ponticello surge into Bar 99
                for bar_idx, bar_notes in enumerate(_ARP_BARS_B3_MIDI):
                    _, vc_m, vla_m, vn_m = _PASSACAGLIA_ROOTS_B3[bar_idx]
                    bed_amp = 0.156 + 0.011 * bar_idx  # Reaches 0.189 at Bar 98
                    tritone_m = bar_notes[2]
                    play_cello(vc_m, dur=3.8, amp=bed_amp * 1.08, pan=0.14, vibrato=False, gritty=True)
                    play_bass_trombone(vc_m, dur=3.7, amp=bed_amp * 0.96, pan=0.22)
                    play_french_horn(vla_m + 12.0, dur=3.7, amp=bed_amp * 0.94, pan=-0.22)
                    _play_open_sheng_prism([tritone_m, vn_m, bar_notes[5]], dur=3.6, amp=bed_amp * 0.56, pan=PAN_EAST_INNER)
                    for step8 in range(8):
                        p_vn = bar_notes[step8 * 2 + 1]
                        p_vla = bar_notes[step8 * 2]
                        if step8 % 2 == 0:
                            play_viola(p_vla, dur=0.44, amp=bed_amp * 0.88, pan=0.16, vibrato=False, gritty=True)
                        else:
                            play_violin(p_vn, dur=0.44, amp=bed_amp * 0.90, pan=-0.22, vibrato=False, gritty=True)
                        sleep(0.5)

                # Cycle 3 (A-Part return, Bars 99-102): Tiered pure-acoustic return matching Phase 1C
                bed_amp = 0.201
                for bar_idx in range(4):
                    _, vc_m, vla_m, vn_m = _PASSACAGLIA_ROOTS[bar_idx]
                    low_root = M_C2 if bar_idx == 3 else vc_m
                    tritone_m = M_C4 if bar_idx in (0, 2) else M_FS4
                    _play_pure_cello(low_root, dur=3.8, amp=bed_amp * 1.10, pan=0.0, vibrato=True)
                    with _dry_send_override(0.025):
                        play_bass_trombone(low_root, dur=1.25, amp=bed_amp * 0.84, pan=0.02)
                    if bar_idx in (1, 3):
                        play_french_horn(vla_m + 12.0, dur=1.75, amp=bed_amp * 0.76, pan=-0.16)
                    _play_pure_viola(tritone_m + 12.0, dur=3.6, amp=bed_amp * 0.82, pan=0.15, vibrato=True)
                    _play_pure_violin(vn_m + 12.0, dur=3.7, amp=bed_amp * 0.94, pan=-0.20, vibrato=True)
                    _play_crystalline_glass_prism(vn_m + 24.0, dur=3.2, amp=bed_amp * 0.42, strip_level=0.82, pan=0.24)
                    if bar_idx % 2 == 0:
                        _play_open_sheng_prism([tritone_m + 12.0, vn_m + 12.0], dur=3.6, amp=bed_amp * 0.62, pan=PAN_EAST_INNER)
                    sleep(2.0)
                    play_pizzicato(low_root + 12.0, body_name="cello", dur=0.45, amp=bed_amp * 0.82, pan=0.12, snap=True)
                    sleep(2.0)

                # Phase 3B (48.0b = 12 bars): 3-Stage pumping F#2 / C2 tritone wall
                for cyc in range(3):
                    bed_amp = 0.188 + 0.012 * cyc
                    for bar_idx in range(4):
                        low_root = M_C2 if bar_idx in (1, 3) else M_FS2
                        mid_tritone = M_FS3 if low_root == M_C2 else M_C4
                        hi_note = M_C5 if low_root == M_FS2 else M_FS4
                        play_cello(low_root, dur=3.8, amp=bed_amp * 1.08, pan=0.14, vibrato=False, gritty=True)
                        # Marcato punctuation instead of a 3.7b unison pad under the cello
                        play_bass_trombone(low_root, dur=1.2, amp=bed_amp * 1.05, pan=0.22)
                        play_french_horn(mid_tritone, dur=3.7, amp=bed_amp * 0.95, pan=-0.22)
                        play_viola(mid_tritone + 12.0, dur=3.7, amp=bed_amp * 0.90, pan=0.16, vibrato=False, gritty=True)
                        # Cycle 0 holds back high Violin; Cycle 1+ brings in searing high Violin
                        if cyc >= 1 or bar_idx == 3:
                            play_violin(hi_note, dur=3.7, amp=bed_amp * 0.92, pan=-0.22, vibrato=(cyc == 2), gritty=True)
                        # Cycle 2: Violin divisi sings the top line an octave higher (real-string presence)
                        if cyc == 2:
                            play_violin(hi_note + 12.0, dur=3.7, amp=bed_amp * 0.62, pan=-0.32, vibrato=True, gritty=False)
                        # Cycle 2 adds Sheng tritone/11th-harmonic prism clusters
                        if cyc == 2:
                            _play_open_sheng_prism([mid_tritone + 12.0, M_ELEVENTH_C4 + 12.0, hi_note], dur=3.5, amp=bed_amp * 0.54, pan=PAN_EAST_INNER)
                        if cyc == 0:
                            sleep(4.0)
                        elif cyc == 1:
                            sleep(2.0)
                            play_pizzicato(low_root + 12.0, body_name="cello", dur=0.42, amp=bed_amp * 0.84, pan=0.12, snap=True)
                            play_bass_trombone(low_root, dur=0.9, amp=bed_amp * 0.88, pan=0.22)
                            sleep(2.0)
                        else:
                            # Cycle 2: Subdivide Beats 3–4 with interlocking Viola/Violin sul ponticello stabs
                            sleep(2.0)
                            play_viola(hi_note - 12.0, dur=0.90, amp=bed_amp * 0.88, pan=0.18, vibrato=False, gritty=True)
                            play_pizzicato(low_root + 12.0, body_name="cello", dur=0.42, amp=bed_amp * 0.88, pan=0.12, snap=True)
                            play_bass_trombone(low_root, dur=0.9, amp=bed_amp * 0.92, pan=0.22)
                            sleep(1.0)
                            play_violin(hi_note, dur=0.90, amp=bed_amp * 0.92, pan=-0.22, vibrato=False, gritty=True)
                            sleep(1.0)

                # Phase 3C Part 1 (24.0b = 6 bars, Beats 112–136): 3-Pair Vertigo overdrive beds accelerating into Part 2
                for bar_idx in range(6):
                    pair_idx = bar_idx // 2
                    b_amp = 0.200 + 0.008 * pair_idx
                    low_root = M_C2 if bar_idx % 2 == 1 else M_FS2
                    play_cello(low_root, dur=3.8 if pair_idx < 2 else 1.85, amp=b_amp * 1.05, pan=0.14, vibrato=False, gritty=True)
                    play_bass_trombone(low_root, dur=3.8 if pair_idx < 2 else 1.85, amp=b_amp, pan=0.22)
                    play_french_horn(M_C4 if bar_idx % 2 == 0 else M_FS3, dur=3.8, amp=b_amp, pan=-0.22)
                    play_viola(M_FS3 if bar_idx % 2 == 0 else M_C4, dur=3.8 if pair_idx == 0 else 1.85, amp=b_amp * 0.95, pan=0.16, vibrato=False, gritty=True)
                    play_violin(M_C5 if bar_idx % 2 == 0 else M_FS4, dur=3.8 if pair_idx == 0 else 1.85, amp=b_amp * 0.95, pan=-0.22, vibrato=False, gritty=True)
                    if pair_idx >= 1:
                        _play_open_sheng_prism([M_FS4, M_ELEVENTH_C4, M_C5], dur=3.6, amp=0.11 + 0.01 * pair_idx, pan=PAN_EAST_INNER)
                    if pair_idx == 0:
                        sleep(4.0)
                    elif pair_idx == 1:
                        sleep(2.0)
                        play_viola(M_C4 if bar_idx % 2 == 0 else M_FS4, dur=1.85, amp=b_amp * 0.95, pan=0.16, vibrato=False, gritty=True)
                        play_violin(M_FS4 if bar_idx % 2 == 0 else M_C5, dur=1.85, amp=b_amp * 0.95, pan=-0.22, vibrato=False, gritty=True)
                        sleep(2.0)
                    else:
                        # Pair 2 (Bars 119–120): Half-note brass/cello + quarter-note string stabs bridging into Part 2
                        sleep(2.0)
                        play_cello(M_C2 if low_root == M_FS2 else M_FS2, dur=1.85, amp=b_amp * 1.05, pan=0.14, vibrato=False, gritty=True)
                        play_bass_trombone(M_C2 if low_root == M_FS2 else M_FS2, dur=1.85, amp=b_amp, pan=0.22)
                        play_viola(M_C4, dur=0.90, amp=b_amp * 0.96, pan=0.16, vibrato=False, gritty=True)
                        sleep(1.0)
                        play_violin(M_FS4 if bar_idx % 2 == 0 else M_C5, dur=0.90, amp=b_amp * 0.98, pan=-0.22, vibrato=False, gritty=True)
                        sleep(1.0)

                # Phase 3C Part 2 (8.0b = Beats 136–144): Hammering tritone brass/string pillars with Beat-3 re-attack
                for step in range(2):
                    p_amp = 0.215 + 0.010 * step
                    play_cello(M_FS2 if step == 0 else M_C2, dur=1.9, amp=p_amp * 1.04, pan=0.14, gritty=True)
                    play_bass_trombone(M_FS2 if step == 0 else M_C2, dur=1.9, amp=p_amp, pan=0.22)
                    play_french_horn(M_FS3, dur=3.8, amp=p_amp, pan=-0.22)
                    play_viola(M_C4, dur=1.9, amp=p_amp * 0.95, pan=0.16, gritty=True)
                    play_violin(M_FS4, dur=1.9, amp=p_amp * 0.95, pan=-0.22, gritty=True)
                    sleep(2.0)
                    play_cello(M_C2 if step == 0 else M_FS2, dur=1.9, amp=p_amp * 1.06, pan=0.14, gritty=True)
                    play_bass_trombone(M_C2 if step == 0 else M_FS2, dur=1.9, amp=p_amp * 1.02, pan=0.22)
                    play_viola(M_FS4, dur=1.9, amp=p_amp * 0.98, pan=0.16, gritty=True)
                    play_violin(M_C5, dur=1.9, amp=p_amp * 0.98, pan=-0.22, gritty=True)
                    if step == 1:
                        _play_open_sheng_prism([M_FS4, M_ELEVENTH_C4 + 12.0, M_C5], dur=1.8, amp=0.135, pan=PAN_EAST_INNER)
                    sleep(2.0)

                # Phase 3C Part 3 (8.0b = Beats 144–152): Frozen glass chord decay
                play_cello(M_C2, dur=4.5, amp=0.21, pan=0.14, vibrato=False)
                play_bass_trombone(M_FS3, dur=4.2, amp=0.19, pan=0.22)
                play_french_horn(M_C4, dur=4.5, amp=0.18, pan=-0.22)
                play_viola(M_FS4, dur=5.2, amp=0.16, pan=0.16, vibrato=False)
                play_violin(M_C5, dur=5.6, amp=0.16, pan=-0.22, vibrato=False)
                sleep(7.5)

        @in_thread
        def s3_eastern_vertigo_soloists() -> None:
            # Phase 3A (64.0b): East/Middle-East dialogue across B1 -> B2 -> B3 (Bars 87–98) into full slashes on A (Bar 99)
            # Cycle 0 (B1, Bars 87–90): Delicate Guqin & Oud 1.5+1.5+1.0 chamber dialogue; Ney & Shakuhachi sigh on Bars 89–90
            for bar_idx in range(4):
                notes = _ARP_BARS_B_MIDI[bar_idx]
                e_amp = 0.098 + 0.005 * bar_idx
                _play_pure_guqin(notes[0], dur=1.45, amp=e_amp * 0.90, pan=PAN_EAST_OUTER, gritty=False)
                if bar_idx == 2:
                    _play_pure_ney(
                        notes[4],
                        dur=3.2,
                        amp=e_amp * 0.84,
                        pan=PAN_ME_INNER,
                        target_note=notes[11],
                        gritty=False,
                    )
                elif bar_idx == 3:
                    _play_pure_shakuhachi(
                        notes[5],
                        dur=3.4,
                        amp=e_amp * 0.90,
                        pan=PAN_EAST_OUTER,
                        target_note=notes[12],
                        gritty=False,
                    )
                sleep(1.5)
                _play_pure_oud(notes[6], dur=1.35, amp=e_amp * 0.85, pan=PAN_ME_OUTER, gritty=False)
                sleep(1.5)
                _play_pure_guqin(notes[12], dur=0.90, amp=e_amp * 0.88, pan=PAN_EAST_OUTER, gritty=False)
                sleep(1.0)

            # Cycle 1 (B2, Bars 91–94): Lyrical Kamancheh & Shakuhachi microtonal duet over interlocking Guqin/Oud counter-arpeggios
            b2_solo_lines = [
                (M_FS4, M_A4_JI, _play_pure_kamancheh_04, PAN_ME_OUTER),
                (M_B4,  M_FS4,   _play_pure_shakuhachi, PAN_EAST_OUTER),
                (M_A4_JI, M_G4_PHRYG, _play_pure_kamancheh_04, PAN_ME_OUTER),
                (M_G4,  M_F4,    _play_pure_shakuhachi, PAN_EAST_OUTER),
            ]
            for bar_idx in range(4):
                notes = _ARP_BARS_B2_MIDI[bar_idx]
                e_amp = 0.126 + 0.008 * bar_idx
                s_start, s_targ, solo_fn, solo_pan = b2_solo_lines[bar_idx]
                solo_fn(
                    s_start,
                    dur=3.5,
                    amp=e_amp * 0.96,
                    pan=solo_pan,
                    target_note=s_targ,
                    slide_dur=2.2,
                    gritty=(bar_idx >= 1),
                )
                _play_pure_guqin(notes[0], dur=1.4, amp=e_amp * 0.92, pan=PAN_EAST_OUTER, gritty=True)
                sleep(1.5)
                _play_pure_oud(notes[6], dur=1.3, amp=e_amp * 0.90, pan=PAN_ME_OUTER, gritty=True)
                sleep(1.5)
                _play_pure_guqin(notes[12], dur=0.9, amp=e_amp * 0.92, pan=PAN_EAST_OUTER, gritty=True)
                sleep(1.0)

            # Cycle 2 (B3, Bars 95–98): Slicer-modulated Kamancheh, Shakuhachi & Ney antiphony surging to 0.199 by Bar 98
            with fx("slicer", phase=0.25, pulse_width=0.56, wave="sine", mix=0.46):
                b3_antiphony = [
                    (M_FS4, M_B4,  M_A4_JI, M_FS4),
                    (M_CS5, M_B4,  M_B4,    M_FS4),
                    (M_B4,  M_GS4, M_A4_JI, M_FS4),
                    (M_GS4, M_F4,  M_ELEVENTH_C4 + 12.0, M_CS5),
                ]
                for bar_idx in range(4):
                    notes = _ARP_BARS_B3_MIDI[bar_idx]
                    e_amp = 0.163 + 0.012 * bar_idx  # Reaches 0.199 at Bar 98
                    k_n, k_targ, w_n, w_targ = b3_antiphony[bar_idx]
                    _play_pure_oud(notes[0], dur=1.6, amp=e_amp * 0.94, pan=PAN_ME_OUTER, gritty=True)
                    _play_pure_kamancheh(
                        k_n,
                        dur=1.85,
                        amp=e_amp,
                        pan=PAN_ME_OUTER,
                        target_note=k_targ,
                        gritty=True,
                    )
                    _play_pure_ney(
                        notes[3],
                        dur=1.80,
                        amp=e_amp * 0.84,
                        pan=PAN_ME_INNER,
                        gritty=True,
                    )
                    sleep(2.0)
                    _play_pure_guqin(notes[8], dur=1.6, amp=e_amp * 0.92, pan=PAN_EAST_OUTER, gritty=True)
                    _play_pure_shakuhachi(
                        w_n,
                        dur=1.85,
                        amp=e_amp * 0.96,
                        pan=PAN_EAST_OUTER,
                        target_note=w_targ,
                        gritty=True,
                    )
                    sleep(2.0)

            # Cycle 3 (A-Part return, Bars 99–102): Full vertigo soloists with Beat-3 counter-plucks
            e_amp = 0.211
            for bar_idx in range(4):
                notes = _ARP_BARS_MIDI[bar_idx]
                _play_pure_oud(notes[0], dur=1.6, amp=e_amp * 0.94, pan=PAN_ME_OUTER, gritty=True)
                if bar_idx % 2 == 0:
                    _play_pure_kamancheh(
                        M_C5_SEPT if bar_idx == 2 else M_CS5,
                        dur=3.5,
                        amp=e_amp,
                        pan=PAN_ME_OUTER,
                        target_note=M_FS4,
                        gritty=True,
                    )
                    _play_pure_ney(notes[3], dur=3.2, amp=e_amp * 0.82, pan=PAN_ME_INNER, gritty=True)
                else:
                    _play_pure_shakuhachi(
                        M_ELEVENTH_C4 + 12.0 if bar_idx == 3 else M_A4_JI,
                        dur=3.5,
                        amp=e_amp * 0.96,
                        pan=PAN_EAST_OUTER,
                        target_note=M_C5,
                        gritty=True,
                    )
                sleep(2.0)
                _play_pure_guqin(notes[8], dur=1.6, amp=e_amp * 0.92, pan=PAN_EAST_OUTER, gritty=True)
                if bar_idx == 3:
                    _play_pure_oud(notes[12], dur=1.4, amp=e_amp * 0.88, pan=PAN_ME_OUTER, gritty=True)
                sleep(2.0)

            # Phase 3B (48.0b = 3 cycles): 3-Stage Slicer-chopped crystal harmonics & microtonal Kamancheh/Ney vertigo
            # Cycle 0 (16.0b, Bars 103–106): Undressed 8th-note sine slicer (Kamancheh + Oud -> Shakuhachi + Guqin)
            with fx("slicer", phase=0.25, pulse_width=0.56, wave="sine", mix=0.50):
                e_amp = 0.190
                for bar_idx in range(4):
                    _play_pure_kamancheh(
                        M_FS4 if bar_idx % 2 == 0 else M_C5,
                        dur=1.85,
                        amp=e_amp,
                        pan=PAN_ME_OUTER,
                        target_note=M_C5 if bar_idx % 2 == 0 else M_FS4,
                        gritty=True,
                    )
                    _play_pure_oud(M_FS3 if bar_idx % 2 == 0 else M_C3, dur=1.6, amp=e_amp * 0.90, pan=PAN_ME_INNER, gritty=True)
                    sleep(2.0)
                    _play_pure_shakuhachi(
                        M_CS5 if bar_idx % 2 == 0 else M_G4_PHRYG,
                        dur=1.80,
                        amp=e_amp * 0.94,
                        pan=PAN_EAST_OUTER,
                        gritty=True,
                    )
                    _play_pure_guqin(
                        M_FS3 if bar_idx % 2 == 0 else M_C3,
                        dur=1.70,
                        amp=e_amp * 0.90,
                        pan=PAN_EAST_INNER,
                        gritty=True,
                    )
                    sleep(2.0)

            # Cycles 1 & 2 (32.0b, Bars 107–114): 16th-note square slicer + natural harmonics, Ney 11th harmonic, and Cycle 2 every-beat plucked drive
            with fx("slicer", phase=0.125, pulse_width=0.50, wave="square", mix=0.64):
                for cyc in range(2):
                    e_amp = 0.202 + 0.012 * cyc
                    for bar_idx in range(4):
                        play_natural_harmonic(
                            C2_HZ,
                            node_n=(8 + (bar_idx % 4)) if cyc == 0 else (9 + (bar_idx % 4)),
                            dur=1.8,
                            amp=0.115 + 0.015 * cyc,
                            pan=-0.75 if bar_idx % 2 == 0 else 0.75,
                        )
                        _play_pure_kamancheh(
                            (M_D5_JI if bar_idx == 1 else (M_FS5 if bar_idx == 3 else M_FS4))
                            if cyc == 1
                            else (M_FS4 if bar_idx % 2 == 0 else M_C5),
                            dur=1.85,
                            amp=e_amp,
                            pan=PAN_ME_OUTER,
                            target_note=M_C5_SEPT if cyc == 1 else (M_C5 if bar_idx % 2 == 0 else M_FS4),
                            gritty=True,
                        )
                        _play_pure_ney(
                            (M_ELEVENTH_C4 + 12.0) if (cyc == 1 and bar_idx % 2 == 1) else M_ELEVENTH_C4,
                            dur=1.80,
                            amp=e_amp * 0.88,
                            pan=PAN_ME_INNER,
                            gritty=True,
                        )
                        sleep(1.0)
                        if cyc == 1:
                            _play_pure_oud(M_C3 if bar_idx % 2 == 0 else M_FS3, dur=0.90, amp=e_amp * 0.88, pan=PAN_ME_OUTER, gritty=True)
                        sleep(1.0)
                        _play_pure_shakuhachi(
                            (M_FS5 if bar_idx == 2 else M_C5_SEPT) if cyc == 1 else (M_CS5 if bar_idx % 2 == 0 else M_G4_PHRYG),
                            dur=1.80,
                            amp=e_amp * 0.94,
                            pan=PAN_EAST_OUTER,
                            target_note=M_FS4 if cyc == 1 else None,
                            gritty=True,
                        )
                        _play_pure_guqin(
                            M_FS3 if bar_idx % 2 == 0 else M_C3,
                            dur=1.70,
                            amp=e_amp * 0.92,
                            pan=PAN_EAST_INNER,
                            gritty=True,
                        )
                        sleep(1.0)
                        if cyc == 1:
                            _play_pure_oud(M_FS3 if bar_idx % 2 == 0 else M_CS3, dur=0.90, amp=e_amp * 0.90, pan=PAN_ME_OUTER, gritty=True)
                        sleep(1.0)

            # Phase 3C Part 1 (24.0b = Beats 112–136): 3-Pair East/West collision accelerating from 4-beat to 2-beat stabs
            for bar_idx in range(6):
                pair_idx = bar_idx // 2
                c_amp = 0.198 + 0.008 * pair_idx
                _play_pure_oud(M_FS3 if bar_idx % 2 == 0 else M_C3, dur=1.6, amp=c_amp, pan=PAN_ME_OUTER, gritty=True)
                _play_pure_guqin(M_C4 if bar_idx % 2 == 0 else M_FS3, dur=1.7, amp=c_amp, pan=PAN_EAST_OUTER, gritty=True)
                if pair_idx == 1:
                    _play_pure_ney(M_ELEVENTH_C4 + 12.0 if bar_idx % 2 == 1 else M_ELEVENTH_C4, dur=3.4, amp=c_amp * 0.86, pan=PAN_ME_INNER, gritty=True)
                _play_pure_kamancheh_04(
                    M_C5 if bar_idx % 2 == 0 else M_FS4,
                    dur=3.5 if pair_idx < 2 else 1.80,
                    amp=c_amp * 1.05,
                    pan=PAN_ME_OUTER,
                    target_note=M_FS4 if bar_idx % 2 == 0 else M_C5,
                    gritty=True,
                )
                _play_pure_shakuhachi(
                    M_FS4 if bar_idx % 2 == 0 else M_C5,
                    dur=3.5 if pair_idx < 2 else 1.80,
                    amp=c_amp,
                    pan=PAN_EAST_OUTER,
                    gritty=True,
                )
                if pair_idx == 0:
                    sleep(4.0)
                elif pair_idx == 1:
                    sleep(2.0)
                    _play_pure_oud(M_C3 if bar_idx % 2 == 0 else M_FS3, dur=1.5, amp=c_amp * 0.94, pan=PAN_ME_OUTER, gritty=True)
                    _play_pure_guqin(M_FS3 if bar_idx % 2 == 0 else M_C4, dur=1.5, amp=c_amp * 0.94, pan=PAN_EAST_OUTER, gritty=True)
                    sleep(2.0)
                else:
                    # Pair 2 (Bars 119–120): Compress to 2-beat alternating tritone slashes setting up Part 2's 1-beat stabs
                    sleep(2.0)
                    _play_pure_oud(M_C3 if bar_idx % 2 == 0 else M_FS3, dur=1.5, amp=c_amp, pan=PAN_ME_OUTER, gritty=True)
                    _play_pure_guqin(M_FS3 if bar_idx % 2 == 0 else M_C4, dur=1.5, amp=c_amp, pan=PAN_EAST_OUTER, gritty=True)
                    _play_pure_kamancheh_04(
                        M_FS5 if bar_idx == 5 else (M_FS4 if bar_idx % 2 == 0 else M_C5),
                        dur=1.80,
                        amp=c_amp * 1.06,
                        pan=PAN_ME_OUTER,
                        target_note=M_C5,
                        gritty=True,
                    )
                    _play_pure_shakuhachi(
                        M_C5 if bar_idx % 2 == 0 else M_FS5,
                        dur=1.80,
                        amp=c_amp * 1.02,
                        pan=PAN_EAST_OUTER,
                        gritty=True,
                    )
                    _play_pure_ney(M_ELEVENTH_C4 + 12.0, dur=1.75, amp=c_amp * 0.88, pan=PAN_ME_INNER, gritty=True)
                    sleep(2.0)

            # Phase 3C Part 2 (8.0b = Beats 136–144): Machine-gun F# / C tritone stabs with crescendo & Ney/harmonic upper blaze
            for step in range(8):
                s_amp = 0.195 + 0.004 * step
                n_stab = M_FS4 if step % 2 == 0 else M_C5
                # Human voices refuse the machine grid: held F#/C tritone cries (2 x 4 beats, rising)
                if step == 0:
                    _play_pure_kamancheh_04(M_FS4, dur=3.8, amp=0.188, pan=PAN_ME_OUTER, gritty=True)
                    _play_pure_shakuhachi(M_C5, dur=3.8, amp=0.180, pan=PAN_EAST_OUTER, gritty=True)
                elif step == 4:
                    _play_pure_kamancheh_04(M_FS5, dur=3.8, amp=0.214, pan=PAN_ME_OUTER, gritty=True)
                    _play_pure_shakuhachi(M_C5, dur=3.8, amp=0.200, pan=PAN_EAST_OUTER, gritty=True)
                    _play_pure_ney(M_ELEVENTH_C4 + 12.0, dur=3.7, amp=0.178, pan=PAN_ME_INNER, gritty=True)
                _play_pure_oud(n_stab - 12.0, dur=0.80, amp=s_amp, pan=PAN_ME_INNER, gritty=True)
                _play_pure_guqin(n_stab - 12.0, dur=0.80, amp=s_amp, pan=PAN_EAST_INNER, gritty=True)
                sleep(1.0)

            # Phase 3C Part 3 (8.0b = Beats 144–152): Bit-crushed Digital Freeze & Breath Release
            with fx("bitcrusher", bits=5.5, sample_rate=5200.0, mix=0.68):
                _play_pure_kamancheh_04(M_FS4, dur=4.2, amp=0.18, pan=PAN_ME_OUTER)
                _play_pure_shakuhachi(M_C5, dur=4.2, amp=0.17, pan=PAN_EAST_OUTER)
                play_natural_harmonic(C2_HZ, node_n=11, dur=5.6, amp=0.10, pan=0.0)
                play_breath_sample("out", dur=3.2, amp=0.055, pan=0.0)
                sleep(7.5)


# ---------------------------------------------------------------------------
# Main Track Runner
# ---------------------------------------------------------------------------
OUTPUT_WAV = os.path.abspath(os.path.join(_HERE, "render", "mvt2_glass_towers.wav"))

with run_track(output_wav=OUTPUT_WAV, play_after=False):
    use_bpm(124)
    with modern_master_bus(
        sub_db=1.1,
        mud_db=-0.5,
        air_db=2.8,
        sub_hz="70hz",
        air_hz=9000.0,
    ):
        with fx("compressor", threshold_db=-1.8, attack=0.003, release=0.08, limit=True):
            with fx("distortion", distort=0.020, mix=0.65, amp=1.94):
                with fx(
                    "eq",
                    low_shelf=2.6,
                    mid_gain=-2.2,
                    high_shelf=-5.0,
                    low_freq=220.0,
                    high_freq=1650.0,
                    amp=0.58,
                ):
                    with hall_bus(send=0.14):
                        compose_section_1()
                        compose_section_2()
                        compose_section_3()
