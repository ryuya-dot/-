#!/usr/bin/env python3
"""白鳴アーカイブ #04「定点カメラ」 (≈48s, vertical).

A convenience store's 4-split CCTV. A voice from the back calls the clerk; he
answers and walks into the back room. After that, with every power cut, a tall
shadow is one step closer to the camera — until the recorder switches to
"CAM 5", which the store never had.

usage: python3 episodes/ep04_teiten.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw,  # noqa: E402,F401
                        ImageFilter, Mixer, T, band, boom, dec, env, ns, osd, phone, room, smooth,
                        solid, text_c, to_np, tts, vhs, whisperize)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(404)

CW, CH = 720, 540          # one camera at full size
SCR_Y = 300                # screen top on the vertical frame
TINT = np.array([.80, 1.0, .86], np.float32)

# ------------------------------------------------------------------ timeline
DOOR_T = 5.6               # automatic door opens by itself
IRASSHAI_T = 7.0
CALL_T = 9.4               # "さとうくーん" from the back
HAI_T = 11.3
WALK2 = (12.0, 13.4)       # clerk leaves CAM2
WALK1 = (13.6, 17.4)       # clerk walks down CAM1 to the back door
BACKDOOR_T = 17.2
OUTAGES = [18.6, 22.0, 25.2, 28.2, 31.0]   # each lasts OUT_LEN
OUT_LEN = 0.45
CAM5_T = 33.4
NOTE_T = 35.0
LEAN = (35.5, 41.5)
WHISPER_T = 41.0
TURN_T = 42.0
STOP_T = 43.4
DUR = STOP_T + 1.8
N = int(DUR * FPS)


def stage(t):
    """How many outages have happened (0..5)."""
    return sum(1 for o in OUTAGES if t >= o + OUT_LEN)


def in_outage(t):
    return any(o <= t < o + OUT_LEN for o in OUTAGES)


# ------------------------------------------------------------------ drawing helpers
def figure(d, cx, feet, h, fill, lean=0.0, arms=True, w=0.22):
    """Screen-space silhouette. h = full height in px, feet = y of the feet."""
    def P(x, y):  # x: -0.5..0.5 of height units, y: 0 (feet) .. 1 (head top)
        return (cx + x * h, feet - y * h)
    body = [(-.05, 0), (-.08, .45), (-w / 2 - .01, .72), (-w / 2, .82), (w / 2, .82), (w / 2 + .01, .72),
            (.08, .45), (.05, 0), (.015, 0), (0, .4), (-.015, 0)]
    d.polygon([P(*p) for p in body], fill=fill)
    if arms:
        for sg in (-1, 1):
            d.polygon([P(sg * (w / 2), .81), P(sg * (w / 2 + .04), .78), P(sg * (w / 2 + .05), .40),
                       P(sg * (w / 2 + .03), .30), P(sg * (w / 2 - .01), .40), P(sg * (w / 2 - .02), .74)], fill=fill)
    hx = lean
    d.polygon([P(-.025, .8), P(.025, .8), P(.03 + hx, .88), P(-.015 + hx, .88)], fill=fill)
    x0, y0 = P(hx - .065, 1.0)
    x1, y1 = P(hx + .065, .84)
    d.ellipse([x0, y0, x1, y1], fill=fill)
    return P(hx - .025, .93), P(hx + .025, .93)


def glow_eyes(img, pts, r, a=0.9):
    m = Image.new('L', (img.shape[1], img.shape[0]), 0)
    dm = ImageDraw.Draw(m)
    for (x, y) in pts:
        dm.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(max(1, r * 0.6)))).astype(np.float32)[..., None] / 255
    return img + m * a


def cctv(im, dark=False):
    """PIL RGB camera plate → CCTV-looking float image (mono, green-ish, soft)."""
    a = to_np(im.filter(ImageFilter.GaussianBlur(1.1)))
    lum = a @ np.array([.3, .59, .11], np.float32)
    lum = np.clip((lum - 0.04) * 1.15, 0, 1) ** 0.95
    out = lum[..., None] * TINT
    return out * (0.35 if dark else 1.0)


# ------------------------------------------------------------------ CAM1: aisle to the back door
VP1 = (360, 190)
FL1 = 360


def p1(x, y, z):
    return (VP1[0] + FL1 * x / z, VP1[1] - FL1 * y / z)


def cam1(clerk=None, fig=None, door_open=False, tw=0):
    im = Image.new('RGB', (CW, CH), (40, 40, 40))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(11)  # same shelves in every cached variant
    Z0, ZB, HW, FLR, CEIL = 0.9, 6.0, 1.6, -0.9, 0.8
    d.polygon([p1(-HW, FLR, Z0), p1(HW, FLR, Z0), p1(HW, FLR, ZB), p1(-HW, FLR, ZB)], fill=(150, 150, 145))
    for k in range(1, 12):
        z = Z0 + (ZB - Z0) * (k / 12) ** 1.6
        d.line([p1(-HW, FLR, z), p1(HW, FLR, z)], fill=(120, 120, 116), width=1)
    d.polygon([p1(-HW, CEIL, Z0), p1(HW, CEIL, Z0), p1(HW, CEIL, ZB), p1(-HW, CEIL, ZB)], fill=(110, 110, 108))
    for z in (1.6, 3.0, 4.6):
        d.polygon([p1(-.15, CEIL, z), p1(.15, CEIL, z), p1(.15, CEIL, z + .5), p1(-.15, CEIL, z + .5)], fill=(250, 250, 245))
    for sg in (-1, 1):  # shelves
        x = sg * HW
        d.polygon([p1(x, FLR, Z0), p1(x, .45, Z0), p1(x, .45, ZB - .4), p1(x, FLR, ZB - .4)], fill=(90, 90, 88))
        for sh in np.linspace(FLR + .1, .4, 6):
            d.line([p1(x, sh, Z0), p1(x, sh, ZB - .4)], fill=(60, 60, 58), width=2)
            zz = Z0
            while zz < ZB - .6:
                dz = rng.uniform(.08, .25)
                c = int(rng.uniform(90, 210))
                d.polygon([p1(x, sh, zz), p1(x, sh + .1, zz), p1(x, sh + .1, zz + dz), p1(x, sh, zz + dz)],
                          fill=(c, c, c))
                zz += dz + .02
    d.polygon([p1(-HW, FLR, ZB), p1(HW, FLR, ZB), p1(HW, CEIL, ZB), p1(-HW, CEIL, ZB)], fill=(120, 120, 118))
    door = [p1(-.32, FLR, ZB), p1(.32, FLR, ZB), p1(.32, .55, ZB), p1(-.32, .55, ZB)]
    d.polygon(door, fill=(8, 8, 8) if door_open else (75, 75, 72))
    if not door_open:
        d.text(p1(-.22, .2, ZB), "STAFF", font=F(PIX, 16), fill=(200, 200, 200))
    d.polygon([p1(-.18, .62, ZB), p1(.18, .62, ZB), p1(.18, .74, ZB), p1(-.18, .74, ZB)], fill=(60, 255, 120))
    if clerk is not None:  # z
        z = clerk
        x0, y0 = p1(0.15, FLR, z)
        figure(d, x0, y0, FL1 * 1.65 / z, (175, 175, 170), arms=True)
    if fig is not None:
        z = fig
        yobi.footprints(d, lambda x, zz: p1(x, FLR, zz), 5.9, z + .3, seed=3)
        x0, y0 = p1(-0.05, FLR, z)
        eyes, er = yobi.ghost(im, x0, y0, FL1 * 2.1 / z, tilt=.6 if tw else -.45,
                              face='none' if z > 4 else 'peek', hair_len=.55, seed=int(z * 10) + tw)
        return im, eyes, er
    return im, None, 0


# ------------------------------------------------------------------ CAM2: register, from above
def cam2(clerk_x=None, fig=None, tw=0):
    im = Image.new('RGB', (CW, CH), (95, 95, 92))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(12)
    for r_ in range(5):  # cigarette shelf on the back wall
        for c_ in range(16):
            v = int(rng.uniform(110, 220))
            d.rectangle([30 + c_ * 42, 20 + r_ * 38, 66 + c_ * 42, 50 + r_ * 38], fill=(v, v, v))
    d.rectangle([0, 210, CW, 230], fill=(70, 70, 68))
    eyes, er = None, 0
    if clerk_x is not None:
        figure(d, clerk_x, 640, 560, (185, 185, 180))
        d.ellipse([clerk_x - 36, 85, clerk_x + 36, 170], fill=(60, 60, 58))  # hair, seen from above
    if fig == 'behind':
        eyes, er = yobi.ghost(im, 380, 790, 720, tilt=-.2 if tw else .95, face='full', hair_len=.5, seed=40 + tw)
    d.polygon([(0, 360), (CW, 360), (CW, CH), (0, CH)], fill=(200, 200, 196))        # counter top
    d.rectangle([0, 340, CW, 362], fill=(150, 150, 146))
    d.rectangle([70, 250, 250, 380], fill=(60, 60, 60))                               # register
    d.rectangle([90, 265, 230, 320], fill=(120, 150, 130))
    d.rectangle([470, 400, 650, 500], fill=(170, 170, 165))                           # bag stand
    if fig == 'under':  # right under the lens, looking up, hair spread around it
        eyes, er = yobi.face_up(im, 360 + (14 if tw else 0), 240, 300, seed=50 + tw)
        yobi.lens_drops(im, 8, seed=7)
    return im, eyes, er


# ------------------------------------------------------------------ CAM3: entrance
def cam3(open_amt=0.0):
    im = Image.new('RGB', (CW, CH), (105, 105, 100))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(13)
    d.polygon([(0, 380), (CW, 380), (CW, CH), (0, CH)], fill=(150, 150, 146))
    d.rectangle([170, 60, 550, 385], fill=(18, 18, 20))                               # outside: night
    d.ellipse([440, 120, 470, 150], fill=(230, 230, 210))                             # street lamp
    d.polygon([(380, 385), (550, 385), (550, 300), (430, 300)], fill=(30, 30, 30))    # parking lot
    sh = int(open_amt * 175)
    for (x0, x1, dirn) in ((175, 360, -1), (360, 545, 1)):
        xa, xb = x0 + dirn * sh, x1 + dirn * sh
        d.rectangle([xa, 65, xb, 380], outline=(170, 170, 165), width=6)
        d.line([(xa + 10, 80), (xa + 60, 200)], fill=(70, 70, 70), width=3)
    d.rectangle([150, 40, 570, 64], fill=(120, 120, 118))
    d.rectangle([20, 160, 140, 470], fill=(80, 80, 78))                               # magazine rack
    for k in range(6):
        v = int(rng.uniform(140, 230))
        d.rectangle([28, 170 + k * 48, 132, 205 + k * 48], fill=(v, v, v))
    d.rectangle([590, 140, 700, 500], fill=(85, 85, 83))                              # ATM
    d.rectangle([608, 170, 682, 250], fill=(150, 170, 160))
    return im


# ------------------------------------------------------------------ CAM4: drinks
def cam4(fig=False, tw=0):
    im = Image.new('RGB', (CW, CH), (100, 100, 97))
    d = ImageDraw.Draw(im)
    vp = (600, 170)
    d.polygon([(0, CH), (0, 420), (vp[0], 260), (CW, 270), (CW, CH)], fill=(150, 150, 146))
    for k in range(6):  # fridge doors on the left wall, glowing
        x0 = 0 + k * 100 * (0.82 ** k)
        x1 = x0 + 100 * (0.82 ** k) - 6
        f0 = 1 - x0 / vp[0]
        f1 = 1 - x1 / vp[0]
        top0, bot0 = vp[1] - 160 * f0 * 1.0, vp[1] + 290 * f0
        top1, bot1 = vp[1] - 160 * f1 * 1.0, vp[1] + 290 * f1
        d.polygon([(x0, top0), (x1, top1), (x1, bot1), (x0, bot0)], fill=(225, 225, 220))
        for s_ in range(1, 6):
            yy0 = top0 + (bot0 - top0) * s_ / 6
            yy1 = top1 + (bot1 - top1) * s_ / 6
            d.line([(x0, yy0), (x1, yy1)], fill=(120, 120, 118), width=2)
    d.polygon([(CW, 60), (CW, 470), (650, 300), (650, 150)], fill=(85, 85, 82))       # right shelf end
    eyes, er = None, 0
    if fig:
        eyes, er = yobi.ghost(im, 470, 820, 780, tilt=.5 if tw else -.7, face='peek', hair_len=.55, seed=30 + tw)
    return im, eyes, er


# ------------------------------------------------------------------ CAM5: someone's room
def cam5_plate():
    im = Image.new('RGB', (CW, CH), (42, 42, 44))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 360, CW, CH], fill=(34, 30, 27))                                  # desk
    d.rectangle([215, 170, 505, 365], fill=(30, 30, 30))                              # monitor bezel
    return im


MON = (230, 182, 490, 352)  # monitor screen box inside CAM5


def underwater():
    a = np.zeros((CH, CW, 3), np.float32)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    a[...] = (np.array([.02, .12, .14]) * (1 - yy / CH)[..., None] * 2.2)
    surf = 60 + 14 * np.sin(xx / 37) + 8 * np.sin(xx / 13 + 1)
    a[yy < surf] = np.array([.55, .75, .78])
    rays = np.clip(np.sin(xx / 25 + yy / 90) * 0.5 + 0.5, 0, 1) ** 8 * (1 - yy / CH)
    a += rays[..., None] * np.array([.2, .35, .35])
    for x in (180, 420, 560):  # roofs of the drowned houses, from below
        a[(yy > 300) & (np.abs(xx - x) < 160 - (yy - 300) * 0.0) & (yy < 300 + (160 - np.abs(xx - x)) * 0.5)] *= 0.25
    return np.clip(a, 0, 1)


UNDER = underwater()

# ------------------------------------------------------------------ cell cache
_cache = {}


def cell(cam, key, builder):
    k = (cam, key)
    if k not in _cache:
        out = builder()
        if isinstance(out, tuple):
            im, eyes, er = out
            img = cctv(im)
            if eyes:
                img = glow_eyes(img, eyes, max(2, er * 2), 0.45)
        else:
            img = cctv(out)
        _cache[k] = img
    return _cache[k]


def clerk_z(t):
    if t < WALK1[0]:
        return None
    if t >= BACKDOOR_T + 0.3:
        return None
    p = smooth((t - WALK1[0]) / (WALK1[1] - WALK1[0]))
    return round(1.3 + p * (6.0 - 0.15 - 1.3), 2)


def twitch(t):
    """It holds still, then snaps its head for 3 frames roughly every 1.3s."""
    return 1 if int(round(t * FPS)) % 31 < 3 else 0


def cells_at(t):
    s = stage(t)
    tw = twitch(t)
    # CAM1
    if s == 0:
        z = clerk_z(t)
        zq = None if z is None else round(z * 10) / 10
        c1 = cell(1, ('clerk', zq, t >= BACKDOOR_T), lambda: cam1(clerk=zq, door_open=t >= BACKDOOR_T))
    elif s == 1:
        c1 = cell(1, ('fig_door', tw), lambda: cam1(fig=5.75, door_open=True, tw=tw))
    elif s == 2:
        c1 = cell(1, ('fig_mid', tw), lambda: cam1(fig=3.0, door_open=True, tw=tw))
    else:
        c1 = cell(1, 'empty_open', lambda: cam1(door_open=True))
    # CAM2
    if t < WALK2[0]:
        c2 = cell(2, 'clerk', lambda: cam2(clerk_x=360))
    elif t < WALK2[1] and s == 0:
        x = int(360 + 520 * smooth((t - WALK2[0]) / (WALK2[1] - WALK2[0])) // 8 * 8)
        c2 = cell(2, ('walk', x), lambda: cam2(clerk_x=x))
    elif s == 4:
        c2 = cell(2, ('behind', tw), lambda: cam2(fig='behind', tw=tw))
    elif s >= 5:
        c2 = cell(2, ('under', tw), lambda: cam2(fig='under', tw=tw))
    else:
        c2 = cell(2, 'empty', lambda: cam2())
    # CAM3
    if DOOR_T <= t < DOOR_T + 3.0:
        o = smooth((t - DOOR_T) / 0.7) * (1 - smooth((t - DOOR_T - 2.2) / 0.7))
        oq = round(o * 12) / 12
        c3 = cell(3, ('door', oq), lambda: cam3(oq))
    else:
        c3 = cell(3, 'closed', lambda: cam3(0.0))
    # CAM4
    c4 = cell(4, ('fig', tw), lambda: cam4(True, tw)) if s == 3 else cell(4, 'empty', lambda: cam4(False))
    return [c1, c2, c3, c4]


def downscale(img):
    return img.reshape(CH // 2, 2, CW // 2, 2, 3).mean((1, 3))


LABELS = ["CAM1 奥", "CAM2 レジ", "CAM3 入口", "CAM4 飲料"]


def quad(t):
    q = np.zeros((CH, CW, 3), np.float32)
    if in_outage(t):
        return q
    cs = cells_at(t)
    for i, c in enumerate(cs):
        y, x = (i // 2) * (CH // 2), (i % 2) * (CW // 2)
        q[y:y + CH // 2, x:x + CW // 2] = downscale(c)
    # brief flicker right after power comes back
    for o in OUTAGES:
        if 0 <= t - (o + OUT_LEN) < 0.5:
            q *= 0.55 + 0.45 * smooth((t - o - OUT_LEN) / 0.5)
    q[CH // 2 - 1:CH // 2 + 1] = 0
    q[:, CW // 2 - 1:CW // 2 + 1] = 0
    return q


def clock(t):
    s = int(max(0, t - 4.5)) + 31
    return f"98/08/13 02:{14 + s // 60:02d}:{s % 60:02d}"


# ------------------------------------------------------------------ CAM5 frame
BASE5 = cctv(cam5_plate())


MON_IMG = None


def cam5(t):
    global MON_IMG
    if MON_IMG is None:
        MON_IMG = quad(OUTAGES[-1] + 1.0)
    img = BASE5.copy()
    # the monitor shows the recorder — showing CAM2 'under' small
    mon = MON_IMG
    mh, mw = MON[3] - MON[1], MON[2] - MON[0]
    ys = (np.arange(mh) * (CH // 2) / mh).astype(int)
    xs = (np.arange(mw) * (CW // 2) / mw).astype(int)
    img[MON[1]:MON[3], MON[0]:MON[2]] = mon[ys][:, xs] * 1.1 + 0.05
    # monitor glow
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    glow = np.exp(-(((xx - 360) / 260) ** 2 + ((yy - 270) / 200) ** 2))[..., None]
    img = img + glow * 0.12 * TINT
    im = C.to_pil(img)
    d = ImageDraw.Draw(im)
    # the tall one, behind and to the right; leans in toward the seated person's head
    p = smooth((t - LEAN[0]) / (LEAN[1] - LEAN[0]))
    p = np.floor(p * 7) / 7  # stop-motion: it moves in jerks
    geyes, ger = yobi.ghost(im, 610, 1010, 920, tilt=-.75 + .25 * twitch(t), bow=.55 * p,
                         face='peek' if p > .4 else 'none', hair_len=.62, seed=5)
    d = ImageDraw.Draw(im)
    # the seated person (back of head + shoulders) — the viewer
    turn = smooth((t - TURN_T) / 1.2)
    hx = 330 + 18 * turn
    d.polygon([(150, CH), (190, 440), (270, 405), (400, 405), (480, 440), (520, CH)], fill=(12, 12, 12))
    d.ellipse([hx - 62, 300, hx + 62, 440], fill=(14, 14, 14))
    if turn > 0:  # a sliver of cheek catches the monitor light as they start to turn
        d.ellipse([hx + 40 - 10 * turn, 350, hx + 58, 410], fill=(int(40 * turn), int(46 * turn), int(42 * turn)))
    out = to_np(im)
    if geyes:
        out = glow_eyes(out, geyes, ger * 2, 0.5)
    return out


# ------------------------------------------------------------------ voices
print('tts...', flush=True)
v_irassh = room(tts("いらっしゃいませー。", 0, 1.0), 200, 4000, 0.3, 0.04)
v_call = room(tts("さとうくーん。", 4, 0.8), 200, 2200, 0.5, 0.12)
v_hai = room(tts("はーい。", 0, 0.95), 200, 4000, 0.3, 0.04)
v_nee = C.whisperize(tts("ねえ。", -2, 0.7)) * 0.7

CAPS = [(IRASSHAI_T, IRASSHAI_T + 1.6, ["［店員］いらっしゃいませー"], (230, 230, 230)),
        (CALL_T, CALL_T + 1.6, ["［奥から］さとうくーん"], (180, 180, 180)),
        (HAI_T, HAI_T + 1.4, ["［店員］はーい"], (230, 230, 230)),
        (WHISPER_T, WHISPER_T + 1.4, ["ねえ。"], (230, 230, 230))]


# ------------------------------------------------------------------ frame
def screen_frame(t, fi):
    full = np.zeros((H, W, 3), np.float32) + np.array([.07, .07, .075], np.float32)
    if t >= CAM5_T:
        scr = cam5(t)
        if CAM5_T <= t < CAM5_T + 0.25:
            scr = scr * 0.3 + rng.random((CH, CW, 1)).astype(np.float32) * 0.6
    else:
        scr = quad(t)
        if OUTAGES[2] + 0.12 <= t < OUTAGES[2] + 0.12 + 2 / FPS:  # subliminal: from under the water
            scr = UNDER
    full[SCR_Y:SCR_Y + CH] = scr
    im = C.to_pil(full)
    d = ImageDraw.Draw(im)
    if t >= CAM5_T:
        d.text((20, SCR_Y + 14), "CAM5", font=F(PIX, 32), fill=(240, 240, 240))
    elif not in_outage(t):
        for i, lab in enumerate(LABELS):
            d.text(((i % 2) * 360 + 10, SCR_Y + (i // 2) * 270 + 8), lab, font=F(PIX, 16), fill=(230, 230, 230))
    d.text((W - 310, SCR_Y + CH - 34), clock(t), font=F(PIX, 24), fill=(235, 235, 235))
    if in_outage(t):
        text_c(d, SCR_Y + CH // 2 - 16, "NO SIGNAL", F(PIX, 32), (200, 200, 200))
    for (a, b, lines, col) in CAPS:
        if a <= t < b:
            for k, line in enumerate(lines):
                text_c(d, 940 + k * 54, line, F(GOTH, 40), col, stroke=3, sfill=(0, 0, 0))
    if t >= NOTE_T:  # investigator's annotation burned into the copy
        a = smooth((t - NOTE_T) / 0.4)
        c = (int(240 * a),) * 3
        d.rectangle([60, 180, 660, 268], outline=c, width=2)
        text_c(d, 190, "※当店に CAM5 は", F(GOTH, 34), c)
        text_c(d, 228, "設置されていません（店長）", F(GOTH, 30), c)
    img = to_np(im)
    g = 0.03
    for o in OUTAGES:
        if 0 <= t - o < 0.1 or 0 <= t - (o + OUT_LEN) < 0.1:
            g = 0.3
    if OUTAGES[2] + 0.12 <= t < OUTAGES[2] + 0.12 + 2 / FPS:
        g = 0.6
    if CAM5_T <= t < CAM5_T + 0.3:
        g = 0.7
    img = osd(img, [(40, H - 140, "AUG.13 1998", 40, (235, 235, 235))])
    return vhs(img * smooth((t - 4.5) / 0.5), fi, g)


def frame(fi):
    t = fi / FPS
    if t < 2.0:
        return C.tape_start(t, fi, 2.0)
    if t < 4.5:
        return C.label_frame(t - 2.0, fi, provider="S様", title_no=4, title="定点カメラ",
                             label_main="店内防犯", label_date="'98.8.13", label_note="警察提出用 複製")
    if t < STOP_T:
        return screen_frame(t, fi)
    lt = t - STOP_T
    if lt < 0.6:
        img = np.roll(screen_frame(STOP_T - 0.01, fi), int((lt / 0.6) ** 2 * 1300), 0) * (1 - lt / 0.6)
        return vhs(img, fi, 0.6, noise=0.1)
    return osd(vhs(solid(BLUE), fi, 0.0, noise=0.03), [C.STOP])


# ------------------------------------------------------------------ audio
M = Mixer(DUR)
G = np.ones(M.n, np.float32)
G[:ns(0.1)] = 0
M.bed(band(M.n, 1500, 11000) * 0.016, G)
M.add(0.05, C.clunk_sig())
# store hum: fridges + lights, cut during outages, quieter room tone in CAM5
n = int((CAM5_T - 4.5) * SR)
tt = T(n)
hum = (np.sin(PI2 * 50 * tt) * .5 + np.sin(PI2 * 100 * tt) * .3 + np.sin(PI2 * 150 * tt) * .15) * 0.03 \
    + band(n, 2000, 6000) * 0.004
gate = np.ones(n, np.float32)
for o in OUTAGES:
    a, b = int((o - 4.5) * SR), int((o + OUT_LEN - 4.5) * SR)
    gate[a:b] = 0
gate = np.convolve(gate, np.ones(300) / 300, 'same')
M.add(4.5, hum * gate * env(n, 0.4, 0.02))
n = int((STOP_T - CAM5_T) * SR)
M.add(CAM5_T, band(n, 60, 500) * 0.01 + np.sin(PI2 * 15600 * T(n)) * 0.003)


def dingdong():
    out = np.zeros(ns(2.0), np.float32)
    for k, f in enumerate((659, 523)):
        n = ns(1.4)
        tt = T(n)
        s = (np.sin(PI2 * f * tt) + 0.3 * np.sin(PI2 * 2 * f * tt)) * np.exp(-tt / 0.5)
        out[ns(k * 0.5):ns(k * 0.5) + n] += s
    return phone(out, 1.2, 300, 5000)


M.add(DOOR_T, dingdong(), 0.25)
n = ns(0.8)
M.add(DOOR_T - 0.1, band(n, 200, 1500) * env(n, 0.2, 0.3) * 0.02)  # door motor
M.add(IRASSHAI_T, v_irassh, 0.4)
M.add(CALL_T, v_call, 0.28, pan=-0.2)
M.add(HAI_T, v_hai, 0.4)
step = band(ns(0.08), 80, 900) * dec(ns(0.08), 0.02)
k = 0
while WALK2[0] + k * 0.5 < WALK1[1]:
    M.add(WALK2[0] + k * 0.5, step, 0.12 * (1 - 0.6 * k / 11))
    k += 1
n = ns(1.2)
M.add(BACKDOOR_T, band(n, 300, 2500) * np.sin(np.linspace(0, 3, n)) ** 2 * np.linspace(.5, 1, n) * 0.04)
for i, o in enumerate(OUTAGES):
    M.add(o, boom(0.4, 70, 35, 0.08, 0.35))                      # power drops
    nn = ns(0.02)
    M.add(o + OUT_LEN, band(nn, 1000, 5000) * dec(nn, 0.004) * 0.25)  # relay click
    M.add(o + OUT_LEN + 0.05, boom(1.2, 55, 30, 0.45, [0.25, 0.35, 0.45, 0.6, 0.8][i]))
# it moves in the dark: wet bare feet during each outage
slap = band(ns(0.09), 120, 1800) * dec(ns(0.09), 0.025)
for o in OUTAGES:
    M.add(o + 0.08, slap, 0.22)
    M.add(o + 0.28, slap, 0.26)
# while it is on screen: water dripping off it, and a dry crack each time its head snaps
plink = lambda f: np.sin(PI2 * f * T(ns(0.12))) * dec(ns(0.12), 0.02)  # noqa: E731
tt_ = OUTAGES[0] + OUT_LEN + 0.3
while tt_ < STOP_T:
    if not in_outage(tt_):
        M.add(tt_, plink(rng.uniform(1700, 2600)), 0.05 + 0.04 * (stage(tt_) / 5), pan=rng.uniform(-.4, .4))
    tt_ += rng.uniform(0.5, 1.3)
crack = np.zeros(ns(0.1), np.float32)
for k in range(6):
    i = ns(rng.uniform(0, 0.08))
    c = band(ns(0.006), 1500, 7000) * dec(ns(0.006), 0.0015)
    crack[i:i + len(c)] += c
f = 0
while f / FPS < STOP_T:
    tt_ = f / FPS
    if stage(tt_) >= 1 and not in_outage(tt_):
        M.add(tt_, crack, 0.22 if tt_ < CAM5_T else 0.3, pan=0.4 if tt_ >= CAM5_T else 0.0)
    f += 31
# CAM5: wet, gurgling breath close behind, before the whisper
n = ns(3.0)
tt = T(n)
gurgle = band(n, 150, 1200) * (0.5 + 0.5 * np.sin(PI2 * 7 * tt) * np.sin(PI2 * 0.6 * tt)) \
    * np.sin(np.linspace(0, 2 * np.pi, n)) ** 2
M.add(WHISPER_T - 3.2, gurgle * 0.07, pan=0.8)
n = ns(0.06)
M.add(OUTAGES[2] + 0.12, band(n, 200, 3000) * env(n, 0.005, 0.03) * 0.2)  # bubble pop (subliminal)
# heartbeat from stage 2 to CAM5
tb, iv = OUTAGES[1] + 0.8, 0.9
while tb < CAM5_T:
    M.add(tb, boom(0.25, 58, 45, 0.06, 0.3))
    M.add(tb + 0.17, boom(0.25, 50, 40, 0.05, 0.2))
    tb += iv
    iv = max(0.42, iv * 0.93)
M.add(CAM5_T, C.glitch_sig(0.25, 0.3))
n = int((STOP_T - CAM5_T) * SR)
tt = T(n)
dr = np.sin(PI2 * 41 * tt) + 0.7 * np.sin(PI2 * 43.1 * tt) + 0.3 * band(n, 60, 250)
M.add(CAM5_T, dr * np.linspace(0.03, 0.15, n) * env(n, 0.3, 0.02))
nn = ns(1.0)
M.add(WHISPER_T - 0.9, band(nn, 400, 3000) * np.sin(np.linspace(0, np.pi, nn)) ** 2 * 0.05, pan=0.9)  # breath
M.add(WHISPER_T, v_nee, 0.5, pan=0.9)
M.add(STOP_T, C.tape_stop_sig(0.6))
M.add(STOP_T + 0.6, C.clunk_sig(), 0.6)
wav = M.write(os.path.join(OUT, 'ep04_audio.wav'))

print('rendering...', flush=True)
C.render(frame, N, wav, os.path.join(OUT, 'ep04_teiten.mp4'), loudness_boost_db=6)
