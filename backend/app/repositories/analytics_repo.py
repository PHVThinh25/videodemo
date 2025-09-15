# app/repositories/analytics_repo.py
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, cast, Integer
from sqlalchemy.dialects.postgresql import JSONB
from app.models.post import Post
from app.models.page import FacebookPage
from app.models.video import Video

class AnalyticsRepo:
    @staticmethod
    def counts(db: Session):
        # Ví dụ: tổng quan cơ bản
        post_total = db.query(func.count(Post.id)).scalar() or 0
        post_posted = db.query(func.count(Post.id)).filter(Post.status == "posted").scalar() or 0
        post_scheduled = db.query(func.count(Post.id)).filter(Post.status == "scheduled").scalar() or 0
        post_failed = db.query(func.count(Post.id)).filter(Post.status == "failed").scalar() or 0
        pages = db.query(func.count(FacebookPage.id)).scalar() or 0
        videos = db.query(func.count(Video.id)).scalar() or 0
        return {
            "posts": {"total": post_total, "posted": post_posted, "scheduled": post_scheduled, "failed": post_failed},
            "pages": pages,
            "videos": videos,
        }

    @staticmethod
    def top_posts(db: Session, limit: int = 10):
        """
        Order ngay trên DB theo engagement_data->>'post_video_views' (int)
        """
        views_expr = cast(Post.engagement_data["post_video_views"].astext, Integer)
        q = (
            db.query(Post)
            .options(joinedload(Post.facebook_page))
            .order_by(views_expr.desc(), Post.id.desc())
            .limit(limit)
        )
        return q.all()

    @staticmethod
    def platforms(db: Session):
        """
        Tổng hợp theo Page (mỗi Page coi là 1 'platform' trong giai đoạn MVP).
        Nếu bạn có cột 'platform' riêng trên Post/Video thì GROUP BY cột đó.
        """
        views_sum = func.sum(cast(Post.engagement_data["post_video_views"].astext, Integer))
        reacts_sum = func.sum(cast(Post.engagement_data["reactions"].astext, Integer))
        comments_sum = func.sum(cast(Post.engagement_data["comments"].astext, Integer))
        shares_sum = func.sum(cast(Post.engagement_data["shares"].astext, Integer))

        q = (
            db.query(
                FacebookPage.page_id.label("platform_id"),
                FacebookPage.page_name.label("platform_name"),
                func.count(Post.id).label("posts"),
                func.coalesce(views_sum, 0).label("views"),
                func.coalesce(reacts_sum, 0).label("reactions"),
                func.coalesce(comments_sum, 0).label("comments"),
                func.coalesce(shares_sum, 0).label("shares"),
            )
            .outerjoin(Post, Post.facebook_page_id == FacebookPage.id)
            .group_by(FacebookPage.page_id, FacebookPage.page_name)
            .order_by(func.count(Post.id).desc())
        )
        return q.all()
