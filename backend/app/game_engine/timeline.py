from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class TimelineCard:
    track_id: str
    release_year: int
    position: int


@dataclass
class PlayerTimeline:
    player_id: str
    cards: list[TimelineCard] = field(default_factory=list)

    def sorted_cards(self) -> list[TimelineCard]:
        return sorted(self.cards, key=lambda c: c.position)

    def validate_placement(self, year: int, position: int, allow_same_year: bool = True) -> bool:
        """
        Validates whether a track with `year` can be placed at `position`.

        Position 0 = leftmost (earliest), position len(cards) = rightmost (latest).
        Returns True if placement is chronologically correct.
        """
        sorted_c = self.sorted_cards()

        # Check left neighbor
        if position > 0:
            left = sorted_c[position - 1]
            if allow_same_year:
                if year < left.release_year:
                    return False
            else:
                if year <= left.release_year:
                    return False

        # Check right neighbor
        if position < len(sorted_c):
            right = sorted_c[position]
            if allow_same_year:
                if year > right.release_year:
                    return False
            else:
                if year >= right.release_year:
                    return False

        return True

    def insert_card(self, card: TimelineCard) -> "PlayerTimeline":
        new_cards = []
        inserted = False
        for existing in self.sorted_cards():
            if not inserted and card.position <= existing.position:
                new_cards.append(card)
                inserted = True
            new_cards.append(existing)
        if not inserted:
            new_cards.append(card)

        # Renormalize positions
        renormalized = [
            TimelineCard(c.track_id, c.release_year, i)
            for i, c in enumerate(new_cards)
        ]
        return PlayerTimeline(player_id=self.player_id, cards=renormalized)

    def count(self) -> int:
        return len(self.cards)
