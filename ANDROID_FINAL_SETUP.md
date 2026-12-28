# FACTVERSE AUTOPILOT — ANDROID SETUP
This is a GitHub Actions cloud system, not an Android APK. It generates one Hindi facts/mystery Short per successful scheduled run and supports optional YouTube upload.

## Video generation
1. Open repository → Actions.
2. Enable workflows if GitHub asks.
3. Run **FACTVERSE Daily Mystery Short** manually once.
4. Download the `FACTVERSE-Daily-Short` artifact and review the MP4, Hindi voice, captions, topic, source and visual attribution.

## Enable YouTube upload (one-time, supervised)
Upload code is included, but YouTube authorization is not automatic. The upload step safely skips until these repository Actions secrets exist:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`

Use Google Cloud Console to enable YouTube Data API v3, configure OAuth consent, create OAuth credentials, and use Google's official OAuth Playground (https://developers.google.com/oauthplayground) to authorize the intended channel with scope `https://www.googleapis.com/auth/youtube.upload`. Exchange the code for a refresh token. Add all three values under GitHub repository → Settings → Secrets and variables → Actions. Never put them in code, commits, chat or screenshots.

The workflow uploads as **Private** by default for review. Public publishing is not enabled by default. Have a parent/guardian supervise channel authorization and publication choices. Never share passwords, OTPs, recovery codes or tokens.

## Schedule and limitations
`30 14 * * *` UTC = 20:00 IST target; GitHub may delay scheduled starts. Artifacts are retained for 14 days. The fact library is curated and small, not live-researched or independently fact-checked. Review each video before public release. GitHub Actions and YouTube API usage are subject to their limits and policies.
