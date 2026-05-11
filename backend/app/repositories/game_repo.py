import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.game import GameEvent, GameSession, TimelineEntry
from app.repositories.base import BaseRepository


class GameSessionRepository(BaseRepository[GameSession]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(GameSession, session)

    async def get_active_by_room(self, room_id: uuid.UUID) -> GameSession | None:
        stmt = (
            select(GameSession)
            .where(GameSession.room_id == room_id, GameSession.status == "playing")
            .options(selectinload(GameSession.players))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_entries(self, session_id: uuid.UUID) -> GameSession | None:
        stmt = (
            select(GameSession)
            .where(GameSession.id == session_id)
            .options(
                selectinload(GameSession.players),
                selectinload(GameSession.timeline_entries),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class TimelineEntryRepository(BaseRepository[TimelineEntry]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(TimelineEntry, session)

    async def get_player_timeline(self, player_id: uuid.UUID, session_id: uuid.UUID) -> list[TimelineEntry]:
        stmt = (
            select(TimelineEntry)
            .where(TimelineEntry.player_id == player_id, TimelineEntry.session_id == session_id)
            .order_by(TimelineEntry.position)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class GameEventRepository(BaseRepository[GameEvent]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(GameEvent, session)

    async def create_event(self, session_id: uuid.UUID, event_type: str, player_id: uuid.UUID | None, data: dict) -> GameEvent:
        event = GameEvent(
            session_id=session_id,
            event_type=event_type,
            player_id=player_id,
            data=data,
            created_at=datetime.utcnow(),
        )
        self.session.add(event)
        await self.session.flush()
        return event
