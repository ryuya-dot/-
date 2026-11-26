"""TikTok / YouTube Shorts version (vertical 1080x1920, ~45s) of チューリップ・バブル.

Layout notes for vertical:
- y 0-150 and the bottom ~350px are covered by app UI, x > 930 by the side buttons
  around the middle-bottom, so drawings live in y 300-1300 and subtitles sit at y≈1460.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crayon import Element as E, Text as T  # noqa: E402
import shapes as sh  # noqa: E402

SIZE = (1080, 1920)
SUBTITLE = dict(size=60, wrap=12, y=1470)
HEADER = "5歳でもわかる 史上初のバブル"
HEADER_STYLE = dict(header_size=66, header_y=215)
TITLE = "チューリップ1個で家が買えた!?"
THUMB_AT = (0, ("s", 1, 1.6))

FAST = dict(speed=1.08, half_tone=-1.0)


def S(i, off=0.0):
    return ("s", i, off)


def scenes():
    out = []

    # 0. hook -----------------------------------------------------------------
    out.append(dict(
        music="hook", lead=0.1, gap=0.2, tail=0.35, header=False,
        voice=dict(speed=1.05, half_tone=-1.5),
        sentences=["球根、たった1個。", "その値段が、なんと、家1軒分。"],
        elements=[
            E([T(540, 250, "400年前に本当にあった話", 64, "brown")], at=0.0, dur=0),
            E(sh.tulip(250, 1050, 1.25, "red", striped=True), at=0.0, dur=0.7, sfx="whoosh"),
            E([T(250, 470, "球根1個", 105, "black")], at=S(0, 0.2), dur=0, sfx="stamp", shake=10, punch=0.035),
            E(sh.equals(530, 820, 1.2), at=S(1, 0.2), dur=0.25, scribble=False),
            E(sh.house(640, 1050, 1.05), at=S(1, 0.35), dur=0.8),
            E([T(810, 470, "家1軒", 120, "red")], at=S(1, 1.45), dur=0,
              sfx="impact", shake=24, punch=0.07, flash=0.45),
            E(sh.underline(650, 545, 330, "red", 13), at=S(1, 1.7), dur=0.25, scribble=False),
            E([T(540, 1220, "チューリップ・バブル", 92, "red")], at=S(1, 2.0), dur=0.6, sfx="ding"),
        ]))

    # 1. why tulips -----------------------------------------------------------
    out.append(dict(
        music="main", lead=0.2, gap=0.2, tail=0.4, voice=FAST,
        sentences=[
            "1600年代のオランダで、チューリップは大人気。",
            "とくに、しま模様の花は、お金持ちのしるしでした。",
        ],
        elements=[
            E([T(540, 400, "1637年  オランダ", 80, "brown")], at=0.0, dur=0.6),
            E(sh.windmill(290, 1080, 0.95), at=0.3, dur=1.4),
            E(sh.tulip(790, 1100, 1.2, "red", striped=True), at=S(1, 0.0), dur=1.2),
            E(sh.sparkle(620, 600, 1.0) + sh.sparkle(950, 560, 0.8) + sh.sparkle(960, 820, 0.6),
              at=S(1, 1.3), dur=0.4, sfx="ding", scribble=False),
            E([T(540, 1230, "お金持ちのしるし", 84, "red")], at=S(1, 1.8), dur=0, sfx="pop"),
        ]))

    # 2. speculation ------------------------------------------------------------
    rise = [0.05, 0.08, 0.12, 0.2, 0.32, 0.5, 0.72, 0.97]
    out.append(dict(
        music="build", lead=0.2, gap=0.2, tail=0.4, voice=FAST,
        sentences=[
            "値段が上がると、育てるためじゃなく、高く売るために買う人が急増。",
            "まだ土の中の球根まで、紙の約束だけで売り買いされました。",
        ],
        elements=[
            E([T(310, 330, "ねだん", 70, "black")], at=0.0, dur=0.4, until=S(1)),
            E(sh.chart(140, 960, 800, 560, rise, "green"), at=0.1, dur=1.6, until=S(1), sfx="whoosh"),
            E(sh.arrow(830, 470, 910, 380, "green", 12), at=1.7, dur=0.3, until=S(1), scribble=False),
            E(sh.person(250, 1300, 0.62, "blue", "greedy", "up"), at=S(0, 2.0), dur=0.7, until=S(1)),
            E(sh.person(540, 1300, 0.62, "orange", "greedy", "up"), at=S(0, 2.5), dur=0.7, until=S(1)),
            E(sh.person(830, 1300, 0.62, "green", "greedy", "up"), at=S(0, 3.0), dur=0.7, until=S(1)),
            E([T(540, 1020, "高く売れる！", 84, "red")], at=S(0, 3.4), dur=0, until=S(1), sfx="pop"),
            E(sh.contract(390, 330, 1.25, "約束"), at=S(1, 0.0), dur=1.2),
            E(sh.arrow(540, 730, 540, 950, "blue", 11), at=S(1, 1.3), dur=0.3, scribble=False),
            E([sh.Stroke([(120, 1010), (960, 1010)], "brown", 12)], at=S(1, 1.5), dur=0.3, scribble=False),
            E(sh.circle(540, 1120, 62, "brown", "tan", 9) +
              [sh.Stroke([(520, 1180), (500, 1240)], "brown", 7), sh.Stroke([(560, 1180), (580, 1240)], "brown", 7),
               sh.Stroke([(540, 1058), (540, 1010)], "green", 9)],
              at=S(1, 1.8), dur=0.8),
            E([T(800, 1250, "土の中!?", 70, "brown")], at=S(1, 2.7), dur=0, sfx="pop"),
        ]))

    # 3. crash ------------------------------------------------------------------
    crash = [0.05, 0.1, 0.2, 0.38, 0.65, 0.97, 0.3, 0.05]
    cp = sh.chart_points(140, 1130, 800, 700, crash)
    out.append(dict(
        music="tense", lead=0.2, gap=0.2, tail=0.5, voice=FAST,
        sentences=[
            "ところが1637年2月、オークションで、買う人がゼロに。",
            "みんな一斉に売りはじめ、値段は一気に崩れ落ちました。",
        ],
        elements=[
            E([T(540, 400, "1637年2月", 90, "black")], at=0.0, dur=0, until=S(1)),
            E(sh.burst(540, 800, 230) + [T(540, 800, "買う人\nゼロ", 84, "red")], at=S(0, 2.4), dur=0.3,
              until=S(1), sfx="impact", shake=16, punch=0.05, scribble=False),
            E([sh.Stroke([(140, 400), (140, 1130), (960, 1130)], "black", 9),
               sh.Stroke(cp[:6], "green", 14, amp=1.0)], at=S(1, 0.0), dur=0.9),
            E([sh.Stroke(cp[5:], "red", 16, amp=1.0)], at=S(1, 1.6), dur=0.6, sfx="fall", scribble=False),
            E([T(540, 1265, "紙くず", 130, "red")], at=S(1, 2.45), dur=0, shake=28, punch=0.08, flash=0.5),
        ]))

    # 4. lesson + question ------------------------------------------------------
    out.append(dict(
        music="reflect", lead=0.2, gap=0.25, tail=1.6, voice=FAST,
        sentences=[
            "上がってるから買う。みんな買ってるから買う。",
            "これが、バブルの正体です。",
            "その値段、本当に中身に見合っていますか？",
        ],
        elements=[
            E([T(540, 400, "上がってるから買う", 70, "black")], at=0.1, dur=0.8, until=S(2)),
            E([T(540, 510, "みんな買ってるから買う", 70, "black")], at=1.4, dur=0.9, until=S(2)),
            E(sh.circle(540, 880, 230, "blue", "sky", 11, seed=5) +
              sh.circle(470, 810, 45, "white", None, 9, seed=6), at=S(1, 0.0), dur=0.8, until=S(2)),
            E([T(540, 890, "バブル", 120, "blue")], at=S(1, 0.6), dur=0, until=S(2), sfx="pop"),
            E(sh.tulip(540, 1000, 1.25, "red", striped=True), at=S(2, 0.0), dur=1.0),
            E(sh.sparkle(300, 520, 0.9) + sh.sparkle(780, 480, 0.8), at=S(2, 1.0), dur=0.3, scribble=False),
            E([T(540, 1200, "中身に見合ってる？", 84, "black")], at=S(2, 1.3), dur=0.9, sfx="ding"),
            E([T(540, 1300, "保存して、だれかに教えてあげて", 48, "gray")], at=S(2, 3.0), dur=0.6),
        ]))
    return out
