#Bài đăng: CRUD, Publish ngay, Insights


from sqlalchemy.orm import Session
from app.models.post import Post

def get_by_id(db: Session, id_: int) -> Post | None:
    return db.query(Post).filter(Post.id == id_).first()

def list(db: Session, status: str | None, platform: str | None, page_id: int | None, author_id: int | None):
    q = db.query(Post)
    if status: q = q.filter(Post.status == status)
    if page_id: q = q.filter(Post.facebook_page_id == page_id)
    if author_id: q = q.filter(Post.created_by_id == author_id)
    return q.order_by(Post.id.desc()).all()

def create(db: Session, **fields) -> Post:
    obj = Post(**fields); db.add(obj); db.commit(); db.refresh(obj); return obj

def update(db: Session, obj: Post, data: dict) -> Post:
    for k, v in data.items(): setattr(obj, k, v)
    db.commit(); db.refresh(obj); return obj

def delete(db: Session, obj: Post) -> None:
    db.delete(obj); db.commit()
