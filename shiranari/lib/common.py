"""Shared building blocks for the 白鳴アーカイブ episodes.

Video: 720x1280 (vertical), 24fps, frames are float32 RGB arrays in [0, 1].
Audio: 44.1kHz stereo float32, built with `Mixer`.
"""
import os
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: F401  (re-exported)

W, H, FPS, SR = 720, 1280, 24, 44100
PI2 = 2 * np.pi
GOTH = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
PIX = '/usr/share/fonts/opentype/unifont/unifont_jp.otf'
BLUE = np.array([15, 41, 178], np.float32) / 255

rng = np.random.default_rng(0)


def set_seed(seed):
    """Reseed the shared generator used by every helper in this module."""
    global rng
    rng = np.random.default_rng(seed)
    return rng


# ------------------------------------------------------------------ image helpers
_fc = {}


def F(path, size):
    if (path, size) not in _fc:
        _fc[(path, size)] = ImageFont.truetype(path, size)
    return _fc[(path, size)]


def to_pil(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def to_np(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255.0


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def text_c(d, y, s, font, fill, stroke=0, sfill=None, dx=0):
    """Draw text horizontally centred on the frame."""
    bb = d.textbbox((0, 0), s, font=font, stroke_width=stroke)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0] + dx, y), s, font=font, fill=fill,
           stroke_width=stroke, stroke_fill=sfill)


def wrap_ja(text, n=15):
    """Greedy line wrap for Japanese captions, breaking after spaces/、/。 when possible."""
    lines, cur = [], ''
    for tok in __import__('re').findall(r'[^ 、。]*[ 、。]?', text):
        if not tok:
            continue
        if len(cur) + len(tok.rstrip(' ')) > n and cur:
            lines.append(cur.rstrip(' '))
            cur = ''
        cur += tok
        while len(cur) > n and not (len(cur) == n + 1 and cur[-1] in '。、？！」'):
            lines.append(cur[:n])
            cur = cur[n:]
    if cur.strip():
        lines.append(cur.rstrip(' '))
    return lines


def solid(rgb):
    return np.broadcast_to(np.asarray(rgb, np.float32), (H, W, 3)).copy()


YYf, XXf = np.mgrid[0:H, 0:W].astype(np.float32)
YY, XX = np.mgrid[0:H, 0:W]
_scan = np.ones((H, 1, 1), np.float32)
_scan[1::2] = 0.86
_r = ((XXf - W / 2) / (W / 2)) ** 2 + ((YYf - H / 2) / (H / 2)) ** 2
_vig = np.clip(1 - 0.38 * _r, 0.25, 1)[..., None]


def vhs(img, fi, g=0.0, noise=0.045, band=True):
    """VHS look: line jitter, chroma bleed, noise, tracking band, scanlines, vignette.

    g = glitch amount 0..1 (tearing blocks, colour split, noise lines).
    """
    jit = np.round(rng.normal(0, 0.5 + g * 5, H)).astype(np.int32)
    jit += np.round(1.5 * np.sin(np.arange(H) / 90 + fi * 0.7)).astype(np.int32)
    if g > 0.05:
        for _ in range(int(1 + g * 9)):
            y0 = rng.integers(0, H)
            h = rng.integers(6, int(30 + g * 180))
            a = int(15 + g * 140)
            jit[y0:y0 + h] += rng.integers(-a, a + 1)
    out = img[YY, (XX - jit[:, None]) % W]
    ch = 2 + int(g * 16)
    out[..., 0] = np.roll(out[..., 0], ch, 1)
    out[..., 2] = np.roll(out[..., 2], -ch, 1)
    out = out * 0.6 + np.roll(out, 1, 1) * 0.25 + np.roll(out, 2, 1) * 0.15
    nz = rng.normal(0, noise + g * 0.06, (H // 2, W // 2, 1)).astype(np.float32)
    out = out + np.repeat(np.repeat(nz, 2, 0), 2, 1)
    if band:
        b0 = H - 120 + int(10 * np.sin(fi * 0.3))
        bh = 34
        r = rng.random((bh, W)).astype(np.float32)
        out[b0:b0 + bh] += ((r > 0.84) * rng.random((bh, 1)) * 0.8)[..., None]
    if g > 0.3:
        for _ in range(int(g * 6)):
            y0 = rng.integers(0, H - 4)
            out[y0:y0 + rng.integers(1, 4)] = rng.random((1, W, 1)) * 0.9
    lum = out.mean(-1, keepdims=True)
    return (out * 0.8 + lum * 0.2) * _scan * _vig


def osd(img, items):
    """Overlay pixel-font on-screen text. items = [(x, y, text, size, (r,g,b)), ...]"""
    im = to_pil(img)
    d = ImageDraw.Draw(im)
    for (x, y, s, size, col) in items:
        d.text((x + 3, y + 3), s, font=F(PIX, size), fill=(0, 0, 0))
        d.text((x, y), s, font=F(PIX, size), fill=col)
    return to_np(im)


PLAY = (50, 70, "PLAY ▶", 64, (255, 255, 255))
STOP = (50, 70, "■ STOP", 64, (255, 255, 255))


def tape_start(t, fi, until=2.0):
    """Black → blue screen with PLAY, tracking noise rising toward `until`."""
    img = np.zeros((H, W, 3), np.float32) if t < 0.35 else solid(BLUE)
    img = vhs(img, fi, smooth((t - (until - 0.4)) / 0.4) * 0.5, noise=0.03)
    if t <= 0.45:
        return img
    return osd(img, [PLAY, (W // 2 - 216, H - 330, "※イヤホン推奨・音量注意", 36, (255, 255, 255))])


def tape_label(lt, title_no, title, label_main, label_date, label_note, provider):
    """Cassette label card. lt = local time (0..2.5s). Returns the finished frame."""
    im = Image.new('RGB', (W, H), (6, 6, 8))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([90, 420, 630, 800], 18, fill=(28, 28, 30), outline=(60, 60, 62), width=3)
    d.rectangle([130, 455, 590, 600], fill=(222, 214, 190))
    d.line([150, 560, 570, 560], fill=(180, 60, 60), width=2)
    d.text((160, 470), label_main, font=F(GOTH, 52), fill=(30, 30, 60))
    d.text((400, 485), label_date, font=F(GOTH, 40), fill=(30, 30, 60))
    d.text((160, 568), label_note, font=F(GOTH, 24), fill=(120, 40, 40))
    for cx in (250, 470):
        d.ellipse([cx - 55, 650, cx + 55, 760], fill=(12, 12, 12), outline=(70, 70, 70), width=3)
        d.ellipse([cx - 18, 687, cx + 18, 723], fill=(40, 40, 40))
    text_c(d, 860, f"白鳴アーカイブ #{title_no:02d}", F(PIX, 32), (200, 200, 200))
    text_c(d, 910, title, F(GOTH, 56), (235, 235, 235))
    a = smooth(lt / 0.3) * (1 - smooth((lt - 2.2) / 0.3))
    return to_np(im) * a


def label_frame(lt, fi, provider, **kw):
    img = vhs(tape_label(lt, provider=provider, **kw), fi, 0.04)
    if 0.3 < lt < 2.3:
        img = osd(img, [(40, H - 90, f"提供：{provider}", 40, (230, 230, 230))])
    return img


# ------------------------------------------------------------------ audio helpers
def T(n):
    return np.arange(n, dtype=np.float32) / SR


def ns(d):
    return int(d * SR)


def band_sig(x, lo, hi):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x)).astype(np.float32)


def band(n, lo, hi):
    """Band-limited noise, unit RMS."""
    y = band_sig(rng.normal(0, 1, n), lo, hi)
    return y / (np.std(y) + 1e-9)


def dec(n, tau):
    return np.exp(-T(n) / tau)


def env(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def sweep(n, f0, f1):
    f = f0 * (f1 / f0) ** (T(n) / (n / SR))
    return np.cumsum(f) / SR


def boom(d, f0, f1, tau, amp):
    n = ns(d)
    return np.sin(PI2 * sweep(n, f0, f1)) * dec(n, tau) * amp


def beep(d=0.55, f=1000, g=0.22):
    n = ns(d)
    return np.sin(PI2 * f * T(n)) * env(n, 0.005, 0.01) * g


def clunk_sig():
    n = ns(0.3)
    return band(n, 80, 2500) * dec(n, 0.03) * 0.33 + np.sin(PI2 * 55 * T(n)) * dec(n, 0.08) * 0.38


def knock_sig(g=0.6):
    n = ns(0.35)
    return (np.sin(PI2 * 95 * T(n)) * dec(n, 0.05) + band(n, 100, 1800) * dec(n, 0.012) * 0.6) * g


def glitch_sig(d, amp):
    n = ns(d)
    x = band(n, 200, 9000)
    x = np.repeat(x[::6], 6)[:n]
    x = np.round(x * 2) / 2
    return x * env(n, 0.005, 0.02) * amp


def tape_stop_sig(d=0.6):
    n = ns(d)
    ph = sweep(n, 220, 18)
    return (2 * (ph % 1) - 1) * np.linspace(0.14, 0, n) + band(n, 100, 3000) * np.linspace(0.06, 0, n)


def follower(x, tau=0.015):
    k = max(1, int(tau * SR))
    return np.convolve(np.abs(x), np.ones(k) / k, 'same')


# ------------------------------------------------------------------ voice
def tts(text, half_tone=0.0, speed=1.0):
    """Japanese TTS (pyopenjtalk), resampled to SR, trimmed, peak-normalised."""
    import pyopenjtalk
    x, sr = pyopenjtalk.tts(text, speed=speed, half_tone=half_tone)
    x = x.astype(np.float32) / 32768.0
    n = int(len(x) * SR / sr)
    y = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    idx = np.where(np.abs(y) > 0.01)[0]
    y = y[max(0, idx[0] - 800): idx[-1] + 2000]
    return y / (np.abs(y).max() + 1e-9)


def phone(x, drive=2.0, lo=320, hi=3300):
    """Telephone / PA-speaker colouring: band-limit + soft clip."""
    y = band_sig(x, lo, hi)
    y = np.tanh(drive * y / (np.abs(y).max() + 1e-9))
    return y / (np.abs(y).max() + 1e-9)


def whisperize(x):
    w = band(len(x), 500, 6000) * follower(x) * 3 + band_sig(x, 1500, 6000) * 0.8
    return w / (np.abs(w).max() + 1e-9)


def detune_layer(text, ht, speed, low=-12, mix=0.55):
    """Voice doubled an octave (or `low` semitones) below: the 'wrong' voice."""
    a = tts(text, ht, speed)
    b = tts(text, ht + low, speed)
    out = np.zeros(max(len(a), len(b)), np.float32)
    out[:len(a)] += a
    out[:len(b)] += b * mix
    return out / np.abs(out).max()


def room(x, lo=200, hi=1800, tail=0.25, decay=0.06):
    """Something heard through a wall / from another room."""
    y = band_sig(x, lo, hi)
    ir = np.exp(-np.arange(ns(tail)) / (SR * decay)) * 0.02
    y = np.convolve(y, ir, 'full')
    return y / (np.abs(y).max() + 1e-9)


class Mixer:
    """Stereo timeline. add(t, sig, gain, pan) with pan in [-1, 1]."""

    def __init__(self, dur):
        self.n = int(dur * SR)
        self.A = np.zeros((self.n, 2), np.float32)

    def add(self, t0, sig, g=1.0, pan=0.0):
        i = int(t0 * SR)
        if i >= self.n or i < 0:
            return
        n = min(len(sig), self.n - i)
        s = np.asarray(sig[:n], np.float32) * g
        self.A[i:i + n, 0] += s * np.sqrt((1 - pan) / 2) * 1.414
        self.A[i:i + n, 1] += s * np.sqrt((1 + pan) / 2) * 1.414

    def bed(self, sig, gate=None):
        s = sig[:self.n] if gate is None else sig[:self.n] * gate[:self.n]
        self.A += s[:, None]

    def mono(self):
        return self.A.mean(1)

    def write(self, path, peak=0.95):
        A = self.A * (peak / (np.abs(self.A).max() + 1e-9))
        k = ns(0.05)
        A[-k:] *= np.linspace(1, 0, k)[:, None]
        with wave.open(path, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((A * 32767).astype(np.int16).tobytes())
        return path


# ------------------------------------------------------------------ render
def render(frame_fn, n_frames, wav, out, loudness_boost_db=0.0, log_every=240):
    """Pipe frames from frame_fn(fi) into ffmpeg and mux with the wav."""
    preview = os.environ.get('PREVIEW')  # e.g. PREVIEW="3.5,10,20" → stills only, no video
    if preview:
        base = os.path.splitext(out)[0]
        for ts in preview.split(','):
            to_pil(frame_fn(int(float(ts) * FPS))).save(f'{base}_{float(ts):05.1f}.png')
        print('preview stills written next to', out)
        return out
    af = []
    if loudness_boost_db:
        af = ['-af', f'volume={loudness_boost_db}dB,alimiter=limit=0.89']
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '26', '-maxrate', '4M', '-bufsize', '8M',
           '-tune', 'grain', '-pix_fmt', 'yuv420p',
           *af, '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(n_frames):
        p.stdin.write((np.clip(frame_fn(fi), 0, 1) * 255).astype(np.uint8).tobytes())
        if fi % log_every == 0:
            print(f'frame {fi}/{n_frames}', flush=True)
    p.stdin.close()
    p.wait()
    print('done', out)
    return out


def outdir(argv):
    d = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'out')
    os.makedirs(d, exist_ok=True)
    return d
