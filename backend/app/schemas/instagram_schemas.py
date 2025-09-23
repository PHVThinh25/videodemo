


from pydantic import BaseModel, HttpUrl
from typing import Optional

class IGPostPhotoIn(BaseModel):
    image_url: HttpUrl
    caption: Optional[str] = None

class IGPostVideoIn(BaseModel):
    video_url: HttpUrl
    caption: Optional[str] = None
    is_reel: bool = True
