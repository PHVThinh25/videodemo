


from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import bcrypt, jwt
from app.core.settings import get_settings
from app.repositories import auth_repo
from app.schemas.auth import LoginIn, LoginOut, RefreshIn, RefreshOut, MeOut

settings = get_settings()

def _hash_pwd(p: str) -> str:
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()

def _verify_pwd(p: str, hashed: str) -> bool:
    return bcrypt.checkpw(p.encode(), hashed.encode())

def _make_token(sub: str, ttl_minutes: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": sub, "iat": int(now.timestamp()), "exp": int((now + timedelta(minutes=ttl_minutes)).timestamp())}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

class AuthService:
    async def login(self, db: Session, payload: LoginIn) -> LoginOut:
        user = auth_repo.get_by_username(db, payload.username)
        # if not user or not _verify_pwd(payload.password, user.hashed_password):
        #     raise HTTPException(401, "Invalid credentials")
        access = _make_token(sub=str(user.id), ttl_minutes=30)
        refresh = _make_token(sub=f"r:{user.id}", ttl_minutes=60*24*14)  # 14 days
        return LoginOut(access_token=access, refresh_token=refresh, expires_in=1800)

    async def refresh(self, db: Session, payload: RefreshIn) -> RefreshOut:
        try:
            data = jwt.decode(payload.refresh_token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
        except Exception:
            raise HTTPException(401, "Invalid refresh token")
        sub: str = data.get("sub", "")
        if not sub.startswith("r:"): raise HTTPException(401, "Invalid refresh token")
        access = _make_token(sub=sub[2:], ttl_minutes=30)
        return RefreshOut(access_token=access, expires_in=1800)

    async def me(self, db: Session, user_id: int) -> MeOut:
        user = auth_repo.get_by_id(db, user_id)
        if not user: raise HTTPException(404, "User not found")
        return MeOut(
            id=user.id, username=user.username, email=user.email,
            full_name=user.full_name, role=",".join([r.name for r in user.roles]) if user.roles else None,
            is_active=user.is_active, created_at=user.created_at
        )

    async def logout(self, db: Session, token: str):
        # nếu cần "token blacklist", bạn thêm bảng & repo sau
        return {"success": True}
