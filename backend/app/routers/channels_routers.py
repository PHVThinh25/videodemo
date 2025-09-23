


from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.channel_schemas import ChannelCreateIn, ChannelUpdateIn, ChannelOut
from app.repositories import channel_repo
try:
    from app.api.deps import require_roles
    role_dep = lambda: Depends(require_roles(["admin","staff"]))
except Exception:
    def role_dep():
        return None

router = APIRouter(prefix="/channels", tags=["channels"])

@router.get("/", response_model=List[ChannelOut])
def list_channels(platform: Optional[str] = None, q: Optional[str] = None, db: Session = Depends(get_db), _=role_dep()):
    return channel_repo.list(db, platform=platform, q=q)

@router.post("/", response_model=ChannelOut)
def create_channel(body: ChannelCreateIn, db: Session = Depends(get_db), _=role_dep()):
    exist = channel_repo.get_by_platform_external(db, body.platform, body.external_id)
    if exist:
        raise HTTPException(409, "Channel already exists")
    return channel_repo.create(db, **body.model_dump())

@router.get("/{channel_id}", response_model=ChannelOut)
def get_channel(channel_id: int, db: Session = Depends(get_db), _=role_dep()):
    obj = channel_repo.get_by_id(db, channel_id)
    if not obj:
        raise HTTPException(404, "Channel not found")
    return obj

@router.patch("/{channel_id}", response_model=ChannelOut)
def update_channel(channel_id: int, body: ChannelUpdateIn, db: Session = Depends(get_db), _=role_dep()):
    obj = channel_repo.get_by_id(db, channel_id)
    if not obj:
        raise HTTPException(404, "Channel not found")
    return channel_repo.update(db, obj, body.model_dump(exclude_unset=True))

@router.delete("/{channel_id}", status_code=204)
def delete_channel(channel_id: int, db: Session = Depends(get_db), _=role_dep()):
    obj = channel_repo.get_by_id(db, channel_id)
    if not obj:
        raise HTTPException(404, "Channel not found")
    channel_repo.delete(db, obj)
