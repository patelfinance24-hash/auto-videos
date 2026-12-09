#!/usr/bin/env python3
"""Publish a finished video to Instagram as a Reel using Meta's free Graph API
(resumable upload, so the video does not need to be hosted anywhere).

Needs GitHub secrets: IG_USER_ID and IG_ACCESS_TOKEN (a Facebook Page access token
that never expires; see docs/SETUP.md). Optional variable GRAPH_API_VERSION.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

VER = os.environ.get("GRAPH_API_VERSION", "v24.0")


def call(method, url, data=None, headers=None, body=None):
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Instagram API error {e.code}: {e.read().decode()[:800]}")


def publish(video_path, ep):
    ig = os.environ["IG_USER_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]
    caption = f"{ep.get('caption', '')}\n\n{' '.join(ep.get('hashtags', []))}"[:2100]
    auth = {"Authorization": f"OAuth {token}"}

    c = call("POST", f"https://graph.facebook.com/{VER}/{ig}/media",
             data={"media_type": "REELS", "upload_type": "resumable", "caption": caption,
                   "share_to_feed": "true", "access_token": token})
    cid, uri = c["id"], c["uri"]
    print(f"[instagram] container {cid}", flush=True)

    size = os.path.getsize(video_path)
    with open(video_path, "rb") as f:
        up = call("POST", uri, headers={**auth, "offset": "0", "file_size": str(size),
                                         "Content-Type": "application/octet-stream"}, body=f.read())
    print("[instagram] upload:", up, flush=True)

    for _ in range(60):  # up to ~10 minutes of processing
        st = call("GET", f"https://graph.facebook.com/{VER}/{cid}?fields=status_code,status", headers=auth)
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram processing failed: {st}")
        time.sleep(10)
    else:
        raise RuntimeError("Instagram processing timed out")

    pub = call("POST", f"https://graph.facebook.com/{VER}/{ig}/media_publish",
               data={"creation_id": cid, "access_token": token})
    print(f"[instagram] published media id {pub.get('id')}", flush=True)
    return pub.get("id")


if __name__ == "__main__":
    ep = json.load(open(sys.argv[2], encoding="utf-8"))
    publish(sys.argv[1], ep)
