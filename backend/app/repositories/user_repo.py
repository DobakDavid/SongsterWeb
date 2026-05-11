import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import SpotifyAccount, User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(User, session)

    async def get_by_spotify_id(self, spotify_id: str) -> User | None:
        stmt = select(User).where(User.spotify_id == spotify_id).options(selectinload(User.spotify_account))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_spotify(self, user_id: uuid.UUID) -> User | None:
        stmt = select(User).where(User.id == user_id).options(selectinload(User.spotify_account))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class SpotifyAccountRepository(BaseRepository[SpotifyAccount]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(SpotifyAccount, session)

    async def get_by_user_id(self, user_id: uuid.UUID) -> SpotifyAccount | None:
        stmt = select(SpotifyAccount).where(SpotifyAccount.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
