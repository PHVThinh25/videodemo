#Thống kê & Xuất CSV



from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi.responses import StreamingResponse
import csv, io, datetime

from app.core.database import get_db
from app.api.deps import require_roles
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/overview", dependencies=[Depends(require_roles(["admin","staff"]))])
def overview(db: Session = Depends(get_db)):
    return AnalyticsService.overview(db)

@router.get("/platforms", dependencies=[Depends(require_roles(["admin","staff"]))])
def platforms(db: Session = Depends(get_db)):
    return AnalyticsService.platforms(db)

@router.get("/top-posts", dependencies=[Depends(require_roles(["admin","staff"]))])
def top_posts(limit: int = 10, db: Session = Depends(get_db)):
    return AnalyticsService.top_posts(db, limit=limit)

@router.get("/export", dependencies=[Depends(require_roles(["admin","staff"]))])
def export_csv(db: Session = Depends(get_db)):
    """
    Gộp 3 khối dữ liệu vào 1 CSV nhiều section (đơn giản nhất là nhiều bảng nối tiếp).
    """
    buf = io.StringIO()
    writer = csv.writer(buf)

    # Section 1: Overview
    writer.writerow(["# Overview", datetime.datetime.utcnow().isoformat() + "Z"])
    ov = AnalyticsService.overview(db)
    writer.writerow(["posts.total", ov["posts"]["total"]])
    writer.writerow(["posts.posted", ov["posts"]["posted"]])
    writer.writerow(["posts.scheduled", ov["posts"]["scheduled"]])
    writer.writerow(["posts.failed", ov["posts"]["failed"]])
    writer.writerow(["pages", ov["pages"]])
    writer.writerow(["videos", ov["videos"]])
    writer.writerow([])

    # Section 2: Platforms
    writer.writerow(["# Platforms"])
    writer.writerow(["platform_id", "platform_name", "posts", "views", "reactions", "comments", "shares"])
    for r in AnalyticsService.platforms(db):
        writer.writerow([r["platform_id"], r["platform_name"], r["posts"], r["views"], r["reactions"], r["comments"], r["shares"]])
    writer.writerow([])

    # Section 3: Top posts
    writer.writerow(["# Top Posts"])
    writer.writerow(["post_id", "page_name", "caption", "views", "likes", "comments", "shares"])
    for t in AnalyticsService.top_posts(db, limit=50):
        writer.writerow([t["post_id"], t["page_name"], t["caption"], t["views"], t["likes"], t["comments"], t["shares"]])

    buf.seek(0)
    filename = f"analytics_{datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}.csv"
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers=headers)

