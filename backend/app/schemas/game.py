import uuid
from datetime import datetime

from pydantic import Field

from app.schemas.common import BaseSchema
from app.schemas.track import TrackPublic


class PlaceCardRequest(BaseSchema):
    track_id: str
    position: int = Field(ge=0)


class TimelineEntrySchema(BaseSchema):
    id: uuid.UUID
    track_id: str
    position: int
    was_correct: bool
    placed_at: datetime
    track: TrackPublic | None = None


class PlayerGameState(BaseSchema):
    player_id: uuid.UUID
    user_id: uuid.UUID
    display_name: str
    avatar_url: str | None
    score: int
    timeline: list[TimelineEntrySchema]
    is_current_turn: bool


class GameStateResponse(BaseSchema):
    session_id: uuid.UUID
    room_id: uuid.UUID
    status: str
    current_player_id: uuid.UUID | None
    current_round: int
    current_track: TrackPublic | None
    players: list[PlayerGameState]
    win_score: int
    started_at: datetime


class PlacementResult(BaseSchema):
    correct: bool
    correct_year: int
    player_score: int
    timeline: list[TimelineEntrySchema]
    is_winner: bool
    next_player_id: uuid.UUID | None


class GameResultsResponse(BaseSchema):
    session_id: uuid.UUID
    winner_id: uuid.UUID
    players: list[PlayerGameState]
    total_rounds: int
    duration_seconds: int
    finished_at: datetime
