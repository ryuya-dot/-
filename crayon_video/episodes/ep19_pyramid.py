"""お金の歴史 #19 — 「2人誘うだけ」が必ず破綻する理由（ネズミ講）。ショートのみ。

※計算は単純化した理論値。特定の団体・人物には触れない。
"""

EPISODE = dict(
    slug="ep19_pyramid",
    series="お金の歴史", number=19,
    header_short="2人誘うだけの罠",
    thumb=dict(text="2人誘うだけ\nが破綻!?", icon=("person", dict(mood="shock", shirt="orange"))),
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="2人誘う\nだけ!?", icon_=("person", dict(mood="greedy", shirt="orange", arms="up")),
                       sub="必ず破綻する理由"),
             tt=["「友だちを2人誘うだけで、お金がもらえる」。この話、【必ず破綻】します。"]),
        dict(layout="people", music="light",
             args=dict(persons=[dict(shirt="blue"), dict(shirt="orange", mood="greedy"), dict(shirt="green")],
                       bubble="2人誘えば\nもうかるよ", speaker=1, bubble_on="誘"),
             tt=["お金を払って入り、自分が【2人】誘うと、その人たちのお金の一部がもらえる。",
                 "これが、ネズミ講と呼ばれる仕組みです。"]),
        dict(layout="counter", music="build",
             args=dict(start=2, end=130000000, label="2人ずつ増えると27段目で", unit="人", icon_="person", jp=True),
             tt=["1人が2人、2人が4人と、倍々に増えていくと、",
                 "たった27段目で、約【1億3000万人】。日本の人口をこえてしまいます。"]),
        dict(layout="stamp", music="tense",
             args=dict(text="最後の人が\n損をする", icon_=("person", dict(mood="sad", shirt="green", arms="head")),
                       sub="誘う人がいなくなる", on="最後"),
             tt=["すぐに誘える人がいなくなり、【最後に入った人たち】が、お金を払っただけで終わります。"]),
        dict(layout="icon_text", music="reflect",
             args=dict(icons=[("contract", dict(label="法律"))], text="日本では法律で禁止",
                       sub="1978年 無限連鎖講の防止に関する法律"),
             tt=["だから日本では、1978年に法律で【禁止】されました。「誘うだけでもうかる」には要注意です。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="誘われたら\nどう断る？", sub="コメントで教えて"),
             tt=["もし誘われたら、あなたはどう断る？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="「2人誘うだけ」が必ず破綻する理由【5歳でもわかる お金の歴史 #19】",
        shorts_title="「2人誘うだけ」が必ず破綻する理由 #shorts #お金の勉強",
        description=("「友だちを2人誘うだけでお金がもらえる」。倍々で増えると27段目で日本の人口をこえてしまう、"
                     "ネズミ講が必ず破綻する理由を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※人数は単純化した計算です。日本ではネズミ講は法律で禁止されています。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #詐欺 #ネズミ講 #雑学"),
        tags=["ネズミ講", "詐欺", "無限連鎖講", "お金の勉強", "雑学", "わかりやすい", "注意喚起"],
        tiktok_caption="「2人誘うだけ」が必ず破綻する理由…誘われたらどう断る？ #お金の勉強 #詐欺 #雑学 #注意喚起",
    ),
)
