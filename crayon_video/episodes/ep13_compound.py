"""お金の歴史 #13 — 「アインシュタインの名言」は本当？ 複利のふしぎ。ショートのみ。

※数字は説明のための計算例（年5%で30年）。投資をすすめない。借金にも同じ力が働くことを必ず入れる。
"""

EPISODE = dict(
    slug="ep13_compound",
    series="お金の歴史", number=13,
    header_short="複利ってなに？",
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="その名言\nウソかも!?", icon_=("person", dict(shirt="blue", mood="shock")),
                       sub="「複利は人類最大の発明」"),
             tt=["「複利は人類最大の発明だ」。アインシュタインの名言として有名ですが、実は【言った証拠がない】んです。"]),
        dict(layout="versus", music="light",
             args=dict(a=("coin", dict(label="元")), bb="coins", a_label="単利", b_label="複利", sign="≠",
                       on="利息にも"),
             tt=["単利は、最初のお金だけに利息がつくこと。",
                 "複利は、ついた【利息にも】、また利息がつくことです。"]),
        dict(layout="counter", music="build",
             args=dict(start=100, end=432, label="100万円が年5%で30年たつと", unit="万円", icon_="money_bag",
                       geometric=True),
             tt=["たとえば100万円が、毎年5%ずつ増えたとすると、単利なら30年で250万円。",
                 "でも複利なら、約【432万円】。差は180万円以上です。"]),
        dict(layout="stamp", music="main",
             args=dict(text="72の法則", icon_="chart_up", sub="72 ÷ 増える% ＝ 2倍になる年数", on="72"),
             tt=["お金が2倍になる年数は、【72】を、増える割合でわるとだいたい分かります。",
                 "1年に5%なら、約14年で2倍です。"]),
        dict(layout="stamp", music="tense",
             args=dict(text="借金にも\n同じ力", icon_="card", sub="返さないと雪だるま式", on="借金"),
             tt=["でも気をつけて。この力は、【借金】にも同じように働きます。返さずにいると、雪だるまのようにふくらむんです。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="複利は\n味方？敵？", sub="コメントで教えて"),
             tt=["あなたにとって、複利は味方？それとも敵？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="「アインシュタインの名言」はウソ!? 複利のふしぎ【5歳でもわかる お金の歴史 #13】",
        shorts_title="アインシュタインの名言はウソ!? 複利のしくみ #shorts #お金の勉強",
        description=("「複利は人類最大の発明」というアインシュタインの名言は、言った証拠が見つかっていないと言われています。"
                     "単利と複利のちがい、72の法則、そして借金にも働く複利の力を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※数字は説明のための計算例です。名言の出どころには諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #複利 #72の法則 #雑学"),
        tags=["複利", "単利", "72の法則", "アインシュタイン", "お金の勉強", "雑学", "わかりやすい"],
        tiktok_caption=("アインシュタインの名言はウソ!? 複利は味方？敵？ #お金の勉強 #複利 #雑学 #豆知識\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
