#!/usr/bin/env python3
"""白鳴アーカイブ #10「返事」 (≈2min, vertical). The finale.

The archive's operator posts a notice: none of the tape providers can be
reached, every return address is in the drowned village, and their initials
spell KAESHITE. And comments, too, are replies. The webcam in the corner sees
what is coming up behind the operator. Then the tape starts again from #01.

The usernames and comments shown are invented for the story.

usage: python3 episodes/ep10_henji.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import (BLUE, F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw,  # noqa: E402,F401
                        ImageFilter, Mixer, T, band, band_sig, boom, dec, detune_layer, env, ns, osd,
                        smooth, solid, text_c, to_np, tts, vhs)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(1010)

# ------------------------------------------------------------------ script
LINES = [  # (screen, text, caption, dark)
    ('title', "しろなりアーカイブの、管理人です。いつも、ご覧いただき、ありがとうございます。",
     "白鳴アーカイブの管理人です。いつもご覧いただき ありがとうございます。", False),
    ('title', "今日は、お知らせが、あります。", "今日は お知らせがあります。", False),
    ('tapes', "これまで、テープを提供してくださった方々に、お礼の連絡を、しようとしました。",
     "これまでテープを提供してくださった方々に お礼の連絡をしようとしました。", False),
    ('tapes', "でも、どなたとも、連絡が、つきませんでした。", "でも どなたとも 連絡がつきませんでした。", False),
    ('addr', "送り主の住所は、すべて、よびと村。いまは、ダムの底にある、村でした。",
     "送り主の住所は すべて呼戸村。今は ダムの底にある村でした。", False),
    ('kaeshite', "提供者の、お名前を、ならべてみました。", "提供者のお名前を 並べてみました。", False),
    ('kaeshite2', "かえして。", "かえして。", False),
    ('kaeshite2', "テープは、だれからも、届いていなかったのかも、しれません。",
     "テープは 誰からも 届いていなかったのかもしれません。", False),
    ('comments', "それから、もうひとつ。動画についた、コメントを読んでいて、気づいたことが、あります。",
     "それから もうひとつ。動画についたコメントを読んでいて 気づいたことがあります。", False),
    ('comments2', "コメントも、返事、なんです。", "コメントも 返事なんです。", True),
    ('comments2', "たくさんの、返事を、ありがとうございました。", "たくさんの返事を ありがとうございました。", True),
    ('comments2', "お名前は、もう、ぜんぶ、わかりました。", "お名前は もう 全部 わかりました。", True),
]
print('tts...', flush=True)
CLIPS = [detune_layer(l[1], -3, 0.85, low=-10, mix=0.85) if l[3] else tts(l[1], -2, 0.95) for l in LINES]
EV = []
t = 1.2
for l, c in zip(LINES, CLIPS):
    EV.append((t, t + len(c) / SR, l, c))
    t += len(c) / SR + (1.4 if l[0] in ('addr', 'kaeshite') else 0.7)
LEAN_T = t + 0.3           # the webcam: it leans into the lens
GLITCH_T = LEAN_T + 2.4
PLAY_T = GLITCH_T + 0.6
END_T = PLAY_T + 7.0
DUR = END_T
N = int(DUR * FPS)
print('duration', round(DUR, 1), 'kaeshite', round([e for e in EV if e[2][0] == 'kaeshite'][0][0], 1),
      'lean', round(LEAN_T, 1), flush=True)


def screen_at(t):
    s = 'title'
    for (a, b, l, c) in EV:
        if t >= a - 0.4:
            s = l[0]
    return s


# ------------------------------------------------------------------ webcam (top right)
CW_, CH_ = 220, 165
CX0, CY0 = W - CW_ - 24, 210


def webcam_plate(stage, tw=0):
    """The room behind the operator's chair. stage: 0 empty, 1 doorway, 2 mid-room, 3 at the lens."""
    im = Image.new('RGB', (440, 330), (24, 24, 26))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 250, 440, 330], fill=(20, 18, 16))
    d.rectangle([280, 60, 370, 250], fill=(6, 6, 6))           # doorway into the dark hall
    d.rectangle([20, 80, 140, 250], fill=(36, 34, 30))         # bookshelf
    d.rounded_rectangle([140, 200, 300, 330], 18, fill=(14, 14, 16))  # back of the operator's chair
    eyes = []
    if stage == 1:
        eyes, _ = yobi.ghost(im, 325, 250, 200, tilt=-.5 + .9 * tw, face='none', hair_len=.5, seed=101)
    elif stage == 2:
        eyes, _ = yobi.ghost(im, 360, 330, 330, tilt=-.6 + .9 * tw, face='peek', hair_len=.55, seed=102)
    elif stage == 3:
        yobi.face_up(im, 220, 170, 210, seed=103 + tw)
    a = to_np(im.resize((CW_, CH_)))
    lum = a @ np.array([.3, .59, .11], np.float32)
    return lum[..., None] * np.array([.9, 1.0, .95], np.float32)


_wc = {}


def webcam(t, fi):
    sc = screen_at(t)
    stage = {'title': 0, 'tapes': 0, 'addr': 1, 'kaeshite': 1, 'kaeshite2': 1, 'comments': 2, 'comments2': 2}[sc]
    if t >= LEAN_T:
        stage = 3
    tw = 1 if fi % 29 < 2 and stage > 0 else 0
    k = (stage, tw)
    if k not in _wc:
        _wc[k] = webcam_plate(stage, tw)
    return _wc[k]


# ------------------------------------------------------------------ screens
PROVIDERS = [("#01", "緊急放送", "K"), ("#02", "点呼", "A"), ("#03", "留守番電話", "E"), ("#04", "定点カメラ", "S"),
             ("#05", "天気予報", "H"), ("#06", "閉局", "I"), ("#07", "迎え火", "T"), ("#08", "減水", "E")]
COMMENTS = [("yoru_neko3", "2:14ってダムに沈んだ時間じゃない？"),
            ("名無しの考察班", "提供者のイニシャル並べたら何かになりそう"),
            ("mikan_0813", "返事しちゃったんだけど大丈夫？笑"),
            ("ゆうた", "最後の「ねえ」で振り向いた"),
            ("kuro_sub", "緑の非常灯の伏線えぐい"),
            ("あいり", "夜中に見るんじゃなかった")]


def header(d, title):
    d.rectangle([0, 0, W, 180], fill=(18, 20, 28))
    d.ellipse([30, 60, 100, 130], fill=(15, 41, 178))
    d.text((47, 76), "▶", font=F(PIX, 32), fill=(255, 255, 255))
    d.text((120, 66), "白鳴アーカイブ", font=F(GOTH, 34), fill=(255, 255, 255))
    d.text((120, 112), title, font=F(GOTH, 26), fill=(170, 170, 180))


def draw_screen(t):
    im = Image.new('RGB', (W, H), (12, 13, 18))
    d = ImageDraw.Draw(im)
    sc = screen_at(t)
    header(d, "お知らせ")
    if sc == 'title':
        text_c(d, 520, "白鳴アーカイブより", F(GOTH, 44), (230, 230, 235))
        text_c(d, 590, "お知らせ", F(GOTH, 72), (255, 255, 255))
    elif sc in ('tapes', 'addr'):
        d.text((40, 420), "公開済みテープ一覧", font=F(GOTH, 32), fill=(200, 200, 210))
        for k, (no, title, ini) in enumerate(PROVIDERS):
            y = 480 + k * 64
            d.rectangle([30, y, W - 30, y + 56], fill=(26, 28, 36))
            d.text((44, y + 12), no, font=F(PIX, 32), fill=(160, 170, 255))
            d.text((120, y + 10), title, font=F(GOTH, 30), fill=(235, 235, 240))
            d.text((330, y + 10), f"{ini}様", font=F(GOTH, 30), fill=(235, 235, 240))
            if sc == 'tapes':
                d.text((450, y + 12), "連絡なし", font=F(GOTH, 28), fill=(220, 90, 90))
            else:
                p = smooth((t - [e for e in EV if e[2][0] == 'addr'][0][0] - k * 0.35) / 0.4)
                if p > 0:
                    d.text((450, y + 12), "呼戸村", font=F(GOTH, 28), fill=(int(220 * p), int(60 * p), int(60 * p)))
    elif sc in ('kaeshite', 'kaeshite2'):
        a0 = [e for e in EV if e[2][0] == 'kaeshite'][0][0]
        for k, (no, title, ini) in enumerate(PROVIDERS):
            p = smooth((t - a0 - 0.5 - k * 0.3) / 0.5)
            x0, y0 = 120, 480 + k * 64
            x1, y1 = 80 + k * 72, 600
            x, y = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
            d.text((x, y), ini, font=F(GOTH, int(32 + 40 * p)), fill=(235, 235, 240))
        if sc == 'kaeshite2':
            p = smooth((t - [e for e in EV if e[2][0] == 'kaeshite2'][0][0]) / 0.6)
            c = int(255 * p)
            text_c(d, 740, "＝ かえして", F(GOTH, 60), (c, int(40 * p), int(40 * p)))
    else:
        d.text((40, 400), "コメント  6件", font=F(GOTH, 32), fill=(200, 200, 210))
        a2 = [e for e in EV if e[2][0] == 'comments2']
        for k, (user, body) in enumerate(COMMENTS):
            y = 460 + k * 92
            d.ellipse([40, y + 6, 90, y + 56], fill=(60 + k * 20, 70, 90))
            d.text((106, y), "@" + user, font=F(GOTH, 24), fill=(160, 160, 170))
            d.text((106, y + 32), body, font=F(GOTH, 28), fill=(235, 235, 240))
            if a2:
                p = smooth((t - a2[0][0] - 0.3 - k * 0.6) / 0.5)
                if p > 0:  # erased, like the names on the blackboard
                    d.rectangle([100, y - 2, 100 + 600 * p, y + 70], fill=(12, 13, 18))
                    if p >= 1:
                        d.text((106, y + 20), "返事を確認しました", font=F(GOTH, 26), fill=(150, 40, 40))
    return im


def caption(d, t):
    for (a, b, l, c) in EV:
        if a <= t < b + 0.3:
            lines = C.wrap_ja(l[2], 16)
            for k, line in enumerate(lines[:3]):
                text_c(d, 1080 + k * 54 - 27 * (len(lines[:3]) - 1), line, F(GOTH, 40),
                       (255, 200, 200) if l[3] else (255, 255, 255), stroke=3, sfill=(0, 0, 0))


def notice(t, fi):
    im = draw_screen(t)
    d = ImageDraw.Draw(im)
    caption(d, t)
    a = to_np(im)
    wc = webcam(t, fi)
    if t >= LEAN_T:  # the webcam window grows over everything
        p = smooth((t - LEAN_T) / 1.6)
        w, h = int(CW_ + (W - CW_) * p), int(CH_ + (H * 0.6 - CH_) * p)
        x, y = int(CX0 * (1 - p)), int(CY0 + (300 - CY0) * p)
        big = to_np(C.to_pil(wc).resize((w, h)))
        a[y:y + h, x:x + w] = big
    else:
        a[CY0 - 3:CY0 + CH_ + 3, CX0 - 3:CX0 + CW_ + 3] = 0.3
        a[CY0:CY0 + CH_, CX0:CX0 + CW_] = wc
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    d.text((CX0 + 6, CY0 + 4) if t < LEAN_T else (12, 312), "● CAM", font=F(GOTH, 18), fill=(230, 50, 50))
    a = to_np(im)
    return np.clip(a + rng.normal(0, .01, a.shape).astype(np.float32), 0, 1)


def broadcast_flash():
    im = Image.new('RGB', (W, H), (8, 8, 10))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 200, W, 310], fill=(165, 0, 0))
    text_c(d, 216, "緊急放送", F(GOTH, 72), (255, 255, 255))
    text_c(d, 560, "みつけた", F(GOTH, 150), (205, 0, 0), stroke=3, sfill=(70, 0, 0))
    return to_np(im)


FLASH = broadcast_flash()


def frame(fi):
    t = fi / FPS
    if t < 1.0:
        return np.zeros((H, W, 3), np.float32) + 0.05 * smooth(t)
    if t < GLITCH_T:
        return notice(t, fi)
    if t < PLAY_T:  # the stream turns into tape
        g = smooth((t - GLITCH_T) / 0.6)
        img = notice(GLITCH_T - 0.01, fi) * (1 - g) + FLASH * g
        return vhs(img, fi, 0.4 + 0.5 * g, noise=0.08)
    lt = t - PLAY_T
    if lt < 1.0:
        return vhs(FLASH, fi, 0.5, noise=0.06)
    if lt < 2.4:
        return osd(vhs(solid(BLUE), fi, 0.1 if lt < 1.2 else 0.0, noise=0.03), [C.STOP])
    if lt < 4.0:  # and it starts again by itself
        return osd(vhs(solid(BLUE), fi, 0.0, noise=0.03), [C.PLAY])
    if lt < 6.2:
        return C.label_frame(lt - 4.0, fi, provider="K様", title_no=1, title="緊急放送",
                             label_main="深夜放送", label_date="'98.8.13", label_note="SNCTV 録画")
    return np.zeros((H, W, 3), np.float32)


# ------------------------------------------------------------------ audio
M = Mixer(DUR)
n = int((GLITCH_T - 1.0) * SR)
M.add(1.0, band(n, 60, 400) * 0.008 + np.sin(PI2 * 60 * T(n)) * 0.004)          # quiet room, PC fan
for (a, b, l, c) in EV:
    M.add(a, band_sig(c, 80, 9000), 0.6 if not l[3] else 0.62)
for (a, b, l, c) in EV:
    if l[0] == 'kaeshite':
        for k in range(8):
            M.add(a + 0.5 + k * 0.3, band(ns(0.04), 1500, 5000) * dec(ns(0.04), 0.01), 0.05)
c2 = [e for e in EV if e[2][0] == 'comments2']
for k in range(len(COMMENTS)):
    nn = ns(0.45)
    scrape = band(nn, 800, 5000) * (np.sin(np.linspace(0, 6 * np.pi, nn)) ** 2) * env(nn, 0.02, 0.1)
    M.add(c2[0][0] + 0.3 + k * 0.6, scrape, 0.05)
d0 = [e for e in EV if e[2][0] == 'addr'][0][0]
n = int((GLITCH_T - d0) * SR)
tt = T(n)
M.add(d0, (np.sin(PI2 * 41 * tt) + .7 * np.sin(PI2 * 43.1 * tt) + .3 * band(n, 60, 250)) * np.linspace(0, .13, n)
      * env(n, 1.0, 0.02))
n = ns(2.2)
gur = band(n, 150, 1200) * (0.5 + 0.5 * np.sin(PI2 * 7 * T(n))) * np.sin(np.linspace(0, np.pi, n)) ** 2
M.add(LEAN_T, gur, 0.1, pan=0.6)
M.add(LEAN_T + 1.0, boom(1.4, 60, 30, 0.5, 0.45))
M.add(GLITCH_T, C.glitch_sig(0.6, 0.35))
n = ns(1.0)
M.add(PLAY_T, (np.sin(PI2 * 853 * T(n)) + np.sin(PI2 * 960 * T(n))) * env(n, .01, .05) * 0.1)   # #01's alarm tone
M.add(PLAY_T + 1.0, C.tape_stop_sig(0.5))
M.add(PLAY_T + 1.2, C.clunk_sig(), 0.6)
M.add(PLAY_T + 2.4, C.clunk_sig(), 0.6)
n = int(3.8 * SR)
M.add(PLAY_T + 2.4, band(n, 1500, 11000) * 0.016)
wav = M.write(os.path.join(OUT, 'ep10_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'ep10_henji.mp4'), loudness_boost_db=6)
