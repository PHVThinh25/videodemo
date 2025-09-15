# Import/Upload/Process Video



from typing import List
from fastapi import APIRouter, Depends, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_video_service, require_roles
from app.services.video_service import VideoService
from app.schemas.video import VideoImportIn, VideoOut, VideoProcessIn

router = APIRouter(prefix="/videos", tags=["videos"])

@router.post("/import", response_model=List[VideoOut], status_code=status.HTTP_202_ACCEPTED)
async def import_videos(
    body: VideoImportIn,
    db: Session = Depends(get_db),
    _ = Depends(require_roles(["admin","staff"])),
    svc: VideoService = Depends(get_video_service),
):
    return await svc.import_urls(db=db, payload=body)

@router.post("/upload", response_model=List[VideoOut], status_code=status.HTTP_201_CREATED)
async def upload_videos(
    files: List[UploadFile] = File(...),
    remove_watermark: bool = Form(False),
    db: Session = Depends(get_db),
    _ = Depends(require_roles(["admin","staff"])),
    svc: VideoService = Depends(get_video_service),
):
    return await svc.upload(db=db, files=files, remove_watermark=remove_watermark)

@router.post("/process", response_model=List[VideoOut])
async def process_videos(
    body: VideoProcessIn,
    db: Session = Depends(get_db),
    _ = Depends(require_roles(["admin","staff"])),
    svc: VideoService = Depends(get_video_service),
):
    return await svc.process(db=db, payload=body)
