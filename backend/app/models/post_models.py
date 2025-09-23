



# app/models/post_models.py
from sqlalchemy import String, Integer, Text, JSON, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

class Post(Base, TimestampMixin):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    video_id: Mapped[int | None] = mapped_column(ForeignKey("videos.id"))

    caption: Mapped[str | None] = mapped_column(Text)
    hashtags: Mapped[str | None] = mapped_column(Text)

    default_scheduled_time: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft")
    post_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)

    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))

    video = relationship("Video", back_populates="posts")
    created_by = relationship("User")
    targets = relationship("PostTarget", back_populates="post", cascade="all, delete-orphan")
    media_items = relationship("PostMedia", back_populates="post", cascade="all, delete-orphan")

class PostMedia(Base, TimestampMixin):
    __tablename__ = "post_media"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    media_asset_id: Mapped[int] = mapped_column(ForeignKey("media_assets.id"))
    type: Mapped[str] = mapped_column(String(10))  # image|video|thumb
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    post = relationship("Post", back_populates="media_items")
    media = relationship("MediaAsset")

class PostTarget(Base):
    __tablename__ = "post_targets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True, nullable=False)
    channel_id: Mapped[int] = mapped_column(ForeignKey("channels.id"), nullable=False)

    # giữ thêm platform để lọc nhanh/audit (dù có thể suy ra từ Channel)
    platform: Mapped[str] = mapped_column(String(20), index=True)

    scheduled_time: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
    posted_time: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="scheduled")
    platform_post_id: Mapped[str | None] = mapped_column(String(100))
    error_message: Mapped[str | None] = mapped_column(Text)
    engagement_data: Mapped[dict | None] = mapped_column(JSON)

    post = relationship("Post", back_populates="targets")
    channel = relationship("Channel", back_populates="targets")

    __table_args__ = (UniqueConstraint("post_id", "channel_id", name="uq_post_channel"),)
