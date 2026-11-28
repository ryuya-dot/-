"""お金の歴史 #7 — 同じハンバーガーが500円から750円に？ 円高・円安のしくみ。ショートのみ。"""

EPISODE = dict(
    slug="ep07_yen",
    series="お金の歴史", number=7,
    header_short="円安ってなに？",
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a="burger", bb="burger", a_label="500円", b_label="750円", sign="→", a_on="500", on="750"),
             tt=["アメリカの5ドルのハンバーガーが、日本円で【500円】から【750円】に。",
                 "お店は何も変えていないのに、なぜでしょう？"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["dollar", "coin"], text="1ドル ＝ 何円？", sub="これが「為替」"),
             tt=["アメリカのお金のドルと、日本のお金の円。", "この二つを交換するときの比率を、【為替】と言います。"]),
        dict(layout="counter", music="build",
             args=dict(start=100, end=150, label="1ドルに交換するのに必要な円", unit="円", icon_="dollar",
                       geometric=False),
             tt=["1ドルに交換するのに、100円でよかったのが、【150円】必要になった。",
                 "これが【円安】。円の力が弱くなった、ということです。"]),
        dict(layout="list", music="main",
             args=dict(items=[("burger", "外国の物が\n高くなる"), (("person", dict(mood="sad")), "海外旅行も\n高くなる"),
                              ("ship", "外国に売る会社は\nうれしいことも")]),
             tt=["円安だと、外国の物や海外旅行は高くなります。",
                 "でも、外国に物を売る会社には、【うれしいこと】もあるんです。"]),
        dict(layout="stamp", music="main",
             args=dict(text="円高は\nその反対", icon_="burger", sub="外国の物が安くなる", color="blue", on="円高"),
             tt=["反対に、少ない円でドルに交換できるのが【円高】。外国の物が安くなります。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="円高と円安\nどっちがうれしい？", sub="コメントで教えて"),
             tt=["あなたにとって、円高と円安、どっちがうれしい？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="同じハンバーガーが500円から750円に？円安のしくみ【5歳でもわかる お金の歴史 #7】",
        shorts_title="同じハンバーガーが750円に!? 円安ってなに？ #shorts #お金の勉強",
        description=("ニュースでよく聞く「円安」「円高」。同じハンバーガーの値段が変わる例で、"
                     "為替のしくみをクレヨンで5歳でもわかるように解説します。\n\n"
                     "※金額は説明のための例です。投資をすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #円安 #円高 #為替"),
        tags=["円安", "円高", "為替", "お金の勉強", "お金の歴史", "経済", "わかりやすい", "雑学"],
        tiktok_caption=("同じハンバーガーが750円に!? 円高と円安どっちがうれしい？ #お金の勉強 #円安 #雑学 #経済\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
