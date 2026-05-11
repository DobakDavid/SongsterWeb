"""Classic mode: curated tracks from a default playlist."""
from app.game_engine.engine import GameState, GameStatus, TrackInfo
from app.game_engine.timeline import PlayerTimeline


CLASSIC_PLAYLIST_ID = "37i9dQZF1DXcBWIGoYBM5M"  # Replace with a curated all-time hits playlist


def build_initial_state(
    session_id: str,
    room_id: str,
    player_ids: list[str],
    tracks: list[TrackInfo],
    win_score: int = 10,
    allow_same_year: bool = True,
) -> GameState:
    return GameState(
        session_id=session_id,
        room_id=room_id,
        status=GameStatus.WAITING,
        player_order=player_ids,
        current_player_index=0,
        timelines={pid: PlayerTimeline(player_id=pid) for pid in player_ids},
        scores={pid: 0 for pid in player_ids},
        win_score=win_score,
        current_track=None,
        track_queue=list(tracks),
        tracks_played=[],
        allow_same_year=allow_same_year,
        round_number=1,
    )
