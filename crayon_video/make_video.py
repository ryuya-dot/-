#!/usr/bin/env python3
"""Build a crayon-explainer video: narration + BGM + SFX + hand-drawn animation + subtitles.

usage:
  python make_video.py episodes/tulip_mania.py              # → out/tulip_mania.mp4
  python make_video.py episodes/tulip_mania.py --still 12.5 # one frame as PNG
  python make_video.py episodes/tulip_mania.py --scene 1    # render only scene 1
  python make_video.py episodes/tulip_mania.py --audio-only # just the mixed soundtrack (wav)
"""
import argparse
import importlib.util
import multiprocessing as mp
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio  # noqa: E402
import crayon  # noqa: E402

SR = audio.SR
FPS = 24
BOIL_FPS = 8          # how often lines re-jitter
LEAD, GAP, TAIL = 0.5, 0.35, 0.9   # default seconds of silence around sentences


# ---------------------------------------------------------------- narration
def load_audio_file(path):
    """Use your own recording / VOICEVOX output instead of TTS (wav)."""
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return audio._resample(x, sr)


def plain(text):
    """Text without subtitle emphasis markers (for speech)."""
    return text.replace("【", "").replace("】", "")


def _resolve(v, sents):
    """Timing specs: number | ("s", i, off) sentence start | ("f", frac) fraction of the speech |
    ("kw", word, frac) when `word` is spoken (fallback frac) | ("rel", element, delay) after element."""
    if not isinstance(v, tuple):
        return v
    kind = v[0]
    span0, span1 = sents[0][0], sents[-1][1]
    if kind == "s":
        return sents[v[1]][0] + v[2]
    if kind == "f":
        return span0 + (span1 - span0) * v[1]
    if kind == "kw":
        for a, b, txt in sents:
            clean = plain(txt)
            i = clean.find(v[1])
            if i >= 0:
                return max(span0, a + (b - a) * i / max(len(clean), 1) - 0.05)
        return span0 + (span1 - span0) * v[2]
    if kind == "rel":
        el = v[1]
        return el.at + el.dur + v[2]
    raise ValueError(v)


def build_timeline(scenes, voice_opts, voice_dir=None):
    """Synthesize narration and resolve element timings. Returns (scenes, voice track)."""
    chunks, t = [], 0.0
    for si, sc in enumerate(scenes):
        lead, gap = sc.get("lead", LEAD), sc.get("gap", GAP)
        opts = dict(voice_opts, **sc.get("voice", {}))
        sc["start"] = t
        local, sents = lead, []
        chunks.append(np.zeros(int(lead * SR), np.float32))
        for k, text in enumerate(sc["sentences"]):
            custom = voice_dir and os.path.join(voice_dir, f"{si + 1:02d}_{k + 1:02d}.wav")
            a = load_audio_file(custom) if custom and os.path.exists(custom) else audio.speak(plain(text), **opts)
            d = len(a) / SR
            sents.append((local, local + d, text))
            chunks.append(a)
            chunks.append(np.zeros(int(gap * SR), np.float32))
            local += d + gap
            print(f"  scene {si + 1} / line {k + 1}: {d:4.1f}s  {text[:30]}", flush=True)
        sc["sents"] = sents
        for el in sc["elements"]:
            el.at = _resolve(el.at, sents)
            el.until = _resolve(el.until, sents)
        end_draw = max([el.at + el.dur for el in sc["elements"]] + [0])
        dur = max(local - gap + sc.get("tail", TAIL), end_draw + 0.8)
        chunks[-1] = np.zeros(int((dur - (local - gap)) * SR), np.float32)
        sc["dur"] = dur
        t += dur
    return scenes, np.concatenate(chunks)


def build_soundtrack(scenes, voice, sfx_on=True, music_on=True):
    total = len(voice) / SR
    fx = np.zeros_like(voice)
    if sfx_on:
        n = 0
        for sc in scenes:
            for el in sc["elements"]:
                g0 = sc["start"] + el.at
                if el.sfx:
                    audio._add(fx, audio.sfx(el.sfx, n), g0, 1.0)
                if el.scribble:
                    audio._add(fx, audio.scribble(min(el.dur, 2.5), n), g0, 0.10)
                n += 1
    music = np.zeros_like(voice)
    if music_on:
        sections = [(sc["start"], sc["dur"], sc.get("music", "main")) for sc in scenes]
        # merge consecutive scenes with the same mood so the groove doesn't restart
        merged = []
        for st, d, m in sections:
            if merged and merged[-1][2] == m:
                merged[-1] = (merged[-1][0], merged[-1][1] + d, m)
            else:
                merged.append((st, d, m))
        music = audio.build_music(merged, total)
    return audio.master(voice, music, fx)


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- subtitles
_CFG = dict(sub_size=52, sub_wrap=26, sub_y=None, header=None, header_size=64, header_y=200,
            progress=False, badge=None)


def configure(ep):
    """Apply per-episode format settings (SIZE, SUBTITLE, HEADER)."""
    if hasattr(ep, "SIZE"):
        crayon.set_size(*ep.SIZE)
    sub = getattr(ep, "SUBTITLE", {})
    _CFG.update(sub_size=sub.get("size", 52), sub_wrap=sub.get("wrap", 26), sub_y=sub.get("y"))
    _CFG.update(header=getattr(ep, "HEADER", None), progress=getattr(ep, "PROGRESS", False),
                badge=getattr(ep, "BADGE", None))
    _G.pop("_header", None)
    _G.pop("_badge", None)
    _CFG.update(getattr(ep, "HEADER_STYLE", {}))


def tokens(text):
    """[(char, emphasised)] with 【】 markers removed."""
    out, emph = [], False
    for ch in text:
        if ch == "【":
            emph = True
        elif ch == "】":
            emph = False
        elif ch == "々" and out:
            out.append((out[-1][0], emph))  # the font has no 々 glyph: 倍々 -> 倍倍
        else:
            out.append((ch, emph))
    return out


def wrap(toks, n=26):
    lines, cur = [], []
    for tk in toks:
        cur.append(tk)
        if len(cur) >= n - 4 and tk[0] in "、。？！ 」":
            lines.append(cur)
            cur = []
        elif len(cur) >= n + max(2, n // 5):
            lines.append(cur)
            cur = []
    # keep numbers whole: never split "308円" into "30" / "8円" — push the digits down to the next line
    NUM_TAIL = "0123456789,.，．"
    NUM_HEAD = "0123456789,.，．円万億兆%％ドル枚人年月日倍時分秒グラムキロ"
    for i in range(len(lines) - 1):
        while lines[i] and lines[i + 1] and lines[i][-1][0] in NUM_TAIL and lines[i + 1][0][0] in NUM_HEAD \
                and len(lines[i]) > 1:
            lines[i + 1].insert(0, lines[i].pop())
    # kinsoku: a line must not start with closing punctuation — pull it up to the previous line
    for i in range(1, len(lines)):
        while lines[i] and lines[i][0][0] in "、。，．」』）！？!?ー…":
            lines[i - 1].append(lines[i].pop(0))
    lines = [l for l in lines if l]
    if cur and cur[0][0] in "、。，．」』）！？!?ー…" and lines:
        while cur and cur[0][0] in "、。，．」』）！？!?ー…":
            lines[-1].append(cur.pop(0))
    if cur:
        if lines and len(cur) <= 3:  # don't leave an orphan like "す。" on its own line
            lines[-1] = lines[-1] + cur
        else:
            lines.append(cur)
    return lines


def draw_subtitle(img, text, progress=0.0):
    size = _CFG["sub_size"]
    f = crayon.font(size)
    toks = tokens(text)
    lines = wrap(toks, _CFG["sub_wrap"])
    short_tail = len(lines) == 3 and len(lines[2]) <= 8  # show 3 lines at once instead of a near-empty 2nd page
    if len(lines) > 2 and not short_tail:  # long sentence: show two lines at a time, paged by speech progress
        pages = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        weights = np.cumsum([sum(len(l) for l in pg) for pg in pages]) / len(toks)
        lines = pages[min(int(np.searchsorted(weights, progress, side="right")), len(pages) - 1)]
    # never let a line run off the screen: shrink the font if the widest line is too wide
    widest = max(sum(f.getlength(c) for c, _ in l) for l in lines)
    if widest > crayon.W * 0.9 - 70:
        size = int(size * (crayon.W * 0.9 - 70) / widest)
        f = crayon.font(size)
    lh = int(size * 1.27)
    h = lh * len(lines) + 28
    y0 = crayon.H - h - 26 if _CFG["sub_y"] is None else int(_CFG["sub_y"] - h / 2)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    widths = [sum(f.getlength(c) for c, _ in l) for l in lines]
    w = max(widths) + 70
    x0 = (crayon.W - w) // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 24, fill=(255, 253, 246, 230))
    for i, l in enumerate(lines):
        x = (crayon.W - widths[i]) / 2
        y = y0 + 14 + i * lh
        for c, emph in l:
            cw = f.getlength(c)
            if emph:  # highlighter-pen stripe + red text for keywords
                d.rectangle([x - 2, y + size * 0.55, x + cw + 2, y + size * 1.08], fill=(255, 214, 80, 200))
            d.text((x, y), c, font=f, fill=(206, 50, 44, 255) if emph else (40, 38, 48, 255))
            x += cw
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


# ---------------------------------------------------------------- camera fx
def camera(img, sc, lt):
    """Shake / zoom punch / flash triggered by elements."""
    shake = punch = flash = 0.0
    for el in sc["elements"]:
        dt = lt - el.at
        if dt < 0 or dt > 1.0:
            continue
        if el.shake:
            shake += el.shake * np.exp(-dt * 7)
        if el.punch:
            punch += el.punch * np.exp(-dt * 9)
        if el.flash:
            flash += el.flash * np.exp(-dt * 14)
    if shake < 0.3 and punch < 0.002 and flash < 0.01:
        return img
    r = np.random.default_rng(int(lt * 60))
    dx, dy = r.uniform(-1, 1, 2) * shake
    z = 1 + punch + (abs(dx) + abs(dy)) * 2.2 / crayon.W
    W, H = crayon.W, crayon.H
    cw, ch = W / z, H / z
    cx, cy = W / 2 + dx, H / 2 + dy
    img = img.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if flash > 0.01:
        img = Image.blend(img, Image.new("RGB", img.size, (255, 252, 240)), min(0.85, flash))
    return img


# ---------------------------------------------------------------- frames
_G = {}


def _init(ep_path, fmt, timeline):
    ep = load_episode(ep_path, fmt)
    configure(ep)
    _G["scenes"] = ep.scenes()
    for sc, tl in zip(_G["scenes"], timeline):
        sc.update(start=tl["start"], dur=tl["dur"], sents=tl["sents"])
        for el, (at, until) in zip(sc["elements"], tl["times"]):
            el.at, el.until = at, until


def render_frame(t, scenes=None, subtitles=True):
    scenes = scenes or _G["scenes"]
    sc = next((s for s in scenes if s["start"] <= t < s["start"] + s["dur"]), scenes[-1])
    lt = t - sc["start"]
    boil = int(t * BOIL_FPS)
    cv = crayon.Canvas()
    for el in sc["elements"]:
        el.render(cv, lt, boil)
    if _CFG["header"] and sc.get("header", True):
        if "_header" not in _G:
            _G["_header"] = crayon.Text(crayon.W / 2, _CFG["header_y"], _CFG["header"], _CFG["header_size"], "black")
        _G["_header"].render(cv, 1.0, boil)
    if _CFG["badge"] and sc.get("header", True):
        if "_badge" not in _G:
            _G["_badge"] = crayon.Text(40, 52, _CFG["badge"], 44, "brown", anchor="lm")
        _G["_badge"].render(cv, 1.0, boil)
    img = camera(cv.to_image(), sc, lt)
    if _CFG["progress"]:  # retention bar across the top (TikTok / Shorts)
        total = scenes[-1]["start"] + scenes[-1]["dur"]
        d = ImageDraw.Draw(img)
        y = 158
        d.rounded_rectangle([60, y, crayon.W - 60, y + 16], 8, fill=(230, 222, 205))
        d.rounded_rectangle([60, y, 60 + (crayon.W - 120) * min(1, t / total), y + 16], 8, fill=(236, 130, 40))
    if subtitles:
        gap = sc.get("gap", GAP)
        cur = next(((a, b, txt) for a, b, txt in sc["sents"] if a - 0.1 <= lt < b + gap), None)
        if cur:
            a0, b0, txt = cur
            img = draw_subtitle(img, txt, (lt - a0) / max(b0 - a0, 0.1))
    # quick page-turn fade between scenes
    edge = min(lt, sc["dur"] - lt)
    if edge < 0.12 and not sc.get("hard_cut"):
        paper = Image.fromarray((crayon._textures()["paper"] * 255).astype(np.uint8))
        img = Image.blend(paper, img, max(0.0, edge / 0.12))
    return img


def _frame_bytes(i):
    return render_frame(i / FPS).tobytes()


def load_episode(path, fmt=None):
    spec = importlib.util.spec_from_file_location("episode", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if hasattr(mod, "EPISODE"):  # layout-based episode: one script, two formats
        import layouts
        return layouts.Adapter(mod.EPISODE, fmt or "youtube")
    return mod


OUT_SUFFIX = {"youtube": "long", "tiktok": "short"}  # file names: <slug>_long.mp4 / <slug>_short.mp4


def write_meta(ep, out_dir, fmt):
    """Write a copy-paste posting guide for one video: <slug>_long_post.txt / <slug>_short_post.txt"""
    m = getattr(ep, "META", None)
    if not m or not fmt:
        return
    base = f"{ep.SLUG}_{OUT_SUFFIX[fmt]}"
    line = "=" * 40
    if fmt == "youtube":
        body = [f"この動画　：{base}.mp4（横型ロング・YouTube の普通の動画として投稿）",
                f"サムネイル：{base}_thumb.png", line,
                "■ タイトル欄に貼る", m["youtube_title"], "",
                "■ 説明欄に貼る", m["description"], "",
                "■ タグ欄に貼る", ", ".join(m["tags"]), "", line,
                "■ 投稿時の設定",
                "・視聴者：「いいえ、子ども向けではありません」（大人向けのお金の解説のため）",
                "・改変または合成されたコンテンツ：現実と見間違える内容ではないので通常「いいえ」（迷ったら「はい」）"]
    else:
        body = [f"この動画　：{base}.mp4（縦型ショート・TikTok と YouTube ショートの両方に投稿）",
                f"カバー画像：{base}_thumb.png", line,
                "【1】TikTok に投稿するとき",
                "■ キャプション欄に貼る", m["tiktok_caption"], "",
                "■ 投稿時の設定",
                "・「AI 生成コンテンツ」ラベルをオンにする（ナレーションが合成音声のため）", "", line,
                "【2】YouTube ショートに投稿するとき（同じ動画ファイルを使う）",
                "■ タイトル欄に貼る", m["shorts_title"], "",
                "■ 説明欄に貼る", m["description"], "",
                "■ 投稿時の設定",
                "・視聴者：「いいえ、子ども向けではありません」",
                "・改変または合成されたコンテンツ：通常「いいえ」（迷ったら「はい」）"]
    with open(os.path.join(out_dir, f"{base}_post.txt"), "w") as f:
        f.write("\n".join(body) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--format", default="both",
                    help="youtube (横型ロング → *_long.mp4) / tiktok (縦型ショート → *_short.mp4) / both")
    ap.add_argument("--voice", default=None, help="jf_alpha (Kokoro, default) / mei_normal / mei_happy")
    ap.add_argument("--speed", type=float, default=0.95, help="narration speed")
    ap.add_argument("--pitch", type=float, default=-1.0, help="narration pitch in semitones")
    ap.add_argument("--voice-dir", help="folder with 01_01.wav (scene_line) recordings to use instead of TTS")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--no-sfx", action="store_true")
    ap.add_argument("--still", type=float, help="render a single frame at this time (s) to PNG")
    ap.add_argument("--scene", type=int, help="render only this scene (1-based)")
    ap.add_argument("--sheet", action="store_true", help="contact sheet of every scene's last frame (PNG)")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--no-subs", action="store_true")
    a = ap.parse_args()
    probe = load_episode(a.episode)
    if hasattr(probe, "SLUG"):
        fmts = ["youtube", "tiktok"] if a.format == "both" else [a.format]
    else:
        fmts = [None]
    for fmt in fmts:
        run(a, fmt)


def run(a, fmt):
    ep = load_episode(a.episode, fmt)
    configure(ep)
    name = getattr(ep, "SLUG", None) or os.path.splitext(os.path.basename(a.episode))[0]
    if fmt:
        name = f"{name}_{OUT_SUFFIX[fmt]}"
    out = a.out or os.path.join(HERE, "out", f"{name}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)

    print(f"[{name}] narration…")
    voice_opts = dict(voice=a.voice, speed=a.speed, half_tone=a.pitch)
    if a.voice is None:
        voice_opts.pop("voice")
    scenes, voice = build_timeline(ep.scenes(), voice_opts, a.voice_dir)
    total = len(voice) / SR
    print(f"total length {total:.1f}s")

    if a.sheet:
        tiles = []
        for sc in scenes:
            tiles.append(render_frame(sc["start"] + sc["dur"] - 0.25, scenes, False))
        tw = 480 if crayon.W > crayon.H else 270
        th = int(tw * crayon.H / crayon.W)
        cols = 4 if crayon.W > crayon.H else 6
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * th), "white")
        for i, im in enumerate(tiles):
            sheet.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
        p = out.replace(".mp4", "_sheet.png")
        sheet.save(p)
        print(p)
        return

    if a.still is not None:
        p = out.replace(".mp4", f"_{a.still:.1f}s.png")
        render_frame(a.still, scenes, not a.no_subs).save(p)
        print(p)
        return

    print("music & sfx…")
    track = build_soundtrack(scenes, voice, not a.no_sfx, not a.no_music)
    wav = out.replace(".mp4", ".wav")
    if a.audio_only:
        write_wav(wav, track)
        print(wav)
        return

    t0, t1 = 0.0, total
    if a.scene:
        sc = scenes[a.scene - 1]
        t0, t1 = sc["start"], sc["start"] + sc["dur"]
        out = out.replace(".mp4", f"_scene{a.scene}.mp4")
        wav = out.replace(".mp4", ".wav")
    write_wav(wav, track[int(t0 * SR):int(t1 * SR)])

    timeline = [dict(start=s["start"], dur=s["dur"], sents=[] if a.no_subs else s["sents"],
                     times=[(e.at, e.until) for e in s["elements"]]) for s in scenes]
    frames = range(int(t0 * FPS), int(t1 * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{crayon.W}x{crayon.H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with mp.Pool(a.workers, initializer=_init, initargs=(a.episode, fmt, timeline)) as pool:
        for k, b in enumerate(pool.imap(_frame_bytes, frames, chunksize=4)):
            ff.stdin.write(b)
            if k % (FPS * 20) == 0:
                print(f"  frame {k}/{len(frames)}", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(wav)
    if not a.scene and fmt and hasattr(ep, "ep"):  # layout episodes: designed high-impact thumbnail
        import thumbnail
        thumbnail.make_thumbnail(ep.ep, fmt, out.replace(".mp4", "_thumb.png"))
    elif not a.scene and hasattr(ep, "THUMB_AT"):
        sc = scenes[ep.THUMB_AT[0]]
        render_frame(sc["start"] + _resolve(ep.THUMB_AT[1], sc["sents"]), scenes, False).save(
            out.replace(".mp4", "_thumb.png"))
    if fmt:
        write_meta(ep, os.path.dirname(out), fmt)
    print("done:", out)


if __name__ == "__main__":
    main()
