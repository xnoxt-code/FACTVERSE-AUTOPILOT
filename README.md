# FACTVERSE AUTOPILOT — Daily Hindi Mystery/Facts Shorts

**A GitHub Actions automation system (not an Android app).** It generates one vertical Hindi Short per scheduled run and stores the finished production package as a GitHub Actions artifact. YouTube auto-upload is intentionally disabled; upload the MP4 manually after reviewing it.

## What runs automatically

- Daily scheduled render target: **20:00 India Standard Time** (14:30 UTC). GitHub can delay scheduled starts.
- Manual run is available from **GitHub → Actions → FACTVERSE Daily Mystery Short → Run workflow**.
- Hindi narration currently uses free Google gTTS Hindi, with audio mastered at 1.08× speed. It is not the proprietary vidIQ Bunty voice and is not an exact clone. The actual provider is recorded in `output/quality_report.json`. No vidIQ account, API key or voice credits are required.
- Each scene uses a reusable Wikimedia Commons photo when a suitable licensed image is found; otherwise an original vector illustration is generated. Image credits are written to `output/assets/ATTRIBUTION.json`.
- Renders a **1080×1920 MP4** with scene transitions, Hindi captions, normalized voice audio, an original procedurally generated quiet ambient music bed, thumbnail, script and upload metadata.
- Checks that the MP4 contains audio and video, has the expected resolution, has matching audio/video duration, and that required production files exist.
- Advances the topic cursor only after the artifact upload succeeds.

## Get your finished Short on Android

1. Open the [FACTVERSE Actions page](https://github.com/xnoxt-code/FACTVERSE-AUTOPILOT/actions).
2. Open the latest successful **FACTVERSE Daily Mystery Short** run.
3. In **Artifacts**, download `FACTVERSE-Daily-Short`.
4. Extract the ZIP and review `FACTVERSE_SHORT.mp4`, `quality_report.json`, `captions.srt` and `assets/ATTRIBUTION.json`.
5. Upload the MP4 manually in YouTube Studio when you are satisfied with the content.

Artifacts are retained for **14 days**, so download them before they expire.

## Final operating mode

- The workflow creates a review-ready artifact only. It has no YouTube publishing step, no YouTube OAuth connection and no automatic upload path.
- Publishing is a separate manual action performed by the channel owner after reviewing the MP4, title, description and source.
- A successful GitHub run verifies the generated package for that run; it cannot guarantee future scheduled runs or the availability of external services.

## Important limitations — read before publishing

- **No YouTube auto-upload:** intentionally removed at the user's request.
- **No exact Bunty voice:** vidIQ Bunty is a credit-based proprietary voice and is not part of this free workflow. FACTVERSE uses free Hindi TTS providers instead; the sound is not identical to Bunty. No vidIQ API key or credits are used.
- **No live fact discovery or independent fact-checking:** topics come from the curated `data/facts.json` library. Check the linked source and claims before publishing. The library currently contains a small starter set, not an endless research engine.
- **Visuals are not guaranteed to be photographs:** vector illustrations fill gaps when no suitable licensed Commons photo is found. Review every scene.
- **Captions use estimated phrase timing**, not word-level speech alignment. No dedicated sound-effect library is included; the ambient bed is original procedurally generated audio, not a licensed song.
- GitHub's free Actions allowance, schedule delays, service availability and external TTS rate limits apply. This is not guaranteed unlimited or uninterrupted hosting.

## Repository layout

- `src/generate.py` — narration, scenes, captions, thumbnail, MP4 render and quality checks.
- `src/visuals.py` — Wikimedia Commons lookup, license filtering and attribution.
- `data/facts.json` — curated Hindi fact scripts and source links.
- `data/cursor.txt` — topic rotation state.
- `.github/workflows/daily.yml` — daily schedule and artifact workflow.

## Troubleshooting

- **No artifact:** open the failed run and inspect the first red step and its log.
- **TTS provider changes:** check `voice_mode` in `quality_report.json`; a fallback can sound different.
- **Illustration-heavy video:** Commons may not have returned suitable allowed photos for the selected topic. Review before publishing.
- **Schedule did not start at exactly 20:00:** scheduled GitHub Actions jobs can be delayed; use **Run workflow** for an immediate render.

## Safety and account access

Keep this repository free of passwords, OAuth tokens and private keys. Never paste secrets into chat, source files, commits or screenshots. Have a parent/guardian supervise account access and publishing decisions.
