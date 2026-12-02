#!/usr/bin/env python3
"""白鳴アーカイブ #07「迎え火」 (≈80s, vertical).

A folklorist's silent 8mm record of 呼戸村's 迎え火, 1986, transferred to VHS.
The villagers call the dead home by name; the caller wears a mask with the
face of "the ones in the water"; one rule — never answer a call from the water.
A child answers.

usage: python3 episodes/ep07_mukaebi.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw,  # noqa: E402,F401
                        ImageFilter, Mixer, T, band, boom, dec, env, ns, osd, smooth, solid, text_c,
                        to_np, vhs)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(707)

FW, FH = 720, 540          # the film frame
FY = (H - FH) // 2
FILM_FPS = 18

# ------------------------------------------------------------------ edit list
SHOTS = [
    ('village', 8.0),
    ('title', 5.0, "昭和61年8月13日\n呼戸村 迎え火の行事を記録する"),
    ('shore', 10.0),
    ('title', 5.0, "日没後 村人は水辺に並び\n亡くなった家族の名を\n順に呼ぶ"),
    ('mask', 8.0),
    ('title', 5.5, "呼び役は面をつける\n面の顔は「水の者」を\n模したものという"),
    ('title', 6.0, "呼ぶ間 決まりがひとつある\n水の方から名を呼ばれても\n決して答えてはならない"),
    ('water', 10.0),
    ('children', 8.0),
    ('title', 5.0, "篠宮家の長男（8）\n応答"),
    ('after', 7.0),
    ('burn', 3.0),
]
START = 4.5
TIMES = []
t = START
for s in SHOTS:
    TIMES.append((t, t + s[1], s))
    t += s[1]
STOP_T = t + 0.3
DUR = STOP_T + 1.8
N = int(DUR * FPS)
SUBLIM = [x for x in TIMES if x[2][0] == 'water'][0][0] + 6.0


# ------------------------------------------------------------------ shots (all drawn at FW x FH)
def mountains(d, base, layers=3, seed=0):
    r = np.random.default_rng(seed)
    for k in range(layers):
        pts = [(0, FH)]
        y = base - 60 + k * 45
        for x in range(0, FW + 40, 40):
            y += r.normal(0, 14)
            pts.append((x, y))
        pts.append((FW, FH))
        c = 60 + k * 25
        d.polygon(pts, fill=(c, c, c))


def person(d, x, feet, h, c=(12, 12, 12), child=False):
    w = h * (0.32 if child else 0.28)
    d.polygon([(x - w / 2, feet), (x - w * .42, feet - h * .7), (x - w * .3, feet - h * .8), (x + w * .3, feet - h * .8),
               (x + w * .42, feet - h * .7), (x + w / 2, feet)], fill=c)
    hr = h * (0.13 if child else 0.11)
    d.ellipse([x - hr, feet - h * .8 - hr * 2, x + hr, feet - h * .8], fill=c)


def fire(d, x, y, s, tf, seed):
    r = np.random.default_rng(seed + int(tf * FILM_FPS))
    for k in range(5):
        fx = x + r.normal(0, 3 * s)
        hgt = s * r.uniform(14, 26)
        d.ellipse([fx - 6 * s, y - hgt, fx + 6 * s, y], fill=(255, int(r.uniform(200, 250)), 190))
    d.ellipse([x - 22 * s, y - 30 * s, x + 22 * s, y + 6 * s], outline=None)


def glow(a, x, y, r, k):
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    return a + np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)))[..., None] * k


def shot_village(lt):
    im = Image.new('RGB', (FW, FH), (150, 150, 150))
    a = np.linspace(.75, .45, FH)[:, None, None] * np.ones((1, FW, 3))
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    mountains(d, 230, 3, seed=1)
    d.rectangle([0, 420, FW, FH], fill=(70, 70, 70))                    # the lake that is not yet a dam
    r = np.random.default_rng(4)
    for k in range(14):
        x, y = r.uniform(40, 680), r.uniform(330, 410)
        s = r.uniform(.6, 1.2)
        d.rectangle([x, y, x + 34 * s, y + 18 * s], fill=(40, 40, 40))
        d.polygon([(x - 6 * s, y), (x + 17 * s, y - 16 * s), (x + 40 * s, y)], fill=(25, 25, 25))
        if k % 4 == 0:  # smoke
            for j in range(6):
                sy = y - 20 * s - j * 14 - (lt * 8) % 14
                d.ellipse([x + 10 + j * 3 - 6, sy - 6, x + 10 + j * 3 + 6, sy + 6], fill=(140, 140, 140))
    return to_np(im)


SHORE_X = [110, 200, 290, 380, 470, 560, 640]


def shore_base(lt, people=True, fires_out=0, missing=None, children=False):
    a = np.zeros((FH, FW, 3), np.float32) + 0.03
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 300, FW, FH], fill=(10, 10, 10))                    # water
    d.polygon([(0, 380), (FW, 360), (FW, FH), (0, FH)], fill=(28, 26, 24))  # shore (foreground)
    out = to_np(im)
    for i, x in enumerate(SHORE_X):
        if i < fires_out:
            continue
        flick = 0.8 + 0.2 * np.sin(lt * 23 + i * 2)
        out = glow(out, x, 350, 30, 0.55 * flick)
        out = glow(out, x, 330 + 60, 6, 0.0)
        # reflection streak
        out[300:350, max(0, x - 5):x + 5] += 0.25 * flick
    im = C.to_pil(out)
    d = ImageDraw.Draw(im)
    for i, x in enumerate(SHORE_X):
        if i >= fires_out:
            fire(d, x, 362, 1.0, lt, i)
    if people:
        for i, x in enumerate(SHORE_X):
            if missing is not None and i == missing:
                continue
            if children:
                person(d, x + 20, 470, 120, child=True)
            else:
                person(d, x + 25, 500, 190)
    return to_np(im)


def shot_mask(lt):
    a = np.zeros((FH, FW, 3), np.float32) + 0.02
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    sway = 6 * np.sin(lt * 0.9)
    d.polygon([(220 + sway, FH), (250 + sway, 330), (470 + sway, 330), (500 + sway, FH)], fill=(18, 18, 18))
    yobi.paste_face(im, 360 + sway, 220, 230, 320, 0.03 * np.sin(lt * 0.7), seed=71)
    # hair/headcloth around the mask
    d = ImageDraw.Draw(im)
    d.chord([240 + sway, 30, 480 + sway, 170], 180, 360, fill=(8, 8, 8))     # headcloth over the top
    for sg in (-1, 1):
        for k in range(8):
            x0 = 360 + sway + sg * (118 + k * 5)
            d.line([(x0, 90), (x0 + sg * k * 2, 330 + k * 12)], fill=(8, 8, 8), width=6)
    out = to_np(im)
    flick = 0.85 + 0.15 * np.sin(lt * 19)
    return glow(out * flick, 360, FH + 80, 260, 0.3 * flick)  # lit from the fire below


def shot_water(lt):
    a = np.zeros((FH, FW, 3), np.float32) + 0.02
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    for x in SHORE_X:  # reflections of the fires, rippling
        a += (np.exp(-((xx - x - 4 * np.sin(yy / 9 + lt * 3)) ** 2) / 30) * (yy > 40))[..., None] * 0.18
    im = C.to_pil(a)
    for k, (x, y, s) in enumerate([(190, 290, 190), (480, 250, 160), (340, 400, 230)]):
        f = Image.new('RGB', (FW, FH), (0, 0, 0))
        yobi.paste_face(f, x, y, s * .7, s, 0.1 * (k - 1), seed=80 + k)
        k_a = 0.95 * smooth((lt - 1.5 - k * 1.8) / 3.0)
        fa = to_np(f)
        warp = np.roll(fa, int(3 * np.sin(lt * 2 + k)), 1)
        im = C.to_pil(to_np(im) + warp * k_a)
    return to_np(im)


def title(text):
    im = Image.new('RGB', (FW, FH), (225, 220, 205))
    d = ImageDraw.Draw(im)
    d.rectangle([30, 30, FW - 30, FH - 30], outline=(70, 60, 50), width=3)
    lines = text.split('\n')
    for k, line in enumerate(lines):
        bb = d.textbbox((0, 0), line, font=F(GOTH, 40))
        d.text(((FW - (bb[2] - bb[0])) / 2, FH / 2 - 30 * len(lines) + k * 60), line, font=F(GOTH, 40),
               fill=(40, 34, 28))
    return to_np(im)


def shot(kind, lt, s):
    if kind == 'village':
        return shot_village(lt)
    if kind == 'title':
        return title(s[2])
    if kind == 'shore':
        return shore_base(lt)
    if kind == 'mask':
        return shot_mask(lt)
    if kind == 'water':
        return shot_water(lt)
    if kind == 'children':
        # one child — the 2nd from the left — steps toward the water
        a = shore_base(lt, children=True, missing=1)
        im = C.to_pil(a)
        d = ImageDraw.Draw(im)
        step = smooth((lt - 4.0) / 3.0)
        person(d, SHORE_X[1] + 20, 470 - 60 * step, 120 - 40 * step, child=True)
        return to_np(im)
    if kind == 'after':
        return shore_base(lt, children=True, missing=1, fires_out=int(lt / 0.8))
    if kind == 'burn':
        a = shore_base(lt + 5, children=True, missing=1, fires_out=7)
        yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
        r = (lt / 1.4) ** 1.5 * 520
        dist = np.sqrt((xx - 420) ** 2 + (yy - 250) ** 2) + 30 * np.sin(np.arctan2(yy - 250, xx - 420) * 7)
        hot = np.clip((r - dist) / 40, 0, 1)[..., None]
        rim = np.clip(1 - np.abs(r - dist) / 25, 0, 1)[..., None]
        return np.clip(a * (1 - hot) + hot * 1.0 + rim * np.array([1, .5, .1], np.float32), 0, 1)
    return np.zeros((FH, FW, 3), np.float32)


SCRATCH2026 = np.zeros((FH, FW, 3), np.float32)
_im = C.to_pil(SCRATCH2026)
_d = ImageDraw.Draw(_im)
_d.text((170, 170), "2026", font=F(GOTH, 170), fill=(230, 230, 230))
SCRATCH2026 = to_np(_im.filter(ImageFilter.GaussianBlur(1.5)))

# ------------------------------------------------------------------ film look
_yy, _xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
FVIG = np.clip(1 - 0.42 * (((_xx - FW / 2) / (FW / 2)) ** 2 + ((_yy - FH / 2) / (FH / 2)) ** 2) ** 1.5, 0, 1)[..., None]
CORNER = ((np.minimum(_xx, FW - 1 - _xx) < 18) & (np.minimum(_yy, FH - 1 - _yy) < 18) &
          (((np.minimum(_xx, FW - 1 - _xx) - 18) ** 2 + (np.minimum(_yy, FH - 1 - _yy) - 18) ** 2) > 18 ** 2))
SEPIA = np.array([1.08, .92, .70], np.float32)
_scratches = []


def film(a, ff):
    """8mm look for film frame index ff: sepia, grain, flicker, weave, scratches, dust."""
    r = np.random.default_rng(10_000 + ff)
    lum = a @ np.array([.3, .59, .11], np.float32)
    lum = lum * (0.9 + 0.12 * r.random()) + r.normal(0, .07, (FH // 2, FW // 2)).repeat(2, 0).repeat(2, 1)
    out = np.clip(lum, 0, 1)[..., None] * SEPIA
    dx, dy = int(r.integers(-3, 4)), int(r.integers(-2, 3))
    out = np.roll(out, (dy, dx), (0, 1))
    if r.random() < .25:
        _scratches.append([int(r.integers(30, FW - 30)), int(r.integers(4, 14))])
    for s in list(_scratches):
        out[:, s[0]:s[0] + 2] = out[:, s[0]:s[0] + 2] * .4 + .55
        s[0] += int(r.integers(-2, 3))
        s[1] -= 1
        if s[1] <= 0:
            _scratches.remove(s)
    for _ in range(int(r.integers(0, 6))):  # dust
        x, y, rad = r.integers(0, FW), r.integers(0, FH), r.integers(1, 5)
        out[max(0, y - rad):y + rad, max(0, x - rad):x + rad] = 0.95 if r.random() < .4 else 0.05
    out = out * FVIG
    out[CORNER] = 0
    return out


_film_cache = {}


def film_frame(t):
    ff = int(t * FILM_FPS)  # 18 fps judder
    if ff in _film_cache:
        return _film_cache[ff]
    tf = ff / FILM_FPS
    if SUBLIM <= tf < SUBLIM + 2 / FILM_FPS:
        a = SCRATCH2026
    else:
        a = np.zeros((FH, FW, 3), np.float32)
        for (t0, t1, s) in TIMES:
            if t0 <= tf < t1:
                a = shot(s[0], tf - t0, s)
                if s[0] == 'title':
                    a = a * smooth((tf - t0) / 0.4) * (1 - smooth((tf - t1 + 0.4) / 0.4)) + 0.02
    out = film(a, ff)
    _film_cache.clear()
    _film_cache[ff] = out
    return out


def frame(fi):
    t = fi / FPS
    if t < 2.0:
        return C.tape_start(t, fi, 2.0)
    if t < 4.5:
        return C.label_frame(t - 2.0, fi, provider="T様", title_no=7, title="迎え火",
                             label_main="8mm 呼戸村", label_date="'86.8.13", label_note="民俗調査 記録")
    if t < STOP_T:
        full = np.zeros((H, W, 3), np.float32)
        fr = film_frame(t)
        # projector light spilling around the frame
        full[FY - 6:FY + FH + 6] = 0.03
        full[FY:FY + FH] = fr
        img = full * smooth((t - 4.5) / 0.5)
        if t > STOP_T - 0.5:  # film runs out: bare white light, flickering
            img = img * 0 + (0.75 + 0.25 * ((fi % 3) == 0)) * np.array([1, .97, .9], np.float32)
        return vhs(img, fi, 0.03, noise=0.03)
    return osd(vhs(solid(BLUE), fi, 0.0, noise=0.03), [C.STOP])


# ------------------------------------------------------------------ audio: only the projector
M = Mixer(DUR)
G = np.ones(M.n, np.float32)
G[:ns(0.1)] = 0
M.bed(band(M.n, 1500, 11000) * 0.012, G)
M.add(0.05, C.clunk_sig())
n = int((STOP_T - 4.5) * SR)
tt = T(n)
motor = (np.sin(PI2 * 95 * tt) * .5 + np.sin(PI2 * 190 * tt) * .25) * 0.02 + band(n, 300, 3000) * 0.006
clatter = np.zeros(n, np.float32)
c = band(ns(0.01), 1500, 6000) * dec(ns(0.01), 0.002)
for k in range(int(n / SR * FILM_FPS)):
    i = int(k * SR / FILM_FPS)
    clatter[i:i + len(c)] += c[:n - i] * (0.05 + 0.01 * ((k % 2) == 0))
M.add(4.5, (motor + clatter) * env(n, 0.4, 0.05))
# under the water shot, very low; nothing else is "on" the film
w0 = [x for x in TIMES if x[2][0] == 'water'][0]
n = int((w0[1] - w0[0]) * SR)
tt = T(n)
M.add(w0[0], (np.sin(PI2 * 41 * tt) + 0.7 * np.sin(PI2 * 43.1 * tt)) * np.linspace(0, .1, n) * env(n, .5, .3))
M.add(SUBLIM, C.glitch_sig(0.1, 0.15))
o = [x for x in TIMES if x[2][0] == 'title' and '応答' in x[2][2]][0]
M.add(o[0], boom(1.8, 50, 28, 0.7, 0.5))
b0 = [x for x in TIMES if x[2][0] == 'burn'][0][0]
n = ns(3.0)
M.add(b0, band(n, 500, 7000) * (rng.random(n) > 0.97) * 0.4 * env(n, 0.3, 0.3))   # crackle as it burns
flap = np.zeros(ns(2.2), np.float32)
for k in range(30):  # loose film end slapping the reel
    i = ns(k * 0.07)
    if i + len(c) < len(flap):
        flap[i:i + len(c)] += c * 3
M.add(STOP_T - 0.5, flap, 0.3)
M.add(STOP_T + 0.6, C.clunk_sig(), 0.6)
wav = M.write(os.path.join(OUT, 'ep07_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'ep07_mukaebi.mp4'), loudness_boost_db=6)
