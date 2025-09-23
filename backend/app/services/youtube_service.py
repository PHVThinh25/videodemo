



import os, json, httpx
from typing import Optional, List, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from pathlib import Path

from app.repositories import channel_repo
from app.models.video_models import Video

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

class YouTubeService:
    async def _ensure_access_token(self, db: Session, channel) -> str:
        """Trả về access_token còn hạn; nếu hết hạn thì refresh từ channel_metadata.refresh_token."""
        token = channel.access_token
        if channel.token_expires_at and channel.token_expires_at <= datetime.utcnow():
            refresh = (channel.channel_metadata or {}).get("refresh_token")
            if not refresh:
                raise RuntimeError("YouTube token expired and no refresh_token")
            async with httpx.AsyncClient(timeout=20) as client:
                r = await client.post(GOOGLE_TOKEN_URL, data={
                    "grant_type": "refresh_token",
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "refresh_token": refresh,
                })
                r.raise_for_status()
                js = r.json()
            token = js["access_token"]
            expires = datetime.utcnow() + timedelta(seconds=int(js.get("expires_in", 3600)))
            channel_repo.update_tokens(db, channel.id, access_token=token, token_expires_at=expires)
        return token

    async def post_video_via_channel(
        self, db: Session, *, channel_id: int, video_id: int, title: str,
        description: str, tags: Optional[List[str]], privacy_status: str, schedule_time_iso: Optional[str],
    ) -> Tuple[bool, dict]:
        ch = channel_repo.get_by_id(db, channel_id)
        if not ch or ch.platform != "youtube":
            return False, {"error": "YouTube channel not found"}
        token = await self._ensure_access_token(db, ch)

        # Lấy file video từ bảng videos
        video: Video = db.get(Video, video_id)
        if not video or not getattr(video, "file_path", None):
            return False, {"error": "Video file not found"}
        file_path = Path(video.file_path)
        if not file_path.exists():
            return False, {"error": "Video path missing on disk"}

        # INIT resumable upload
        meta = {
            "snippet": {"title": title, "description": description},
            "status": {"privacyStatus": privacy_status},
        }
        if tags: meta["snippet"]["tags"] = tags
        if schedule_time_iso:
            meta["status"]["publishAt"] = schedule_time_iso
            meta["status"]["selfDeclaredMadeForKids"] = False

        init_headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/mp4",
        }

        async with httpx.AsyncClient(timeout=None) as client:
            init = await client.post(
                "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                headers=init_headers, content=json.dumps(meta)
            )
            init.raise_for_status()
            upload_url = init.headers.get("Location")
            if not upload_url:
                return False, {"error": "Missing resumable upload location"}

            # Upload một phát (có thể tách chunk nếu file lớn)
            data = file_path.read_bytes()
            up = await client.put(upload_url, content=data, headers={
                "Authorization": f"Bearer {token}",
                "Content-Length": str(len(data)),
                "Content-Type": "video/mp4",
                "Content-Range": f"bytes 0-{len(data)-1}/{len(data)}",
            })
            if up.status_code not in (200, 201, 204):
                return False, {"error": f"Upload failed {up.status_code}: {up.text}"}
            try:
                js = up.json()
            except Exception:
                js = {}
        return True, {"video_id": js.get("id")}

