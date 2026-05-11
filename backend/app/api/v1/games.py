import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.game import GameStateResponse, PlaceCardRequest

router = APIRouter()


@router.get("/{session_id}/state")
async def get_game_state(
    session_id: uuid.UUID,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.game_service import GameService
    svc = GameService(db)
    state = await svc.get_state(session_id)
    return state.to_dict()


@router.post("/{session_id}/place")
async def place_card(
    session_id: uuid.UUID,
    request: PlaceCardRequest,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.game_service import GameService
    svc = GameService(db)
    try:
        state, events = await svc.place_card(session_id, current_user.id, request.track_id, request.position)
        return {
            "state": state.to_dict(),
            "events": [{"type": e.type.value, "data": e.data} for e in events],
        }
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
