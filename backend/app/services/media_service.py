


from typing import List, Optional
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session


from app.repositories import media_repo
from app.schemas.media_schemas import MediaAssetOut

class MediaService:
    async def upload(self, db: Session, files: List[UploadFile]):
        out = []
        for f in files:
            # TODO: lưu file thật vào storage; trả về path
            saved = f"/uploads/{f.filename}"
            m = media_repo.create(db, type="image" if f.content_type.startswith("image/") else "video",
                path=saved, size=None, media_metadata={"content_type": f.content_type})
            out.append(m)
        return out

    async def list(self, db: Session, type_filter: Optional[str], time_filter: Optional[str]):
        return media_repo.list_assets(db, type_filter, time_filter)

    async def delete(self, db: Session, asset_id: int):
        obj = media_repo.get(db, asset_id)
        if not obj: raise HTTPException(404, "Asset not found")
        # TODO: xóa file vật lý nếu cần
        media_repo.delete(db, obj)
        
