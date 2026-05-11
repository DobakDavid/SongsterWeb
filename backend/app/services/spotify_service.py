import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decrypt_token, encrypt_token
from app.models.user import SpotifyAccount, User
from app.repositories.user_repo import SpotifyAccountRepository, UserRepository
from app.spotify.auth import refresh_access_token
from app.spotify.client import SpotifyAPIError, SpotifyClient
from app.spotify.models import SpotifyTrack


class SpotifyService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._user_repo = UserRepository(db)
        self._spotify_repo = SpotifyAccountRepository(db)

    async def get_valid_access_token(self, user_id: uuid.UUID) -> str:
        """Return a valid access token, refreshing if expired."""
        account = await self._spotify_repo.get_by_user_id(user_id)
        if not account:
            raise ValueError("No Spotify account linked")

        if datetime.now(UTC) >= account.token_expires_at:
            refresh_token = decrypt_token(account.refresh_token_encrypted)
            token_data = await refresh_access_token(refresh_token)

            account.access_token_encrypted = encrypt_token(token_data.access_token)
            if token_data.refresh_token:
                account.refresh_token_encrypted = encrypt_token(token_data.refresh_token)
            account.token_expires_at = datetime.now(UTC) + timedelta(seconds=token_data.expires_in)
            await self._spotify_repo.save(account)

        return decrypt_token(account.access_token_encrypted)

    async def get_client(self, user_id: uuid.UUID) -> SpotifyClient:
        token = await self.get_valid_access_token(user_id)
        return SpotifyClient(token)

    async def get_tracks_for_game(
        self,
        user_id: uuid.UUID,
        playlist_id: str | None = None,
        count: int = 50,
    ) -> list[SpotifyTrack]:
        """Fetch tracks suitable for gameplay (must have preview URLs)."""
        async with await self.get_client(user_id) as client:
            if playlist_id:
                tracks = await client.get_random_playlist_tracks(playlist_id, count * 2)
            else:
                # Default: use a well-known curated playlist
                tracks = await client.get_random_playlist_tracks(
                    "37i9dQZF1DXcBWIGoYBM5M",  # Today's Top Hits (fallback)
                    count * 2,
                )

            # Filter: must have preview URL
            filtered = [t for t in tracks if t.preview_url]
            return filtered[:count]
