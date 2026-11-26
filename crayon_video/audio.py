"""Narration, background music and sound effects — all generated offline.

- Voice: HTS voice "Mei" (MMDAgent, CC BY 3.0) via pyopenjtalk, then warmed up
  with EQ (softer highs, fuller low-mids), gentle compression and a small room.
- Music: a lo-fi "crayon" groove synthesised from scratch (Rhodes-like keys,
  round bass, brushed drums, kalimba melody, vinyl crackle) with per-scene moods.
- SFX: impact / whoosh / fall / pop / ding / scribble.
"""
import os

import numpy as np
from scipy import signal

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.path.join(HERE, "assets", "voices")


# ================================================================== voice
_ENG = {}


def _engine(name):
    if name not in _ENG:
        from pyopenjtalk.htsengine import HTSEngine
        _ENG[name] = HTSEngine(os.path.join(VOICES, f"{name}.htsvoice").encode())
    return _ENG[name]


def _resample(x, sr):
    if sr == SR:
        return x
    return signal.resample_poly(x, SR, sr).astype(np.float32)


def warm(x):
    """EQ + soft compression + small room: makes the synthetic voice softer."""
    sos_hs = signal.butter(2, 5200, "lowpass", fs=SR, output="sos")
    bright = x - signal.sosfilt(sos_hs, x)
    y = x - 0.55 * bright                                  # tame harsh highs
    lowmid = signal.sosfilt(signal.butter(2, [150, 450], "bandpass", fs=SR, output="sos"), x)
    y = y + 0.35 * lowmid                                  # body / chest
    y = signal.sosfilt(signal.butter(2, 70, "highpass", fs=SR, output="sos"), y)
    # gentle compressor (RMS follower)
    env = np.sqrt(signal.sosfilt(signal.butter(1, 12, fs=SR, output="sos"), y ** 2) + 1e-9)
    thr = np.percentile(env, 70)
    gain = np.where(env > thr, (thr / env) ** 0.4, 1.0)
    y = y * gain
    # small warm room
    n = int(0.28 * SR)
    r = np.random.default_rng(3)
    ir = r.normal(0, 1, n) * np.exp(-np.linspace(0, 9, n))
    ir = signal.sosfilt(signal.butter(1, 3000, fs=SR, output="sos"), ir)
    ir /= np.abs(ir).sum() / 6
    wet = signal.fftconvolve(y, ir)[:len(y)]
    y = y + 0.12 * wet
    return (y / (np.abs(y).max() + 1e-9) * 0.9).astype(np.float32)


def speak(text, voice="mei_normal", speed=0.95, half_tone=-1.0, alpha=0.55):
    import pyopenjtalk
    eng = _engine(voice)
    eng.refresh()
    eng.set_speed(speed)
    eng.add_half_tone(half_tone)
    try:
        eng.set_alpha(alpha)
    except AttributeError:
        pass
    labels = pyopenjtalk.extract_fullcontext(text)
    x = np.asarray(eng.synthesize(labels), np.float32) / 32768.0
    x = _resample(x, eng.get_sampling_frequency())
    # trim leading/trailing silence
    nz = np.where(np.abs(x) > 0.01)[0]
    if len(nz):
        x = x[max(0, nz[0] - 600): nz[-1] + 2400]
    return warm(x)


# ================================================================== helpers
def _t(sec):
    return np.arange(int(sec * SR)) / SR


def _add(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    j = min(len(buf), i + len(x))
    s = max(0, -i)
    buf[max(i, 0):j] += x[s:j - i] * gain


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lowpass(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "lowpass", fs=SR, output="sos"), x)


def highpass(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "highpass", fs=SR, output="sos"), x)


def bandpass(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


# ================================================================== instruments
def keys(freq, dur, vel=0.5, rng=None):
    """Rhodes-ish electric piano: FM bell attack, warm sustained body, tremolo."""
    t = _t(dur + 1.2)
    env = np.exp(-t * 1.1) * np.minimum(1, t * 200)
    mod = (1.4 * np.exp(-t * 6) + 0.25) * np.sin(2 * np.pi * freq * t)
    det = 1 + (rng.uniform(-0.0015, 0.0015) if rng is not None else 0)
    x = np.sin(2 * np.pi * freq * det * t + mod) * env
    x += 0.25 * np.sin(2 * np.pi * freq * 2 * t) * env * np.exp(-t * 2)
    x *= 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
    rel = np.clip((dur + 1.2 - t) / 1.2, 0, 1)
    return (x * rel * vel).astype(np.float32)


def bass(freq, dur, vel=0.6):
    t = _t(dur)
    env = np.exp(-t * 2.2) * np.minimum(1, t * 300) * np.clip((dur - t) / 0.05, 0, 1)
    x = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 6)
    return (np.tanh(1.5 * x) * env * vel).astype(np.float32)


def kalimba(freq, vel=0.35):
    t = _t(1.6)
    x = np.sin(2 * np.pi * freq * t) * np.exp(-t * 3.2)
    x += 0.35 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t * 18)  # tine "ping"
    x *= np.minimum(1, t * 500)
    return (x * vel).astype(np.float32)


def kick(vel=0.9):
    t = _t(0.45)
    f = 45 + 80 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 9) * vel).astype(np.float32)


def brush(vel=0.3, length=0.22, rng=None):
    rng = rng or np.random.default_rng()
    t = _t(length)
    n = rng.normal(0, 1, len(t))
    x = bandpass(n, 1500, 7000) * np.exp(-t * 18) * np.minimum(1, t * 80)
    return (x * vel).astype(np.float32)


def hat(vel=0.12, rng=None):
    rng = rng or np.random.default_rng()
    t = _t(0.07)
    x = highpass(rng.normal(0, 1, len(t)), 7000) * np.exp(-t * 70)
    return (x * vel).astype(np.float32)


def pad(freqs, dur, vel=0.12):
    t = _t(dur)
    x = np.zeros(len(t), np.float32)
    for f in freqs:
        for d in (-0.003, 0.003):
            x += np.sin(2 * np.pi * f * (1 + d) * t + np.sin(2 * np.pi * 0.2 * t))
    x = lowpass(x, 1200)
    env = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.0)
    return (x * env * vel / len(freqs)).astype(np.float32)


# ================================================================== music
CHORDS = {
    "Fmaj7": [53, 57, 60, 64], "Em7": [52, 55, 59, 62], "Dm7": [50, 53, 57, 60], "Cmaj7": [48, 52, 55, 59],
    "Am7": [45, 48, 52, 55], "Gsus": [43, 48, 50, 55], "G7": [43, 47, 50, 53], "Bbmaj7": [46, 50, 53, 57],
    "Am": [45, 48, 52], "F": [41, 45, 48], "Dm": [38, 45, 50, 53], "E7": [40, 44, 47, 50],
}
MOODS = {
    #           progression                               bpm  drums  melody keys
    "main":    (["Fmaj7", "Em7", "Dm7", "Cmaj7"],         84, True,  True,  0.30),
    "light":   (["Cmaj7", "Am7", "Fmaj7", "G7"],          88, True,  True,  0.30),
    "build":   (["Dm7", "Em7", "Fmaj7", "G7"],            92, True,  False, 0.32),
    "tense":   (["Am", "F", "Dm", "E7"],                  72, False, False, 0.30),
    "reflect": (["Fmaj7", "Em7", "Dm7", "Cmaj7"],         76, False, True,  0.28),
}


def music_section(mood, dur, seed=0):
    """Render `dur` seconds of the groove in a given mood."""
    out = np.zeros(int((dur + 2) * SR), np.float32)
    rng = np.random.default_rng(seed)
    if mood == "hook":
        # low drone + heartbeat: tension under the cold open
        t = _t(dur)
        drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t)) * 0.10
        drone *= np.minimum(1, t / 0.4) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.5 * t))
        rise = lowpass(rng.normal(0, 1, len(t)), 2500) * (t / dur) ** 3 * 0.06
        _add(out, (drone + rise).astype(np.float32), 0)
        b = 0.0
        while b < dur - 0.3:
            _add(out, kick(0.55), b)
            _add(out, kick(0.35), b + 0.22)
            b += 0.95
        return out[:int(dur * SR)]

    prog, bpm, drums, melody, kv = MOODS[mood]
    beat = 60.0 / bpm
    bar = beat * 4
    swing = beat * 0.08
    scale = [60, 62, 64, 67, 69, 72, 74, 76]  # C major pentatonic-ish
    nbars = int(np.ceil(dur / bar))
    for bi in range(nbars):
        t0 = bi * bar
        ch = CHORDS[prog[bi % len(prog)]]
        # keys: chord on 1, soft re-strike on the "and" of 3
        for k, n in enumerate(ch):
            _add(out, keys(midi(n + 12), bar * 0.55, kv * 0.5, rng), t0 + k * 0.012)
            _add(out, keys(midi(n + 12), bar * 0.3, kv * 0.28, rng), t0 + beat * 2.5 + swing + k * 0.01)
        # bass
        root = midi(ch[0] - 12 if ch[0] >= 45 else ch[0])
        _add(out, bass(root, beat * 1.6, 0.42), t0)
        _add(out, bass(root * (1.5 if mood != "tense" else 1.0), beat * 0.9, 0.3), t0 + beat * 2.5 + swing)
        if drums:
            for b in range(4):
                tb = t0 + b * beat
                if b in (0, 2):
                    _add(out, kick(0.55 if b == 0 else 0.4), tb)
                if b in (1, 3):
                    _add(out, brush(0.22, rng=rng), tb)
                _add(out, hat(0.07, rng), tb)
                _add(out, hat(0.045, rng), tb + beat / 2 + swing)
        elif mood == "tense":
            _add(out, kick(0.45), t0)
            _add(out, pad([midi(n) for n in ch], bar + 1.0, 0.16), t0)
        else:
            _add(out, pad([midi(n + 12) for n in ch], bar + 1.0, 0.07), t0)
        if melody and bi % 2 == 1:
            for k in range(rng.integers(2, 4)):
                n = scale[rng.integers(0, len(scale))] + 12
                _add(out, kalimba(midi(n), 0.10), t0 + beat * rng.choice([0, 1, 1.5, 2, 3]) + swing)
    return out[:int(dur * SR)]


def vinyl(dur, seed=5):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = lowpass(rng.normal(0, 1, n), 4000) * 0.004
    clicks = np.zeros(n, np.float32)
    idx = rng.integers(0, n, int(dur * 6))
    clicks[idx] = rng.uniform(0.02, 0.08, len(idx)) * rng.choice([-1, 1], len(idx))
    return (x + highpass(clicks, 1500)).astype(np.float32)


def build_music(sections, total):
    """sections: list of (start, dur, mood). Crossfades between moods."""
    out = np.zeros(int((total + 1) * SR), np.float32)
    xf = 0.6
    for i, (st, dur, mood) in enumerate(sections):
        x = music_section(mood, dur + xf, seed=i)
        t = np.arange(len(x)) / SR
        fade = np.minimum(1, t / xf) if i else np.minimum(1, t / 0.05)
        fade = fade * np.clip((len(x) / SR - t) / xf, 0, 1)
        _add(out, x * fade, st)
    out[:int(total * SR)] += vinyl(total)
    out = lowpass(out, 9000)  # lo-fi warmth
    out /= np.abs(out).max() + 1e-9
    # fade out at the very end
    n_end = int(2.5 * SR)
    end = int(total * SR)
    out[end - n_end:end] *= np.linspace(1, 0, n_end)
    out[end:] = 0
    return out[:end]


# ================================================================== SFX
def sfx(kind, seed=0):
    rng = np.random.default_rng(seed)
    if kind == "impact":
        t = _t(1.2)
        f = 38 + 90 * np.exp(-t * 18)
        boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5)
        hit = lowpass(rng.normal(0, 1, len(t)), 1800) * np.exp(-t * 25)
        return (np.tanh(1.6 * boom) * 0.9 + 0.5 * hit).astype(np.float32)
    if kind == "whoosh":
        t = _t(0.55)
        n = rng.normal(0, 1, len(t))
        env = np.sin(np.pi * np.clip(t / 0.55, 0, 1)) ** 2
        lo = bandpass(n, 300, 1500)
        hi = bandpass(n, 1500, 6000)
        mix = (t / 0.55)
        return ((lo * (1 - mix) + hi * mix) * env * 0.7).astype(np.float32)
    if kind == "fall":
        t = _t(1.1)
        f = 900 * np.exp(-t * 2.2) + 90
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, (1.1 - t) * 4) * 0.35
        return (x + 0.8 * np.concatenate([np.zeros(int(0.85 * SR)), sfx("impact", seed)[:len(t) - int(0.85 * SR)]])
                ).astype(np.float32)
    if kind == "riser":  # rising tone + ticks while a number counts up
        t = _t(1.8)
        f = 220 * 2 ** (t * 1.6)
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18 * np.minimum(1, t * 3)
        ticks = np.zeros(len(t), np.float32)
        for k in range(24):
            i = int((1 - (1 - k / 24) ** 1.5) * 1.75 * SR)
            ticks[i:i + 400] += np.sin(2 * np.pi * 2400 * np.arange(400) / SR) * np.exp(-np.arange(400) / 60) * 0.25
        return (tone + ticks).astype(np.float32)
    if kind == "pop":
        t = _t(0.12)
        f = 500 + 900 * t / 0.12
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.5).astype(np.float32)
    if kind == "ding":
        x = kalimba(midi(84), 0.5) + kalimba(midi(91), 0.3)
        return x.astype(np.float32)
    if kind == "stamp":
        t = _t(0.35)
        thud = np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-t * 40)) / SR) * np.exp(-t * 14)
        slap = bandpass(rng.normal(0, 1, len(t)), 600, 4000) * np.exp(-t * 45)
        return (0.8 * thud + 0.6 * slap).astype(np.float32)
    raise ValueError(kind)


def scribble(dur, seed=0):
    """Crayon-on-paper scratching for the time an element is being drawn."""
    rng = np.random.default_rng(seed)
    t = _t(max(dur, 0.1))
    n = bandpass(rng.normal(0, 1, len(t)), 2200, 8000)
    strokes = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(3, 6) * t + rng.uniform(0, 6)) ** 2
    grit = lowpass(np.abs(rng.normal(0, 1, len(t))), 40)
    env = np.minimum(1, t / 0.05) * np.minimum(1, (t[-1] - t) / 0.08)
    return (n * strokes * grit * env * 0.5).astype(np.float32)


# ================================================================== mix
def duck(music, voice, depth=0.45):
    """Lower the music while the narrator is speaking."""
    env = np.abs(voice)
    env = signal.sosfilt(signal.butter(1, 4, fs=SR, output="sos"), env)
    env = np.clip(env / (np.percentile(env[env > 1e-4], 60) + 1e-9), 0, 1) if np.any(env > 1e-4) else env
    k = int(0.4 * SR)  # smooth attack/release
    env = signal.fftconvolve(env, np.ones(k) / k, mode="same")
    env = np.clip(env * 2, 0, 1)
    return music * (1 - depth * env)


def master(voice, music, fx, music_gain=0.30, fx_gain=0.55):
    n = len(voice)
    music = np.pad(music, (0, max(0, n - len(music))))[:n]
    fx = np.pad(fx, (0, max(0, n - len(fx))))[:n]
    mix = voice * 0.95 + duck(music, voice) * music_gain + fx * fx_gain
    # soft clip limiter
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    return (mix / (np.abs(mix).max() + 1e-9) * 0.92).astype(np.float32)
