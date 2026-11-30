"""お金の歴史 #15 — 1円玉、ほとんど作られていない!? ショートのみ。

※「製造コスト約3円」は一次資料で確認できないため使わない。確認できた事実（重さ・材料・製造枚数）で構成。
"""

EPISODE = dict(
    slug="ep15_one_yen",
    series="お金の歴史", number=15,
    header_short="1円玉のひみつ",
    thumb=dict(text="1円玉\nもう作ってない!?", icon="one_yen"),
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="1円玉\nほぼ作ってない!?", icon_="one_yen", sub="財布の1円玉は昔のもの"),
             tt=["あなたの財布の【1円玉】、実はほとんどが、何年も前に作られたものかもしれません。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["one_yen", ("text", dict(text="1g", scale=0.6, color="red"))],
                       text="アルミ100% ちょうど1グラム", sub="直径2センチ"),
             tt=["1円玉は、アルミだけでできていて、重さは【ちょうど1グラム】。", "とても軽いので、そっと置くと水に浮くこともあるんです。"]),
        dict(layout="counter", music="build",
             args=dict(start=2800000000, end=600000, label="1年に作られた1円玉の数", unit="枚", icon_="one_yen", jp=True),
             tt=["平成のはじめには、1年に【28億枚】も作られていました。",
                 "ところが平成28年には、約【60万枚】まで減ったんです。"]),
        dict(layout="list", music="main",
             args=dict(title="減った理由は？",
                       items=[("card", "キャッシュ\nレス"), ("coins", "使われずに\nたまっている"), ("money_bag", "作るのにも\nお金がかかる")]),
             tt=["理由は、カードやスマホで払う【キャッシュレス】が広がったこと。",
                 "それに、家にたまったままの1円玉がたくさんあるからだと言われています。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="1円を\nバカにしない", icon_="one_yen", sub="1円を笑う者は1円に泣く", on="笑う"),
             tt=["「1円を【笑う】者は、1円に泣く」。小さなお金も、集まれば大きなお金になります。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="家に1円玉\n何枚ある？", sub="コメントで教えて"),
             tt=["あなたの家には、1円玉が何枚ある？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="1円玉、もうほとんど作られていない!? 1円玉のひみつ【5歳でもわかる お金の歴史 #15】",
        shorts_title="1円玉、もうほとんど作ってない!? #shorts #お金の勉強",
        description=("平成のはじめには1年に28億枚も作られていた1円玉。今はほとんど作られていないって知っていましたか？"
                     "1円玉のひみつを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※製造枚数は年によって変わります。数字には諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #1円玉 #雑学 #豆知識"),
        tags=["1円玉", "硬貨", "キャッシュレス", "雑学", "豆知識", "お金の勉強", "わかりやすい"],
        tiktok_caption=("1円玉、もうほとんど作ってない!? 家に何枚ある？ #お金の勉強 #雑学 #豆知識 #1円玉\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
