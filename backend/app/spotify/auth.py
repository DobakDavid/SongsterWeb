import base64
import hashlib
import secrets
import urllib.parse

import httpx

from app.core.config import settings
from app.spotify.models import SpotifyTokenResponse

SPOTIFY_SCOPES = [
    "user-read-private",
    "user-read-email",
    "streaming",
    "user-read-playback-state",
]


def generate_auth_url() -> tuple[str, str]:
    """Returns (auth_url, state)."""
    state = secrets.token_urlsafe(32)
    params = {
        "client_id": settings.SPOTIFY_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": settings.SPOTIFY_REDIRECT_URI,
        "state": state,
        "scope": " ".join(SPOTIFY_SCOPES),
        "show_dialog": "false",
    }
    url = f"{settings.SPOTIFY_AUTH_URL}?{urllib.parse.urlencode(params)}"
    return url, state


async def exchange_code(code: str) -> SpotifyTokenResponse:
    """Exchange authorization code for access + refresh tokens."""
    credentials = base64.b64encode(
        f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.SPOTIFY_TOKEN_URL,
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": settings.SPOTIFY_REDIRECT_URI,
            },
            timeout=10.0,
        )
        response.raise_for_status()
        return SpotifyTokenResponse(**response.json())


async def refresh_access_token(refresh_token: str) -> SpotifyTokenResponse:
    """Use a refresh token to get a new access token."""
    credentials = base64.b64encode(
        f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.SPOTIFY_TOKEN_URL,
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
            },
            timeout=10.0,
        )
        response.raise_for_status()
        data = response.json()
        # Spotify may not return refresh_token on refresh; keep old one
        if "refresh_token" not in data:
            data["refresh_token"] = refresh_token
        return SpotifyTokenResponse(**data)
