



from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import Field
from pydantic import BaseModel, ConfigDict

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class MediaAssetOut(ORMModel):
    id: int
    type: str
    path: str
    mime_type: Optional[str] = None
    size: Optional[int] = None
    media_metadata: Optional[Dict[str, Any]] = Field(default=None, alias="metadata")
    uploaded_by_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
