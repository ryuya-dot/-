"""Sample episode: チューリップ・バブル（1637年オランダ）を5歳でもわかるように。

Each scene = list of narration sentences + list of elements.
Element `at` may be a number (seconds from scene start) or ("s", i, offset)
meaning "offset seconds after sentence i starts".
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crayon import Element as E, Text as T  # noqa: E402
import shapes as sh  # noqa: E402

TITLE = "チューリップ1個で家が買えた!? 史上初のバブル"
THUMB_AT = (0, ("s", 1, 2.6))  # (scene index, time) used for the thumbnail


def S(i, off=0.0):
    return ("s", i, off)


def scenes():
    out = []

    # 0. cold open: punchy hook ----------------------------------------------
    crash = [0.05, 0.1, 0.2, 0.38, 0.65, 0.97, 0.3, 0.05]
    cp = sh.chart_points(220, 860, 900, 640, crash)
    out.append(dict(
        music="hook", lead=0.15, gap=0.3, tail=0.5,
        voice=dict(speed=1.0, half_tone=-1.5),
        sentences=[
            "球根、たった1個。",
            "その値段が、なんと、家1軒分。",
            "ところが、ある日とつぜん。",
            "すべてが、紙くずになりました。",
        ],
        elements=[
            E(sh.tulip(420, 830, 1.65, "red", striped=True), at=0.0, dur=0.8, until=S(2, 0), sfx="whoosh"),
            E([T(420, 130, "球根1個", 150, "black")], at=S(0, 0.25), dur=0, until=S(2, 0),
              sfx="stamp", shake=10, punch=0.035),
            E(sh.equals(880, 540, 1.6), at=S(1, 0.2), dur=0.3, until=S(2, 0), scribble=False),
            E(sh.house(1160, 830, 1.45), at=S(1, 0.4), dur=0.9, until=S(2, 0)),
            E([T(1380, 130, "家1軒", 170, "red")], at=S(1, 1.6), dur=0, until=S(2, 0),
              sfx="impact", shake=24, punch=0.07, flash=0.45),
            E(sh.underline(1160, 225, 440, "red", 14), at=S(1, 1.9), dur=0.3, until=S(2, 0)),
            E([sh.Stroke([(220, 200), (220, 860), (1140, 860)], "black", 9),
               sh.Stroke(cp[:6], "green", 14, amp=1.0)], at=S(2, 0.0), dur=1.2, sfx="whoosh"),
            E([sh.Stroke(cp[5:], "red", 16, amp=1.0)], at=S(3, 0.1), dur=0.6, sfx="fall", scribble=False),
            E([T(1500, 460, "紙くず", 200, "red")], at=S(3, 0.95), dur=0,
              shake=30, punch=0.08, flash=0.5),
            E(sh.crack(1330, 560, 220) + sh.crack(1680, 300, 200), at=S(3, 1.1), dur=0.3, scribble=False),
        ]))

    # 1. title ----------------------------------------------------------------
    out.append(dict(
        music="main",
        sentences=[
            "これは、およそ400年前のオランダで、本当にあったと言われている話です。",
            "人類で最初のバブルとも呼ばれる、チューリップ・バブル。",
            "今日はこれを、5歳でもわかるように、クレヨンで描きながら説明していきます。",
        ],
        elements=[
            E([T(960, 170, "1637年  オランダ", 72, "brown")], at=0.3, dur=1.2),
            E(sh.tulip(300, 860, 0.85, "yellow"), at=S(0, 1.0), dur=1.4),
            E(sh.tulip(1620, 860, 0.85, "pink"), at=S(0, 2.2), dur=1.4),
            E([T(960, 430, "チューリップ・バブル", 150, "red")], at=S(1, 2.0), dur=0,
              sfx="impact", shake=16, punch=0.05, flash=0.3),
            E(sh.underline(270, 530, 1380, "red", 14), at=S(1, 2.3), dur=0.5),
            E([T(960, 690, "～ 5さいでもわかる お金の歴史 ～", 64, "black")], at=S(2, 1.2), dur=1.4, sfx="ding"),
        ]))

    # 2. rich Netherlands ---------------------------------------------------
    out.append(dict(
        music="main",
        sentences=[
            "1600年代のオランダは、世界でいちばんお金持ちの国のひとつでした。",
            "大きな船で世界中と貿易をして、お金がどんどん集まっていたんです。",
        ],
        elements=[
            E(sh.dutch_flag(220, 180), at=0.2, dur=1.2),
            E(sh.windmill(560, 780, 1.1), at=0.8, dur=2.0),
            E([T(1300, 180, "世界一のお金持ち国", 76, "black")], at=S(0, 1.2), dur=1.4),
            E(sh.ship(1280, 640, 1.0), at=S(1, 0.0), dur=2.4),
            E(sh.arrow(1560, 520, 1700, 720, "orange"), at=S(1, 2.5), dur=0.5),
            E(sh.coin_pile(1660, 870, 6, 40), at=S(1, 3.0), dur=1.6, sfx="pop"),
        ]))

    # 3. tulips arrive ------------------------------------------------------
    out.append(dict(
        music="light",
        sentences=[
            "そこにやってきたのが、チューリップです。",
            "遠いトルコの方から来た、めずらしくて、とってもきれいな花でした。",
            "とくに、しま模様の花は大人気。持っているだけで、お金持ちのしるしになったんです。",
        ],
        elements=[
            E(sh.tulip(420, 820, 1.0, "yellow"), at=0.3, dur=1.4),
            E(sh.tulip(640, 860, 1.15, "pink"), at=0.8, dur=1.4),
            E(sh.tulip(860, 820, 1.0, "orange"), at=1.3, dur=1.4),
            E([T(640, 170, "めずらしい花", 80, "black")], at=S(1, 0.5), dur=1.2),
            E(sh.tulip(1380, 840, 1.45, "red", striped=True), at=S(2, 0.0), dur=2.0),
            E(sh.sparkle(1210, 330, 1.2) + sh.sparkle(1560, 280, 0.9) + sh.sparkle(1600, 520, 0.7),
              at=S(2, 2.0), dur=0.8, sfx="ding"),
            E([T(1380, 140, "しま模様 = 超レア", 72, "red")], at=S(2, 2.6), dur=1.2),
            E(sh.person(1740, 870, 0.75, "purple", "smile", "down", hat="top"), at=S(2, 4.0), dur=1.5),
        ]))

    # 4. prices rise --------------------------------------------------------
    rise = [0.05, 0.08, 0.1, 0.16, 0.22, 0.35, 0.5, 0.72, 0.95]
    out.append(dict(
        music="build",
        sentences=[
            "みんなが欲しがると、値段は上がります。",
            "すると、花を育てたい人ではなく、あとでもっと高く売れるから買う、という人がどんどん増えていきました。",
        ],
        elements=[
            E([T(330, 160, "ねだん", 76, "black")], at=0.1, dur=0.6),
            E(sh.chart(240, 880, 760, 620, rise, "green"), at=0.4, dur=3.0),
            E(sh.arrow(860, 330, 960, 220, "green", 12), at=3.0, dur=0.4),
            E(sh.person(1260, 870, 0.8, "blue", "greedy", "up"), at=S(1, 1.0), dur=1.3),
            E(sh.person(1500, 870, 0.8, "orange", "greedy", "up"), at=S(1, 2.0), dur=1.3),
            E(sh.person(1740, 870, 0.8, "green", "greedy", "up"), at=S(1, 3.0), dur=1.3),
            E([T(1500, 200, "あとで高く売れる！", 72, "red")], at=S(1, 4.2), dur=1.4),
        ]))

    # 5. peak ---------------------------------------------------------------
    out.append(dict(
        music="build",
        sentences=[
            "1637年のはじめには、めずらしい球根ひとつが、職人の年収の何倍もの値段で取り引きされたと言われています。",
            "まだ土の中にある球根を、紙の約束だけで売り買いすることまで、始まっていました。",
        ],
        elements=[
            E(sh.tulip(330, 700, 0.95, "red", striped=True), at=0.2, dur=1.6),
            E(sh.equals(620, 520, 1.2), at=S(0, 2.0), dur=0.4),
            E(sh.money_bag(860, 700, 0.9) + sh.money_bag(1100, 700, 0.9) + sh.money_bag(1340, 700, 0.9),
              at=S(0, 2.5), dur=2.0),
            E([T(1600, 560, "×何年分", 76, "red")], at=S(0, 4.6), dur=0, sfx="stamp", shake=8, punch=0.03),
            E([T(1100, 790, "＝ 職人の年収", 64, "brown")], at=S(0, 3.4), dur=0.8),
            E(sh.contract(1460, 120, 1.0), at=S(1, 1.6), dur=2.0),
            E(sh.arrow(1420, 300, 1220, 300, "blue"), at=S(1, 3.6), dur=0.5),
            E([T(1000, 300, "土の中の球根", 58, "brown")], at=S(1, 4.0), dur=1.0),
        ]))

    # 6. crash --------------------------------------------------------------
    crash = [0.05, 0.1, 0.18, 0.3, 0.5, 0.75, 0.97, 0.4, 0.12, 0.04]
    pts = sh.chart_points(200, 900, 820, 680, crash)
    out.append(dict(
        music="tense",
        sentences=[
            "ところが、1637年の2月。",
            "ある日のオークションで、買います、という人が、ひとりも現れませんでした。",
            "するとみんな、いっせいに、売らなきゃ、とあせりだし、値段はあっという間に崩れ落ちたんです。",
        ],
        elements=[
            E([T(500, 150, "1637年2月", 90, "black")], at=0.1, dur=1.0),
            E([sh.Stroke([(200, 200), (200, 900), (1040, 900)], "black", 9), sh.Stroke(pts[:7], "green", 12, amp=1.2)],
              at=0.2, dur=1.6),
            E(sh.burst(1480, 280, 150) + [T(1480, 280, "買う人\nゼロ", 56, "red")], at=S(1, 1.4), dur=0.3, sfx="impact", shake=14, punch=0.04),
            E([sh.Stroke(pts[6:], "red", 15, amp=1.0)], at=S(2, 2.2), dur=0.8, sfx="fall", scribble=False),
            E([], at=S(2, 3.05), dur=0, shake=20, punch=0.05),
            E(sh.person(1300, 870, 0.8, "blue", "shock", "head"), at=S(2, 0.6), dur=1.2),
            E(sh.person(1560, 870, 0.8, "orange", "sad", "head"), at=S(2, 1.3), dur=1.2),
            E([T(1430, 510, "売らなきゃ！", 72, "red")], at=S(2, 1.6), dur=1.0),
        ]))

    # 7. lesson -------------------------------------------------------------
    out.append(dict(
        music="reflect",
        sentences=[
            "値段が上がっているから買う。みんなが買っているから買う。",
            "その気持ちがふくらみすぎた状態。それが、バブルの正体です。",
            "ちなみに最近の研究では、国全体へのダメージは、言い伝えほど大きくなかったとも言われています。",
        ],
        elements=[
            E([T(960, 200, "上がってるから買う", 72, "black")], at=0.2, dur=1.4),
            E([T(960, 320, "みんな買ってるから買う", 72, "black")], at=2.2, dur=1.4),
            E(sh.circle(960, 640, 190, "blue", "sky", 10, seed=5) +
              sh.circle(900, 580, 40, "white", None, 8, seed=6), at=S(1, 0.0), dur=1.6),
            E([T(960, 650, "バブル", 96, "blue")], at=S(1, 1.8), dur=0.8, sfx="pop"),
            E(sh.contract(1460, 620, 0.9, "研究"), at=S(2, 1.2), dur=1.8),
            E([T(1590, 850, "※諸説あり", 48, "gray")], at=S(2, 3.4), dur=0.8),
        ]))

    # 8. outro --------------------------------------------------------------
    out.append(dict(
        music="reflect",
        sentences=[
            "でも、この話は400年たった今でも、ぼくたちに大事なことを教えてくれます。",
            "その値段、本当に中身に見合っていますか？",
        ],
        elements=[
            E(sh.tulip(960, 700, 1.3, "red", striped=True), at=0.3, dur=2.4),
            E(sh.sparkle(700, 330) + sh.sparkle(1220, 300, 0.8), at=2.8, dur=0.6),
            E([T(960, 820, "その値段、中身に見合ってる？", 80, "black")], at=S(1, 0.2), dur=1.8),
            E(sh.underline(470, 875, 980), at=S(1, 2.2), dur=0.5, sfx="ding"),
        ]))
    return out
