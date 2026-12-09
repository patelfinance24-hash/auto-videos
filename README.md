# auto-videos

Free, fully automatic daily Hindi comedy Shorts/Reels — **Sharma Parivar**.

- **Script:** written daily by a Claude scheduled task → `episodes/queue/`
- **Video:** GitHub Actions (free) — Microsoft Edge Hindi voices, Pollinations AI pictures, FFmpeg captions
- **Posting:** YouTube Data API + Instagram Graph API (both free)

Setup: see [docs/SETUP.md](docs/SETUP.md). Episode format and writing rules: [prompts/episode_writer.md](prompts/episode_writer.md).

Test locally without internet: `python pipeline/make_video.py episodes/queue/<file>.json --out out --offline`
