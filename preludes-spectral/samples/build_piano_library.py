#!/usr/bin/env python3
"""
Build the Blüthner-voiced Spectral Concert Grand Piano sample library under:
  - samples/piano/           (61 root pitches F0..C8, max gap 2 semitones, 4 velocity layers: pp, p, mf, f = 244 WAVs)
  - samples/piano_una_corda/ (61 root pitches F0..C8, max gap 2 semitones, 2 velocity layers: pp, p = 122 WAVs)
  - samples/piano_resonance/ (28 root pitches F0..C7, max gap 3 semitones, steady-looped open-string pedal bloom = 28 WAVs)

All output files are 48 kHz, 24-bit stereo PCM WAV (`pcm_s24le`), onset-aligned (0.4 ms pre-attack),
pitch-calibrated to exact 12-TET (`A4 = 440.000 Hz`, 0.0 cents deviation) for artifact-free spectral/microtonal
retuning, and voiced with Blüthner Model 1 soundboard formants + Patent Aliquot 4th-string treble resonance.
"""
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from monochord import note_to_midi, midi_to_note, midi_to_hz

SR = 48000
RAW_DIR = os.environ.get("PRELUDES_PIANO_RAW_DIR", "/tmp/preludes_piano_raw")
OUT_BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

# Native Salamander Grand Piano V3 recorded roots (30 pitches, A0..C8)
SAL_NATIVE_NOTES = [
    "A0", "C1", "D#1", "F#1", "A1", "C2", "D#2", "F#2",
    "A2", "C3", "D#3", "F#3", "A3", "C4", "D#4", "F#4",
    "A4", "C5", "D#5", "F#5", "A5", "C6", "D#6", "F#6",
    "A6", "C7", "D#7", "F#7", "A7", "C8",
]

# Measured cents offset of each Salamander root relative to exact 12-TET (A4 = 440.00 Hz)
SAL_CENTS_OFFSET = {
    21: -24.44,  # A0
    24: -22.70,  # C1
    27: -16.66,  # D#1
    30: -11.19,  # F#1
    33:  -7.07,  # A1
    36: -11.64,  # C2
    39: -10.37,  # D#2
    42:  -6.04,  # F#2
    45:  -4.10,  # A2
    48:  -4.26,  # C3
    51:  -2.68,  # D#3
    54:  -5.50,  # F#3
    57:  +0.70,  # A3
    60:  +0.11,  # C4
    63:  +1.64,  # D#4
    66:  -3.68,  # F#4
    69:  +0.42,  # A4
    72:  +4.97,  # C5
    75:  +2.57,  # D#5
    78:  +5.07,  # F#5
    81:  +7.67,  # A5
    84:  +8.19,  # C6
    87: +10.65,  # D#6
    90: +13.87,  # F#6
    93: +10.56,  # A6
    96: +18.56,  # C7
    99: +15.54,  # D#7
    102: +25.67, # F#7
    105: +37.82, # A7
    108: +90.07, # C8
}

# Measured cents offset of VCSL Steinway Model B roots (A#0..G#7)
VCSL_CENTS_OFFSET = {
    22: -20.8, 24: -19.5, 26: -28.2, 28: -15.9, 30: -16.8, 32: -17.4, 34: -10.6,
    36: -20.2, 38: -29.0, 40:  -3.7, 42:  -8.0, 44: -24.5, 46: +10.5,
    48:  +1.8, 50:  +0.3, 52:  -2.5, 54:  -3.8, 56:  -6.0, 58:  -1.8,
    60:  -2.4, 62:  -2.6, 64:  -2.3, 66:  -3.4, 68:  -1.5, 70:  -3.5,
    72:  -6.4, 74:  -2.5, 76:  +1.4, 78:  -2.1, 80:  -2.6, 82:  +2.4,
    84:  +3.5, 86:  +0.5, 88:  +5.1, 90:  -5.1, 92:  +2.4, 94:  -2.6,
    96: +13.6, 98:  +9.4, 100: +12.4, 102: +5.5, 104: +20.0,
}

# 61 target root MIDI notes from F0 (17) to C8 (108) with max_gap_semitones = 2 everywhere:
# F0(17), G0(19), then every octave: A(9), B(11), C(0), C#(1), D#(3), F(5), F#(6), G#(8) -> up to C8(108)
TARGET_MIDIS = [17, 19]
for m in range(21, 109):
    pc = m % 12
    if pc in (0, 1, 3, 5, 6, 8, 9, 11):
        TARGET_MIDIS.append(m)
TARGET_MIDIS = sorted(set(TARGET_MIDIS))

# 28 target root MIDI notes for piano_resonance (F0..C7, max_gap_semitones = 3)
RES_MIDIS = [17, 19] + [m for m in range(21, 97, 3)]


def decode_stereo_f32(filepath, max_dur=16.0):
    """Decode audio file to (N, 2) float32 at 48 kHz via ffmpeg."""
    cmd = [
        "ffmpeg", "-v", "error", "-i", filepath,
        "-t", f"{max_dur:.2f}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32)
    return arr.reshape(-1, 2).copy()


def align_onset(stereo, pre_samples=20):
    """Trim leading silence so hammer onset starts at `pre_samples` (0.42 ms) with smooth fade-in."""
    mono = np.abs(stereo).max(axis=1)
    peak = float(mono.max())
    if peak < 1e-6:
        return stereo
    # Find first sample exceeding 8% of peak, then backtrack to 1.5% threshold
    idx_8 = int(np.argmax(mono > peak * 0.08))
    idx_start = idx_8
    while idx_start > 0 and mono[idx_start] > peak * 0.012:
        idx_start -= 1
    cut = max(0, idx_start - pre_samples)
    out = stereo[cut:].copy()
    if pre_samples > 0 and len(out) > pre_samples:
        ramp = (0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, pre_samples, dtype=np.float32)))[:, None]
        out[:pre_samples] *= ramp
    return out


def resample_pitch(stereo, semitone_shift):
    """High-precision cubic/linear interpolation pitch-shift by `semitone_shift` semitones."""
    if abs(semitone_shift) < 1e-4:
        return stereo
    rate = 2.0 ** (float(semitone_shift) / 12.0)
    n_in = len(stereo)
    n_out = max(64, int(round(n_in / rate)))
    t_in = np.arange(n_out, dtype=np.float64) * rate
    idx0 = np.floor(t_in).astype(np.int64)
    frac = (t_in - idx0).astype(np.float32)[:, None]
    idx0 = np.clip(idx0, 0, n_in - 1)
    idx1 = np.clip(idx0 + 1, 0, n_in - 1)
    idx_m1 = np.clip(idx0 - 1, 0, n_in - 1)
    idx2 = np.clip(idx0 + 2, 0, n_in - 1)
    # Catmull-Rom 4-point cubic Hermite interpolation for ultra-low aliasing
    y_m1 = stereo[idx_m1]
    y0 = stereo[idx0]
    y1 = stereo[idx1]
    y2 = stereo[idx2]
    c0 = y0
    c1 = 0.5 * (y1 - y_m1)
    c2 = y_m1 - 2.5 * y0 + 2.0 * y1 - 0.5 * y2
    c3 = 0.5 * (y2 - y_m1) + 1.5 * (y0 - y1)
    return ((c3 * frac + c2) * frac + c1) * frac + c0


def apply_bluthner_voicing_and_aliquot(stereo, midi_note, vel_label, una_corda=False):
    """
    Apply fixed-frequency Blüthner Model 1 soundboard body curve, felt hammer contour,
    and Patent Aliquot 4th-string sympathetic resonance (for MIDI >= 68, G#4..C8).
    """
    n = len(stereo)
    f0 = midi_to_hz(midi_note)

    # 1. Target duration by register (natural acoustic decay + smooth cosine release tail)
    if midi_note <= 32:
        max_sec = 14.5
    elif midi_note <= 48:
        max_sec = 12.0
    elif midi_note <= 66:
        max_sec = 10.0
    elif midi_note <= 84:
        max_sec = 7.5
    else:
        max_sec = 5.5
    max_frames = min(n, int(max_sec * SR))
    audio = stereo[:max_frames].copy()
    n = len(audio)

    # 2. Frequency-domain Blüthner Model 1 fixed soundboard body & hammer felt EQ
    n_fft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(n_fft, 1.0 / SR).astype(np.float32)

    # Blüthner cylindrical-crowned soundboard formants:
    # +2.2 dB warm bass/baritone crown around 145 Hz, +1.8 dB singing chest body at 290 Hz,
    # -2.2 dB anti-boxiness dip at 510 Hz, +1.5 dB cantabile presence at 1120 Hz
    def bell_db(f_center, q, gain_db):
        bw = f_center / q
        x = (freqs - f_center) / (bw * 0.5 + 1e-6)
        return gain_db / (1.0 + x * x)

    air_shelf_db = 2.4 if not una_corda else 1.8
    eq_db = (
        bell_db(145.0, 1.2, 2.2)
        + bell_db(290.0, 1.5, 1.8)
        + bell_db(510.0, 2.0, -2.2)
        + bell_db(1120.0, 1.6, 1.4 if not una_corda else 0.6)
        + bell_db(5800.0, 1.15, -1.3)
        + air_shelf_db * (1.0 / (1.0 + (9800.0 / (freqs + 1.0)) ** 2))
    )

    # Velvet felt hammer high-frequency contour (warmer on pp/p and una_corda, open on mf/f)
    if una_corda:
        lp_cut = min(max(f0 * (5.5 if vel_label == "pp" else 7.5), 1350.0), 15500.0)
        shelf_db = -4.2
    else:
        mult = {"pp": 7.0, "p": 9.2, "mf": 12.8, "f": 17.5}[vel_label]
        lp_cut = min(max(f0 * mult, 1650.0), 17500.0)
        shelf_db = {"pp": -3.0, "p": -1.9, "mf": -0.9, "f": 0.1}[vel_label]

    # Smooth high-shelf + natural felt roll-off settling to acoustic air floor + Nyquist guard
    shelf_transition = 1.0 / (1.0 + (2600.0 / (freqs + 1.0)) ** 2)
    eq_db = eq_db + shelf_db * shelf_transition
    lp_roll = (1.0 + 0.08 * ((freqs / lp_cut) ** 1.35)) / (1.0 + (freqs / lp_cut) ** 1.35)
    nyq_guard = 1.0 / np.sqrt(1.0 + (freqs / 19500.0) ** 8)
    gain_mag = (10.0 ** (eq_db / 20.0)) * lp_roll * nyq_guard
    # Remove sub-16 Hz DC/rumble
    hp_mag = (freqs ** 2) / (freqs ** 2 + 16.0 ** 2)
    H = (gain_mag * hp_mag).astype(np.float32)[:, None]

    spec = np.fft.rfft(audio, n=n_fft, axis=0)
    voiced = np.fft.irfft(spec * H, n=n_fft, axis=0)[:n]

    # 3. Una corda soft-pedal hammer shift: soften initial 2.2 ms transient & add subtle 2-string chorus
    if una_corda:
        soft_atk = int(0.0022 * SR)
        if n > soft_atk:
            env_atk = (0.35 + 0.65 * np.sin(np.linspace(0.0, math.pi * 0.5, soft_atk, dtype=np.float32)))[:, None]
            voiced[:soft_atk] *= env_atk

    # 4. Blüthner Patent Aliquot 4th-String Sympathetic Resonance (G#4 = MIDI 68 up to C8 = MIDI 108)
    #    On a Blüthner grand, the 4th raised string is unstruck by the hammer and couples via the bridge
    #    over ~30 ms, vibrating at 2*f0 (octave aliquot in G#4..E5) or f0 + 2*f0 (unison/octave in F5..C8).
    if midi_note >= 68:
        t64 = np.arange(n, dtype=np.float64) / float(SR)
        # Bridge coupling envelope: zero at t=0 (no hammer click!), blooms at 32 ms, slow singing decay
        tau_bloom = 0.032
        tau_decay = max(1.1, 4.2 - 0.065 * (midi_note - 68))
        aliquot_env = ((1.0 - np.exp(-t64 / tau_bloom)) * np.exp(-t64 / tau_decay)).astype(np.float32)
        # Measure RMS of struck note in first 0.25s to scale Aliquot string proportionally
        rms_early = float(np.sqrt(np.mean(voiced[:min(n, int(0.25 * SR))] ** 2)) + 1e-8)
        aliquot_scale = rms_early * (0.115 if not una_corda else 0.145)

        # Slightly detuned Aliquot partials (+0.72c unison, +0.94c octave) with subtle L/R binaural
        # beat offsets + quadrature phase so Aliquot never locks in static cancellation against dry 2*f0
        f_uni = f0 * (2.0 ** (0.72 / 1200.0))
        f_oct = (2.0 * f0) * (2.0 ** (0.94 / 1200.0))
        p_uni_l = 2.0 * math.pi * (f_uni - 0.035) * t64
        p_uni_r = 2.0 * math.pi * (f_uni + 0.035) * t64 + (math.pi * 0.5)
        p_oct_l = 2.0 * math.pi * (f_oct + 0.045) * t64
        p_oct_r = 2.0 * math.pi * (f_oct - 0.045) * t64 - (math.pi * 0.5)

        if midi_note <= 76:
            # G#4..E5: classic Blüthner octave Aliquot string + faint unison partial
            sig_l = 0.78 * np.sin(p_oct_l) + 0.22 * np.sin(p_uni_l)
            sig_r = 0.78 * np.sin(p_oct_r) + 0.22 * np.sin(p_uni_r)
        else:
            # F5..C8: unison Aliquot string (+0.72c) + octave shimmer (if 2*f0 < 16.5 kHz)
            oct_w = 0.35 if (2.0 * f0 < 16500.0) else 0.0
            sig_l = 0.75 * np.sin(p_uni_l) + oct_w * np.sin(p_oct_l)
            sig_r = 0.75 * np.sin(p_uni_r) + oct_w * np.sin(p_oct_r)

        # Constant-power right-side treble soundboard placement (+1.65 dB at G#4 -> +2.20 dB at C8)
        al_reg = min(1.0, max(0.0, (float(midi_note) - 68.0) / 40.0))
        al_rl_db = 1.65 + 0.55 * al_reg
        r = 10.0 ** (al_rl_db / 10.0)
        sig_l = sig_l * math.sqrt(2.0 / (1.0 + r))
        sig_r = sig_r * math.sqrt(2.0 * r / (1.0 + r))

        aliquot_stereo = np.stack([sig_l, sig_r], axis=1).astype(np.float32) * (aliquot_env[:, None] * aliquot_scale)
        voiced += aliquot_stereo

    # 5. Smooth fade-out on final 0.35s so sample never truncates abruptly
    fade_len = min(int(0.35 * SR), n // 4)
    if fade_len > 0:
        fade = (0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, fade_len, dtype=np.float32)))[:, None]
        voiced[-fade_len:] *= fade

    return voiced


def apply_stereo_stage_and_bass_focus(stereo, midi_note, is_resonance=False):
    """
    1. Gently focus sub-195 Hz Side energy (preserving exact band power so tonal spectrum is unchanged)
       so <200 Hz stereo correlation sits smoothly around +0.45..+0.65 (between close-AB and concert masters).
    2. Multi-band zero-phase partition-of-unity constant-power L/R stage alignment onto a smooth
       pianist-perspective grand curve, ensuring upper harmonics and treble octaves (C6-C7, C7-C8)
       never snap leftward from close-mic comb/phase asymmetries while preserving band power L^2 + R^2.
    """
    n = len(stereo)
    if n < 32:
        return stereo

    n_fft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(n_fft, 1.0 / SR).astype(np.float64)
    mid = 0.5 * (stereo[:, 0].astype(np.float64) + stereo[:, 1].astype(np.float64))
    side = 0.5 * (stereo[:, 0].astype(np.float64) - stereo[:, 1].astype(np.float64))

    fc = 195.0
    low_side_gain = 0.60 if is_resonance else 0.66
    high_side_gain = 0.74 if is_resonance else 0.80
    w_hi = (freqs ** 3) / (freqs ** 3 + fc ** 3)
    h_side = low_side_gain + (high_side_gain - low_side_gain) * w_hi

    M = np.fft.rfft(mid, n=n_fft)
    S = np.fft.rfft(side, n=n_fft)
    S_new = S * h_side

    low_mask = (freqs >= 18.0) & (freqs < 230.0)
    e_before = float(np.sum(np.abs(M[low_mask]) ** 2 + np.abs(S[low_mask]) ** 2))
    e_after_s = float(np.sum(np.abs(S_new[low_mask]) ** 2))
    e_mid_low = float(np.sum(np.abs(M[low_mask]) ** 2))
    if e_mid_low > 1e-15 and e_before > e_after_s:
        mid_boost = min(1.22, math.sqrt((e_before - e_after_s) / e_mid_low))
    else:
        mid_boost = 1.0

    hi_mask = (freqs >= 230.0) & (freqs <= 20000.0)
    e_hi_before = float(np.sum(np.abs(M[hi_mask]) ** 2 + np.abs(S[hi_mask]) ** 2))
    e_hi_after_s = float(np.sum(np.abs(S_new[hi_mask]) ** 2))
    e_mid_hi = float(np.sum(np.abs(M[hi_mask]) ** 2))
    if e_mid_hi > 1e-15 and e_hi_before > e_hi_after_s:
        mid_boost_hi = min(1.25, math.sqrt((e_hi_before - e_hi_after_s) / e_mid_hi))
    else:
        mid_boost_hi = 1.0
    h_mid = mid_boost + (mid_boost_hi - mid_boost) * w_hi
    M_new = M * h_mid

    L_spec = M_new + S_new
    R_spec = M_new - S_new

    # Zero-phase 5-band partition-of-unity constant-power L/R stage alignment:
    # Raised-cosine crossovers tucked in the (B, C) semitone gaps below C5, C6, C7, C8
    log_f = np.log2(np.maximum(freqs, 1.0))
    crossovers = [(515.0, 0.08), (1035.0, 0.06), (2075.0, 0.05), (4150.0, 0.05)]
    steps = []
    for fk, w_oct in crossovers:
        u = np.clip((log_f - (math.log2(fk) - w_oct)) / w_oct, 0.0, 1.0)
        steps.append(0.5 - 0.5 * np.cos(math.pi * u))
    weights = [
        1.0 - steps[0],
        steps[0] - steps[1],
        steps[1] - steps[2],
        steps[2] - steps[3],
        steps[3],
    ]

    key_pos = min(1.0, max(0.0, (float(midi_note) - 24.0) / 84.0))
    band_targets = [
        (max(-1.85, min(1.95, -1.65 + 3.55 * key_pos)), 0.22, 0.85),  # <515 Hz
        (max(-0.25, min(1.85, -0.25 + 2.05 * key_pos)), 0.18, 0.60),  # 515-1035 Hz
        (1.20 + 0.55 * key_pos, 0.12, 0.35),                          # 1035-2075 Hz (C6-C7)
        (1.35 + 0.55 * key_pos, 0.12, 0.35),                          # 2075-4150 Hz (C7-C8)
        (1.40 + 0.55 * key_pos, 0.15, 0.45),                          # >=4150 Hz
    ]

    L_pow = np.abs(L_spec) ** 2
    R_pow = np.abs(R_spec) ** 2
    tot_spec_e = float(np.sum(L_pow + R_pow) + 1e-30)

    G_L = np.zeros_like(freqs)
    G_R = np.zeros_like(freqs)
    for w_b, (target_db, keep_var, max_tol) in zip(weights, band_targets):
        w2 = w_b * w_b
        el = float(np.sum(L_pow * w2))
        er = float(np.sum(R_pow * w2))
        tot_b = el + er
        if tot_b < 1e-16 * tot_spec_e or min(el, er) < 1e-18 * tot_b:
            gl_b, gr_b = 1.0, 1.0
        else:
            cur_lr_db = 10.0 * math.log10(er / el)
            desired_lr_db = max(
                target_db - max_tol,
                min(target_db + max_tol, target_db + keep_var * (cur_lr_db - target_db)),
            )
            desired_ratio = 10.0 ** (desired_lr_db / 10.0)
            new_el = tot_b / (1.0 + desired_ratio)
            new_er = tot_b - new_el
            gl_b = math.sqrt(new_el / el)
            gr_b = math.sqrt(new_er / er)
        G_L += w_b * gl_b
        G_R += w_b * gr_b

    spec_out = np.stack([L_spec * G_L, R_spec * G_R], axis=1)
    out = np.fft.irfft(spec_out, n=n_fft, axis=0)[:n]
    if not is_resonance and n > 20:
        ramp = (0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, 20, dtype=np.float64)))[:, None]
        out[:20] *= ramp

    return out.astype(np.float32)


def compute_monochord_active_rms(stereo):
    """Exact match to Monochord's SampleBuffer._compute_active_rms (25 ms windows >= 0.0225 * peak_ms)."""
    sq = 0.5 * (stereo[:, 0] ** 2 + stereo[:, 1] ** 2)
    win = int(0.025 * SR)
    n_wins = len(sq) // win
    if n_wins < 2:
        return float(np.sqrt(np.mean(sq)) + 1e-9)
    win_ms = sq[: n_wins * win].reshape(n_wins, win).mean(axis=1)
    peak_ms = float(np.max(win_ms))
    if peak_ms <= 1e-14:
        return 1e-9
    active = win_ms[win_ms >= 0.0225 * peak_ms]
    mean_sq = float(np.mean(active)) if active.size > 0 else peak_ms
    return math.sqrt(mean_sq) if mean_sq > 0.0 else 1e-9


def calibrate_rms(stereo, target_rms_db, max_peak=0.94):
    """Calibrate Monochord active_rms_db to `target_rms_db` with gentle soft-knee peak control."""
    target_rms = 10.0 ** (target_rms_db / 20.0)
    cur_rms = compute_monochord_active_rms(stereo)
    out = stereo * (target_rms / cur_rms)
    peak = float(np.abs(out).max() + 1e-9)
    if peak > max_peak:
        # Soft-knee tanh limiting above 0.65 so transient crest factor compresses smoothly without hard clipping
        knee = 0.65
        abs_x = np.abs(out)
        over = np.maximum(0.0, abs_x - knee)
        scaled_abs = np.where(
            abs_x > knee,
            knee + (max_peak - knee) * np.tanh(over / (max_peak - knee)),
            abs_x,
        )
        out = np.sign(out) * scaled_abs
        # Re-scale slightly after soft knee to hit exact target_rms_db within max_peak
        cur_rms2 = compute_monochord_active_rms(out)
        g2 = min(target_rms / cur_rms2, max_peak / float(np.abs(out).max() + 1e-9))
        out = out * g2
    return out


def write_wav_24bit(filepath, stereo, smpl_loop=None):
    """Write (N, 2) float32 array in [-1, 1] as 48 kHz 24-bit stereo PCM WAV (`pcm_s24le`), optionally with `smpl` loop."""
    import struct
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    clipped = np.clip(stereo, -0.999999, 0.999999)
    pcm32 = np.round(clipped * 8388607.0).astype(np.int32)
    raw_bytes = pcm32.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    n_channels = 2
    sampwidth = 3
    data_size = len(raw_bytes)
    byte_rate = SR * n_channels * sampwidth
    block_align = n_channels * sampwidth

    smpl_bytes = b""
    if smpl_loop is not None:
        ls, le = int(smpl_loop[0]), int(smpl_loop[1])
        # Standard 60-byte RIFF `smpl` chunk payload (1 loop at offset 28, start/end at 44..52)
        smpl_payload = struct.pack(
            "<9I6I",
            0, 0, int(1e9 / SR), 60, 0, 0, 0, 1, 0,
            0, 0, ls, le, 0, 0,
        )
        smpl_bytes = struct.pack("<4sI", b"smpl", len(smpl_payload)) + smpl_payload

    riff_size = 36 + data_size + len(smpl_bytes)
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        riff_size,
        b"WAVE",
        b"fmt ",
        16,
        1,  # PCM
        n_channels,
        SR,
        byte_rate,
        block_align,
        24,  # bits per sample
        b"data",
        data_size,
    )
    with open(filepath, "wb") as f:
        f.write(header)
        f.write(raw_bytes)
        if smpl_bytes:
            f.write(smpl_bytes)


def build_resonance_sample(base_stereo, midi_note):
    """
    Create a steady, looping open-string sympathetic soundboard bloom sample (`piano_resonance/`).
    Strips the hammer transient, extracts a 4.0s harmonic sustain body, levels the envelope so
    `loop_steady = True` in Monochord (`loop_drop_db <= 0.8 dB`), and returns `(stereo, (loop_start, loop_end))`.
    """
    f0 = midi_to_hz(midi_note)
    start = min(len(base_stereo) // 4, int(0.22 * SR))
    body = base_stereo[start:start + int(4.4 * SR)].copy()
    while len(body) < int(4.4 * SR):
        # Crossfade tile for high notes with shorter raw recordings
        body = np.concatenate([body, body[::-1]], axis=0)
    body = body[:int(4.4 * SR)]

    # Low-pass filter above 3.5 * f0 (capped at 1350 Hz) for warm soundboard resonance
    n = len(body)
    n_fft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(n_fft, 1.0 / SR).astype(np.float32)
    cut = min(max(f0 * 3.5, 150.0), 1350.0)
    H = (1.0 / np.sqrt(1.0 + (freqs / cut) ** 4)) * ((freqs ** 2) / (freqs ** 2 + 18.0 ** 2))
    steady = np.fft.irfft(np.fft.rfft(body, n=n_fft, axis=0) * H[:, None], n=n_fft, axis=0)[:n]

    # Normalize local 35ms RMS envelope across the entire buffer so sustain is 100% flat (< 0.4 dB excursion)
    win = int(0.035 * SR)
    mono_sq = 0.5 * (steady[:, 0] ** 2 + steady[:, 1] ** 2)
    kernel = np.ones(win, dtype=np.float32) / win
    local_rms = np.sqrt(np.convolve(mono_sq, kernel, mode="same") + 1e-9)
    steady = steady / (local_rms[:, None] ** 0.98)

    target_len = int(4.0 * SR)
    steady = steady[:target_len]
    n = len(steady)
    atk = int(0.22 * SR)
    rel = int(0.25 * SR)
    steady[:atk] *= (0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, atk, dtype=np.float32)))[:, None]
    steady[-rel:] *= (0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, rel, dtype=np.float32)))[:, None]
    steady = apply_stereo_stage_and_bass_focus(steady, midi_note, is_resonance=True)
    calibrated = calibrate_rms(steady, target_rms_db=-20.5, max_peak=0.75)

    # Set exact zero-crossing sustain loop inside the flat plateau [0.55s .. 3.35s] (2.80s loop!)
    ls_target = int(0.55 * SR)
    le_target = int(3.35 * SR)
    sig_l = calibrated[:, 0]
    zc_s = np.flatnonzero((sig_l[ls_target - 1200 : ls_target + 1200 - 1] <= 0.0) & (sig_l[ls_target - 1199 : ls_target + 1200] > 0.0))
    ls = int(ls_target - 1200 + zc_s[len(zc_s) // 2]) if len(zc_s) > 0 else ls_target
    zc_e = np.flatnonzero((sig_l[le_target - 1200 : le_target + 1200 - 1] <= 0.0) & (sig_l[le_target - 1199 : le_target + 1200] > 0.0))
    le = int(le_target - 1200 + zc_e[len(zc_e) // 2]) if len(zc_e) > 0 else le_target
    return calibrated, (ls, le)


def main():
    print("1. Decoding and pitch-calibrating raw Salamander (30 pitches x 4 layers) + VCSL Steinway B (42 pitches)...")
    sal_roots = sorted(SAL_CENTS_OFFSET.keys())
    vcsl_roots = sorted(VCSL_CENTS_OFFSET.keys())

    # Map our 4 velocity layers to Salamander v-layers and VCSL vl-layers
    VEL_MAP = [
        ("pp", 2,  2, -24.5),
        ("p",  5,  2, -21.8),
        ("mf", 11, 3, -19.2),
        ("f",  16, 4, -16.8),
    ]

    # Cache decoded, onset-aligned, 0.0-cents pitch-calibrated native Salamander & Steinway B samples
    sal_cache = {}   # (midi, vel_label) -> stereo array
    vcsl_cache = {}  # (midi, vl_num) -> low-passed wooden body stereo array

    decode_tasks = []
    for m in sal_roots:
        n_str = midi_to_note(m)
        for vel_label, sal_v, _, _ in VEL_MAP:
            fpath = os.path.join(RAW_DIR, "salamander", "Samples", f"{n_str}v{sal_v}.flac")
            decode_tasks.append(("sal", m, vel_label, fpath, -SAL_CENTS_OFFSET[m] / 100.0))

    for m in vcsl_roots:
        n_str = midi_to_note(m)
        for vl in (2, 3, 4):
            fpath = os.path.join(
                RAW_DIR, "vcsl", "Chordophones", "Zithers",
                "Grand Piano, Steinway B", "Sus",
                f"JHPiano_Sus_Close_{n_str}_vl{vl}_rr1.wav"
            )
            if os.path.exists(fpath):
                decode_tasks.append(("vcsl", m, vl, fpath, -VCSL_CENTS_OFFSET[m] / 100.0))

    def _load_one(task):
        kind, m, key, fpath, semi_corr = task
        stereo = decode_stereo_f32(fpath, max_dur=15.0 if kind == "sal" else 8.0)
        stereo = align_onset(stereo, pre_samples=20)
        stereo = resample_pitch(stereo, semi_corr)
        if kind == "vcsl":
            # Low-pass Steinway B Sus below 6.5*f0 (up to 2800 Hz) to extract warm open-string sustain & soundboard body
            n = len(stereo)
            n_fft = 1 << (n - 1).bit_length()
            freqs = np.fft.rfftfreq(n_fft, 1.0 / SR).astype(np.float32)
            cut_v = min(max(midi_to_hz(m) * 6.5, 650.0), 2800.0)
            H = (1.0 / (1.0 + (freqs / cut_v) ** 3)) * ((freqs ** 2) / (freqs ** 2 + 22.0 ** 2))
            stereo = np.fft.irfft(np.fft.rfft(stereo, n=n_fft, axis=0) * H[:, None], n=n_fft, axis=0)[:n]
            # Normalize wooden sustain body RMS
            rms = float(np.sqrt(np.mean(stereo[:min(n, int(1.8 * SR))] ** 2)) + 1e-8)
            stereo = stereo * (0.08 / rms)
        return kind, m, key, stereo

    with ThreadPoolExecutor(max_workers=16) as pool:
        for kind, m, key, arr in pool.map(_load_one, decode_tasks):
            if kind == "sal":
                sal_cache[(m, key)] = arr
            else:
                vcsl_cache[(m, key)] = arr

    print(f"Loaded {len(sal_cache)} Salamander layers and {len(vcsl_cache)} Steinway B soundboard layers.")

    # 2. Build all target files in parallel
    build_jobs = []
    for target_m in TARGET_MIDIS:
        note_name = midi_to_note(target_m)
        # Nearest Salamander root (preferring higher root on ties so we pitch down rather than stretch up)
        near_sal = min(sal_roots, key=lambda r: (abs(target_m - r), -r))
        shift_sal = target_m - near_sal
        # Nearest Steinway B root for warm wooden cabinet blend
        near_vcsl = min(vcsl_roots, key=lambda r: (abs(target_m - r), -r))
        shift_vcsl = target_m - near_vcsl

        for vel_label, _, vcsl_vl, target_rms_db in VEL_MAP:
            build_jobs.append((
                "piano", target_m, note_name, vel_label,
                near_sal, shift_sal, near_vcsl, shift_vcsl, vcsl_vl, target_rms_db, False
            ))
            if vel_label in ("pp", "p"):
                build_jobs.append((
                    "piano_una_corda", target_m, note_name, vel_label,
                    near_sal, shift_sal, near_vcsl, shift_vcsl, vcsl_vl, target_rms_db - 1.2, True
                ))

    for res_m in RES_MIDIS:
        note_name = midi_to_note(res_m)
        near_sal = min(sal_roots, key=lambda r: (abs(res_m - r), -r))
        shift_sal = res_m - near_sal
        build_jobs.append((
            "piano_resonance", res_m, note_name, None,
            near_sal, shift_sal, None, 0, None, -20.5, False
        ))

    def _process_job(job):
        folder, target_m, note_name, vel_label, near_sal, shift_sal, near_vcsl, shift_vcsl, vcsl_vl, rms_db, is_una = job
        base = resample_pitch(sal_cache[(near_sal, vel_label or "p")], shift_sal)

        if folder == "piano_resonance":
            out, smpl_loop = build_resonance_sample(base, target_m)
            out_path = os.path.join(OUT_BASE, folder, f"{note_name}.wav")
            write_wav_24bit(out_path, out, smpl_loop=smpl_loop)
            return out_path

        # Blend Steinway B Sus open-string sustain & soundboard body naturally from onset
        if near_vcsl is not None and (near_vcsl, vcsl_vl) in vcsl_cache:
            wood = resample_pitch(vcsl_cache[(near_vcsl, vcsl_vl)], shift_vcsl)
            n_min = min(len(base), len(wood))
            base_rms = float(np.sqrt(np.mean(base[:min(n_min, int(1.2 * SR))] ** 2)) + 1e-8)
            wood_rms = float(np.sqrt(np.mean(wood[:min(n_min, int(1.2 * SR))] ** 2)) + 1e-8)
            t_w = np.arange(n_min, dtype=np.float32) / float(SR)
            decay_w = np.exp(-t_w / 2.2)[:, None]
            base = base.copy()
            base[:n_min] += wood[:n_min] * decay_w * (base_rms / wood_rms) * 0.12

        voiced = apply_bluthner_voicing_and_aliquot(base, target_m, vel_label, una_corda=is_una)
        voiced = apply_stereo_stage_and_bass_focus(voiced, target_m, is_resonance=False)
        # Gentle register curve so deep bass and upper treble sit naturally within a tight RMS window
        reg_offset_db = -0.8 * ((target_m - 60.0) / 48.0)
        final_audio = calibrate_rms(voiced, target_rms_db=rms_db + reg_offset_db, max_peak=0.92)
        out_path = os.path.join(OUT_BASE, folder, f"{note_name}_{vel_label}.wav")
        write_wav_24bit(out_path, final_audio)
        return out_path

    print(f"2. Rendering {len(build_jobs)} Blüthner-voiced 48 kHz 24-bit WAV files...")
    done = 0
    with ThreadPoolExecutor(max_workers=16) as pool:
        futs = [pool.submit(_process_job, j) for j in build_jobs]
        for fut in as_completed(futs):
            fut.result()
            done += 1
            if done % 50 == 0 or done == len(build_jobs):
                print(f"  Rendered {done}/{len(build_jobs)} files")

    print("Done building Blüthner Concert Grand sample library!")


if __name__ == "__main__":
    main()
