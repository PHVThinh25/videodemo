



import httpx
from typing import Tuple
from pathlib import Path
from sqlalchemy.orm import Session
from app.repositories import channel_repo
from app.models.video_models import Video
from datetime import datetime

class TikTokService:
    async def _ensure_access_token(self, channel) -> str:
        # Tuỳ app: nếu có refresh_token thì thêm đoạn refresh tương tự YouTube
        if channel.token_expires_at and channel.token_expires_at <= datetime.utcnow():
            refresh = (channel.channel_metadata or {}).get("refresh_token")
            if not refresh:
                raise RuntimeError("TikTok token expired and no refresh_token")
            # TODO: implement refresh theo docs app của bạn
        return channel.access_token

    async def post_video_via_channel(
        self, db: Session, *, channel_id: int, video_id: int, caption: str
    ) -> Tuple[bool, dict]:
        ch = channel_repo.get_by_id(db, channel_id)
        if not ch or ch.platform != "tiktok":
            return False, {"error": "TikTok channel not found"}
        token = await self._ensure_access_token(ch)

        video: Video = db.get(Video, video_id)
        if not video or not getattr(video, "file_path", None):
            return False, {"error": "Video file not found"}
        file_path = Path(video.file_path)
        if not file_path.exists():
            return False, {"error": "Video path missing on disk"}
        data = file_path.read_bytes()

        async with httpx.AsyncClient(timeout=None) as client:
            # 1) INIT
            r1 = await client.post(
                "https://open.tiktokapis.com/v2/post/publish/inbox/init/",
                headers={"Authorization": f"Bearer {token}"},
                json={"source": "FILE"}
            )
            r1.raise_for_status()
            ctx = r1.json().get("data") or {}
            upload_url = ctx.get("upload_url")
            publish_id = ctx.get("publish_id")

            # 2) UPLOAD
            r2 = await client.put(upload_url, content=data)
            r2.raise_for_status()

            # 3) PUBLISH
            r3 = await client.post(
                "https://open.tiktokapis.com/v2/post/publish/video/",
                headers={"Authorization": f"Bearer {token}"},
                json={"publish_id": publish_id, "caption": caption or ""}
            )
            r3.raise_for_status()
            out = r3.json().get("data") or {}

        return True, {"video_id": out.get("video_id")}
