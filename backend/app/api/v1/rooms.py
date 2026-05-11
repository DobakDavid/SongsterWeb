import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.room_repo import RoomRepository
from app.schemas.common import MessageResponse
from app.schemas.room import CreateRoomRequest, JoinRoomRequest, RoomListItem, RoomResponse
from app.services.room_service import RoomService

router = APIRouter()


def _room_to_response(room) -> RoomResponse:
    from app.schemas.room import PlayerInfo
    from app.schemas.user import UserPublic
    players = [
        PlayerInfo(
            id=p.id,
            user=UserPublic(
                id=p.user.id,
                display_name=p.user.display_name,
                avatar_url=p.user.avatar_url,
                total_games=p.user.total_games,
                total_wins=p.user.total_wins,
            ),
            score=p.score,
            is_ready=p.is_ready,
            is_connected=p.is_connected,
            timeline_count=p.timeline_count,
        )
        for p in room.players
    ]
    return RoomResponse(
        id=room.id,
        code=room.code,
        host_id=room.host_id,
        status=room.status,
        mode=room.mode,
        max_players=room.max_players,
        is_private=room.is_private,
        settings=room.settings,
        players=players,
        playlist_id=room.playlist_id,
        decade=room.decade,
        created_at=room.created_at,
    )


@router.post("/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(
    request: CreateRoomRequest,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    svc = RoomService(db)
    room = await svc.create_room(current_user.id, request)
    room = await svc.get_room(room.id)
    return _room_to_response(room)


@router.post("/join", response_model=RoomResponse)
async def join_room(
    request: JoinRoomRequest,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    svc = RoomService(db)
    room, _ = await svc.join_room(current_user.id, request.code)
    room = await svc.get_room(room.id)
    return _room_to_response(room)


@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(
    room_id: uuid.UUID,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    svc = RoomService(db)
    room = await svc.get_room(room_id)
    return _room_to_response(room)


@router.get("/", response_model=list[RoomListItem])
async def list_rooms(
    offset: int = 0,
    limit: int = 20,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    from app.schemas.user import UserPublic
    repo = RoomRepository(db)
    rooms = await repo.list_active(offset=offset, limit=limit)
    return [
        RoomListItem(
            id=r.id,
            code=r.code,
            status=r.status,
            mode=r.mode,
            player_count=len(r.players),
            max_players=r.max_players,
            host=UserPublic(
                id=r.host.id,
                display_name=r.host.display_name,
                avatar_url=r.host.avatar_url,
                total_games=r.host.total_games,
                total_wins=r.host.total_wins,
            ),
        )
        for r in rooms
    ]


@router.delete("/{room_id}/leave", response_model=MessageResponse)
async def leave_room(
    room_id: uuid.UUID,
    current_user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    svc = RoomService(db)
    await svc.leave_room(current_user.id, room_id)
    return MessageResponse(message="Left room")
