


from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime

from app.schemas.post_schemas import PostCreateIn, PostUpdateIn
from app.repositories import post_repo, channel_repo
from app.models.post_models import Post
from app.services.facebook_service import FacebookService
from app.services.instagram_service import InstagramService
from app.services.tiktok_service import TikTokService
from app.services.youtube_service import YouTubeService

class PostService:
    def create(self, db: Session, payload: PostCreateIn) -> Post:
        if not payload.targets or len(payload.targets) == 0:
            raise HTTPException(422, "At least one target is required")

        # Lưu Post (không kèm targets)
        post = post_repo.post_create(db, **payload.model_dump(exclude={"targets"}))

        # Chuẩn bị targets theo Channel
        batch = []
        for t in payload.targets:
            ch = channel_repo.get_by_id(db, t.channel_id)
            if not ch or not ch.is_active:
                raise HTTPException(404, f"Channel {t.channel_id} not found or inactive")
            batch.append({
                "post_id": post.id,
                "channel_id": ch.id,
                "platform": ch.platform,  # lưu sẵn để lọc nhanh
                "scheduled_time": t.scheduled_time or payload.default_scheduled_time,
                "status": "scheduled",
            })

        post.targets = post_repo.target_bulk_create(db, batch)
        return post

    def list(self, db: Session, status: Optional[str] = None, q: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Post]:
        return post_repo.post_list(db, status=status, q=q, limit=limit, offset=offset)

    def get(self, db: Session, post_id: int) -> Post:
        post = post_repo.post_get_by_id(db, post_id)
        if not post:
            raise HTTPException(404, "Post not found")
        return post

    def update(self, db: Session, post_id: int, payload: PostUpdateIn) -> Post:
        post = self.get(db, post_id)
        return post_repo.post_update(db, post, payload.model_dump(exclude_unset=True))

    def delete(self, db: Session, post_id: int) -> None:
        post = self.get(db, post_id)
        post_repo.post_delete(db, post)

    async def publish_now(self, db: Session, post_id: int) -> Post:
        post = self.get(db, post_id)
        fb = FacebookService()
        ig = InstagramService()
        tk = TikTokService()
        yt = YouTubeService()

        for tgt in post.targets:
            if tgt.status not in ("ready","scheduled", "failed"):
                continue

            ch = channel_repo.get_by_id(db, tgt.channel_id)
            if not ch or not ch.is_active:
                tgt.status = "failed"
                tgt.error_message = "Channel not found/inactive"
                db.add(tgt)
                continue

            try:
                # FACEBOOK
                if ch.platform == "facebook":
                    token, page_id = fb.get_channel_token_and_page(db, ch.id)
                    if not token or not page_id:
                        raise HTTPException(400, "Missing FB token/page id")

                    if post.video_id:
                        # Lấy file_url từ post_metadata → channel_metadata (fallback)
                        file_url = (post.post_metadata or {}).get("file_url") \
                                or (ch.channel_metadata or {}).get("file_url")
                        if not file_url:
                            raise HTTPException(400, "Missing file_url for Facebook video post")

                        # (tuỳ chọn) Nếu bạn có schedule trong post_metadata, truyền vào luôn:
                        schedule_unix = (post.post_metadata or {}).get("schedule_unix")
                        schedule_iso  = (post.post_metadata or {}).get("schedule_time_iso")

                        res = await fb.post_video(
                            page_token=token,
                            page_id=page_id,
                            file_url=str(file_url),
                            description=post.caption or "",
                            schedule_unix=schedule_unix,
                            schedule_iso=schedule_iso,
                        )
                    elif (post.post_metadata or {}).get("image_url"):
                        image_url = (post.post_metadata or {}).get("image_url")
                        # feed photo (service FB đã hỗ trợ schedule cho photo/feed)
                        res = await fb.post_photo(
                            page_token=token,
                            page_id=page_id,
                            image_url=str(image_url),
                            caption=post.caption or "",
                            schedule_unix=(post.post_metadata or {}).get("schedule_unix"),
                            schedule_iso=(post.post_metadata or {}).get("schedule_time_iso"),
                        )
                    else:
                        # feed text
                        res = await fb.post_feed(
                            page_token=token,
                            page_id=page_id,
                            message=post.caption or "",
                            schedule_unix=(post.post_metadata or {}).get("schedule_unix"),
                            schedule_iso=(post.post_metadata or {}).get("schedule_time_iso"),
                        )

                    tgt.platform_post_id = res.get("id") or res.get("post_id")
                    tgt.status = "posted"
                    tgt.posted_time = datetime.utcnow()

                # INSTAGRAM
                elif ch.platform == "instagram":
                    token, ig_id = ig.get_channel_token_and_igid(db, ch.id)
                    if not token or not ig_id:
                        raise HTTPException(400, "Missing Instagram token/ID")

                    if post.video_id:
                        file_url = (post.post_metadata or {}).get("file_url")
                        if not file_url:
                            raise HTTPException(400, "Missing file_url for Instagram video post")
                        res = await ig.post_video(
                            access_token=token,
                            ig_user_id=ig_id,
                            video_url=str(file_url),
                            caption=post.caption or "",
                        )
                    elif (post.post_metadata or {}).get("image_url"):
                        image_url = (post.post_metadata or {}).get("image_url")
                        res = await ig.post_photo(
                            access_token=token,
                            ig_user_id=ig_id,
                            image_url=str(image_url),
                            caption=post.caption or "",
                        )
                    else:
                        raise HTTPException(400, "Instagram post requires a video or an image.")

                    tgt.platform_post_id = res.get("id")
                    tgt.status = "posted"
                    tgt.posted_time = datetime.utcnow()

                # TIKTOK
                elif ch.platform == "tiktok":
                    if not post.video_id:
                        raise HTTPException(400, "TikTok only supports video posts")

                    ok, res = await tk.post_video_via_channel(
                        db=db,
                        channel_id=ch.id,
                        video_id=post.video_id,
                        caption=post.caption or "",
                    )
                    if not ok:
                        raise HTTPException(400, res.get("error") or "TikTok upload failed")

                    tgt.platform_post_id = res.get("video_id") or res.get("id")
                    tgt.status = "posted"
                    tgt.posted_time = datetime.utcnow()

                # YOUTUBE
                elif ch.platform == "youtube":
                    if not post.video_id:
                        raise HTTPException(400, "YouTube only supports video posts")

                    ok, res = await yt.post_video_via_channel(
                        db=db,
                        channel_id=ch.id,
                        video_id=post.video_id,
                        title=(post.post_metadata or {}).get("title") or (post.caption or "Video Title"),
                        description=post.caption or "",
                        tags=None,
                        privacy_status=(post.post_metadata or {}).get("privacy") or "public",
                        schedule_time_iso=None,  # publish-now
                    )
                    if not ok:
                        raise HTTPException(400, res.get("error") or "YouTube upload failed")

                    tgt.platform_post_id = res.get("video_id") or res.get("id")
                    tgt.status = "posted"
                    tgt.posted_time = datetime.utcnow()

                # UNKNOWN 
                else:
                    tgt.status = "failed"
                    tgt.error_message = f"Platform '{ch.platform}' not implemented"

            except HTTPException as he:
                tgt.status = "failed"
                tgt.error_message = f"{he.status_code}: {he.detail}"
            except Exception as e:
                tgt.status = "failed"
                tgt.error_message = str(e)

            db.add(tgt)

        db.commit()
        db.refresh(post)
        return post
