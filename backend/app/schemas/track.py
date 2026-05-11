from datetime import date

from pydantic import HttpUrl

from app.schemas.common import BaseSchema


class TrackPublic(BaseSchema):
    id: str
    title: str
    artist: str
    album: str
    release_year: int
    release_date: date | None = None
    preview_url: str | None = None
    album_art_url: str | None = None
    duration_ms: int


class TrackSearchResult(BaseSchema):
    tracks: list[TrackPublic]
    total: int


class PlaylistInfo(BaseSchema):
    id: str
    name: str
    description: str | None = None
    image_url: str | None = None
    track_count: int
    owner: str
