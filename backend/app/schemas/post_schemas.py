


# app/schemas/post_schemas.py
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class PostTargetIn(BaseModel):
    channel_id: int
    scheduled_time: Optional[datetime] = None

class PostTargetOut(ORMModel):
    id: int
    post_id: int
    channel_id: int
    platform: str
    status: str
    scheduled_time: Optional[datetime] = None
    posted_time: Optional[datetime] = None
    platform_post_id: Optional[str] = None
    error_message: Optional[str] = None
    engagement_data: Optional[Dict[str, Any]] = None

class PostCreateIn(BaseModel):
    video_id: Optional[int] = None
    caption: Optional[str] = None
    hashtags: Optional[str] = None
    default_scheduled_time: Optional[datetime] = None
    post_metadata: Optional[dict] = Field(default=None, alias="metadata")
    targets: List[PostTargetIn]

    model_config = ConfigDict(populate_by_name=True)

class PostUpdateIn(BaseModel):
    video_id: Optional[int] = None
    caption: Optional[str] = None
    hashtags: Optional[str] = None
    default_scheduled_time: Optional[datetime] = None
    status: Optional[str] = None
    post_metadata: Optional[dict] = Field(default=None, alias="metadata")

    model_config = ConfigDict(populate_by_name=True)

class PostOut(ORMModel):
    id: int
    video_id: Optional[int] = None
    caption: Optional[str] = None
    hashtags: Optional[str] = None
    default_scheduled_time: Optional[datetime] = None
    status: str
    post_metadata: Optional[dict] = Field(default=None, alias="metadata")
    targets: List[PostTargetOut]

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
