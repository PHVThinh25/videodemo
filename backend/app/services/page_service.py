


from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories import page_repo
from app.schemas.pages import PageConnectIn
from app.services.facebook_client import FacebookGraph

class PageService:
    def __init__(self, graph: FacebookGraph): self.graph = graph

    async def connect(self, db: Session, payload: PageConnectIn):
        # verify token + get page info
        ok, info, err = await self.graph.verify_page(payload.page_id, payload.access_token)
        if not ok: raise HTTPException(400, f"Invalid page token: {err}")
        if page_repo.get_by_page_id(db, payload.page_id):
            raise HTTPException(400, "Page already exists")
        return page_repo.create(db,
            platform=payload.platform, page_id=payload.page_id,
            page_name=payload.page_name or info.get("name", ""),
            page_type=payload.page_type or "page", access_token=payload.access_token
        )

    async def list(self, db: Session, platform: str | None, status_filter: str | None):
        return page_repo.list(db, platform, status_filter)

    async def get(self, db: Session, page_id: int):
        page = page_repo.get_by_id(db, page_id)
        if not page: raise HTTPException(404, "Facebook page not found")
        return page

    async def verify(self, db: Session, page_id: int):
        page = self.get(db, page_id)
        ok, info, err = await self.graph.verify_page(page.page_id, page.access_token)
        if ok and info.get("name"):
            page_repo.update(db, page, {"page_name": info["name"]})
        return {"success": ok, "page_info": info if ok else None, "error": err}

    async def delete(self, db: Session, page_id: int):
        page = page_repo.get_by_id(db, page_id)
        if not page: raise HTTPException(404, "Facebook page not found")
        page_repo.delete(db, page)
