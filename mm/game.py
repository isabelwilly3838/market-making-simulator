"""The market: a hidden sum of dice that is revealed one die at a time.

Why dice? The fair value can be computed exactly at every point, so any
profit or loss can be explained: either the quotes earned the spread, or
traders who knew more than the market maker picked them off.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

DIE_MEAN = 3.5  # expected value of one fair six-sided die


def fair_value(revealed: list[int], n_dice: int) -> float:
    """Expected final sum given the dice revealed so far.

    Each unrevealed die is worth its expectation, 3.5.
    Example: 3 dice, revealed [6] -> 6 + 2 * 3.5 = 13.0
    """
    if len(revealed) > n_dice:
        raise ValueError("more dice revealed than exist")
    return sum(revealed) + (n_dice - len(revealed)) * DIE_MEAN


@dataclass
class DiceMarket:
    """One game: roll the dice at the start, reveal them one by one."""

    n_dice: int = 3
    rng: random.Random = field(default_factory=random.Random)
    dice: list[int] = field(init=False)
    revealed: list[int] = field(init=False, default_factory=list)

    def __post_init__(self) -> None:
        self.dice = [self.rng.randint(1, 6) for _ in range(self.n_dice)]

    @property
    def true_value(self) -> int:
        """The settlement price. Hidden from the market maker."""
        return sum(self.dice)

    @property
    def public_fair_value(self) -> float:
        """What anyone who only sees the revealed dice should expect."""
        return fair_value(self.revealed, self.n_dice)

    def reveal_next(self) -> int:
        """Reveal the next die (new information arrives)."""
        if len(self.revealed) >= self.n_dice:
            raise RuntimeError("all dice already revealed")
        die = self.dice[len(self.revealed)]
        self.revealed.append(die)
        return die
