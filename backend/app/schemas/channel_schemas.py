



from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class ChannelCreateIn(BaseModel):
    platform: Literal["facebook","instagram","tiktok","youtube","twitter","threads","pinterest"]
    external_id: str
    name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    access_token: Optional[str] = None
    is_active: bool = True
    channel_metadata: Optional[dict] = Field(default=None, alias="metadata")
    model_config = ConfigDict(populate_by_name=True)

class ChannelUpdateIn(BaseModel):
    name: Optional[str] = None
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    access_token: Optional[str] = None
    is_active: Optional[bool] = None
    channel_metadata: Optional[dict] = Field(default=None, alias="metadata")
    model_config = ConfigDict(populate_by_name=True)

class ChannelOut(ORMModel):
    id: int
    platform: str
    external_id: str
    name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool
    token_expires_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)
