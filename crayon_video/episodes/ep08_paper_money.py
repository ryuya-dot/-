"""お金の歴史 #8 — お金が重すぎて紙のお金が生まれた（宋の交子）。ショートのみ。"""

EPISODE = dict(
    slug="ep08_paper_money",
    series="お金の歴史", number=8,
    header_short="紙のお金はなぜ生まれた？",
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="お金が\n重すぎた!?", icon_="iron_coins", sub="紙のお金のはじまり"),
             tt=["お金が【重すぎて】、世界で最初の紙のお金が生まれたと言われています。"]),
        dict(layout="counter", music="light",
             args=dict(start=1, end=1000, label="鉄のお金を1000枚集めると…", unit="枚", icon_="iron_coins",
                       geometric=False),
             tt=["今から1000年ほど前、中国の宋という国の四川地方では、【鉄のお金】が使われていました。",
                 "でも鉄のお金は重く、1000枚で【十数キロ】にもなったと言われています。"]),
        dict(layout="versus", music="main",
             args=dict(a="iron_coins", bb=("contract", dict(label="預かり")), a_label="鉄のお金を預ける", b_label="あずかり証",
                       sign="→", on="あずかり"),
             tt=["そこで商人たちは、鉄のお金をお店に預けて、代わりに紙の【あずかり証】をもらうようにしました。"]),
        dict(layout="stamp", music="main",
             args=dict(text="紙が\nお金に！", icon_=("banknote", dict(label="交子")), sub="1023年ごろ 国が発行",
                       on="こうし"),
             tt=["この紙が、そのまま買い物に使われるようになったのが、【こうし】と呼ばれるお金。",
                 "1023年ごろには、国が発行するようになったとされています。"]),
        dict(layout="chart", music="tense",
             args=dict(kind="crash", label="紙のお金の価値", note="刷りすぎ", note_on="刷り"),
             tt=["ところが、その後の国は、お金が足りなくなるたびに紙のお金を【刷りすぎて】、",
                 "価値がどんどん下がっていきました。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="重い鉄と軽い紙\nどっちがいい？", sub="コメントで教えて", icon_=("banknote", dict(label="交子"))),
             tt=["持ち歩くなら、重いけど価値が変わりにくい鉄と、軽いけど刷りすぎが心配な紙。",
                 "あなたはどっち？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="お金が重すぎて紙のお金が生まれた!? 世界最初の紙幣【5歳でもわかる お金の歴史 #8】",
        shorts_title="お金が重すぎて紙のお金が生まれた!? #shorts #お金の勉強",
        description=("世界で最初の紙のお金とされる、宋の時代の「交子」。重すぎる鉄のお金から紙のお金が生まれ、"
                     "そして刷りすぎで価値を失うまでを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※年代や重さには諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #紙幣 #雑学 #お金の勉強"),
        tags=["お金の歴史", "紙幣", "交子", "世界最初の紙幣", "雑学", "お金の勉強", "わかりやすい"],
        tiktok_caption=("お金が重すぎて生まれた紙のお金…あなたは鉄と紙どっち？ #お金の勉強 #雑学 #歴史 #豆知識\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
