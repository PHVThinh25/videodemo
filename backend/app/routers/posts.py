# Thêm/sửa/xóa, publish ngay/insights, lọc & list


from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import require_roles,get_post_service
from app.services.post_service import PostService
from app.schemas.posts import PostCreateIn, PostUpdateIn, PostOut
from typing import List, Optional

router = APIRouter(prefix="/posts", tags=["posts"])

@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED)
async def create_post(
    body: PostCreateIn,
    db: Session = Depends(get_db),
    _=Depends(require_roles(["admin","staff"])),
    svc: PostService = Depends(get_post_service),
):
    return await svc.create(db=db, payload=body)

@router.get("/", response_model=List[PostOut])
async def list_posts(
    status_filter: Optional[str] = None,
    platform: Optional[str] = None,
    page_id: Optional[int] = None,
    author_id: Optional[int] = None,
    db: Session = Depends(get_db),
    svc: PostService = Depends(get_post_service),
):
    return await svc.list(db=db, status_filter=status_filter, platform=platform, page_id=page_id, author_id=author_id)

@router.get("/{post_id}", response_model=PostOut)
async def get_post(post_id: int, db: Session = Depends(get_db), svc: PostService = Depends(get_post_service)):
    return await svc.get(db=db, post_id=post_id)

@router.put("/{post_id}", response_model=PostOut)
async def update_post(
    post_id: int,
    body: PostUpdateIn,
    db: Session = Depends(get_db),
    _=Depends(require_roles(["admin","staff"])),
    svc: PostService = Depends(get_post_service),
):
    return await svc.update(db=db, post_id=post_id, payload=body)

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles(["admin","staff"])),
    svc: PostService = Depends(get_post_service),
):
    await svc.delete(db=db, post_id=post_id)

@router.post("/{post_id}/publish")
async def publish_now(
    post_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles(["admin","staff"])),
    svc: PostService = Depends(get_post_service),
):
    return await svc.publish_now(db=db, post_id=post_id)

@router.get("/{post_id}/insights")
async def insights(post_id: int, db: Session = Depends(get_db), svc: PostService = Depends(get_post_service)):
    return await svc.get_insights(db=db, post_id=post_id)
