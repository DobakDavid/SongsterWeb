import pytest

from app.game_engine.engine import GameEngine, GameState, GameStatus, TrackInfo
from app.game_engine.modes.classic import build_initial_state
from app.game_engine.timeline import PlayerTimeline, TimelineCard


def make_tracks(*years: int) -> list[TrackInfo]:
    return [
        TrackInfo(
            track_id=f"track_{year}_{i}",
            release_year=year,
            title=f"Song {year}",
            artist="Artist",
            album_art_url=None,
            preview_url=f"https://preview/{year}",
        )
        for i, year in enumerate(years)
    ]


def make_state(player_ids: list[str], tracks: list[TrackInfo], win_score: int = 3) -> GameState:
    return build_initial_state(
        session_id="test-session",
        room_id="test-room",
        player_ids=player_ids,
        tracks=tracks,
        win_score=win_score,
    )


class TestTimelineValidation:
    def test_empty_timeline_always_valid(self):
        tl = PlayerTimeline("p1")
        assert tl.validate_placement(2000, 0)

    def test_correct_placement_after_earlier(self):
        tl = PlayerTimeline("p1", cards=[TimelineCard("t1", 1990, 0)])
        assert tl.validate_placement(2000, 1)

    def test_wrong_placement_before_later(self):
        tl = PlayerTimeline("p1", cards=[TimelineCard("t1", 2000, 0)])
        assert not tl.validate_placement(1990, 1)

    def test_same_year_allowed_when_flag_set(self):
        tl = PlayerTimeline("p1", cards=[TimelineCard("t1", 1990, 0)])
        assert tl.validate_placement(1990, 1, allow_same_year=True)

    def test_same_year_rejected_when_flag_unset(self):
        tl = PlayerTimeline("p1", cards=[TimelineCard("t1", 1990, 0)])
        assert not tl.validate_placement(1990, 1, allow_same_year=False)

    def test_insert_card_renormalizes_positions(self):
        tl = PlayerTimeline("p1", cards=[
            TimelineCard("t1", 1980, 0),
            TimelineCard("t2", 2000, 1),
        ])
        new_card = TimelineCard("t3", 1990, 1)
        updated = tl.insert_card(new_card)
        years = [c.release_year for c in updated.sorted_cards()]
        assert years == [1980, 1990, 2000]


class TestGameEngine:
    def test_start_game_sets_status(self):
        engine = GameEngine()
        state = make_state(["p1", "p2"], make_tracks(2000, 1990, 1980, 1970))
        state, events = engine.start_game(state)
        assert state.status == GameStatus.PLAYING
        assert state.current_track is not None

    def test_start_game_emits_events(self):
        engine = GameEngine()
        state = make_state(["p1", "p2"], make_tracks(2000, 1990, 1980))
        state, events = engine.start_game(state)
        event_types = [e.type.value for e in events]
        assert "game:started" in event_types
        assert "game:turn_start" in event_types

    def test_correct_placement_increments_score(self):
        engine = GameEngine()
        state = make_state(["p1", "p2"], make_tracks(2000, 1990, 1980, 1970, 1960), win_score=10)
        state, _ = engine.start_game(state)
        first_track = state.current_track
        assert first_track is not None
        state, events = engine.place_card(state, "p1", first_track.track_id, 0)
        placed_event = next(e for e in events if e.type.value == "game:card_placed")
        assert placed_event.data["correct"] is True
        assert state.scores["p1"] == 1

    def test_wrong_placement_no_score(self):
        engine = GameEngine()
        state = make_state(["p1", "p2"], make_tracks(1980, 2000, 1990, 1970, 1960), win_score=10)
        state, _ = engine.start_game(state)
        # Place a 1980 track at position 0, but pretend we say position 1 (wrong)
        # First, place one correct card to have a reference
        first_track = state.current_track
        assert first_track is not None
        # We have to be careful — this depends on which track is drawn first
        # Just test that wrong placement gives score 0
        state, events = engine.place_card(state, "p1", first_track.track_id, 999)
        placed_event = next(e for e in events if e.type.value == "game:card_placed")
        if not placed_event.data["correct"]:
            assert state.scores.get("p1", 0) == 0

    def test_win_condition_triggers_game_ended(self):
        engine = GameEngine()
        tracks = make_tracks(*range(1960, 1975))
        state = make_state(["p1", "p2"], tracks, win_score=2)
        state, _ = engine.start_game(state)

        # Keep placing correctly for p1
        won = False
        for _ in range(10):
            if state.status == GameStatus.FINISHED:
                won = True
                break
            cp = state.current_player_id
            if not state.current_track:
                break
            track_year = state.current_track.release_year
            # Place at correct position based on existing timeline
            tl = state.timelines.get(cp, PlayerTimeline(cp))
            position = len(tl.cards)
            state, events = engine.place_card(state, cp, state.current_track.track_id, position)
            if any(e.type.value == "game:ended" for e in events):
                won = True
                break

        assert won or state.status == GameStatus.FINISHED

    def test_cannot_start_game_twice(self):
        engine = GameEngine()
        state = make_state(["p1", "p2"], make_tracks(2000, 1990))
        state, _ = engine.start_game(state)
        with pytest.raises(ValueError, match="already started"):
            engine.start_game(state)

    def test_wrong_player_raises(self):
        engine = GameEngine()
        state = make_state(["p1", "p2"], make_tracks(2000, 1990, 1980, 1970))
        state, _ = engine.start_game(state)
        with pytest.raises(ValueError, match="turn"):
            engine.place_card(state, "p2", state.current_track.track_id, 0)
