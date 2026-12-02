#!/usr/bin/env python3
"""白鳴アーカイブ #08「減水」 (≈50s, vertical).

The format breaks: no tape. A 2026 phone video from the dried-up dam lake at
2:14 AM. The drowned village is back above the mud, one green lamp is lit,
and the streamer's mother calls his name. He answers.

usage: python3 episodes/ep08_gensui.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import (F, FPS, GOTH, H, PI2, PIX, SR, W, XXf, YYf, Image, ImageDraw,  # noqa: E402,F401
                        ImageFilter, Mixer, T, band, band_sig, boom, dec, env, ns, room, smooth, text_c,
                        to_np, tts)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(808)

# ------------------------------------------------------------------ voices & timeline
print('tts...', flush=True)


def me(text):  # the streamer, close to the phone mic
    return band_sig(tts(text, 2, 1.12), 90, 9000)


V = [("どうも。いま、しろなりダムに、来てます。", "どうも。いま白鳴ダムに来てます。"),
     ("水、ほんとに、ないですね。これぜんぶ、沈んでた村らしいです。", "水、ほんとにないですね。これ全部 沈んでた村らしいです。"),
     ("すげえ。家、まだ、残ってる。", "すげえ…家、まだ残ってる。"),
     ("え、なんで、電気ついてんの。", "え、なんで電気ついてんの？")]
CLIPS = [me(v[0]) for v in V]
EV = []
t = 4.6
for (txt, cap), c in zip(V, CLIPS):
    EV.append((t, t + len(c) / SR, cap, c))
    t += len(c) / SR + (0.8 if cap.startswith('え') is False else 0)
    if cap.startswith('すげえ'):
        t += 1.2
CALL_T = t + 2.0
v_call = tts("けんた。", 5, 0.85)
NANI_T = CALL_T + len(v_call) / SR + 0.35
v_nani = me("なに？")
WHIP_T = NANI_T + len(v_nani) / SR + 0.1
DROP_T = WHIP_T + 1.6
UNDER_T = DROP_T + 1.0
NOTIF_T = UNDER_T + 3.4
DEAD_T = NOTIF_T + 2.6
END_T = DEAD_T + 3.6
DUR = END_T
N = int(DUR * FPS)
print('duration', round(DUR, 1), flush=True)

# ------------------------------------------------------------------ the lake bed
TS = 1024


def mud_texture():
    r = np.random.default_rng(3)
    pts = r.random((260, 2)) * TS
    yy, xx = np.mgrid[0:TS:2, 0:TS:2].astype(np.float32)
    d1 = np.full(yy.shape, 1e9, np.float32)
    d2 = np.full(yy.shape, 1e9, np.float32)
    for px, py in pts:  # distance to nearest/second-nearest cell centre → cracks
        for ox in (-TS, 0, TS):
            for oy in (-TS, 0, TS):
                dd = (xx - px - ox) ** 2 + (yy - py - oy) ** 2
                d2 = np.minimum(d2, np.maximum(d1, dd))
                d1 = np.minimum(d1, dd)
    crack = np.clip((np.sqrt(d2) - np.sqrt(d1)) / 4.0, 0, 1)
    tex = (0.42 + 0.08 * r.random(crack.shape)) * (0.25 + 0.75 * crack)
    tex = np.kron(tex, np.ones((2, 2), np.float32))
    return tex


print('mud...', flush=True)
MUD = mud_texture()
HOR = 470
FL = 600
CAMH = 1.5
_ys = np.arange(HOR + 1, H, dtype=np.float32)
ZROW = CAMH * FL / (_ys - HOR)                                   # depth of each ground row
XCOL = (np.arange(W, dtype=np.float32) - W / 2) / FL             # x per unit depth


def cam_at(t):
    walk = min(t, CALL_T) - 4.6
    z = 0.6 * max(0.0, walk)
    x = 0.4 * np.sin(t * 0.35)
    yaw = 0.0
    if t > WHIP_T:
        yaw = 2.6 * smooth((t - WHIP_T) / 0.35)
    bob = 7 * np.sin(t * 5.2) if t < CALL_T else 1.5 * np.sin(t * 2)
    return z, x, yaw, bob


RUINS = [(-3.0, 14, 'house'), (2.6, 17, 'house'), (-1.0, 24, 'house_lamp'), (4.5, 26, 'torii'), (-5.0, 30, 'house')]


def scene(t, fi):
    z, x, yaw, bob = cam_at(t)
    a = np.zeros((H, W), np.float32) + 0.015
    # ground
    zz = ZROW[:, None] + z
    xx = XCOL[None, :] * ZROW[:, None] + x + yaw * 6
    u = ((xx * 130) % TS).astype(np.int32)
    v = ((zz * 130) % TS).astype(np.int32)
    g = MUD[v, u]
    # flashlight cone + distance falloff
    sy, sx = np.mgrid[HOR + 1:H, 0:W].astype(np.float32)
    cone = np.exp(-(((sx - W / 2 - 40 * np.sin(t)) / 260) ** 2 + ((sy - 900) / 330) ** 2))
    a[HOR + 1:] = g * (0.05 + 1.3 * cone) / (1 + 0.04 * ZROW[:, None])
    im = C.to_pil(np.repeat(a[..., None], 3, 2) * np.array([1.0, .97, .9], np.float32))
    d = ImageDraw.Draw(im)
    lamp_pt = None
    for (rx, rz, kind) in sorted(RUINS, key=lambda r: -r[1]):
        dz = rz - z
        if dz < 1.5:
            continue
        s = FL / dz
        px = W / 2 + (rx - x - yaw * 6) * s
        py = HOR + CAMH * s
        lit = int(np.clip(70 * np.exp(-((px - W / 2) / 300) ** 2) / (1 + 0.05 * dz), 6, 90))
        c = (lit, lit, int(lit * .95))
        if kind.startswith('house'):
            w, h = 3.2 * s, 2.2 * s
            d.polygon([(px - w / 2, py), (px - w / 2, py - h), (px + w / 2, py - h), (px + w / 2, py)], fill=c)
            d.polygon([(px - w * .62, py - h), (px, py - h - 1.6 * s), (px + w * .62, py - h)], fill=(lit // 2,) * 3)
            for k in range(3):  # broken boards
                d.line([(px - w / 2 + k * w / 3, py - h), (px - w / 2 + k * w / 3 + .2 * s, py)], fill=(lit // 3,) * 3,
                       width=max(1, int(.06 * s)))
            d.rectangle([px - .4 * s, py - 1.5 * s, px + .4 * s, py], fill=(4, 4, 4))
            if kind == 'house_lamp':
                lamp_pt = (px + w * .45, py - h - .1 * s, s)
        elif kind == 'torii':
            d.rectangle([px - 1.2 * s, py - 2.6 * s, px - .95 * s, py], fill=c)
            d.rectangle([px + .95 * s, py - 2.6 * s, px + 1.2 * s, py], fill=c)
            d.rectangle([px - 1.6 * s, py - 2.75 * s, px + 1.6 * s, py - 2.5 * s], fill=c)
            d.rectangle([px - 1.3 * s, py - 2.2 * s, px + 1.3 * s, py - 2.05 * s], fill=c)
    out = to_np(im)
    if lamp_pt and t > EV[2][0]:
        lx, ly, s = lamp_pt
        out += np.exp(-(((XXf - lx) ** 2 + (YYf - ly) ** 2) / (2 * (0.5 * s + 6) ** 2)))[..., None] * \
            np.array([.15, .9, .35], np.float32)
    return np.roll(out, int(bob), 0)


def phone_ui(img, t, rec=True):
    im = C.to_pil(img)
    d = ImageDraw.Draw(im)
    s = int(max(0, t - 4.0))
    if rec:
        d.rounded_rectangle([W / 2 - 80, 40, W / 2 + 80, 84], 20, fill=(200, 20, 20))
        text_c(d, 46, f"{s // 60:02d}:{s % 60:02d}", F(GOTH, 30), (255, 255, 255))
    d.text((30, 48), "02:14", font=F(GOTH, 30), fill=(255, 255, 255))
    d.rectangle([W - 90, 52, W - 40, 74], outline=(255, 255, 255), width=2)
    d.rectangle([W - 86, 56, W - 86 + int(40 * max(0.05, 0.3 - t / 300)), 70], fill=(255, 255, 255))
    return im


def caption(d, text):
    for k, line in enumerate(C.wrap_ja(text, 14)):
        text_c(d, 1020 + k * 58, line, F(GOTH, 44), (255, 255, 255), stroke=4, sfill=(0, 0, 0))


def digital(a, fi, iso=0.05):
    """Phone night video: chroma noise, blocky compression, no scanlines."""
    r = np.random.default_rng(fi)
    nz = r.normal(0, iso, (H // 4, W // 4, 3)).astype(np.float32).repeat(4, 0).repeat(4, 1)
    a = np.clip(a + nz, 0, 1)
    small = a.reshape(H // 8, 8, W // 8, 8, 3).mean((1, 3))
    return a * 0.7 + small.repeat(8, 0).repeat(8, 1) * 0.3


def underwater(t, fi):
    lt = t - UNDER_T
    yy, xx = YYf, XXf
    a = np.zeros((H, W, 3), np.float32) + np.array([.02, .06, .05], np.float32)
    surf = 300 + 12 * np.sin(xx / 50 + lt * 2)
    a = a + (np.exp(-((yy - surf) / 30) ** 2))[..., None] * np.array([.1, .25, .2], np.float32)
    a = a + (np.exp(-(((xx - 380) / 160) ** 2 + ((yy - 250) / 120) ** 2)) * 0.5)[..., None] * \
        np.array([.5, .7, .6], np.float32)  # the phone's light seen from below
    im = C.to_pil(a)
    if lt > 0.8:  # someone leans over the water and looks down
        f = Image.new('RGB', (W, H), (0, 0, 0))
        yobi.face_up(f, 380, 230, 210, seed=88)
        fa = to_np(f)
        dx = (8 * np.sin(YYf / 23 + lt * 4)).astype(np.int32)
        fa = fa[YY_, np.clip(XX_ + dx, 0, W - 1)]
        k = 0.75 * smooth((lt - 0.8) / 1.2)
        im = C.to_pil(to_np(im) + fa * k * np.array([.7, .85, .8], np.float32))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(int(t * 10))
    for _ in range(8):  # bubbles
        bx, by = r.uniform(250, 520), (700 - (lt * 160 + r.uniform(0, 600)) % 600)
        d.ellipse([bx - 5, by - 5, bx + 5, by + 5], outline=(120, 160, 150), width=2)
    out = to_np(im.filter(ImageFilter.GaussianBlur(2.5)))
    return out


YY_, XX_ = np.mgrid[0:H, 0:W]


def notif(im, t):
    p = smooth((t - NOTIF_T) / 0.35)
    y = -170 + 210 * p
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, y, W - 24, y + 150], 28, fill=(238, 238, 240))
    d.rounded_rectangle([48, y + 30, 128, y + 110], 18, fill=(15, 41, 178))
    d.text((62, y + 50), "▶", font=F(PIX, 40), fill=(255, 255, 255))
    d.text((150, y + 28), "白鳴アーカイブ", font=F(GOTH, 32), fill=(20, 20, 20))
    d.text((150, y + 74), "新しい動画を投稿しました", font=F(GOTH, 30), fill=(60, 60, 60))
    d.text((W - 120, y + 30), "今", font=F(GOTH, 26), fill=(120, 120, 120))


def frame(fi):
    t = fi / FPS
    if t < 4.0:  # archive card instead of a tape
        im = Image.new('RGB', (W, H), (0, 0, 0))
        d = ImageDraw.Draw(im)
        a = int(235 * smooth(t / 0.4) * (1 - smooth((t - 3.6) / 0.4)))
        c = (a, a, a)
        text_c(d, 440, "白鳴アーカイブ #08", F(PIX, 32), c)
        text_c(d, 490, "減水", F(GOTH, 64), c)
        text_c(d, 640, "ファイル：IMG_0813.MOV", F(GOTH, 32), c)
        text_c(d, 690, "撮影：2026年8月13日 午前2時14分", F(GOTH, 32), c)
        text_c(d, 740, "提供：E様（遺失物の端末より）", F(GOTH, 32), c)
        text_c(d, 950, "※イヤホン推奨・音量注意", F(GOTH, 30), c)
        return to_np(im)
    if t < DROP_T:
        img = scene(t, fi) * smooth((t - 4.0) / 0.3)
        if WHIP_T <= t < WHIP_T + 0.4:  # whip pan: horizontal smear
            k = 1 - abs((t - WHIP_T) / 0.2 - 1)
            sm = sum(np.roll(img, s, 1) for s in range(0, 120, 12)) / 10
            img = img * (1 - k) + sm * k
        im = phone_ui(digital(img, fi), t)
        d = ImageDraw.Draw(im)
        for (a, b, cap, _) in EV:
            if a <= t < b + 0.4:
                caption(d, cap)
        if CALL_T <= t < NANI_T - 0.05:
            caption(d, "［うしろから］けんた。")
        if NANI_T <= t < NANI_T + 0.9:
            caption(d, "なに？")
        return to_np(im)
    if t < UNDER_T:  # the phone falls: tumbling, then face-down in the mud
        lt = t - DROP_T
        img = scene(DROP_T, fi)
        ang = 200 * smooth(lt / 0.6)
        im = C.to_pil(img).rotate(ang, resample=Image.BILINEAR)
        img = to_np(im.filter(ImageFilter.GaussianBlur(float(6 * (1 - smooth((lt - 0.5) / 0.3))))))
        img *= 1 - smooth((lt - 0.6) / 0.3) * 0.9
        return to_np(phone_ui(digital(img, fi, 0.08), t))
    if t < DEAD_T:
        img = underwater(t, fi)
        im = phone_ui(digital(img, fi, 0.07), t)
        if t >= NOTIF_T:
            notif(im, t)
        return to_np(im)
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    a = int(220 * smooth((t - DEAD_T - 0.8) / 0.6))
    text_c(d, 600, "この端末は、", F(GOTH, 40), (a, a, a))
    text_c(d, 660, "ダム湖の湖底で見つかった。", F(GOTH, 40), (a, a, a))
    return to_np(im)


# ------------------------------------------------------------------ audio
M = Mixer(DUR)
n = int((DROP_T - 4.0) * SR)
M.add(4.0, band(n, 80, 900) * 0.03 * env(n, 0.3, 0.05))                     # wind on the mic
M.add(4.0, band(n, 2000, 6000) * 0.004 * env(n, 0.3, 0.05))                  # insects, far
step = band(ns(0.18), 80, 1500) * dec(ns(0.18), 0.05)
k = 0
while 4.6 + k * 0.55 < CALL_T:
    M.add(4.6 + k * 0.55, step, 0.12, pan=0.2 if k % 2 else -0.2)              # squelching steps
    k += 1
for (a, b, cap, c) in EV:
    M.add(a, c, 0.6)
call = room(v_call, 150, 6000, 0.5, 0.08)
M.add(CALL_T, call, 0.35, pan=-0.5)
M.add(NANI_T, v_nani, 0.6)
M.add(WHIP_T, band(ns(0.35), 300, 5000) * env(ns(0.35), 0.05, 0.2) * 0.12)  # whoosh
M.add(DROP_T + 0.15, boom(0.4, 90, 40, 0.06, 0.4))
M.add(DROP_T + 0.6, band(ns(0.5), 100, 2000) * dec(ns(0.5), 0.12) * 0.3)    # thud into wet mud
n = int((DEAD_T - UNDER_T) * SR)
tt = T(n)
uw = band(n, 40, 400) * 0.05 + np.sin(PI2 * 38 * tt) * 0.06
M.add(UNDER_T, uw * env(n, 0.2, 0.05))
r = np.random.default_rng(5)
for k in range(14):
    bt = UNDER_T + r.uniform(0, DEAD_T - UNDER_T - 0.2)
    nn = ns(0.05)
    M.add(bt, np.sin(PI2 * np.cumsum(np.linspace(300, 900, nn)) / SR) * dec(nn, 0.015), 0.08)
M.add(UNDER_T + 0.8, boom(2.0, 45, 28, 0.9, 0.5))
nn = ns(0.12)
ding = np.sin(PI2 * 1320 * T(nn)) * dec(nn, 0.05)
M.add(NOTIF_T, ding, 0.2)
M.add(NOTIF_T + 0.13, np.sin(PI2 * 1760 * T(nn)) * dec(nn, 0.05), 0.2)
wav = M.write(os.path.join(OUT, 'ep08_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'ep08_gensui.mp4'), loudness_boost_db=5)
