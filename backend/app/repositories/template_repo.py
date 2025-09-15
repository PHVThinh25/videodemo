#Quản lý Template (caption/hashtag/watermark/frame) + Preview


from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.template import Template

def create(db: Session, **fields) -> Template:
    obj = Template(**fields); db.add(obj); db.commit(); db.refresh(obj); return obj

def list_templates(db: Session, type_filter: Optional[str] = None) -> List[Template]:
    q = db.query(Template)
    if type_filter: q = q.filter(Template.type == type_filter)
    return q.order_by(Template.id.desc()).all()

def get(db: Session, template_id: int) -> Template | None:
    return db.query(Template).filter(Template.id == template_id).first()

def update(db: Session, obj: Template, data: dict) -> Template:
    for k, v in data.items(): setattr(obj, k, v)
    db.commit(); db.refresh(obj); return obj

def delete(db: Session, obj: Template):
    db.delete(obj); db.commit()
