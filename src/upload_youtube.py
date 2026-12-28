import json, os, sys
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"

def main():
    client_id = os.getenv("YOUTUBE_CLIENT_ID")
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET")
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN")
    if not all([client_id, client_secret, refresh_token]):
        print("UPLOAD_SKIPPED: Add YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET and YOUTUBE_REFRESH_TOKEN to GitHub Actions secrets.")
        return 0
    video, meta = OUT / "FACTVERSE_SHORT.mp4", OUT / "metadata.json"
    if not video.is_file() or not meta.is_file():
        raise RuntimeError("Generated MP4 or metadata.json is missing.")
    data = json.loads(meta.read_text(encoding="utf-8"))
    creds = Credentials(None, refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token", client_id=client_id,
        client_secret=client_secret, scopes=["https://www.googleapis.com/auth/youtube.upload"])
    creds.refresh(Request())
    youtube = build("youtube", "v3", credentials=creds, cache_discovery=False)
    privacy = os.getenv("YOUTUBE_PRIVACY_STATUS", "private").lower()
    if privacy not in {"private", "unlisted", "public"}:
        raise RuntimeError("Invalid YOUTUBE_PRIVACY_STATUS.")
    body = {"snippet": {
        "title": str(data.get("title", "FACTVERSE Hindi Facts #Shorts"))[:100],
        "description": str(data.get("description", "FACTVERSE — Duniya Ke Ansune Raaz"))[:5000],
        "tags": list(dict.fromkeys([str(t).lstrip("#")[:100] for t in data.get("hashtags", [])] + ["FACTVERSE", "Hindi Facts", "Mystery Shorts"]))[:20],
        "categoryId": "27"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": True}}
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8*1024*1024, resumable=True)
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = req.next_chunk()
    vid = response.get("id")
    if not vid: raise RuntimeError("YouTube API did not return a video ID.")
    print(f"YOUTUBE_UPLOAD_SUCCESS: video_id={vid} privacy={privacy}")
    print(f"https://www.youtube.com/watch?v={vid}")
    return 0

if __name__ == "__main__":
    try: sys.exit(main())
    except HttpError as exc:
        print(f"YouTube API upload failed: {exc}", file=sys.stderr); sys.exit(1)
    except Exception as exc:
        print(f"YouTube upload failed: {exc}", file=sys.stderr); sys.exit(1)
