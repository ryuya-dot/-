"""High-impact thumbnails (YouTube 16:9 / TikTok & Shorts cover 9:16).

Design: yellow crayon background with orange speed lines, huge outlined title (line 1 black,
line 2 red), a big icon, a shocked character, and a red band with the series name.

Per-episode text comes from EPISODE["thumb"] = dict(text="45日で\\n1.5倍!?", icon=..., band=...);
if missing, the hook beat's text / icon is used.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import crayon
import layouts
import shapes as sh


def _hook_defaults(ep):
    beat = ep["beats"][0]
    a = beat.get("args", {})
    if "text" in a:
        return a["text"], a.get("icon_") or "question"
    if "a_label" in a:
        return f"{a['a_label']}\n{a['b_label']}", a.get("bb") or a.get("a")
    return ep.get("header_short", ""), "question"


def _outlined_text(img, xy, text, size, fill, anchor="mm", outline=(255, 255, 255), stroke=None, angle=0):
    """Very bold text: thick white outline, then the text thickened with its own colour."""
    f = crayon.font(size)
    stroke = stroke or max(6, size // 9)
    pad = stroke * 2 + 20
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    org = (pad - bb[0], pad - bb[1])
    d.text(org, text, font=f, fill=outline, stroke_width=stroke, stroke_fill=outline)
    d.text(org, text, font=f, fill=fill, stroke_width=max(2, size // 22), stroke_fill=fill)
    if angle:
        layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    # soft drop shadow
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    shadow.putalpha(layer.split()[3].point(lambda v: int(v * 0.35)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    ax = {"l": 0, "m": 0.5, "r": 1}[anchor[0]]
    ay = {"t": 0, "m": 0.5, "b": 1}[anchor[1]]
    x, y = int(xy[0] - layer.width * ax), int(xy[1] - layer.height * ay)
    img.alpha_composite(shadow, (x + 8, y + 10))
    img.alpha_composite(layer, (x, y))
    return layer.size


def _fit_size(lines, max_w, max_size):
    f = crayon.font(100)
    w = max(f.getlength(l) for l in lines) or 1
    return int(min(max_size, 100 * max_w / w * 0.92))


def make_thumbnail(ep, fmt, path):
    W, H = (1920, 1080) if fmt == "youtube" else (1080, 1920)
    crayon.set_size(W, H)
    th = ep.get("thumb", {})
    d_text, d_icon = _hook_defaults(ep)
    text = th.get("text", d_text)
    icon_spec = th.get("icon", d_icon)
    band = th.get("band", f"5歳でもわかる {ep.get('series', 'お金の歴史')} #{ep.get('number', '')}")
    lines = [l for l in text.split("\n") if l][:3]

    cv = crayon.Canvas()
    # yellow crayon background + speed lines from the icon
    cv.img[:] = cv.img * 0.15 + np.array([252, 214, 74], np.float32) / 255 * 0.85
    if fmt == "youtube":
        icx, icy, ih = W * 0.73, H * 0.46, H * 0.55
    else:
        icx, icy, ih = W * 0.5, H * 0.56, W * 0.62
    parts = []
    for k in range(28):
        a = k * 2 * math.pi / 28
        r0, r1 = ih * 0.62, math.hypot(W, H)
        parts.append(sh.Stroke([(icx + r0 * math.cos(a), icy + r0 * math.sin(a)),
                                (icx + r1 * math.cos(a), icy + r1 * math.sin(a))], "orange", 26 if k % 2 else 14,
                               opacity=0.55, amp=0.5))
    # white burst behind the icon
    burst = []
    for i in range(24):
        rr = ih * (0.62 if i % 2 == 0 else 0.5)
        a = i * math.pi / 12
        burst.append((icx + rr * math.cos(a), icy + rr * math.sin(a)))
    parts += sh.poly(burst, "black", "white", 9)
    parts += layouts.icon(icon_spec, icx, icy, ih * 0.75)
    # shocked character in the corner (skip when the main icon is already a person)
    name = icon_spec if isinstance(icon_spec, str) else icon_spec[0]
    if name not in ("person", "newton"):
        if fmt == "youtube":
            parts += layouts.icon(("person", dict(mood="shock", arms="head", shirt="blue")), W * 0.955, H * 0.70, H * 0.36)
        else:
            parts += layouts.icon(("person", dict(mood="shock", arms="head", shirt="blue")), W * 0.84, H * 0.75, W * 0.36)
    for p in parts:
        p.render(cv, 1.0, 0)
    img = cv.to_image().convert("RGBA")

    # title
    if fmt == "youtube":
        size = _fit_size(lines, W * 0.48, 260)
        x, y0 = W * 0.27, H * 0.44 - (len(lines) - 1) * size * 0.6
        step = size * 1.18
    else:
        size = _fit_size(lines, W * 0.92, 230)
        x, y0 = W * 0.5, H * 0.17
        step = size * 1.18
    for i, l in enumerate(lines):
        col = (40, 38, 48, 255) if (i == 0 and len(lines) > 1) else (214, 38, 38, 255)
        _outlined_text(img, (x, y0 + i * step), l, size, col, angle=3 if i % 2 == 0 else -2)

    # red band with the series name
    d = ImageDraw.Draw(img)
    if fmt == "youtube":
        by0, by1 = H - 150, H - 40
    else:
        by0, by1 = H * 0.86, H * 0.86 + 120
    d.polygon([(0, by0 + 12), (W, by0 - 8), (W, by1), (0, by1 + 10)], fill=(214, 46, 40, 255))
    _outlined_text(img, (W / 2, (by0 + by1) / 2 + 2), band, int((by1 - by0) * 0.55), (255, 255, 255, 255),
                   outline=(120, 20, 20), stroke=6)
    img.convert("RGB").save(path)
    return path


if __name__ == "__main__":
    import argparse
    import importlib.util
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--format", default="both")
    ap.add_argument("-o", "--outdir", default="out")
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("ep", a.episode)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    fmts = ["youtube", "tiktok"] if a.format == "both" else [a.format]
    suffix = {"youtube": "long", "tiktok": "short"}
    for fmt in fmts:
        p = f"{a.outdir}/{m.EPISODE['slug']}_{suffix[fmt]}_thumb.png"
        print(make_thumbnail(m.EPISODE, fmt, p))
