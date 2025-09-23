

from typing import Optional
from calendar import monthrange
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories import schedule_repo
from app.schemas.schedule_schemas import ScheduleCreateIn, ScheduleUpdateIn

class ScheduleService:
    async def create(self, db: Session, payload: ScheduleCreateIn):
        return schedule_repo.create(db, **payload.model_dump())

    async def list(self, db: Session, active: Optional[bool]):
        return schedule_repo.list_schedules(db, active)

    async def get(self, db: Session, schedule_id: int):
        s = schedule_repo.get(db, schedule_id)
        if not s: raise HTTPException(404, "Schedule not found")
        return s

    async def update(self, db: Session, schedule_id: int, payload: ScheduleUpdateIn):
        s = schedule_repo.get(db, schedule_id)
        if not s: raise HTTPException(404, "Schedule not found")
        return schedule_repo.update(db, s, payload.model_dump(exclude_unset=True))

    async def pause(self, db: Session, schedule_id: int):
        s = await self.get(db, schedule_id)
        return schedule_repo.update(db, s, {"is_active": False})

    async def resume(self, db: Session, schedule_id: int):
        s = await self.get(db, schedule_id)
        return schedule_repo.update(db, s, {"is_active": True})

    async def delete(self, db: Session, schedule_id: int):
        s = schedule_repo.get(db, schedule_id)
        if not s: raise HTTPException(404, "Schedule not found")
        schedule_repo.delete(db, s)

    async def calendar(self, db: Session, month: int, year: int):
        days = monthrange(year, month)[1]
        return {"month": month, "year": year, "items": [{"day": d, "posts": []} for d in range(1, days+1)]}
