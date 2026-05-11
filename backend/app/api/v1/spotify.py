from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.track import PlaylistInfo, TrackPublic

router = APIRouter()


@router.get("/playlists/search", response_model=list[PlaylistInfo])
async def search_playlists(
    q: str = Query(min_length=2, max_length=100),
    limit: int = Query(default=10, ge=1, le=20),
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.spotify_service import SpotifyService
    svc = SpotifyService(db)
    async with await svc.get_client(current_user.id) as client:
        playlists = await client.search_playlists(q, limit=limit)

    return [
        PlaylistInfo(
            id=p.id,
            name=p.name,
            description=p.description,
            image_url=p.image_url,
            track_count=p.track_count,
            owner=p.owner_name,
        )
        for p in playlists
    ]


@router.get("/playlists/{playlist_id}", response_model=PlaylistInfo)
async def get_playlist(
    playlist_id: str,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.spotify_service import SpotifyService
    svc = SpotifyService(db)
    async with await svc.get_client(current_user.id) as client:
        p = await client.get_playlist(playlist_id)
    return PlaylistInfo(
        id=p.id,
        name=p.name,
        description=p.description,
        image_url=p.image_url,
        track_count=p.track_count,
        owner=p.owner_name,
    )
