#!/usr/bin/env python3
"""Check an episode file before it goes into the queue. Exit code 1 on problems."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMOS = {"neutral", "calm", "happy", "excited", "angry", "shout", "shock", "nervous", "sad", "deadpan",
        "smug", "whisper", "proud", "confused", "sarcastic"}


def check(path):
    cast = json.loads((ROOT / "characters.json").read_text(encoding="utf-8"))
    errs = []
    try:
        ep = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as e:
        return [f"not valid JSON: {e}"]
    for k in ("episode", "title", "youtube_title", "caption", "hashtags", "shots"):
        if k not in ep:
            errs.append(f"missing '{k}'")
    if errs:
        return errs
    if not 10 <= len(ep["shots"]) <= 32:
        errs.append(f"{len(ep['shots'])} shots (need 10-32)")
    if len(ep["youtube_title"]) > 100:
        errs.append("youtube_title over 100 characters")
    chars = 0
    for i, s in enumerate(ep["shots"]):
        if s.get("speaker") not in cast["characters"]:
            errs.append(f"shot {i}: unknown speaker {s.get('speaker')}")
        if s.get("emo", "neutral") not in EMOS:
            errs.append(f"shot {i}: unknown emo {s.get('emo')}")
        for w in s.get("with", []):
            if w not in cast["characters"]:
                errs.append(f"shot {i}: unknown character in 'with': {w}")
        if s.get("location") and s["location"] not in cast["locations"] and len(s["location"]) < 15:
            errs.append(f"shot {i}: unknown location key {s['location']} (use a known key or a full description)")
        chars += len(s.get("text", ""))
    secs = chars * 0.075 + len(ep["shots"]) * 0.6
    if not 35 <= secs <= 110:
        errs.append(f"estimated length {secs:.0f}s (aim for 50-90s)")
    return errs


if __name__ == "__main__":
    bad = False
    for p in sys.argv[1:]:
        e = check(p)
        print(("OK   " if not e else "FAIL ") + p)
        for x in e:
            print("   -", x)
        bad = bad or bool(e)
    sys.exit(1 if bad else 0)
