#Quản lý Media (ảnh/video đã up)

from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.media import MediaAsset

def create(db: Session, **fields) -> MediaAsset:
    obj = MediaAsset(**fields); db.add(obj); db.commit(); db.refresh(obj); return obj

def list_assets(db: Session, type_filter: Optional[str] = None, time_filter: Optional[str] = None) -> List[MediaAsset]:
    q = db.query(MediaAsset)
    if type_filter: q = q.filter(MediaAsset.type == type_filter)
    # time_filter có thể là "7d","30d" → bạn xử lý tại service nếu cần
    return q.order_by(MediaAsset.id.desc()).all()

def get(db: Session, asset_id: int) -> MediaAsset | None:
    return db.query(MediaAsset).filter(MediaAsset.id == asset_id).first()

def delete(db: Session, obj: MediaAsset) -> None:
    db.delete(obj); db.commit()
