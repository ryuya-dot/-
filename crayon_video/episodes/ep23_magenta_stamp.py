"""お金の歴史 #23 — 1セントの切手が約9億円!?（英領ギアナ1セント・マゼンタ）。ショートのみ。

※2021年6月 サザビーズ（ニューヨーク）で830万7000ドル。円換算は当時のレート（約110円）でおよそ9億円。
  少年が見つけて安く売った話は「と言われています」と表現。
"""

EPISODE = dict(
    slug="ep23_magenta_stamp",
    series="お金の歴史", number=23,
    header_short="切手1枚の値段",
    thumb=dict(text="切手1枚が\n9億円!?", icon="postage_stamp"),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a="postage_stamp", bb=("money_bag", dict(label="億")), a_label="切手1枚", b_label="約9億円!?",
                       a_on="切手", on="9億"),
             tt=["たった1枚の切手に、【約9億円】の値段がついたことがあります。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["postage_stamp"], text="もとの値段は1セント", sub="1856年 南アメリカで作られた"),
             tt=["1856年、南アメリカのイギリス領ギアナで、急いで作られた【1セント】の切手です。"]),
        dict(layout="people", music="main",
             args=dict(persons=[dict(shirt="green", mood="shock")], bubble="古い切手が\nあった！", speaker=0,
                       bubble_on="少年"),
             tt=["何年もあと、12歳の少年が、家の古い書類の中から見つけ、",
                 "地元のコレクターに、安く売ったと言われています。"]),
        dict(layout="stamp", music="build",
             args=dict(text="世界に\n1枚だけ", icon_="postage_stamp", sub="ほかに見つかっていない", on="1枚"),
             tt=["じつはこの切手、世界でたった【1枚】しか見つかっていないんです。"]),
        dict(layout="counter", music="build",
             args=dict(start=1, end=830700000, label="1セントが2021年のオークションで", unit="セント", icon_=("money_bag", dict(label="$")),
                       jp=True),
             tt=["そして2021年のオークションで、約【830万ドル】。",
                 "もとの値段の、なんと【8億倍】以上です。"]),
        dict(layout="list", music="reflect",
             args=dict(title="値段を決めるのは",
                       items=[("postage_stamp", "数が\n少ない"), (("person", dict(mood="greedy", shirt="orange")), "ほしい人が\n多い"),
                              ("coins", "もとの値段は\n関係ない")]),
             tt=["値段を決めるのは、もとの値段ではなく、【かずの少なさ】と、ほしい人の多さなんです。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="家に古い切手\nある？", sub="コメントで教えて"),
             tt=["あなたの家にも、古い切手、眠っていませんか？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="1セントの切手が約9億円!? 世界に1枚だけの切手【5歳でもわかる お金の歴史 #23】",
        shorts_title="1セントの切手が約9億円!? #shorts #お金の勉強",
        description=("1856年に南アメリカで作られた1セントの切手。世界に1枚しか見つかっていないこの切手は、"
                     "2021年のオークションで約830万ドル（当時のレートで約9億円）になりました。"
                     "値段が「数の少なさ」で決まる仕組みを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※見つかったときの話には諸説あります。円の金額は当時のレートでのおおよその数字です。"
                     "収集や投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #切手 #雑学 #オークション"),
        tags=["切手", "オークション", "希少価値", "お金の勉強", "雑学", "わかりやすい", "お金の歴史"],
        tiktok_caption="1セントの切手が約9億円!? 家に古い切手ある？ #お金の勉強 #雑学 #切手 #豆知識",
    ),
)
