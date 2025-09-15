


from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from .common import ORMModel

class MediaAssetOut(ORMModel):
    id: int
    type: str
    path: str
    size: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
    uploaded_by_id: Optional[int] = None
    created_at: datetime
    metadata: dict | None = Field(default=None, serialization_alias="media_metadata")
    
    class Config:
        from_attributes = True