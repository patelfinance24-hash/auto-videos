"""Read every voice/*/script.json with Microsoft Edge voices, one mp3 per sentence."""
import asyncio, json, pathlib, edge_tts
FAILS = []
async def one(text, voice, out):
    for n in range(8):
        try:
            await edge_tts.Communicate(text, voice, rate="-7%", pitch="-3Hz").save(str(out))
            if out.stat().st_size > 1000:
                return
        except Exception as e:
            print("retry", out, e)
        await asyncio.sleep(min(45, 4 * 2 ** n))
    out.unlink(missing_ok=True)
    print("FAILED", out, flush=True)
    FAILS.append(str(out))
async def main():
    for f in pathlib.Path("voice").glob("*/script.json"):
        for lang, d in json.loads(f.read_text("utf-8")).items():
            for v in d["voices"]:
                o = f.parent / "audio" / lang / v
                o.mkdir(parents=True, exist_ok=True)
                for p, ss in enumerate(d["paragraphs"]):
                    for s, t in enumerate(ss):
                        q = o / f"{p:02d}_{s:02d}.mp3"
                        if not q.exists():
                            await one(t, v, q)
                            await asyncio.sleep(0.8)
                print(lang, v, "done", flush=True)
asyncio.run(main())
print(len(FAILS), "failed")
