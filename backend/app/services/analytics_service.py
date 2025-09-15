from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.repositories.analytics_repo import AnalyticsRepo
from app.models.analytics import ActivityLog

class AnalyticsService:
    @staticmethod
    def overview(db: Session) -> Dict[str, Any]:
        return AnalyticsRepo.counts(db)

    @staticmethod
    def platforms(db: Session) -> List[Dict[str, Any]]:
        return AnalyticsRepo.platforms(db)

    @staticmethod
    def top_posts(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        posts = AnalyticsRepo.top_posts(db, limit=limit)
        items: List[Dict[str, Any]] = []
        for p in posts:
            ed = p.engagement_data or {}
            items.append({
                "post_id": p.id,
                "page_name": getattr(p.facebook_page, "page_name", "") or "",
                "caption": p.caption or "",
                "views": int(ed.get("post_video_views") or 0),
                "likes": int(ed.get("reactions") or 0),
                "comments": int(ed.get("comments") or 0),
                "shares": int(ed.get("shares") or 0),
            })
        return items

    @staticmethod
    def _log_activity(db: Session, user_id: int, action: str, metadata: Optional[dict] = None) -> None:
        log = ActivityLog(
            user_id=user_id,
            action=action,
            activity_metadata=metadata or {}
        )
        db.add(log)
        db.commit()
