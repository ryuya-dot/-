#!/usr/bin/env python3
"""Show how the TTS will read every narration line, and flag likely misreadings.

usage:
  python check_readings.py episodes/ep05_xxx.py            # all lines (YouTube + TikTok)
  python check_readings.py episodes/ep05_xxx.py --flagged  # only lines that need a look

With the Kokoro voice (default) each line shows the normalised text and the phonemes Kokoro will say
(romaji-like: e.g. "okane" = おかね). Read every line. If a word is read wrong, rewrite it in the script (hiragana,
a different word, or the reading the TTS gets right) and run this again.
"""
import argparse
import importlib.util
import re
import sys

import os

import pyopenjtalk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio  # noqa: E402

KOKORO = audio.DEFAULT_VOICE.startswith(("jf_", "jm_"))

# Words the TTS has misread before, or that have several readings. Matching lines are flagged.
# (word, what to check / how it was fixed)
RISKY = [
    ("何で", "なんで（理由）/ なにで（手段）を区別。手段なら「なにで」とひらがなで"),
    ("何の", "なんの / なにの"),
    ("け方", "「負け方」が「マケホー」になった例あり →「負けかた」"),
    ("り方", "「〜り方」がホーになっていないか（やり方・作り方など）"),
    ("い方", "「〜い方」がホーになっていないか（使い方・言い方など）"),
    ("生物", "セイブツ / ナマモノ"),
    ("金星", "キンセイ / キンボシ"),
    ("刷ら", "「刷られたら」が「ズラレタラ」になった例あり →「印刷されたら」"),
    ("大事", "ダイジ / オーゴト"),
    ("一日", "イチニチ / ツイタチ"),
    ("今日", "キョー / コンニチ"),
    ("明日", "アシタ / アス / ミョーニチ"),
    ("上手", "ジョーズ / ウワテ"),
    ("行った", "イッタ / オコナッタ"),
    ("市場", "シジョー / イチバ"),
    ("最中", "サイチュー / モナカ"),
    ("見物", "ケンブツ / ミモノ"),
    ("人気", "ニンキ / ヒトケ"),
    ("色紙", "シキシ / イロガミ"),
    ("大家", "オーヤ / タイカ"),
    ("重複", "チョーフク / ジューフク"),
    ("人", "「1人」→いちにん等（ひとり・ふたりは自動変換済み）。「3人」以上や「何人」を確認"),
    ("宝物", "「宝物」が「ホーモツ」になった例あり → 子ども向けなら「たからもの」"),
    ("交子", "「交子」が「トモコ」になった例あり → ひらがなで「こうし」"),
    ("十分", "「十分」がジュップン/ジューフン（Kokoro）になる →「じゅうぶん」"),
    ("や会社", "「〜や会社」が「ヤガイシャ」になった例あり →「〜や、会社」"),
]
LATIN = re.compile(r"[A-Za-z]{2,}")
SYMBOLS = re.compile(r"[=＝÷×→＋+]")  # 記号は読まれない・変に読まれることがある
PERCENT_YEAR = re.compile(r"年\d+(\.\d+)?[%％]")  # 「年15%」がトシ…と読まれた例あり


def load(path):
    spec = importlib.util.spec_from_file_location("ep", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.EPISODE


def check(path, flagged_only=False):
    ep = load(path)
    n_flag = 0
    print(f"# {ep['slug']}")
    for i, beat in enumerate(ep["beats"]):
        for key, label in (("yt", "YouTube"), ("tt", "TikTok")):
            for text in beat.get(key, []):
                clean = text.replace("【", "").replace("】", "")
                if KOKORO:
                    # what the Kokoro voice will actually say (romaji-like phonemes after normalisation)
                    kana = audio.kokoro_normalize(clean) + "\n     音素: " + audio.kokoro_phonemes(clean)
                else:
                    kana = pyopenjtalk.g2p(clean, kana=True)
                notes = [f"「{w}」: {why}" for w, why in RISKY if w in clean]
                if PERCENT_YEAR.search(clean):
                    notes.append("「年〇%」が「トシ〜」と読まれた例あり →「1年で〇%」「年率〇%」")
                if SYMBOLS.search(clean):
                    notes.append("記号（＝ ÷ など）はナレーションで読まれないことがある → 言葉で書く")
                if LATIN.search(clean):
                    notes.append("英字があります（読み方を確認。カタカナにすると確実）")
                if flagged_only and not notes:
                    continue
                n_flag += bool(notes)
                mark = "⚠" if notes else " "
                print(f"{mark} beat{i} {label}: {clean}\n     読み: {kana}")
                for nt in notes:
                    print(f"     確認: {nt}")
    print(f"\n要確認の行: {n_flag}（⚠ の行は読みを必ず目で確認）")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episodes", nargs="+")
    ap.add_argument("--flagged", action="store_true", help="show only flagged lines")
    a = ap.parse_args()
    for p in a.episodes:
        check(p, a.flagged)
        print()
