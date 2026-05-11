import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.room import GameRoom, Player


class GameSession(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "game_sessions"

    room_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("game_rooms.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        Enum("playing", "finished", name="session_status"),
        default="playing",
        nullable=False,
    )
    current_player_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("players.id"), nullable=True)
    current_round: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    winner_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("players.id"), nullable=True)
    tracks_played: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    win_score: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    room: Mapped["GameRoom"] = relationship("GameRoom", back_populates="sessions")
    players: Mapped[list["Player"]] = relationship("Player", back_populates="session", foreign_keys="[Player.session_id]")
    timeline_entries: Mapped[list["TimelineEntry"]] = relationship("TimelineEntry", back_populates="session")
    events: Mapped[list["GameEvent"]] = relationship("GameEvent", back_populates="session")


class TimelineEntry(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "timeline_entries"

    player_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("players.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("game_sessions.id"), nullable=False, index=True)
    track_id: Mapped[str] = mapped_column(String(255), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    was_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    placed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    player: Mapped["Player"] = relationship("Player", back_populates="timeline_entries")
    session: Mapped["GameSession"] = relationship("GameSession", back_populates="timeline_entries")


class GameEvent(Base, UUIDMixin):
    __tablename__ = "game_events"

    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("game_sessions.id"), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    player_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("players.id"), nullable=True)
    data: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    session: Mapped["GameSession"] = relationship("GameSession", back_populates="events")
