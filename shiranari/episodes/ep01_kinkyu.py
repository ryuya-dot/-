#!/usr/bin/env python3
"""白鳴アーカイブ #01「緊急放送」 (34s, vertical).

usage: python3 episodes/ep01_kinkyu.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, XXf, YYf, Image, ImageDraw,  # noqa: E402,F401
                        ImageFilter, Mixer, T, band, boom, dec, env, glitch_sig, ns, osd, smooth,
                        solid, sweep, text_c, to_np, vhs)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(1998)

# The original cut (32s) is played after a 2.0s PLAY screen + 2.5s tape label.
# `orig` times below are in the original cut's timeline; PRE shifts them.
PRE = 2.0
ORIG_DUR = 32.0
DUR = ORIG_DUR + PRE
N = int(round(DUR * FPS))

LINES = [(6.6, "これは訓練ではありません", (235, 235, 235)),
         (8.0, "今夜 午前2時をすぎたら", (235, 235, 235)),
         (9.4, "あなたの名前を呼ぶ声が", (235, 235, 235)),
         (10.5, "聞こえても", (235, 235, 235)),
         (11.3, "決して返事をしないでください", (235, 235, 235)),
         (13.4, "それは家族ではありません", (225, 25, 25))]
CPS = 12.0
HALL0 = 15.5
OFFS = [(2.0, 2.3, 11.0), (3.7, 3.95, 7.5), (5.0, 5.2, 4.6), (6.05, 6.2, 2.6)]
Z0 = 15.6


def light_level(lt):
    for a, b, _ in OFFS:
        if a <= lt < b:
            return 0.0
    if lt >= 6.9:
        return 0.0
    if lt >= 6.2:  # unstable, but no hard strobe
        return float(np.clip(0.62 + 0.38 * np.sin(lt * 23) * np.sin(lt * 7.1), 0.2, 1))
    return 0.72 if np.sin(lt * 41) > 0.97 else 1.0


def fig_state(lt):
    """(Z of figure or None, Z of eyes-only or None)"""
    z = Z0
    for a, b, zn in OFFS:
        if lt < a:
            return z, None
        if lt < b:
            return None, zn
        z = zn
    if lt >= 6.9:
        return None, None
    return z, None


# ------------------------------------------------------------------ hallway (ray-cast corridor)
CX, CY, FL = W / 2, H * 0.46, 560.0
ZB = 16.0


def build_hallway():
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xs - CX) / FL
    dy = (CY - ys) / FL
    BIG, CEIL = 1e9, 1.25
    with np.errstate(divide='ignore'):
        zf = np.where(dy < -1e-5, -1.0 / dy, BIG)
        zc = np.where(dy > 1e-5, CEIL / dy, BIG)
        zw = np.where(np.abs(dx) > 1e-5, 1.0 / np.abs(dx), BIG)
    Z = np.minimum.reduce([zf, zc, zw, np.full_like(zf, ZB)])
    X, Y = dx * Z, dy * Z
    floor = zf == Z
    ceil = (zc == Z) & ~floor
    wall = (zw == Z) & ~floor & ~ceil
    back = ~(floor | ceil | wall)
    alb = np.zeros((H, W, 3), np.float32)
    emis = np.zeros_like(alb)
    emis_off = np.zeros_like(alb)

    def c(*v):
        return np.array(v, np.float32)

    chk = ((np.floor(X * 2) + np.floor(Z * 2)) % 2)[..., None]
    fcol = np.where(chk > 0, c(.30, .32, .27), c(.19, .21, .18))
    alb[floor] = fcol[floor]
    zm = Z % 3.2
    door = wall & (zm > 1.2) & (zm < 2.1) & (Y < 0.75)
    frame = door & ((zm < 1.28) | (zm > 2.02) | (Y > 0.68))
    alb[wall] = c(.55, .56, .48)
    alb[door] = c(.26, .19, .14)
    alb[frame] = c(.13, .11, .09)
    alb[wall & (Y < -0.88)] = c(.17, .17, .15)
    alb[ceil] = c(.33, .33, .31)
    lp = ceil & (Z > 3.6) & (Z < 4.6) & (np.abs(X) < 0.35)
    dead = ceil & (Z > 9.6) & (Z < 10.6) & (np.abs(X) < 0.35)
    alb[dead] = c(.45, .45, .42)
    emis[lp] = c(2.0, 2.2, 1.9)
    alb[back] = c(.12, .12, .11)
    alb[back & (np.abs(X) < 0.42) & (Y < 0.75)] = 0
    exitsign = back & (np.abs(X) < 0.22) & (Y > 0.88) & (Y < 1.02)
    emis[exitsign] = c(.1, .9, .3)
    emis_off[exitsign] = c(.1, .9, .3)
    g = Image.fromarray((rng.random((H // 8, W // 8)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    g = np.asarray(g.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    alb *= (0.75 + 0.35 * g)[..., None]
    P = np.stack([X, Y, Z], -1)
    li = 2.4 / (1 + 0.45 * ((P - c(0, 1.2, 4.1)) ** 2).sum(-1))
    de = ((P - c(0, 0.95, ZB - 0.2)) ** 2).sum(-1)
    glow = (0.35 / (1 + 4 * de))[..., None] * c(.1, .8, .3)
    fog = np.exp(-Z * 0.09)[..., None]
    on = alb * (li[..., None] * c(.92, 1.0, .88) + 0.02 + glow) * fog + emis
    off = alb * (0.004 + glow) * fog + emis_off
    return on, off


def figure_layers(Z, lean=0.05):
    s = FL / Z

    def P(x, y):
        return (CX + x * s, CY - y * s)

    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    body = [(-.10, -1.0), (-.16, -.1), (-.22, .45), (-.20, .62), (.20, .62), (.22, .45),
            (.16, -.1), (.10, -1.0), (.03, -1.0), (0, -.25), (-.03, -1.0)]
    d.polygon([P(*p) for p in body], fill=255)
    for sg in (-1, 1):
        arm = [(sg * .20, .60), (sg * .27, .55), (sg * .30, -.1), (sg * .29, -.58),
               (sg * .25, -.60), (sg * .22, -.1), (sg * .18, .45)]
        d.polygon([P(*p) for p in arm], fill=255)
    hx, hy = 0.03 + lean, 0.86
    d.polygon([P(-.04, .6), P(.04, .6), P(.06 + lean, .74), P(-.02 + lean, .74)], fill=255)
    x0, y0 = P(hx - .11, hy + .15)
    x1, y1 = P(hx + .11, hy - .15)
    d.ellipse([x0, y0, x1, y1], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(max(0.8, s * 0.006)))
    e = Image.new('L', (W, H), 0)
    de = ImageDraw.Draw(e)
    r = max(1.2, s * 0.011)
    for ex in (hx - .045, hx + .045):
        px, py = P(ex, hy + 0.01)
        de.ellipse([px - r, py - r * 0.7, px + r, py + r * 0.7], fill=255)
    e = e.filter(ImageFilter.GaussianBlur(max(1.0, r * 0.8)))
    return ((np.asarray(m).astype(np.float32) / 255)[..., None],
            (np.asarray(e).astype(np.float32) / 255)[..., None])


_figcache = {}


def fig_cached(Z):
    if Z not in _figcache:
        _figcache[Z] = figure_layers(Z)
    return _figcache[Z]


# ------------------------------------------------------------------ face (the 呼び役 mask)
def build_face():
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    d.ellipse([95, 170, 625, 1160], fill=180)
    im = im.filter(ImageFilter.GaussianBlur(28))
    d = ImageDraw.Draw(im)
    for _ in range(14):
        x, y = rng.uniform(150, 570), rng.uniform(250, 1050)
        pts = [(x, y)]
        for _ in range(12):
            x += rng.normal(0, 14)
            y += rng.normal(9, 10)
            pts.append((x, y))
        d.line(pts, fill=60, width=3)
    for ex in (245, 475):
        d.ellipse([ex - 88, 425, ex + 88, 650], fill=6)
    d.polygon([(305, 800), (415, 800), (455, 990), (420, 1150), (300, 1150), (265, 990)], fill=3)
    im = im.filter(ImageFilter.GaussianBlur(5))
    a = np.asarray(im).astype(np.float32) / 255
    nz = Image.fromarray((rng.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    a = a * (0.75 + 0.4 * np.asarray(nz).astype(np.float32) / 255)
    p = Image.new('L', (W, H), 0)
    dp = ImageDraw.Draw(p)
    for ex in (252, 468):
        dp.ellipse([ex - 9, 532, ex + 9, 548], fill=255)
    p = np.asarray(p.filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    return np.maximum(a, p * 1.3)


def warp(a, zoom, t, sx, sy, amp=18):
    u = (XXf - W / 2) / zoom + W / 2 + amp * np.sin(YYf / 41 + t * 35) + sx
    v = (YYf - H / 2) / zoom + H / 2 + amp * 0.6 * np.sin(XXf / 53 + t * 29) + sy
    u = np.clip(u, 0, W - 1).astype(np.int32)
    v = np.clip(v, 0, H - 1).astype(np.int32)
    return a[v, u]


def bars():
    a = np.zeros((H, W, 3), np.float32)
    cols = [(.75, .75, .75), (.75, .75, 0), (0, .75, .75), (0, .75, 0), (.75, 0, .75), (.75, 0, 0), (0, 0, .75)]
    bw = W / 7
    for i, c in enumerate(cols):
        a[:int(H * .67), int(i * bw):int((i + 1) * bw)] = c
    rev = [(0, 0, .75), (0, 0, 0), (.75, 0, .75), (0, 0, 0), (0, .75, .75), (0, 0, 0), (.75, .75, .75)]
    for i, c in enumerate(rev):
        a[int(H * .67):int(H * .75), int(i * bw):int((i + 1) * bw)] = c
    a[int(H * .75):, :int(W * .18)] = (0, .13, .3)
    a[int(H * .75):, int(W * .18):int(W * .36)] = 1
    a[int(H * .75):, int(W * .36):int(W * .54)] = (.2, 0, .4)
    a[int(H * .75):, int(W * .54):] = .03
    return a


print('building assets...', flush=True)
HALL_ON, HALL_OFF = build_hallway()
FACE = build_face()
BARS = bars()


def broadcast(t):
    im = Image.new('RGB', (W, H), (8, 8, 10))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 200, W, 310], fill=(165, 0, 0))
    text_c(d, 216, "緊急放送", F(GOTH, 72), (255, 255, 255))
    text_c(d, 335, "EMERGENCY BROADCAST SYSTEM", F(PIX, 32), (190, 190, 190))
    last = None
    for i, (st, s, col) in enumerate(LINES):
        if t < st:
            break
        k = min(len(s), int((t - st) * CPS) + 1)
        y = 470 + i * 95
        dx = int(rng.integers(-14, 15)) if (col[1] < 100 and t - st < 0.6) else 0
        d.text((52 + dx, y), s[:k], font=F(GOTH, 44), fill=col)
        last = (y, d.textlength(s[:k], font=F(GOTH, 44)))
    if last and int(t * 2.5) % 2 == 0:
        d.rectangle([56 + last[1], last[0] + 4, 56 + last[1] + 24, last[0] + 48], fill=(230, 230, 230))
    if t >= 14.6:  # the broadcast starts asking you to answer
        p = (t - 14.6) / 0.9
        rows = list(range(0, H, 72))
        for j, y in enumerate(rows):
            if (j * 7919 % len(rows)) / len(rows) > p:
                continue
            d.text((-int((j * 131) % 160), y), "へんじをして " * 4, font=F(GOTH, 58),
                   fill=(200 + (j * 37) % 55, 0, 0))
    return to_np(im)


def mitsuketa(t):
    lt = t - 27.6
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    sx, sy = int(rng.integers(-6, 7)), int(rng.integers(-6, 7))
    text_c(d, 470 + sy, "みつけた", F(GOTH, int(156 + lt * 8)), (205, 0, 0), stroke=3, sfill=(70, 0, 0), dx=sx)
    if t >= 28.6:
        a = int(255 * smooth((t - 28.6) / 0.5))
        text_c(d, 790, "いま 声 だしたよね", F(GOTH, 46), (a, a, a))
    return to_np(im)


def timestamp(t):
    ss = 14 + int(t)
    return [(40, H - 90, f"AM 2:14:{ss % 60:02d}", 40, (235, 235, 235)),
            (40, H - 140, "AUG.13 1998", 40, (235, 235, 235))]


def orig_frame(t, fi):
    """Frame of the original 32s cut at original time t (t >= 2.5)."""
    if t < 6.0:  # colour bars + 1kHz
        g = 0.02 if t < 5.2 else smooth((t - 5.2) / 0.8)
        img = BARS * (1 - 0.55 * g)
        if 5.5 <= t < 5.584:  # subliminal 2 frames
            img = img * 0.4 + (FACE[..., None] * np.array([1, .85, .8], np.float32)) * 0.6
            g = 0.7
        img = vhs(img, fi, g)
        return osd(img, [C.PLAY]) if t < 4.0 else img
    if t < 15.5:  # emergency broadcast
        img = broadcast(t)
        g = 0.04
        for st, _, col in LINES:
            if 0 <= t - st < 0.15:
                g = 0.25
            if col[1] < 100 and 0 <= t - st < 0.45:
                g = 0.6
        if t < 6.1:
            g = 0.5
        if t >= 14.6:
            g = 0.35 + 0.5 * smooth((t - 14.6) / 0.9)
        return vhs(img, fi, g)
    if t < 23.0:  # hallway footage
        lt = t - HALL0
        img = HALL_OFF + (HALL_ON - HALL_OFF) * light_level(lt)
        fz, ez = fig_state(lt)
        if fz is not None:
            m, e = fig_cached(fz)
            img = img * (1 - 0.97 * m)
            if fz < 9:
                img = img + e * np.array([.9, .95, .85], np.float32) * (0.5 if fz > 6 else 1.0)
        if ez is not None and ez < 12:
            _, e = fig_cached(ez)
            img = img + e * np.array([.9, .95, .85], np.float32) * 0.8
        sx = int(4 * np.sin(t * 1.7) + 2 * np.sin(t * 4.3))
        sy = int(3 * np.sin(t * 1.3 + 1))
        img = np.roll(img, (sy, sx), (0, 1))
        items = timestamp(t)
        if int(t * 2) % 2 == 0:
            items.append((40, 60, "● REC", 48, (240, 30, 30)))
        items.append((W - 230, 66, "視聴者提供", 40, (235, 235, 235)))
        img = osd(img, items)
        g = 0.05
        for a, b, _ in OFFS:
            if 0 <= lt - b < 0.12:
                g = 0.35
        if lt >= 6.2:
            g = 0.15
        return vhs(img, fi, g)
    if t < 25.2:  # whisper text
        im = Image.new('RGB', (W, H), (0, 0, 0))
        d = ImageDraw.Draw(im)
        a1 = int(220 * smooth((t - 23.3) / 0.5))
        a2 = int(220 * smooth((t - 24.0) / 0.5))
        text_c(d, 560, "その声は いま", F(GOTH, 44), (a1, a1, a1))
        text_c(d, 640, "あなたの うしろに います", F(GOTH, 44), (a2, a2, a2))
        return vhs(to_np(im), fi, 0.0 if t < 25.05 else 0.8, noise=0.03, band=False)
    if t < 26.6:  # jump scare
        lt = t - 25.2
        zoom = 1.05 + 0.5 * smooth(lt / 0.2) + 0.15 * lt
        a = warp(FACE, zoom, lt, rng.normal(0, 30), rng.normal(0, 30), amp=10 + 25 * lt)
        red = 0.5 + 0.5 * np.sin(lt * 9)
        tint = np.array([1.0, .85 - .65 * red, .8 - .65 * red], np.float32)
        img = np.clip(a[..., None] * tint * 1.15, 0, 1)
        img = vhs(img, fi, 0.45 + 0.35 * abs(np.sin(lt * 13)), noise=0.08)
        if lt > 1.3:
            img *= 1 - (lt - 1.3) / 0.1
        return img
    if t < 27.6:  # dead black
        return np.zeros((H, W, 3), np.float32)
    if t < 29.8:
        g = 0.12 + (0.5 if (t - 27.6) < 0.12 or 0 <= t - 28.6 < 0.1 else 0)
        return vhs(mitsuketa(t), fi, g)
    if t < 30.6:  # tape stop / roll
        lt = t - 29.8
        img = np.roll(mitsuketa(29.79), int((lt / 0.8) ** 2 * 1400), 0) * (1 - lt / 0.8) ** 0.5
        return vhs(img, fi, 0.5 + 0.4 * lt, noise=0.08 + 0.1 * lt)
    img = vhs(solid(BLUE), fi, 0.0, noise=0.03)
    return osd(img, [C.STOP if t < 31.3 else C.PLAY])


def frame(fi):
    t = fi / FPS
    if t < PRE:
        return C.tape_start(t, fi, PRE)
    if t < PRE + 2.5:
        return C.label_frame(t - PRE, fi, provider="K様", title_no=1, title="緊急放送",
                             label_main="深夜放送", label_date="'98.8.13", label_note="SNCTV 録画")
    return orig_frame(t - PRE, fi)


# ------------------------------------------------------------------ audio (original timeline, then shifted)
print('synthesizing audio...', flush=True)
M = Mixer(ORIG_DUR)
NS = M.n
add = M.add
G = np.ones(NS, np.float32)
G[:ns(0.1)] = 0
G[ns(23.0):ns(25.2)] = 0.3
G[ns(26.6):ns(27.6)] = 0
G[ns(30.6):] = 0.5
M.bed(band(NS, 1500, 11000) * 0.02, G)
add(31.3, C.clunk_sig())

n = ns(2.7)
add(2.5, np.sin(PI2 * 1000 * T(n)) * env(n, 0.01, 0.0) * 0.14)
n = ns(0.8)
s = np.tanh(3 * np.sin(PI2 * sweep(n, 1000, 150))) * 0.2
gate = np.repeat((rng.random(n // ns(0.04) + 1) > 0.3).astype(np.float32), ns(0.04))[:n]
add(5.2, s * gate)
n = ns(0.12)
add(5.5, np.tanh(4 * band(n, 400, 6000)) * env(n, 0.003, 0.03) * 0.45)

n = ns(2.0)
t_ = T(n)
add(6.0, (np.sin(PI2 * 853 * t_) + np.sin(PI2 * 960 * t_)) * env(n, 0.01, 0.01) * 0.11)
add(6.0, glitch_sig(0.1, 0.25))

n = ns(0.012)
click = band(n, 2000, 6000) * dec(n, 0.003)
for st, s, col in LINES:
    add(st, glitch_sig(0.05, 0.1))
    for k, ch in enumerate(s):
        if ch != ' ':
            add(st + k / CPS, click, rng.uniform(0.08, 0.14))
add(13.4, glitch_sig(0.4, 0.3))

n = ns(15.0)
t_ = T(n)
dr = (np.sin(PI2 * 38 * t_) + 0.8 * np.sin(PI2 * 40.3 * t_) + 0.4 * np.sin(PI2 * 76.5 * t_)
      + 0.35 * band(n, 90, 400))
dr *= (0.05 + 0.2 * (t_ / 15.0)) * (0.75 + 0.25 * np.sin(PI2 * 0.2 * t_))
add(8.0, dr * env(n, 1.0, 0.02))

n = ns(0.9)
x = np.repeat(band(n, 200, 9000)[::5], 5)[:n]
add(14.6, np.round(x * 2) / 2 * env(n, 0.05, 0.01) * 0.28)
syl = np.zeros(n, np.float32)
L = n // 6
for k in range(6):
    syl[k * L:(k + 1) * L] = np.sin(np.linspace(0, np.pi, L)) ** 2
add(14.6, band(n, 600, 5000) * syl * 0.22, pan=-0.6)
add(14.6, band(n, 600, 5000) * syl * 0.22, pan=0.6)

ms = np.arange(int(7.5 * 1000)) / 1000.0
lv = np.array([light_level(x) for x in ms], np.float32)
lvs = np.convolve(np.repeat(lv, SR // 1000 + 1)[:ns(7.5)], np.ones(200) / 200, 'same')
n = ns(7.5)
t_ = T(n)
buzz = sum(np.sin(PI2 * 120 * h * t_) / h for h in (1, 2, 3, 4, 5)) * 0.03
add(HALL0, buzz * lvs + band(n, 3000, 8000) * 0.006 * lvs)
for i, (a, b, _) in enumerate(OFFS):
    nn = ns(0.02)
    add(HALL0 + a, band(nn, 1000, 5000) * dec(nn, 0.004) * 0.2)
    amp = [0.35, 0.45, 0.55, 0.75][i]
    add(HALL0 + b, boom(1.2, 55, 30, 0.45, amp))
    nn = ns(0.25)
    add(HALL0 + b, band(nn, 60, 1500) * dec(nn, 0.06) * amp * 0.5)
add(HALL0 + 6.9, boom(1.0, 45, 25, 0.3, 0.5))

tb, iv = 15.6, 0.95
while tb < 22.95:
    add(tb, boom(0.25, 58, 45, 0.06, 0.4))
    add(tb + 0.17, boom(0.25, 50, 40, 0.05, 0.28))
    tb += iv
    iv = max(0.36, iv * 0.92)

n = ns(0.9)
add(24.3, band(n, 400, 3500) * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.08, pan=0.9)
n = ns(0.8)
add(24.4, np.sin(PI2 * 7000 * T(n)) * np.linspace(0, 0.012, n))
add(25.05, glitch_sig(0.15, 0.25))

n = ns(1.4)
t_ = T(n)
s = np.zeros(n, np.float32)
for i, f in enumerate([310, 447, 620, 893, 1210, 1777]):
    walk = np.cumsum(rng.normal(0, 1, n)) / SR * 40
    ph = np.cumsum(f * (1 + 0.08 * np.sin(PI2 * (6 + i) * t_) + 0.03 * walk)) / SR
    s += 2 * (ph % 1) - 1
s = s / 6 + band(n, 300, 8000) * 0.5
add(25.2, np.tanh(2.5 * s) * env(n, 0.004, 0.12) * 0.75, pan=-0.15)
add(25.2, boom(1.4, 70, 30, 0.5, 0.9))

add(27.6, boom(2.0, 40, 28, 1.0, 0.8))
n = ns(2.2)
t_ = T(n)
gr = np.tanh(3 * (np.sin(PI2 * 55 * t_) + np.sin(PI2 * 58.3 * t_) + 0.3 * band(n, 60, 600)))
add(27.6, gr * dec(n, 1.2) * 0.22)
nn = ns(0.3)
add(27.6, band(nn, 100, 6000) * dec(nn, 0.08) * 0.4)
add(28.6, glitch_sig(0.08, 0.2))

add(29.8, C.tape_stop_sig(0.8))
nn = ns(0.02)
add(30.6, band(nn, 1000, 5000) * dec(nn, 0.004) * 0.3)
n = ns(1.4)
t_ = T(n)
add(30.6, np.sin(PI2 * 60 * t_) * 0.015 + np.sin(PI2 * 120 * t_) * 0.008)

# final timeline: PLAY (2.0s) + label (2.5s), then the original from 2.5s onward
FM = Mixer(DUR)
pre = ns(PRE + 2.5)
FM.bed(np.concatenate([band(pre, 1500, 11000) * 0.02, np.zeros(FM.n - pre, np.float32)]))
FM.add(0.05, C.clunk_sig())
k = min(FM.n - pre, M.n - ns(2.5))
FM.A[pre:pre + k] += M.A[ns(2.5):ns(2.5) + k]
wav = FM.write(os.path.join(OUT, 'ep01_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'ep01_kinkyu.mp4'))
