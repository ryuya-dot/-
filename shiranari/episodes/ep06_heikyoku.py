#!/usr/bin/env python3
"""白鳴アーカイブ #06「閉局」 (≈1.5min, vertical).

An unaired interview recorded just before SNCTV closed. The former engineer,
篠宮, backlit so his face can't be seen, explains the 1998 broadcast and where
the voice comes from — until someone calls his name and he answers.

usage: python3 episodes/ep06_heikyoku.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, XXf, YYf, Image, ImageDraw,  # noqa: E402,F401
                        ImageFilter, Mixer, T, band, boom, dec, env, ns, osd, room, smooth, solid,
                        text_c, to_np, tts, vhs)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(606)

# ------------------------------------------------------------------ script
BLOCKS = [
    ("あの夜の放送について", [
        ("あの放送を流したのは、私です。", "あの放送を流したのは 私です。"),
        ("だれかが、局の機材に入り込んだわけじゃない。自分で、流しました。",
         "誰かが局の機材に入り込んだわけじゃない。自分で流しました。"),
        ("警告の、つもりでした。あの夜だけは、名前を呼ばれても、返事をするなと。",
         "警告のつもりでした。あの夜だけは 名前を呼ばれても 返事をするなと。"),
    ]),
    ("なぜ、それを知っていたのか", [
        ("私は、よびと村の、生まれなんです。いまは、ダムの底ですが。", "私は 呼戸村の生まれなんです。今はダムの底ですが。"),
        ("村では、お盆のじゅうさんにちに、死んだ人の名前を呼んで、家に迎える、ならわしがありました。",
         "村では お盆の13日に 死んだ人の名前を呼んで 家に迎える習わしがありました。"),
        ("そのとき、きまりが、ひとつだけあった。水のほうから呼ばれても、ぜったいに、答えるな。",
         "その時 決まりがひとつだけあった。水の方から呼ばれても 絶対に答えるな。"),
        ("村が沈んでから、名前を呼ぶ人が、いなくなった。", "村が沈んでから 名前を呼ぶ人が いなくなった。"),
        ("だから、こんどは、むこうが、呼ぶんです。", "だから 今度は 向こうが呼ぶんです。"),
    ]),
    ("放送の途中で、何が起きたのか", [
        ("さいしょは、私が書いた、原稿のとおりでした。", "最初は 私が書いた原稿のとおりでした。"),
        ("でも、とちゅうから、画面の文字が、かってに、かわった。へんじをして、と。",
         "でも途中から 画面の文字が勝手に変わった。「へんじをして」と。"),
        ("放送が、むこうに、使われたんです。あれを見た人のところにも、声は、とどく。",
         "放送が 向こうに使われたんです。あれを見た人のところにも 声は届く。"),
    ]),
    ("あなたは、大丈夫なのか", [
        ("私は、こどものころに、いちど、返事をしています。", "私は 子どもの頃に一度 返事をしています。"),
        ("だから、ずっと、呼ばれつづけている。", "だから ずっと 呼ばれ続けている。"),
    ]),
]

print('tts...', flush=True)


def voice(text):
    x = tts(text, -1, 0.9)
    r = room(x, 90, 6500, 0.25, 0.03)
    r[:len(x)] += x
    return r / np.abs(r).max()


EV = []      # (t0, t1, kind, payload)
t = 4.5
CLIPS = []
for qi, (q, lines) in enumerate(BLOCKS):
    EV.append((t, t + 3.0, 'card', (qi + 1, q)))
    t += 3.0
    if qi == 0:
        LOWER3 = (t, t + 5.0)
    for text, cap in lines:
        c = voice(text)
        CLIPS.append((t, c))
        EV.append((t, t + len(c) / SR, 'line', cap))
        t += len(c) / SR + rng.uniform(0.6, 1.0)
t += 1.6
CALL_T = t
v_call = room(tts("しのみやくーん。", 5, 0.75), 200, 2000, 0.6, 0.15)
t += len(v_call) / SR + 0.5
HAI_T = t
v_hai = voice("はい。")
t += len(v_hai) / SR + 0.4
DARK_T = t
t += 3.2
END_TEXT = t
t += 3.2
STOP_T = t
DUR = STOP_T + 1.8
N = int(DUR * FPS)
print('duration', round(DUR, 1), 'call', round(CALL_T, 1), 'hai', round(HAI_T, 1), flush=True)

# voice envelope per frame (for a little head movement while he talks)
VENV = np.zeros(N + 1, np.float32)
for (t0, c) in CLIPS + [(HAI_T, v_hai)]:
    e = C.follower(c, 0.05)
    for k in range(int(len(c) / SR * FPS)):
        fi = int(t0 * FPS) + k
        if fi < len(VENV):
            VENV[fi] = e[int(k * SR / FPS)]
VENV /= VENV.max() + 1e-9


# ------------------------------------------------------------------ room
def build_room(dark=0.0):
    im = Image.new('RGB', (W, H), (34, 32, 30))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 880, W, H], fill=(26, 22, 20))                       # floor
    # window: blown-out daylight with frame bars
    wx0, wy0, wx1, wy1 = 170, 230, 610, 760
    glow = int(255 * (1 - dark))
    d.rectangle([wx0, wy0, wx1, wy1], fill=(glow, glow, int(glow * .97)))
    d.rectangle([wx0 - 12, wy0 - 12, wx1 + 12, wy1 + 12], outline=(50, 46, 42), width=12)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(50, 46, 42), width=10)
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=(50, 46, 42), width=10)
    # tape shelf (left)
    d.rectangle([10, 300, 140, 860], fill=(44, 38, 32))
    for r_ in range(9):
        for c_ in range(4):
            v = int(rng.uniform(30, 90))
            d.rectangle([18 + c_ * 30, 312 + r_ * 60, 42 + c_ * 30, 362 + r_ * 60], fill=(v, v, v))
    # desk + CRT (right)
    d.rectangle([600, 800, W, 860], fill=(60, 50, 40))
    d.rectangle([618, 660, 712, 800], fill=(52, 52, 52))
    a = to_np(im)
    # window bloom
    m = np.exp(-(((XXf - 390) / 330) ** 2 + ((YYf - 495) / 380) ** 2))[..., None]
    a = a + m * 0.35 * (1 - dark)
    return np.clip(a, 0, 1)


ROOM = build_room(0.0)
ROOM_DARK = build_room(1.0) * 0.35
CRT = (626, 670, 704, 730)


def man(d, bob, nod):
    """篠宮: a silhouette against the window."""
    cx, sh_y = 380, 640 + bob
    d.rounded_rectangle([cx - 135, 610, cx + 135, 1000], 24, fill=(14, 12, 12))     # chair back
    d.polygon([(cx - 260, 1100), (cx - 210, sh_y + 40), (cx - 120, sh_y), (cx + 120, sh_y), (cx + 215, sh_y + 45),
               (cx + 260, 1100)], fill=(8, 8, 8))
    d.rectangle([cx - 40, sh_y - 60, cx + 40, sh_y + 10], fill=(8, 8, 8))           # neck
    hy = sh_y - 150 + nod
    d.ellipse([cx - 82, hy - 10, cx + 82, hy + 190], fill=(8, 8, 8))
    d.ellipse([cx - 92, hy + 70, cx - 72, hy + 120], fill=(8, 8, 8))                 # ears
    d.ellipse([cx + 72, hy + 70, cx + 92, hy + 120], fill=(8, 8, 8))


def notebook():
    im = Image.new('RGB', (W, H), (214, 205, 180))
    d = ImageDraw.Draw(im)
    for y in range(160, H - 100, 70):
        d.line([(60, y), (W - 60, y)], fill=(150, 160, 190), width=2)
    names = ["青山 ゆうと", "石田 みく", "上野 そうた", "遠藤 はると", "岡田 りこ", "佐藤", "篠宮"]
    for k, n in enumerate(names):
        d.text((90, 105 + k * 140), n, font=F(GOTH, 52), fill=(40, 40, 90))
        d.line([(80, 140 + k * 140), (420, 132 + k * 140)], fill=(40, 40, 90), width=4)
    d.text((90, 105 + 7 * 140), "2026 ――", font=F(GOTH, 64), fill=(150, 20, 20))
    return to_np(im)


NOTE = notebook()


def card(no, q):
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    text_c(d, 560, f"Q{no}", F(PIX, 48), (180, 180, 180))
    for k, line in enumerate(C.wrap_ja(q, 12)):
        text_c(d, 640 + k * 60, line, F(GOTH, 48), (240, 240, 240))
    return to_np(im)


def caption(d, cap):
    lines = C.wrap_ja(cap, 15)
    for k, line in enumerate(lines[:3]):
        text_c(d, 1010 + k * 52 - 26 * (len(lines[:3]) - 1), line, F(GOTH, 40), (255, 255, 255),
               stroke=3, sfill=(0, 0, 0))


def interview(t, fi):
    dark = smooth((t - HAI_T - 0.5) / 0.6)
    img = ROOM * (1 - dark) + ROOM_DARK * dark
    # CRT: static, and the emergency broadcast while he talks about it
    y0, x0, y1, x1 = CRT[1], CRT[0], CRT[3], CRT[2]
    crt = rng.random((y1 - y0, x1 - x0, 1)).astype(np.float32) * 0.5
    blk = [e for e in EV if e[2] == 'line']
    if blk[9][0] <= t < blk[10][1]:
        crt = np.zeros_like(crt) + np.array([.02, .02, .02], np.float32)
        crt[12:26] = np.array([.7, 0, 0], np.float32)
    img[y0:y1, x0:x1] = crt * (1 - dark * 0.7)
    im = C.to_pil(img)
    d = ImageDraw.Draw(im)
    if dark > 0.5:  # outside the window, where the light was
        eyes, er = yobi.ghost(im, 500, 1010, 640, tilt=-.6, face='full', hair_len=.55, seed=66)
    fi_ = min(int(t * FPS), len(VENV) - 1)
    if t < HAI_T + 2.2:  # then the chair is empty
        man(d, int(2 * np.sin(t * 1.3)), int(6 * VENV[fi_]))
    else:
        d.rounded_rectangle([245, 610, 515, 1000], 24, fill=(14, 12, 12))
    if LOWER3[0] <= t < LOWER3[1]:
        a = smooth((t - LOWER3[0]) / 0.4) * (1 - smooth((t - LOWER3[1] + 0.4) / 0.4))
        c = int(255 * a)
        d.rectangle([0, 920, int(W * a), 1010], fill=(int(20 * a), int(20 * a), int(60 * a)))
        d.text((30, 930), "元SNCTV 技術担当", font=F(GOTH, 30), fill=(c, c, c))
        d.text((30, 966), "篠宮さん（仮名）　1999年3月 取材", font=F(GOTH, 30), fill=(c, c, c))
    for (a, b, kind, p) in EV:
        if kind == 'line' and a <= t < b + 0.3:
            caption(d, p)
    if CALL_T <= t < CALL_T + 2.2:
        caption(d, "［遠くで］しのみやくーん")
    if HAI_T <= t < HAI_T + 1.0:
        caption(d, "はい。")
    out = to_np(im)
    if dark > 0.5 and eyes:
        for (x, y) in eyes:
            out += np.exp(-(((XXf - x) ** 2 + (YYf - y) ** 2) / 18.0))[..., None] * 0.6
    out = osd(out, [(40, H - 140, "MAR.31 1999", 40, (235, 235, 235)),
                    (40, H - 90, f"PM 4:{12 + int(t) // 60:02d}:{int(t) % 60:02d}", 40, (235, 235, 235))])
    g = 0.04 if dark < 0.5 else 0.25
    return vhs(out, fi, g)


def frame(fi):
    t = fi / FPS
    if t < 2.0:
        return C.tape_start(t, fi, 2.0)
    if t < 4.5:
        return C.label_frame(t - 2.0, fi, provider="I様", title_no=6, title="閉局",
                             label_main="閉局前取材", label_date="'99.3.31", label_note="未放送 素材")
    if t < DARK_T + 3.2:
        for (a, b, kind, p) in EV:
            if kind == 'card' and a <= t < b:
                img = card(*p)
                if p[0] == 3 and a + 1.4 <= t < a + 1.4 + 2 / FPS:  # subliminal: his notebook
                    return vhs(NOTE, fi, 0.6)
                return vhs(img * smooth((t - a) / 0.3) * (1 - smooth((t - b + 0.3) / 0.3)), fi, 0.03, band=False)
        if DARK_T + 2.4 <= t:
            return vhs(np.zeros((H, W, 3), np.float32), fi, 0.9, noise=0.2)
        return interview(t, fi)
    if t < STOP_T:
        im = Image.new('RGB', (W, H), (0, 0, 0))
        d = ImageDraw.Draw(im)
        a = int(220 * smooth((t - END_TEXT + 0.2) / 0.6))
        text_c(d, 600, "取材テープは、ここで終わっている。", F(GOTH, 40), (a, a, a))
        return vhs(to_np(im), fi, 0.0, noise=0.03, band=False)
    return osd(vhs(solid(BLUE), fi, 0.0, noise=0.03), [C.STOP])


# ------------------------------------------------------------------ audio
M = Mixer(DUR)
G = np.ones(M.n, np.float32)
G[:ns(0.1)] = 0
G[ns(DARK_T + 3.2):ns(STOP_T)] = 0.3
M.bed(band(M.n, 1500, 11000) * 0.016, G)
M.add(0.05, C.clunk_sig())
n = int((DARK_T - 4.5) * SR)
M.add(4.5, band(n, 60, 500) * 0.012 * env(n, 0.5, 0.05))                     # room tone
M.add(4.5, band(n, 2500, 6000) * 0.003 * env(n, 0.5, 0.05), pan=0.3)         # birds/day outside, faint
for (t0, c) in CLIPS:
    M.add(t0, c, 0.6)
for (a, b, kind, p) in EV:
    if kind == 'card':
        M.add(a, C.glitch_sig(0.06, 0.08))
# the drone creeps in from the 3rd question
q3 = [e for e in EV if e[2] == 'card'][2][0]
n = int((DARK_T + 2.4 - q3) * SR)
tt = T(n)
dr = np.sin(PI2 * 41 * tt) + 0.7 * np.sin(PI2 * 43.1 * tt) + 0.3 * band(n, 60, 250)
M.add(q3, dr * np.linspace(0.0, 0.12, n) * env(n, 1.0, 0.02))
M.add(CALL_T, v_call, 0.3, pan=0.6)
M.add(HAI_T, v_hai, 0.6)
M.add(HAI_T + 0.5, boom(1.6, 55, 28, 0.6, 0.6))
nn = ns(0.12)
for k in range(5):
    M.add(HAI_T + 1.2 + k * 0.45, np.sin(PI2 * 2100 * T(nn)) * dec(nn, 0.02), 0.06, pan=0.4)
M.add(DARK_T + 2.4, C.glitch_sig(0.8, 0.35))
M.add(STOP_T - 0.2, C.clunk_sig(), 0.6)
wav = M.write(os.path.join(OUT, 'ep06_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'ep06_heikyoku.mp4'), loudness_boost_db=6)
