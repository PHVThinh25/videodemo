


from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import Optional

import bcrypt, jwt

from app.core.settings import get_settings
from app.repositories import auth_repo
from app.models.auth_models import User
from app.schemas.auth_schemas import LoginIn, LoginOut, RefreshIn, RefreshOut, MeOut

settings = get_settings()
print("[LOGIN]  JWT:", settings.JWT_SECRET[:6], settings.JWT_ALG)
def _hash_pwd(p: str) -> str:
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()

def _verify_pwd(p: str, hashed: str) -> bool:
    return bcrypt.checkpw(p.encode(), hashed.encode())

def make_token(sub: str, ttl_minutes: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": sub, "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ttl_minutes)).timestamp())}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

class AuthService:
    async def login(self, db: Session, payload: LoginIn) -> LoginOut:
        user = auth_repo.get_by_username(db, payload.username)
        if not user or not _verify_pwd(payload.password, user.hashed_password):
            # Trả 401 đúng chuẩn thay vì cho None đi tiếp
            raise HTTPException(status_code=401, detail="Invalid username or password")

        access  = make_token(sub=str(user.id), ttl_minutes=settings.JWT_EXPIRE_MINUTES)
        refresh = make_token(sub=f"r:{user.id}", ttl_minutes=60*24*14)
        return LoginOut(access_token=access, refresh_token=refresh, expires_in=1800)

    async def refresh(self, db: Session, payload: RefreshIn) -> RefreshOut:
        try:
            data = jwt.decode(payload.refresh_token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
        except Exception:
            raise HTTPException(401, "Invalid refresh token")
        sub: str = data.get("sub", "")
        if not sub.startswith("r:"): raise HTTPException(401, "Invalid refresh token")
        access = make_token(sub=sub[2:], ttl_minutes=30)
        return RefreshOut(access_token=access, expires_in=1800)

    async def me(self, db: Session, user_id: int) -> MeOut:
        user = auth_repo.get_by_id(db, user_id)
        if not user: raise HTTPException(404, "User not found")
        return MeOut.model_validate(user, from_attributes=True)

    async def logout(self, db: Session, token: str):
        # nếu cần "token blacklist", bạn thêm bảng & repo sau
        return {"success": True}
