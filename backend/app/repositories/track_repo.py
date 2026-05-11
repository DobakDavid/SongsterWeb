from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.track import TrackCache
from app.repositories.base import BaseRepository


class TrackRepository(BaseRepository[TrackCache]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(TrackCache, session)

    async def get_valid(self, track_id: str) -> TrackCache | None:
        now = datetime.now(UTC)
        stmt = select(TrackCache).where(
            TrackCache.id == track_id,
            TrackCache.expires_at > now,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def upsert(self, track: TrackCache) -> TrackCache:
        existing = await self.session.get(TrackCache, track.id)
        if existing:
            for col in TrackCache.__table__.columns:
                if col.name != "id":
                    setattr(existing, col.name, getattr(track, col.name))
            await self.session.flush()
            return existing
        self.session.add(track)
        await self.session.flush()
        return track
