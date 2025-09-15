from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, JSON, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.models.base import Base

class MediaAsset(Base):
    __tablename__ = "media_assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    type: Mapped[str] = mapped_column(String(20), index=True)  
    path: Mapped[str] = mapped_column(String(500))
    size: Mapped[int | None] = mapped_column(Integer, nullable=True)

    media_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)

    uploaded_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    uploaded_by = relationship("User")

    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
