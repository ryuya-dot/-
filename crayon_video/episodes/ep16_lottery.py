"""お金の歴史 #16 — 宝くじ1等は2000万分の1!? 確率と払い戻しのしくみ。ショートのみ。

※購入をすすめたり、買う人をばかにしたりしない。数字は確認できたもの（1等2000万分の1、宝くじ全体の還元率約47%）。
"""

TICKET = ("contract", dict(label="宝くじ"))

EPISODE = dict(
    slug="ep16_lottery",
    series="お金の歴史", number=16,
    header_short="宝くじの確率",
    thumb=dict(text="1等は\n2000万分の1!?", icon=TICKET),
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="2000万分の1!?", icon_=TICKET, sub="年末ジャンボ1等の確率"),
             tt=["年末ジャンボ宝くじの1等が当たる確率は、【2000万分の1】と言われています。"]),
        dict(layout="people", music="light",
             args=dict(persons=[dict(shirt="blue"), dict(shirt="orange"), dict(shirt="green")],
                       bubble="東京と千葉の\nみんなの中から\nたった1人", speaker=1, bubble_on="東京"),
             tt=["これは、【東京都と千葉県】の人を全員集めた中から、たった1人が当たるくらいの確率です。"]),
        dict(layout="counter", music="build",
             args=dict(start=100, end=47, label="売れたお金のうち 当たりで戻るのは", unit="%", icon_="money_bag",
                       geometric=False),
             tt=["では、売れたお金のうち、当たりとして戻ってくるのはどれくらい？", "宝くじ全体では、だいたい【47%】と言われています。"]),
        dict(layout="list", music="main",
             args=dict(title="残りのお金はどこへ？",
                       items=[(TICKET, "当たりとして\n約半分"), ("house", "公共の事業\nなどに"), ("contract", "印刷や\n売る費用")]),
             tt=["残りの多くは、道路や公園など、みんなのための事業に使われたりしています。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="夢を買う\nお金", icon_=TICKET, sub="使いすぎに注意", on="夢"),
             tt=["だから宝くじは、もうけるためというより、【夢を買う】楽しみ。", "使いすぎないことが大事です。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="宝くじ\n買う？買わない？", sub="コメントで教えて"),
             tt=["あなたは宝くじ、買う派？買わない派？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="宝くじ1等は2000万分の1!? 確率と払い戻しのしくみ【5歳でもわかる お金の歴史 #16】",
        shorts_title="宝くじ1等は2000万分の1!? #shorts #お金の勉強",
        description=("年末ジャンボ宝くじの1等が当たる確率と、売れたお金のうち当たりとして戻ってくる割合を、"
                     "クレヨンで5歳でもわかるように解説します。\n\n"
                     "※還元率は宝くじ全体のおおよその数字で、年や種類によって変わります。購入や投資をすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #宝くじ #確率 #雑学"),
        tags=["宝くじ", "年末ジャンボ", "確率", "還元率", "お金の勉強", "雑学", "わかりやすい"],
        tiktok_caption=("宝くじ1等は2000万分の1!? 買う派？買わない派？ #お金の勉強 #宝くじ #雑学 #確率\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
