


from pydantic import BaseModel, ConfigDict
from enum import Enum
from datetime import datetime
from typing import Literal, Optional

class UserRoleEnum(str, Enum):
    admin = "admin"
    staff = "staff"
    viewer = "viewer"

class VideoStatus(str, Enum):
    processing = "processing"
    ready = "ready"
    error = "error"

class PostStatus(str, Enum):
    ready = "ready"
    scheduled = "scheduled"
    posted = "posted"
    failed = "failed"
    cancelled = "cancelled"

class TemplateType(str, Enum):
    caption = "caption"
    hashtag = "hashtag"
    watermark = "watermark"
    thumbnail = "thumbnail"

# (Khuyên dùng) Enum nền tảng dùng chung
ChannelPlatform = Literal["facebook","instagram","tiktok","youtube","twitter","threads","pinterest"]

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class PostTargetOut(ORMModel):
    id: int
    channel_id: int                       # ← đổi từ page_id -> channel_id để đúng model
    platform: ChannelPlatform             # ← hoặc bỏ, nếu FE nhận platform từ ChannelOut
    status: PostStatus
    scheduled_time: Optional[datetime] = None
    posted_time: Optional[datetime] = None
    platform_post_id: Optional[str] = None
    error_message: Optional[str] = None
