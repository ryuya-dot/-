#!/usr/bin/env python3
"""白鳴アーカイブ #05「天気予報」 (≈55s, vertical).

SNCTV's late-night weather. Town names on the map turn into 呼戸村 one by one,
the rain chart becomes a "response chart", and the forecast for the viewer's
own area is: you will be called.

usage: python3 episodes/ep05_tenki.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw,  # noqa: E402,F401
                        Mixer, T, band, band_sig, boom, detune_layer, env, ns, osd, smooth, solid,
                        text_c, to_np, tts, vhs)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(505)


def anchor(x):
    """Announcer through a TV speaker: a little band-limited, no distortion."""
    y = band_sig(x, 120, 7000)
    return y / (np.abs(y).max() + 1e-9)


# ------------------------------------------------------------------ script
print('tts...', flush=True)
LINES = [  # (key, text, caption, style)
    ('l1', "はちがつ、じゅうさんにち。あすの天気です。", "8月13日、あすの天気です。", 'n'),
    ('l2', "白鳴町は、晴れ。最高気温は、さんじゅういち度でしょう。", "白鳴町は 晴れ。最高気温は 31度でしょう。", 'n'),
    ('l3', "北白鳴、東川も、おおむね、晴れるでしょう。", "北白鳴、東川も おおむね晴れるでしょう。", 'n'),
    ('l4', "よびと村は、くもり、のち、所により、よばれるでしょう。", "呼戸村は くもり のち 所により 呼ばれるでしょう。", 'n'),
    ('l5', "こんやの、応答確率です。", "今夜の 応答確率です。", 'n'),
    ('l6', "午前零時から、六時までは、ひゃくパーセント。", "午前0時から6時までは 100パーセント。", 'n'),
    ('l7', "とくに、いま、この画面を、見ている地域では、", "特に いま この画面を 見ている地域では", 'd'),
    ('l8', "つよく、よばれるでしょう。おでかけの際は、返事を、ひかえてください。",
     "強く 呼ばれるでしょう。お出かけの際は 返事を ひかえてください。", 'd'),
    ('l9', "以上、あすの天気でした。", "以上、あすの天気でした。", 'n'),
]
CLIPS = {}
for key, text, cap, style in LINES:
    CLIPS[key] = anchor(detune_layer(text, 1, 0.85, low=-10, mix=0.8) if style == 'd' else tts(text, 4, 1.05))

GAP = {'l1': .5, 'l2': .5, 'l3': .9, 'l4': 1.0, 'l5': .4, 'l6': 1.2, 'l7': .3, 'l8': 1.0, 'l9': .6}
EV = {}
t = 5.6
for key, *_ in LINES:
    if key == 'l5':
        EV['cardB'] = t - 0.3
    if key == 'l7':
        EV['cardC'] = t - 0.6
    if key == 'l9':
        EV['back'] = t - 0.2
    EV[key] = (t, t + len(CLIPS[key]) / SR)
    t = EV[key][1] + GAP[key]
STOP_T = t + 0.4
DUR = STOP_T + 1.8
N = int(DUR * FPS)
SWAP0, SWAP1 = EV['l3'][1], EV['l4'][1]   # town names turn into 呼戸村 one by one
print('duration', round(DUR, 1), flush=True)

# ------------------------------------------------------------------ graphics
TOWNS = [  # name, x, y, icon, temp
    ("白鳴町", 330, 620, 'sun', "31℃"),
    ("北白鳴", 300, 420, 'sun', "29℃"),
    ("東川", 540, 560, 'sun', "32℃"),
    ("西谷", 140, 700, 'cloud', "28℃"),
    ("南原", 470, 820, 'cloud', "30℃"),
]


def icon(d, kind, x, y, s=1.0):
    if kind == 'sun':
        for k in range(8):
            a = k * np.pi / 4
            d.line([(x + np.cos(a) * 26 * s, y + np.sin(a) * 26 * s), (x + np.cos(a) * 36 * s, y + np.sin(a) * 36 * s)],
                   fill=(255, 200, 40), width=4)
        d.ellipse([x - 20 * s, y - 20 * s, x + 20 * s, y + 20 * s], fill=(255, 190, 30))
    elif kind == 'cloud':
        for (dx, dy, r) in ((-16, 4, 16), (2, -6, 20), (20, 4, 15)):
            d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=(235, 235, 240))
    elif kind == 'eye':  # 呼戸村
        d.ellipse([x - 32 * s, y - 15 * s, x + 32 * s, y + 15 * s], fill=(225, 230, 228))
        d.ellipse([x - 12 * s, y - 12 * s, x + 12 * s, y + 12 * s], fill=(10, 10, 10))
        d.ellipse([x - 3 * s, y - 3 * s, x + 3 * s, y + 3 * s], fill=(240, 240, 240))


def base_map(zoom=1.0, cx=360, cy=640):
    im = Image.new('RGB', (W, H), (0, 0, 0))
    a = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    a[...] = np.array([.04, .08, .32]) * (1 - yy) + np.array([.02, .25, .55]) * yy
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)

    def Z(x, y):
        return (cx + (x - cx) * zoom, cy + (y - cy) * zoom)
    land = [(60, 360), (250, 330), (430, 350), (640, 380), (680, 600), (650, 860), (520, 930), (300, 950),
            (110, 900), (50, 700)]
    d.polygon([Z(*p) for p in land], fill=(70, 140, 80), outline=(200, 230, 200))
    lake = [(250, 500), (330, 470), (420, 480), (450, 540), (400, 590), (300, 600), (240, 560)]
    d.polygon([Z(*p) for p in lake], fill=(40, 90, 190), outline=(170, 200, 255))
    d.line([Z(450, 540), Z(520, 620), Z(560, 760), Z(600, 930)], fill=(60, 110, 200), width=int(8 * zoom))
    d.text(Z(290, 520), "白鳴ダム湖", font=F(GOTH, int(22 * zoom)), fill=(220, 230, 255))
    return im


MAP_A = base_map()


def title_bar(d, t):
    d.rectangle([0, 190, W, 268], fill=(10, 20, 80))
    d.rectangle([0, 268, W, 274], fill=(255, 200, 40))
    d.text((30, 206), "SNCTV 深夜の天気", font=F(GOTH, 44), fill=(255, 255, 255))
    d.text((W - 150, 214), "2:14", font=F(PIX, 40), fill=(255, 230, 120))


def ticker(d, t):
    msg = "SNCTVからのお知らせ　今夜は窓を閉めてお休みください　名前を呼ばれても返事をしないでください　　"
    d.rectangle([0, 1000, W, 1056], fill=(160, 0, 0))
    x = W - (t * 120) % (len(msg) * 32 + W)
    d.text((x, 1010), msg, font=F(GOTH, 32), fill=(255, 255, 255))


def town_card(d, name, x, y, kind, temp, glitch=False):
    w = 30 * len(name) + 24
    d.rectangle([x - w / 2, y + 34, x + w / 2, y + 72], fill=(250, 250, 250) if not glitch else (30, 30, 30))
    d.text((x - w / 2 + 12, y + 38), name, font=F(GOTH, 30), fill=(20, 20, 40) if not glitch else (230, 60, 60))
    icon(d, kind, x, y - 8)
    d.text((x + w / 2 + 6, y + 38), temp, font=F(GOTH, 30), fill=(255, 255, 255))


def caption(d, t):
    for key, text, cap, style in LINES:
        a, b = EV[key]
        if a <= t < b + 0.3:
            for k, line in enumerate(C.wrap_ja(cap, 16)[:3]):
                text_c(d, 1090 + k * 52, line, F(GOTH, 38), (255, 255, 255), stroke=3, sfill=(0, 0, 0))


def scene_map(t):
    im = MAP_A.copy()
    d = ImageDraw.Draw(im)
    title_bar(d, t)
    d.text((40, 300), "8月13日(木)  あすの天気", font=F(GOTH, 34), fill=(255, 255, 255))
    n = len(TOWNS)
    for i, (name, x, y, kind, temp) in enumerate(TOWNS):
        swap_at = SWAP0 + (SWAP1 - SWAP0) * (i + 0.5) / n
        if t >= swap_at:
            town_card(d, "呼戸村", x, y, 'eye', "−℃", glitch=0 <= t - swap_at < 0.15)
        else:
            town_card(d, name, x, y, kind, temp)
    ticker(d, t)
    return im


def scene_chart(t):
    im = MAP_A.copy()
    d = ImageDraw.Draw(im)
    title_bar(d, t)
    lt = t - EV['cardB']
    swapped = lt > 0.5
    d.rectangle([60, 330, 660, 900], fill=(245, 245, 250))
    head = "応答確率" if swapped else "降水確率"
    d.rectangle([60, 330, 660, 420], fill=(150, 0, 0) if swapped else (20, 60, 150))
    text_c(d, 345, f"今夜の{head}", F(GOTH, 50), (255, 255, 255))
    slots = ["0〜6時", "6〜12時", "12〜18時", "18〜24時"]
    rain = [10, 10, 20, 30]
    resp = [100, 90, 90, 100]
    for k, s in enumerate(slots):
        y = 460 + k * 105
        d.text((100, y), s, font=F(GOTH, 42), fill=(30, 30, 50))
        if swapped:
            p = smooth((lt - 0.6 - k * 0.35) / 0.6)
            v = int(rain[k] + (resp[k] - rain[k]) * p)
            col = (200, 0, 0) if p > 0.5 else (30, 30, 50)
        else:
            v, col = rain[k], (30, 30, 50)
        d.text((430, y), f"{v}%", font=F(GOTH, 52), fill=col)
        d.line([(90, y + 80), (630, y + 80)], fill=(200, 200, 210), width=2)
    ticker(d, t)
    return im


def scene_here(t):
    lt = t - EV['cardC']
    z = 1.0 + 0.6 * smooth(lt / 1.5)
    im = base_map(z, 330, 600)
    a = to_np(im)
    # water rising over the whole map
    level = H - (H - 330) * smooth((lt - 0.5) / 6.0)
    yy = np.arange(H)[:, None]
    xx = np.arange(W)[None, :]
    surf = level + 10 * np.sin(xx / 40 + lt * 2)
    under = (yy > surf)[..., None]
    a = np.where(under, a * np.array([.35, .5, .8], np.float32) + np.array([.0, .05, .15], np.float32), a)
    im = C.to_pil(a)
    if lt > 3.0:  # something under the water, looking up at the pin
        f = Image.new('RGB', (W, H), (0, 0, 0))
        yobi.paste_face(f, 360, 800, 150, 220, 0.15, seed=21)
        fa = to_np(f)
        a2 = to_np(im)
        k = 0.35 * smooth((lt - 3.0) / 1.5)
        im = C.to_pil(a2 + fa * k * np.array([.6, .75, .9], np.float32))
    d = ImageDraw.Draw(im)
    title_bar(d, t)
    # the pin: you
    px, py = 360, 640
    d.ellipse([px - 22, py - 60, px + 22, py - 16], fill=(230, 20, 20))
    d.polygon([(px - 16, py - 30), (px + 16, py - 30), (px, py)], fill=(230, 20, 20))
    d.rectangle([px - 150, py + 14, px + 150, py + 62], fill=(255, 255, 255))
    text_c(d, py + 18, "あなたの現在地", F(GOTH, 34), (200, 0, 0))
    ticker(d, t)
    return im


def scene_back(t):
    im = MAP_A.copy()
    d = ImageDraw.Draw(im)
    title_bar(d, t)
    text_c(d, 560, "以上、あすの天気でした", F(GOTH, 46), (255, 255, 255))
    text_c(d, 640, "SNCTV", F(PIX, 64), (255, 220, 80))
    ticker(d, t)
    return im


COORD = Image.new('RGB', (W, H), (0, 0, 0))
_d = ImageDraw.Draw(COORD)
text_c(_d, 560, "N35°14′ E138°13′", F(PIX, 56), (240, 240, 240))
text_c(_d, 650, "白鳴ダム湖 中心", F(GOTH, 44), (240, 240, 240))
COORD = to_np(COORD)


def program(t, fi):
    if t < EV['cardB']:
        im = scene_map(t)
    elif t < EV['cardC']:
        im = scene_chart(t)
    elif t < EV['back']:
        im = scene_here(t)
    else:
        im = scene_back(t)
    d = ImageDraw.Draw(im)
    caption(d, t)
    img = to_np(im)
    if EV['cardB'] - 0.2 <= t < EV['cardB'] - 0.2 + 2 / FPS:  # subliminal: the coordinates
        img = COORD
    g = 0.04
    if SWAP0 <= t < SWAP1:
        g = 0.12
    for key in ('cardB', 'cardC', 'back'):
        if 0 <= t - EV[key] < 0.2:
            g = 0.5
    if EV['cardC'] <= t < EV['back']:
        g = 0.1
    return vhs(img * smooth((t - 4.5) / 0.4), fi, g)


def frame(fi):
    t = fi / FPS
    if t < 2.0:
        return C.tape_start(t, fi, 2.0)
    if t < 4.5:
        return C.label_frame(t - 2.0, fi, provider="H様", title_no=5, title="天気予報",
                             label_main="天気予報", label_date="'98.8.12", label_note="SNCTV 深夜帯")
    if t < STOP_T:
        return program(t, fi)
    lt = t - STOP_T
    if lt < 0.6:
        img = np.roll(program(STOP_T - 0.01, fi), int((lt / 0.6) ** 2 * 1300), 0) * (1 - lt / 0.6)
        return vhs(img, fi, 0.6, noise=0.1)
    return osd(vhs(solid(BLUE), fi, 0.0, noise=0.03), [C.STOP])


# ------------------------------------------------------------------ audio
M = Mixer(DUR)
G = np.ones(M.n, np.float32)
G[:ns(0.1)] = 0
M.bed(band(M.n, 1500, 11000) * 0.016, G)
M.add(0.05, C.clunk_sig())

# easy-listening weather music; it sags out of tune once the towns change
CHORDS = [(349.2, 440.0, 523.3, 659.3), (329.6, 392.0, 493.9, 587.3), (293.7, 349.2, 440.0, 523.3),
          (261.6, 329.6, 392.0, 493.9)]
n = int((STOP_T - 4.5) * SR)
tt = T(n)
tabs = tt + 4.5
pitch = np.ones(n, np.float32)
sag = np.clip((tabs - SWAP0) / 4.0, 0, 1)
pitch -= 0.06 * sag + 0.012 * sag * np.sin(PI2 * 0.7 * tt)
bgm = np.zeros(n, np.float32)
seg = 2.0
for k in range(int(n / SR / seg) + 1):
    ch = CHORDS[k % 4]
    i0, i1 = int(k * seg * SR), min(n, int((k + 1) * seg * SR))
    if i0 >= n:
        break
    e = env(i1 - i0, 0.15, 0.3)
    for f in ch:
        ph = np.cumsum(f * pitch[i0:i1]) / SR
        bgm[i0:i1] += np.sin(PI2 * ph) * e * 0.05
    for j, f in enumerate(ch):  # little electric-piano arpeggio
        a0 = i0 + int(j * 0.25 * SR)
        a1 = min(i1, a0 + int(0.5 * SR))
        if a0 < a1:
            ph = np.cumsum(2 * f * pitch[a0:a1]) / SR
            bgm[a0:a1] += np.sin(PI2 * ph) * np.exp(-np.arange(a1 - a0) / SR / 0.15) * 0.05
    i_b = min(n, i0 + int(0.6 * SR))
    bgm[i0:i_b] += np.sin(PI2 * np.cumsum(ch[0] / 2 * pitch[i0:i_b]) / SR) * env(i_b - i0, 0.01, 0.2) * 0.08
gain = np.ones(n, np.float32)
gain[(tabs >= EV['cardC']) & (tabs < EV['back'])] = 0.0   # music drops out for "your area"
gain = np.convolve(gain, np.ones(2000) / 2000, 'same')
bright = (tabs >= EV['back']).astype(np.float32)
M.add(4.5, band_sig(bgm * gain, 80, 6000) * (1 - bright) + bgm * bright * 1.2)

for key, *_ in LINES:
    M.add(EV[key][0], CLIPS[key], 0.55 if key not in ('l7', 'l8') else 0.6)
for i in range(len(TOWNS)):
    M.add(SWAP0 + (SWAP1 - SWAP0) * (i + 0.5) / len(TOWNS), C.glitch_sig(0.12, 0.18))
for key in ('cardB', 'cardC', 'back'):
    M.add(EV[key], C.glitch_sig(0.2, 0.25))
n = int((EV['back'] - EV['cardC']) * SR)
tt = T(n)
dr = np.sin(PI2 * 41 * tt) + 0.7 * np.sin(PI2 * 43.1 * tt) + 0.3 * band(n, 60, 250)
M.add(EV['cardC'], dr * np.linspace(0.04, 0.16, n) * env(n, 0.3, 0.05))
M.add(EV['cardC'] + 0.5, band(n, 100, 900) * np.linspace(0, 0.03, n))  # water
M.add(EV['cardC'] + 3.0, boom(1.5, 50, 30, 0.6, 0.45))
M.add(STOP_T, C.tape_stop_sig(0.6))
M.add(STOP_T + 0.6, C.clunk_sig(), 0.6)
wav = M.write(os.path.join(OUT, 'ep05_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'ep05_tenki.mp4'), loudness_boost_db=5)
