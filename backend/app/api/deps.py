


from fastapi import Depends, HTTPException, status, Request, Header
from app.repositories import auth_repo

import jwt

from app.core.settings import get_settings

# Services (giữ những service bạn đang dùng)
from app.services.analytics_service import AnalyticsService
from app.services.auth_service import AuthService
from app.services.media_service import MediaService
from app.services.post_service import PostService
from app.services.roles_service import RoleService
from app.services.schedule_service import ScheduleService
from app.services.template_service import TemplateService
from app.services.video_service import VideoService
# (tuỳ chọn nếu bạn muốn inject qua deps)
from app.services.facebook_service import FacebookService
from app.services.instagram_service import InstagramService

settings = get_settings()

# ===== Service factories =====
def get_analytics_service() -> AnalyticsService: return AnalyticsService()
def get_auth_service() -> AuthService: return AuthService()
def get_media_service() -> MediaService: return MediaService()
def get_post_service() -> PostService: return PostService()
def get_role_service() -> RoleService: return RoleService()
def get_schedule_service() -> ScheduleService: return ScheduleService()
def get_template_service() -> TemplateService: return TemplateService()
def get_video_service() -> VideoService: return VideoService()
def get_facebook_service() -> FacebookService: return FacebookService()
def get_instagram_service() -> InstagramService: return InstagramService()

# ===== Auth placeholders =====
class _DemoUser:
    role = "admin"

def get_current_user(_: Request) -> _DemoUser:
    # TODO: thay bằng decode JWT + load user thực trong DB
    return _DemoUser()

def require_roles(roles: list[str]):
    def _inner(user = Depends(get_current_user)):
        if getattr(user, "role", None) not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        return user
    return _inner

def get_current_user_id(authorization: str = Header(None)) -> int:
    """
    Trả về user_id (int) từ JWT Bearer token.
    Yêu cầu .env có: JWT_SECRET, JWT_ALG
    """
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing Authorization header")

    token = authorization.split(" ", 1)[1].strip()

    # --- DEBUG: xoá khi production ---
    print("[DECODE] header:", authorization)
    print("[DECODE] token_len:", len(token))
    print("[DECODE] JWT:", settings.JWT_SECRET[:6], settings.JWT_ALG)
    # ----------------------------------

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALG],
            options={"verify_aud": False},
            leeway=30,
        )
        sub = payload.get("sub")
        if not sub:
            raise HTTPException(status_code=401, detail="Invalid token (no sub)")
        if isinstance(sub, str) and sub.startswith("r:"):
            sub = sub[2:]
        return int(sub)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    
def get_bearer_token(req: Request) -> str:
    auth = req.headers.get("Authorization","")
    if not auth.lower().startswith("bearer "):
        raise HTTPException(401, "Missing Bearer token")
    return auth.split(" ",1)[1].strip()
