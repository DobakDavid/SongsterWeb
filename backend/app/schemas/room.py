import uuid
from datetime import datetime

from pydantic import Field, field_validator

from app.schemas.common import BaseSchema
from app.schemas.user import UserPublic


class RoomSettings(BaseSchema):
    win_score: int = Field(default=10, ge=5, le=30)
    turn_time_limit: int = Field(default=60, ge=30, le=120)
    allow_same_year: bool = True
    show_year_hint: bool = False


class CreateRoomRequest(BaseSchema):
    mode: str = Field(default="classic", pattern="^(classic|playlist|decade)$")
    max_players: int = Field(default=8, ge=2, le=12)
    is_private: bool = False
    playlist_id: str | None = None
    decade: int | None = Field(default=None, ge=1950, le=2020)
    settings: RoomSettings = Field(default_factory=RoomSettings)

    @field_validator("playlist_id")
    @classmethod
    def validate_playlist_mode(cls, v: str | None, info) -> str | None:
        if info.data.get("mode") == "playlist" and not v:
            raise ValueError("playlist_id is required for playlist mode")
        return v


class JoinRoomRequest(BaseSchema):
    code: str = Field(min_length=6, max_length=8)


class PlayerInfo(BaseSchema):
    id: uuid.UUID
    user: UserPublic
    score: int
    is_ready: bool
    is_connected: bool
    timeline_count: int


class RoomResponse(BaseSchema):
    id: uuid.UUID
    code: str
    host_id: uuid.UUID
    status: str
    mode: str
    max_players: int
    is_private: bool
    settings: dict
    players: list[PlayerInfo]
    playlist_id: str | None = None
    decade: int | None = None
    created_at: datetime


class RoomListItem(BaseSchema):
    id: uuid.UUID
    code: str
    status: str
    mode: str
    player_count: int
    max_players: int
    host: UserPublic
