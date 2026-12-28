# FACTVERSE Daily Mystery Shorts — V2 + YouTube Upload
A GitHub Actions **system**, not an Android app. It creates one Hindi facts/mystery Short per successful scheduled run and can upload it to the connected YouTube channel.

## Video generation
- Scheduled target: 20:00 IST (GitHub may delay scheduled starts).
- Produces 1080×1920 MP4, thumbnail, script, metadata, SRT captions, voice audio, scene renders and visual attribution.
- Uses distinct reusable Wikimedia Commons photographs when available; missing scenes receive original, license-safe vector illustrations so a Commons outage or limited search results do not stop rendering. Photo attributions are included for downloaded photos.
- Voice preset: Edge Hindi neural TTS (`hi-IN-MadhurNeural`) is attempted first with brisk pacing. If Edge fails (for example HTTP 403), all scenes are regenerated consistently with Google gTTS Hindi. If both network services fail, the workflow uses the installed offline eSpeak-NG Hindi voice as an emergency basic synthetic fallback. Provider used is recorded in `quality_report.json`; voice styles differ. None of these options is vidIQ's proprietary Bunty voice or an exact voice clone. No vidIQ credits or paid voice API are used.
- Optional workflow environment tuning: `FACTVERSE_TTS_RATE` (default `+8%`), `FACTVERSE_TTS_PITCH` (default `+2Hz`), and `FACTVERSE_TTS_VOLUME` (default `+5%`).
- The curated fact library is small and is not independently fact-checked at runtime. Review every fact and visual before publishing.

## Optional YouTube upload
The workflow includes a YouTube Data API upload step. It skips uploading until all three GitHub Actions secrets are configured:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`

The default privacy is **private**. The video is uploaded privately for review, not automatically made public.

### One-time authorization (Android-friendly, supervised)
1. In Google Cloud Console, create/select a project, enable **YouTube Data API v3**, and configure the OAuth consent screen.
2. Create OAuth credentials and use Google's official OAuth Playground: https://developers.google.com/oauthplayground
3. In OAuth Playground settings, enable use of your own OAuth credentials and enter the client ID and client secret only on Google's trusted page.
4. In Step 1, authorize scope `https://www.googleapis.com/auth/youtube.upload` with the intended channel-owning Google account.
5. In Step 2, exchange the authorization code for tokens and copy the **refresh token**.
6. In GitHub: repository → Settings → Secrets and variables → Actions → New repository secret. Add the three secrets above. Never paste credentials into chat, source files, commits or screenshots.
7. Run the workflow manually once. Check YouTube Studio; the Short should be **Private**.

OAuth consent/testing configuration and Google's API quota/policies may affect uploads. If a refresh token expires or is revoked, repeat authorization. A successful render does not guarantee upload until secrets are configured correctly.

## Android workflow
Open repository in Chrome → Actions. A successful run creates the `FACTVERSE-Daily-Short` artifact. When YouTube credentials are configured, it also uploads the Short privately.
Artifacts are retained for 14 days. GitHub Actions usage is subject to GitHub terms and account limits. Have a parent/guardian supervise account authorization and publishing decisions. Never share passwords, OTPs, recovery codes or tokens.
