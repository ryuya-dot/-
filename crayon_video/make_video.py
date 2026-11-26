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


def _resolve(v, sents):
    if isinstance(v, tuple):
        _, i, off = v
        return sents[i][0] + off
    return v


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
            a = load_audio_file(custom) if custom and os.path.exists(custom) else audio.speak(text, **opts)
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
_CFG = dict(sub_size=52, sub_wrap=26, sub_y=None, header=None, header_size=64, header_y=200)


def configure(ep):
    """Apply per-episode format settings (SIZE, SUBTITLE, HEADER)."""
    if hasattr(ep, "SIZE"):
        crayon.set_size(*ep.SIZE)
    sub = getattr(ep, "SUBTITLE", {})
    _CFG.update(sub_size=sub.get("size", 52), sub_wrap=sub.get("wrap", 26), sub_y=sub.get("y"))
    _CFG.update(header=getattr(ep, "HEADER", None))
    _CFG.update(getattr(ep, "HEADER_STYLE", {}))


def wrap(text, n=26):
    lines, cur = [], ""
    for ch in text:
        cur += ch
        if len(cur) >= n * 0.6 and ch in "、。？！ " and len(cur) >= n - 4:
            lines.append(cur)
            cur = ""
        elif len(cur) >= n + max(2, n // 5):
            lines.append(cur)
            cur = ""
    if cur:
        lines.append(cur)
    return lines


def draw_subtitle(img, text, progress=0.0):
    size = _CFG["sub_size"]
    f = crayon.font(size)
    lines = wrap(text, _CFG["sub_wrap"])
    if len(lines) > 2:  # long sentence: show two lines at a time, paged by speech progress
        pages = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        weights = np.cumsum([sum(len(l) for l in pg) for pg in pages]) / len(text)
        lines = pages[min(int(np.searchsorted(weights, progress, side="right")), len(pages) - 1)]
    lh = int(size * 1.27)
    h = lh * len(lines) + 28
    y0 = crayon.H - h - 26 if _CFG["sub_y"] is None else int(_CFG["sub_y"] - h / 2)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    widths = [f.getbbox(l)[2] for l in lines]
    w = max(widths) + 70
    x0 = (crayon.W - w) // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 24, fill=(255, 253, 246, 225))
    for i, l in enumerate(lines):
        d.text(((crayon.W - widths[i]) / 2, y0 + 14 + i * lh), l, font=f, fill=(40, 38, 48, 255))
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


def _init(ep_path, timeline):
    ep = load_episode(ep_path)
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
    img = camera(cv.to_image(), sc, lt)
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


def load_episode(path):
    spec = importlib.util.spec_from_file_location("episode", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--voice", default="mei_normal", help="mei_normal / mei_happy")
    ap.add_argument("--speed", type=float, default=0.95, help="narration speed")
    ap.add_argument("--pitch", type=float, default=-1.0, help="narration pitch in semitones")
    ap.add_argument("--voice-dir", help="folder with 01_01.wav (scene_line) recordings to use instead of TTS")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--no-sfx", action="store_true")
    ap.add_argument("--still", type=float, help="render a single frame at this time (s) to PNG")
    ap.add_argument("--scene", type=int, help="render only this scene (1-based)")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--no-subs", action="store_true")
    a = ap.parse_args()

    ep = load_episode(a.episode)
    configure(ep)
    name = os.path.splitext(os.path.basename(a.episode))[0]
    out = a.out or os.path.join(HERE, "out", f"{name}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)

    print("narration…")
    voice_opts = dict(voice=a.voice, speed=a.speed, half_tone=a.pitch)
    scenes, voice = build_timeline(ep.scenes(), voice_opts, a.voice_dir)
    total = len(voice) / SR
    print(f"total length {total:.1f}s")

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
    with mp.Pool(a.workers, initializer=_init, initargs=(a.episode, timeline)) as pool:
        for k, b in enumerate(pool.imap(_frame_bytes, frames, chunksize=4)):
            ff.stdin.write(b)
            if k % (FPS * 10) == 0:
                print(f"  frame {k}/{len(frames)}", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(wav)
    if not a.scene and hasattr(ep, "THUMB_AT"):
        sc = scenes[ep.THUMB_AT[0]]
        render_frame(sc["start"] + _resolve(ep.THUMB_AT[1], sc["sents"]), scenes, False).save(
            out.replace(".mp4", "_thumb.png"))
    print("done:", out)


if __name__ == "__main__":
    main()
