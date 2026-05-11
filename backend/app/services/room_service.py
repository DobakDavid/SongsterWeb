import secrets
import string
import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.room import GameRoom, Player
from app.repositories.room_repo import PlayerRepository, RoomRepository
from app.schemas.room import CreateRoomRequest


class RoomService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._room_repo = RoomRepository(db)
        self._player_repo = PlayerRepository(db)

    def _generate_code(self) -> str:
        alphabet = string.ascii_uppercase + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(settings.GAME_ROOM_CODE_LENGTH))

    async def _unique_code(self) -> str:
        for _ in range(10):
            code = self._generate_code()
            if not await self._room_repo.get_by_code(code):
                return code
        raise RuntimeError("Could not generate unique room code")

    async def create_room(self, host_id: uuid.UUID, request: CreateRoomRequest) -> GameRoom:
        code = await self._unique_code()
        room = await self._room_repo.create(
            code=code,
            host_id=host_id,
            mode=request.mode,
            max_players=request.max_players,
            is_private=request.is_private,
            playlist_id=request.playlist_id,
            decade=request.decade,
            settings=request.settings.model_dump(),
        )
        # Auto-join host as player
        await self._player_repo.create(
            user_id=host_id,
            room_id=room.id,
            is_connected=True,
        )
        return room

    async def join_room(self, user_id: uuid.UUID, code: str) -> tuple[GameRoom, Player]:
        room = await self._room_repo.get_by_code(code)
        if not room:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
        if room.status not in ("waiting", "starting"):
            raise HTTPException(status.HTTP_409_CONFLICT, "Room is not accepting players")
        if len(room.players) >= room.max_players:
            raise HTTPException(status.HTTP_409_CONFLICT, "Room is full")

        existing = await self._player_repo.get_by_user_and_room(user_id, room.id)
        if existing:
            await self._player_repo.update(existing, is_connected=True)
            return room, existing

        player = await self._player_repo.create(
            user_id=user_id,
            room_id=room.id,
            is_connected=True,
        )
        return room, player

    async def leave_room(self, user_id: uuid.UUID, room_id: uuid.UUID) -> None:
        player = await self._player_repo.get_by_user_and_room(user_id, room_id)
        if player:
            await self._player_repo.update(player, is_connected=False)

    async def set_ready(self, user_id: uuid.UUID, room_id: uuid.UUID, ready: bool) -> Player:
        player = await self._player_repo.get_by_user_and_room(user_id, room_id)
        if not player:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Not in this room")
        return await self._player_repo.update(player, is_ready=ready)

    async def get_room(self, room_id: uuid.UUID) -> GameRoom:
        room = await self._room_repo.get_with_players(room_id)
        if not room:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
        return room
