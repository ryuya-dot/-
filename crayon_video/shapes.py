"""A small library of crayon doodles. Each returns a list of Stroke/Text parts."""
import math

import numpy as np

from crayon import Stroke, Text, ellipse


def line(x1, y1, x2, y2, color="black", width=9):
    return [Stroke([(x1, y1), (x2, y2)], color, width)]


def arrow(x1, y1, x2, y2, color="black", width=10, head=34):
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - head * math.cos(a - 0.5), y2 - head * math.sin(a - 0.5))
    h2 = (x2 - head * math.cos(a + 0.5), y2 - head * math.sin(a + 0.5))
    return [Stroke([(x1, y1), (x2, y2)], color, width),
            Stroke([h1, (x2, y2), h2], color, width)]


def circle(cx, cy, r, color="black", fill=None, width=9, seed=0):
    parts = []
    if fill:
        parts.append(Stroke(ellipse(cx, cy, r, n=48, sweep=2 * math.pi, seed=seed)[:-1], fill, fill=True))
    if color:
        parts.append(Stroke(ellipse(cx, cy, r * 1.02, seed=seed + 1), color, width))
    return parts


def rect(x, y, w, h, color="black", fill=None, width=9):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    parts = []
    if fill:
        parts.append(Stroke(pts, fill, fill=True))
    if color:
        parts.append(Stroke(pts, color, width, closed=True))
    return parts


def poly(pts, color="black", fill=None, width=9):
    parts = []
    if fill:
        parts.append(Stroke(pts, fill, fill=True))
    if color:
        parts.append(Stroke(pts, color, width, closed=True))
    return parts


def underline(x, y, w, color="red", width=10):
    return [Stroke([(x, y), (x + w * 0.5, y + 6), (x + w, y - 4)], color, width)]


def scribble_circle(cx, cy, rx, ry, color="red", width=9):
    return [Stroke(ellipse(cx, cy, rx, ry, sweep=2 * math.pi * 1.15, seed=3), color, width)]


def sparkle(x, y, s=1.0, color="yellow"):
    r = 28 * s
    return [Stroke([(x - r, y), (x + r, y)], color, 8),
            Stroke([(x, y - r), (x, y + r)], color, 8),
            Stroke([(x - r * .55, y - r * .55), (x + r * .55, y + r * .55)], color, 6),
            Stroke([(x - r * .55, y + r * .55), (x + r * .55, y - r * .55)], color, 6)]


def tulip(x, y, s=1.0, color="red", striped=False, stem=True):
    """x, y = bottom of stem."""
    parts = []
    top = y - 260 * s
    if stem:
        parts += [Stroke([(x, y), (x - 6 * s, y - 120 * s), (x, top + 40 * s)], "green", 11 * s)]
        leaf_l = [(x - 4 * s, y - 20 * s), (x - 90 * s, y - 120 * s), (x - 70 * s, y - 190 * s), (x - 10 * s, y - 80 * s)]
        leaf_r = [(x + 2 * s, y - 40 * s), (x + 80 * s, y - 110 * s), (x + 60 * s, y - 170 * s), (x + 8 * s, y - 90 * s)]
        parts += poly(leaf_l, "green", "lime", 8 * s) + poly(leaf_r, "green", "lime", 8 * s)
    cup = [(x - 70 * s, top - 90 * s), (x - 35 * s, top - 40 * s), (x, top - 105 * s), (x + 35 * s, top - 40 * s),
           (x + 70 * s, top - 90 * s), (x + 62 * s, top - 5 * s), (x, top + 45 * s), (x - 62 * s, top - 5 * s)]
    parts += poly(cup, "black", color, 9 * s)
    if striped:
        for dx in (-38, 0, 38):
            parts.append(Stroke([(x + dx * s, top - 70 * s + abs(dx) * 0.4 * s), (x + dx * 0.8 * s, top + 20 * s)],
                                "white", 10 * s))
    return parts


def coin(x, y, r=50, label="¥"):
    return (circle(x, y, r, "brown", "yellow", 8, seed=int(x)) +
            [Stroke(ellipse(x, y, r * 0.72, seed=int(y)), "orange", 5)] +
            [Text(x, y + 2, label, int(r * 1.1), "brown")])


def coin_pile(x, y, n=6, r=42):
    parts = []
    for i in range(n):
        cx = x + ((i % 3) - 1) * r * 1.5 + (i // 3) * r * 0.75
        cy = y - (i // 3) * r * 1.1
        parts += coin(cx, cy, r)
    return parts


def money_bag(x, y, s=1.0, label="¥"):
    """x, y = bottom centre."""
    body = [(x - 95 * s, y - 20 * s), (x - 105 * s, y - 120 * s), (x - 50 * s, y - 190 * s), (x - 30 * s, y - 215 * s),
            (x + 30 * s, y - 215 * s), (x + 50 * s, y - 190 * s), (x + 105 * s, y - 120 * s), (x + 95 * s, y - 20 * s)]
    ears = [(x - 30 * s, y - 215 * s), (x - 55 * s, y - 265 * s), (x, y - 240 * s), (x + 55 * s, y - 265 * s),
            (x + 30 * s, y - 215 * s)]
    return (poly(body, "brown", "tan", 9 * s) + poly(ears, "brown", "tan", 8 * s) +
            [Stroke([(x - 40 * s, y - 212 * s), (x + 40 * s, y - 212 * s)], "brown", 10 * s),
             Text(x, y - 100 * s, label, int(100 * s), "brown")])


def house(x, y, s=1.0, wall="tan", roof="red"):
    """x, y = bottom-left."""
    w, h = 300 * s, 200 * s
    parts = rect(x, y - h, w, h, "black", wall, 9 * s)
    parts += poly([(x - 30 * s, y - h), (x + w / 2, y - h - 150 * s), (x + w + 30 * s, y - h)], "black", roof, 9 * s)
    parts += rect(x + w * 0.4, y - 110 * s, 60 * s, 110 * s, "black", "brown", 7 * s)
    parts += rect(x + 30 * s, y - 160 * s, 70 * s, 60 * s, "black", "sky", 7 * s)
    parts += rect(x + w - 100 * s, y - 160 * s, 70 * s, 60 * s, "black", "sky", 7 * s)
    return parts


def person(x, y, s=1.0, shirt="blue", mood="smile", arms="down", hat=None):
    """x, y = feet."""
    hy = y - 300 * s
    parts = circle(x, hy, 52 * s, "black", "white", 8 * s, seed=int(x) % 97)
    # eyes
    parts += [Stroke([(x - 18 * s, hy - 12 * s), (x - 18 * s, hy - 2 * s)], "black", 9 * s),
              Stroke([(x + 18 * s, hy - 12 * s), (x + 18 * s, hy - 2 * s)], "black", 9 * s)]
    if mood == "smile":
        parts.append(Stroke(ellipse(x, hy + 12 * s, 24 * s, 16 * s, start=0.3, sweep=2.5, n=16), "black", 7 * s))
    elif mood == "sad":
        parts.append(Stroke(ellipse(x, hy + 34 * s, 22 * s, 14 * s, start=math.pi + 0.4, sweep=2.3, n=16), "black", 7 * s))
        parts.append(Stroke([(x + 34 * s, hy - 4 * s), (x + 36 * s, hy + 18 * s)], "sky", 9 * s))  # tear
    elif mood == "shock":
        parts += circle(x, hy + 24 * s, 12 * s, "black", None, 7 * s)
    elif mood == "greedy":
        parts.append(Stroke(ellipse(x, hy + 10 * s, 28 * s, 20 * s, start=0.1, sweep=2.9, n=16), "black", 8 * s))
        parts += [Text(x - 19 * s, hy - 8 * s, "¥", int(30 * s), "orange"), Text(x + 19 * s, hy - 8 * s, "¥", int(30 * s), "orange")]
    if hat == "top":
        parts += rect(x - 40 * s, hy - 150 * s, 80 * s, 100 * s, "black", "black", 7 * s)
        parts += line(x - 70 * s, hy - 48 * s, x + 70 * s, hy - 48 * s, "black", 12 * s)
    body = [(x - 55 * s, y - 120 * s), (x - 40 * s, hy + 55 * s), (x + 40 * s, hy + 55 * s), (x + 55 * s, y - 120 * s)]
    parts += poly(body, "black", shirt, 8 * s)
    sy = hy + 85 * s
    if arms == "up":
        parts += [Stroke([(x - 42 * s, sy), (x - 100 * s, sy - 50 * s), (x - 120 * s, sy - 120 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 100 * s, sy - 50 * s), (x + 120 * s, sy - 120 * s)], "black", 9 * s)]
    elif arms == "hold":
        parts += [Stroke([(x - 42 * s, sy), (x - 80 * s, sy + 50 * s), (x - 20 * s, sy + 70 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 80 * s, sy + 50 * s), (x + 20 * s, sy + 70 * s)], "black", 9 * s)]
    elif arms == "head":
        parts += [Stroke([(x - 42 * s, sy), (x - 95 * s, sy - 40 * s), (x - 50 * s, hy - 30 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 95 * s, sy - 40 * s), (x + 50 * s, hy - 30 * s)], "black", 9 * s)]
    else:
        parts += [Stroke([(x - 42 * s, sy), (x - 80 * s, sy + 60 * s), (x - 85 * s, y - 120 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 80 * s, sy + 60 * s), (x + 85 * s, y - 120 * s)], "black", 9 * s)]
    parts += [Stroke([(x - 25 * s, y - 120 * s), (x - 35 * s, y)], "black", 10 * s),
              Stroke([(x + 25 * s, y - 120 * s), (x + 35 * s, y)], "black", 10 * s)]
    return parts


def ship(x, y, s=1.0):
    """x, y = waterline centre."""
    hull = [(x - 200 * s, y - 60 * s), (x + 220 * s, y - 60 * s), (x + 150 * s, y + 20 * s), (x - 160 * s, y + 20 * s)]
    parts = poly(hull, "black", "brown", 9 * s)
    parts += line(x, y - 60 * s, x, y - 330 * s, "black", 10 * s)
    parts += poly([(x + 8 * s, y - 320 * s), (x + 160 * s, y - 120 * s), (x + 8 * s, y - 100 * s)], "black", "white", 8 * s)
    parts += poly([(x - 8 * s, y - 290 * s), (x - 150 * s, y - 110 * s), (x - 8 * s, y - 100 * s)], "black", "white", 8 * s)
    parts += [Stroke([(x, y - 330 * s), (x + 60 * s, y - 315 * s), (x, y - 300 * s)], "red", 8 * s)]
    wave = [(x - 320 * s + i * 20 * s, y + 40 * s + 10 * s * math.sin(i * 1.2)) for i in range(33)]
    parts.append(Stroke(wave, "blue", 9 * s))
    return parts


def windmill(x, y, s=1.0):
    """x, y = bottom centre."""
    tower = [(x - 70 * s, y), (x - 40 * s, y - 260 * s), (x + 40 * s, y - 260 * s), (x + 70 * s, y)]
    parts = poly(tower, "black", "tan", 8 * s)
    parts += rect(x - 20 * s, y - 70 * s, 40 * s, 70 * s, "black", "brown", 6 * s)
    hx, hy = x, y - 250 * s
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ex, ey = hx + 190 * s * math.cos(a), hy + 190 * s * math.sin(a)
        px, py = -math.sin(a) * 30 * s, math.cos(a) * 30 * s
        parts += poly([(hx, hy), (ex, ey), (ex + px, ey + py), (hx + px * 0.3, hy + py * 0.3)], "black", "white", 6 * s)
    parts += circle(hx, hy, 14 * s, "black", "black", 6 * s)
    return parts


def dutch_flag(x, y, w=210, h=140):
    return (rect(x, y, w, h / 3, None, "red") + rect(x, y + h / 3, w, h / 3, None, "white") +
            rect(x, y + 2 * h / 3, w, h / 3, None, "blue") + rect(x, y, w, h, "black", None, 7) +
            line(x, y, x, y + h + 140, "brown", 10))


def contract(x, y, s=1.0, title="約束"):
    """x, y = top-left."""
    w, h = 240 * s, 300 * s
    parts = rect(x, y, w, h, "black", None, 8 * s)
    parts.append(Text(x + w / 2, y + 50 * s, title, int(54 * s), "black"))
    for i in range(4):
        yy = y + (110 + i * 38) * s
        parts.append(Stroke([(x + 30 * s, yy), (x + w - 30 * s - (i == 3) * 70 * s, yy)], "gray", 6 * s))
    sig = [(x + 110 * s + i * 9 * s, y + h - 40 * s + 14 * s * math.sin(i * 1.4)) for i in range(12)]
    parts.append(Stroke(sig, "blue", 6 * s))
    return parts


def chart(x, y, w, h, values, color="green", axes=True, width=12):
    """x, y = bottom-left of plot area. values in 0..1."""
    parts = []
    if axes:
        parts += [Stroke([(x, y - h - 20), (x, y), (x + w + 20, y)], "black", 9)]
    n = len(values)
    pts = [(x + 20 + (w - 40) * i / (n - 1), y - 20 - (h - 40) * v) for i, v in enumerate(values)]
    parts.append(Stroke(pts, color, width, amp=1.2))
    return parts


def chart_points(x, y, w, h, values):
    n = len(values)
    return [(x + 20 + (w - 40) * i / (n - 1), y - 20 - (h - 40) * v) for i, v in enumerate(values)]


def equals(x, y, s=1.0, color="black"):
    return [Stroke([(x - 40 * s, y - 15 * s), (x + 40 * s, y - 15 * s)], color, 11 * s),
            Stroke([(x - 40 * s, y + 15 * s), (x + 40 * s, y + 15 * s)], color, 11 * s)]


def question(x, y, size=140, color="red"):
    return [Text(x, y, "？", size, color)]


def burst(x, y, r=150, color="red", fill="yellow"):
    pts = []
    for i in range(16):
        rr = r if i % 2 == 0 else r * 0.62
        a = i * math.pi / 8
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return poly(pts, color, fill, 8)


def crack(x, y, h=300, color="black"):
    pts = [(x, y)]
    for i in range(1, 8):
        pts.append((x + (25 if i % 2 else -25), y + h * i / 7))
    return [Stroke(pts, color, 10)]
