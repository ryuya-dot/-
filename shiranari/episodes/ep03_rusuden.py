#!/usr/bin/env python3
"""白鳴アーカイブ #03「留守番電話」 (62s, vertical).

usage: python3 episodes/ep03_rusuden.py [outdir]
"""
import os
import sys
import wave

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, XXf, YYf, Image, ImageDraw,  # noqa: E402,F401
                        T, band, band_sig, dec, detune_layer, env, ns, osd, phone, smooth, solid,
                        text_c, to_np, tts, vhs, whisperize)
import numpy as np  # noqa: E402

OUTDIR = C.outdir(sys.argv)
rng = C.set_seed(813)

# ------------------------------------------------------------------ build voice clips & schedule
print('tts...', flush=True)
MSGS = [  # (lcd time, caption lines, clip builder)
    ("2:14", ["もしもし、お母さんだけど。", "いま、駅に着いたの。", "迎えに来てくれる？"],
     lambda: phone(tts("もしもし、お母さんだけど。いま、駅に着いたの。迎えに、来てくれる？", 6, 1.0))),
    ("2:16", ["ねえ、まだ寝てるの？", "じゃあ、歩いて帰るね。"],
     lambda: phone(tts("ねえ、まだ寝てるの？　じゃあ、歩いて帰るね。", 5, 0.95))),
    ("2:19", ["いま、家の前。", "鍵、あけてくれる？"],
     lambda: phone(tts("いま、家の前。　鍵、あけてくれる？", 3, 0.88), 3)),
    ("2:21", ["あけて。", "あけて。", "あけて。"],
     lambda: phone(detune_layer("あけて。　　あけて。　　　あけて。", -1, 0.75), 4)),
    ("2:22", ["ねえ。"], None),
]
machine_intro = phone(tts("ようけんは、ごけんです。", 0, 1.05), 1.5)
machine_outro = phone(tts("ピーッという、はっしんおんのあとに、おなまえと、ごようけんを、どうぞ。", 0, 1.0), 1.5)
clips = [m[2]() if m[2] else None for m in MSGS]
nee = phone(tts("ねえ。", -5, 0.7), 3)
whisper_line = whisperize(tts("いま、きいてる、その音。　こっちにも、きこえてるよ。", -3, 0.8))

ev = {}
t = 5.0
ev['intro'] = t; t += len(machine_intro) / SR + 0.6
msg_t = []
for i, c in enumerate(clips):
    beep_t = t; t += 0.75
    if c is not None:
        msg_t.append((beep_t, t, t + len(c) / SR))
        t += len(c) / SR + 1.3 + (0.9 if i == 3 else 0)
    else:  # message 5
        s = t
        t += len(nee) / SR + 1.2
        bg = t; t += 4.2                    # background playback of msg 1
        wl = t; t += len(whisper_line) / SR + 0.8
        msg_t.append((beep_t, s, t))
        ev['m5'] = (s, bg, wl)
ev['rec6'] = t; t += 3.2
ev['stop'] = t; t += 1.6
ev['outro'] = t; t += len(machine_outro) / SR + 0.5
ev['beep_end'] = t; t += 0.6
ev['recme'] = t; t += 3.5
DUR = t
N = int(DUR * FPS)
print('duration', round(DUR, 2), flush=True)

# ------------------------------------------------------------------ mix audio
NS = int(DUR * SR) + SR
A = np.zeros(NS, np.float32)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); n = min(len(sig), NS - i)
    if n > 0: A[i:i + n] += sig[:n] * g
def beep(d=0.55, f=1000, g=0.22):
    n = ns(d); return np.sin(PI2 * f * T(n)) * env(n, 0.005, 0.01) * g
def clunk(t0):
    n = ns(0.3)
    add(t0, band(n, 80, 2500) * dec(n, 0.03) * 0.3 + np.sin(PI2 * 55 * T(n)) * dec(n, 0.08) * 0.35)
def knock(t0, g=0.6):
    n = ns(0.35)
    s = np.sin(PI2 * 95 * T(n)) * dec(n, 0.05) + band(n, 100, 1800) * dec(n, 0.012) * 0.6
    add(t0, s * g)

hiss = band(NS, 1500, 11000) * 0.018
G = np.ones(NS, np.float32); G[:ns(0.1)] = 0
A += hiss * G
# tape hum through whole machine part
add(4.5, (np.sin(PI2 * 60 * T(NS)) * 0.012 + band(NS, 80, 300) * 0.006)[:int((ev['stop'] - 4.5) * SR)])
clunk(0.05)
add(ev['intro'], machine_intro, 0.5)
for i, ((bt, st, en), c) in enumerate(zip(msg_t, clips)):
    add(bt, beep())
    # phone line noise bed during message
    n = int((en - st + 0.3) * SR)
    add(st - 0.15, band(n, 300, 3400) * 0.015 * env(n, 0.02, 0.05))
    if c is not None:
        g = [0.55, 0.55, 0.6, 0.7][i]
        add(st, c, g)
    if i == 3:
        L = len(c) / SR
        for k, kt in enumerate([0.3, 0.55, 0.8, L * 0.55, L * 0.55 + 0.22, L * 0.55 + 0.44, L + 0.3, L + 0.42, L + 0.54]):
            knock(st + kt, 0.35 + 0.08 * k)
s5, bg5, wl5 = ev['m5']
add(s5, nee, 0.7)
# background: the answering machine playing message 1 inside the room (muffled, roomy)
room = band_sig(clips[0], 200, 1800)
room = np.convolve(room, np.exp(-np.arange(ns(0.25)) / (SR * 0.06)) * 0.02, 'full')[:len(room) + ns(0.25)]
room /= np.abs(room).max()
add(bg5, beep(0.5, 1000, 0.05)); add(bg5 + 0.6, room, 0.13)
# breathing under background
n = ns(4.0); br = band(n, 300, 2500) * (np.sin(np.linspace(0, 5 * np.pi, n)) ** 2) * 0.03
add(bg5, br)
add(wl5, whisper_line, 0.42)
# low drone creeping from msg 3 onward
d0 = msg_t[2][1]; n = int((ev['stop'] - d0) * SR); tt_ = T(n)
dr = (np.sin(PI2 * 41 * tt_) + 0.7 * np.sin(PI2 * 43.2 * tt_) + 0.3 * band(n, 60, 250))
add(d0, dr * np.linspace(0, 0.16, n) * env(n, 0.5, 0.02))
# recording of message 6: breathing only
n = ns(3.2); add(ev['rec6'], beep(0.5, 1000, 0.2))
add(ev['rec6'] + 0.6, band(ns(2.6), 300, 2500) * (np.sin(np.linspace(0, 3 * np.pi, ns(2.6))) ** 2) * 0.06)
# stop
n = ns(0.6); ph = np.cumsum(220 * (0.1 ** (T(n) / 0.6))) / SR
add(ev['stop'], (2 * (ph % 1) - 1) * np.linspace(0.12, 0, n))
clunk(ev['stop'] + 0.6)
add(ev['outro'], machine_outro, 0.5)
add(ev['beep_end'], beep(0.6, 1000, 0.3))
A[int((ev['beep_end'] + 0.6) * SR):] *= 0.25  # near silence: it's listening

A = A[:int(DUR * SR)]
A *= 0.95 / np.abs(A).max()
A[-ns(0.05):] *= np.linspace(1, 0, ns(0.05))
wav = os.path.join(OUTDIR, 'ep03_audio.wav')
with wave.open(wav, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    st = np.repeat((A * 32767).astype(np.int16)[:, None], 2, 1)
    w.writeframes(st.tobytes())


# ------------------------------------------------------------------ scenes
def current_msg(t):
    for i, (bt, st, en) in enumerate(msg_t):
        if bt <= t < en + 0.6: return i
    return None

def waveform(d, t, y0, h, col, gain=1.0):
    i0 = int(t * SR); n = 2200
    seg = A[i0:i0 + n] if i0 + n < len(A) else np.zeros(n)
    seg = seg[::3][:W - 80]
    pts = [(40 + k, y0 + h / 2 - float(v) * h * 0.9 * gain) for k, v in enumerate(seg)]
    d.line([(40, y0 + h / 2), (W - 40, y0 + h / 2)], fill=(20, 50, 30), width=1)
    d.line(pts, fill=col, width=2)

def machine(t, fi):
    im = Image.new('RGB', (W, H), (10, 12, 16)); d = ImageDraw.Draw(im)
    # machine body
    d.rounded_rectangle([50, 250, 670, 980], 30, fill=(26, 27, 30), outline=(48, 48, 52), width=3)
    # LCD
    lcd = (128, 150, 92)
    i = current_msg(t)
    rec6 = ev['rec6'] <= t < ev['stop']
    if rec6:
        lcd = (150, 120, 90)
    d.rounded_rectangle([90, 300, 630, 560], 10, fill=lcd)
    ink = (28, 36, 22)
    if t < msg_t[0][0]:
        l1, l2, l3 = "ヨウケン 5ケン", "8/13", "サイセイ"
    elif rec6:
        sec = int((t - ev['rec6']) * 1)
        l1, l2, l3 = "ヨウケン 6/6", f"8/13 AM 2:23", f"ロクオンチュウ 00:{sec:02d}"
    else:
        k = i if i is not None else max(j for j, m in enumerate(msg_t) if m[0] <= t)
        l1, l2, l3 = f"ヨウケン {k + 1}/5", f"8/13 AM {MSGS[k][0]}", "ハッシン:ヒツウチ"
        if k == 2 and abs(t - (msg_t[2][1] + 1.2)) < 1.0 / FPS:
            l3 = "ハッシン:ヨビトムラ"
        if k == 2 and msg_t[2][1] + 1.2 <= t < msg_t[2][1] + 1.2 + 2.0 / FPS:
            l3 = "ハッシン:ヨビトムラ"
    d.text((120, 320), l1, font=F(PIX, 64), fill=ink)
    d.text((120, 410), l2, font=F(PIX, 48), fill=ink)
    d.text((120, 480), l3, font=F(PIX, 48), fill=ink)
    # LED
    led_on = rec6 or int(t * 2) % 2 == 0
    d.ellipse([580, 600, 610, 630], fill=(230, 30, 30) if led_on else (60, 15, 15))
    d.text((452, 600), "ヨウケン", font=F(PIX, 32), fill=(120, 120, 120))
    # buttons
    for k, lab in enumerate(["◀◀", "▶", "■", "▶▶"]):
        x = 100 + k * 130
        d.rounded_rectangle([x, 860, x + 100, 930], 10, fill=(40, 40, 44), outline=(70, 70, 74), width=2)
        bb = d.textbbox((0, 0), lab, font=F(PIX, 32))
        d.text((x + 50 - (bb[2] - bb[0]) / 2, 878), lab, font=F(PIX, 32), fill=(170, 170, 170))
    # waveform
    d.rectangle([40, 660, W - 40, 830], fill=(5, 14, 8))
    waveform(d, t, 665, 160, (110, 230, 130))
    # captions
    cap, col = [], (240, 240, 240)
    if ev['intro'] <= t < ev['intro'] + len(machine_intro) / SR + 0.4:
        cap, col = ["［ようけんは 5けん です］"], (170, 170, 170)
    if i is not None and i < 4 and t >= msg_t[i][1]:
        cap = MSGS[i][1]
    if i == 4:
        s5, bg5, wl5 = ev['m5']
        if t < bg5: cap = ["ねえ。"]
        elif t < wl5:
            cap, col = ["［背景音］", "もしもし、お母さんだけど……"], (150, 150, 150)
        else:
            cap = ["いま きいてる その音、", "こっちにも きこえてるよ。"]
    if rec6:
        cap, col = ["［呼吸音］"], (150, 150, 150)
    for k, line in enumerate(cap):
        c = col
        if i == 3: c = (235, 200, 200)
        text_c(d, 1030 + k * 56, line, F(GOTH, 42), c, stroke=3, sfill=(0, 0, 0))
    img = to_np(im)
    # faint eyes in the dark above the machine during the whisper
    if i == 4 and ev['m5'][2] + 0.8 <= t < ev['m5'][2] + 2.4:
        a = 0.35 * np.sin(np.pi * (t - ev['m5'][2] - 0.8) / 1.6)
        for ex in (336, 384):
            m = ((XXf - ex) ** 2 / 36 + (YYf - 150) ** 2 / 12) < 1
            img[m] += a
    # glitch amount
    g = 0.03
    if i == 2: g = 0.06
    if i == 3: g = 0.12 + 0.2 * (rng.random() < 0.15)
    if i == 4: g = 0.1
    if i == 2 and msg_t[2][1] + 1.2 <= t < msg_t[2][1] + 1.2 + 2.0 / FPS: g = 0.5
    if rec6: g = 0.08
    return img, g

def frame(fi):
    t = fi / FPS
    if t < 2.0:
        img = np.zeros((H, W, 3), np.float32) if t < 0.35 else solid(BLUE)
        img = vhs(img, fi, smooth((t - 1.6) / 0.4) * 0.5, noise=0.03)
        if t > 0.45: img = osd(img, [(50, 70, "PLAY ▶", 64, (255, 255, 255))])
        return img
    if t < 4.5:
        return C.label_frame(t - 2.0, fi, provider="E様", title_no=3, title="留守番電話",
                             label_main="留守電", label_date="'98.8.13", label_note="けさないで")
    if t < ev['stop']:
        img, g = machine(t, fi)
        a = smooth((t - 4.5) / 0.4)
        img = vhs(img * a, fi, g)
        return osd(img, [(40, H - 90, "AUG.13 1998", 40, (230, 230, 230))])
    if t < ev['outro']:
        lt = t - ev['stop']
        img = vhs(solid(BLUE), fi, 0.3 if lt < 0.3 else 0.0, noise=0.03)
        return osd(img, [(50, 70, "■ STOP", 64, (255, 255, 255))])
    im = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    if t < ev['beep_end'] + 0.6:
        a = int(200 * smooth((t - ev['outro']) / 0.3))
        text_c(d, 580, "［ピーッという 発信音のあとに］", F(GOTH, 38), (a, a, a))
        text_c(d, 640, "［お名前と ご用件を どうぞ］", F(GOTH, 38), (a, a, a))
        return vhs(to_np(im), fi, 0.0, noise=0.03, band=False)
    sec = int(t - ev['recme'] + 0.6)
    img = vhs(to_np(im), fi, 0.0, noise=0.025, band=False)
    items = [(W // 2 - 150, 600, f"● ロクオンチュウ 00:{max(0, sec):02d}", 40, (230, 40, 40))]
    return osd(img, items)


# ------------------------------------------------------------------ render
C.render(frame, N, wav, os.path.join(OUTDIR, 'ep03_rusuden.mp4'), loudness_boost_db=7)
