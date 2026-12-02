"""Play the market maker yourself.

You see the revealed dice, type a bid and an ask, and traders arrive.
Practice for trading interviews: estimate fair value fast, pick a spread,
and manage your inventory as new information comes in.

Run:  python3 play.py            (random game)
      python3 play.py --seed 7   (repeatable game)
"""

from __future__ import annotations

import argparse
import random

from mm.game import DiceMarket
from mm.simulate import MarketConfig, _trader_side


def ask_quote(prompt: str) -> tuple[float, float]:
    while True:
        raw = input(prompt).strip().replace(",", " ").split()
        try:
            bid, ask = float(raw[0]), float(raw[1])
        except (ValueError, IndexError):
            print("  Type two numbers, e.g.  9.5 11.5")
            continue
        if bid >= ask:
            print("  Your bid must be below your ask.")
            continue
        return bid, ask


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--informed", type=float, default=0.2, help="share of informed traders")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    config = MarketConfig(p_informed=args.informed)
    market = DiceMarket(n_dice=config.n_dice, rng=rng)
    v = market.true_value

    cash, inventory = 0.0, 0
    print(f"\nMarket: the sum of {config.n_dice} hidden dice. Settles at the true sum.")
    print(f"{config.traders_per_round} traders per round; about {config.p_informed:.0%} know the answer.\n")

    for rnd in range(1, config.n_dice + 1):
        print(f"--- Round {rnd} | revealed: {market.revealed or 'none'} | inventory: {inventory:+d}")
        bid, ask = ask_quote("  Your bid and ask: ")
        for _ in range(config.traders_per_round):
            informed = rng.random() < config.p_informed
            fair = market.public_fair_value
            side = _trader_side(rng, informed, v, fair, bid, ask, config.noise_sigma)
            if side == 1:
                cash += ask
                inventory -= 1
                print(f"    A trader BUYS from you at {ask}")
            elif side == -1:
                cash -= bid
                inventory += 1
                print(f"    A trader SELLS to you at {bid}")
        die = market.reveal_next()
        print(f"  Revealed die: {die}\n")

    pnl = cash + inventory * v
    print(f"Dice were {market.dice}, true sum {v}.")
    print(f"Final inventory {inventory:+d} settled at {v}. Your P&L: {pnl:+.2f}")
    print(f"(Fair value before any dice was {3.5 * config.n_dice}.)")


if __name__ == "__main__":
    main()
