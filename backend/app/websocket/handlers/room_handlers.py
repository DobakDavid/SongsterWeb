import uuid
from typing import Any

import socketio

from app.core.database import AsyncSessionLocal
from app.services.room_service import RoomService
from app.websocket import events as ev


async def handle_room_join(
    sio: socketio.AsyncServer,
    sid: str,
    data: dict,
    sid_to_user: dict[str, str],
    sid_to_room: dict[str, str],
) -> None:
    user_id_str = sid_to_user.get(sid)
    if not user_id_str:
        await sio.emit(ev.S_ERROR, {"message": "Not authenticated"}, to=sid)
        return

    code = data.get("code", "").strip().upper()
    if not code:
        await sio.emit(ev.S_ERROR, {"message": "Room code required"}, to=sid)
        return

    try:
        user_id = uuid.UUID(user_id_str)
        async with AsyncSessionLocal() as db:
            svc = RoomService(db)
            room, player = await svc.join_room(user_id, code)

        # Leave old room if any
        old_room = sid_to_room.get(sid)
        if old_room:
            await sio.leave_room(sid, old_room)

        room_id_str = str(room.id)
        sid_to_room[sid] = room_id_str
        await sio.enter_room(sid, room_id_str)

        # Build player list
        players_data = [
            {
                "id": str(p.id),
                "user_id": str(p.user_id),
                "display_name": p.user.display_name,
                "avatar_url": p.user.avatar_url,
                "score": p.score,
                "is_ready": p.is_ready,
                "is_connected": p.is_connected,
            }
            for p in room.players
        ]

        await sio.emit(ev.S_ROOM_JOINED, {
            "room": {
                "id": str(room.id),
                "code": room.code,
                "host_id": str(room.host_id),
                "status": room.status,
                "mode": room.mode,
                "max_players": room.max_players,
                "settings": room.settings,
                "players": players_data,
            }
        }, to=sid)

        # Notify others
        await sio.emit(ev.S_PLAYER_JOINED, {
            "player": {
                "id": str(player.id),
                "user_id": user_id_str,
                "display_name": player.user.display_name,
                "avatar_url": player.user.avatar_url,
                "score": 0,
                "is_ready": False,
                "is_connected": True,
            }
        }, room=room_id_str, skip_sid=sid)

    except Exception as exc:
        await sio.emit(ev.S_ERROR, {"message": str(exc)}, to=sid)


async def handle_room_leave(
    sio: socketio.AsyncServer,
    sid: str,
    data: dict,
    sid_to_user: dict[str, str],
    sid_to_room: dict[str, str],
) -> None:
    user_id_str = sid_to_user.get(sid)
    room_id_str = sid_to_room.get(sid)
    if not user_id_str or not room_id_str:
        return

    try:
        user_id = uuid.UUID(user_id_str)
        room_id = uuid.UUID(room_id_str)
        async with AsyncSessionLocal() as db:
            svc = RoomService(db)
            await svc.leave_room(user_id, room_id)

        await sio.leave_room(sid, room_id_str)
        sid_to_room.pop(sid, None)
        await sio.emit(ev.S_PLAYER_LEFT, {"user_id": user_id_str}, room=room_id_str)
    except Exception as exc:
        await sio.emit(ev.S_ERROR, {"message": str(exc)}, to=sid)


async def handle_room_ready(
    sio: socketio.AsyncServer,
    sid: str,
    data: dict,
    sid_to_user: dict[str, str],
    sid_to_room: dict[str, str],
) -> None:
    user_id_str = sid_to_user.get(sid)
    room_id_str = sid_to_room.get(sid)
    if not user_id_str or not room_id_str:
        return

    ready = bool(data.get("ready", True))

    try:
        user_id = uuid.UUID(user_id_str)
        room_id = uuid.UUID(room_id_str)
        async with AsyncSessionLocal() as db:
            svc = RoomService(db)
            player = await svc.set_ready(user_id, room_id, ready)

        await sio.emit(ev.S_PLAYER_READY, {
            "user_id": user_id_str,
            "is_ready": ready,
        }, room=room_id_str)
    except Exception as exc:
        await sio.emit(ev.S_ERROR, {"message": str(exc)}, to=sid)
