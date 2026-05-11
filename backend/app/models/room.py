import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.game import GameSession
    from app.models.user import User


class GameRoom(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "game_rooms"

    code: Mapped[str] = mapped_column(String(8), unique=True, nullable=False, index=True)
    host_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("waiting", "starting", "playing", "finished", name="room_status"),
        default="waiting",
        nullable=False,
        index=True,
    )
    mode: Mapped[str] = mapped_column(
        Enum("classic", "playlist", "decade", name="game_mode"),
        default="classic",
        nullable=False,
    )
    settings: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    max_players: Mapped[int] = mapped_column(Integer, default=8, nullable=False)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    playlist_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    decade: Mapped[int | None] = mapped_column(Integer, nullable=True)

    host: Mapped["User"] = relationship("User", foreign_keys=[host_id])
    players: Mapped[list["Player"]] = relationship("Player", back_populates="room", cascade="all, delete-orphan")
    sessions: Mapped[list["GameSession"]] = relationship("GameSession", back_populates="room")


class Player(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "players"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    room_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("game_rooms.id", ondelete="CASCADE"), nullable=False)
    session_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("game_sessions.id"), nullable=True)
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_ready: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_connected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    timeline_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="players")
    room: Mapped["GameRoom"] = relationship("GameRoom", back_populates="players")
    session: Mapped["GameSession | None"] = relationship("GameSession", back_populates="players")
    timeline_entries: Mapped[list["TimelineEntry"]] = relationship("TimelineEntry", back_populates="player")  # type: ignore[name-defined]
