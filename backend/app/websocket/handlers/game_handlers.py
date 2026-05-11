import uuid

import socketio

from app.core.database import AsyncSessionLocal
from app.game_engine.engine import EventType
from app.repositories.room_repo import RoomRepository
from app.repositories.user_repo import UserRepository
from app.services.game_service import GameService
from app.services.spotify_service import SpotifyService
from app.websocket import events as ev


async def handle_game_start(
    sio: socketio.AsyncServer,
    sid: str,
    data: dict,
    sid_to_user: dict[str, str],
    sid_to_room: dict[str, str],
) -> None:
    user_id_str = sid_to_user.get(sid)
    room_id_str = sid_to_room.get(sid)
    if not user_id_str or not room_id_str:
        await sio.emit(ev.S_ERROR, {"message": "Not in a room"}, to=sid)
        return

    try:
        user_id = uuid.UUID(user_id_str)
        room_id = uuid.UUID(room_id_str)
        async with AsyncSessionLocal() as db:
            game_svc = GameService(db)
            spotify_svc = SpotifyService(db)
            state = await game_svc.start_game(room_id, user_id, spotify_svc)

        await sio.emit(ev.S_GAME_STARTED, {
            "session_id": state.session_id,
            "player_order": state.player_order,
            "win_score": state.win_score,
            "current_player_id": state.current_player_id,
            "scores": state.scores,
        }, room=room_id_str)

        # Emit turn start with track info
        if state.current_track:
            await sio.emit(ev.S_TURN_START, {
                "current_player_id": state.current_player_id,
                "round_number": state.round_number,
                "track": {
                    "track_id": state.current_track.track_id,
                    "title": state.current_track.title,
                    "artist": state.current_track.artist,
                    "album_art_url": state.current_track.album_art_url,
                    "preview_url": state.current_track.preview_url,
                },
            }, room=room_id_str)

    except Exception as exc:
        await sio.emit(ev.S_ERROR, {"message": str(exc)}, to=sid)


async def handle_place_card(
    sio: socketio.AsyncServer,
    sid: str,
    data: dict,
    sid_to_user: dict[str, str],
    sid_to_room: dict[str, str],
) -> None:
    user_id_str = sid_to_user.get(sid)
    room_id_str = sid_to_room.get(sid)
    if not user_id_str or not room_id_str:
        await sio.emit(ev.S_ERROR, {"message": "Not in a room"}, to=sid)
        return

    track_id = data.get("track_id")
    position = data.get("position")
    session_id_str = data.get("session_id")

    if not all([track_id, position is not None, session_id_str]):
        await sio.emit(ev.S_ERROR, {"message": "Missing track_id, position, or session_id"}, to=sid)
        return

    try:
        user_id = uuid.UUID(user_id_str)
        session_id = uuid.UUID(session_id_str)
        async with AsyncSessionLocal() as db:
            game_svc = GameService(db)
            state, game_events = await game_svc.place_card(session_id, user_id, track_id, int(position))

        # Broadcast each event to the room
        for event in game_events:
            if event.type == EventType.CARD_PLACED:
                await sio.emit(ev.S_CARD_PLACED, event.data, room=room_id_str)
            elif event.type == EventType.TURN_START:
                await sio.emit(ev.S_TURN_START, event.data, room=room_id_str)
            elif event.type == EventType.GAME_ENDED:
                await sio.emit(ev.S_GAME_ENDED, event.data, room=room_id_str)

    except ValueError as exc:
        await sio.emit(ev.S_ERROR, {"message": str(exc)}, to=sid)
    except Exception as exc:
        await sio.emit(ev.S_ERROR, {"message": "Internal error"}, to=sid)


async def handle_disconnect(sio: socketio.AsyncServer, room_id: str, user_id: str) -> None:
    """Called when a player disconnects; may auto-skip their turn."""
    try:
        from app.core.redis import get_redis_pool, RedisCache
        cache = RedisCache(get_redis_pool(), prefix="game")

        # Find the active session for this room
        from app.core.database import AsyncSessionLocal
        async with AsyncSessionLocal() as db:
            from app.repositories.game_repo import GameSessionRepository
            session_repo = GameSessionRepository(db)
            from app.repositories.room_repo import RoomRepository
            room_repo = RoomRepository(db)
            room = await room_repo.get_with_players(uuid.UUID(room_id))
            if not room or not room.sessions:
                return
            active = next((s for s in room.sessions if s.status == "playing"), None)
            if not active:
                return
            session_id = str(active.id)

        from app.game_engine.engine import GameState, GameEngine
        data = await cache.get(session_id)
        if not data:
            return
        state = GameState.from_dict(data)
        engine = GameEngine()
        state, events = engine.handle_disconnect(state, user_id)
        await cache.set(session_id, state.to_dict(), ttl=3600 * 4)

        for event in events:
            if event.type == EventType.TURN_START:
                await sio.emit(ev.S_TURN_START, event.data, room=room_id)
    except Exception:
        pass
