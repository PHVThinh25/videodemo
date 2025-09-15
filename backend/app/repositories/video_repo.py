

from sqlalchemy.orm import Session
from app.models.video import Video
from typing import Optional, List

def get_by_id(db: Session, id_: int) -> Optional[Video]:
    return db.query(Video).filter(Video.id == id_).first()

def list_queue(db: Session) -> List[Video]:
    return db.query(Video).filter(Video.status.in_(["processing", "error"])).order_by(Video.id.desc()).all()

def create(db: Session, **fields) -> Video:
    obj = Video(**fields)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def update(db: Session, obj: Video, data: dict) -> Video:
    for k, v in data.items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj

def delete(db: Session, obj: Video) -> None:
    db.delete(obj)
    db.commit()
