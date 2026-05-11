from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class TrackCache(Base):
    """Cached Spotify track data to reduce API calls."""
    __tablename__ = "tracks_cache"

    id: Mapped[str] = mapped_column(String(255), primary_key=True)  # Spotify track ID
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    artist: Mapped[str] = mapped_column(String(512), nullable=False)
    album: Mapped[str] = mapped_column(String(512), nullable=False)
    release_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    release_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    preview_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    album_art_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    has_preview: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    cached_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
