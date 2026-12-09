#!/usr/bin/env python3
"""Daily job: take the oldest episode from episodes/queue, make the video, post it,
and move the episode to episodes/done with a record of what happened.

Platforms are skipped automatically when their secrets are not set, so the pipeline
can be tested before YouTube/Instagram are connected (the video is still saved as a
downloadable file on the GitHub run page).
"""
import json
import os
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))


def main():
    queue = sorted((ROOT / "episodes/queue").glob("*.json"))
    if not queue:
        print("Queue is empty: nothing to post today.")
        return 0
    ep_path = queue[0]
    print(f"Episode: {ep_path.name}", flush=True)

    from validate import check
    errs = check(ep_path)
    if errs:
        print("Episode file has problems:", *errs, sep="\n - ")
        return 1

    out = ROOT / "out"
    subprocess.run([sys.executable, str(ROOT / "pipeline/make_video.py"), str(ep_path), "--out", str(out)], check=True)
    video = out / "video.mp4"
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    record = {"made_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "video": json.loads((out / "result.json").read_text())}

    failed = False
    if all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
        try:
            from post_youtube import upload
            record["youtube"] = upload(video, ep)
        except Exception as e:
            traceback.print_exc()
            record["youtube_error"] = str(e)[:500]
            failed = True
    else:
        record["youtube"] = "skipped (secrets not set)"

    if all(os.environ.get(k) for k in ("IG_USER_ID", "IG_ACCESS_TOKEN")):
        try:
            from post_instagram import publish
            record["instagram"] = publish(str(video), ep)
        except Exception as e:
            traceback.print_exc()
            record["instagram_error"] = str(e)[:500]
            failed = True
    else:
        record["instagram"] = "skipped (secrets not set)"

    if all(str(record.get(k, "")).startswith("skipped") for k in ("youtube", "instagram")):
        # Nothing is connected yet: this was a preview. Keep the episode queued so it is
        # posted for real once YouTube/Instagram are set up.
        print("Preview only (no platform connected). Episode stays in the queue.")
        (ROOT / "episodes/last_preview.json").write_text(
            json.dumps({"episode": ep_path.name, **record}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(record, ensure_ascii=False, indent=2))
        return 0

    # Move to done (even on a posting error, so nothing gets posted twice)
    ep["_result"] = record
    done = ROOT / "episodes/done" / ep_path.name
    done.parent.mkdir(parents=True, exist_ok=True)
    done.write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
    ep_path.unlink()
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
