#!/usr/bin/env python3
"""Build a crayon-explainer video: narration (TTS) + hand-drawn animation + subtitles.

usage:
  python make_video.py episodes/tulip_mania.py -o out/tulip_mania.mp4
  python make_video.py episodes/tulip_mania.py --still 12.5      # one frame as PNG
  python make_video.py episodes/tulip_mania.py --scene 3          # render only scene 3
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
import crayon  # noqa: E402

SR = 48000
FPS = 24
BOIL_FPS = 8          # how often lines re-jitter
LEAD, GAP, TAIL = 0.5, 0.35, 0.9   # seconds of silence around sentences


# ---------------------------------------------------------------- narration
def tts(text, speed):
    import pyopenjtalk
    x, sr = pyopenjtalk.tts(text, speed=speed)
    x = x.astype(np.float32) / 32768.0
    if sr != SR:
        n = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def load_audio_file(path):
    """Use your own recording / VOICEVOX output instead of TTS (wav)."""
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    if sr != SR:
        m = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, m), np.arange(len(x)), x).astype(np.float32)
    return x


def build_timeline(scenes, speed, voice_dir=None):
    """Synthesize narration, resolve element timings. Returns (scenes, audio)."""
    chunks, t = [], 0.0
    for si, sc in enumerate(scenes):
        sc["start"] = t
        local, sents = LEAD, []
        chunks.append(np.zeros(int(LEAD * SR), np.float32))
        for k, text in enumerate(sc["sentences"]):
            custom = voice_dir and os.path.join(voice_dir, f"{si + 1:02d}_{k + 1:02d}.wav")
            a = load_audio_file(custom) if custom and os.path.exists(custom) else tts(text, speed)
            d = len(a) / SR
            sents.append((local, local + d, text))
            chunks.append(a)
            chunks.append(np.zeros(int(GAP * SR), np.float32))
            local += d + GAP
            print(f"  scene {si + 1} / line {k + 1}: {d:4.1f}s  {text[:30]}", flush=True)
        # make sure all drawings have time to finish
        sc["sents"] = sents
        for el in sc["elements"]:
            if isinstance(el.at, tuple):
                _, i, off = el.at
                el.at = sents[i][0] + off
        end_draw = max([el.at + el.dur for el in sc["elements"]] + [0])
        dur = max(local - GAP + TAIL, end_draw + 0.8)
        pad = dur - (local - GAP)
        chunks[-1] = np.zeros(int(pad * SR), np.float32)
        sc["dur"] = dur
        t += dur
    audio = np.concatenate(chunks)
    peak = np.abs(audio).max() or 1
    audio = audio / peak * 0.85
    return scenes, audio


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- subtitles
def wrap(text, n=26):
    lines, cur = [], ""
    for ch in text:
        cur += ch
        if len(cur) >= n and ch in "、。？！ ":
            lines.append(cur)
            cur = ""
        elif len(cur) >= n + 6:
            lines.append(cur)
            cur = ""
    if cur:
        lines.append(cur)
    return lines[-2:] if len(lines) > 2 else lines


def draw_subtitle(img, text):
    f = crayon.font(52)
    lines = wrap(text)
    lh = 66
    h = lh * len(lines) + 28
    y0 = crayon.H - h - 26
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    widths = [f.getbbox(l)[2] for l in lines]
    w = max(widths) + 70
    x0 = (crayon.W - w) // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 24, fill=(255, 253, 246, 225))
    for i, l in enumerate(lines):
        d.text(((crayon.W - widths[i]) / 2, y0 + 14 + i * lh), l, font=f, fill=(40, 38, 48, 255))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


# ---------------------------------------------------------------- frames
_G = {}


def _init(ep_path, timeline):
    _G["scenes"] = load_episode(ep_path).scenes()
    for sc, tl in zip(_G["scenes"], timeline):
        sc.update(start=tl["start"], dur=tl["dur"], sents=tl["sents"])
        for el, at in zip(sc["elements"], tl["ats"]):
            el.at = at


def render_frame(t, scenes=None, subtitles=True):
    scenes = scenes or _G["scenes"]
    sc = next((s for s in scenes if s["start"] <= t < s["start"] + s["dur"]), scenes[-1])
    lt = t - sc["start"]
    boil = int(t * BOIL_FPS)
    cv = crayon.Canvas()
    for el in sc["elements"]:
        el.render(cv, lt, boil)
    img = cv.to_image()
    if subtitles:
        cur = next((txt for a, b, txt in sc["sents"] if a - 0.1 <= lt < b + GAP), None)
        if cur:
            img = draw_subtitle(img, cur)
    # quick page-turn fade between scenes
    edge = min(lt, sc["dur"] - lt)
    if edge < 0.18:
        paper = Image.fromarray((crayon._textures()["paper"] * 255).astype(np.uint8))
        img = Image.blend(paper, img, max(0.0, edge / 0.18))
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
    ap.add_argument("--speed", type=float, default=1.05, help="narration speed")
    ap.add_argument("--voice-dir", help="folder with 01_01.wav (scene_line) recordings to use instead of TTS")
    ap.add_argument("--still", type=float, help="render a single frame at this time (s) to PNG")
    ap.add_argument("--scene", type=int, help="render only this scene (1-based)")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--no-subs", action="store_true")
    a = ap.parse_args()

    ep = load_episode(a.episode)
    name = os.path.splitext(os.path.basename(a.episode))[0]
    out = a.out or os.path.join(HERE, "out", f"{name}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)

    print("narration…")
    scenes, audio = build_timeline(ep.scenes(), a.speed, a.voice_dir)
    total = sum(s["dur"] for s in scenes)
    print(f"total length {total:.1f}s")

    if a.still is not None:
        p = out.replace(".mp4", f"_{a.still:.1f}s.png")
        render_frame(a.still, scenes, not a.no_subs).save(p)
        print(p)
        return

    t0, t1 = 0.0, total
    if a.scene:
        sc = scenes[a.scene - 1]
        t0, t1 = sc["start"], sc["start"] + sc["dur"]
        out = out.replace(".mp4", f"_scene{a.scene}.mp4")
    wav = out.replace(".mp4", ".wav")
    write_wav(wav, audio[int(t0 * SR):int(t1 * SR)])

    timeline = [dict(start=s["start"], dur=s["dur"], sents=s["sents"], ats=[e.at for e in s["elements"]])
                for s in scenes]
    if a.no_subs:
        for s in timeline:
            s["sents"] = []
    frames = range(int(t0 * FPS), int(t1 * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{crayon.W}x{crayon.H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with mp.Pool(a.workers, initializer=_init, initargs=(a.episode, timeline)) as pool:
        for k, b in enumerate(pool.imap(_frame_bytes, frames, chunksize=4)):
            ff.stdin.write(b)
            if k % (FPS * 5) == 0:
                print(f"  frame {k}/{len(frames)}", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(wav)
    # thumbnail from the first scene once everything is drawn
    if not a.scene:
        s0 = scenes[0]
        render_frame(s0["start"] + s0["dur"] - 0.3, scenes, False).save(out.replace(".mp4", "_thumb.png"))
    print("done:", out)


if __name__ == "__main__":
    main()
