#!/usr/bin/env python3
"""白鳴アーカイブ #02「点呼」 (≈55s, vertical).

A fixed camera in a night classroom. The PA calls the roll; every child who
answers is erased from the blackboard. The last name on the list is the viewer.

usage: python3 episodes/ep02_tenko.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, XXf, YYf, Image, ImageDraw,  # noqa: E402,F401
                        ImageFilter, Mixer, T, band, band_sig, dec, detune_layer, env, ns, osd, phone,
                        room, smooth, solid, text_c, to_np, tts, vhs, whisperize)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(214)

CHALK = np.array([.86, .88, .83], np.float32)
BOARD = (110, 380, 610, 700)
RY0, RY1, RX0, RX1 = 370, 712, 100, 620  # board crop: all chalk compositing happens here
R = (slice(RY0, RY1), slice(RX0, RX1))

# ------------------------------------------------------------------ classroom (static plate)
DESKS = []  # (x, y, scale) — seat position used for the eyes


def build_room():
    im = Image.new('RGB', (W, H), (14, 17, 24))
    d = ImageDraw.Draw(im)
    # ceiling / walls / floor in one-point perspective
    fx0, fy0, fx1, fy1 = 60, 250, 660, 760          # front wall
    d.polygon([(0, 0), (W, 0), (fx1, fy0), (fx0, fy0)], fill=(18, 20, 27))              # ceiling
    d.polygon([(0, 0), (fx0, fy0), (fx0, fy1), (0, H)], fill=(24, 27, 34))             # left wall
    d.polygon([(W, 0), (fx1, fy0), (fx1, fy1), (W, H)], fill=(22, 25, 33))             # right wall
    d.polygon([(0, H), (fx0, fy1), (fx1, fy1), (W, H)], fill=(20, 18, 17))             # floor
    d.rectangle([fx0, fy0, fx1, fy1], fill=(30, 33, 38))                               # front wall
    for k in range(1, 14):  # floor boards
        x = fx0 + (fx1 - fx0) * k / 14
        d.line([(x, fy1), (W * k / 14, H)], fill=(26, 23, 21), width=2)
    # windows on the right wall (moonlight)
    for k in range(3):
        a, b = 0.12 + k * 0.28, 0.32 + k * 0.28
        xa, xb = W - (W - fx1) * (1 - a), W - (W - fx1) * (1 - b)
        ya0, ya1 = fy0 * (1 - a) + 80 * a, fy1 + (H - fy1) * (1 - a) * 0.15 - 220 * (1 - a)
        yb0, yb1 = fy0 * (1 - b) + 80 * b, fy1 + (H - fy1) * (1 - b) * 0.15 - 220 * (1 - b)
        d.polygon([(xa, ya0 + 40), (xb, yb0 + 40), (xb, yb1 - 60), (xa, ya1 - 60)], fill=(52, 62, 84))
    # blackboard + tray
    x0, y0, x1, y1 = BOARD
    d.rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], fill=(58, 48, 38))
    d.rectangle([x0, y0, x1, y1], fill=(28, 52, 40))
    d.rectangle([x0 - 10, y1 + 10, x1 + 10, y1 + 22], fill=(70, 60, 48))
    # PA speaker
    d.rounded_rectangle([318, 282, 402, 350], 6, fill=(60, 58, 54))
    for k in range(5):
        d.line([(330, 292 + k * 12), (390, 292 + k * 12)], fill=(30, 30, 30), width=3)
    # clock 2:14
    cx, cy, r = 560, 315, 34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(190, 190, 180), outline=(60, 60, 60), width=3)
    for hand, length, w in (((2 + 14 / 60) / 12, 18, 4), (14 / 60, 28, 2)):
        ang = hand * PI2 - np.pi / 2
        d.line([(cx, cy), (cx + length * np.cos(ang), cy + length * np.sin(ang))], fill=(20, 20, 20), width=w)
    # door + green exit sign (left)
    d.polygon([(10, 330), (50, 300), (50, 700), (10, 760)], fill=(40, 34, 28))
    d.polygon([(8, 268), (52, 246), (52, 276), (8, 300)], fill=(40, 200, 90))
    # calendar-ish notice on the left of the board
    d.rectangle([70, 420, 100, 520], fill=(120, 118, 105))
    # desks: 3 rows x 3 cols, back rows small
    for row, (yy, s) in enumerate([(820, 0.55), (930, 0.75), (1080, 1.0)]):
        for col in range(3):
            cxp = W / 2 + (col - 1) * 230 * s * 1.15
            dw, dh = 150 * s, 18 * s
            d.rectangle([cxp - dw / 2, yy, cxp + dw / 2, yy + dh], fill=(48, 40, 32))
            d.rectangle([cxp - dw / 2 + 8 * s, yy + dh, cxp - dw / 2 + 16 * s, yy + 110 * s], fill=(34, 30, 26))
            d.rectangle([cxp + dw / 2 - 16 * s, yy + dh, cxp + dw / 2 - 8 * s, yy + 110 * s], fill=(34, 30, 26))
            # chair back (dark), seat above it where a child would be
            d.rectangle([cxp - 45 * s, yy - 70 * s, cxp + 45 * s, yy - 20 * s], fill=(30, 26, 22))
            DESKS.append((cxp, yy - 105 * s, s))
    img = to_np(im)
    # moonlight from the right + darkness toward the camera
    light = np.clip(0.55 + 0.6 * (XXf / W) - 0.25 * (YYf / H), 0.35, 1.1)[..., None]
    img = img * light * np.array([.85, .95, 1.15], np.float32)
    # green spill from the exit sign
    gl = np.exp(-(((XXf - 30) ** 2) + ((YYf - 275) ** 2)) / (2 * 90 ** 2))[..., None]
    return np.clip(img * 1.7 + gl * np.array([.02, .22, .08], np.float32), 0, 1)


def text_mask(x, y, s, size):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).text((x, y), s, font=F(GOTH, size), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(0.8))
    a = np.asarray(m).astype(np.float32) / 255
    grain = (rng.random((H, W)) > 0.25).astype(np.float32)  # chalk texture
    return (a * (0.55 + 0.45 * grain))[R][..., None]


def smear_of(mask):
    im = Image.fromarray((mask[..., 0] * 255).astype(np.uint8))  # already cropped
    im = im.filter(ImageFilter.BoxBlur(10)).filter(ImageFilter.GaussianBlur(4))
    return (np.asarray(im).astype(np.float32) / 255 * 0.35)[..., None]


def calendar_1987():
    im = Image.new('RGB', (W, H), (215, 210, 195))
    d = ImageDraw.Draw(im)
    text_c(d, 120, "1987", F(GOTH, 120), (40, 40, 40))
    text_c(d, 260, "8月", F(GOTH, 90), (40, 40, 40))
    days = "日月火水木金土"
    for k, ch in enumerate(days):
        d.text((70 + k * 88, 420), ch, font=F(GOTH, 40), fill=(150, 30, 30) if k == 0 else (40, 40, 40))
    start = 6  # 1987-08-01 was a Saturday
    for day in range(1, 32):
        k = start + day - 1
        x, y = 70 + (k % 7) * 88, 500 + (k // 7) * 110
        d.text((x, y), str(day), font=F(GOTH, 40), fill=(40, 40, 40))
        if day == 13:
            d.ellipse([x - 22, y - 18, x + 70, y + 62], outline=(190, 20, 20), width=6)
    return to_np(im)


print('building room...', flush=True)
ROOM = build_room()
CAL = calendar_1987()

NAMES = ["あおやま", "いしだ", "うえの", "えんどう", "おかだ", "かとう", "きむら", "くどう"]
POS = [(140, 450), (140, 505), (140, 560), (140, 615), (380, 450), (380, 505), (380, 560), (380, 615)]
NAME_M = [text_mask(x, y, f"{i + 1} {n}", 32) for i, ((x, y), n) in enumerate(zip(POS, NAMES))]
SMEAR = [smear_of(m) for m in NAME_M]
HEAD_M = text_mask(140, 393, "しゅっせき", 32) + text_mask(400, 400, "8月13日(木)", 24)
NINE_M = text_mask(140, 652, "9", 32)
LAST = "これをみているひと"
LAST_M = [text_mask(190 + k * 40, 652, ch, 32) for k, ch in enumerate(LAST)]

# ------------------------------------------------------------------ voices & schedule
print('tts...', flush=True)


def pa(text, ht=5, speed=1.0, dark=False):
    x = detune_layer(text, ht, speed, low=-9, mix=0.7) if dark else tts(text, ht, speed)
    y = phone(x, 1.6, 250, 4200)
    # small classroom echo off the PA
    out = np.zeros(len(y) + ns(0.5), np.float32)
    out[:len(y)] += y
    for dly, g in ((0.09, 0.35), (0.19, 0.2), (0.31, 0.1)):
        out[ns(dly):ns(dly) + len(y)] += y * g
    return out / np.abs(out).max()


def child(text="はい。", ht=11, speed=1.1):
    return room(tts(text, ht, speed), 250, 3800, 0.3, 0.05)


NUM = ["いちばん", "にばん", "さんばん", "よんばん", "ごばん", "ろくばん", "ななばん", "はちばん"]
FULL = ["あおやま、ゆうと、くん。", "いしだ、みく、さん。", "うえの、そうた、くん。", "えんどう、はると、くん。",
        "おかだ、りこ、さん。", "かとう。", "きむら。", "くどう。"]

ev = []   # (t, kind, payload)
caps = []  # (t0, t1, lines, colour)
t = 5.4
CHIME_T = t
t += 5.2
s = pa("しゅっせきを、とります。")
ev.append((t, 'pa', s))
caps.append((t, t + len(s) / SR, ["出席を とります。"], 'pa'))
t += len(s) / SR + 0.8
ERASE = {}
for i in range(8):
    sp = 1.1 + 0.12 * max(0, i - 3)
    s = pa(f"{NUM[i]}。{FULL[i]}", 5, sp)
    ev.append((t, 'pa', s))
    caps.append((t, t + len(s) / SR + 0.2, [f"{i + 1}番 {FULL[i].replace('、', ' ').rstrip('。')}"], 'pa'))
    t += len(s) / SR + (0.6 if i < 5 else 0.3)
    if i == 2:  # nobody answers... so the PA tries something else
        t += 1.6
        s = pa("うえの、そうた、くん。　おかあさんが、むかえに、きてますよ。", 3, 0.92)
        ev.append((t, 'pa', s))
        caps.append((t, t + len(s) / SR + 0.2, ["うえの そうた くん。", "お母さんが 迎えに 来てますよ。"], 'pa'))
        t += len(s) / SR + 0.5
        c = child("はいっ！", 12, 1.2)
    else:
        c = child("はい。", 11 - (i % 3), 1.1)
    ev.append((t, 'child', (c, i)))
    caps.append((t, t + 0.9, ["「はい」"], 'child'))
    ERASE[i] = t + 0.35
    t += len(c) / SR + (0.6 if i < 5 else 0.25)
t += 1.4
WRITE_T = t  # chalk writes the 9th name by itself
t += len(LAST) * 0.26 + 0.6
s = pa("きゅうばん。　これを、みている、ひと。", 2, 0.85, dark=True)
ev.append((t, 'pa', s))
caps.append((t, t + len(s) / SR + 0.3, ["9番 これを 見ている 人。"], 'pa'))
t += len(s) / SR
SILENCE_T = t
t += 3.2
s = pa("……へんじ、しないんだね。", 0, 0.8)
s = whisperize(s) * 0.6 + s * 0.4
ev.append((t, 'whisper', s))
caps.append((t, t + len(s) / SR + 0.2, ["……返事、しないんだね。"], 'pa'))
t += len(s) / SR + 0.5
s = pa("じゃあ、つぎは、なまえで、よぶね。", -2, 0.8, dark=True)
ev.append((t, 'pa', s))
caps.append((t, t + len(s) / SR + 0.4, ["じゃあ 次は", "名前で 呼ぶね。"], 'pa'))
t += len(s) / SR + 0.6
STOP_T = t
DUR = t + 1.8
N = int(DUR * FPS)
print('duration', round(DUR, 1), flush=True)

# ------------------------------------------------------------------ audio
M = Mixer(DUR)
G = np.ones(M.n, np.float32)
G[:ns(0.1)] = 0
M.bed(band(M.n, 1500, 11000) * 0.018, G)
M.add(0.05, C.clunk_sig())
# room tone + clock ticks once the classroom is on screen
n = int((STOP_T - 4.5) * SR)
M.add(4.5, band(n, 60, 400) * 0.012 * env(n, 0.5, 0.05))
tick = band(ns(0.02), 2000, 7000) * dec(ns(0.02), 0.002) * 0.12
k = 0
while 5.0 + k < STOP_T:
    M.add(5.0 + k, tick, 1.0 if k % 2 else 0.7, pan=0.5)
    k += 1


def bell(f, d=1.6):
    n = ns(d)
    tt = T(n)
    s = sum(a * np.sin(PI2 * f * m * tt) * np.exp(-tt / (0.9 / m ** 0.5))
            for m, a in ((1, 1.0), (2.0, 0.5), (2.76, 0.25), (5.4, 0.1)))
    return s * env(n, 0.004, 0.05)


notes = [659, 523, 587, 392, 392, 587, 659, 523]
chime = np.zeros(ns(6.0), np.float32)
for k, f in enumerate(notes):
    b = bell(f)
    i = ns(k * 0.62 + (0.25 if k >= 4 else 0))
    chime[i:i + len(b)] += b[:len(chime) - i]
M.add(CHIME_T, phone(chime, 1.2, 250, 5000), 0.35)

for (te, kind, p) in ev:
    if kind == 'pa':
        M.add(te, p, 0.55)
    elif kind == 'whisper':
        M.add(te, p, 0.5, pan=0.3)
    elif kind == 'child':
        c, i = p
        dx, dy, sc = DESKS[[4, 6, 8, 3, 1, 5, 0, 7][i]]
        M.add(te, c, 0.32 if i != 2 else 0.42, pan=float(np.clip((dx - W / 2) / (W / 2), -0.8, 0.8)))
        nn = ns(0.45)
        scrape = band(nn, 800, 5000) * (np.sin(np.linspace(0, 6 * np.pi, nn)) ** 2) * env(nn, 0.02, 0.1)
        M.add(ERASE[i], scrape * 0.06)
for k in range(len(LAST)):
    nn = ns(0.2)
    M.add(WRITE_T + k * 0.26, band(nn, 1500, 7000) * (rng.random(nn) > 0.6) * env(nn, 0.01, 0.05) * 0.12)
# low dread under the last part
n = int((STOP_T - WRITE_T) * SR)
tt = T(n)
dr = np.sin(PI2 * 41 * tt) + 0.7 * np.sin(PI2 * 43.1 * tt) + 0.3 * band(n, 60, 250)
M.add(WRITE_T, dr * np.linspace(0, 0.13, n) * env(n, 0.5, 0.02))
M.add(STOP_T, C.tape_stop_sig(0.6))
M.add(STOP_T + 0.6, C.clunk_sig(), 0.6)
wav = M.write(os.path.join(OUT, 'ep02_audio.wav'))

# ------------------------------------------------------------------ frames
EYE_DESK = [4, 6, 8, 3, 1, 5, 0, 7]


def eyes(img, x, y, s, a):
    for ex in (x - 9 * s, x + 9 * s):
        m = ((XXf - ex) ** 2 / (4.5 * s) ** 2 + (YYf - y) ** 2 / (2.6 * s) ** 2) < 1
        img[m] += a
    return img


def caption(img, t):
    im = C.to_pil(img)
    d = ImageDraw.Draw(im)
    for (a, b, lines, kind) in caps:
        if a <= t < b:
            col = (240, 240, 240) if kind == 'pa' else (170, 170, 170)
            for k, line in enumerate(lines):
                text_c(d, 1010 + k * 54 - 54 * (len(lines) - 1), line, F(GOTH, 40), col, stroke=3, sfill=(0, 0, 0))
    return to_np(im)


def classroom(t, fi):
    full = ROOM.copy()
    img = full[R]
    img = img * (1 - 0.6 * HEAD_M) + CHALK * 0.6 * HEAD_M
    for i in range(8):
        a = 1.0
        if i in ERASE and t >= ERASE[i]:
            p = smooth((t - ERASE[i]) / 0.5)
            a = 1 - p
            img = img * (1 - SMEAR[i] * p) + CHALK * SMEAR[i] * p
        img = img * (1 - a * NAME_M[i]) + CHALK * a * NAME_M[i]
    img = img * (1 - NINE_M) + CHALK * NINE_M
    for k, m in enumerate(LAST_M):
        a = smooth((t - WRITE_T - k * 0.26) / 0.2)
        if a > 0:
            img = img * (1 - a * m) + np.array([.9, .75, .75], np.float32) * a * m
    full[R] = img
    img = full
    # the children who answer: eyes at their seat for a moment
    for (te, kind, p) in ev:
        if kind == 'child' and te - 0.1 <= t < te + 0.9:
            x, y, s = DESKS[EYE_DESK[p[1]]]
            img = eyes(img, x, y, s, 0.5 * np.sin(np.pi * (t - te + 0.1) / 1.0))
    g = 0.03
    for i, te in ERASE.items():
        if 0 <= t - te < 0.12:
            g = 0.2
    if SILENCE_T <= t:
        g = 0.07
    if t > STOP_T - 0.6:
        g = 0.5
    # subliminal: 2 frames of the 1987 calendar in the long silence
    if SILENCE_T + 1.8 <= t < SILENCE_T + 1.8 + 2 / FPS:
        img = img * 0.3 + CAL * 0.7
        g = 0.6
    img = caption(img, t)
    img = osd(img, [(40, 60, "CAM 1", 40, (235, 235, 235)),
                    (40, H - 140, "AUG.13 1998", 40, (235, 235, 235)),
                    (40, H - 90, f"AM 2:{14 + int(max(0, t - 4.5)) // 60}:{int(max(0, t - 4.5)) % 60:02d}", 40, (235, 235, 235))])
    return vhs(img * smooth((t - 4.5) / 0.6), fi, g)


def frame(fi):
    t = fi / FPS
    if t < 2.0:
        return C.tape_start(t, fi, 2.0)
    if t < 4.5:
        return C.label_frame(t - 2.0, fi, provider="A様", title_no=2, title="点呼",
                             label_main="3年2組", label_date="'98.8.13", label_note="放送室")
    if t < STOP_T:
        return classroom(t, fi)
    lt = t - STOP_T
    if lt < 0.6:
        img = np.roll(classroom(STOP_T - 0.01, fi), int((lt / 0.6) ** 2 * 1300), 0) * (1 - lt / 0.6)
        return vhs(img, fi, 0.6, noise=0.1)
    return osd(vhs(solid(BLUE), fi, 0.0, noise=0.03), [C.STOP])


C.render(frame, N, wav, os.path.join(OUT, 'ep02_tenko.mp4'), loudness_boost_db=6)
