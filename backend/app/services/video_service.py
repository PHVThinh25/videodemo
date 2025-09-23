


# app/services/video_service.py
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import func, or_


from app.repositories import video_repo
from app.schemas.video_schemas import VideoImportIn, VideoProcessIn
from app.models.video_models import Video
from app.repositories import media_repo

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
            
            # 2) tạo MediaAsset tương ứng
            media_repo.create(
                db,
                type="video",
                path=url,                        # hoặc path thực nếu đã tải
                mime_type="video/mp4",           # đoán; nếu biết chính xác thì set đúng
                size=None,
                metadata={"source": "import", "video_id": v.id, "original_url": url},
                uploaded_by_id=None,
            )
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
            
            # Tạo MediaAsset tương ứng
            media_repo.create(
                db,
                type="video",
                path=saved_path,
                mime_type=f.content_type or None,
                size=None,
                metadata={"source": "upload", "video_id": v.id, "filename": f.filename},
                uploaded_by_id=None,
            )
        return out

    async def list(
                self,
                db: Session,
                status: Optional[str] = None,
                source: Optional[str] = None,  
                q: Optional[str] = None,
                limit: int = 100,
                offset: int = 0
                ) -> List[Video]:
        query = db.query(Video)
        if status:
            query = query.filter(Video.status == status)
        if source:  # tiktok/youtube/douyin/upload
            if source.lower() == "upload":
                query = query.filter(Video.source_platform.is_(None))
            else:
                query = query.filter(Video.source_platform.ilike(source))
        if q:
            like = f"%{q.strip()}%"
            query = query.filter(or_(Video.title.ilike(like), Video.description.ilike(like)))
        return (
            query.order_by(Video.created_at.desc(), Video.id.desc())
                .offset(offset).limit(limit)
                .all()
        )
    
    async def queue(self, db: Session) -> List[Video]:
        return video_repo.list_queue(db)

    async def get(self, db: Session, video_id: int) -> Video:
        v = video_repo.get_by_id(db, video_id)
        if not v:
            raise HTTPException(404, "Video not found")
        return v

    async def process(self, db: Session, payload: VideoProcessIn) -> List[Video]:
        out: List[Video] = []
        for vid in payload.ids:
            v = video_repo.get_by_id(db, vid)
            if not v:
                continue
            meta = dict(v.video_metadata or {})
            if payload.add_watermark_template_id:
                meta["watermark_template_id"] = payload.add_watermark_template_id
            if payload.add_frame_template_id:
                meta["frame_template_id"] = payload.add_frame_template_id
            v = video_repo.update(db, v, {"video_metadata": meta, "status": "ready"})
            out.append(v)
        return out

    async def delete(self, db: Session, video_id: int) -> None:
        v = video_repo.get_by_id(db, video_id)
        if not v:
            raise HTTPException(404, "Video not found")
        # TODO: xóa file storage nếu có
        video_repo.delete(db, v)
    
    async def stats(self, db: Session) -> dict:
        total = db.query(func.count(Video.id)).scalar() or 0
        ready = db.query(func.count(Video.id)).filter(Video.status == "ready").scalar() or 0
        processing = db.query(func.count(Video.id)).filter(Video.status == "processing").scalar() or 0
        error = db.query(func.count(Video.id)).filter(Video.status == "error").scalar() or 0
    # nếu có file_size: tính GB storage
        size_bytes = db.query(func.coalesce(func.sum(Video.file_size), 0)).scalar() or 0
        storage_gb = round(size_bytes / (1024**3), 2)
        return {"total": total, "ready": ready, "processing": processing, "error": error, "storage_gb": storage_gb}    
