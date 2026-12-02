#!/usr/bin/env python3
"""白鳴アーカイブ #09「回覧板」 (≈55s, vertical).

No sender. A 1998 neighbourhood circular, read page by page on a flatbed
scanner: what to do if you are called. The last page is handwritten, in the
same hand as every tape label — and the scanner finds one page more than it fed.

usage: python3 episodes/ep09_kairanban.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib.common import (F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw, ImageFilter,  # noqa: E402,F401
                        Mixer, T, band, boom, dec, env, ns, smooth, text_c, to_np)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(909)

PW, PH = 600, 840
PX, PY = (W - PW) // 2, 250
INK = (28, 28, 34)
RED = (170, 20, 20)
HAND = (30, 34, 90)


def paper():
    r = np.random.default_rng(1)
    a = np.ones((PH, PW, 3), np.float32) * np.array([.93, .91, .85], np.float32)
    a *= (0.97 + 0.03 * r.random((PH, PW, 1)))
    yy = np.linspace(0, 1, PH)[:, None, None]
    a *= 1 - 0.06 * yy  # slight yellowing at the bottom
    return C.to_pil(a)


def vtext(d, x, y, s, size, fill=INK):
    d.text((x, y), s, font=F(GOTH, size), fill=fill)


def page1():
    im = paper()
    d = ImageDraw.Draw(im)
    d.rectangle([30, 30, 170, 120], outline=INK, width=4)
    vtext(d, 52, 44, "回覧", 56)
    vtext(d, 200, 50, "白鳴町 第三町内会", 30)
    vtext(d, 60, 170, "お盆期間中の", 46)
    vtext(d, 60, 230, "夜間のご注意について", 46)
    vtext(d, 60, 310, "平成10年8月10日", 26)
    vtext(d, 60, 350, "ご覧になりましたら確認印を押し", 26)
    vtext(d, 60, 384, "次のお宅へお回しください。", 26)
    names = ["青山", "石田", "上野", "遠藤", "岡田", "佐藤", "篠宮", "　"]
    for k, n in enumerate(names):
        x = 40 + (k % 4) * 132
        y = 500 + (k // 4) * 150
        d.rectangle([x, y, x + 120, y + 130], outline=INK, width=2)
        vtext(d, x + 30, y + 8, n, 30)
        if n.strip():  # red hanko
            d.ellipse([x + 28, y + 52, x + 92, y + 116], outline=RED, width=4)
            vtext(d, x + 44, y + 68, n[0], 30, RED)
    return to_np(im)


def page2():
    im = paper()
    d = ImageDraw.Draw(im)
    vtext(d, 50, 60, "八月十三日の夜について", 44)
    d.line([(50, 120), (550, 120)], fill=INK, width=3)
    body = ["午前二時を過ぎると、", "ご家族やお知り合いの声で、", "名前を呼ばれることが", "あります。"]
    for k, line in enumerate(body):
        vtext(d, 60, 170 + k * 62, line, 36)
    vtext(d, 60, 460, "決して返事を", 54, RED)
    vtext(d, 60, 530, "しないでください。", 54, RED)
    d.line([(60, 600), (520, 600)], fill=RED, width=4)
    vtext(d, 60, 680, "※声は、本当にその人のように聞こえます。", 24)
    return to_np(im)


def page3():
    im = paper()
    d = ImageDraw.Draw(im)
    vtext(d, 50, 60, "呼ばれてしまったときは", 44)
    d.line([(50, 120), (550, 120)], fill=INK, width=3)
    items = [("一、", ["必ず、別の人の名前で", "答えてください。", "自分の名前は名乗らないこと。"]),
             ("二、", ["緑の非常灯の下で、", "朝を待ってください。"]),
             ("三、", ["録音や録画を、", "ほかの人に見せないでください。"])]
    y = 170
    for head, lines in items:
        vtext(d, 50, y, head, 36)
        for line in lines:
            vtext(d, 110, y, line, 34)
            y += 54
        y += 40
    return to_np(im)


def handwriting(im, x, y, text, size, seed, step=None):
    """Jittered, slightly rotated characters in blue-black ink."""
    r = np.random.default_rng(seed)
    step = step or size * 0.95
    for ch in text:
        g = Image.new('L', (size * 2, size * 2), 0)
        ImageDraw.Draw(g).text((size * .4, size * .3), ch, font=F(GOTH, int(size * r.uniform(.9, 1.12))), fill=255)
        g = g.rotate(r.normal(0, 7), resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.7))
        im.paste(Image.new('RGB', g.size, HAND), (int(x + r.normal(0, 2)), int(y + r.normal(0, 4))), g)
        x += step


def page4():
    im = paper()
    d = ImageDraw.Draw(im)
    for yy in range(140, PH - 40, 60):
        d.line([(30, yy), (PW - 30, yy)], fill=(180, 190, 210), width=1)
    lines = ["これを見ている人の", "名前は、", "もう知っています"]
    for k, line in enumerate(lines):
        handwriting(im, 50, 200 + k * 120, line, 52, seed=40 + k)
    return to_np(im)


def labels_photo():
    """The 8 tape labels laid out on a table (subliminal)."""
    im = Image.new('RGB', (W, H), (40, 34, 30))
    d = ImageDraw.Draw(im)
    for k, ini in enumerate("KAESHITE"):
        x, y = 60 + (k % 2) * 320, 160 + (k // 2) * 250
        d.rectangle([x, y, x + 290, y + 200], fill=(26, 26, 28))
        d.rectangle([x + 20, y + 20, x + 270, y + 90], fill=(222, 214, 190))
        handwriting(im, x + 30, y + 30, f"提供 {ini}", 40, seed=100 + k, step=44)
    return to_np(im)


P = [page1(), page2(), page3(), page4()]
LABELS = labels_photo()

# ------------------------------------------------------------------ timeline
SCAN = 5.0     # carriage pass
HOLD = 4.2
T0 = 4.2
PAGES = []
t = T0
for k in range(4):
    PAGES.append((t, t + SCAN, t + SCAN + HOLD + (2.0 if k == 3 else 0)))
    t = PAGES[-1][2] + 0.5
STAIN_T = PAGES[3][1] + 1.0
EXTRA_T = t + 0.3          # the 5th page nobody fed
DIALOG_T = EXTRA_T + 4.2
END_T = DIALOG_T + 3.6
DUR = END_T
N = int(DUR * FPS)
SUBLIM = PAGES[3][1] + 3.0


def ui(im, t, page_no, total=4, progress=None, status="スキャン中"):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 190], fill=(46, 48, 54))
    d.text((30, 40), "ScanStation", font=F(GOTH, 30), fill=(220, 220, 225))
    d.text((30, 96), f"{status}…  {page_no}/{total} ページ", font=F(GOTH, 34), fill=(255, 255, 255))
    if progress is not None:
        d.rectangle([30, 150, W - 30, 166], fill=(80, 82, 90))
        d.rectangle([30, 150, 30 + (W - 60) * progress, 166], fill=(90, 170, 255))
    d.rectangle([0, 1120, W, H], fill=(46, 48, 54))
    for k in range(4):  # thumbnails of finished pages
        x = 40 + k * 110
        d.rectangle([x, 1150, x + 80, 1262], outline=(120, 120, 130), width=2)


def stain(a, t):
    """Water soaking through the paper from the bottom edge."""
    p = smooth((t - STAIN_T) / 6.0)
    if p <= 0:
        return a
    r = np.random.default_rng(7)
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    edge = PH - p * PH * 0.75 + 40 * np.sin(xx / 37 + r.random()) + 25 * np.sin(xx / 13)
    wet = np.clip((yy - edge) / 60, 0, 1)[..., None]
    for k in range(5):  # drops
        cx, cy = r.uniform(80, 520), r.uniform(80, 500)
        rr = 50 * smooth((t - STAIN_T - k * 0.9) / 2.0)
        wet = np.maximum(wet, np.clip((rr - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)) / 12, 0, 1)[..., None])
    return a * (1 - 0.35 * wet) - 0.05 * wet * (1 - a)


def scanner_view(page, t, t0, t1):
    a = np.zeros((H, W, 3), np.float32) + np.array([.08, .08, .09], np.float32)
    p = smooth((t - t0) / (t1 - t0))
    rows = int(PH * p)
    src = P[page] if page < 4 else EXTRA
    if page == 3:
        src = stain(src, t)
    a[PY:PY + rows, PX:PX + PW] = src[:rows]
    if p < 1:  # the light bar
        y = PY + rows
        for k in range(-30, 30):
            if 0 <= y + k < H:
                a[y + k, PX - 20:PX + PW + 20] += 0.5 * np.exp(-(k / 10) ** 2) * np.array([.8, .9, 1.0], np.float32)
    return a, p


def extra_page():
    """Page 5: a scan of something pressed against the glass."""
    a = np.zeros((PH, PW, 3), np.float32) + 0.03
    im = C.to_pil(a)
    from lib import ghost as yobi
    yobi.paste_face(im, PW / 2, PH * 0.45, 420, 600, 0.02, seed=99)
    d = ImageDraw.Draw(im)
    for k in range(60):  # wet hair flattened on the glass
        x0 = rng.uniform(0, PW)
        d.line([(x0, 0), (x0 + rng.normal(0, 60), PH * rng.uniform(.3, 1))], fill=(6, 6, 6), width=int(rng.uniform(2, 6)))
    return to_np(im.filter(ImageFilter.GaussianBlur(1.5))) * np.array([.9, .95, .9], np.float32)


EXTRA = extra_page()


def frame(fi):
    t = fi / FPS
    if t < T0:
        im = Image.new('RGB', (W, H), (0, 0, 0))
        d = ImageDraw.Draw(im)
        a = int(235 * smooth(t / 0.4) * (1 - smooth((t - T0 + 0.4) / 0.4)))
        c = (a, a, a)
        text_c(d, 460, "白鳴アーカイブ #09", F(PIX, 32), c)
        text_c(d, 510, "回覧板", F(GOTH, 64), c)
        text_c(d, 660, "当アーカイブの郵便受けに", F(GOTH, 32), c)
        text_c(d, 710, "投函されていたもの", F(GOTH, 32), c)
        text_c(d, 760, "差出人：なし", F(GOTH, 32), c)
        text_c(d, 960, "※イヤホン推奨・音量注意", F(GOTH, 30), c)
        return to_np(im)
    if SUBLIM <= t < SUBLIM + 2 / FPS:
        return LABELS
    for k, (t0, t1, t2) in enumerate(PAGES):
        if t0 <= t < t2 + 0.5:
            a, p = scanner_view(k, t, t0, t1)
            im = C.to_pil(a)
            ui(im, t, k + 1, progress=p, status="スキャン中" if p < 1 else "プレビュー")
            d = ImageDraw.Draw(im)
            for j in range(k + (1 if p >= 1 else 0)):  # finished thumbnails
                x = 40 + j * 110
                th = C.to_pil(P[j]).resize((76, 108))
                im.paste(th, (x + 2, 1152))
            if k == 3 and t > PAGES[3][1] + 0.5:  # it zooms into the handwriting by itself
                z = 1 + 0.5 * smooth((t - PAGES[3][1] - 0.5) / 3.0)
                arr = to_np(im)
                cy, cx = PY + 330, W // 2
                ys = np.clip(((np.arange(H) - cy) / z + cy).astype(int), 0, H - 1)
                xs = np.clip(((np.arange(W) - cx) / z + cx).astype(int), 0, W - 1)
                arr[200:1120] = arr[ys][:, xs][200:1120]
                return np.clip(arr + rng.normal(0, .015, arr.shape).astype(np.float32), 0, 1)
            return np.clip(to_np(im) + rng.normal(0, .012, (H, W, 3)).astype(np.float32), 0, 1)
    if t < DIALOG_T:  # nobody fed a 5th page
        a, p = scanner_view(4, t, EXTRA_T, EXTRA_T + 3.0)
        im = C.to_pil(a)
        ui(im, t, 5, progress=p, status="スキャン中")
        return np.clip(to_np(im) + rng.normal(0, .015, (H, W, 3)).astype(np.float32), 0, 1)
    a, _ = scanner_view(4, t, EXTRA_T, EXTRA_T + 3.0)
    im = C.to_pil(a * 0.5)
    ui(im, t, 5, status="完了")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([80, 520, W - 80, 800], 16, fill=(236, 236, 240))
    text_c(d, 560, "ページ数が一致しません", F(GOTH, 38), (20, 20, 20))
    text_c(d, 630, "給紙：4ページ", F(GOTH, 32), (60, 60, 60))
    text_c(d, 680, "読み取り：5ページ", F(GOTH, 32), (180, 20, 20))
    d.rounded_rectangle([W / 2 - 80, 735, W / 2 + 80, 785], 10, fill=(90, 170, 255))
    text_c(d, 742, "OK", F(GOTH, 30), (255, 255, 255))
    out = to_np(im)
    if t > END_T - 1.0:
        out *= 1 - smooth((t - END_T + 1.0) / 0.5)
    return out


# ------------------------------------------------------------------ audio
M = Mixer(DUR)
M.add(0.0, band(ns(DUR), 60, 400) * 0.008)                                    # room
motor = None
for k, (t0, t1, t2) in enumerate(PAGES + [(EXTRA_T, EXTRA_T + 3.0, DIALOG_T)]):
    n = int((t1 - t0) * SR)
    tt = T(n)
    whirr = (np.sin(PI2 * 220 * tt) * .4 + np.sin(PI2 * 440 * tt) * .2 + band(n, 400, 3000) * .3)
    steps = (np.sin(PI2 * 60 * tt) > 0.95).astype(np.float32) * band(n, 1000, 4000) * 0.4
    M.add(t0, (whirr * 0.05 + steps * 0.05) * env(n, 0.1, 0.1))
    nn = ns(0.9)
    M.add(t1, (np.sin(PI2 * 180 * T(nn)) * .5 + band(nn, 300, 2000) * .3) * env(nn, 0.05, 0.3) * 0.05)  # return
M.add(PAGES[3][1], boom(1.4, 50, 30, 0.6, 0.3))
r = np.random.default_rng(3)
for k in range(10):
    nn = ns(0.12)
    M.add(STAIN_T + k * 0.7 + r.uniform(0, .3), np.sin(PI2 * r.uniform(1800, 2500) * T(nn)) * dec(nn, 0.02), 0.05)
n = int((DIALOG_T - STAIN_T) * SR)
tt = T(n)
M.add(STAIN_T, (np.sin(PI2 * 41 * tt) + .7 * np.sin(PI2 * 43.1 * tt) + .3 * band(n, 60, 250)) *
      np.linspace(0, .12, n) * env(n, .5, .05))
M.add(EXTRA_T, boom(1.5, 60, 30, 0.6, 0.35))
nn = ns(0.25)
M.add(DIALOG_T, np.sin(PI2 * 880 * T(nn)) * dec(nn, 0.08), 0.15)                # error "pon"
M.add(DIALOG_T + 0.12, np.sin(PI2 * 660 * T(nn)) * dec(nn, 0.08), 0.15)
wav = M.write(os.path.join(OUT, 'ep09_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'ep09_kairanban.mp4'), loudness_boost_db=4)
