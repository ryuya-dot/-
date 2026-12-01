# 白鳴アーカイブ（アナログホラー短編シリーズ）

映像・音・音声をすべてプログラムで生成する、縦型（720×1280）のアナログホラー動画シリーズ。
世界観と10話分の企画は Claude Docs の企画書「「緊急放送」シリーズ 世界観・10話企画案」を参照。

## 必要なもの

- Python 3.10+
- ffmpeg
- 日本語フォント：IPAゴシック（`/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf`）、Unifont JP（`/usr/share/fonts/opentype/unifont/unifont_jp.otf`）
- `pip install -r requirements.txt`（合成音声に pyopenjtalk を使用。初回実行時に辞書をダウンロード）

## 書き出し

```sh
python3 episodes/ep01_kinkyu.py   # → out/ep01_kinkyu.mp4
python3 episodes/ep02_tenko.py    # → out/ep02_tenko.mp4
python3 episodes/ep03_rusuden.py  # → out/ep03_rusuden.mp4
python3 episodes/ep04_teiten.py   # → out/ep04_teiten.mp4
```

第1引数で出力先フォルダを変えられます。1本あたり、4コアのマシンで2〜5分かかります。

## 構成

| ファイル | 内容 |
| --- | --- |
| `lib/ghost.py` | 怪異「ヨビゴエ」の描画：濡れた長い髪と長すぎる腕の全身像、陰影つきの水死体の顔、真下から見上げる顔、レンズの水滴、濡れた足跡 |
| `lib/common.py` | 共通部品：VHS加工、画面表示（PLAY/STOP など）、テープラベル、効果音、合成音声と電話・放送風の加工、ミキサー、書き出し |
| `episodes/ep01_kinkyu.py` | #01「緊急放送」 |
| `episodes/ep02_tenko.py` | #02「点呼」 |
| `episodes/ep03_rusuden.py` | #03「留守番電話」 |
| `episodes/ep04_teiten.py` | #04「定点カメラ」 |

## シリーズ共通の約束事

- 冒頭は「PLAY ▶」→ テープラベル（提供者のイニシャルは K・A・E・S・H・I・T・E の順）
- 2:14、緑の非常口灯、白く光る2つの目をどこかに入れる
- 差し込み映像は1話に1回（2フレーム）
- 激しい点滅は入れない（1秒に3回以上の明滅は避ける）。大音量の場面は1話に1回まで

## 静止画プレビュー

動画を書き出さずに、指定した秒数の静止画だけを確認できます（数秒〜数十秒で終わります）。

```sh
PREVIEW="8,20,36" python3 episodes/ep04_teiten.py /tmp/preview
```
