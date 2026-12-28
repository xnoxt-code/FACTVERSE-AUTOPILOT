# FACTVERSE Daily Mystery Shorts — V2 Viral Renderer

A GitHub Actions **system**, not an Android app. It attempts to create one Hindi facts/mystery Short per scheduled run. YouTube uploading is intentionally not included.

## V2 production changes
- Searches Wikimedia Commons for distinct scene-specific photographs using the visual queries in `data/facts.json`.
- Only accepts assets whose Commons metadata identifies a reusable public-domain, CC0, CC BY or CC BY-SA license; saves creator, license and source details to `output/assets/ATTRIBUTION.json`.
- Requires at least 60% of scenes (minimum 3) to have downloaded licensed photo assets. If not, it fails rather than silently publishing another low-quality vector-card video.
- Uses dark cinematic photo treatments, stronger contrast, and a slow Ken Burns-style zoom on scene images.
- Tries Edge neural Hindi TTS first, Google Translate Hindi TTS as a secondary fallback, and eSpeak-NG only as a last-resort offline fallback.
- Uses medium H.264 encoding at CRF 20, 1080×1920, and checks audio/video streams, duration and resolution.
- Produces MP4, thumbnail, script, metadata, SRT captions, voice audio, scene renders, and attribution report.

## What remains limited
1. Wikimedia Commons images are still still photographs, not custom live-action video footage. Image search may return unsuitable images; review every output before publishing.
2. TTS services are external and can rate-limit or change. The offline fallback is robotic and should not be treated as publish-ready narration.
3. The fact library is curated and small. The system does not independently verify every claim at runtime. Check each source and the wording before publishing.
4. Scene captions are rendered as designed text panels; SRT is also included as a separate file.
5. No YouTube upload. Artifacts are retained for 14 days.
6. GitHub Actions schedules can start late and usage is subject to GitHub's terms and limits.

## Android workflow
1. Open Actions and run **FACTVERSE Daily Mystery Short**.
2. Wait for the run to finish successfully.
3. Download the `FACTVERSE-Daily-Short` artifact.
4. Review the MP4, pronunciation, scene relevance, thumbnail and `assets/ATTRIBUTION.json` before publishing.

Scheduled target: 20:00 IST (GitHub may delay scheduled starts).

Ask a parent/guardian to supervise GitHub account and repository visibility settings. Never share passwords, recovery codes or tokens.
