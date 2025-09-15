

from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel
from .common import ORMModel, PostStatus

class PostCreateIn(BaseModel):
    video_id: int
    facebook_page_id: int
    caption: Optional[str] = None
    hashtags: Optional[str] = None
    scheduled_time: Optional[datetime] = None

class PostUpdateIn(BaseModel):
    caption: Optional[str] = None
    hashtags: Optional[str] = None
    scheduled_time: Optional[datetime] = None
    status: Optional[PostStatus] = None

class PostOut(ORMModel):
    id: int
    video_id: int | None
    facebook_page_id: int
    caption: Optional[str] = None
    hashtags: Optional[str] = None
    scheduled_time: Optional[datetime] = None
    posted_time: Optional[datetime] = None
    status: PostStatus
    facebook_post_id: Optional[str] = None
    error_message: Optional[str] = None
    engagement_data: Optional[Dict[str, Any]] = None
    created_by_id: int | None = None
    created_at: datetime
    updated_at: Optional[datetime] = None
