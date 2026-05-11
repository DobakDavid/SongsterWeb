from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.track_repo import TrackRepository
from app.schemas.track import TrackPublic, TrackSearchResult

router = APIRouter()


@router.get("/search", response_model=TrackSearchResult)
async def search_tracks(
    q: str = Query(min_length=2, max_length=100),
    limit: int = Query(default=20, ge=1, le=50),
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.spotify_service import SpotifyService
    svc = SpotifyService(db)
    async with await svc.get_client(current_user.id) as client:
        spotify_tracks = await client.search_tracks(q, limit=limit)

    results = [
        TrackPublic(
            id=t.id,
            title=t.name,
            artist=t.primary_artist,
            album=t.album.name,
            release_year=t.release_year,
            release_date=t.release_date_parsed,
            preview_url=t.preview_url,
            album_art_url=t.album_art_url,
            duration_ms=t.duration_ms,
        )
        for t in spotify_tracks
    ]
    return TrackSearchResult(tracks=results, total=len(results))
