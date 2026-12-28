# FACTVERSE Daily Mystery Shorts — V4

A GitHub Actions **system**, not an Android app. After one-time repository setup, it attempts to create one Hindi mystery/facts Short per scheduled run. YouTube uploading is intentionally not included.

## What it creates
- `FACTVERSE_SHORT.mp4` — vertical 1080×1920 MP4 with Hindi TTS, narration text built into scene graphics and a quiet original ambient tone
- `THUMBNAIL.jpg` — 1280×720 thumbnail composition
- `script.txt`, `metadata.json`, `captions.srt`, `quality_report.json`, `voice.mp3`, and scene PNG files

## V4 improvements
- Each narration paragraph is synthesized as its own audio segment. Scene changes and SRT boundaries use measured segment durations.
- Hindi voice retry and fallback, topic JSON validation, unique IDs and HTTPS source checks.
- Topic rotation advances only after render and quality checks pass.
- Original illustrated scene cards (not photorealistic documentary footage).
- MP4/audio/resolution/duration/file-size validation.
- GitHub Actions installs FFmpeg and Noto Hindi fonts; artifacts retained for 14 days.
- Daily schedule targets 8 PM IST; GitHub may delay scheduled jobs.

## Important limits
1. No live research or independent fact-checking: facts come from the small curated JSON list. Verify sources before publishing.
2. Hindi TTS uses the unofficial `edge-tts` interface and Microsoft Edge voice; it may be rate-limited or changed.
3. Visuals are original illustrated cards, not cinematic stock footage.
4. No YouTube upload; output is an Actions artifact retained 14 days.
5. Exact scheduled start time is not guaranteed.
6. GitHub Actions usage is subject to GitHub terms and account limits.

## Android setup
Ask a parent/guardian to supervise GitHub account and public repository settings. Never share passwords, recovery codes or tokens.
1. Upload the extracted project contents to repository root, preserving `.github/workflows/daily.yml`, `src/`, and `data/`.
2. Open Actions, enable workflows if asked.
3. Run **FACTVERSE Daily Mystery Short** manually once.
4. Download `FACTVERSE-Daily-Short` artifact and review MP4, voice, captions, topic and source.
5. If it fails, inspect the first red step; never share secrets.

Schedule: `30 14 * * *` UTC = 20:00 IST target.

Add facts in `data/facts.json`; each entry needs unique `id`, `topic`, `category`, at least three non-empty `scenes`, and a trustworthy HTTPS `source`.
See `ANDROID_FINAL_SETUP.md` for details.
