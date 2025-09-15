


# app/services/facebook_client.py
import httpx
import mimetypes
import pathlib
from typing import List, Optional, Dict, Any

class FacebookGraph:
    def __init__(self, version: str = "v23.0", timeout: float = 120.0):
        self.base = f"https://graph.facebook.com/{version}"
        self.vbase = f"https://graph-video.facebook.com/{version}"
        self.timeout = timeout

    async def _post(self, url: str, data: Dict[str, Any] = None, files=None):
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.post(url, data=data, files=files)
            ok = r.status_code in (200, 201)
            payload = {}
            try:
                payload = r.json()
            except Exception:
                payload = {"error": r.text}
            return {"success": ok, **payload}

    async def _get(self, url: str, params: Dict[str, Any] = None):
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.get(url, params=params)
            ok = r.status_code == 200
            payload = {}
            try:
                payload = r.json()
            except Exception:
                payload = {"error": r.text}
            return {"success": ok, **payload}

    async def _delete(self, url: str, params: Dict[str, Any] = None):
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.delete(url, params=params)
            ok = r.status_code == 200
            payload = {}
            try:
                payload = r.json()
            except Exception:
                payload = {"error": r.text}
            return {"success": ok, **payload}

    # ------------ helpers ------------
    @staticmethod
    def _mime(path: str, fallback: str) -> str:
        return mimetypes.guess_type(path)[0] or fallback

    @staticmethod
    def _message(caption: Optional[str], hashtags: Optional[str]) -> Optional[str]:
        parts = [(caption or "").strip(), (hashtags or "").strip()]
        parts = [p for p in parts if p]
        return "\n\n".join(parts) if parts else None

    # ------------ pages ------------
    async def verify_page(self, page_id: str, access_token: str):
        url = f"{self.base}/{page_id}"
        return await self._get(url, {"access_token": access_token, "fields": "id,name"})

    # ------------ feed ------------
    async def post_feed(
        self,
        page_id: str,
        access_token: str,
        message: Optional[str] = None,
        link: Optional[str] = None,
        published: bool = True,
        scheduled_publish_time: Optional[int] = None,
        attached_media: Optional[List[dict]] = None,
    ):
        url = f"{self.base}/{page_id}/feed"
        data: Dict[str, Any] = {"access_token": access_token}
        if message:
            data["message"] = message
        if link:
            data["link"] = link
        if attached_media:
            for i, media in enumerate(attached_media):
                data[f"attached_media[{i}]"] = str(media).replace("'", '"')
        if not published:
            data["published"] = "false"
        if scheduled_publish_time:
            data["scheduled_publish_time"] = str(scheduled_publish_time)
        return await self._post(url, data=data)

    # ------------ photos ------------
    async def upload_photo(
        self,
        page_id: str,
        access_token: str,
        photo_url: Optional[str] = None,
        photo_path: Optional[str] = None,
        caption: Optional[str] = None,
        published: bool = True,
        scheduled_publish_time: Optional[int] = None,
    ):
        url = f"{self.base}/{page_id}/photos"
        data: Dict[str, Any] = {"access_token": access_token}
        if caption:
            data["caption"] = caption
        if not published:
            data["published"] = "false"
        if scheduled_publish_time:
            data["scheduled_publish_time"] = str(scheduled_publish_time)

        files = None
        if photo_url:
            data["url"] = photo_url
        elif photo_path:
            files = {
                "source": (
                    pathlib.Path(photo_path).name,
                    open(photo_path, "rb"),
                    self._mime(photo_path, "image/jpeg"),
                )
            }
        else:
            return {"success": False, "error": "photo_url or photo_path is required"}

        return await self._post(url, data=data, files=files)

    # ------------ videos ------------
    async def upload_video(
        self,
        page_id: str,
        access_token: str,
        video_path: Optional[str] = None,
        file_url: Optional[str] = None,
        description: Optional[str] = None,
        published: bool = True,
        scheduled_publish_time: Optional[int] = None,
    ):
        url = f"{self.vbase}/{page_id}/videos"
        data: Dict[str, Any] = {"access_token": access_token}
        if description:
            data["description"] = description
        if not published:
            data["published"] = "false"
        if scheduled_publish_time:
            data["scheduled_publish_time"] = str(scheduled_publish_time)

        files = None
        if file_url:
            data["file_url"] = file_url
        elif video_path:
            files = {
                "source": (
                    pathlib.Path(video_path).name,
                    open(video_path, "rb"),
                    self._mime(video_path, "video/mp4"),
                )
            }
        else:
            return {"success": False, "error": "file_url or video_path is required"}

        return await self._post(url, data=data, files=files)

    # ------------ multi-photos feed ------------
    async def create_multi_photo_post(
        self,
        page_id: str,
        access_token: str,
        photo_urls: List[str],
        message: Optional[str] = None,
        published: bool = True,
        scheduled_publish_time: Optional[int] = None,
    ):
        photo_ids = []
        for u in photo_urls:
            up = await self.upload_photo(
                page_id, access_token, photo_url=u, published=False
            )
            if not up.get("success"):
                return up
            pid = up.get("id")
            if not pid:
                return {"success": False, "error": f"no id for photo {u}"}
            photo_ids.append(pid)
        attached = [{"media_fbid": pid} for pid in photo_ids]
        return await self.post_feed(
            page_id,
            access_token,
            message=message,
            published=published,
            scheduled_publish_time=scheduled_publish_time,
            attached_media=attached,
        )

    # ------------ insights / delete ------------
    async def insights(self, object_id: str, access_token: str, metrics: Optional[List[str]] = None):
        url = f"{self.base}/{object_id}/insights"
        params: Dict[str, Any] = {"access_token": access_token}
        if metrics:
            params["metric"] = ",".join(metrics)
        return await self._get(url, params=params)

    async def delete_object(self, object_id: str, access_token: str):
        url = f"{self.base}/{object_id}"
        return await self._delete(url, params={"access_token": access_token})

