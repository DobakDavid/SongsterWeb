"""
Pure stateless game engine.

Receives GameState + PlayerAction, returns (new GameState, list[GameEvent]).
No I/O, no database calls — fully testable in isolation.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from app.game_engine.timeline import PlayerTimeline, TimelineCard


class GameStatus(str, Enum):
    WAITING = "waiting"
    PLAYING = "playing"
    FINISHED = "finished"


class EventType(str, Enum):
    GAME_STARTED = "game:started"
    TURN_START = "game:turn_start"
    CARD_PLACED = "game:card_placed"
    TURN_END = "game:turn_end"
    GAME_ENDED = "game:ended"
    PLAYER_DISCONNECTED = "game:player_disconnected"
    PLAYER_RECONNECTED = "game:player_reconnected"


@dataclass
class GameEvent:
    type: EventType
    data: dict[str, Any]
    target_player_id: str | None = None  # None = broadcast to all


@dataclass
class TrackInfo:
    track_id: str
    release_year: int
    title: str
    artist: str
    album_art_url: str | None
    preview_url: str | None


@dataclass
class GameState:
    session_id: str
    room_id: str
    status: GameStatus
    player_order: list[str]  # player IDs in turn order
    current_player_index: int
    timelines: dict[str, PlayerTimeline]  # player_id -> timeline
    scores: dict[str, int]  # player_id -> score
    win_score: int
    current_track: TrackInfo | None
    track_queue: list[TrackInfo]
    tracks_played: list[str]  # track IDs already used
    allow_same_year: bool
    round_number: int

    @property
    def current_player_id(self) -> str | None:
        if not self.player_order:
            return None
        return self.player_order[self.current_player_index % len(self.player_order)]

    def next_player_index(self) -> int:
        return (self.current_player_index + 1) % len(self.player_order)

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "room_id": self.room_id,
            "status": self.status.value,
            "player_order": self.player_order,
            "current_player_index": self.current_player_index,
            "timelines": {
                pid: [{"track_id": c.track_id, "release_year": c.release_year, "position": c.position} for c in tl.cards]
                for pid, tl in self.timelines.items()
            },
            "scores": self.scores,
            "win_score": self.win_score,
            "current_track": {
                "track_id": self.current_track.track_id,
                "release_year": self.current_track.release_year,
                "title": self.current_track.title,
                "artist": self.current_track.artist,
                "album_art_url": self.current_track.album_art_url,
                "preview_url": self.current_track.preview_url,
            } if self.current_track else None,
            "track_queue": [t.track_id for t in self.track_queue],
            "tracks_played": self.tracks_played,
            "allow_same_year": self.allow_same_year,
            "round_number": self.round_number,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GameState":
        timelines = {
            pid: PlayerTimeline(
                player_id=pid,
                cards=[TimelineCard(**c) for c in cards],
            )
            for pid, cards in data["timelines"].items()
        }
        return cls(
            session_id=data["session_id"],
            room_id=data["room_id"],
            status=GameStatus(data["status"]),
            player_order=data["player_order"],
            current_player_index=data["current_player_index"],
            timelines=timelines,
            scores=data["scores"],
            win_score=data["win_score"],
            current_track=TrackInfo(**data["current_track"]) if data.get("current_track") else None,
            track_queue=[],  # Rebuilt from DB, not cached in Redis long-term
            tracks_played=data.get("tracks_played", []),
            allow_same_year=data.get("allow_same_year", True),
            round_number=data.get("round_number", 1),
        )


class GameEngine:
    """Pure game logic. Instantiate per-operation, not per-request."""

    def start_game(self, state: GameState) -> tuple[GameState, list[GameEvent]]:
        if state.status != GameStatus.WAITING:
            raise ValueError("Game already started")
        if not state.track_queue:
            raise ValueError("No tracks available")

        state.status = GameStatus.PLAYING
        state.current_track = state.track_queue.pop(0)
        state.tracks_played.append(state.current_track.track_id)

        events = [
            GameEvent(
                type=EventType.GAME_STARTED,
                data={"state": state.to_dict()},
            ),
            self._make_turn_start_event(state),
        ]
        return state, events

    def place_card(
        self,
        state: GameState,
        player_id: str,
        track_id: str,
        position: int,
    ) -> tuple[GameState, list[GameEvent]]:
        if state.status != GameStatus.PLAYING:
            raise ValueError("Game is not in progress")
        if state.current_player_id != player_id:
            raise ValueError(f"Not {player_id}'s turn")
        if not state.current_track or state.current_track.track_id != track_id:
            raise ValueError("Track mismatch")

        timeline = state.timelines.setdefault(
            player_id, PlayerTimeline(player_id=player_id)
        )

        correct = timeline.validate_placement(
            state.current_track.release_year,
            position,
            state.allow_same_year,
        )

        events: list[GameEvent] = []
        winner_id: str | None = None

        if correct:
            new_card = TimelineCard(
                track_id=track_id,
                release_year=state.current_track.release_year,
                position=position,
            )
            state.timelines[player_id] = timeline.insert_card(new_card)
            state.scores[player_id] = state.scores.get(player_id, 0) + 1

            if state.scores[player_id] >= state.win_score:
                winner_id = player_id

        events.append(GameEvent(
            type=EventType.CARD_PLACED,
            data={
                "player_id": player_id,
                "track_id": track_id,
                "position": position,
                "correct": correct,
                "correct_year": state.current_track.release_year,
                "scores": state.scores,
                "timeline": [
                    {"track_id": c.track_id, "release_year": c.release_year, "position": c.position}
                    for c in state.timelines.get(player_id, PlayerTimeline(player_id)).sorted_cards()
                ],
            },
        ))

        if winner_id:
            state.status = GameStatus.FINISHED
            events.append(GameEvent(
                type=EventType.GAME_ENDED,
                data={
                    "winner_id": winner_id,
                    "scores": state.scores,
                    "round_number": state.round_number,
                },
            ))
        else:
            # Advance turn
            state.current_player_index = state.next_player_index()
            state.round_number += 1

            if state.track_queue:
                state.current_track = state.track_queue.pop(0)
                state.tracks_played.append(state.current_track.track_id)
                events.append(self._make_turn_start_event(state))
            else:
                # No more tracks — game ends with current leader winning
                if state.scores:
                    max_score = max(state.scores.values())
                    leaders = [p for p, s in state.scores.items() if s == max_score]
                    winner_id = leaders[0]
                state.status = GameStatus.FINISHED
                events.append(GameEvent(
                    type=EventType.GAME_ENDED,
                    data={
                        "winner_id": winner_id,
                        "scores": state.scores,
                        "round_number": state.round_number,
                        "reason": "no_more_tracks",
                    },
                ))

        return state, events

    def _make_turn_start_event(self, state: GameState) -> GameEvent:
        track = state.current_track
        current_player_id = state.current_player_id

        # Send full track info to the current player, metadata only to others
        return GameEvent(
            type=EventType.TURN_START,
            data={
                "current_player_id": current_player_id,
                "round_number": state.round_number,
                "track": {
                    "track_id": track.track_id if track else None,
                    "title": track.title if track else None,
                    "artist": track.artist if track else None,
                    "album_art_url": track.album_art_url if track else None,
                    "preview_url": track.preview_url if track else None,
                } if track else None,
            },
        )

    def handle_disconnect(self, state: GameState, player_id: str) -> tuple[GameState, list[GameEvent]]:
        events = [GameEvent(
            type=EventType.PLAYER_DISCONNECTED,
            data={"player_id": player_id},
        )]
        # If the disconnected player was the current player, auto-skip their turn
        if state.current_player_id == player_id and state.status == GameStatus.PLAYING:
            state.current_player_index = state.next_player_index()
            state.round_number += 1
            if state.track_queue:
                state.current_track = state.track_queue.pop(0)
                state.tracks_played.append(state.current_track.track_id)
                events.append(self._make_turn_start_event(state))
        return state, events
