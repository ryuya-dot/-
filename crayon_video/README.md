# クレヨン解説動画ジェネレーター

「お金や経済の話を、クレヨンの落書きで5歳でもわかるように解説する」タイプの動画を、
Pythonだけで自動生成するツールです。

- 紙のような背景に、クレヨン風のざらついた線と塗りで絵を描く
- 線がナレーションに合わせて描き足されていき、手描きアニメのように少し揺れる
- 日本語ナレーションをオフラインで音声合成（pyopenjtalk）
- 手書き風フォント（Yomogi、SIL OFL）で字幕と文字を入れる
- 1920×1080 / 24fps の MP4 とサムネイル PNG を出力

## 使い方

```bash
pip install pyopenjtalk numpy pillow   # ffmpeg も必要
python make_video.py episodes/tulip_mania.py          # → out/tulip_mania.mp4
python make_video.py episodes/tulip_mania.py --still 30   # 30秒地点の静止画だけ確認
python make_video.py episodes/tulip_mania.py --scene 4    # 4番目のシーンだけ書き出し
```

自分の声や VOICEVOX などで作った音声を使う場合は、`01_01.wav`（シーン番号_文番号）の形式で
フォルダに置き、`--voice-dir そのフォルダ` を付けて実行します。ファイルがない文だけ自動音声になります。

## 新しい回を作る

`episodes/tulip_mania.py` をコピーして `scenes()` を書き換えます。1シーン＝1ページで、

- `sentences`：ナレーション（1文ごとに字幕になる）
- `elements`：描く絵。`at=S(i, 秒)` で「i番目の文が始まって何秒後に描き始めるか」、`dur` で描く時間を指定

使える絵は `shapes.py` にあります（チューリップ、人、家、船、風車、コイン、お金の袋、グラフ、矢印、
契約書、爆発マークなど）。新しい絵は `Stroke`（線や塗り）と `Text` を組み合わせて追加できます。
