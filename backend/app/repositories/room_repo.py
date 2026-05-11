import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.room import GameRoom, Player
from app.models.user import User
from app.repositories.base import BaseRepository


class RoomRepository(BaseRepository[GameRoom]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(GameRoom, session)

    async def get_by_code(self, code: str) -> GameRoom | None:
        stmt = (
            select(GameRoom)
            .where(GameRoom.code == code.upper())
            .options(
                selectinload(GameRoom.players).selectinload(Player.user),
                selectinload(GameRoom.host),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_players(self, room_id: uuid.UUID) -> GameRoom | None:
        stmt = (
            select(GameRoom)
            .where(GameRoom.id == room_id)
            .options(
                selectinload(GameRoom.players).selectinload(Player.user),
                selectinload(GameRoom.host),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(self, offset: int = 0, limit: int = 20) -> list[GameRoom]:
        stmt = (
            select(GameRoom)
            .where(GameRoom.status.in_(["waiting", "starting"]))
            .where(GameRoom.is_private == False)  # noqa: E712
            .options(
                selectinload(GameRoom.players).selectinload(Player.user),
                selectinload(GameRoom.host),
            )
            .order_by(GameRoom.created_at.desc())
        )
        return await self.list(stmt, offset, limit)


class PlayerRepository(BaseRepository[Player]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Player, session)

    async def get_by_user_and_room(self, user_id: uuid.UUID, room_id: uuid.UUID) -> Player | None:
        stmt = (
            select(Player)
            .where(Player.user_id == user_id, Player.room_id == room_id)
            .options(selectinload(Player.user))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_room_players(self, room_id: uuid.UUID) -> list[Player]:
        stmt = (
            select(Player)
            .where(Player.room_id == room_id)
            .options(selectinload(Player.user))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
