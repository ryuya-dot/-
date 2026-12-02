"""お金の歴史 #17 — 月1000円のサブスク5つで10年60万円!? 身近なお金×数字。ショートのみ。

※特定のサービス名は出さない。金額は説明のための例。
"""

EPISODE = dict(
    slug="ep17_subscription",
    series="お金の歴史", number=17,
    header_short="サブスクの本当の値段",
    thumb=dict(text="サブスク5つで\n60万円!?", icon="card"),
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="10年で\n60万円!?", icon_="card", sub="月1000円のサブスク5つ"),
             tt=["月1000円のサブスクが5つ。それだけで、10年で【60万円】になります。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["card", "laptop"], text="サブスク＝毎月払い", sub="使わなくてもお金がかかる"),
             tt=["サブスクは、毎月決まったお金を払って、サービスを使い放題にする仕組み。",
                 "でも、【使わない月】もお金はかかります。"]),
        dict(layout="counter", music="build",
             args=dict(start=1000, end=60000, label="月1000円×5つを1年続けると", unit="円", icon_="coins",
                       geometric=False),
             tt=["1000円が5つで、1か月5000円。1年で【6万円】です。"]),
        dict(layout="counter", music="build",
             args=dict(start=60000, end=600000, label="それを10年続けると", unit="円", icon_="money_bag",
                       geometric=False),
             tt=["10年続けると【60万円】。ちょっとした旅行や、パソコンが買える金額です。"]),
        dict(layout="list", music="main",
             args=dict(title="今日できる見直し",
                       items=[("card", "入っている\nサブスクを書き出す"), (("person", dict(mood="smile")), "先月使ったか\nチェック"),
                              ("coins", "使ってないものは\n解約")]),
             tt=["まずは、入っているサブスクを全部書き出して、【先月使ったか】をチェック。",
                 "使っていないものから見直すだけで、お金は残ります。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="サブスク\nいくつ入ってる？", sub="コメントで教えて"),
             tt=["あなたはサブスク、いくつ入ってる？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="月1000円のサブスク5つで10年60万円!? サブスクの本当の値段【5歳でもわかる お金の歴史 #17】",
        shorts_title="サブスク5つで10年60万円!? #shorts #お金の勉強",
        description=("月1000円のサブスクも、5つ集まって10年続けると60万円。毎月払いの「見えにくい出費」を、"
                     "クレヨンで5歳でもわかるように解説します。\n\n"
                     "※金額は説明のための例です。投資や特定のサービスをすすめる・否定する動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #サブスク #節約 #家計"),
        tags=["サブスク", "節約", "家計", "固定費", "お金の勉強", "わかりやすい", "雑学"],
        tiktok_caption="サブスク5つで10年60万円!? あなたはいくつ入ってる？ #お金の勉強 #節約 #サブスク #家計",
    ),
)
