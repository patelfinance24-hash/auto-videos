#!/usr/bin/env python3
"""Upload a finished video to YouTube as a Short using the free YouTube Data API.

Needs these GitHub secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (see docs/SETUP.md).
Note: until Google approves your API project (free audit), YouTube keeps API uploads private.
"""
import json
import os
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


def upload(video_path, ep, thumb=None):
    creds = Credentials(
        None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    tags = [h.lstrip("#") for h in ep.get("hashtags", [])]
    desc = f"{ep.get('caption', '')}\n\n{' '.join(ep.get('hashtags', []))}"
    if "#shorts" not in desc.lower():
        desc += " #Shorts"
    body = {
        "snippet": {
            "title": ep.get("youtube_title", ep["title"])[:100],
            "description": desc[:4900],
            "tags": tags[:15],
            "categoryId": "23",  # Comedy
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi",
        },
        "status": {
            "privacyStatus": os.environ.get("YT_PRIVACY", "public"),
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"[youtube] uploaded {int(status.progress() * 100)}%", flush=True)
    vid = resp["id"]
    print(f"[youtube] done: https://youtube.com/shorts/{vid}", flush=True)
    return vid


if __name__ == "__main__":
    ep = json.load(open(sys.argv[2], encoding="utf-8"))
    upload(sys.argv[1], ep)
