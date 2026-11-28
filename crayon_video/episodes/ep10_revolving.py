"""お金の歴史 #10 — 毎月1万円なのに終わらない？ リボ払いのしくみ。ショートのみ。

※特定のカード会社には触れない。数字は年15%・元金定額方式の一般的な試算例。
"""

EPISODE = dict(
    slug="ep10_revolving",
    series="お金の歴史", number=10,
    header_short="リボ払いのしくみ",
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="毎月1万円\nなのに…", icon_="card", sub="なかなか終わらない!?"),
             tt=["毎月1万円ずつ返しているのに、【なかなか終わらない】。それがリボ払いです。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["card", "coin"], text="毎月の支払いが一定", sub="これがリボ払い"),
             tt=["リボ払いは、使った金額に関係なく、毎月【決まった金額】だけ払う方法。",
                 "毎月がラクに見えるのが特徴です。"]),
        dict(layout="stamp", music="build",
             args=dict(text="残りに\n手数料", icon_="money_bag", sub="1年で15%くらいが多い", on="手数料"),
             tt=["でも、払い終わっていない残りの金額には、毎月【手数料】がかかります。",
                 "その手数料は、1年で15%くらいのことが多いんです。"]),
        dict(layout="counter", music="tense",
             args=dict(start=300000, end=358125, label="30万円を月1万円ずつ返すと 合計", unit="円", icon_="card",
                       geometric=False),
             tt=["たとえば30万円の買い物を、毎月1万円ずつ返すと、終わるまでに【30か月】。",
                 "手数料は約【5万8000円】、合計で約35万8000円も払うことになります。"]),
        dict(layout="list", music="reflect",
             args=dict(title="使うならここをチェック",
                       items=[("card", "残りがいくらか\n毎月見る"), ("chart_down", "手数料の\n割合を知る"),
                              ("coin", "早めに多めに\n返す")]),
             tt=["使うなら、【残りがいくらか】を毎月見ること。", "早めに多めに返せば、手数料はぐっと少なくなります。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="一回払いとリボ払い\nどっち派？", sub="コメントで教えて"),
             tt=["あなたは、一回払い派？それとも、リボ払い派？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="毎月1万円なのに終わらない!? リボ払いのしくみ【5歳でもわかる お金の歴史 #10】",
        shorts_title="毎月1万円なのに終わらない!? リボ払いのしくみ #shorts #お金の勉強",
        description=("毎月の支払いが一定で便利なリボ払い。でも、残りの金額には手数料がかかります。"
                     "30万円を月1万円ずつ返す例で、しくみをクレヨンで5歳でもわかるように解説します。\n\n"
                     "※金額は年15%・元金定額方式で計算した例です。実際の手数料や計算方法はカード会社・契約によって異なります。"
                     "投資や特定のサービスをすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #リボ払い #クレジットカード #節約"),
        tags=["リボ払い", "クレジットカード", "手数料", "お金の勉強", "節約", "家計", "わかりやすい", "雑学"],
        tiktok_caption=("毎月1万円なのに終わらない…一回払い派？リボ払い派？ #お金の勉強 #リボ払い #節約 #雑学\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
