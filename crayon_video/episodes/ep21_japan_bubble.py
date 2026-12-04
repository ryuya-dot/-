"""お金の歴史 #21 — 日本のバブル（1989年 日経平均3万8915円）。ショートのみ。"""

EPISODE = dict(
    slug="ep21_japan_bubble",
    series="お金の歴史", number=21,
    header_short="日本がいちばん浮かれた日",
    thumb=dict(text="株価が1年で\n4割消えた!?", icon="chart_down"),
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="1年で\n4割消えた!?", icon_="chart_down", sub="日本のバブル"),
             tt=["日本の株価が、たった1年で【4割】も消えた時代があります。"]),
        dict(layout="people", music="main",
             args=dict(persons=[dict(shirt="blue", mood="greedy", arms="up"), dict(shirt="orange", mood="greedy", arms="up"),
                                dict(shirt="green", mood="greedy", arms="up")],
                       bubble="土地は\n下がらない！", speaker=1, bubble_on="土地"),
             tt=["1980年代の後半、日本は景気がよく、株や【土地】の値段がどんどん上がりました。",
                 "「土地は下がらない」と、多くの人が信じていたんです。"]),
        dict(layout="icon_text", music="build",
             args=dict(icons=["house", "ship"], text="東京の土地で\nアメリカが買える？", sub="とまで言われた"),
             tt=["東京の土地を全部売れば、【アメリカ全土】が買える。そんな話まであったと言われています。"]),
        dict(layout="counter", music="build",
             args=dict(start=10000, end=38915, label="1989年の年末の日経平均", unit="円", icon_="chart_up",
                       geometric=False),
             tt=["そして1989年の年末、株価の目安の日経平均は、【3万8915円】という最高値をつけます。"]),
        dict(layout="counter", music="tense",
             args=dict(start=38915, end=23849, label="1年後の1990年の年末", unit="円", icon_="chart_down",
                       geometric=False),
             tt=["ところが1年後には、約【2万3849円】。たった1年で、およそ4割が消えました。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="上がり続ける\nものはない", icon_=("person", dict(mood="sad", arms="head")),
                       sub="このあと長い不景気へ", on="上がり"),
             tt=["このあと日本は、長い不景気に入ります。教訓は、【上がり続けるものはない】ということ。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="バブルの話\n聞いたことある？", sub="コメントで教えて"),
             tt=["家族からバブルの話、聞いたことある？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="株価が1年で4割消えた!? 日本のバブルとその終わり【5歳でもわかる お金の歴史 #21】",
        shorts_title="株価が1年で4割消えた!? 日本のバブル #shorts #お金の勉強",
        description=("1989年の年末、日経平均は3万8915円の最高値をつけました。ところが1年後には約2万3849円。"
                     "日本のバブルがふくらんで弾けるまでを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※「東京の土地でアメリカが買える」は当時言われた話で、数字には諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #バブル #日経平均 #お金の勉強"),
        tags=["お金の歴史", "バブル", "日本のバブル", "日経平均", "お金の勉強", "わかりやすい", "経済"],
        tiktok_caption="株価が1年で4割消えた日本のバブル…家族から話聞いたことある？ #お金の勉強 #バブル #歴史 #経済",
    ),
)
