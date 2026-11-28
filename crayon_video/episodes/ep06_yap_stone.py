"""お金の歴史 #6 — 海の底に沈んでもお金!? ヤップ島の石のお金。ショートのみ。"""

EPISODE = dict(
    slug="ep06_yap_stone",
    series="お金の歴史", number=6,
    header_short="海の底の石がお金!?",
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="海の底の石\nがお金!?", icon_="stone_sea", sub="本当にあった話", on="海の底"),
             tt=["【海の底】に沈んだ石が、お金として使われ続けた島があります。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["stone", ("person", dict(shirt="orange"))], text="ヤップ島の石のお金",
                       sub="人の背より大きいものも"),
             tt=["太平洋のヤップ島。ここでは、真ん中に穴のあいた大きな【石】が、お金として使われてきました。"]),
        dict(layout="people", music="light",
             args=dict(persons=[dict(shirt="blue", mood="smile"), dict(shirt="orange", mood="smile")],
                       bubble="この石は\nきみのもの", speaker=0, bubble_on="持ち主", stamp="動かさない", stamp_on="動かし"),
             tt=["重すぎるので、持ち主が変わっても、石は動かしません。",
                 "島のみんなが「今はだれの石か」を【覚えている】んです。"]),
        dict(layout="stamp", music="build",
             args=dict(text="沈んでも\nお金!?", icon_="stone_sea", sub="みんなが知っていたから", on="そのまま"),
             tt=["ある時、運ぶ途中の石が、嵐で海に沈んでしまいました。",
                 "でも、みんなが「海の底にある」と知っていたので、その石は【そのままお金】として使われたと言われています。"]),
        dict(layout="list", music="reflect",
             args=dict(items=[("stone", "石や紙\nじゃなくて"), (("person", dict(mood="smile")), "みんなが\n信じること"),
                              ("banknote", "それが\nお金の正体")]),
             tt=["つまり、お金の正体は石や紙ではなく、【みんなが信じていること】。",
                 "あなたの財布のお札も、実は同じなんです。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="お金にするなら\n石と紙どっち？", sub="コメントで教えて", icon_="stone"),
             tt=["お金にするなら、石と紙、あなたはどっち？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="海の底に沈んだ石がお金!? ヤップ島の石のお金【5歳でもわかる お金の歴史 #6】",
        shorts_title="海に沈んだ石がお金のまま!? ヤップ島の話 #shorts #お金の勉強",
        description=("太平洋のヤップ島では、大きな石がお金として使われてきました。"
                     "海に沈んだ石までお金として通用したという話から、「お金の正体」をクレヨンで解説します。\n\n"
                     "※言い伝えを含み、諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #雑学 #お金の勉強 #ヤップ島"),
        tags=["お金の歴史", "ヤップ島", "石貨", "お金の正体", "雑学", "お金の勉強", "わかりやすい"],
        tiktok_caption=("海の底の石がお金!? あなたなら石と紙どっち？ #お金の勉強 #雑学 #歴史 #豆知識\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
