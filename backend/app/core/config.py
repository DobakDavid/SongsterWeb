from functools import lru_cache
from typing import Annotated

from pydantic import AnyHttpUrl, BeforeValidator, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def parse_cors(v: str | list[str]) -> list[str]:
    if isinstance(v, str):
        import json
        try:
            return json.loads(v)
        except Exception:
            return [i.strip() for i in v.split(",")]
    return v


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")

    APP_NAME: str = "Songster"
    DEBUG: bool = False
    ALLOWED_HOSTS: list[str] = ["*"]

    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://songster:changeme@localhost:5432/songster"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    JWT_SECRET_KEY: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # Spotify
    SPOTIFY_CLIENT_ID: str = ""
    SPOTIFY_CLIENT_SECRET: str = ""
    SPOTIFY_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/spotify/callback"
    SPOTIFY_AUTH_URL: str = "https://accounts.spotify.com/authorize"
    SPOTIFY_TOKEN_URL: str = "https://accounts.spotify.com/api/token"
    SPOTIFY_API_BASE: str = "https://api.spotify.com/v1"

    # Encryption (Fernet key for Spotify tokens at rest)
    ENCRYPTION_KEY: str = ""

    # CORS
    CORS_ORIGINS: Annotated[list[str], BeforeValidator(parse_cors)] = ["http://localhost:3000"]

    # Frontend
    FRONTEND_URL: str = "http://localhost:3000"

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # Game settings
    GAME_ROOM_CODE_LENGTH: int = 6
    GAME_MAX_PLAYERS: int = 8
    GAME_MIN_PLAYERS: int = 2
    GAME_DEFAULT_WIN_SCORE: int = 10
    TRACK_PREVIEW_DURATION_SECONDS: int = 30
    TURN_TIME_LIMIT_SECONDS: int = 60

    @field_validator("ENCRYPTION_KEY")
    @classmethod
    def validate_encryption_key(cls, v: str) -> str:
        if v and len(v) < 32:
            raise ValueError("ENCRYPTION_KEY must be at least 32 chars (use a Fernet key)")
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
