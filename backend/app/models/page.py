

from sqlalchemy import String, Integer, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.models.base import Base

class FacebookPage(Base):
    __tablename__ = "facebook_pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    platform: Mapped[str] = mapped_column(String, default="facebook")  # để mở rộng đa nền tảng
    page_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    page_name: Mapped[str] = mapped_column(String)
    page_type: Mapped[str] = mapped_column(String, default="page")
    access_token: Mapped[str] = mapped_column(Text)

    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="facebook_pages")
    posts = relationship("Post", back_populates="facebook_page")
