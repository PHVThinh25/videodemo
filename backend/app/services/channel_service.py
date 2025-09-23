



from typing import Optional, List
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories import channel_repo
from app.schemas.channel_schemas import ChannelCreateIn, ChannelUpdateIn
from app.models.channel_models import Channel

class ChannelService:
    # Các nền tảng hỗ trợ (có thể mở rộng)
    ALLOWED_PLATFORMS = {
        "facebook", "instagram", "tiktok", "youtube", "twitter", "threads", "pinterest"
    }

    def _validate_platform(self, platform: str):
        if platform not in self.ALLOWED_PLATFORMS:
            raise HTTPException(status_code=422, detail=f"Unsupported platform '{platform}'")

    # ===== CRUD =====
    def list(
        self,
        db: Session,
        platform: Optional[str] = None,
        q: Optional[str] = None,
        only_active: bool = True,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Channel]:
        if platform:
            self._validate_platform(platform)
        return channel_repo.list(
            db, platform=platform, q=q, only_active=only_active, limit=limit, offset=offset
        )

    def get(self, db: Session, channel_id: int) -> Channel:
        ch = channel_repo.get_by_id(db, channel_id)
        if not ch:
            raise HTTPException(status_code=404, detail="Channel not found")
        return ch

    def create(self, db: Session, payload: ChannelCreateIn) -> Channel:
        self._validate_platform(payload.platform)
        exist = channel_repo.get_by_platform_external(db, payload.platform, payload.external_id)
        if exist:
            raise HTTPException(status_code=409, detail="Channel already exists")

        data = payload.model_dump()
        # map input "metadata" -> model field "channel_metadata"
        if "metadata" in data:
            data["channel_metadata"] = data.pop("metadata")
        return channel_repo.create(db, **data)

    def update(self, db: Session, channel_id: int, payload: ChannelUpdateIn) -> Channel:
        ch = self.get(db, channel_id)
        data = payload.model_dump(exclude_unset=True)
        if "metadata" in data:
            data["channel_metadata"] = data.pop("metadata")
        return channel_repo.update(db, ch, data)

    def delete(self, db: Session, channel_id: int) -> None:
        ch = self.get(db, channel_id)
        channel_repo.delete(db, ch)

    def toggle_active(self, db: Session, channel_id: int, active: bool) -> Channel:
        ch = self.get(db, channel_id)
        return channel_repo.update(db, ch, {"is_active": active})

    # ===== Helper: upsert nhanh từ Facebook Page (không gọi Graph) =====
    # Dùng khi bạn đã có sẵn PAGE_ID + PAGE_ACCESS_TOKEN
    def upsert_from_fb(
        self,
        db: Session,
        page_id: str,
        *,
        page_name: Optional[str] = None,
        access_token: Optional[str] = None,
        owner_user_id: Optional[int] = None,
    ) -> Channel:
        defaults = {
            "name": page_name or "Facebook Page",
            "access_token": access_token,
            "is_active": True,
            "owner_user_id": owner_user_id,
        }
        return channel_repo.upsert(db, "facebook", page_id, defaults=defaults)
