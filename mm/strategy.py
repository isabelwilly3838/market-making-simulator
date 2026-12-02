"""How the market maker sets its quotes.

Quote = fair value +/- half the spread, shifted by an inventory skew:
if the market maker is long (has bought), it lowers both prices so it is
more likely to sell and less likely to buy more. That keeps risk in check.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    bid: float  # price the market maker pays when a trader sells to it
    ask: float  # price the market maker charges when a trader buys from it

    def __post_init__(self) -> None:
        if self.bid >= self.ask:
            raise ValueError(f"bid {self.bid} must be below ask {self.ask}")

    @property
    def spread(self) -> float:
        return self.ask - self.bid

    @property
    def mid(self) -> float:
        return (self.bid + self.ask) / 2


@dataclass(frozen=True)
class QuotingStrategy:
    half_spread: float = 1.0
    skew_per_unit: float = 0.0  # price shift per unit of inventory
    max_position: int = 10  # stop quoting the side that would exceed this

    def quote(self, fair: float, inventory: int) -> Quote:
        centre = fair - self.skew_per_unit * inventory
        return Quote(bid=centre - self.half_spread, ask=centre + self.half_spread)

    def can_buy(self, inventory: int) -> bool:
        return inventory < self.max_position

    def can_sell(self, inventory: int) -> bool:
        return inventory > -self.max_position
