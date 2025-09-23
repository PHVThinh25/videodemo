


from typing import List
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
import csv, io
from app.repositories import roles_repo
from app.schemas.roles_schemas import RoleCreateIn, RoleUpdateIn
from app.schemas.roles_schemas import UserCreate, UserUpdate

class RoleService:
    # Roles
    async def create_role(self, db: Session, payload: RoleCreateIn):
        return roles_repo.create_role(db, name=payload.name, permissions=payload.permissions)

    async def list_roles(self, db: Session):
        return roles_repo.list_roles(db)

    async def update_role(self, db: Session, role_id: int, payload: RoleUpdateIn):
        role = roles_repo.get_role(db, role_id)
        if not role: raise HTTPException(404, "Role not found")
        return roles_repo.update_role(db, role, payload.model_dump(exclude_unset=True))

    async def delete_role(self, db: Session, role_id: int):
        role = roles_repo.get_role(db, role_id)
        if not role: raise HTTPException(404, "Role not found")
        roles_repo.delete_role(db, role)

    # Users
    async def create_user(self, db: Session, payload: UserCreate):
        return roles_repo.create_user(db, username=payload.username, email=payload.email,
        hashed_password="!", full_name=payload.full_name, is_active=True)

    async def list_users(self, db: Session):
        return roles_repo.list_users(db)

    async def update_user(self, db: Session, user_id: int, payload: UserUpdate):
        user = roles_repo.get_user(db, user_id)
        if not user: raise HTTPException(404, "User not found")
        return roles_repo.update_user(db, user, payload.model_dump(exclude_unset=True))

    async def delete_user(self, db: Session, user_id: int):
        user = roles_repo.get_user(db, user_id)
        if not user: raise HTTPException(404, "User not found")
        roles_repo.delete_user(db, user)

    async def import_users(self, db: Session, file: UploadFile):
        text = (await file.read()).decode("utf-8", errors="ignore")
        reader = csv.DictReader(io.StringIO(text))
        created = 0
        for row in reader:
            roles_repo.create_user(db, username=row.get("username",""), email=row.get("email",""),
        hashed_password="!", full_name=row.get("full_name"))
            created += 1
        return {"success": True, "created": created}

    async def export_users(self, db: Session):
        rows = roles_repo.list_users(db)
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["id","username","email","full_name","is_active"])
        for u in rows: writer.writerow([u.id, u.username, u.email, u.full_name or "", u.is_active])
        return {"filename": "users.csv", "content": buf.getvalue()}
