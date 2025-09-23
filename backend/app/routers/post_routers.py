

from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import require_roles
from app.schemas.post_schemas import PostCreateIn, PostUpdateIn, PostOut
from app.services.post_service import PostService

router = APIRouter(prefix="/posts", tags=["posts"])

# Dùng một dependency thống nhất cho role
role_dep = lambda: Depends(require_roles(["admin","staff"]))

def get_post_service() -> PostService:
    return PostService()

@router.post("/", response_model=PostOut)
def create_post(
    body: PostCreateIn,
    db: Session = Depends(get_db),
    svc: PostService = Depends(get_post_service),
    _ = role_dep(),
):
    return svc.create(db, body)

@router.get("/", response_model=List[PostOut])
def list_posts(
    status: Optional[str] = None,
    q: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
    svc: PostService = Depends(get_post_service),
    _ = role_dep(),
):
    return svc.list(db, status=status, q=q, limit=limit, offset=offset)

@router.get("/{post_id}", response_model=PostOut)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    svc: PostService = Depends(get_post_service),
    _ = role_dep(),
):
    return svc.get(db, post_id)

@router.patch("/{post_id}", response_model=PostOut)
def update_post(
    post_id: int,
    body: PostUpdateIn,
    db: Session = Depends(get_db),
    svc: PostService = Depends(get_post_service),
    _ = role_dep(),
):
    return svc.update(db, post_id, body)

@router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    svc: PostService = Depends(get_post_service),
    _ = role_dep(),
):
    svc.delete(db, post_id)
    return None

@router.post("/{post_id}/publish", response_model=PostOut)
async def publish_now(
    post_id: int,
    db: Session = Depends(get_db),
    svc: PostService = Depends(get_post_service),
    _ = role_dep(),
):
    return await svc.publish_now(db, post_id)
