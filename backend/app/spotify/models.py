from datetime import date

from pydantic import BaseModel


class SpotifyTokenResponse(BaseModel):
    access_token: str
    token_type: str
    scope: str
    expires_in: int
    refresh_token: str | None = None


class SpotifyImage(BaseModel):
    url: str
    width: int | None = None
    height: int | None = None


class SpotifyArtist(BaseModel):
    id: str
    name: str


class SpotifyAlbum(BaseModel):
    id: str
    name: str
    images: list[SpotifyImage] = []
    release_date: str
    release_date_precision: str


class SpotifyTrack(BaseModel):
    id: str
    name: str
    artists: list[SpotifyArtist]
    album: SpotifyAlbum
    preview_url: str | None = None
    duration_ms: int

    @property
    def primary_artist(self) -> str:
        return self.artists[0].name if self.artists else "Unknown"

    @property
    def album_art_url(self) -> str | None:
        if self.album.images:
            return self.album.images[0].url
        return None

    @property
    def release_year(self) -> int:
        return int(self.album.release_date[:4])

    @property
    def release_date_parsed(self) -> date | None:
        rd = self.album.release_date
        precision = self.album.release_date_precision
        try:
            if precision == "day":
                return date.fromisoformat(rd)
            elif precision == "month":
                return date.fromisoformat(f"{rd}-01")
            else:
                return date(int(rd), 1, 1)
        except Exception:
            return None


class SpotifyPlaylist(BaseModel):
    id: str
    name: str
    description: str | None = None
    images: list[SpotifyImage] = []
    tracks: dict  # {"total": int, ...}
    owner: dict  # {"display_name": str, ...}

    @property
    def image_url(self) -> str | None:
        if self.images:
            return self.images[0].url
        return None

    @property
    def track_count(self) -> int:
        return self.tracks.get("total", 0)

    @property
    def owner_name(self) -> str:
        return self.owner.get("display_name", "Unknown")


class SpotifyUserProfile(BaseModel):
    id: str
    display_name: str | None = None
    email: str | None = None
    images: list[SpotifyImage] = []

    @property
    def avatar_url(self) -> str | None:
        if self.images:
            return self.images[0].url
        return None
