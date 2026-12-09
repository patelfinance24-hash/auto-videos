#!/usr/bin/env python3
"""Turn one episode JSON into a finished vertical video (1080x1920, 30 fps).

Usage:
  python pipeline/make_video.py episodes/queue/<file>.json --out out/
  python pipeline/make_video.py <file>.json --out out/ --offline   # no network: silent audio + placeholder art

Free services used (online mode):
  - Microsoft Edge neural voices via the `edge-tts` package (no key)
  - Pollinations image API (free account key in env POLLINATIONS_KEY)
Everything else is FFmpeg + Pillow on the machine running this.
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
FONT_BOLD = ROOT / "assets/fonts/Baloo2.ttf"
FONT_TEXT = ROOT / "assets/fonts/NotoSansDevanagari.ttf"

# How each emotion changes the voice (added on top of the character's own settings)
EMO = {
    "neutral": (0, 0, 0), "calm": (-6, 0, -5), "happy": (6, 3, 5), "excited": (14, 5, 10),
    "angry": (8, -2, 15), "shout": (10, 2, 25), "shock": (4, 8, 10), "nervous": (14, 4, -10),
    "sad": (-14, -4, -10), "deadpan": (-10, -3, -5), "smug": (-4, -2, 0), "whisper": (-6, 0, -35),
    "proud": (2, 2, 8), "confused": (-4, 3, 0), "sarcastic": (-6, -2, 0),
}  # (rate %, pitch Hz, volume %)

LAYOUT = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC


def log(*a):
    print("[make_video]", *a, flush=True)


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise RuntimeError(f"command failed: {' '.join(map(str, cmd[:6]))} ...")
    return r.stdout


def media_duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)])
    return float(out.strip())


def font(path, size, weight=None):
    f = ImageFont.truetype(str(path), size, layout_engine=LAYOUT)
    if weight:
        try:
            f.set_variation_by_axes([weight] if "Baloo" in str(path) else [100, weight])
        except Exception:
            pass
    return f


def pct(s):
    return int(re.sub(r"[^\-0-9]", "", s or "0") or 0)


# ---------------------------------------------------------------- voices
async def _tts(text, voice, rate, pitch, volume, path):
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume)
    await c.save(str(path))


def tts(text, ch, emo, path):
    dr, dp, dv = EMO.get(emo or "neutral", EMO["neutral"])
    rate = pct(ch.get("rate")) + dr + int(os.environ.get("VOICE_SPEED", "12"))  # Edge Hindi voices are slow
    pitch = pct(ch.get("pitch")) + dp
    vol = dv
    args = (text, ch["voice"], f"{rate:+d}%", f"{pitch:+d}Hz", f"{vol:+d}%", path)
    for attempt in range(4):
        try:
            asyncio.run(_tts(*args))
            if path.exists() and path.stat().st_size > 1000:
                return
        except Exception as e:  # network hiccup
            log("tts retry", attempt + 1, e)
        time.sleep(2 + attempt * 3)
    raise RuntimeError(f"voice failed for line: {text[:40]}")


def silent(duration, path):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{duration:.3f}", str(path)])


# ---------------------------------------------------------------- pictures
def image_prompt(shot, cast, style):
    who = [shot["speaker"]] + [w for w in shot.get("with", []) if w != shot["speaker"]]
    who = [w for w in who if w in cast["characters"]]
    loc = cast["locations"].get(shot.get("location", ""), shot.get("location", "Indian home"))
    people = "; ".join(cast["characters"][w]["look"] for w in who)
    emo = shot.get("emo", "neutral")
    action = shot.get("action", "")
    framing = "wide shot showing all of them together" if len(who) > 1 else "medium shot of one person, waist up"
    return f"{style}. {framing}. {people}. {action}. facial expression: {emo}. setting: {loc}."


IMAGE_DEADLINE = time.time() + 60 * int(os.environ.get("IMAGE_MINUTES", "12"))


def fetch_image(prompt, seed, path, key):
    if path.exists():
        return True
    if time.time() > IMAGE_DEADLINE:  # never let pictures hold up the whole video
        return False
    q = urllib.parse.urlencode({"model": os.environ.get("POLLINATIONS_MODEL", "flux"), "width": 768, "height": 1344,
                                "seed": seed, "nologo": "true"})
    headers = {"User-Agent": "auto-videos/1.0"}
    if key:
        url = f"https://gen.pollinations.ai/image/{urllib.parse.quote(prompt[:1800])}?{q}"
        headers["Authorization"] = f"Bearer {key}"
    else:  # older keyless endpoint; may be slow or switched off
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt[:1800])}?{q}"
    for attempt in range(3 if key else 2):
        if time.time() > IMAGE_DEADLINE:
            return False
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=75) as r:
                data = r.read()
            if len(data) > 5000:
                path.write_bytes(data)
                Image.open(path).verify()
                return True
        except Exception as e:
            log("image retry", attempt + 1, str(e)[:120])
        time.sleep((4 if key else 12) + attempt * 8)
    return False


def placeholder(shot, cast, path):
    ch = cast["characters"].get(shot["speaker"], {})
    col = ch.get("color", "#444444")
    img = Image.new("RGB", (768, 1344), col)
    g = Image.new("L", (1, 1344))
    for y in range(1344):
        g.putpixel((0, y), int(255 * y / 1343))
    dark = Image.new("RGB", (768, 1344), "#111111")
    img = Image.composite(dark, img, g.resize((768, 1344)))
    d = ImageDraw.Draw(img)
    d.ellipse((234, 380, 534, 680), fill="#F5CBA7", outline="white", width=8)
    d.text((384, 760), ch.get("name", shot["speaker"]), font=font(FONT_BOLD, 90, 800), fill="white", anchor="mm")
    img.save(path, quality=92)


# ---------------------------------------------------------------- text overlays
def wrap(text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def caption_chunks(text, f, max_w=940, max_lines=2):
    lines = wrap(text, f, max_w)
    return [" ".join(lines[i:i + max_lines]) for i in range(0, len(lines), max_lines)] or [""]


def rounded(d, box, r, **kw):
    d.rounded_rectangle(box, r, **kw)


def overlay_png(path, ep, cast, speaker=None, text="", end_card=False):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # top title box
    tf = font(FONT_BOLD, 62, 800)
    title_lines = wrap(ep["title"], tf, 900)[:2]
    th = 30 + 78 * len(title_lines)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((60, 128, W - 60, 128 + th + 20), 34, fill=(0, 0, 0, 120))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    rounded(d, (54, 118, W - 54, 118 + th + 20), 34, fill=(255, 255, 255, 245))
    for i, ln in enumerate(title_lines):
        d.text((W // 2, 118 + 28 + 39 + i * 78), ln, font=tf, fill="#111111", anchor="mm")
    sf = font(FONT_BOLD, 40, 700)
    tag = f"{cast['series']}  •  Ep {ep['episode']}"
    tw = sf.getlength(tag)
    rounded(d, (W // 2 - tw / 2 - 28, 70, W // 2 + tw / 2 + 28, 132), 30, fill="#FF3B30")
    d.text((W // 2, 101), tag, font=sf, fill="white", anchor="mm")

    if end_card:
        ef = font(FONT_BOLD, 76, 800)
        rounded(d, (70, 1180, W - 70, 1480), 40, fill=(0, 0, 0, 200))
        d.text((W // 2, 1270), "अगला एपिसोड कल!", font=ef, fill="#FFE14D", anchor="mm")
        d.text((W // 2, 1390), "Follow करो, miss मत करना", font=font(FONT_BOLD, 56, 700), fill="white", anchor="mm")
    elif text:
        cf = font(FONT_BOLD, 76, 800)
        lines = wrap(text, cf, 940)
        y0 = 1395 - 46 * (len(lines) - 1)
        if speaker:
            ch = cast["characters"].get(speaker, {})
            nf = font(FONT_BOLD, 44, 800)
            nm = ch.get("name", speaker)
            nw = nf.getlength(nm)
            rounded(d, (W // 2 - nw / 2 - 30, y0 - 120, W // 2 + nw / 2 + 30, y0 - 56), 30, fill=ch.get("color", "#333"))
            d.text((W // 2, y0 - 88), nm, font=nf, fill="white", anchor="mm")
        for i, ln in enumerate(lines):
            d.text((W // 2, y0 + i * 92), ln, font=cf, fill="white", anchor="mm", stroke_width=7, stroke_fill="black")
    img.save(path)


# ---------------------------------------------------------------- assembly
def render_shot(i, img_path, dur, overlays, out_path):
    """overlays: list of (png, start, end) in seconds within the shot."""
    frames = max(1, round(dur * FPS))
    zoom_in = i % 2 == 0
    z = "min(1.0+0.0012*on,1.12)" if zoom_in else "max(1.12-0.0012*on,1.0)"
    x = "iw/2-(iw/zoom/2)" if i % 3 else "iw/2-(iw/zoom/2)+on*0.6"
    vf = (f"[0:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
          f"zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p[v0]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(img_path)]
    chain, last = [vf], "v0"
    for k, (png, a, b) in enumerate(overlays, start=1):
        cmd += ["-i", str(png)]
        nxt = f"v{k}"
        chain.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[{nxt}]")
        last = nxt
    cmd += ["-filter_complex", ";".join(chain), "-map", f"[{last}]", "-frames:v", str(frames),
            "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(out_path)]
    run(cmd)
    return frames / FPS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--out", default="out")
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()

    ep = json.loads(Path(args.episode).read_text(encoding="utf-8"))
    cast = json.loads((ROOT / "characters.json").read_text(encoding="utf-8"))
    out = Path(args.out)
    work = out / "work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    key = os.environ.get("POLLINATIONS_KEY", "").strip()
    log("raqm text shaping:", features.check("raqm"), "| image key set:", bool(key), "| offline:", args.offline)

    shots = ep["shots"]
    # 1) voices
    durs = []
    for i, s in enumerate(shots):
        a = work / f"a{i:02d}.mp3"
        text = s.get("text", "").strip()
        if not text:
            silent(float(s.get("hold", 0.8)), a)
        elif args.offline:
            silent(0.4 + 0.07 * len(text), a)
        else:
            tts(text, cast["characters"][s["speaker"]], s.get("emo"), a)
        durs.append(media_duration(a))
    log("voices done", round(sum(durs), 1), "s of speech")

    # 2) pictures (cached by prompt; same prompt reused across shots)
    prompts = []
    for s in shots:
        ch = cast["characters"].get(s["speaker"], {"seed": 7})
        p = image_prompt(s, cast, cast["style"])
        prompts.append((p, ch["seed"]))
    uniq = {}
    for p, seed in prompts:
        hid = hashlib.md5(f"{p}|{seed}".encode()).hexdigest()[:12]
        uniq[hid] = (p, seed)

    def get(item):
        hid, (p, seed) = item
        path = work / f"img_{hid}.jpg"
        ok = False if args.offline else fetch_image(p, seed, path, key)
        if not key and not args.offline:
            time.sleep(6)
        return hid, ok

    # Without a key Pollinations allows about 1 picture every 5 s, so go one at a time.
    with ThreadPoolExecutor(max_workers=3 if key else 1) as ex:
        results = dict(ex.map(get, uniq.items()))
    failed = [h for h, ok in results.items() if not ok]
    log(f"images: {len(uniq) - len(failed)}/{len(uniq)} generated")
    img_for = []
    for i, (p, seed) in enumerate(prompts):
        hid = hashlib.md5(f"{p}|{seed}".encode()).hexdigest()[:12]
        path = work / f"img_{hid}.jpg"
        if not results.get(hid):
            path = work / f"ph_{i:02d}.jpg"
            placeholder(shots[i], cast, path)
        img_for.append(path)

    # 3) shots
    cf = font(FONT_BOLD, 76, 800)
    clips, audio_parts, total = [], [], 0.0
    for i, s in enumerate(shots):
        gap = float(s.get("pause", 0.22))
        dur = durs[i] + gap
        last = i == len(shots) - 1
        text = s.get("text", "").strip()
        overlays = []
        chunks = caption_chunks(text, cf) if text else []
        if chunks:
            weights = [max(1, len(c)) for c in chunks]
            t = 0.0
            for k, c in enumerate(chunks):
                seg = durs[i] * weights[k] / sum(weights)
                png = work / f"o{i:02d}_{k}.png"
                overlay_png(png, ep, cast, s["speaker"], c)
                overlays.append((png, t, t + seg + (gap if k == len(chunks) - 1 else 0)))
                t += seg
        else:
            png = work / f"o{i:02d}_t.png"
            overlay_png(png, ep, cast)
            overlays.append((png, 0, dur))
        if last:
            end = work / "o_end.png"
            overlay_png(end, ep, cast, end_card=True)
            overlays.append((end, dur, dur + 2.0))
            dur += 2.0
        clip = work / f"s{i:02d}.mp4"
        real = render_shot(i, img_for[i], dur, overlays, clip)
        clips.append(clip)
        # audio for this shot padded to the exact clip length
        wav = work / f"a{i:02d}.wav"
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / f"a{i:02d}.mp3"), "-ar", "44100", "-ac", "1",
             "-af", f"apad,atrim=0:{real:.4f}", str(wav)])
        audio_parts.append(wav)
        total += real
    log("shots rendered", len(clips), "total", round(total, 1), "s")

    # 4) join
    (work / "clips.txt").write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    (work / "audio.txt").write_text("".join(f"file '{a.resolve()}'\n" for a in audio_parts))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "clips.txt"), "-c", "copy", str(work / "video.mp4")])
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "audio.txt"), str(work / "voice.wav")])

    music = sorted((ROOT / "assets/music").glob("*.mp3")) if (ROOT / "assets/music").exists() else []
    final = out / "video.mp4"
    if music:
        pick = music[ep["episode"] % len(music)]
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / "video.mp4"), "-i", str(work / "voice.wav"),
             "-stream_loop", "-1", "-i", str(pick), "-filter_complex",
             "[2:a]volume=0.10[m];[1:a][m]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(final)])
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / "video.mp4"), "-i", str(work / "voice.wav"),
             "-af", "loudnorm=I=-14:TP=-1.5", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
             "-shortest", str(final)])
    # thumbnail = first shot's picture
    Image.open(img_for[0]).convert("RGB").save(out / "cover.jpg", quality=90)
    meta = {"file": str(final), "duration": round(media_duration(final), 2), "images_failed": len(failed),
            "images_total": len(uniq)}
    (out / "result.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    log("done", meta)


if __name__ == "__main__":
    main()
