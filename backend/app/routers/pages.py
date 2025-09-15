# Kết nối/verify/list Page theo nền tảng

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import require_roles, get_page_service
from app.schemas.pages import PageConnectIn, PageOut, PageVerifyOut
from app.services.page_service import PageService
from typing import List, Optional

router = APIRouter(prefix="/pages", tags=["pages"])

@router.post("/connect", response_model=PageOut, status_code=status.HTTP_201_CREATED)
async def connect_page(
    body: PageConnectIn,
    db: Session = Depends(get_db),
    _=Depends(require_roles(["admin","staff"])),
    svc: PageService = Depends(get_page_service),
):
    return await svc.connect(db=db, payload=body)

@router.get("/", response_model=List[PageOut])
async def list_pages(
    platform: Optional[str] = None,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    svc: PageService = Depends(get_page_service),
):
    return await svc.list(db=db, platform=platform, status_filter=status_filter)

@router.get("/{page_id}", response_model=PageOut)
async def get_page(page_id: int, db: Session = Depends(get_db), svc: PageService = Depends(get_page_service)):
    return await svc.get(db=db, page_id=page_id)

@router.get("/{page_id}/verify", response_model=PageVerifyOut)
async def verify_page(page_id: int, db: Session = Depends(get_db), svc: PageService = Depends(get_page_service)):
    return await svc.verify(db=db, page_id=page_id)

@router.delete("/{page_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_page(
    page_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles(["admin"])),
    svc: PageService = Depends(get_page_service),
):
    await svc.delete(db=db, page_id=page_id)
