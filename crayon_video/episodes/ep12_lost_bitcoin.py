"""お金の歴史 #12 — ゴミ捨て場に眠るビットコインの鍵。ショートのみ。

※本人の名前は出さず「イギリスのある男性」とする。からかう言い方をしない。
"""

EPISODE = dict(
    slug="ep12_lost_bitcoin",
    series="お金の歴史", number=12,
    header_short="ゴミ捨て場の1000億円!?",
    beats=[
        dict(layout="stamp", hook=True,
             args=dict(text="ゴミの中に\n1000億円!?", icon_="landfill", sub="本当にあった話"),
             tt=["ゴミ捨て場のどこかに、一時は【1000億円】をこえる価値のものが眠っていると言われています。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["hdd", "btc"], text="2013年 イギリス", sub="ハードディスクを捨ててしまった"),
             tt=["2013年、イギリスのある男性が、古い【ハードディスク】をうっかり捨ててしまいました。"]),
        dict(layout="versus", music="light",
             args=dict(a="hdd", bb="btc", a_label="開けるための鍵", b_label="8000ビットコイン", sign="→", on="8000"),
             tt=["その中には、【8000ビットコイン】を使うための、大事なパスワードが入っていたんです。",
                 "ビットコインは、ネットの中だけにあるお金。鍵がないと、だれも使えません。"]),
        dict(layout="counter", music="build",
             args=dict(start=1000, end=100000000000, label="8000ビットコインの価値（一時）", unit="円", icon_="btc", jp=True),
             tt=["その後ビットコインの値段は大きく上がり、価値は一時、【1000億円】をこえるほどになりました。"]),
        dict(layout="stamp", music="tense",
             args=dict(text="掘り出せない", icon_="landfill", sub="2025年 裁判で認められず", on="掘り"),
             tt=["男性はゴミ捨て場を【掘り出したい】と訴えましたが、2025年、イギリスの裁判所は認めませんでした。",
                 "環境への影響などが理由とされています。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="あなたなら\nあきらめる？", sub="コメントで教えて", icon_="hdd"),
             tt=["大事なパスワードは、紙にも書いて安全な場所に保管しよう。", "あなたなら、あきらめる？それとも探し続ける？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="ゴミ捨て場に1000億円!? 捨てられたビットコインの鍵【5歳でもわかる お金の歴史 #12】",
        shorts_title="ゴミ捨て場に1000億円!? 捨てたハードディスク #shorts #お金の勉強",
        description=("2013年、イギリスで、8000ビットコインのパスワードが入ったハードディスクが捨てられてしまいました。"
                     "ネットのお金と「鍵」の大切さを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※価値はビットコインの値段によって大きく変わります。数字には諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：HTS Voice \"Mei\"（Copyright (c) 2009-2013 Nagoya Institute of Technology, CC BY 3.0）\n"
                     "フォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #ビットコイン #雑学 #仮想通貨"),
        tags=["ビットコイン", "ハードディスク", "パスワード", "暗号資産", "お金の勉強", "雑学", "わかりやすい"],
        tiktok_caption=("ゴミ捨て場に1000億円!? あなたならあきらめる？ #お金の勉強 #ビットコイン #雑学 #仮想通貨\n\n"
                        "音声：HTS Voice Mei（名古屋工業大学 MMDAgent, CC BY 3.0）"),
    ),
)
