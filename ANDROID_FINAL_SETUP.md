# FACTVERSE AUTOPILOT — FINAL ANDROID SETUP

This is a GitHub Actions automation system, not an Android app. It creates one Hindi facts/mystery Short per successful scheduled run. It does NOT publish to YouTube.

## One-time setup (Android only)
1. Keep this repository public only if comfortable with its contents being visible. Ask a parent/guardian to supervise GitHub account and public repository settings.
2. Upload project files preserving exact paths, including `.github/workflows/daily.yml`, `src/`, and `data/`.
3. Open Actions and enable workflows if asked.
4. Run **FACTVERSE Daily Mystery Short** manually once.
5. Download the `FACTVERSE-Daily-Short` artifact and review the MP4, Hindi voice, captions, topic and source before any publishing.
6. If it fails, inspect the first red step. Never share passwords, recovery codes, tokens or secrets.

## Schedule
`30 14 * * *` UTC = 20:00 IST target. GitHub may delay scheduled starts. Artifacts are retained for 14 days.

## Troubleshooting
- Missing workflow: check that `.github/workflows/daily.yml` is committed to the default branch.
- Permission/push failure: Repository → Settings → Actions → General → Workflow permissions; allow read and write permissions for this repository only.
- TTS/network error: Edge TTS is an unofficial external service and can be unavailable or rate-limited.
- Bad fact/source: do not publish it. Manually verify and replace the item in `data/facts.json`.

## Limits
No live research, independent fact verification, realistic live footage, Drive backup or YouTube upload. The current five topics are curated, not an ongoing news feed. Visuals are original illustrated cards, not documentary video. GitHub free usage is subject to current terms and account limits.
