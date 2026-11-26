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
