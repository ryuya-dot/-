#!/usr/bin/env python3
"""Profile pictures for the 白鳴アーカイブ accounts (1080x1080 PNG, three variants).

TikTok shows the picture as a circle, so everything important stays inside
the central circle. Also writes *_circle_preview.png to see it as displayed.

usage: python3 branding/icon.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import F, GOTH, PIX, Image, ImageDraw, ImageFilter  # noqa: E402
import numpy as np  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'out')
os.makedirs(OUT, exist_ok=True)
S = 1080
rng = np.random.default_rng(1)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)


def vhs_square(a, noise=0.05, scan=True):
    """A lighter, square version of the series' VHS look."""
    out = a.copy()
    out[..., 0] = np.roll(a[..., 0], 4, 1)
    out[..., 2] = np.roll(a[..., 2], -4, 1)
    out = out + rng.normal(0, noise, (S // 2, S // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    if scan:
        out[1::3] *= 0.85
    r = ((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / (S / 2) ** 2
    return np.clip(out * np.clip(1 - 0.35 * r, 0.3, 1)[..., None], 0, 1)


def centered(d, y, text, font, fill, **kw):
    bb = d.textbbox((0, 0), text, font=font, **{k: v for k, v in kw.items() if k == 'stroke_width'})
    d.text(((S - (bb[2] - bb[0])) / 2 - bb[0], y), text, font=font, fill=fill, **kw)


def icon_play(top="ホラー", bottom="再生中 ▶"):
    """A: the blue VHS screen every episode starts on, with the account name."""
    a = np.zeros((S, S, 3), np.float32) + np.array([15, 41, 178], np.float32) / 255
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    centered(d, 330, top, F(GOTH, 230), (255, 255, 255))
    centered(d, 640, bottom, F(GOTH, 120), (255, 255, 255))
    return vhs_square(C.to_np(im), 0.04)


def icon_play_plain():
    """A2: no name at all — works whatever the account is called."""
    a = np.zeros((S, S, 3), np.float32) + np.array([15, 41, 178], np.float32) / 255
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    d.polygon([(410, 260), (410, 640), (740, 450)], fill=(255, 255, 255))
    centered(d, 720, "PLAY", F(PIX, 130), (255, 255, 255))
    return vhs_square(C.to_np(im), 0.04)


def icon_face():
    """B: the drowned face, half hidden by wet hair."""
    im = Image.new('RGB', (S, S), (4, 4, 5))
    yobi.paste_face(im, S * 0.53, S * 0.52, 470, 680, -0.08, seed=9)
    d = ImageDraw.Draw(im)
    for k in range(150):  # hair hanging over the left half of the face
        x0 = rng.uniform(150, 560)
        drift = rng.normal(0, 25)
        pts = [(x0 + drift * f + 6 * np.sin(f * 5 + k), 60 + f * rng.uniform(700, 1000)) for f in np.linspace(0, 1, 14)]
        d.line(pts, fill=(62, 66, 63) if rng.random() < .15 else (6, 6, 6), width=int(rng.uniform(3, 9)))
    a = C.to_np(im.filter(ImageFilter.GaussianBlur(1.2)))
    a = a @ np.array([.3, .59, .11], np.float32)
    a = a[..., None] * np.array([.86, 1.0, .9], np.float32)  # same green-grey as the CCTV episodes
    return vhs_square(a, 0.06)


def icon_tape(label="ホラー再生中"):
    """C: a cassette with the handwritten label, as the tapes arrive."""
    im = Image.new('RGB', (S, S), (10, 10, 12))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([110, 260, 970, 820], 40, fill=(30, 30, 32), outline=(70, 70, 72), width=6)
    d.rectangle([170, 310, 910, 560], fill=(222, 214, 190))
    d.line([(200, 500), (880, 500)], fill=(180, 60, 60), width=4)
    r = np.random.default_rng(5)
    x = 540 - len(label) * 47
    for ch in label:  # handwritten, like every label in the series
        g = Image.new('L', (160, 160), 0)
        ImageDraw.Draw(g).text((20, 10), ch, font=F(GOTH, int(96 * r.uniform(.92, 1.08))), fill=255)
        g = g.rotate(r.normal(0, 6), resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.0))
        im.paste(Image.new('RGB', g.size, (30, 34, 90)), (int(x), int(340 + r.normal(0, 6))), g)
        x += 94
    d.text((215, 512), "録画  けさないで", font=F(GOTH, 34), fill=(130, 40, 40))
    for cx in (390, 690):
        d.ellipse([cx - 90, 610, cx + 90, 790], fill=(12, 12, 12), outline=(80, 80, 80), width=5)
        d.ellipse([cx - 30, 670, cx + 30, 730], fill=(44, 44, 44))
    return vhs_square(C.to_np(im), 0.035)


def circle_preview(a):
    m = (((xx - S / 2) ** 2 + (yy - S / 2) ** 2) <= (S / 2) ** 2)[..., None]
    out = np.where(m, a, np.ones_like(a))
    return C.to_pil(out).resize((360, 360), Image.LANCZOS)


for name, fn in (('icon_A_play', icon_play), ('icon_A2_play_plain', icon_play_plain), ('icon_B_face', icon_face),
                 ('icon_C_tape', icon_tape)):
    a = fn()
    C.to_pil(a).save(os.path.join(OUT, f'{name}.png'))
    circle_preview(a).save(os.path.join(OUT, f'{name}_circle_preview.png'))
    print('wrote', name)
