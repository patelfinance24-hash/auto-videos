"""Read every voice/*/script.json with Microsoft Edge voices: one reading per voice, with word timings."""
import asyncio, json, pathlib, edge_tts
async def one(text, voice, out):
    for n in range(7):
        try:
            c = edge_tts.Communicate(text, voice, rate="-6%", pitch="-2Hz", boundary="WordBoundary")
            audio, words = b"", []
            async for m in c.stream():
                if m["type"] == "audio":
                    audio += m["data"]
                elif m["type"] == "WordBoundary":
                    words.append([round(m["offset"] / 1e7, 3), round(m["duration"] / 1e7, 3), m["text"]])
            if len(audio) > 100000 and words:
                out.with_suffix(".mp3").write_bytes(audio)
                out.with_suffix(".json").write_text(json.dumps(words, ensure_ascii=False), "utf-8")
                print("OK", out, len(audio), len(words), flush=True)
                return
            print("short", out, len(audio), len(words), flush=True)
        except Exception as e:
            print("retry", out, str(e)[:300], flush=True)
        await asyncio.sleep(10 * (n + 1))
    print("FAILED", out, flush=True)
async def main():
    for f in pathlib.Path("voice").glob("*/script.json"):
        for lang, d in json.loads(f.read_text("utf-8")).items():
            for v in d["voices"]:
                out = f.parent / "audio" / f"{lang}_{v}"
                out.parent.mkdir(exist_ok=True)
                if not out.with_suffix(".mp3").exists():
                    await one("\n\n".join(" ".join(p) for p in d["paragraphs"]), v, out)
                    await asyncio.sleep(5)
asyncio.run(main())
