"""
The Eleventh Harmonic — Movement IV: The Clearing (Acoustic Catharsis)
======================================================================
Duration: 4:30 (270.0 seconds = 67.5 bars in 4/4 at 60 BPM; 1 beat = 1.0s, 1 bar = 4.0s)
Key / Fundamental: Shared Unison C2 (65.406 Hz) & C3 (130.813 Hz)
Tuning System: Pure Acoustic Overtone Series (f, 2f, 3f, 4f, 5f, 6f, 7f, 8f, 9f, 10f, 11f)
               and "The Eleventh Song" (`THEME_ELEVENTH`, `version="ji"`)
Spatial Layout: Intimate Inner Circle ("The Clearing", pan -0.22 to +0.22)
Acoustic Space: `clearing_bus(send=0.12)` — dry, close-mic'd wooden floor reflection

Narrative & Compositional Arc (4:30 / 67.5 Bars):
-------------------------------------------------
  1. `ma_and_human_breath` (Bars 1–15.5 | 0:00–1:02 | 62.0s / 62.0 beats)
     - **Bars 1–1.5 (0:00–0:06, 6.0s): Post-Cutoff Silence (`Ma`)** — Immediately following
       Movement III's electronic power cutoff, a faint wooden room resonance fades
       into complete acoustic stillness for 6 seconds.
     - **Bars 1.5–15.5 (0:06–1:02, 56.0s / 14 bars): Real Human Breath & The 60 BPM Heartbeat** —
       Musicians from all three outer orchestral vertices step inward from the outer stage
       into the center clearing. Real human breath samples (`play_breath_sample("in")`
       and `play_breath_sample("out")`) rise and fall in 2-bar respiratory waves alongside
       the quiet 60 BPM heartbeat on Japanese Taiko (`PAN_EAST_INNER = +0.22`) and Persian Daf
       (`PAN_ME_INNER = -0.22`). Out of the exhales, Shakuhachi, Ney, Bass Trombone, French Horn,
       Cello, Guqin, and humming voices (`vowel="m"`) awaken the shared `C2` (`65.41 Hz`) drone.

  2. `unison_vowel_and_overtone_rainbow` (Bars 15.5–39.5 | 1:02–2:38 | 96.0s / 24 bars)
     - **Sub-phase 2A (Bars 15.5–23.5 | 1:02–1:34 | 8 bars = 32.0s): Solo Voice Sings
       "The Eleventh Song" Plainly Over the C2 Drone** —
       One solo sampled voice (`play_vocal_consort`, center `pan=0.0`, `vowel="o"` -> `"a"`)
       sings the 8-bar core theme (`play_theme(..., version="ji")`) plainly and unadorned
       over the quiet `C2` (`65.41 Hz`) drone. On Bar 6 of the theme (`1:22`), the voice
       reaches the **true 11th harmonic** (`11/8 = 359.733 Hz`, 551.3 cents) for the first
       time in the entire suite—revealing the luminous, beatless interval that Neither 12-TET
       (`F4`/`F#4`) nor Maqam Rast on D had yet sung over C!
     - **Sub-phase 2B (Bars 23.5–31.5 | 1:34–2:06 | 8 bars = 32.0s): Acoustic Harmonics Answer** —
       Chinese **Guqin** (`play_guqin` / `play_natural_harmonic`, `pan=+0.22`), Middle Eastern
       **Oud** (`play_oud` / `play_natural_harmonic`, `pan=-0.22`), and Western **Cello**
       (`play_cello` / `play_natural_harmonic`, `pan=0.0`) answer the 8-bar theme in pure
       natural harmonics and intimate Just Intonation counterpoint.
     - **Sub-phase 2C (Bars 31.5–39.5 | 2:06–2:38 | 8 bars = 32.0s): The Overtone Rainbow** —
       Tuvan/Mongolian Khoomei overtone singers (`play_khoomei`) and natural harmonics bloom
       upward through partials `3f, 5f, 6f, 7f, 8f, 9f, 10f, 11f` above `C2`.

  3. `covenant_of_natural_harmonics` (Bars 39.5–67.5 | 2:38–4:30 | 112.0s / 28 bars)
     - **Sub-phase 3A (Bars 39.5–47.5 | 2:38–3:10 | 8 bars = 32.0s): Nodes `1/2` to `1/11`** —
       Guqin, Oud, and Cello converse in interlocking natural string harmonics (`play_natural_harmonic`
       at nodes `3, 4, 5, 6, 7, 8, 9, 10, 11`) over the breathing C2/C3 vocal and wind bed.
     - **Sub-phase 3B (Bars 47.5–55.5 | 3:10–3:42 | 8 bars = 32.0s): Chamber Reprise of
       "The Eleventh Song"** — The solo center voice and Cello/Guqin/Oud natural harmonics
       reunite for a luminous chamber statement of `THEME_ELEVENTH` (`version="ji"`).
     - **Sub-phase 3C (Bars 55.5–67.5 | 3:42–4:30 | 12 bars = 48.0s): Full-Circle Consonance
       & Clearing Coda** — All three string traditions, winds, real human breaths, and voices
       rest in the beatless 4:5:6:7:9:11 harmonic chord before settling into warm C2 stillness,
       leaving the door open for Movement V (*Symbiosis*).
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from monochord import *
from palette import *
from palette import _sample_instrument_human, _warm_grit_fx
multisample = _sample_instrument_human

OUTPUT_WAV = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "render", "mvt4_the_clearing.wav")
)

_palette_play_natural_harmonic = play_natural_harmonic


def play_natural_harmonic(
    fundamental_note_or_hz,
    node_n=3,
    dur=3.5,
    attack=None,
    sustain=None,
    release=None,
    amp=0.18,
    pan=0.0,
    **kwargs,
):
    """
    Close-mic wrapper around palette.play_natural_harmonic for Movement IV:
    gently tames 250-800 Hz fundamental buildup where nodes 4..11 of C2 cluster,
    humanises onset micro-timing, and adds delicate upper-harmonic flageolet bow-air
    shimmer (3.5-14 kHz) so Guqin, Oud, and Cello harmonics sound intimate and luminous.
    """
    _palette_play_natural_harmonic(
        fundamental_note_or_hz,
        node_n=node_n,
        dur=dur,
        attack=attack,
        sustain=sustain,
        release=release,
        amp=amp * 0.88,
        pan=pan,
        **kwargs,
    )
    f0 = (
        midi_to_hz(float(fundamental_note_or_hz))
        if isinstance(fundamental_note_or_hz, (int, float)) and float(fundamental_note_or_hz) < 128.0
        else (
            float(fundamental_note_or_hz)
            if isinstance(fundamental_note_or_hz, (int, float))
            else note_to_hz(fundamental_note_or_hz)
        )
    )
    node_hz = float(f0) * float(node_n)
    shimmer_hz = min(13500.0, max(3600.0, node_hz * 8.0))
    att_s = attack if attack is not None else min(0.28, dur * 0.22)
    sus_s = sustain if sustain is not None else max(0.05, dur * 0.50)
    rel_s = release if release is not None else max(0.45, dur * 0.55)
    play_hz(
        shimmer_hz,
        synth="additive",
        partials=(1.0, 0.38, 0.14),
        partial_decay=(1.2, 2.2, 3.4),
        cutoff=15500.0,
        attack=att_s + 0.04,
        sustain=sus_s * 0.75,
        release=rel_s * 0.85,
        amp=amp * 0.0085,
        pan=pan,
    )


def play_oud_harmonic_node(f0_hz, node_n, dur=2.8, amp=0.094, pan=PAN_ME_INNER):
    """
    Middle Eastern Oud harmonic articulation: pairs a pure acoustic Oud plectrum pluck
    at the exact harmonic pitch with a gentle natural flageolet resonance, without
    `_play_hybrid_grit_layer` synth transients.
    """
    harm_midi = hz_to_midi(float(f0_hz) * float(node_n))
    multisample(
        "oud",
        harm_midi,
        dur=dur,
        attack=0.012,
        sustain=dur * 0.45,
        release=max(0.55, dur * 0.50),
        amp=amp * 1.12,
        pan=pan,
        humanize_ms=16,
    )
    play_natural_harmonic(
        f0_hz,
        node_n=node_n,
        dur=dur * 1.05,
        attack=0.10,
        amp=amp * 0.62,
        pan=pan,
    )


def play_guqin_fanyin_node(f0_hz, node_n, dur=3.0, amp=0.098, pan=PAN_EAST_INNER):
    """
    East Asian Guqin *fanyin* (silk-string touch harmonic at the *hui* inlays):
    pairs a pure acoustic Guqin harmonic pluck at the exact node pitch with a
    bell-like flageolet bloom, without synthetic grit oscillators.
    """
    harm_midi = hz_to_midi(float(f0_hz) * float(node_n))
    multisample(
        "guqin",
        harm_midi,
        dur=dur * 1.10,
        attack=0.015,
        sustain=dur * 0.52,
        release=max(0.65, dur * 0.55),
        amp=amp * 1.18,
        pan=pan,
        humanize_ms=16,
    )
    play_natural_harmonic(
        f0_hz,
        node_n=node_n,
        dur=dur * 1.08,
        attack=0.10,
        amp=amp * 0.64,
        pan=pan,
    )


# ============================================================================
# HELPER PHRASES FOR MOVEMENT IV (THE CLEARING)
# ============================================================================

def play_clearing_residual_decay():
    """
    Bars 1–1.5 (0:00–0:06, 6.0s of Ma / Post-Cutoff Silence):
    After the electronic power cutoff at the end of Movement III, preserve 6.0 seconds
    of pure acoustic silence (-inf dBFS) before the first human breath and heartbeat
    enter at 0:06.0.
    """
    pass


def _play_clearing_taiko_palm(amp=0.088, pan=0.14, humanize_ms=4.0):
    """
    Soft bare-palm / felt-center Taiko heartbeat stroke for the opening of The Clearing:
    pairs phase-coherent `C2_mf.wav` (`start=0.008` trimming 11 ms pre-roll so its peak
    aligns at ~13.6 ms with `daf/C2_f.wav`) and gentle `G2_p.wav` skin warmth—omitting
    `C3_f.wav` bachi slap and `taiko_rim.wav` wooden clicks during the post-cutoff awakening.
    """
    multisample(
        "taiko",
        "C2",
        dur=0.95,
        amp=amp,
        pan=pan,
        velocity="mf",
        start=0.008,
        attack=0.004,
        sustain=0.26,
        release=0.46,
        cutoff=5400.0,
        loop=False,
        send=0.04,
        humanize_ms=humanize_ms,
        amp_jitter=0.04,
    )
    multisample(
        "taiko",
        "G2",
        dur=0.62,
        amp=amp * 0.36,
        pan=pan,
        velocity="p",
        start=0.012,
        attack=0.004,
        sustain=0.16,
        release=0.28,
        cutoff=4200.0,
        loop=False,
        send=0.04,
        humanize_ms=humanize_ms,
        amp_jitter=0.04,
    )


def _play_clearing_daf_palm(
    amp=0.072,
    stroke="dum",
    dur=0.50,
    sustain=0.22,
    pan=-0.14,
    humanize_ms=4.0,
):
    """
    Tight, intimate bare-palm Persian Daf stroke for the opening Clearing bars:
    uses fast-onset skin samples (`C2_f.wav` peak=12.7 ms for `dum`, `G2_p.wav` + `D2_p.wav`
    for `dub`, `D4_p.wav` + `A4_p.wav` + soft `tak.wav` fingertip brush on Beat 4) with
    `humanize_ms=4.0` (±8 ms at 60 BPM) so Taiko and Daf lock cleanly onto the beat.
    """
    if stroke == "dum":
        n1, v1, c1, r1, st1 = "C2", "f", 5400.0, 0.30, 0.0
        n2, v2, c2, r2, w2 = "D2", "p", 4600.0, 0.24, 0.38
    elif stroke == "brush":
        n1, v1, c1, r1, st1 = "D4", "p", 6800.0, 0.18, 0.0
        n2, v2, c2, r2, w2 = "A4", "p", 6400.0, 0.16, 0.45
    else:
        n1, v1, c1, r1, st1 = "G2", "p", 5600.0, 0.26, 0.003
        n2, v2, c2, r2, w2 = "D2", "p", 4800.0, 0.24, 0.52
    multisample(
        "daf",
        n1,
        dur=dur,
        amp=amp,
        pan=pan,
        velocity=v1,
        start=st1,
        attack=0.004 if stroke != "brush" else 0.003,
        sustain=sustain,
        release=r1,
        cutoff=c1,
        loop=False,
        send=0.04,
        humanize_ms=humanize_ms,
        amp_jitter=0.04,
    )
    multisample(
        "daf",
        n2,
        dur=dur * 0.80,
        amp=amp * w2,
        pan=pan,
        velocity=v2,
        attack=0.004 if stroke != "brush" else 0.003,
        sustain=sustain * 0.80,
        release=r2,
        cutoff=c2,
        loop=False,
        send=0.04,
        humanize_ms=humanize_ms,
        amp_jitter=0.04,
    )
    if stroke == "brush":
        tak_wav = os.path.join(SAMPLES_DIR, "daf", "tak.wav")
        if os.path.isfile(tak_wav):
            sample(
                tak_wav,
                amp=min(0.042, amp * 0.48),
                pan=pan * 0.75,
                normalize=True,
                cutoff=7600.0,
                attack=0.004,
                sustain=0.05,
                release=0.10,
                send=0.02,
            )


def play_palm_heartbeat_bar(amp_scale=1.0, include_tak=False, bar_idx=0):
    """
    Tight unison bare-palm 4-beat heartbeat bar (60 BPM) for the quiet post-cutoff opening
    (Bars 1.5–5.5, 0:06–0:22), gradually warming in presence and stereo circle width
    before handing off seamlessly to the full `play_heartbeat_bar` at Bar 5.5 (0:22).
    """
    bloom = 0.86 + 0.04 * min(3, int(bar_idx))
    eff = float(amp_scale) * bloom
    spread = 0.65 + 0.08 * min(3, int(bar_idx))
    pan_east = PAN_EAST_INNER * spread
    pan_me = PAN_ME_INNER * spread

    # Beat 1: tight unison bare-palm pulse ("lub")
    _play_clearing_taiko_palm(amp=0.084 * eff, pan=pan_east, humanize_ms=4.0)
    _play_clearing_daf_palm(amp=0.068 * eff, stroke="dum", pan=pan_me, humanize_ms=4.0)
    sleep(1.0)

    # Beat 2: gentle secondary pulse ("dub") locked on the beat
    _play_clearing_daf_palm(amp=0.105 * eff, stroke="dub", pan=pan_me * 0.85, humanize_ms=4.0)
    sleep(1.0)

    # Beat 3: steady grounded unison heartbeat
    _play_clearing_taiko_palm(amp=0.092 * eff, pan=pan_east, humanize_ms=4.0)
    _play_clearing_daf_palm(amp=0.108 * eff, stroke="dub", pan=pan_me, humanize_ms=4.0)
    sleep(1.0)

    # Beat 4: soft fingertip brush / skin stroke on Daf
    if include_tak:
        _play_clearing_daf_palm(
            amp=0.082 * eff,
            stroke="brush",
            dur=0.50,
            sustain=0.20,
            pan=pan_me,
            humanize_ms=3.5,
        )
    else:
        _play_clearing_daf_palm(
            amp=0.092 * eff,
            stroke="dub",
            dur=0.50,
            sustain=0.20,
            pan=pan_me,
            humanize_ms=3.5,
        )
    sleep(1.0)


def play_heartbeat_bar(amp_scale=1.0, include_tak=True, final_bar=False):
    """
    One 4-beat bar (4.0 seconds at 60 BPM) of the 1 Hz human heartbeat pulse
    shared between the East Asian Taiko (PAN_EAST_INNER) and Middle Eastern Daf (PAN_ME_INNER),
    reinforced with phase-locked mono C1 (32.703 Hz) & C2 (65.406 Hz) sub-bass warmth.
    """
    sub_scale = float(amp_scale) ** 1.75
    # Beat 1: deep shared pulse ("lub")
    play_taiko(amp=0.132 * amp_scale, pan=PAN_EAST_INNER, humanize_ms=18)
    play_daf(amp=0.125 * amp_scale, low=True, pan=PAN_ME_INNER, humanize_ms=22)
    # p02: no synthetic C1/C2 sine sub-weight; the taiko's own C2 head resonance is the "lub"
    sleep(1.0)

    # Beat 2: gentle secondary pulse ("dub")
    play_daf(amp=0.106 * amp_scale, low=True, pan=PAN_ME_INNER * 0.85, humanize_ms=18)
    sleep(1.0)

    # Beat 3: steady grounded heartbeat
    play_taiko(amp=0.140 * amp_scale, pan=PAN_EAST_INNER, humanize_ms=18)
    play_daf(amp=0.134 * amp_scale, low=True, pan=PAN_ME_INNER, humanize_ms=22)
    sleep(1.0)

    # Beat 4: light skin brush / finger stroke on Daf
    b4_dur = 0.35 if final_bar else 0.50
    b4_sus = 0.10 if final_bar else 0.20
    if include_tak:
        play_daf(amp=0.08 * amp_scale, low=False, dur=b4_dur, sustain=b4_sus, pan=PAN_ME_INNER, humanize_ms=15)
    else:
        play_daf(amp=0.09 * amp_scale, low=True, dur=b4_dur, sustain=b4_sus, pan=PAN_ME_INNER, humanize_ms=15)
    sleep(1.0)


def play_c2_vocal_drone(
    dur=9.2,
    vowel="m",
    target_vowel=None,
    amp_base=0.056,
    include_c3=True,
    include_fifth=False,
    include_eleventh=False,
    upper_partials=(),
    consort_lift=1.0,
    sustain=None,
    release=None,
    sample_scale=1.65,
):
    """
    Intimate 8-Voice Wordless Vocal Consort in the Center Clearing (`pan` -0.05 to +0.05):
    preserves Section 1, 2A, and 3B untouched when `upper_partials=()`, while blooming into
    diphthong vowel morphs (`m -> u -> o -> a`) and upper Just Intonation partials
    (`4f = C4`, `5f = E4 [386.3c]`, `6f = G4`, `11f = F+4 [551.3c]`) across 2B, 2C, 3A, and 3C.
    """
    c3_midi = hz_to_midi(C3_HZ)
    g3_midi = harmonic_midi(C2_HZ, 3)

    att_val = min(1.2, dur * 0.22)
    sus_val = sustain if sustain is not None else max(0.0, dur * 0.78)
    rel_val = release if release is not None else max(1.8, dur * 0.45)

    extra_kw = {
        "attack": att_val,
        "sustain": sus_val,
        "release": rel_val,
        "amp_scale": sample_scale * 0.94 * float(consort_lift),
    }

    # p01: the C2 fundamental belongs to the real bowed/blown players (cello, bass trombone);
    # the singers hum where real choir samples exist. The synthetic C1/C2 sub-weights, the
    # formant-synth C2/C3 cores, and the additive C2 that play_vocal_consort adds below MIDI 43
    # are removed. The bass vocalists keep_exact the choir layer they already had (C3, x0.48).
    play_vocal_consort(
        c3_midi,
        dur=dur,
        vowel=vowel,
        target_vowel=target_vowel,
        vowel_dur=dur * 0.74,
        amp=amp_base * 0.98 * 0.48,
        pan=-0.04 if upper_partials else -0.05,
        vibrato=False,
        humanize_ms=24,
        **extra_kw,
    )

    if include_c3:
        play_vocal_consort(
            c3_midi,
            dur=dur,
            vowel=vowel,
            target_vowel=target_vowel,
            vowel_dur=dur * 0.74,
            amp=amp_base * (0.64 if upper_partials else 0.72),
            pan=0.04 if upper_partials else 0.05,
            vibrato=True,
            humanize_ms=26,
            **extra_kw,
        )

    if include_fifth:
        play_vocal_consort(
            g3_midi,
            dur=dur,
            vowel=vowel,
            target_vowel=target_vowel,
            vowel_dur=dur * 0.76,
            amp=amp_base * (0.58 if upper_partials else 0.50),
            pan=-0.03 if upper_partials else -0.04,
            vibrato=False,
            humanize_ms=28,
            **extra_kw,
        )

    if include_eleventh:
        f11_midi = harmonic_midi(C1_HZ, 11)
        play_vocal_consort(
            f11_midi,
            dur=dur,
            vowel=vowel,
            target_vowel=target_vowel,
            vowel_dur=dur * 0.76,
            amp=amp_base * (0.58 if upper_partials else 0.45),
            pan=0.03 if upper_partials else 0.04,
            vibrato=False,
            humanize_ms=28,
            **extra_kw,
        )

    upper_pans = (-0.04, 0.04, -0.02, 0.02)
    for u_idx, p_n in enumerate(upper_partials):
        u_midi = harmonic_midi(C1_HZ if p_n >= 9 else C2_HZ, p_n)
        u_weight = 0.46 if p_n in (4, 5) else (0.42 if p_n == 6 else 0.38)
        u_att = min(1.45, att_val + 0.18 + 0.08 * u_idx)
        play_vocal_consort(
            u_midi,
            dur=dur,
            vowel=vowel,
            target_vowel=target_vowel,
            vowel_dur=dur * 0.78,
            attack=u_att,
            sustain=sus_val,
            release=rel_val,
            amp=amp_base * u_weight,
            pan=upper_pans[u_idx % len(upper_pans)],
            vibrato=False,
            humanize_ms=28,
            amp_scale=sample_scale * 0.92 * float(consort_lift),
        )
        # Colla-parte centered solo viola (`A4_p`/`C5_p` corr=+0.72..+0.87) + soft silk
        # guqin harmonic (`corr=+1.000`) focuses wide choir vowels into the center circle
        multisample(
            "viola",
            u_midi,
            dur=dur,
            velocity="p",
            attack=min(1.55, u_att + 0.12),
            sustain=sus_val * 0.92,
            release=rel_val,
            cutoff=6200.0,
            amp=amp_base * 0.42 * float(consort_lift),
            pan=0.0,
            humanize_ms=26,
        )
        multisample(
            "guqin",
            u_midi,
            dur=min(dur, 2.8),
            attack=0.03,
            sustain=min(sus_val, 1.4),
            release=1.4,
            cutoff=7800.0,
            loop=False,
            amp=amp_base * 0.30 * float(consort_lift),
            pan=0.0,
            humanize_ms=24,
        )


def play_solo_clearing_voice(gain_scale=1.0, pan=0.0, with_circle_voice=False):
    """
    Recorded human solo voice (`audio/mvt4-vocal.mp3`, Take 2 Natural Formant, 60 BPM)
    singing the 8-bar (32.0-beat) "The Eleventh Song" (`THEME_ELEVENTH`, `version="ji"`)
    in the Center Clearing (`pan=0.0`) — the first full statement of the theme in the suite.
    When `with_circle_voice=True` (Sub-phase 3B Chamber Reprise), the second recorded human
    vocal performance (`audio/mvt4-vocal-2.mp3`, shifted vocal-tract formants)
    enters softly on Bar 2 (`beat 4.0 = 194.0s`) at `pan=-0.12`, forming a genuine two-singer
    human vocal circle into the Bar 6 11th-harmonic climax.
    """
    b = 0.0643 * float(gain_scale)
    if not with_circle_voice:
        # Sub-phase 2A (First vocal theme): starts noticeably quieter on Bar 1 (C3-D3-E3)
        # as the singer enters from further back in the clearing room, then swells naturally
        # into the phrase and the Bar 6 11th-harmonic (11/8) reveal.
        amp_env = [
            (0.0,  b * 0.62),
            (1.5,  b * 0.66),
            (2.2,  b * 0.65),
            (3.8,  b * 0.76),
            (4.0,  b * 0.88),
            (6.0,  b * 0.94),
            (8.0,  b * 0.96),
            (12.0, b * 0.94),
            (14.8, b * 0.82),
            (16.0, b * 0.98),
            (18.5, b * 1.06),
            (20.0, b * 1.22),  # Bar 6 Climax: The 11th Harmonic (11/8)
            (23.0, b * 1.08),
            (24.0, b * 0.96),
            (28.0, b * 0.90),
            (32.0, b * 0.82),
        ]
        sample(
            "audio/mvt4-vocal.mp3",
            amp=amp_env,
            pan=pan,
            attack=0.10,
            release=0.25,
            send=0.14,
        )
    else:
        amp_env = [
            (0.0,  b * 0.88),
            (4.0,  b * 0.94),
            (8.0,  b * 1.00),
            (12.0, b * 0.95),
            (16.0, b * 1.02),
            (18.5, b * 1.10),
            (20.0, b * 1.24),  # Bar 6 Climax: The 11th Harmonic (11/8)
            (23.0, b * 1.12),
            (24.0, b * 1.00),
            (28.0, b * 0.94),
            (32.0, b * 0.86),
        ]
        sample(
            "audio/mvt4-vocal.mp3",
            amp=amp_env,
            pan=pan,
            attack=0.03,
            release=0.25,
            send=0.34,
        )
    if with_circle_voice:
        b2 = b * 0.56
        circle_env = [
            (0.0,  0.0),
            (3.98, 0.0),       # Strictly silent across Bar 1 (190.0-193.98s) so soloist starts alone
            (4.8,  b2 * 0.72), # Bar 2: Second human singer joins softly on the fifth arch (G3-A3-G3)
            (8.0,  b2 * 0.88), # Bar 3: Lyrical ascent (A3-C4-B3-A3)
            (12.0, b2 * 0.82), # Bar 4: Half-cadence repose on G3
            (16.0, b2 * 0.96), # Bar 5: Consequent phrase opens in full two-voice warmth
            (18.5, b2 * 1.06),
            (20.0, b2 * 1.22), # Bar 6 Climax: Both human voices lock onto the 11th harmonic (180.0 Hz)!
            (23.0, b2 * 1.06),
            (24.0, b2 * 0.92),
            (28.0, b2 * 0.82),
            (32.0, b2 * 0.68),
        ]
        sample(
            "audio/mvt4-vocal-2.mp3",
            amp=circle_env,
            pan=-0.12,
            attack=0.03,
            release=0.28,
            send=0.34,
        )
    sleep(bars(8))



def play_khoomei(
    f0_hz=C2_HZ,
    harmonic_n=11,
    dur=4.0,
    vowel="o",
    target_vowel="i",
    amp=0.14,
    pan=0.0,
    **kwargs,
):
    """
    Acoustic Khoomei diphonic overtone orchestration for Movement IV:
    uses a calibrated contrabass breath pedal (`bass_trombone` `E1`/`G1` at `cutoff=145 Hz`),
    chest-register `C3` vowel morph, and a coherent point-source cavity partial
    (`viola_harmonics` + `guqin` *fanyin* + `choir_ooh`).
    """
    c1_sub_midi = hz_to_midi(36.7)  # within -1.9 st of E1_mf.wav (41.2 Hz) -> real 36.7 Hz sub breath
    c3_midi = hz_to_midi(C3_HZ)
    overtone_hz = harmonic_hz(f0_hz, harmonic_n)
    focus_hz = overtone_hz * 2.0 if overtone_hz < 240.0 else overtone_hz
    focus_midi = hz_to_midi(focus_hz)
    inward_pan = float(pan) * 0.30

    att_val = float(kwargs.get("attack", min(0.65, dur * 0.28)))
    sus_val = float(kwargs.get("sustain", max(0.0, dur * 0.52)))
    rel_val = float(kwargs.get("release", max(0.75, dur * 0.42)))

    # 1a. Calibrated acoustic sub-fundamental breath (<60 Hz, zero additive sub-synth)
    sub_weight = 0.22 if float(f0_hz) < 50.0 else 0.09
    multisample(
        "bass_trombone",
        c1_sub_midi,
        dur=dur,
        velocity="mf",
        attack=min(0.95, att_val + 0.15),
        sustain=sus_val,
        release=rel_val,
        cutoff=145.0,
        amp=amp * sub_weight,
        pan=0.0,
        humanize_ms=22,
    )

    # 1b. Chest-register throat vowel morph on C3 (130.81 Hz, >= MIDI 43 -> zero synth sub)
    play_vocal_consort(
        c3_midi,
        dur=dur,
        vowel=vowel,
        target_vowel=target_vowel,
        vowel_dur=dur * 0.78,
        attack=att_val,
        sustain=sus_val,
        release=rel_val,
        cutoff=3800.0,
        amp=amp * 0.30,
        pan=inward_pan * 0.4,
        vibrato=False,
        humanize_ms=24,
    )

    # 2. Point-source acoustic diphonic whistle: silk fanyin (corr=+1.00) + flageolet + soft "oo"
    play_vocal_consort(
        focus_midi,
        dur=dur,
        vowel="u",
        target_vowel=None,
        attack=att_val + 0.06,
        sustain=sus_val,
        release=rel_val,
        cutoff=7200.0,
        amp=amp * 0.24,
        pan=inward_pan,
        vibrato=False,
        humanize_ms=22,
    )
    multisample(
        "viola_harmonics",
        focus_midi,
        dur=dur,
        attack=att_val + 0.06,
        sustain=sus_val * 0.94,
        release=rel_val,
        cutoff=8600.0,
        amp=amp * 0.68,
        pan=inward_pan * 0.6,
        humanize_ms=22,
    )
    multisample(
        "guqin",
        focus_midi,
        dur=min(dur, 2.8),
        attack=max(0.022, att_val * 0.32),
        sustain=min(sus_val, 1.45),
        release=max(0.68, min(rel_val, 1.55)),
        cutoff=9000.0,
        loop=False,
        amp=amp * 0.48,
        pan=inward_pan * 0.5,
        humanize_ms=24,
    )


def play_overtone_partial_bloom(partial_n, dur=5.5, amp=0.062, pan=0.0, f0_hz=C2_HZ, sustain=None):
    """
    Focused acoustic overtone partial blooming in mid-air above `f0_hz`:
    replaces the 4.2-12.5 kHz `synth="additive"` whistle with phase-coherent silk `guqin`
    *fanyin* (`corr=+1.000`), bowed `viola_harmonics` (`corr=+0.71..+0.88`), and beatless
    `choir_ooh` voices locked to the natural harmonic series.
    """
    freq = harmonic_hz(f0_hz, partial_n)
    harm_midi = hz_to_midi(freq)
    sus_val = sustain if sustain is not None else max(0.0, dur * 0.48)
    att_val = min(1.2, dur * 0.30)
    rel_val = max(1.0, dur * 0.42)
    inward_pan = float(pan) * 0.30
    # Upper voices tune a soft "oo" onto the overtone (no vibrato so it locks beatlessly to C2).
    play_vocal_consort(
        harm_midi,
        dur=dur,
        vowel="u",
        target_vowel=None,
        attack=att_val,
        sustain=sus_val,
        release=rel_val,
        cutoff=7400.0,
        amp=amp * 0.30,
        pan=inward_pan,
        vibrato=False,
        humanize_ms=22,
    )
    multisample(
        "viola_harmonics",
        harm_midi,
        dur=dur,
        attack=att_val + 0.06,
        sustain=sus_val * 0.92,
        release=rel_val,
        cutoff=8800.0,
        amp=amp * 0.60,
        pan=inward_pan * 0.6,
        humanize_ms=24,
    )
    multisample(
        "guqin",
        harm_midi,
        dur=min(dur, 2.8),
        attack=max(0.022, att_val * 0.32),
        sustain=min(sus_val, 1.45),
        release=max(0.68, min(rel_val, 1.55)),
        cutoff=9000.0,
        loop=False,
        amp=amp * 0.42,
        pan=inward_pan * 0.5,
        humanize_ms=25,
    )


def play_strings_theme_answer(amp_base=0.094, reprise_mode=False):
    """
    8-bar (32.0-beat) answer to "The Eleventh Song" (`THEME_ELEVENTH_SPEC`) played by
    Chinese Guqin (PAN_EAST_INNER = +0.22), Middle Eastern Oud (PAN_ME_INNER = -0.22),
    and Western Cello (PAN_WEST = 0.0) with natural string harmonics (`play_natural_harmonic`).

    In `reprise_mode=False` (Sub-phase 2B):
      - Phrase 1 (Bars 1–4): Oud and Guqin converse on the Just Intonation melody while
        natural harmonics ring at nodes 4, 5, 6, 8, 9 above C2 over a bowed Cello C2 pedal.
      - Phrase 2 (Bars 5–8): Cello bows the soaring consequent melody in Just Intonation
        while Guqin and Oud illuminate the harmonic nodes—converging on the 11th harmonic
        (11/8 = 359.73 Hz, node_n=11) at Bar 6!

    In `reprise_mode=True` (Sub-phase 3B, accompanying the Solo Voice reprise):
      - Cello bows the warm lower-octave counterpoint while Guqin and Oud weave natural
        harmonics at each cadence and harmonic node.
    """
    ratio_to_node = {
        (1, 1): (C2_HZ, 4),
        (9, 8): (C2_HZ, 9),
        (5, 4): (C2_HZ, 5),
        (3, 2): (C2_HZ, 6),
        (5, 3): (C2_HZ, 5),
        (2, 1): (C2_HZ, 8),
        (15, 8): (C2_HZ, 6),
        (9, 4): (C2_HZ, 9),
        (11, 8): (C1_HZ, 11),
    }

    reprise_viola_pillars = {
        4.0:  (9, 8,  4.0, 0.052),  # Bar 2: D3 (9/8) warm fifth-arch inner voice
        8.0:  (4, 3,  4.0, 0.055),  # Bar 3: F3 (4/3) subdominant cushion under A3-C4
        12.0: (3, 2,  4.0, 0.050),  # Bar 4: G3 (3/2) half-cadence repose
        16.0: (5, 4,  4.0, 0.056),  # Bar 5: E3 (5/4) warm major third under consequent leap
        20.0: (9, 8,  4.0, 0.062),  # Bar 6: D3 (9/8 = 9f) completing 6:9:11 under 11/8 climax
        24.0: (5, 4,  4.0, 0.052),  # Bar 7: E3 (5/4) stepwise descent support
        28.0: (3, 2,  4.0, 0.048),  # Bar 8: G3 (3/2) luminous tonic resolution
    }

    for idx, (bar_num, beat_off, num, den, dur_beats, _, _, _, weight) in enumerate(THEME_ELEVENTH_SPEC):
        midi_ji = ratio_to_midi(C4_HZ, num, den)
        # Gentle dynamic weight scaling so climax notes sing warmly without spiking transients
        eff_weight = 1.0 + 0.55 * (float(weight) - 1.0)
        dyn_amp = amp_base * eff_weight
        harm_f0, node_n = ratio_to_node.get((num, den), (C2_HZ, 6))

        if not reprise_mode:
            if bar_num <= 4:
                # Phrase 1 (Antecedent): Oud & Guqin dialogue + natural harmonics + C2 cello anchor
                if beat_off in (0.0, 8.0):
                    play_cello("C2", dur=7.5, amp=0.112, pan=PAN_WEST, vibrato=False)
                if idx % 2 == 0:
                    play_oud(midi_ji, dur=dur_beats * 1.15, amp=dyn_amp * 0.88, pan=PAN_ME_INNER)
                    if dur_beats >= 1.0:
                        play_natural_harmonic(
                            harm_f0,
                            node_n=node_n,
                            dur=dur_beats * 1.25,
                            attack=0.14,
                            amp=dyn_amp * 0.52,
                            pan=PAN_EAST_INNER,
                        )
                else:
                    play_guqin(midi_ji, dur=dur_beats * 1.25, amp=dyn_amp * 0.92, pan=PAN_EAST_INNER)
                    if dur_beats >= 1.0:
                        play_natural_harmonic(
                            harm_f0,
                            node_n=node_n,
                            dur=dur_beats * 1.25,
                            attack=0.14,
                            amp=dyn_amp * 0.50,
                            pan=PAN_ME_INNER,
                        )
            else:
                # Phrase 2 (Consequent): Cello bows JI melody while Guqin & Oud answer in harmonics
                play_cello(midi_ji, dur=dur_beats * 1.05, amp=dyn_amp * 0.96, pan=PAN_WEST, vibrato=True)
                if (num, den) == (11, 8):
                    # Bar 6 Climax: All three string traditions lock onto the 11th Harmonic!
                    play_natural_harmonic(
                        C1_HZ,
                        node_n=11,
                        dur=2.9,
                        attack=0.22,
                        amp=dyn_amp * 0.58,
                        pan=PAN_EAST_INNER,
                    )
                    play_oud(midi_ji, dur=2.8, amp=dyn_amp * 0.72, pan=PAN_ME_INNER)
                    play_guqin("C2", dur=3.4, amp=0.105, pan=PAN_EAST_INNER)
                elif dur_beats >= 1.0:
                    h_pan = PAN_EAST_INNER if idx % 2 == 0 else PAN_ME_INNER
                    play_natural_harmonic(
                        harm_f0,
                        node_n=node_n,
                        dur=dur_beats * 1.2,
                        attack=0.14,
                        amp=dyn_amp * 0.52,
                        pan=h_pan,
                    )
                    if beat_off in (16.0, 24.0):
                        play_oud("C2", dur=3.8, amp=0.096, pan=PAN_ME_INNER)
        else:
            # Reprise accompaniment (Sub-phase 3B): Cello two octaves down (C2-D3) under the voice
            # plus sparse Guqin/Oud harmonics.
            play_cello(midi_ji - 24.0, dur=dur_beats * 1.05, amp=dyn_amp * 0.82, pan=0.08, vibrato=True)
            if beat_off in reprise_viola_pillars:
                v_num, v_den, v_dur, v_amp = reprise_viola_pillars[beat_off]
                with _warm_grit_fx(distort=0.14, mix=0.18):
                    _sample_instrument_human(
                        "viola",
                        ratio_to_midi(C3_HZ, v_num, v_den),
                        dur=v_dur,
                        amp=v_amp,
                        pan=-0.10,
                        attack=0.45,
                        sustain=v_dur * 0.68,
                        release=0.95,
                        cutoff=4600,
                        humanize_ms=20,
                    )
            if (num, den) == (11, 8):
                play_natural_harmonic(
                    C1_HZ,
                    node_n=11,
                    dur=2.9,
                    attack=0.26,
                    amp=dyn_amp * 0.44,
                    pan=PAN_EAST_INNER,
                )
                play_oud(midi_ji, dur=2.8, amp=dyn_amp * 0.52, pan=PAN_ME_INNER)
            elif dur_beats >= 1.5:
                h_pan = PAN_ME_INNER if idx % 2 == 0 else PAN_EAST_INNER
                play_natural_harmonic(
                    harm_f0,
                    node_n=node_n,
                    dur=dur_beats * 1.2,
                    attack=0.16,
                    amp=dyn_amp * 0.48,
                    pan=h_pan,
                )
                if beat_off in (0.0, 8.0, 16.0, 24.0):
                    if int(beat_off) % 16 == 0:
                        play_guqin("C2", dur=3.8, amp=0.095, pan=PAN_EAST_INNER)
                    else:
                        play_oud("C2", dur=3.8, amp=0.092, pan=PAN_ME_INNER)

        sleep(dur_beats)


# ============================================================================
# MAIN TRACK: 67.5 BARS AT 60 BPM = 270.0 SECONDS (4:30)
# ============================================================================

with run_track(
    output_wav=OUTPUT_WAV,
    play_after=False,
    length=bars(67.5),
    tail="cut",
    gain_db=5.4,
):
    use_bpm(60)

    # Calibrated multi-stage master chain + intimate close-mic wooden clearing reflection
    with (
        fx("distortion", distort=0.035, mix=0.88, amp=1.36),
        fx(
            "eq",
            low_shelf=1.2,
            mid_gain=-4.6,
            high_shelf=0.0,
            low_freq=230.0,
            high_freq=820.0,
            amp=1.24,
        ),
        modern_master_bus(
            sub_db=0.0,
            mud_db=-0.8,
            air_db=-0.6,
            sub_hz=72.0,
            air_hz=4200.0,
            drive=1.01,
        ),
        clearing_bus(send=0.12),
    ):

        # --------------------------------------------------------------------
        # THREAD 1: REAL HUMAN BREATH & WIND SIGH ENSEMBLE
        # (Singers + Ney, Shakuhachi, French Horn, Bass Trombone in Clearing)
        # --------------------------------------------------------------------
        @in_thread(name="breath_winds")
        def breath_winds():
            # --- SECTION 1: ma_and_human_breath (Bars 1–15.5 | 62.0 beats) ---
            # Bars 1–1.5 (6.0 beats = 6.0s): Ma (Sacred Silence) with faint room decay
            play_clearing_residual_decay()
            sleep(bars(1.5))

            # Bars 1.5–15.5 (14 bars = 56.0 beats): 7 collective respiratory cycles (organic 7.5s–8.45s cycles summing to 56.0s)
            # Singers and wind players inhale and exhale using real human breath samples,
            # gradually awakening the shared C2/C3 fundamental out of pure breath.
            wind_breath_cycles = [
                # (breath_amp, wind_amp, add_brass, add_fifth, inhale_wait, exhale_wait)
                (0.24, 0.045, False, False, 2.40, 5.15),  # Cycle 1 (7.90s): human breath + first whisper of bamboo air
                (0.25, 0.072, False, False, 2.85, 5.25),  # Cycle 2 (8.45s): shakuhachi & ney air on C3
                (0.25, 0.095, True,  False, 2.50, 4.85),  # Cycle 3 (7.70s): bass trombone joins on C2 pedal breath
                (0.24, 0.110, True,  False, 2.90, 5.15),  # Cycle 4 (8.40s): deepening warm C2/C3 breath
                (0.24, 0.120, True,  True,  2.45, 4.90),  # Cycle 5 (7.70s): French horn adds pure 3rd partial G3
                (0.23, 0.125, True,  True,  2.80, 5.20),  # Cycle 6 (8.35s): full warm C2/C3/G3 wind choir
                (0.22, 0.115, True,  True,  2.65, 4.50),  # Cycle 7 (7.50s): steady C2 breath bed welcoming the solo voice
            ]
            for cycle_idx, (b_amp, w_amp, add_brass, add_fifth, inh_wait, exh_wait) in enumerate(wind_breath_cycles):
                # Collective Inhale
                play_breath_sample("in", dur=inh_wait, amp=b_amp, pan=-0.16)
                if add_brass and cycle_idx >= 3:
                    # Continuous warm C2 pedal across the inhale so the low fundamental never drops out
                    play_bass_trombone(
                        "C2",
                        dur=inh_wait + 1.8,
                        attack=0.9,
                        sustain=inh_wait + 0.4,
                        release=1.8,
                        amp=w_amp * 0.28,
                        pan=0.10,
                    )
                sleep(0.35)
                play_breath_sample("in", dur=inh_wait - 0.10, amp=b_amp * 0.90, pan=0.16)
                sleep(inh_wait)

                # Collective Exhale
                play_breath_sample("out", dur=min(3.4, exh_wait * 0.65), amp=b_amp * 1.05, pan=0.0)
                is_final_intro_cycle = (cycle_idx == len(wind_breath_cycles) - 1)
                wind_exh_dur = (exh_wait + 2.6) if is_final_intro_cycle else (exh_wait - 0.35)
                wind_exh_extra = {"sustain": exh_wait + 2.0, "release": 2.4} if is_final_intro_cycle else {}
                if w_amp > 0.0:
                    play_shakuhachi("C3", dur=wind_exh_dur, amp=w_amp, pan=PAN_EAST_INNER, **wind_exh_extra)
                    play_ney("C3", dur=wind_exh_dur, amp=w_amp * 0.68, pan=PAN_ME_INNER, **wind_exh_extra)
                if add_brass:
                    play_bass_trombone(
                        "C2",
                        dur=exh_wait + 1.4,
                        attack=1.0,
                        sustain=exh_wait,
                        release=2.0,
                        amp=w_amp * 0.32,
                        pan=0.10,
                    )
                if add_fifth:
                    horn_note = harmonic_midi(C2_HZ, 3) if cycle_idx % 2 == 0 else "C3"
                    play_french_horn(
                        horn_note,
                        dur=wind_exh_dur if is_final_intro_cycle else (exh_wait - 0.50),
                        amp=w_amp * 0.52,
                        pan=-0.10,
                        **wind_exh_extra,
                    )
                sleep(exh_wait)

            # --- SECTION 2: unison_vowel_and_overtone_rainbow (Bars 15.5–39.5 | 24 bars = 96.0 beats) ---
            # Sub-phase 2A (8 bars = 32.0 beats | 1:02–1:34): Solo Voice sings "The Eleventh Song" over C2 drone
            # UNDECORATED first statement: only breath + a low trombone C2 pedal under Phrase 1;
            # a single soft shakuhachi C3 joins for Phrase 2. The French horn is withheld here
            # so the Chamber Reprise (3B) can bloom into the full wind choir.
            for idx in range(4):
                play_breath_sample("in", dur=1.9, amp=0.15, pan=-0.14 if idx % 2 == 0 else 0.14)
                # p04: the trombone rests under the first solo statement; the bowed cello C2
                # (strings_harmonics) carries the pedal alone. The trombone re-enters in 2B.
                sleep(2.0)
                if idx >= 2:
                    play_shakuhachi("C3", dur=9.4, attack=1.6, sustain=6.4, release=2.4, amp=0.058, pan=PAN_EAST_INNER)
                sleep(6.0)

            # Sub-phase 2B (8 bars = 32.0 beats | 1:34–2:06): Guqin, Oud, and Cello answer in natural harmonics
            # Gentle respiratory tide + warm C2 pedal and Ney/Shakuhachi echo
            for idx in range(4):
                play_breath_sample("out" if idx % 2 == 0 else "in", dur=2.0, amp=0.17, pan=0.0)
                play_bass_trombone("C2", dur=9.4, attack=1.2, sustain=6.8, release=2.4, amp=0.038, pan=0.10)
                sleep(2.0)
                if idx == 2:
                    # Bar 5–6 of the Strings Answer: Ney and Shakuhachi softly echo the 3/2 fifth & C3
                    play_shakuhachi(
                        harmonic_midi(C2_HZ, 3),
                        dur=9.4,
                        attack=1.2,
                        sustain=6.8,
                        release=2.4,
                        amp=0.080,
                        pan=PAN_EAST_INNER,
                    )
                    play_ney("C3", dur=9.4, attack=1.2, sustain=6.8, release=2.4, amp=0.052, pan=PAN_ME_INNER)
                else:
                    play_shakuhachi(
                        "C3",
                        dur=9.4,
                        attack=1.2,
                        sustain=6.8,
                        release=2.4,
                        amp=0.080,
                        pan=PAN_EAST_INNER,
                    )
                    play_ney("C3", dur=9.4, attack=1.2, sustain=6.8, release=2.4, amp=0.050, pan=PAN_ME_INNER)
                sleep(6.0)

            # Sub-phase 2C (8 bars = 32.0 beats | 2:06–2:38): Overtone Rainbow support
            rainbow_partials = [3, 5, 7, 11]
            for idx, p_n in enumerate(rainbow_partials):
                play_breath_sample("in", dur=1.9, amp=0.17, pan=-0.15 if idx % 2 == 0 else 0.15)
                play_bass_trombone("C2", dur=9.4, attack=1.2, sustain=6.8, release=2.4, amp=0.038, pan=0.10)
                sleep(2.0)
                harm_pitch = harmonic_midi(C1_HZ if p_n == 11 else C2_HZ, p_n)
                play_french_horn("C3", dur=9.4, attack=1.2, sustain=6.8, release=2.4, amp=0.050, pan=-0.10)
                play_shakuhachi(
                    harm_pitch,
                    dur=9.4,
                    attack=1.2,
                    sustain=6.8,
                    release=2.4,
                    amp=0.076,
                    pan=PAN_EAST_INNER,
                )
                play_ney(harm_pitch, dur=9.4, attack=1.2, sustain=6.8, release=2.4, amp=0.050, pan=PAN_ME_INNER)
                sleep(6.0)

            # --- SECTION 3: covenant_of_natural_harmonics (Bars 39.5–67.5 | 28 bars = 112.0 beats) ---
            # 14 two-bar cycles (14 * 8.0 = 112.0 beats):
            #   Cycles 0–3  (8 bars): Sub-phase 3A (Nodes 2..11 harmonic dialogue)
            #   Cycles 4–7  (8 bars): Sub-phase 3B (Chamber Reprise of "The Eleventh Song")
            #   Cycles 8–13 (12 bars): Sub-phase 3C (Full-Circle Consonance & Clearing Coda)
            covenant_wind_nodes = [
                3, 5, 7, 11,    # 3A: ascending overtone pillars
                3, 4, 11, 3,    # 3B: supporting the chamber theme reprise
                5, 7, 11, 6,    # 3C: full-circle consonance
                3, 2,           # Final 4 bars: settling back to 3f (G3) and 2f (C3)
            ]
            for idx, p_n in enumerate(covenant_wind_nodes):
                fade = 1.0 if idx < 10 else max(0.42, 1.0 - (idx - 9) * 0.13)
                is_last = (idx == 13)
                # Gentle wind taper on the final cycle of 3A (idx == 3, 182.0–190.0s)
                # so the solo voice's return at 190.0s emerges from a hushed clearing
                cycle_scale = 0.78 if idx == 3 else fade

                play_breath_sample(
                    "in" if idx % 2 == 0 else "out",
                    dur=1.8,
                    amp=0.16 * cycle_scale,
                    pan=-0.12 if idx % 2 == 0 else 0.12,
                )
                if not is_last:
                    play_bass_trombone(
                        "C2",
                        dur=7.6 if idx == 3 else 9.4,
                        attack=1.2,
                        sustain=5.2 if idx == 3 else 6.8,
                        release=2.0 if idx == 3 else 2.4,
                        amp=0.038 * cycle_scale,
                        pan=0.10,
                    )
                sleep(2.0)

                w_dur = 3.8 if is_last else (7.2 if idx == 3 else 9.4)
                w_att = 1.0 if is_last else 1.2
                w_sus = 2.0 if is_last else (4.8 if idx == 3 else 6.8)
                w_rel = 2.0 if idx == 3 else 2.4
                if is_last:
                    play_bass_trombone(
                        "C2",
                        dur=w_dur,
                        attack=w_att,
                        sustain=w_sus,
                        release=w_rel,
                        amp=0.034 * fade,
                        pan=0.10,
                    )
                harm_pitch = harmonic_midi(C1_HZ if p_n >= 9 else C2_HZ, p_n)
                play_shakuhachi(
                    harm_pitch,
                    dur=w_dur,
                    attack=w_att,
                    sustain=w_sus,
                    release=w_rel,
                    amp=0.078 * cycle_scale,
                    pan=PAN_EAST_INNER,
                )
                play_ney(
                    harm_pitch,
                    dur=w_dur,
                    attack=w_att,
                    sustain=w_sus,
                    release=w_rel,
                    amp=0.050 * cycle_scale,
                    pan=PAN_ME_INNER,
                )
                if 4 <= idx < 8:
                    # Chamber Reprise: the horn (withheld in 2A) now sounds in every cycle,
                    # alternating G3 (3f) and C3 (2f) under the full circle's song
                    play_french_horn(
                        harmonic_midi(C2_HZ, 3) if idx % 2 == 0 else "C3",
                        dur=w_dur,
                        attack=w_att,
                        sustain=w_sus,
                        release=w_rel,
                        amp=0.060,
                        pan=-0.10,
                    )
                elif idx % 2 == 0:
                    play_french_horn(
                        harmonic_midi(C2_HZ, 3),
                        dur=w_dur,
                        attack=w_att,
                        sustain=w_sus,
                        release=w_rel,
                        amp=0.050 * cycle_scale,
                        pan=-0.10,
                    )
                sleep(6.0)

        # --------------------------------------------------------------------
        # THREAD 2: THE 60 BPM HEARTBEAT PULSE (TAIKO & DAF IN CLEARING)
        # --------------------------------------------------------------------
        @in_thread(name="heartbeat_drums")
        def heartbeat_drums():
            # --- SECTION 1: ma_and_human_breath (Bars 1–15.5 | 62.0 beats) ---
            # Exact 6.0s silence (Bars 1–1.5 = 6.0 beats) before the first breath and taiko heartbeat
            sleep(bars(1.5))

            # Bars 1.5–15.5 (14 bars = 56.0 beats | 0:06–1:02):
            # The 60 BPM (1 Hz) heartbeat emerges softly with the first breath and steadies the clearing
            heartbeat_intro_scales = [
                0.38, 0.46, 0.54, 0.62, 0.70, 0.76, 0.82,
                0.86, 0.90, 0.92, 0.94, 0.95, 0.92, 0.88,
            ]
            for bar_idx, scale in enumerate(heartbeat_intro_scales):
                if bar_idx < 4:
                    play_palm_heartbeat_bar(
                        amp_scale=scale,
                        include_tak=(bar_idx >= 3),
                        bar_idx=bar_idx,
                    )
                else:
                    play_heartbeat_bar(amp_scale=scale, include_tak=(bar_idx >= 3))

            # --- SECTION 2: unison_vowel_and_overtone_rainbow (Bars 15.5–39.5 | 24 bars = 96.0 beats) ---
            # Sub-phase 2A (8 bars): Drums rest for the first 6 bars while the Solo Voice sings
            # "The Eleventh Song" unadorned over the C2 drone, then enter softly on bars 7–8
            sleep(bars(6))
            for bar_idx in range(6, 8):
                play_heartbeat_bar(amp_scale=0.52, include_tak=(bar_idx % 2 == 1))

            # Sub-phase 2B (8 bars): Warm pulse under the Guqin, Oud & Cello Harmonic Answer
            for bar_idx in range(8):
                play_heartbeat_bar(amp_scale=0.78, include_tak=True)

            # Sub-phase 2C (8 bars): Full warm pulse supporting the Khoomei Overtone Rainbow
            for bar_idx in range(8):
                play_heartbeat_bar(amp_scale=0.86, include_tak=True)

            # --- SECTION 3: covenant_of_natural_harmonics (Bars 39.5–67.5 | 28 bars = 112.0 beats) ---
            # 28 bars of 1 Hz heartbeat, tapering across Bars 7–8 of Sub-phase 3A (bar_idx 6–7, 182–190s)
            # before resting during Sub-phase 3B (bars 8–11, Chamber Reprise Phrase 1)
            for bar_idx in range(28):
                if bar_idx == 6:
                    # Bar 7 of 3A (182–186s): heartbeat begins to hush as the 11th harmonic settles
                    play_heartbeat_bar(amp_scale=0.66, include_tak=True)
                    continue
                if bar_idx == 7:
                    # Bar 8 of 3A (186–190s): soft cadential heartbeat yielding the floor to the Solo Voice
                    play_heartbeat_bar(amp_scale=0.44, include_tak=False, final_bar=True)
                    continue
                if 8 <= bar_idx < 12:
                    # Reprise Phrase 1 floats beatless
                    sleep(bars(1))
                    continue
                if 12 <= bar_idx < 14:
                    # Reprise Phrase 2: the heartbeat returns softly, carrying the circle into 11/8
                    play_heartbeat_bar(amp_scale=(0.50, 0.66)[bar_idx - 12], include_tak=False)
                    continue
                fade = 1.0 if bar_idx < 21 else max(0.32, 1.0 - (bar_idx - 20) * 0.09)
                is_final = (bar_idx == 27)
                play_heartbeat_bar(
                    amp_scale=0.84 * fade,
                    include_tak=(bar_idx < 24),
                    final_bar=is_final,
                )

        # --------------------------------------------------------------------
        # THREAD 3: SOLO SAMPLED VOICE & WORDLESS VOCAL CONSORT (CENTER CLEARING)
        # ("The Eleventh Song" Solo Statement + C2/C3 Unison Vowel Drone)
        # --------------------------------------------------------------------
        @in_thread(name="vocal_consort")
        def vocal_consort():
            # --- SECTION 1: ma_and_human_breath (Bars 1–15.5 | 62.0 beats) ---
            # Bars 1–7.5 (30.0 beats | 0:00–0:30): Silence while breath and heartbeat gather
            sleep(bars(7.5))

            # Bars 7.5–15.5 (8 bars = 32.0 beats | 0:30–1:02):
            # Out of the singers' exhales, a closed-lip humming drone (`vowel="m"`) emerges on C2 & C3
            for hum_idx, hum_amp in enumerate((0.036, 0.044, 0.050, 0.056)):
                is_last_hum = (hum_idx == 3)
                play_c2_vocal_drone(
                    dur=7.8 if is_last_hum else 9.2,
                    vowel="m",
                    amp_base=hum_amp,
                    include_c3=(hum_idx >= 1),
                    include_fifth=(hum_idx >= 2),
                    include_eleventh=False,
                    sustain=6.0 if is_last_hum else None,
                    release=1.6 if is_last_hum else None,
                    sample_scale=0.85 if is_last_hum else 1.65,
                )
                sleep(bars(2))

            # --- SECTION 2: unison_vowel_and_overtone_rainbow (Bars 15.5–39.5 | 24 bars = 96.0 beats) ---
            # SUB-PHASE 2A (Bars 15.5–23.5 | 8 bars = 32.0 beats | 1:02–1:34):
            # One solo center voice (`play_solo_clearing_voice`, center pan=0.0) sings "The Eleventh Song"
            # (`THEME_ELEVENTH`, version="ji") plainly and unadorned over the C2 (65.41 Hz) drone,
            # revealing the true 11th harmonic (11/8 = 359.73 Hz, 551.3c) on Bar 6!

            # Phrase 1 (Antecedent, 4 bars = 16.0 beats): C2 hum under Solo Voice
            play_c2_vocal_drone(
                dur=17.2,
                vowel="m",
                amp_base=0.046,
                include_c3=False,  # p03: leave the C3-D4 octave to the solo singer
                include_fifth=False,
                include_eleventh=False,
                sustain=15.2,
                release=1.6,
                sample_scale=0.62,
            )
            sleep(bars(4))

            # Phrase 2 (Consequent, 4 bars = 16.0 beats): C2/G3 vowel drone under Solo Voice 11/8 climax
            play_c2_vocal_drone(
                dur=17.2,
                vowel="o",
                amp_base=0.048,
                include_c3=False,  # p03: leave the C3-D4 octave to the solo singer
                include_fifth=True,
                include_eleventh=False,
                sustain=15.2,
                release=1.6,
                sample_scale=0.62,
            )
            sleep(bars(4))

            # SUB-PHASE 2B (Bars 23.5–31.5 | 8 bars = 32.0 beats | 1:34–2:06):
            # Full 8-voice Consort answers the Solo Voice with living diphthong vowel morphs
            # and pure Just Intonation upper overtones (4f=C4, 5f=E4 [386.3c], 6f=G4, 11f=F+4)
            phase_2b_consort = [
                ("m", "o", (4, 5), False),
                ("o", "a", (4, 5, 6), False),
                ("a", "o", (4, 6), True),
                ("o", "m", (4, 5), False),
            ]
            for bar_pair, (v_start, v_end, up_parts, inc_11) in enumerate(phase_2b_consort):
                play_c2_vocal_drone(
                    dur=9.2,
                    vowel=v_start,
                    target_vowel=v_end,
                    amp_base=0.062,
                    include_c3=True,
                    include_fifth=True,
                    include_eleventh=inc_11,
                    upper_partials=up_parts,
                    consort_lift=1.16,
                )
                sleep(bars(2))

            # SUB-PHASE 2C (Bars 31.5–39.5 | 8 bars = 32.0 beats | 2:06–2:38):
            # Unison vowel-cavity morph (m -> u -> o -> a -> o) blooming into upper JI partials
            rainbow_vowels = [
                ("m", "u", 0.062, True, False, (4, 5)),
                ("u", "o", 0.066, True, False, (4, 5, 6)),
                ("o", "a", 0.070, True, True,  (4, 5, 6)),
                ("a", "o", 0.068, True, True,  (4, 5, 6)),
            ]
            for v_start, v_end, c_amp, inc_5th, inc_11th, up_parts in rainbow_vowels:
                play_c2_vocal_drone(
                    dur=9.2,
                    vowel=v_start,
                    target_vowel=v_end,
                    amp_base=c_amp,
                    include_c3=True,
                    include_fifth=inc_5th,
                    include_eleventh=inc_11th,
                    upper_partials=up_parts,
                    consort_lift=1.16,
                )
                sleep(bars(2))

            # --- SECTION 3: covenant_of_natural_harmonics (Bars 39.5–67.5 | 28 bars = 112.0 beats) ---
            # Sub-phase 3A (8 bars = 32.0 beats | 2:38–3:10): Beatless 5-voice JI choral halo
            # tapering on idx == 3 (182-190s) to preserve the hushed handoff to the Solo Voice
            phase_3a_consort = [
                ("o", "a", (4, 5)),
                ("a", "o", (4, 5, 6)),
                ("o", "a", (4, 6)),
                ("o", "m", (4,)),
            ]
            for idx, (v_start, v_end, up_parts) in enumerate(phase_3a_consort):
                is_last_3a = (idx == 3)
                play_c2_vocal_drone(
                    dur=7.8 if is_last_3a else 9.2,
                    vowel=v_start,
                    target_vowel=v_end,
                    amp_base=0.056 if is_last_3a else 0.064,
                    include_c3=True,
                    include_fifth=True,
                    include_eleventh=(idx == 2),
                    upper_partials=up_parts,
                    consort_lift=0.95 if is_last_3a else 1.14,
                    sustain=5.8 if is_last_3a else None,
                    release=1.6 if is_last_3a else None,
                    sample_scale=0.82 if is_last_3a else 1.65,
                )
                sleep(bars(2))

            # Sub-phase 3B (8 bars = 32.0 beats | 3:10–3:42):
            # Luminous Chamber Reprise of "The Eleventh Song" (Solo Voice + Cello + Guqin/Oud Harmonics)
            play_c2_vocal_drone(
                dur=17.2,
                vowel="o",
                amp_base=0.048,
                include_c3=False,  # p03: leave the C3-D4 octave to the solo singer
                include_fifth=True,
                include_eleventh=False,
                sustain=15.2,
                release=1.6,
                sample_scale=0.62,
            )
            sleep(bars(4))

            play_c2_vocal_drone(
                dur=17.2,
                vowel="a",
                amp_base=0.054,
                include_c3=False,  # p03: leave the C3-D4 octave to the solo singer
                include_fifth=True,
                include_eleventh=False,
                sustain=15.2,
                release=1.6,
                sample_scale=0.62,
            )
            sleep(bars(4))

            # Sub-phase 3C (12 bars = 48.0 beats | 3:42–4:30):
            # Luminous 4:5:6:11 vocal overtone halo bridging warmly into Movement V (Symbiosis)
            coda_consort = [
                ("a", "o", (4, 5, 6)),
                ("o", "a", (4, 5, 6)),
                ("a", "o", (4, 5, 6)),
                ("o", "u", (4, 5)),
                ("u", "m", (4, 5)),
                ("m", None, (4,)),
            ]
            for idx, (v_start, v_end, up_parts) in enumerate(coda_consort):
                fade = 1.0 if idx < 2 else max(0.48, 1.0 - (idx - 1) * 0.11)
                is_last = (idx == 5)
                play_c2_vocal_drone(
                    dur=5.6 if is_last else 9.2,
                    vowel=v_start,
                    target_vowel=v_end,
                    amp_base=0.058 * fade,
                    include_c3=True,
                    include_fifth=(idx < 5),
                    include_eleventh=(idx >= 1),
                    upper_partials=up_parts,
                    consort_lift=1.06 if not is_last else 1.00,
                    sustain=2.6 if is_last else None,
                    release=3.4 if is_last else None,
                )
                sleep(bars(2))

        # --------------------------------------------------------------------
        # THREAD 3a: RECORDED HUMAN SOLO VOICE (`audio/mvt4-vocal.mp3`, Take 2 Natural)
        # Sings "The Eleventh Song" in Sub-phase 2A (Bars 15.5–23.5 | 1:02–1:34)
        # and returns in the Sub-phase 3B Chamber Reprise (Bars 47.5–55.5 | 3:10–3:42).
        # --------------------------------------------------------------------
        @in_thread(name="vocal_consort")
        def solo_clearing_voice():
            # Bars 1–15.5 (62.0 beats | 0:00–1:02): Rest during Section 1
            sleep(bars(15.5))

            # Sub-phase 2A (Bars 15.5–23.5 | 8 bars = 32.0 beats | 1:02–1:34):
            # First solo statement of "The Eleventh Song" over the C2/C3 humming drone.
            # Placed in the exact same wooden room as the drummers (`clearing_bus`: room=0.52,
            # damp=0.68), but further back (higher room-to-direct ratio `mix=0.26` + `send=0.14`,
            # gentle distance high-frequency roll-off `lpf=5600 Hz`, and reduced proximity bass boost).
            with (
                fx("reverb", room=0.52, damp=0.68, mix=0.26),
                fx("compressor", threshold_db=-24.2, ratio=2.5, attack=0.018, release=0.18, makeup_db=0.0),
                fx("lpf", cutoff=5600.0),
                fx("hpf", cutoff="120hz"),
                fx(
                    "eq",
                    low_shelf=-0.8,
                    mid_gain=-3.5,
                    mid_freq=920.0,
                    mid_q=1.1,
                    high_shelf=-0.8,
                    low_freq=220.0,
                    high_freq=3000.0,
                ),
            ):
                play_solo_clearing_voice(gain_scale=1.32, pan=0.0, with_circle_voice=False)

            # Bars 23.5–47.5 (24 bars = 96.0 beats | 1:34–3:10):
            # Rest during 2B (Strings Answer), 2C (Overtone Rainbow), and 3A (Harmonic Nodes)
            sleep(bars(24))

            # Sub-phase 3B (Bars 47.5–55.5 | 8 bars = 32.0 beats | 3:10–3:42):
            # Luminous Chamber Reprise of "The Eleventh Song" with second human singer joining on Bar 2
            with (
                fx("reverb", room=0.76, damp=0.50, mix=0.30),
                fx("compressor", threshold_db=-24.2, ratio=2.5, attack=0.018, release=0.18, makeup_db=0.0),
                fx("hpf", cutoff="110hz"),
                fx(
                    "eq",
                    low_shelf=2.6,
                    mid_gain=-3.5,
                    mid_freq=920.0,
                    mid_q=1.1,
                    high_shelf=2.4,
                    low_freq=250.0,
                    high_freq=2500.0,
                ),
            ):
                play_solo_clearing_voice(gain_scale=1.10, pan=0.0, with_circle_voice=True)

        # --------------------------------------------------------------------
        # THREAD 3b: THE CIRCLE JOINS THE SONG (Chamber Reprise only, Bars 47.5–55.5)
        # In 2A the theme was one voice alone; in the reprise the second human singer
        # (`mvt4-vocal-2.mp3`) joins on Bar 2 while the wordless choir sings
        # sustained 4-beat Just Intonation harmonic pillars crowning the Bar 6 11/8 climax.
        # --------------------------------------------------------------------
        @in_thread(name="vocal_consort")
        def vocal_consort_circle():
            sleep(bars(47.5))
            # Bar 1 of 3B (190.0-194.0s): Solo voice begins Phrase 1 unadorned
            sleep(bars(1))

            # Bars 2-4 of 3B (194.0-206.0s): Sustained 4-beat JI choral pillars under Phrase 1
            phrase1_pillars = [
                # (low_midi, high_midi, v_start, v_end, amp_val)
                (ratio_to_midi(C3_HZ, 3, 2), ratio_to_midi(C4_HZ, 9, 8), "m", "o", 0.028),  # Bar 2: G3 + D4
                (ratio_to_midi(C3_HZ, 5, 3), ratio_to_midi(C4_HZ, 5, 4), "o", "a", 0.032),  # Bar 3: A3 + E4
                (ratio_to_midi(C3_HZ, 3, 2), ratio_to_midi(C4_HZ, 5, 4), "o", None, 0.030), # Bar 4: G3 + E4 half-cadence
            ]
            for low_m, high_m, v_s, v_e, c_amp in phrase1_pillars:
                play_vocal_consort(
                    low_m,
                    dur=4.2,
                    vowel=v_s,
                    target_vowel=v_e,
                    attack=0.75,
                    sustain=2.6,
                    release=1.2,
                    amp=c_amp,
                    pan=-0.14,
                    vibrato=False,
                    humanize_ms=26,
                    amp_scale=0.82,
                )
                play_vocal_consort(
                    high_m,
                    dur=4.2,
                    vowel=v_s,
                    target_vowel=v_e,
                    attack=0.80,
                    sustain=2.6,
                    release=1.2,
                    amp=c_amp * 0.88,
                    pan=0.14,
                    vibrato=False,
                    humanize_ms=26,
                    amp_scale=0.82,
                )
                sleep(bars(1))

            @in_thread(name="vocal_consort")
            def circle_unison():
                # Phrase 2 upper JI harmonic crown (Bars 5-8 of 3B, 206.0-222.0s)
                phrase2_upper = [
                    (ratio_to_midi(C4_HZ, 3, 2),  "o", "a",  0.032),  # Bar 5: G4 (3/2)
                    (harmonic_midi(C1_HZ, 11),    "a", "o",  0.038),  # Bar 6: F+4 (11/8, The 11th Harmonic!)
                    (ratio_to_midi(C4_HZ, 5, 4),  "o", None, 0.030),  # Bar 7: E4 (5/4)
                    (ratio_to_midi(C4_HZ, 1, 1),  "o", "m",  0.028),  # Bar 8: C4 (1/1)
                ]
                for high_m, v_s, v_e, u_amp in phrase2_upper:
                    play_vocal_consort(
                        high_m,
                        dur=4.2,
                        vowel=v_s,
                        target_vowel=v_e,
                        attack=0.75,
                        sustain=2.6,
                        release=1.3,
                        amp=u_amp,
                        pan=0.14,
                        vibrato=False,
                        humanize_ms=24,
                        amp_scale=0.82,
                    )
                    sleep(bars(1))

            # Phrase 2 lower JI harmonic pillars (Bars 5-8 of 3B, 206.0-222.0s)
            phrase2_lower = [
                (ratio_to_midi(C4_HZ, 1, 1), None,                        "o", "a",  0.034),  # Bar 5: C4
                (ratio_to_midi(C3_HZ, 3, 2), ratio_to_midi(C4_HZ, 9, 8),  "a", "o",  0.036),  # Bar 6: G3 (6f) + D4 (9f) locking 6:9:11!
                (ratio_to_midi(C3_HZ, 5, 3), None,                        "o", None, 0.032),  # Bar 7: A3 (5/3)
                (ratio_to_midi(C3_HZ, 3, 2), None,                        "o", "m",  0.028),  # Bar 8: G3 (3/2)
            ]
            for low_m, mid_m, v_s, v_e, l_amp in phrase2_lower:
                play_vocal_consort(
                    low_m,
                    dur=4.2,
                    vowel=v_s,
                    target_vowel=v_e,
                    attack=0.75,
                    sustain=2.6,
                    release=1.3,
                    amp=l_amp,
                    pan=-0.14,
                    vibrato=False,
                    humanize_ms=26,
                    amp_scale=0.82,
                )
                if mid_m is not None:
                    play_vocal_consort(
                        mid_m,
                        dur=4.2,
                        vowel=v_s,
                        target_vowel=v_e,
                        attack=0.80,
                        sustain=2.6,
                        release=1.3,
                        amp=l_amp * 0.88,
                        pan=0.0,
                        vibrato=False,
                        humanize_ms=26,
                        amp_scale=0.82,
                    )
                sleep(bars(1))

        # --------------------------------------------------------------------
        # THREAD 4: KHOOMEI DIPHONIC OVERTONE SINGERS & PARTIAL RAINBOW
        # (Partials 2f..11f above C2 = 65.406 Hz)
        # --------------------------------------------------------------------
        @in_thread(name="khoomei_overtones")
        def khoomei_overtones():
            # --- SECTION 1: ma_and_human_breath (Bars 1–15.5 | 62.0 beats) ---
            # Bars 1–9.5 (38.0 beats | 0:00–0:38): Silence while breath and heartbeat establish the clearing
            sleep(bars(9.5))

            # Bars 9.5–15.5 (6 bars = 24.0 beats | 0:38–1:02): Quiet throat fundamental warm-up on C2 (2f & 3f)
            for k_idx, (h_n, k_amp) in enumerate(((2, 0.034), (2, 0.042), (3, 0.046))):
                play_khoomei(
                    f0_hz=C2_HZ,
                    harmonic_n=h_n,
                    dur=7.4,
                    vowel="u",
                    target_vowel="o",
                    amp=k_amp,
                    pan=-0.12 if k_idx % 2 == 0 else 0.12,
                )
                sleep(bars(2))

            # --- SECTION 2: unison_vowel_and_overtone_rainbow (Bars 15.5–39.5 | 24 bars = 96.0 beats) ---
            # Sub-phase 2A (8 bars = 32.0 beats): Solo Voice Theme
            # Warm C2 throat fundamental under Phrase 1, then 11f overtone bloom on Bar 6
            # Undecorated: only a faint throat fundamental under Phrase 1. No 11f bloom on Bar 6 —
            # the solo voice reveals the 11th harmonic ALONE; the overtone singers answer it
            # later (2B, 2C) and join it fully in the Chamber Reprise (3B).
            play_khoomei(
                f0_hz=C2_HZ,
                harmonic_n=3,
                dur=15.0,
                vowel="o",
                target_vowel="o",
                amp=0.032,
                pan=-0.14,
            )
            sleep(bars(8))

            # Sub-phase 2B (8 bars = 32.0 beats): Strings Harmonic Answer
            play_khoomei(
                f0_hz=C2_HZ,
                harmonic_n=5,
                dur=15.0,
                vowel="o",
                target_vowel="a",
                amp=0.042,
                pan=0.14,
            )
            sleep(bars(5))
            play_khoomei(
                f0_hz=C1_HZ,
                harmonic_n=11,
                dur=5.2,
                vowel="o",
                target_vowel="a",
                amp=0.046,
                pan=0.0,
            )
            sleep(bars(3))

            # Sub-phase 2C (8 bars = 32.0 beats | 2:06–2:38):
            # Out of the shared C2 fundamental, the natural harmonic series blooms upward to 11f
            khoomei_rainbow_plan = [
                ("u", "o", [3, 5],    False),  # Bars 1–2: 3f (G3, 702c) & 5f (E4, 386c Just 3rd)
                ("o", "a", [6, 7],    False),  # Bars 3–4: 6f (G4) & 7f (Bb4, 969c Septimal 7th)
                ("a", "e", [8, 9],    True),   # Bars 5–6: 8f (C5), 9f (D5, 204c) + 11f (F+4)
                ("e", "i", [10, 11],  True),   # Bars 7–8: 10f (E5) & 11f (F+5, 551c 11th Harmonic!)
            ]
            for v_from, v_to, partials_list, inc_11th in khoomei_rainbow_plan:
                for p_idx, p_n in enumerate(partials_list):
                    pan_pos = -0.16 if p_idx % 2 == 0 else 0.16
                    play_khoomei(
                        f0_hz=C2_HZ,
                        harmonic_n=p_n,
                        dur=7.2,
                        vowel=v_from,
                        target_vowel=v_to,
                        amp=0.048 if p_n != 11 else 0.056,
                        pan=pan_pos,
                    )
                    play_overtone_partial_bloom(
                        partial_n=p_n,
                        dur=6.4,
                        amp=0.062 if p_n != 11 else 0.074,
                        pan=-pan_pos * 0.8,
                    )
                if inc_11th:
                    play_khoomei(
                        f0_hz=C1_HZ,
                        harmonic_n=11,
                        dur=7.2,
                        vowel=v_from,
                        target_vowel=v_to,
                        amp=0.050,
                        pan=0.0,
                    )
                sleep(bars(2))

            # --- SECTION 3: covenant_of_natural_harmonics (Bars 39.5–67.5 | 28 bars = 112.0 beats) ---
            # 14 two-bar cycles (14 * 8.0 = 112.0 beats)
            covenant_vowels = [
                ("u", "o"), ("o", "a"), ("a", "e"), ("e", "i"),
                ("o", "a"), ("a", "o"), ("o", "i"), ("i", "a"),
                ("a", "o"), ("o", "u"), ("u", "o"), ("o", "a"),
                ("a", "o"), ("o", "u"),
            ]
            covenant_khoomei_nodes = [
                5, 6, 7, 11,
                5, 9, 11, 6,
                7, 9, 11, 7,
                5, 11,
            ]
            for idx in range(14):
                v_from, v_to = covenant_vowels[idx]
                k_node = covenant_khoomei_nodes[idx]
                fade = 1.0 if idx < 10 else max(0.42, 1.0 - (idx - 9) * 0.13)
                is_last = (idx == 13)
                k_dur = 5.5 if is_last else 7.2
                k_sus = 2.8 if is_last else 4.2

                play_khoomei(
                    f0_hz=C2_HZ,
                    harmonic_n=k_node,
                    dur=k_dur,
                    sustain=k_sus,
                    vowel=v_from,
                    target_vowel=v_to,
                    amp=0.048 * fade,
                    pan=-0.15 if idx % 2 == 0 else 0.15,
                )
                if k_node == 11 or idx >= 8:
                    play_overtone_partial_bloom(
                        partial_n=11,
                        dur=5.2 if is_last else 6.5,
                        sustain=2.5 if is_last else 3.2,
                        amp=0.064 * fade,
                        pan=0.0,
                    )
                sleep(bars(2))

        # --------------------------------------------------------------------
        # THREAD 5: THE COVENANT OF NATURAL HARMONICS (GUQIN, OUD, CELLO)
        # (C2 Drone Support -> Harmonic Theme Answer -> Nodes 1/2 .. 1/11)
        # --------------------------------------------------------------------
        @in_thread(name="strings_harmonics")
        def strings_harmonics():
            # --- SECTION 1: ma_and_human_breath (Bars 1–15.5 | 62.0 beats) ---
            # Bars 1–9.5 (38.0 beats | 0:00–0:38): Strings listen in silence as the circle gathers
            sleep(bars(9.5))

            # Bars 9.5–15.5 (6 bars = 24.0 beats | 0:38–1:02):
            # Soft open C2 resonance from Cello, Guqin, and Oud welcoming the solo voice
            for s_idx in range(3):
                play_cello("C2", dur=7.4, amp=0.095 + 0.010 * s_idx, pan=PAN_WEST, vibrato=False)
                sleep(4.0)
                if s_idx % 2 == 0:
                    play_guqin("C2", dur=3.8, amp=0.095, pan=PAN_EAST_INNER)
                else:
                    play_oud("C2", dur=3.8, amp=0.092, pan=PAN_ME_INNER)
                sleep(4.0)

            # --- SECTION 2: unison_vowel_and_overtone_rainbow (Bars 15.5–39.5 | 24 bars = 96.0 beats) ---
            # SUB-PHASE 2A (Bars 15.5–23.5 | 8 bars = 32.0 beats | 1:02–1:34):
            # Intimate open C2 string drone supporting the Solo Voice's plain statement of "The Eleventh Song"
            # Undecorated: a bare bowed Cello C2 pedal only (no Guqin/Oud plucks, no 11th-node
            # harmonic on Bar 6), so the voice's first 11/8 hangs alone over the fundamental.
            for c_amp in (0.104, 0.106, 0.108, 0.104):
                play_cello("C2", dur=7.5, amp=c_amp, pan=PAN_WEST, vibrato=False)
                sleep(bars(2))

            # SUB-PHASE 2B (Bars 23.5–31.5 | 8 bars = 32.0 beats | 1:34–2:06):
            # Guqin, Oud, and Cello answer the 8-bar theme in natural harmonics and JI counterpoint!
            play_strings_theme_answer(amp_base=0.094, reprise_mode=False)

            # SUB-PHASE 2C (Bars 31.5–39.5 | 8 bars = 32.0 beats | 2:06–2:38):
            # Ascending natural harmonic nodes [3, 4, 5, 6, 7, 8, 9, 11] accompanying the Overtone Rainbow
            preview_nodes = [3, 4, 5, 6, 7, 8, 9, 11]
            for bar_idx, node_n in enumerate(preview_nodes):
                if bar_idx % 2 == 0:
                    play_guqin("C2", dur=3.6, amp=0.105, pan=PAN_EAST_INNER)
                else:
                    play_cello("C2", dur=3.6, amp=0.112, pan=PAN_WEST, vibrato=False)
                sleep(2.0)
                play_natural_harmonic(
                    C2_HZ,
                    node_n=node_n,
                    dur=3.2,
                    attack=0.10,
                    amp=0.092,
                    pan=PAN_EAST_INNER if bar_idx % 2 == 0 else PAN_ME_INNER,
                )
                sleep(2.0)

            # --- SECTION 3: covenant_of_natural_harmonics (Bars 39.5–67.5 | 28 bars = 112.0 beats) ---
            # SUB-PHASE 3A (Bars 39.5–47.5 | 8 bars = 32.0 beats | 2:38–3:10):
            # Nodes 2..11 — Three String Traditions Conversing in Pure Natural Harmonics
            phase_3a_bars = [
                ("C2", (3, 4, 5)),
                ("C3", (4, 5, 6)),
                ("C2", (5, 6, 7)),
                ("C3", (6, 7, 8)),
                ("C2", (7, 8, 9)),
                ("C3", (7, 9, 10)),
                ("C2", (8, 10, 11)),
                ("C3", (7, 11, 9)),
            ]
            # Rhythmic & dynamic arch for Bars 3..8 (bar_idx 2..7, starting at 166.0s):
            # Replaces the mechanical 1.0+1.0+1.0+1.0 quarter-note loop with conversational
            # rhythmic phrasing and a 2-bar cadential decrescendo (Bars 7–8, 182–190s)
            # that opens a breathing rest before the Solo Voice reprise at 190.0s.
            phase_3a_rhythms = {
                2: (1.50, 1.00, 1.50, 0.00, 1.02),  # Bar 3 (166–170s): spacious 3-voice dotted wave
                3: (1.00, 1.50, 0.75, 0.75, 1.04),  # Bar 4 (170–174s): answering lilt + 8f pickup
                4: (1.25, 1.25, 1.50, 0.00, 1.06),  # Bar 5 (174–178s): broad 9f harmonic arch
                5: (0.75, 0.75, 1.25, 1.25, 1.05),  # Bar 6 (178–182s): interlocking ascent to 10f/11f
                6: (1.25, 1.25, 1.50, 0.00, 0.88),  # Bar 7 (182–186s): 11th harmonic convergence, beginning taper
                7: (1.00, 1.25, 1.75, 0.00, 0.74),  # Bar 8 (186–190s): hushed C3 cadential bridge + 1.75s breath rest
            }
            for bar_idx, (open_note, (n_oud, n_vc, n_qin)) in enumerate(phase_3a_bars):
                if bar_idx < 2:
                    # Bars 1–2 (158.0–166.0s): preserved bit-identically for pre-roll comparison
                    if bar_idx % 2 == 0:
                        play_guqin(open_note, dur=3.6, amp=0.108, pan=PAN_EAST_INNER)
                        play_cello("C2", dur=3.8, amp=0.110, pan=PAN_WEST, vibrato=False)
                    else:
                        play_oud(open_note, dur=3.4, amp=0.102, pan=PAN_ME_INNER)
                    play_natural_harmonic(C2_HZ, node_n=n_oud, dur=3.0, attack=0.08, amp=0.096, pan=PAN_ME_INNER)
                    sleep(1.0)

                    play_natural_harmonic(C2_HZ, node_n=n_vc, dur=3.0, attack=0.08, amp=0.096, pan=PAN_WEST)
                    sleep(1.0)

                    play_natural_harmonic(C2_HZ, node_n=n_qin, dur=3.2, attack=0.08, amp=0.100, pan=PAN_EAST_INNER)
                    sleep(1.0)

                    shared_node = 11 if (n_qin == 11 or n_vc == 11) else min(n_oud, 6)
                    play_natural_harmonic(C2_HZ, node_n=shared_node, dur=2.6, attack=0.08, amp=0.088, pan=0.0)
                    sleep(1.0)
                    continue

                w1, w2, w3, w4, b_scale = phase_3a_rhythms[bar_idx]
                f0_oud = C1_HZ if n_oud >= 9 else C2_HZ
                f0_vc = C1_HZ if n_vc >= 9 else C2_HZ
                f0_qin = C1_HZ if n_qin >= 9 else C2_HZ

                # Step 1: Open C2/C3 foundation + Middle Eastern Oud plucked harmonic node
                if bar_idx % 2 == 0:
                    play_guqin(open_note, dur=3.6, amp=0.098 * b_scale, pan=PAN_EAST_INNER)
                    play_cello("C2", dur=3.8, amp=0.102 * b_scale, pan=PAN_WEST, vibrato=False)
                else:
                    play_oud(open_note, dur=3.2, amp=0.094 * b_scale, pan=PAN_ME_INNER)
                play_oud_harmonic_node(f0_oud, n_oud, dur=w1 + 1.6, amp=0.090 * b_scale, pan=PAN_ME_INNER)
                sleep(w1)

                # Step 2: Western Cello/Viola bowed flageolet harmonic node (zero vibrato)
                play_natural_harmonic(
                    f0_vc,
                    node_n=n_vc,
                    dur=w2 + 1.8,
                    attack=0.10,
                    amp=0.092 * b_scale,
                    pan=PAN_WEST,
                )
                sleep(w2)

                # Step 3: Chinese Guqin *fanyin* (silk-string touch harmonic at hui inlay)
                if bar_idx == 7:
                    # Final cadential gesture of 3A (188.25–190.0s): Guqin & Oud settle onto open C3
                    # (130.81 Hz, the exact starting pitch of the returning human soloist at 190.0s)
                    # and let it ring across the final 1.75 beats with no Beat 4 attack.
                    play_guqin_fanyin_node(C1_HZ, 11, dur=2.2, amp=0.078 * b_scale, pan=PAN_EAST_INNER)
                    multisample(
                        "guqin",
                        "C3",
                        dur=2.4,
                        attack=0.02,
                        sustain=1.1,
                        release=1.2,
                        amp=0.096,
                        pan=0.06,
                        humanize_ms=14,
                    )
                else:
                    play_guqin_fanyin_node(f0_qin, n_qin, dur=w3 + 1.8, amp=0.094 * b_scale, pan=PAN_EAST_INNER)
                sleep(w3)

                # Step 4 (only on bars with a 4th interlocking pickup gesture)
                if w4 > 0.0:
                    shared_node = 11 if (n_qin >= 10 or n_vc >= 10) else min(n_oud + 1, 8)
                    f0_sh = C1_HZ if shared_node >= 9 else C2_HZ
                    play_oud_harmonic_node(f0_sh, shared_node, dur=w4 + 1.5, amp=0.082 * b_scale, pan=0.0)
                    sleep(w4)

            # SUB-PHASE 3B (Bars 47.5–55.5 | 8 bars = 32.0 beats | 3:10–3:42):
            # Chamber Reprise of "The Eleventh Song" (Cello lower-octave JI + Guqin/Oud harmonics)
            play_strings_theme_answer(amp_base=0.100, reprise_mode=True)

            # SUB-PHASE 3C (Bars 55.5–67.5 | 12 bars = 48.0 beats | 3:42–4:30):
            # Luminous Full-Circle Consonance (Nodes 2..11 in Polyphonic Agreement & Coda Decay)
            phase_3c_bars = [
                (11, 7, 5, 3),
                (9, 6, 4, 2),
                (11, 8, 5, 3),
                (10, 7, 5, 4),
                (11, 9, 6, 3),
                (8, 7, 5, 2),
                (11, 7, 6, 4),
                (9, 5, 3, 2),
                (11, 7, 5, 3),
                (8, 6, 4, 3),
                (11, 5, 3, 2),
                (11, 7, 5, 3),
            ]
            for bar_idx, (n1, n2, n3, n4) in enumerate(phase_3c_bars):
                fade = 1.0 if bar_idx < 7 else max(0.42, 1.0 - (bar_idx - 6) * 0.11)
                is_last = (bar_idx == 11)
                # The circle falls quiet one voice at a time: in coda bars 9-11 only the
                # beat-1 and beat-3 harmonics speak; the final bar keeps all four plus the bowl.
                thin_coda = 8 <= bar_idx <= 10

                # Beat 1: Grounding open C2/C3 + high harmonic node (11f / 9f / 8f)
                if bar_idx % 2 == 0:
                    play_guqin(
                        "C2",
                        dur=2.4 if is_last else 3.6,
                        sustain=1.2 if is_last else 2.2,
                        amp=0.112 * fade,
                        pan=PAN_EAST_INNER,
                    )
                else:
                    play_cello(
                        "C2",
                        dur=2.4 if is_last else 3.6,
                        sustain=1.2 if is_last else 2.2,
                        amp=0.115 * fade,
                        pan=PAN_WEST,
                        vibrato=False,
                    )
                play_natural_harmonic(
                    C2_HZ,
                    node_n=n1,
                    dur=2.2 if is_last else 3.4,
                    attack=0.08,
                    sustain=1.0 if is_last else 1.8,
                    release=2.6 if is_last else 2.8,
                    amp=0.098 * fade,
                    pan=0.0,
                )
                sleep(1.0)

                # Beat 2: Middle Eastern Oud harmonic (omitted in coda bars 9-11)
                if not thin_coda:
                    play_natural_harmonic(
                        C2_HZ,
                        node_n=n2,
                        dur=1.8 if is_last else 3.2,
                        attack=0.08,
                        sustain=0.8 if is_last else 1.7,
                        release=1.9 if is_last else 2.6,
                        amp=0.094 * fade,
                        pan=PAN_ME_INNER,
                    )
                sleep(1.0)

                # Beat 3: East Asian Guqin harmonic
                play_natural_harmonic(
                    C2_HZ,
                    node_n=n3,
                    dur=1.2 if is_last else 3.2,
                    attack=0.08,
                    sustain=0.5 if is_last else 1.7,
                    release=1.2 if is_last else 2.6,
                    amp=0.094 * fade,
                    pan=PAN_EAST_INNER,
                )
                sleep(1.0)

                # Beat 4: Western Cello harmonic + final bar resonant halo for Movement V
                if not thin_coda:
                    play_natural_harmonic(
                        C2_HZ,
                        node_n=n4,
                        dur=0.7 if is_last else 3.0,
                        attack=0.08,
                        sustain=0.25 if is_last else 1.6,
                        release=0.55 if is_last else 2.5,
                        amp=0.090 * fade,
                        pan=PAN_WEST,
                    )
                if is_last:
                    play_bronze_bowl(
                        ELEVENTH_HARMONIC_C_HZ,
                        dur=0.7,
                        sustain=0.2,
                        release=0.65,
                        amp=0.048,
                        pan=0.0,
                    )
                sleep(1.0)

        # --------------------------------------------------------------------
        # CONDUCTOR TIMELINE: THREE NARRATIVE SECTIONS (15.5 + 24 + 28 = 67.5 BARS = 270.0s)
        # --------------------------------------------------------------------
        with section("ma_and_human_breath", bars=15.5):
            pass

        with section("unison_vowel_and_overtone_rainbow", bars=24):
            pass

        with section("covenant_of_natural_harmonics", bars=28):
            pass
