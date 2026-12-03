"""Shared engine for the Harmonic-Series Piano Preludes (1–12).

Every pitch is an integer partial n * f0 of one or more fundamentals ("harmonic keys").
Fundamentals may shift (modulation) or sound in tandem (poly-series). Uses the custom
multi-velocity Blüthner Concert Grand sample library (`samples/`) when present on disk,
and automatically falls back to Monochord's native `piano` and `additive` synths when
the sample WAVs are omitted.

Import from a prelude script with:

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
    import spectral_piano as sp
"""

import math
import os

from monochord import *  # noqa: F401,F403
from monochord import bus
from monochord.core.samples import get_sample, get_sample_instrument
from monochord.dsl.api import get_current_clock

_SAMPLES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "samples"))
_SAMPLE_BANK_AVAILABLE = {}
_NATIVE_PIANO_GAIN = 0.22
_NATIVE_RESONANCE_GAIN = 0.18


def _has_sample_bank(folder_name):
    if os.environ.get("MONOCHORD_NATIVE_ONLY", "").strip().lower() in ("1", "true", "yes"):
        return False
    cached = _SAMPLE_BANK_AVAILABLE.get(folder_name)
    if cached is not None:
        return cached
    folder_dir = os.path.join(_SAMPLES_DIR, folder_name)
    ok = os.path.isdir(folder_dir) and any(
        fn.lower().endswith((".wav", ".flac", ".ogg", ".mp3")) for fn in os.listdir(folder_dir)
    )
    _SAMPLE_BANK_AVAILABLE[folder_name] = ok
    return ok

REF_HZ = 36.7081  # D1, register reference for panning / ring time

# Active RMS ratios of velocity layers relative to piano "mf" (-19.2 dBFS)
_PIANO_LAYER_RMS = {
    "pp": 0.543,  # -24.5 dB
    "p": 0.741,   # -21.8 dB
    "mf": 1.000,  # -19.2 dB
    "f": 1.318,   # -16.8 dB
}
_UNA_CORDA_LAYER_RMS = {
    "pp": 0.473,  # -25.7 dB
    "p": 0.646,   # -23.0 dB
}

# Explicit damper-pedal spans [(start_beat, end_beat, clears_to_dry_after), ...]
_PEDAL_SPANS = []
_CODA_BEAT = 1e9
_BAR_BEATS = 4.0


def set_pedal_spans(spans, coda_beat=1e9, bar_beats=4.0):
    """Register explicit damper-pedal spans [(start_beat, end_beat, clears_to_dry_after), ...]."""
    global _PEDAL_SPANS, _CODA_BEAT, _BAR_BEATS
    _PEDAL_SPANS = [(float(s[0]), float(s[1]), bool(s[2]) if len(s) > 2 else False) for s in spans]
    _CODA_BEAT = float(coda_beat)
    _BAR_BEATS = float(bar_beats)


def set_pedal_plan(plan, coda_beat=1e9, bar_beats=4.0):
    """Derive and register explicit damper-pedal spans from a pedal_part plan."""
    spans = []
    t = 0.0
    for idx, item in enumerate(plan):
        fs, b = item[0], float(item[1])
        sc = float(item[2]) if len(item) > 2 else 1.0
        next_dry = False
        if idx + 1 < len(plan):
            nxt = plan[idx + 1]
            nxt_sc = float(nxt[2]) if len(nxt) > 2 else 1.0
            if nxt[0] is None or nxt_sc <= 0.0:
                next_dry = True
        dry_after = bool(item[3]) if len(item) > 3 else (fs is None or sc <= 0.0 or next_dry)
        spans.append((t, t + b, dry_after))
        t += b
    set_pedal_spans(spans, coda_beat=coda_beat, bar_beats=bar_beats)
    return spans


def _clamp_pedal_tail(b0, dur, pedal_tail, freq, in_sweep=False):
    if pedal_tail <= 0.0:
        return 0.0
    eff = float(pedal_tail)
    for s_start, s_end, dry_after in _PEDAL_SPANS:
        if s_start - 1e-6 <= b0 < s_end - 1e-6:
            catch = 0.0 if dry_after else 0.22
            max_span = max(0.05, (s_end - b0) + catch)
            eff = min(eff, max_span)
            if not in_sweep and freq >= 125.0:
                if dur < 0.35:
                    eff = min(eff, max(dur * 3.8, 1.15))
                elif dur < 0.95:
                    eff = min(eff, max(dur * 2.8, 1.85))
                elif dur <= 1.65:
                    eff = min(eff, max(dur * 2.2, 3.0))
                elif b0 < _CODA_BEAT:
                    eff = min(eff, max(dur * 1.75, 5.2))
            break
    return eff


# ----------------------------------------------------------------------------
# Pitch helpers
# ----------------------------------------------------------------------------
def h(f0, n):
    """n-th harmonic partial of fundamental f0 (Hz)."""
    return float(f0) * float(n)


def hs(f0, ns):
    return [float(f0) * float(n) for n in ns]


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def goto(target):
    """Advance this thread to an absolute beat (section boundary); fail loudly on overrun."""
    d = float(target) - beat()
    if d > 1e-6:
        sleep(d)
    elif d < -1e-3:
        raise RuntimeError(f"thread overran its section: at beat {beat():.3f}, boundary {target:.3f}")


def marks(sections):
    """[(name, beats), ...] -> {name: (start, end)} plus ordered list."""
    out, t = {}, 0.0
    for name, length in sections:
        out[name] = (t, t + float(length))
        t += float(length)
    out["_end"] = (t, t)
    return out


def rubato_map(phrases, start=0.0):
    """Build an elastic tempo map from phrases (beats, bpm, swell, rit[, lean]).

    Each phrase leans in slightly held back, presses forward toward its middle (`swell`),
    and broadens into its cadence (`rit`). `lean` (default 0.06) is the opening hesitation.
    """
    pts, t = [], float(start)
    for ph in phrases:
        length, bpm, swell, rit = ph[0], ph[1], ph[2], ph[3]
        lean = ph[4] if len(ph) > 4 else 0.06
        pts.append((t, bpm * (1.0 - lean)))
        pts.append((t + length * 0.42, bpm * (1.0 + swell)))
        pts.append((t + length * 0.80, bpm * (1.0 + swell * 0.25)))
        pts.append((t + length * 0.97, bpm * (1.0 - rit)))
        t += length
    pts.append((t, pts[-1][1]))
    return pts


# ----------------------------------------------------------------------------
# Piano voice (Julius Blüthner Concert Grand multi-velocity sample engine)
# ----------------------------------------------------------------------------
def _cap_piano_envelope(folder, midi_pitch, vel_layer, detune, atk, sus, rel):
    """Cap (sus, rel) in beats so the envelope never outlasts the sample buffer."""
    clock = get_current_clock()
    if clock is None:
        return sus, rel
    inst_map = get_sample_instrument(folder)
    region, semi = inst_map.select(midi_pitch, velocity=vel_layer)
    eff_rate = 2.0 ** ((semi + detune / 100.0) / 12.0)
    win_sec = get_sample(region.filepath).duration / eff_rate
    b0 = clock.logical_beats
    t0 = clock.beat_to_seconds(b0)
    max_end_beat = clock.seconds_to_beat(t0 + win_sec * 0.94)
    max_env_beats = max(0.06, max_end_beat - b0)
    if atk + sus + rel > max_env_beats:
        avail = max(0.04, max_env_beats - atk)
        sus_ratio = clamp(sus / max(1e-6, sus + rel), 0.72, 0.86)
        sus = avail * sus_ratio
        rel = max(0.02, avail - sus)
    return sus, rel


def piano_note(freq, amp=0.22, dur=0.5, pedal=0.0, accent=1.0, una=False,
               cantabile=False, pan_offset=0.0, rich=True, in_sweep=False):
    """One piano string-group strike at exact frequency `freq` (Hz). Does not advance time.

    Uses the multi-velocity Blüthner Concert Grand sample libraries (`samples/piano` and
    `samples/piano_una_corda`) with continuous layer-RMS compensation so timbre shifts
    organically across `pp`, `p`, `mf`, and `f` without stair-step volume jumps.
    `pedal` > 0: damper pedal held for `pedal` beats from onset, then cleanly damped;
    `pedal` == 0: dry/secco articulation.
    """
    f = float(freq)
    midi_pitch = clamp(hz_to_midi(f), 14.0, 111.0)
    oct_pos = math.log2(max(f, 24.0) / REF_HZ)
    pan_scale = 0.20 if f < 200.0 else (0.45 if f < 400.0 else 0.65)
    pan = clamp((-0.14 + 0.05 * oct_pos + pan_offset) * pan_scale, -0.25, 0.25)

    if f < 110.0:
        reg = 0.58
    elif f < 240.0:
        reg = 0.68
    elif f < 520.0:
        reg = 1.06 if (in_sweep or cantabile) else 1.02
    else:
        reg = (1.22 if (in_sweep or cantabile) else 1.16) * ((520.0 / f) ** 0.05)

    raw_v = clamp(amp * accent, 0.015, 0.95)
    vel = clamp(raw_v ** 1.20, 0.008, 0.95)
    sensitive = una or (raw_v < 0.14 and accent < 0.95 and not in_sweep)
    bite = clamp(accent ** 1.35, 0.65, 1.85)
    touch = raw_v * (bite ** 0.45) * (1.12 if in_sweep else 1.0)

    if una:
        folder = "piano_una_corda"
        vel_layer = "pp" if touch < 0.145 else "p"
        layer_rms = _UNA_CORDA_LAYER_RMS[vel_layer]
    else:
        folder = "piano"
        if touch < 0.130:
            vel_layer = "pp"
        elif touch < 0.195:
            vel_layer = "p"
        elif touch < 0.275:
            vel_layer = "mf"
        else:
            vel_layer = "f"
        layer_rms = _PIANO_LAYER_RMS[vel_layer]

    eff_amp = (
        vel * reg * (0.96 if una else 1.26) * (1.08 if cantabile else 1.0)
    ) / layer_rms
    atk = 0.0014 if una else 0.0004

    clock = get_current_clock()
    b0 = clock.logical_beats if clock is not None else 0.0
    eff_pedal = _clamp_pedal_tail(b0, dur, pedal, f, in_sweep=in_sweep)

    # Keep pedal sustain open across the span; samples already have natural register decay
    ring_scale = clamp(1.05 - 0.03 * max(0.0, oct_pos - 2.5), 0.88, 1.05)

    if eff_pedal > 0.0:
        hold = max(dur * 1.18, eff_pedal * ring_scale)
        max_rel = 1.45 if f < 160.0 else (1.20 if f < 520.0 else 0.95)
        rel = clamp(hold * 0.30, 0.30, max_rel)
        min_sus = min(dur * 0.96, max(0.06, eff_pedal - atk - 0.18))
        sus = max(min_sus, hold - atk - rel)
        send = 0.29 if in_sweep else (0.25 if (cantabile or sensitive) else 0.21)
    else:
        # Damper pedal UP (secco / staccato / martellato): dampers mute immediately
        sus = max(0.03, dur * 0.55)
        rel = clamp(dur * 0.38, 0.08, 0.28)
        send = 0.11

    detune = 0.0 if rich else -0.35
    cut = clamp(8200.0 + f * (20.0 + 34.0 * raw_v * bite), 9800.0 if in_sweep else 8800.0, 21000.0)
    if una:
        cut = clamp(cut * 0.88, 7200.0, 19200.0)

    if _has_sample_bank(folder):
        sus, rel = _cap_piano_envelope(folder, midi_pitch, vel_layer, detune, atk, sus, rel)
        total_env = sus + rel
        dyn_lift_scale = clamp((raw_v - 0.08) / 0.16, 0.08, 1.0) * (0.35 if una else 1.0)
        if (
            clock is not None
            and eff_pedal > 0.9
            and f >= 220.0
            and in_sweep
        ):
            t0_sec = clock.beat_to_seconds(b0)
            b_mid = clock.seconds_to_beat(t0_sec + 0.85) - b0
            b_sustain_bloom = clock.seconds_to_beat(t0_sec + 2.20) - b0
            if total_env > b_mid + 0.25:
                base_lift = 1.85 if f >= 520.0 else 1.38
                t1 = min(b_mid, total_env * 0.36)
                t2 = min(max(t1 + 0.30, b_sustain_bloom), total_env * 0.80)
                lift = 1.0 + (base_lift - 1.0) * dyn_lift_scale
                if lift > 1.03 and t2 > t1 + 0.10:
                    mid_lift = 1.0 + 0.38 * (lift - 1.0)
                    amp_arg = [
                        (0.0, eff_amp),
                        (t1, eff_amp * mid_lift),
                        (t2, eff_amp * lift),
                    ]
                else:
                    amp_arg = eff_amp
            else:
                amp_arg = eff_amp
        else:
            amp_arg = eff_amp

        sample_instrument(
            folder,
            midi_pitch,
            amp=amp_arg,
            pan=pan,
            velocity=vel_layer,
            attack=atk,
            decay=0.0,
            sustain=sus,
            sustain_level=1.0,
            release=rel,
            cutoff=cut,
            detune_cents=detune,
            send=send,
            loop=False,
        )
    else:
        if clock is not None:
            natural_win_sec = clamp(5.2 - 0.55 * max(0.0, oct_pos), 1.8, 5.2)
            t0 = clock.beat_to_seconds(b0)
            max_env_beats = max(0.08, clock.seconds_to_beat(t0 + natural_win_sec) - b0)
            if atk + sus + rel > max_env_beats:
                avail = max(0.05, max_env_beats - atk)
                sus_ratio = clamp(sus / max(1e-6, sus + rel), 0.70, 0.85)
                sus = avail * sus_ratio
                rel = max(0.03, avail - sus)
        brightness = clamp((0.20 if una else 0.34) + 0.50 * clamp(touch, 0.0, 0.85), 0.12, 0.88)
        play_hz(
            f,
            synth="piano",
            brightness=brightness,
            amp=clamp(eff_amp * _NATIVE_PIANO_GAIN, 0.0, 1.8),
            pan=pan,
            attack=0.004 if una else 0.001,
            decay=0.0,
            sustain=sus,
            sustain_level=1.0,
            release=rel,
            cutoff=min(cut, 19800.0),
            detune_cents=detune,
            send=send,
        )


def chord(freqs, amp=0.24, dur=1.0, pedal=0.0, roll=0.0, accent=1.0, una=False,
          top=1.38, cantabile_top=True, bass=1.15, hold_dur=None):
    """Voiced chord (outer voices projected, inner voices translucent); advances `dur`."""
    notes = sorted(float(f) for f in freqs)
    n = len(notes)
    if n == 0:
        sleep(dur)
        return
    per = amp / (n ** 0.68)
    max_roll = min(roll, dur * 0.42) if n > 1 else 0.0
    step = max_roll / (n - 1) if (n > 1 and max_roll > 0) else 0.0
    eff_dur = dur if hold_dur is None else float(hold_dur)
    el = 0.0
    for i, f in enumerate(notes):
        is_top = i == n - 1 and n > 1
        if is_top:
            w, acc = top, accent * 1.08
        elif i == 0 and n > 2:
            w, acc = bass, accent * 1.03
        elif i == 0 and n == 2 and cantabile_top:
            w, acc = 0.96, accent * 1.02
        else:
            w, acc = 0.78, max(0.85, accent * 0.92)
        piano_note(f, amp=per * w, dur=max(0.05, eff_dur - el),
                   pedal=max(0.0, pedal - el) if pedal > 0 else 0.0,
                   accent=acc, una=una, cantabile=(cantabile_top and (is_top or n <= 2)), rich=(n <= 4))
        if step > 0 and i < n - 1:
            sleep(step)
            el += step
    sleep(max(0.0, dur - el))


def sweep(freqs, beats, a0=0.14, a1=0.24, pedal=True, tail=1.5, una=False,
          accent_every=4, rubato=0.28, surge=1.35):
    """Rubato arpeggio / cascade over exactly `beats` (tenuto start, rush, singing arrival)."""
    n = len(freqs)
    if n == 0:
        sleep(beats)
        return
    max_f = max(float(x) for x in freqs)
    peak_idx = max(range(n), key=lambda k: float(freqs[k]))
    is_arch = (0 < peak_idx < n - 1) and (a1 >= a0)
    ws = []
    for i in range(n):
        p = i / float(max(1, n - 1))
        w = 1.0
        if n >= 4 and rubato > 0:
            w = 1.0 - rubato * 0.32 * math.sin(math.pi * p)
            if i == 0:
                w += rubato * 0.36
            elif i == n - 1:
                w += rubato * (0.22 if is_arch else 0.30)
            elif is_arch and i == peak_idx:
                w += rubato * 0.24
        ws.append(max(0.45, w))
    tot = sum(ws)
    steps = [w / tot * beats for w in ws]
    el = 0.0
    for i, f in enumerate(freqs):
        if is_arch:
            if i <= peak_idx:
                up_p = i / float(max(1, peak_idx))
                a = a0 + (a1 - a0) * (up_p ** surge)
            else:
                dn_p = (i - peak_idx) / float(max(1, n - 1 - peak_idx))
                a_end = a0 + 0.35 * (a1 - a0)
                a = a1 - (a1 - a_end) * (dn_p ** 1.15)
        else:
            p = i / float(max(1, n - 1))
            sp = p ** surge if a1 >= a0 else 1.0 - (1.0 - p) ** surge
            a = a0 + (a1 - a0) * sp
        if i == 0:
            acc = 1.22 if not una else 1.08
        elif is_arch and abs(float(f) - max_f) < 1e-6:
            acc = 1.34 if not una else 1.16
        elif i == n - 1:
            acc = (1.10 if is_arch else 1.32) if a1 >= a0 else 1.08
        elif accent_every and i % accent_every == 0:
            acc = 1.24 if not una else 1.10
        else:
            acc = 0.94
        st = steps[i]
        rem_in_sweep = max(0.05, beats - el)
        t = (rem_in_sweep + max(float(tail), 2.2)) if pedal else 0.0
        piano_note(f, amp=a, dur=st, pedal=t, accent=acc, una=una, rich=(st >= 0.16), in_sweep=True)
        sleep(st)
        el += st


def _top_pitch_hz(p, res):
    if p is None:
        return None
    if isinstance(p, (list, tuple)):
        return max(res(x) for x in p) if p else None
    return res(p)


def line(events, f0=None, pedal=3.6, una=False, legato=1.2, pan=0.0, gain=1.0, roll=0.035):
    """Singing melodic line. Events: (pitch, dur, amp[, accent[, roll]]).

    pitch: None = rest; number = partial of f0 (if f0 given) else Hz;
           list/tuple = chord (each element resolved the same way, top voice sung).
    """
    res = (lambda x: h(f0, x)) if f0 is not None else (lambda x: float(x))
    for idx, ev in enumerate(events):
        p, dur, amp = ev[0], float(ev[1]), float(ev[2]) * gain
        acc = float(ev[3]) if len(ev) > 3 else 1.0
        rl = float(ev[4]) if len(ev) > 4 else roll
        if p is None:
            sleep(dur)
            continue
        if pedal > 0:
            cur_hz = _top_pitch_hz(p, res)
            if idx + 1 < len(events):
                nxt_p, nxt_dur = events[idx + 1][0], float(events[idx + 1][1])
                if nxt_p is None:
                    ped = min(float(pedal), dur + max(nxt_dur * 0.90, min(1.8, float(pedal) * 0.55)))
                else:
                    nxt_hz = _top_pitch_hz(nxt_p, res)
                    semi = (
                        abs(12.0 * math.log2(max(nxt_hz, 1e-6) / max(cur_hz, 1e-6)))
                        if (cur_hz and nxt_hz)
                        else 12.0
                    )
                    if semi <= 2.6:
                        # Stepwise melodic motion: warm half-pedal / legato overlap without full-bar blur
                        step_overlap = clamp(
                            max(dur * 0.55, nxt_dur * 0.65, (legato - 1.0) * 2.2),
                            0.55,
                            1.45,
                        )
                        ped = min(float(pedal), dur + step_overlap)
                    else:
                        leap_overlap = max(
                            dur * max(0.65, legato - 0.45),
                            min(nxt_dur * 1.15 + 0.65, float(pedal) * 0.65),
                        )
                        ped = min(float(pedal), dur + leap_overlap)
            else:
                ped = min(float(pedal), max(dur * max(1.45, legato), dur + 1.50))
        else:
            ped = 0.0
        if isinstance(p, (list, tuple)):
            chord([res(x) for x in p], amp=amp, dur=dur, pedal=ped, roll=rl, accent=acc,
                  una=una, top=1.38)
        else:
            piano_note(res(p), amp=amp, dur=dur, pedal=ped,
                       accent=acc, una=una, cantabile=True, pan_offset=pan)
            sleep(dur)


def figure(pattern, beats, step=0.5, amp=0.14, amp_end=None, pedal_every=None, una=False,
           accent_every=None, accent=1.15, tail=0.6, dry=False, swing=0.0, rich=None):
    """Cycle a repeating accompaniment figure (list of Hz) for exactly `beats`.

    Notes inside one pedal span ring together and clear cleanly at the span boundary;
    `dry=True` plays unpedaled. `accent_every` accents every k-th note.
    """
    amp_end = amp if amp_end is None else amp_end
    if pedal_every is not None:
        span = float(pedal_every)
    elif beats <= 6.0:
        span = float(beats)
    elif abs(beats % 3.0) < 1e-6 and abs(beats % 4.0) > 1e-6:
        span = 3.0
    else:
        span = 4.0
    nsteps = max(1, int(round(beats / step)))
    t = 0.0
    for i in range(nsteps):
        st = step * (1.0 + swing if i % 2 == 0 else 1.0 - swing)
        if i == nsteps - 1:
            st = max(0.0, beats - t)
        prog = t / beats if beats > 0 else 0.0
        a = amp + (amp_end - amp) * prog
        acc = accent if (accent_every and i % accent_every == 0) else 0.94
        if dry:
            ped = 0.0
        else:
            span_end = min(beats, (math.floor(t / span + 1e-9) + 1) * span)
            catch = min(float(tail), 0.20 if span_end >= beats - 1e-6 else 0.16)
            ped = max(st, span_end - t) + catch
        piano_note(pattern[i % len(pattern)], amp=a, dur=st, pedal=ped, accent=acc, una=una,
                   rich=(st >= 0.2) if rich is None else rich, in_sweep=True)
        sleep(st)
        t += st


def trem(f_lo, f_hi, beats, step=0.125, amp=0.16, amp_end=None, pedal=True, accent=1.0):
    """Measured tremolo between two pitches (or chords) for exactly `beats`."""
    amp_end = amp if amp_end is None else amp_end
    n = max(2, int(round(beats / step)))
    for i in range(n):
        a = amp + (amp_end - amp) * i / (n - 1)
        x = f_lo if i % 2 == 0 else f_hi
        xs = x if isinstance(x, (list, tuple)) else [x]
        t = i * step
        span_end = min(beats, (math.floor(t / 2.0 + 1e-9) + 1) * 2.0)
        ped = (max(step, span_end - t) + 0.16) if pedal else 0.0
        for f in xs:
            piano_note(f, amp=a / (len(xs) ** 0.6), dur=step,
                       pedal=ped,
                       accent=accent if i % 4 == 0 else 0.92, rich=False, in_sweep=True)
        sleep(beats / n)


def _resonance_swell(fundamentals, beats, amp=0.055, attack=0.55, partials=None):
    """Single sympathetic open-string soundboard swell over `beats`."""
    f_list = fundamentals if isinstance(fundamentals, (list, tuple)) else [fundamentals]
    dur_beats = float(beats)
    is_quiet = amp <= 0.054
    if partials is not None:
        p_tuple = tuple(partials)
        max_rf = 1350.0 if is_quiet else 2400.0
    elif is_quiet:
        p_tuple = (3, 4, 5, 6, 8) if len(f_list) == 1 else (3, 4, 6, 8)
        max_rf = 1350.0
    else:
        p_tuple = (3, 4, 5, 6, 7, 8, 10, 12, 16) if len(f_list) == 1 else (3, 4, 5, 6, 8, 10, 12)
        max_rf = 2400.0

    res_freqs = []
    for f0 in f_list:
        for p_idx in p_tuple:
            rf = h(f0, p_idx)
            if 95.0 <= rf <= max_rf:
                res_freqs.append((p_idx, rf))
    if not res_freqs:
        sleep(dur_beats)
        return
    res_freqs.sort(key=lambda item: item[1])

    # Non-linear dynamic scaling matching the piano's velocity curve:
    # quiet / melodic passages get a light, gradual halo that blends into incoming keys
    # without any ~1s post-attack bass swell.
    dyn_factor = clamp((amp - 0.036) / 0.032, 0.14, 1.15)
    eff_amp = amp * (dyn_factor ** 1.45)
    per_v = (eff_amp * 4.2) / (len(res_freqs) ** 0.65)
    lead_in = min(0.06, dur_beats * 0.02)
    stagger_span = 0.46 if is_quiet else 0.44
    max_step = 0.36 if is_quiet else 0.26
    step = min(max_step, (dur_beats * stagger_span) / max(1, len(res_freqs)))
    el = 0.0
    if lead_in > 0.0:
        sleep(lead_in)
        el += lead_in
    for idx, (p_idx, rf) in enumerate(res_freqs):
        oct_p = math.log2(max(rf, 24.0) / REF_HZ)
        rem = max(0.24, dur_beats - el)
        if is_quiet:
            atk = min(max(1.20, dur_beats * 0.38, attack * 2.4 + 0.16 * idx), rem * 0.52)
            dec = rem * 0.12
            sus = rem * 0.22
            sus_lvl = 0.84
            w_i = clamp(0.96 - 0.05 * max(0, p_idx - 3), 0.55, 0.96)
        else:
            atk = min(max(1.15, dur_beats * 0.34, attack * 2.2 + 0.12 * idx), rem * 0.48)
            dec = rem * 0.12
            sus = rem * 0.26
            sus_lvl = 0.86
            # Emphasize spectral overtones (partials 4..12) in mf/f passages, softer on low partials
            w_i = 1.08 if 4 <= p_idx <= 12 else (0.76 if p_idx < 4 else 0.92)
        rel = max(0.14, rem - atk - dec - sus - 0.02)
        dyn_norm = clamp(dyn_factor, 0.0, 1.0)
        cutoff_hz = clamp(rf * (3.8 + 3.7 * dyn_norm), 260.0, 1600.0 + 3600.0 * dyn_norm)
        pan_pos = clamp((-0.12 + 0.045 * oct_p) * (0.25 if rf < 220.0 else 0.60), -0.22, 0.22)
        if _has_sample_bank("piano_resonance"):
            sample_instrument(
                "piano_resonance",
                clamp(hz_to_midi(rf), 17.0, 99.0),
                amp=per_v * w_i,
                pan=pan_pos,
                attack=atk,
                decay=dec,
                sustain=sus,
                sustain_level=sus_lvl,
                release=rel,
                cutoff=cutoff_hz,
                send=0.35 if is_quiet else 0.45,
                loop=True,
            )
        else:
            play_hz(
                rf,
                synth="additive",
                partials=(1.0, 0.32, 0.10),
                partial_decay=(0.35, 0.85, 1.45),
                amp=clamp(per_v * w_i * _NATIVE_RESONANCE_GAIN, 0.0, 1.0),
                pan=pan_pos,
                attack=atk,
                decay=dec,
                sustain=sus,
                sustain_level=sus_lvl,
                release=rel,
                cutoff=min(cutoff_hz, 19800.0),
                send=0.35 if is_quiet else 0.45,
            )
        if step > 0.0 and idx < len(res_freqs) - 1:
            sleep(step)
            el += step
    sleep(max(0.0, dur_beats - el))


def resonance(fundamentals, beats, amp=0.055, attack=0.55, partials=None):
    """Sympathetic open-string soundboard bloom under a held pedal; advances `beats`."""
    _resonance_swell(fundamentals, float(beats), amp=amp, attack=attack, partials=partials)


def pedal_part(plan, amp=0.064):
    """Run resonance swells along a plan [(fundamentals_or_None, beats, amp_or_scale[, dry_after]), ...]."""
    if not _PEDAL_SPANS:
        set_pedal_plan(plan)
    for item in plan:
        fs, b = item[0], float(item[1])
        sc = float(item[2]) if len(item) > 2 else 1.0
        if fs is None or sc <= 0.0:
            sleep(b)
        else:
            eff_amp = sc if sc < 0.15 else (amp * sc)
            resonance(fs, b, amp=eff_amp)


def tone():
    """Master voicing aligned to the Blüthner Model 1 Concert Grand acoustic profile."""
    return fx(
        "eq",
        low_shelf=-0.8,
        low_freq=150.0,
        mid_gain=1.9,
        mid_freq=2100.0,
        mid_q=0.70,
        high_shelf=4.2,
        high_freq=9600.0,
    )


def hall(send=0.28, room=0.86, damp=0.28, trim=0.78):
    """Shared concert-hall bus (enter with `with hall():`)."""
    return bus(
        "concert_hall",
        fx=[
            fx("hpf", cutoff=175.0),
            fx("eq", low_shelf=-1.4, mid_gain=0.8, high_shelf=0.7, low_freq=200.0, high_freq=6800.0),
            fx("reverb", room=room, damp=damp, mix=1.0),
            fx("level", amp=round(trim * 0.92, 4)),
        ],
        send=send,
    )


def motif(cells, f0, amp=0.24, mult=1, shape=None, accents=None):
    """Turn a motif [(partial or [partials] or None, dur), ...] into `line` events on f0.

    `mult` scales partials (2 = up an octave). `shape` is a list of amp multipliers.
    """
    ev = []
    for i, c in enumerate(cells):
        p, d = c[0], c[1]
        m = shape[i % len(shape)] if shape else 1.0
        acc = accents[i % len(accents)] if accents else (1.08 if i == 0 else 1.0)
        if p is None:
            ev.append((None, d, 0))
        elif isinstance(p, (list, tuple)):
            ev.append(([h(f0, x * mult) for x in p], d, amp * m, acc))
        else:
            ev.append((h(f0, p * mult), d, amp * m, acc))
    return ev
