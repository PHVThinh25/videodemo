



import httpx
from typing import Any, Dict, Optional, Tuple
from sqlalchemy.orm import Session

from app.core.settings import get_settings
from app.repositories import channel_repo


class InstagramService:
    def __init__(self):
        self.settings = get_settings()

    def get_channel_token_and_igid(self, db: Session, channel_id: int) -> Tuple[str, str]:
        ch = channel_repo.get_by_id(db, channel_id)
        if not ch or ch.platform != "instagram" or not ch.access_token:
            return "", ""
        return ch.access_token, ch.external_id

    async def create_media_container(
        self,
        token: str,
        ig_user_id: str,
        *,
        image_url: Optional[str] = None,
        video_url: Optional[str] = None,
        caption: Optional[str] = None,
        is_reel: bool = False,
    ) -> Optional[str]:
        endpoint = f"https://graph.facebook.com/{self.settings.FB_GRAPH_VERSION}/{ig_user_id}/media"
        data: Dict[str, Any] = {"access_token": token}
        if image_url:
            data["image_url"] = image_url
        if video_url:
            data["media_type"] = "REELS" if is_reel else "VIDEO"
            data["video_url"] = video_url
        if caption:
            data["caption"] = caption

        async with httpx.AsyncClient(timeout=None) as client:
            r = await client.post(endpoint, data=data)
            if r.status_code >= 400:
                # Trả nội dung lỗi để debug
                try:
                    return None  # hoặc return {"error": r.json()}
                except Exception:
                    return None
            return (r.json() or {}).get("id")

    async def publish_container(self, token: str, ig_user_id: str, creation_id: str) -> Dict[str, Any]:
        endpoint = f"https://graph.facebook.com/{self.settings.FB_GRAPH_VERSION}/{ig_user_id}/media_publish"
        async with httpx.AsyncClient(timeout=180) as client:
            r = await client.post(endpoint, data={"creation_id": creation_id, "access_token": token})
            r.raise_for_status()
            return r.json()

    async def post_photo(self, token: str, ig_user_id: str, image_url: str, caption: Optional[str] = None) -> Dict[str, Any]:
        cid = await self.create_media_container(token, ig_user_id, image_url=image_url, caption=caption)
        if not cid:
            return {"error": "failed_to_create_container"}
        return await self.publish_container(token, ig_user_id, cid)

    async def post_video(
        self,
        token: str,
        ig_user_id: str,
        video_url: str,
        caption: Optional[str] = None,
        is_reel: bool = True,
    ) -> Dict[str, Any]:
        cid = await self.create_media_container(
            token,
            ig_user_id,
            video_url=video_url,
            caption=caption,
            is_reel=is_reel,
        )
        if not cid:
            return {"error": "failed_to_create_container"}
        return await self.publish_container(token, ig_user_id, cid)
