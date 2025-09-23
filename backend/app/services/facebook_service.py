



import httpx, json, time
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.core.settings import get_settings
from app.models.channel_models import Channel

class FacebookService:
    def __init__(self):
        self.settings = get_settings()

    # 1) Chuẩn bị tham số schedule (FB yêu cầu >= now + 10 phút)
    def _prepare_schedule(
        self,
        params: Dict[str, Any],
        schedule_unix: Optional[int],
        schedule_iso: Optional[str],
    ) -> None:
        ts: Optional[int] = None
        if schedule_iso:
            try:
                dt = datetime.fromisoformat(schedule_iso)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                ts = int(dt.timestamp())
            except Exception:
                ts = None
        if schedule_unix is not None and ts is None:
            ts = int(schedule_unix)
        if ts:
            now = int(time.time())
            if ts < now + 600:
                ts = now + 600
            params["published"] = "false"
            params["scheduled_publish_time"] = ts

    # 2) Lấy token & page_id từ Channel
    def get_channel_token_and_page(self, db: Session, channel_id: int) -> Tuple[str, str]:
        ch = db.query(Channel).filter(Channel.id == channel_id).first()
        if not ch or ch.platform != "facebook" or not ch.access_token:
            return "", ""
        return ch.access_token, ch.external_id

    # 3) Đăng feed (status text)
    async def post_feed(
        self,
        page_token: str,
        page_id: str,
        message: str | None = None,
        schedule_unix: Optional[int] = None,
        schedule_iso: Optional[str] = None,
    ) -> Dict[str, Any]:
        s = self.settings
        data: Dict[str, Any] = {"access_token": page_token}
        if message:
            data["message"] = message
        self._prepare_schedule(data, schedule_unix, schedule_iso)
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(f"https://graph.facebook.com/{s.FB_GRAPH_VERSION}/{page_id}/feed", data=data)
            r.raise_for_status()
            return r.json()

    # 4) Đăng photo (ảnh URL + caption)
    async def post_photo(
        self,
        page_token: str,
        page_id: str,
        image_url: str,
        caption: Optional[str] = None,
        schedule_unix: Optional[int] = None,
        schedule_iso: Optional[str] = None,
    ) -> Dict[str, Any]:
        s = self.settings
        data: Dict[str, Any] = {"access_token": page_token, "url": image_url}
        if caption:
            data["caption"] = caption
        self._prepare_schedule(data, schedule_unix, schedule_iso)
        async with httpx.AsyncClient(timeout=300) as client:
            r = await client.post(f"https://graph.facebook.com/{s.FB_GRAPH_VERSION}/{page_id}/photos", data=data)
            r.raise_for_status()
            return r.json()

    # 5) Đăng video (file_url public)
    async def post_video(
        self,
        page_token: str,
        page_id: str,
        file_url: str,
        description: Optional[str] = None,
        schedule_unix: Optional[int] = None,
        schedule_iso: Optional[str] = None,
    ) -> Dict[str, Any]:
        s = self.settings
        data: Dict[str, Any] = {"access_token": page_token, "file_url": file_url}
        if description:
            data["description"] = description
        self._prepare_schedule(data, schedule_unix, schedule_iso)
        async with httpx.AsyncClient(timeout=None) as client:
            r = await client.post(f"https://graph.facebook.com/{s.FB_GRAPH_VERSION}/{page_id}/videos", data=data)
            r.raise_for_status()
            return r.json()
    # 6) Đăng nhiều ảnh
    async def post_photos(
        self,
        page_token: str,
        page_id: str,
        image_urls: List[str],
        message: Optional[str] = None,
        schedule_unix: Optional[int] = None,
        schedule_iso: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not image_urls or len(image_urls) < 2:
            return {"error": True, "msg": "Need at least 2 image_urls"}
        media_ids: List[str] = []
        v = self.settings.FB_GRAPH_VERSION

        async with httpx.AsyncClient(timeout=300) as client:
            # B1) upload từng ảnh unpublished
            for url in image_urls:
                r = await client.post(
                    f"https://graph.facebook.com/{v}/{page_id}/photos",
                    data={
                        "url": url,
                        "published": "false",
                        "access_token": page_token,
                    },
                )
                try:
                    body = r.json()
                except Exception:
                    body = {"raw": r.text}

                if r.status_code >= 400:
                    return {"error": True, "step": "upload", "status": r.status_code, "fb": body}

                pid = body.get("id")
                if not pid:
                    return {"error": True, "step": "upload", "status": r.status_code, "fb": body}
                media_ids.append(pid)

            # B2) publish bài với attached_media[*]
            data: Dict[str, Any] = {"access_token": page_token}
            if message:
                data["message"] = message

            # attached_media[n] là 1 chuỗi JSON {"media_fbid":"<id>"}
            for idx, mid in enumerate(media_ids):
                data[f"attached_media[{idx}]"] = json.dumps({"media_fbid": mid})

            # (tuỳ chọn) Lên lịch
            self._prepare_schedule(data, schedule_unix, schedule_iso)

            r2 = await client.post(
                f"https://graph.facebook.com/{v}/{page_id}/feed",
                data=data,
            )
            try:
                body2 = r2.json()
            except Exception:
                body2 = {"raw": r2.text}

            if r2.status_code >= 400:
                return {"error": True, "step": "publish", "status": r2.status_code, "fb": body2}

            return body2
