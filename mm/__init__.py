"""Market-making simulator on a dice-sum market.

A market maker quotes a bid and an ask on the hidden sum of three dice.
Dice are revealed one per round (new information arrives), traders arrive
and trade against the quotes, and everything settles at the true sum.
"""

from .game import DiceMarket, fair_value
from .strategy import Quote, QuotingStrategy
from .simulate import EpisodeResult, run_episode, run_many

__all__ = [
    "DiceMarket",
    "fair_value",
    "Quote",
    "QuotingStrategy",
    "EpisodeResult",
    "run_episode",
    "run_many",
]
