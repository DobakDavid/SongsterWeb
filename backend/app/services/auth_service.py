from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, create_refresh_token, decrypt_token, encrypt_token
from app.models.user import SpotifyAccount, User
from app.repositories.user_repo import SpotifyAccountRepository, UserRepository
from app.spotify.auth import exchange_code
from app.spotify.client import SpotifyClient


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._user_repo = UserRepository(db)
        self._spotify_repo = SpotifyAccountRepository(db)

    async def handle_spotify_callback(self, code: str) -> tuple[User, str, str]:
        """Exchange code, upsert user, return (user, access_token, refresh_token)."""
        token_data = await exchange_code(code)

        async with SpotifyClient(token_data.access_token) as client:
            profile = await client.get_current_user()

        user = await self._user_repo.get_by_spotify_id(profile.id)
        if user is None:
            user = await self._user_repo.create(
                spotify_id=profile.id,
                display_name=profile.display_name or profile.id,
                email=profile.email,
                avatar_url=profile.avatar_url,
            )
        else:
            # Update profile fields that may have changed
            await self._user_repo.update(
                user,
                display_name=profile.display_name or user.display_name,
                email=profile.email or user.email,
                avatar_url=profile.avatar_url or user.avatar_url,
            )

        expires_at = datetime.now(UTC) + timedelta(seconds=token_data.expires_in)
        spotify_account = await self._spotify_repo.get_by_user_id(user.id)
        if spotify_account is None:
            await self._spotify_repo.create(
                user_id=user.id,
                access_token_encrypted=encrypt_token(token_data.access_token),
                refresh_token_encrypted=encrypt_token(token_data.refresh_token or ""),
                token_expires_at=expires_at,
                scope=token_data.scope,
            )
        else:
            await self._spotify_repo.update(
                spotify_account,
                access_token_encrypted=encrypt_token(token_data.access_token),
                refresh_token_encrypted=encrypt_token(token_data.refresh_token or decrypt_token(spotify_account.refresh_token_encrypted)),
                token_expires_at=expires_at,
                scope=token_data.scope,
            )

        access_token = create_access_token(str(user.id))
        refresh_token = create_refresh_token(str(user.id))
        return user, access_token, refresh_token
