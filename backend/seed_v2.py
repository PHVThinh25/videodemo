
"""
Seed V2: tạo dữ liệu mẫu để test hầu hết các module:
- roles/users
- facebook_pages
- posts (có engagement_data chuẩn)
- templates (caption, hashtag)
- schedules (tham chiếu page + templates)
- media assets (image/video)
- videos
- activity logs

Chạy:
    python seed_v2.py

Yêu cầu: đã alembic upgrade head, đã set DATABASE_URL.
"""
from __future__ import annotations
from typing import Any, Dict
from app.core.database import SessionLocal
from app.models.roles import User, Role, UserRole
from app.models.page import FacebookPage
from app.models.post import Post
from app.models.template import Template
from app.models.schedule import Schedule
from app.models.media import MediaAsset
from app.models.video import Video
from app.models.analytics import ActivityLog

def upsert_role(db, name: str) -> Role:
    r = db.query(Role).filter_by(name=name).first()
    if not r:
        r = Role(name=name, permissions={})
        db.add(r); db.commit(); db.refresh(r)
    return r

def upsert_user(db, username: str, email: str, full_name: str) -> User:
    u = db.query(User).filter_by(username=username).first()
    if not u:
        u = User(username=username, email=email, hashed_password="x", full_name=full_name, is_active=True)
        db.add(u); db.commit(); db.refresh(u)
    return u

def ensure_user_role(db, user: User, role: Role) -> None:
    if not db.query(UserRole).filter_by(user_id=user.id, role_id=role.id).first():
        db.add(UserRole(user_id=user.id, role_id=role.id)); db.commit()

def upsert_page(db, page_id: str, page_name: str, token: str) -> FacebookPage:
    p = db.query(FacebookPage).filter_by(page_id=page_id).first()
    if not p:
        p = FacebookPage(page_id=page_id, page_name=page_name, access_token=token)
        db.add(p); db.commit(); db.refresh(p)
    return p

def upsert_template(db, name: str, type_: str, content: str, created_by_id: int | None) -> Template:
    t = db.query(Template).filter_by(name=name, type=type_).first()
    if not t:
        t = Template(name=name, type=type_, content=content, template_metadata={}, created_by_id=created_by_id, is_active=True)
        db.add(t); db.commit(); db.refresh(t)
    return t

def upsert_schedule(db, name: str, page: FacebookPage, caption_tpl: Template, hashtag_tpl: Template, created_by_id: int | None) -> Schedule:
    s = db.query(Schedule).filter_by(name=name, facebook_page_id=page.id).first()
    if not s:
        # Các cột start_time, end_time, days_of_week phải tồn tại theo model đã fix
        s = Schedule(
            name=name,
            facebook_page_id=page.id,
            interval_hours=2,
            start_time="08:00",
            end_time="20:00",
            days_of_week="1,2,3,4,5,6,7",
            auto_select_videos=True,
            template_caption_id=caption_tpl.id,
            template_hashtag_id=hashtag_tpl.id,
            is_active=True,
            created_by_id=created_by_id,
        )
        db.add(s); db.commit(); db.refresh(s)
    return s

def upsert_post(db, page: FacebookPage, caption: str, status: str, engagement: Dict[str, Any]) -> Post:
    p = db.query(Post).filter_by(facebook_page_id=page.id, caption=caption).first()
    if not p:
        p = Post(facebook_page_id=page.id, caption=caption, status=status, engagement_data=engagement)
        db.add(p); db.commit(); db.refresh(p)
    return p

def upsert_media(db, path: str, type_: str, uploaded_by_id: int | None) -> MediaAsset:
    m = db.query(MediaAsset).filter_by(path=path).first()
    if not m:
        m = MediaAsset(type=type_, path=path, size=None, media_metadata={"source":"seed"}, uploaded_by_id=uploaded_by_id)
        db.add(m); db.commit(); db.refresh(m)
    return m

def upsert_video(db, title: str, uploaded_by_id: int | None, original_url: str | None = None) -> Video:
    v = db.query(Video).filter_by(title=title).first()
    if not v:
        v = Video(
            title=title,
            description=f"{title} description",
            original_url=original_url,
            source_platform="seed",
            duration=60.0,
            resolution="1080p",
            format="mp4",
            thumbnail_path=None,
            video_metadata={"seed": True},
            status="ready",
            uploaded_by_id=uploaded_by_id,
        )
        db.add(v); db.commit(); db.refresh(v)
    return v

def add_activity(db, user_id: int, action: str, meta: Dict[str, Any] | None = None) -> None:
    log = ActivityLog(user_id=user_id, action=action, activity_metadata=meta or {}, ip_address="127.0.0.1", user_agent="seed/1.0")
    db.add(log); db.commit()

def main():
    db = SessionLocal()
    try:
        # Roles & users
        admin_role = upsert_role(db, "admin")
        staff_role = upsert_role(db, "staff")
        admin = upsert_user(db, "admin", "admin@example.com", "Admin")
        ensure_user_role(db, admin, admin_role)

        # Page
        page = upsert_page(db, "123", "Demo Page", "DEMO_TOKEN")

        # Templates
        tpl_caption = upsert_template(db, "Default Caption", "caption", "🔥 {title}\nXem ngay!", admin.id)
        tpl_hashtag = upsert_template(db, "Default Hashtag", "hashtag", "#fun #video #demo", admin.id)

        # Schedule
        upsert_schedule(db, "Daily All Day", page, tpl_caption, tpl_hashtag, admin.id)

        # Posts (analytics demo)
        def J(**kw): return kw
        upsert_post(db, page, "Post A", "posted", J(post_video_views=1200, reactions=80, comments=10, shares=3))
        upsert_post(db, page, "Post B", "posted", J(post_video_views=4500, reactions=210, comments=30, shares=15))
        upsert_post(db, page, "Post C", "failed", J(post_video_views=0, reactions=0, comments=0, shares=0))

        # Media assets
        img = upsert_media(db, "media/demo_image.jpg", "image", admin.id)
        vid_asset = upsert_media(db, "media/demo_video.mp4", "video", admin.id)

        # Videos
        v1 = upsert_video(db, "Seed Video 1", admin.id, original_url="https://example.com/v1.mp4")
        v2 = upsert_video(db, "Seed Video 2", admin.id, original_url=None)

        # Logs
        add_activity(db, admin.id, "seed_init", {"pages": 1, "posts": 3, "media": 2, "videos": 2})

        print("Seed V2 OK")
    finally:
        db.close()

if __name__ == "__main__":
    main()
