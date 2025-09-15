# app/api/deps.py
from fastapi import Depends, HTTPException, status, Request
from app.services.analytics_service import AnalyticsService
from app.services.auth_service import AuthService
from app.services.media_service import MediaService
from app.services.page_service import PageService
from app.services.post_service import PostService
from app.services.roles_service import RoleService
from app.services.schedule_service import ScheduleService
from app.services.template_service import TemplateService
from app.services.video_service import VideoService
from app.services.facebook_client import FacebookGraph
from app.core.settings import get_settings

def get_graph() -> FacebookGraph:
    return FacebookGraph(version=get_settings().FB_GRAPH_VERSION)

def get_analytics_service() -> AnalyticsService: return AnalyticsService()
def get_auth_service() -> AuthService: return AuthService()
def get_media_service() -> MediaService: return MediaService()
def get_page_service(graph: FacebookGraph = Depends(get_graph)) -> PageService: return PageService(graph)
def get_post_service(graph: FacebookGraph = Depends(get_graph)) -> PostService: return PostService(graph)
def get_role_service() -> RoleService: return RoleService()
def get_schedule_service() -> ScheduleService: return ScheduleService()
def get_template_service() -> TemplateService: return TemplateService()
def get_video_service() -> VideoService: return VideoService()

# Simple placeholder until real auth is wired
class _DemoUser:
    role = "admin"

def get_current_user(_: Request) -> _DemoUser:
    # TODO: Replace with real JWT decoding & user lookup
    return _DemoUser()

def require_roles(roles: list[str]):
    def _inner(user = Depends(get_current_user)):
        if getattr(user, "role", None) not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        return user
    return _inner
