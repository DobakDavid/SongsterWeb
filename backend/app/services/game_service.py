import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import RedisCache, get_redis_pool
from app.game_engine.engine import GameEngine, GameState, TrackInfo
from app.game_engine.modes.classic import build_initial_state
from app.models.game import GameEvent as GameEventModel, GameSession, TimelineEntry
from app.models.room import GameRoom, Player
from app.repositories.game_repo import GameEventRepository, GameSessionRepository, TimelineEntryRepository
from app.repositories.room_repo import PlayerRepository, RoomRepository
from app.repositories.track_repo import TrackRepository
from app.services.spotify_service import SpotifyService
from app.spotify.models import SpotifyTrack

GAME_STATE_TTL = 3600 * 4  # 4 hours


class GameService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._room_repo = RoomRepository(db)
        self._player_repo = PlayerRepository(db)
        self._session_repo = GameSessionRepository(db)
        self._entry_repo = TimelineEntryRepository(db)
        self._event_repo = GameEventRepository(db)
        self._track_repo = TrackRepository(db)
        self._engine = GameEngine()

    def _cache(self) -> RedisCache:
        return RedisCache(get_redis_pool(), prefix="game")

    async def _cache_state(self, state: GameState) -> None:
        await self._cache().set(state.session_id, state.to_dict(), ttl=GAME_STATE_TTL)

    async def _load_state(self, session_id: str) -> GameState:
        data = await self._cache().get(session_id)
        if not data:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Game state not found")
        return GameState.from_dict(data)

    async def _hydrate_track_queue(self, state: GameState, session_id: uuid.UUID) -> GameState:
        """Reload the track queue from DB (it's not persisted in Redis)."""
        db_session = await self._session_repo.get(session_id)
        if not db_session:
            return state
        played_ids = set(state.tracks_played)
        cached_tracks: list[TrackInfo] = []
        for track_id in db_session.tracks_played:
            if track_id not in played_ids:
                track = await self._track_repo.get_valid(track_id)
                if track:
                    cached_tracks.append(TrackInfo(
                        track_id=track.id,
                        release_year=track.release_year,
                        title=track.title,
                        artist=track.artist,
                        album_art_url=track.album_art_url,
                        preview_url=track.preview_url,
                    ))
        state.track_queue = cached_tracks
        return state

    async def start_game(
        self,
        room_id: uuid.UUID,
        host_user_id: uuid.UUID,
        spotify_service: SpotifyService,
    ) -> GameState:
        room = await self._room_repo.get_with_players(room_id)
        if not room:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
        if room.host_id != host_user_id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Only the host can start the game")

        connected_players = [p for p in room.players if p.is_connected]
        if len(connected_players) < 2:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Need at least 2 players")

        settings_dict = room.settings or {}
        win_score = settings_dict.get("win_score", 10)
        allow_same_year = settings_dict.get("allow_same_year", True)

        spotify_tracks = await spotify_service.get_tracks_for_game(
            host_user_id,
            playlist_id=room.playlist_id,
            count=win_score * len(connected_players) + 10,
        )

        if len(spotify_tracks) < win_score:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Not enough tracks with previews in this playlist")

        # Cache tracks in DB
        from datetime import timedelta
        from app.models.track import TrackCache
        now = datetime.now(UTC)
        expires = now + timedelta(hours=24)

        for st in spotify_tracks:
            tc = TrackCache(
                id=st.id,
                title=st.name,
                artist=st.primary_artist,
                album=st.album.name,
                release_date=st.release_date_parsed,
                release_year=st.release_year,
                preview_url=st.preview_url,
                album_art_url=st.album_art_url,
                duration_ms=st.duration_ms,
                has_preview=bool(st.preview_url),
                cached_at=now,
                expires_at=expires,
            )
            await self._track_repo.upsert(tc)

        track_infos = [
            TrackInfo(
                track_id=st.id,
                release_year=st.release_year,
                title=st.name,
                artist=st.primary_artist,
                album_art_url=st.album_art_url,
                preview_url=st.preview_url,
            )
            for st in spotify_tracks
        ]

        player_ids = [str(p.user_id) for p in connected_players]
        game_session = await self._session_repo.create(
            room_id=room_id,
            current_player_id=connected_players[0].id,
            tracks_played=[t.track_id for t in track_infos],
            win_score=win_score,
            started_at=datetime.now(UTC),
        )
        for player in connected_players:
            await self._player_repo.update(player, session_id=game_session.id)

        await self._room_repo.update(room, status="playing")

        state = build_initial_state(
            session_id=str(game_session.id),
            room_id=str(room_id),
            player_ids=player_ids,
            tracks=track_infos,
            win_score=win_score,
            allow_same_year=allow_same_year,
        )
        state, _ = self._engine.start_game(state)
        await self._cache_state(state)
        return state

    async def place_card(
        self,
        session_id: uuid.UUID,
        player_user_id: uuid.UUID,
        track_id: str,
        position: int,
    ) -> tuple[GameState, list]:
        state = await self._load_state(str(session_id))
        if str(player_user_id) not in state.player_order:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not a player in this game")

        state, events = self._engine.place_card(state, str(player_user_id), track_id, position)
        await self._cache_state(state)

        # Persist timeline entry
        player = await self._player_repo.get_by_user_and_room(player_user_id, uuid.UUID(state.room_id))
        if player:
            card_event = next((e for e in events if e.type.value == "game:card_placed"), None)
            if card_event:
                await self._entry_repo.create(
                    player_id=player.id,
                    session_id=session_id,
                    track_id=track_id,
                    position=position,
                    was_correct=card_event.data["correct"],
                    placed_at=datetime.now(UTC),
                )
                if card_event.data["correct"]:
                    await self._player_repo.update(
                        player,
                        score=state.scores.get(str(player_user_id), 0),
                        timeline_count=len(state.timelines.get(str(player_user_id), []).cards if hasattr(state.timelines.get(str(player_user_id)), 'cards') else []),
                    )

        return state, events

    async def get_state(self, session_id: uuid.UUID) -> GameState:
        return await self._load_state(str(session_id))
