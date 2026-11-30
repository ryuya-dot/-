# クレヨン解説動画ジェネレーター

「お金や経済の話を、クレヨンの落書きで5歳でもわかるように解説する」タイプの動画を、
Pythonだけで自動生成するツールです。

- 紙のような背景に、クレヨン風のざらついた線と塗りで絵を描く
- 線がナレーションに合わせて描き足されていき、手描きアニメのように少し揺れる
- 冒頭は「掴み」用のテンポの速いシーン（画面の揺れ・ズーム・フラッシュ・効果音）
- ナレーションは女性ボイス「Mei」（MMDAgent）＋温かみを出す音声処理（高音を丸め、中低音を足し、軽い残響）
- BGMはローファイ調で、プログラムで合成（エレピ、ベース、ブラシドラム、カリンバ、レコードのノイズ）。
  シーンごとに雰囲気を変えられ（hook / main / light / build / tense / reflect）、声が入ると自動で音量を下げる
- 効果音も合成（impact / whoosh / fall / pop / ding / stamp と、描いている間のクレヨンの音）
- 手書き風フォント（Yomogi、SIL OFL）で字幕と文字を入れる
- 1920×1080 / 24fps の MP4 とサムネイル PNG を出力

## 使い方

```bash
pip install pyopenjtalk numpy pillow scipy   # ffmpeg も必要
python make_video.py episodes/tulip_mania.py          # → out/tulip_mania.mp4
python make_video.py episodes/tulip_mania.py --still 30   # 30秒地点の静止画だけ確認
python make_video.py episodes/tulip_mania.py --scene 4    # 4番目のシーンだけ書き出し
```

声の調整：`--voice mei_happy`（明るめ）、`--speed 0.9`（ゆっくり）、`--pitch -2`（低め）。
BGMや効果音を外す場合は `--no-music` / `--no-sfx` を付けます。

自分の声や VOICEVOX などで作った音声を使う場合は、`01_01.wav`（シーン番号_文番号）の形式で
フォルダに置き、`--voice-dir そのフォルダ` を付けて実行します。ファイルがない文だけ自動音声になります。

## 1本の台本から YouTube 版と TikTok 版を同時に作る（おすすめ）

`episodes/ep02_newton.py` のように `EPISODE = dict(...)` 形式で書くと、同じ台本から
YouTube用（1920×1080・2〜3分）と TikTok/ショート用（1080×1920・40〜50秒）を自動でレイアウトして作ります。

```bash
python make_video.py episodes/ep02_newton.py                  # 両方 → out/ep02_newton_long.mp4（横型ロング） / _short.mp4（縦型ショート）
python make_video.py episodes/ep02_newton.py --format tiktok  # 片方だけ
python make_video.py episodes/ep02_newton.py --format tiktok --sheet   # 全シーンの完成形を1枚で確認
for e in episodes/ep0*.py; do python make_video.py $e; done   # まとめて書き出し
```

サムネイル（`*_thumb.png`）と、YouTube タイトル・説明文・タグ・TikTok キャプションをまとめた
投稿用テキスト `*_long_post.txt` / `*_short_post.txt`（どの欄に何を貼るか書いてある）も一緒に出力されます。

台本の書き方：
- 1つの `beat`（場面）に `layout` と、YouTube用ナレーション `yt=[...]`、TikTok用ナレーション `tt=[...]` を書く
  （片方を省くと、その形式ではその場面を飛ばす）
- `hook=True` の場面は冒頭の掴み用（テンポが速く、すぐ絵が出る）
- ナレーションの `【言葉】` は字幕で赤字＋マーカーになる
- `on="言葉"` を付けると、その言葉を読み上げた瞬間に文字がドンと出る
- レイアウト：`stamp`（大きな文字）/ `versus`（A＝B）/ `counter`（数字カウントアップ）/ `chart`（上昇・暴落）/
  `people`（人物と吹き出し）/ `list`（3ステップ）/ `icon_text` / `question`（最後のコメント誘導）
- アイコン：tulip, house, person, newton, money_bag, coin, coins, dollar, ship, windmill, contract, pizza, pizzas,
  btc, apple, banknote, printer, bread, laptop, chart_up, chart_down, question, burst

ネタ候補とバズ要素のチェックリストは `TOPICS.md` にあります。

### サムネイル

書き出し時に `thumbnail.py` が、黄色背景＋集中線＋極太の縁取り文字＋大きなアイコン＋シリーズ名の帯で
インパクトのあるサムネイル（横型ロング用 / 縦型ショートのカバー用）を自動で作ります。
文字とアイコンは EPISODE の `thumb=dict(text="ゴミの中に\n1000億円!?", icon="landfill")` で指定
（省略すると冒頭の場面の文字とアイコンを使います）。サムネイルだけ作り直す場合：
`python thumbnail.py episodes/ep12_lost_bitcoin.py --format tiktok`

### 読み間違いチェック

```bash
python check_readings.py episodes/ep05_xxx.py            # 全ナレーションの読み（カタカナ）を表示
python check_readings.py episodes/ep05_xxx.py --flagged  # 要注意の単語を含む行だけ
```

音声合成がどう読むかを1文ずつ表示し、過去に間違えた単語や読みが複数ある単語（「何で」「〜方」「大事」など）、英字を ⚠ で知らせます。
間違っていたら台本をひらがなや別の言い方に直して再チェックします。

### 競合調査ツール

```bash
python research_tool.py "お金 雑学" "お金の歴史" "経済 解説 ショート" --period month -n 15
```

YouTube で伸びている動画（再生数・高評価・コメント・長さ・投稿日・URL）を再生数順に一覧します。
**公式の YouTube Data API だけを使います**（無料。環境に www.googleapis.com 宛ての鍵が必要）。
YouTube・TikTok のページを自動で読み取ることは規約違反なので行いません。鍵がなければ何も取得しません。

**制作ルール（規約・法律・費用）は `RULES.md` を必ず読むこと。**


## TikTok / ショート版（縦型）

```bash
python make_video.py episodes/tulip_mania_short.py   # → out/tulip_mania_short.mp4（1080×1920、約43秒）
```

エピソードファイルに `SIZE = (1080, 1920)` を書くと縦型になります。`SUBTITLE`（字幕の大きさ・位置）と
`HEADER`（画面上部にずっと出す一言）も設定できます。アプリのボタンと重ならないよう、絵は y=300〜1300 の範囲に置きます。

## 新しい回を作る

`episodes/tulip_mania.py` をコピーして `scenes()` を書き換えます。1シーン＝1ページで、

- `sentences`：ナレーション（1文ごとに字幕になる）
- `elements`：描く絵。`at=S(i, 秒)` で「i番目の文が始まって何秒後に描き始めるか」、`dur` で描く時間を指定。
  `sfx="impact"` で効果音、`shake=20, punch=0.06, flash=0.4` で揺れ・ズーム・フラッシュ、`until=S(i)` で絵を消す
- `music`：そのシーンのBGMの雰囲気。`voice=dict(speed=1.0, half_tone=-1.5)` でシーンごとに声を変えられる

使える絵は `shapes.py` にあります（チューリップ、人、家、船、風車、コイン、お金の袋、グラフ、矢印、
契約書、爆発マークなど）。新しい絵は `Stroke`（線や塗り）と `Text` を組み合わせて追加できます。

## クレジット

- 音声：HTS Voice "Mei"（Copyright (c) 2009-2013 Nagoya Institute of Technology, MMDAgent Project Team、CC BY 3.0）。
  動画の概要欄にもこのクレジットを書いてください。
- フォント：Yomogi（SIL Open Font License 1.1）
