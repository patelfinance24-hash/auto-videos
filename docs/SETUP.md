# One-time setup (about 45–60 minutes, all free)

After this, everything runs by itself every day. You only do these logins once.

All passwords/keys go into **GitHub secrets** (they stay hidden, even though the repository is public):
open https://github.com/patelfinance24-hash/auto-videos/settings/secrets/actions → **New repository secret** → type the **Name** exactly as written below → paste the value → **Add secret**.

---

## 1. Free AI pictures — Pollinations (5 min)
1. Open https://enter.pollinations.ai and sign in with GitHub.
2. Create an API key. Pick the **secret key** (starts with `sk_`).
3. Add secret → Name: `POLLINATIONS_KEY` → Value: the key.

Without this key the video still gets made, but with plain coloured backgrounds instead of cartoon pictures.

---

## 2. YouTube (20 min)
1. Open https://console.cloud.google.com → top bar → **New project** → name `auto-videos` → Create.
2. Search bar → **YouTube Data API v3** → **Enable**.
3. Left menu → **Google Auth Platform / OAuth consent screen** → Get started → App name `auto-videos`, your email → Audience **External** → finish.
   Then under **Audience**, click **Publish app** (so the login does not expire after 7 days). It will say "unverified" — that is fine for your own channel.
4. **Clients / Credentials** → Create OAuth client → Type **Web application** → under *Authorized redirect URIs* add
   `https://developers.google.com/oauthplayground` → Create. Copy the **Client ID** and **Client secret**.
5. Open https://developers.google.com/oauthplayground → gear icon (top right) → tick **Use your own OAuth credentials** → paste the Client ID and secret.
6. On the left, in *Input your own scopes*, paste `https://www.googleapis.com/auth/youtube.upload` → **Authorize APIs** → choose the Google account **and the channel** the videos should go to → if you see "Google hasn't verified this app", click **Advanced → Go to auto-videos** → Allow.
7. Click **Exchange authorization code for tokens** → copy the **Refresh token**.
8. Add 3 secrets: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
9. **Important:** YouTube keeps videos uploaded by your own API project **private** until Google approves it. Apply (free) here:
   https://support.google.com/youtube/contact/yt_api_form — choose the audit option, describe: "Personal tool that uploads my own original animated videos to my own channel once a day." Approval takes weeks and is not guaranteed. Until then, the private videos can be made public by hand in YouTube Studio.

---

## 3. Instagram (20 min)
Before you start: the Instagram account must be a **Professional account** (Creator or Business) and **linked to a Facebook Page** (Instagram → Settings → Account type and tools; link the Page in Accounts Center).

1. Open https://developers.facebook.com → **My Apps → Create app** → type **Business** → name `auto-videos` → Create.
2. Open the Graph API Explorer: https://developers.facebook.com/tools/explorer → on the right choose your app → **Get User Access Token** → tick these permissions:
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management` → **Generate Access Token** → allow it for your Page and Instagram account.
3. Make it long-lasting: open https://developers.facebook.com/tools/debug/accesstoken → paste the token → **Debug** → **Extend Access Token** → copy the new token.
4. Back in the Graph API Explorer, paste that long token in the token box, then in the query box type:
   `me/accounts?fields=name,access_token,instagram_business_account` → **Submit**.
5. For your Page in the result, copy:
   - `access_token` → secret `IG_ACCESS_TOKEN` (this Page token does not expire)
   - `instagram_business_account` → `id` → secret `IG_USER_ID`

---

## 4. Test it
Open https://github.com/patelfinance24-hash/auto-videos/actions → **Make and post video** → **Run workflow**
(it needs at least one file in `episodes/queue/`). When it finishes, the video can be downloaded from the run page under **Artifacts**.
A red ❌ means something failed; GitHub emails you, and the log says why.

## How the daily run works
1. A Claude scheduled task writes a new episode every day (`prompts/episode_writer.md`) and pushes it to `episodes/queue/`.
2. That push starts the GitHub workflow, which makes the video (voices, pictures, captions) and posts it.
3. The episode moves to `episodes/done/` with the YouTube/Instagram IDs.
