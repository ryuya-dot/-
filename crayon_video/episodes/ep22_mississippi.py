"""お金の歴史 #22 — ミシシッピ計画（1719〜1720 フランス）。ショートのみ。

※人物を悪く言わない。数字は諸説ありで「〜と言われる」。
"""

EPISODE = dict(
    slug="ep22_mississippi",
    series="お金の歴史", number=22,
    header_short="大富豪という言葉の生まれ",
    thumb=dict(text="株が1年で\n20倍!?", icon="chart_up"),
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="1年で\n20倍!?", icon_="chart_up", sub="300年前のフランス"),
             tt=["300年ほど前のフランスで、ある会社の株が、1年ほどで【20倍】になりました。"]),
        dict(layout="icon_text", music="main",
             args=dict(icons=[("printer", dict(label="お札")), ("banknote", dict(label="お札"))], text="お札をたくさん刷った",
                       sub="国の借金を返すため"),
             tt=["そのころのフランスは、大きな借金に困っていました。",
                 "そこで国は、紙の【お札】をたくさん刷って、お金を回そうとしたんです。"]),
        dict(layout="icon_text", music="build",
             args=dict(icons=["ship", "gold"], text="ミシシッピ会社", sub="アメリカで金がとれる？"),
             tt=["同じころ、アメリカのミシシッピで商売をする会社が作られ、",
                 "「向こうには【きん】がたくさんある」という話が広まりました。"]),
        dict(layout="counter", music="build",
             args=dict(start=500, end=10000, label="株の値段（リーブル）", unit="", icon_="chart_up",
                       geometric=False),
             tt=["刷られたお札で、みんながこの会社の株を買い、",
                 "500ほどだった値段が、【1万】近くまで上がったと言われています。"]),
        dict(layout="stamp", music="tense",
             args=dict(text="大富豪が\n生まれた", icon_=("person", dict(mood="greedy", arms="up")),
                       sub="「ミリオネア」という言葉", on="大富豪"),
             tt=["急にお金持ちになった人を呼ぶ【ミリオネア】という言葉は、このとき生まれたと言われています。"]),
        dict(layout="counter", music="tense",
             args=dict(start=10000, end=1000, label="1720年の年末には", unit="", icon_="chart_down",
                       geometric=False),
             tt=["でも、金はそれほど見つからず、1720年の年末には、【1000】ほどまで下がりました。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="あなたなら\n買った？", sub="コメントで教えて"),
             tt=["お札を刷りすぎると、お金の信用も消えてしまう。あなたなら買った？【コメント】で！"]),
    ],
    meta=dict(
        youtube_title="株が1年で20倍!? 300年前のミシシッピ計画【5歳でもわかる お金の歴史 #22】",
        shorts_title="株が1年で20倍!? 300年前のミシシッピ計画 #shorts #お金の勉強",
        description=("1719年のフランス。お札をたくさん刷り、ミシシッピ会社の株は500リーブルほどから1万近くまで上がりました。"
                     "そして1720年に崩れるまでを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※株価の数字や「ミリオネア」の語源には諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #バブル #ミシシッピ計画 #お金の勉強"),
        tags=["お金の歴史", "ミシシッピ計画", "バブル", "フランス", "お金の勉強", "わかりやすい", "世界史"],
        tiktok_caption="株が1年で20倍→暴落…300年前のミシシッピ計画 あなたなら買った？ #お金の勉強 #歴史 #世界史 #バブル",
    ),
)
