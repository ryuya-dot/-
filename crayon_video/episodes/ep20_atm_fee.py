"""お金の歴史 #20 — ATM手数料220円を週1回で10年11万円!? 身近なお金×数字。ショートのみ。

※手数料は銀行・時間帯でちがう。金額は説明のための例。
"""

EPISODE = dict(
    slug="ep20_atm_fee",
    series="お金の歴史", number=20,
    header_short="ATM手数料の本当の値段",
    thumb=dict(text="ATM手数料で\n11万円!?", icon="bank"),
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="10年で\n11万円!?", icon_="bank", sub="ATM手数料220円を週1回"),
             tt=["ATMの手数料、たった220円。でも週に1回払うと、10年で【11万円】をこえます。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["bank", "coins"], text="手数料＝引き出す料金", sub="時間や曜日で高くなることも"),
             tt=["手数料は、お金を引き出すときにかかる料金。",
                 "銀行によっては、夜や休みの日に引き出すと【高く】なります。"]),
        dict(layout="counter", music="build",
             args=dict(start=220, end=11440, label="220円×週1回を1年続けると", unit="円", icon_="coins",
                       geometric=False),
             tt=["1年は52週。220円が52回で、1年に【1万1440円】です。"]),
        dict(layout="counter", music="build",
             args=dict(start=11440, end=114400, label="それを10年続けると", unit="円", icon_="money_bag",
                       geometric=False),
             tt=["10年続けると【11万4400円】。自分のお金を引き出すだけで、これだけ消えます。"]),
        dict(layout="list", music="main",
             args=dict(title="今日からできること",
                       items=[("bank", "無料の時間を\n調べる"), ("card", "まとめて\n引き出す"),
                              ("coins", "使う分を\n先に決める")]),
             tt=["まずは、自分の銀行で【無料になる時間】を調べること。",
                 "そして、こまめに引き出さず、使う分をまとめて引き出すだけで変わります。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="手数料\n払ってる？", sub="コメントで教えて"),
             tt=["あなたは最近、手数料を払った？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="ATM手数料220円を週1回で10年11万円!? 手数料の本当の値段【5歳でもわかる お金の歴史 #20】",
        shorts_title="ATM手数料で10年11万円!? #shorts #お金の勉強",
        description=("ATMの手数料220円も、週に1回払うと1年で1万1440円、10年で11万円をこえます。"
                     "小さな手数料の積み重ねを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※手数料は銀行・時間帯・利用回数によってちがいます。金額は説明のための例です。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #節約 #ATM #手数料"),
        tags=["ATM", "手数料", "節約", "家計", "お金の勉強", "わかりやすい", "雑学"],
        tiktok_caption="ATM手数料で10年11万円!? あなたは払ってる？ #お金の勉強 #節約 #ATM #家計",
    ),
)
