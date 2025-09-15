


# app/services/video_service.py
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional
from app.repositories import video_repo
from app.schemas.video import VideoImportIn, VideoProcessIn
from app.models.video import Video

class VideoService:
    async def import_urls(self, db: Session, payload: VideoImportIn) -> List[Video]:
        videos: List[Video] = []
        for url in payload.urls:
            v = video_repo.create(
                db,
                title=url.split("/")[-1] or "video",
                description=None,
                original_url=url,
                source_platform=payload.source_platform,
                file_path="",
                status="processing",
                video_metadata={"remove_watermark": payload.remove_watermark, "use_proxy": payload.use_proxy},
            )
            videos.append(v)
        return videos

    async def upload(self, db: Session, files: List[UploadFile], remove_watermark: bool = False) -> List[Video]:
        out: List[Video] = []
        for f in files:
            saved_path = f"/uploads/{f.filename}"  # TODO: lưu file thật sự vào storage
            v = video_repo.create(
                db,
                title=f.filename,
                description=None,
                original_url=None,
                source_platform=None,
                file_path=saved_path,
                status="ready" if not remove_watermark else "processing",
                video_metadata={"original_filename": f.filename, "remove_watermark": remove_watermark},
            )
            out.append(v)
        return out

    async def queue(self, db: Session) -> List[Video]:
        return video_repo.list_queue(db)

    async def get(self, db: Session, video_id: int) -> Video:
        v = video_repo.get_by_id(db, video_id)
        if not v:
            raise HTTPException(404, "Video not found")
        return v

    async def process(self, db: Session, video_id: int, payload: VideoProcessIn) -> Video:
        v = await self.get(db, video_id)
        meta = dict(v.video_metadata or {})
        if payload.add_watermark_template_id:
            meta["watermark_template_id"] = payload.add_watermark_template_id
        if payload.add_frame_template_id:
            meta["frame_template_id"] = payload.add_frame_template_id
        return video_repo.update(db, v, {"video_metadata": meta, "status": "ready"})

    async def delete(self, db: Session, video_id: int) -> None:
        v = video_repo.get_by_id(db, video_id)
        if not v:
            raise HTTPException(404, "Video not found")
        # TODO: xóa file storage nếu có
        video_repo.delete(db, v)
