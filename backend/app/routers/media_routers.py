# TQuản lý Media (ảnh/video đã up)



from typing import List, Optional
from fastapi import APIRouter, Depends, status, UploadFile, File
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_media_service, require_roles
from app.services.media_service import MediaService
from app.schemas.media_schemas import MediaAssetOut

router = APIRouter(prefix="/media", tags=["media"])

@router.post("/upload", response_model=List[MediaAssetOut], status_code=status.HTTP_201_CREATED)
async def upload_media(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    _ = Depends(require_roles(["admin","staff"])),
    svc: MediaService = Depends(get_media_service),
):
    return await svc.upload(db=db, files=files)

@router.get("/", response_model=List[MediaAssetOut])
async def list_media(
    type_filter: Optional[str] = None,
    time_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    _ = Depends(require_roles(["admin","staff"])),
    svc: MediaService = Depends(get_media_service),
):
    return await svc.list(db=db, type_filter=type_filter, time_filter=time_filter)

@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_media(
    asset_id: int,
    db: Session = Depends(get_db),
    _ = Depends(require_roles(["admin","staff"])),
    svc: MediaService = Depends(get_media_service),
):
    await svc.delete(db=db, asset_id=asset_id)
