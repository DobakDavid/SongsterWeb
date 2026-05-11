import uuid
from datetime import datetime

from pydantic import EmailStr

from app.schemas.common import BaseSchema


class UserPublic(BaseSchema):
    id: uuid.UUID
    display_name: str
    avatar_url: str | None = None
    total_games: int
    total_wins: int


class UserPrivate(UserPublic):
    email: str | None = None
    spotify_id: str
    is_active: bool
    created_at: datetime


class TokenResponse(BaseSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class SpotifyAuthURL(BaseSchema):
    url: str
    state: str
