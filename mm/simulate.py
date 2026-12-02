"""Run games: traders arrive, trade against the quotes, the market settles.

Two kinds of traders:
- Informed traders know the true sum. They only trade when the quote is
  wrong in their favour, so every trade with them loses money on average
  (adverse selection).
- Noise traders have their own opinion, fair value plus random noise. They
  trade whenever their opinion is outside the quotes. Trading with them
  earns the spread on average.

The market maker's P&L is split into two parts:
- edge: how far each trade price was from fair value at the time
  (the spread earned)
- inventory P&L: what the open position gained or lost as dice were
  revealed (where informed traders and bad luck show up)
"""

from __future__ import annotations

import random
import statistics
from dataclasses import dataclass

from .game import DiceMarket
from .strategy import QuotingStrategy


@dataclass
class EpisodeResult:
    true_value: int
    pnl: float
    edge: float  # spread captured, measured against fair value at trade time
    inventory_pnl: float  # pnl - edge
    trades: int
    informed_trades: int
    final_inventory: int
    max_abs_inventory: int


@dataclass(frozen=True)
class MarketConfig:
    n_dice: int = 3
    traders_per_round: int = 5
    p_informed: float = 0.2  # share of arriving traders who know the true sum
    noise_sigma: float = 2.0  # how far noise traders' opinions stray from fair value


def _trader_side(
    rng: random.Random,
    informed: bool,
    true_value: int,
    fair: float,
    bid: float,
    ask: float,
    noise_sigma: float,
) -> int:
    """+1 = trader buys from the market maker, -1 = trader sells to it, 0 = no trade."""
    value = true_value if informed else fair + rng.gauss(0.0, noise_sigma)
    if value > ask:
        return 1
    if value < bid:
        return -1
    return 0


def run_episode(
    strategy: QuotingStrategy,
    config: MarketConfig = MarketConfig(),
    rng: random.Random | None = None,
) -> EpisodeResult:
    rng = rng or random.Random()
    market = DiceMarket(n_dice=config.n_dice, rng=rng)
    v = market.true_value

    cash = 0.0
    inventory = 0
    edge = 0.0
    trades = informed_trades = max_abs_inv = 0

    # One trading round before each reveal; after the last die the value is known.
    for _ in range(config.n_dice):
        fair = market.public_fair_value
        for _ in range(config.traders_per_round):
            q = strategy.quote(fair, inventory)
            informed = rng.random() < config.p_informed
            side = _trader_side(rng, informed, v, fair, q.bid, q.ask, config.noise_sigma)
            if side == 1 and strategy.can_sell(inventory):  # trader buys, MM sells at ask
                cash += q.ask
                inventory -= 1
                edge += q.ask - fair
            elif side == -1 and strategy.can_buy(inventory):  # trader sells, MM buys at bid
                cash -= q.bid
                inventory += 1
                edge += fair - q.bid
            else:
                continue
            trades += 1
            informed_trades += informed
            max_abs_inv = max(max_abs_inv, abs(inventory))
        market.reveal_next()

    pnl = cash + inventory * v  # settle the open position at the true sum
    return EpisodeResult(
        true_value=v,
        pnl=pnl,
        edge=edge,
        inventory_pnl=pnl - edge,
        trades=trades,
        informed_trades=informed_trades,
        final_inventory=inventory,
        max_abs_inventory=max_abs_inv,
    )


@dataclass
class Summary:
    episodes: int
    mean_pnl: float
    sd_pnl: float
    se_pnl: float  # standard error of the mean
    p5_pnl: float  # 5th percentile: a bad day
    mean_edge: float
    mean_inventory_pnl: float
    mean_trades: float
    informed_share_of_trades: float
    mean_abs_final_inventory: float

    @property
    def pnl_per_risk(self) -> float:
        """Mean P&L divided by its standard deviation (a Sharpe-style ratio)."""
        return self.mean_pnl / self.sd_pnl if self.sd_pnl else float("nan")


def run_many(
    strategy: QuotingStrategy,
    config: MarketConfig = MarketConfig(),
    episodes: int = 5000,
    seed: int = 0,
) -> Summary:
    """Monte Carlo: play many independent games with a fixed seed."""
    rng = random.Random(seed)
    results = [run_episode(strategy, config, rng) for _ in range(episodes)]
    pnls = sorted(r.pnl for r in results)
    total_trades = sum(r.trades for r in results)
    sd = statistics.stdev(pnls)
    return Summary(
        episodes=episodes,
        mean_pnl=statistics.fmean(pnls),
        sd_pnl=sd,
        se_pnl=sd / episodes**0.5,
        p5_pnl=pnls[int(0.05 * episodes)],
        mean_edge=statistics.fmean(r.edge for r in results),
        mean_inventory_pnl=statistics.fmean(r.inventory_pnl for r in results),
        mean_trades=total_trades / episodes,
        informed_share_of_trades=(
            sum(r.informed_trades for r in results) / total_trades if total_trades else 0.0
        ),
        mean_abs_final_inventory=statistics.fmean(abs(r.final_inventory) for r in results),
    )
