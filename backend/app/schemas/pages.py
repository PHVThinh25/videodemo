


from typing import Optional
from datetime import datetime
from pydantic import BaseModel
from .common import ORMModel

class PageConnectIn(BaseModel):
    platform: str = "facebook"
    page_id: str
    access_token: str
    page_name: Optional[str] = None
    page_type: Optional[str] = "page"

class PageOut(ORMModel):
    id: int
    platform: str
    page_id: str
    page_name: str
    page_type: str
    is_active: bool
    owner_id: int | None = None
    created_at: datetime
    updated_at: datetime | None = None

class PageVerifyOut(BaseModel):
    success: bool
    page_info: dict | None = None
    error: str | None = None
