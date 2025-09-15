


from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timezone

from app.repositories import post_repo, page_repo, video_repo
from app.schemas.posts import PostCreateIn, PostUpdateIn
from app.models.post import Post
from app.services.facebook_client import FacebookGraph

class PostService:
    def __init__(self, graph: FacebookGraph):
        self.graph = graph

    async def create(self, db: Session, payload: PostCreateIn) -> Post:
        page = page_repo.get_by_id(db, payload.facebook_page_id)
        if not page:
            raise HTTPException(404, "Facebook page not found")

        video = None
        if payload.video_id:
            video = video_repo.get_by_id(db, payload.video_id)
            if not video:
                raise HTTPException(404, "Video not found")

        status = "scheduled" if payload.scheduled_time else "ready"
        post = post_repo.create(db, **payload.model_dump(), status=status)

        if not payload.scheduled_time:
            # đăng ngay
            message = (payload.caption or "") + ("\n\n" + payload.hashtags if payload.hashtags else "")
            if video:
                result = await self.graph.upload_video(
                    page_id=page.page_id,
                    access_token=page.access_token,
                    video_path=video.file_path if video.file_path else None,
                    description=message or None,
                )
            else:
                result = await self.graph.post_feed(
                    page_id=page.page_id,
                    access_token=page.access_token,
                    message=message or None,
                )

            if result.get("success"):
                post = post_repo.update(
                    db, post,
                    {"status": "posted", "facebook_post_id": result.get("id"), "posted_time": datetime.now(timezone.utc)}
                )
            else:
                post = post_repo.update(db, post, {"status": "failed", "error_message": result.get("error")})
        return post

    async def list(self, db: Session, status_filter: Optional[str], platform: Optional[str], page_id: Optional[int], author_id: Optional[int]):
        return post_repo.list_posts(db, status_filter, platform, page_id, author_id)

    async def get(self, db: Session, post_id: int) -> Post:
        post = post_repo.get_by_id(db, post_id)
        if not post:
            raise HTTPException(404, "Post not found")
        return post

    async def update(self, db: Session, post_id: int, payload: PostUpdateIn) -> Post:
        post = await self.get(db, post_id)
        return post_repo.update(db, post, payload.model_dump(exclude_unset=True))

    async def delete(self, db: Session, post_id: int) -> None:
        post = post_repo.get_by_id(db, post_id)
        if not post:
            raise HTTPException(404, "Post not found")
        # TODO: nếu muốn, gọi self.graph.delete_object(post.facebook_post_id, page.access_token)
        post_repo.delete(db, post)

    async def publish_now(self, db: Session, post_id: int) -> dict:
        post = await self.get(db, post_id)
        if post.status != "scheduled":
            raise HTTPException(400, "Post is not scheduled")

        page = page_repo.get_by_id(db, post.facebook_page_id)
        if not page:
            raise HTTPException(404, "Facebook page not found")

        video = video_repo.get_by_id(db, post.video_id) if post.video_id else None
        message = (post.caption or "") + ("\n\n" + post.hashtags if post.hashtags else "")

        if video:
            result = await self.graph.upload_video(
                page_id=page.page_id, access_token=page.access_token,
                video_path=video.file_path if video.file_path else None,
                description=message or None,
            )
        else:
            result = await self.graph.post_feed(
                page_id=page.page_id, access_token=page.access_token, message=message or None
            )

        if result.get("success"):
            post_repo.update(
                db, post,
                {"status": "posted", "facebook_post_id": result.get("id"), "posted_time": datetime.now(timezone.utc)}
            )
            return {"success": True, "message": "Post published successfully", "id": result.get("id")}
        else:
            post_repo.update(db, post, {"status": "failed", "error_message": result.get("error")})
            return {"success": False, "message": f"Failed to publish: {result.get('error')}"}

    async def get_insights(self, db: Session, post_id: int):
        post = await self.get(db, post_id)
        if not post.facebook_post_id:
            raise HTTPException(400, "Post has not been published to Facebook")

        page = page_repo.get_by_id(db, post.facebook_page_id)
        if not page:
            raise HTTPException(404, "Facebook page not found")

        return await self.graph.insights(post.facebook_post_id, page.access_token)
