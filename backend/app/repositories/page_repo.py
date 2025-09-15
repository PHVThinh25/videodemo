#Kết nối & Quản lý Page theo nền tảng

from sqlalchemy.orm import Session
from app.models.page import FacebookPage

def get_by_id(db: Session, id_: int) -> FacebookPage | None:
    return db.query(FacebookPage).filter(FacebookPage.id == id_).first()

def get_by_page_id(db: Session, page_id: str) -> FacebookPage | None:
    return db.query(FacebookPage).filter(FacebookPage.page_id == page_id).first()

def list(db: Session, platform: str | None, status: str | None):
    q = db.query(FacebookPage)
    if platform: q = q.filter(FacebookPage.platform == platform)
    if status == "active": q = q.filter(FacebookPage.is_active.is_(True))
    if status == "inactive": q = q.filter(FacebookPage.is_active.is_(False))
    return q.order_by(FacebookPage.id.desc()).all()

def create(db: Session, **fields) -> FacebookPage:
    obj = FacebookPage(**fields); db.add(obj); db.commit(); db.refresh(obj); return obj

def update(db: Session, obj: FacebookPage, data: dict) -> FacebookPage:
    for k, v in data.items(): setattr(obj, k, v)
    db.commit(); db.refresh(obj); return obj

def delete(db: Session, obj: FacebookPage) -> None:
    db.delete(obj); db.commit()
