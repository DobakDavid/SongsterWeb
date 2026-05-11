"""Socket.IO server and connection manager."""
import uuid
from typing import Any

import socketio

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.redis import get_redis_pool
from app.core.security import decode_token
from app.websocket import events as ev

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=settings.CORS_ORIGINS,
    logger=settings.DEBUG,
    engineio_logger=settings.DEBUG,
    ping_interval=25,
    ping_timeout=60,
)

# sid -> user_id mapping kept in memory (per process)
_sid_to_user: dict[str, str] = {}
# sid -> room_id
_sid_to_room: dict[str, str] = {}


async def _authenticate(auth: dict | None) -> str | None:
    """Validate JWT from Socket.IO auth and return user_id or None."""
    if not auth:
        return None
    token = auth.get("token")
    if not token:
        return None
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            return None
        return payload["sub"]
    except Exception:
        return None


@sio.event
async def connect(sid: str, environ: dict, auth: dict | None = None):
    user_id = await _authenticate(auth)
    if not user_id:
        # Also try cookie-based auth via environ
        cookie_header = environ.get("HTTP_COOKIE", "")
        for part in cookie_header.split(";"):
            part = part.strip()
            if part.startswith("access_token="):
                token = part[len("access_token="):]
                try:
                    payload = decode_token(token)
                    user_id = payload.get("sub")
                except Exception:
                    pass
                break

    if not user_id:
        await sio.disconnect(sid)
        return False

    _sid_to_user[sid] = user_id
    await sio.emit(ev.S_PONG, {"status": "connected", "user_id": user_id}, to=sid)


@sio.event
async def disconnect(sid: str):
    user_id = _sid_to_user.pop(sid, None)
    room_id = _sid_to_room.pop(sid, None)

    if room_id and user_id:
        await sio.leave_room(sid, room_id)
        await sio.emit(ev.S_PLAYER_LEFT, {"user_id": user_id}, room=room_id, skip_sid=sid)
        # Handle game disconnect
        from app.websocket.handlers.game_handlers import handle_disconnect
        await handle_disconnect(sio, room_id, user_id)


@sio.on(ev.C_HEARTBEAT)
async def on_heartbeat(sid: str, data: Any):
    await sio.emit(ev.S_PONG, {"ts": data.get("ts") if isinstance(data, dict) else None}, to=sid)


@sio.on(ev.C_ROOM_JOIN)
async def on_room_join(sid: str, data: dict):
    from app.websocket.handlers.room_handlers import handle_room_join
    await handle_room_join(sio, sid, data, _sid_to_user, _sid_to_room)


@sio.on(ev.C_ROOM_LEAVE)
async def on_room_leave(sid: str, data: dict):
    from app.websocket.handlers.room_handlers import handle_room_leave
    await handle_room_leave(sio, sid, data, _sid_to_user, _sid_to_room)


@sio.on(ev.C_ROOM_READY)
async def on_room_ready(sid: str, data: dict):
    from app.websocket.handlers.room_handlers import handle_room_ready
    await handle_room_ready(sio, sid, data, _sid_to_user, _sid_to_room)


@sio.on(ev.C_GAME_START)
async def on_game_start(sid: str, data: dict):
    from app.websocket.handlers.game_handlers import handle_game_start
    await handle_game_start(sio, sid, data, _sid_to_user, _sid_to_room)


@sio.on(ev.C_GAME_PLACE_CARD)
async def on_place_card(sid: str, data: dict):
    from app.websocket.handlers.game_handlers import handle_place_card
    await handle_place_card(sio, sid, data, _sid_to_user, _sid_to_room)


@sio.on(ev.C_CHAT_MESSAGE)
async def on_chat(sid: str, data: dict):
    room_id = _sid_to_room.get(sid)
    user_id = _sid_to_user.get(sid)
    if not room_id or not user_id:
        return
    text = str(data.get("text", ""))[:500]  # cap length
    await sio.emit(
        ev.S_CHAT_MESSAGE,
        {"user_id": user_id, "text": text},
        room=room_id,
    )
