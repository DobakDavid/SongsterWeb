from datetime import UTC, datetime, timedelta

import redis.asyncio as aioredis
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.jwt import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.core.redis import get_redis
from app.core.security import create_access_token, decode_token
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.user import SpotifyAuthURL, TokenResponse, UserPrivate
from app.services.auth_service import AuthService
from app.spotify.auth import generate_auth_url

router = APIRouter()

OAUTH_STATE_TTL = 600  # 10 minutes


@router.get("/spotify/login", response_model=SpotifyAuthURL)
async def spotify_login(
    redis: aioredis.Redis = Depends(get_redis),
):
    """Generate Spotify OAuth URL and store state in Redis."""
    url, state = generate_auth_url()
    await redis.setex(f"oauth:state:{state}", OAUTH_STATE_TTL, "valid")
    return SpotifyAuthURL(url=url, state=state)


@router.get("/spotify/callback")
async def spotify_callback(
    code: str,
    state: str,
    response: Response,
    redis: aioredis.Redis = Depends(get_redis),
    db: AsyncSession = Depends(get_db),
):
    """Handle Spotify OAuth callback."""
    stored = await redis.get(f"oauth:state:{state}")
    if not stored:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or expired OAuth state")
    await redis.delete(f"oauth:state:{state}")

    svc = AuthService(db)
    user, access_token, refresh_token = await svc.handle_spotify_callback(code)

    _set_auth_cookies(response, access_token, refresh_token)
    # Redirect to frontend dashboard
    response.status_code = status.HTTP_302_FOUND
    response.headers["Location"] = f"{settings.FRONTEND_URL}/dashboard"
    return response


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    db: AsyncSession = Depends(get_db),
):
    """Use refresh token cookie to get a new access token."""
    if not refresh_token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No refresh token")
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token type")
        user_id = payload["sub"]
    except (ValueError, KeyError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token")

    repo = UserRepository(db)
    import uuid
    user = await repo.get(uuid.UUID(user_id))
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")

    new_access = create_access_token(str(user.id))
    response.set_cookie(
        key="access_token",
        value=new_access,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="lax",
        max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    return TokenResponse(
        access_token=new_access,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}


@router.get("/me", response_model=UserPrivate)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="lax",
        max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="lax",
        max_age=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )
