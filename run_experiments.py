"""Three experiments, 5,000 simulated games each setting (fixed seed).

1. Spread: how wide should the quotes be?
2. Adverse selection: how does the best spread change as more traders are informed?
3. Inventory skew: does shifting quotes against the position reduce risk?

Run:  python3 run_experiments.py
Writes results/results.md and one CSV per experiment.
"""

from __future__ import annotations

import csv
from pathlib import Path

from mm.simulate import MarketConfig, Summary, run_many
from mm.strategy import QuotingStrategy

EPISODES = 5000
SEED = 2026
OUT = Path(__file__).parent / "results"

COLUMNS = [
    ("mean P&L", lambda s: f"{s.mean_pnl:+.2f}"),
    ("± 2 SE", lambda s: f"{2 * s.se_pnl:.2f}"),
    ("SD", lambda s: f"{s.sd_pnl:.2f}"),
    ("P&L / SD", lambda s: f"{s.pnl_per_risk:+.2f}"),
    ("5th pct", lambda s: f"{s.p5_pnl:+.1f}"),
    ("edge", lambda s: f"{s.mean_edge:+.2f}"),
    ("inventory P&L", lambda s: f"{s.mean_inventory_pnl:+.2f}"),
    ("trades", lambda s: f"{s.mean_trades:.1f}"),
    ("informed share", lambda s: f"{s.informed_share_of_trades:.0%}"),
]


def table(label: str, rows: list[tuple[str, Summary]]) -> str:
    head = "| " + label + " | " + " | ".join(c for c, _ in COLUMNS) + " |"
    sep = "|" + "---|" * (len(COLUMNS) + 1)
    body = ["| " + k + " | " + " | ".join(f(s) for _, f in COLUMNS) + " |" for k, s in rows]
    return "\n".join([head, sep, *body])


def write_csv(name: str, label: str, rows: list[tuple[str, Summary]]) -> None:
    with open(OUT / f"{name}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([label, "mean_pnl", "se_pnl", "sd_pnl", "p5_pnl", "mean_edge",
                    "mean_inventory_pnl", "mean_trades", "informed_share_of_trades"])
        for k, s in rows:
            w.writerow([k, round(s.mean_pnl, 4), round(s.se_pnl, 4), round(s.sd_pnl, 4), s.p5_pnl,
                        round(s.mean_edge, 4), round(s.mean_inventory_pnl, 4),
                        round(s.mean_trades, 3), round(s.informed_share_of_trades, 4)])


def best(rows: list[tuple[str, Summary]]) -> str:
    return max(rows, key=lambda r: r[1].mean_pnl)[0]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    spreads = [0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]
    parts = [f"# Results\n\n{EPISODES:,} simulated games per row, seed {SEED}. "
             "P&L in points of the dice sum. ± 2 SE is roughly a 95% interval for the mean.\n"]

    # 1. Spread sweep at the default market (20% informed)
    base = MarketConfig()
    rows1 = [(f"half-spread {h}", run_many(QuotingStrategy(half_spread=h), base, EPISODES, SEED))
             for h in spreads]
    write_csv("1_spread", "half_spread", rows1)
    parts += [f"## 1. Spread (20% informed traders)\n\nBest mean P&L: **{best(rows1)}**\n",
              table("setting", rows1), ""]

    # 2. Adverse selection: best spread for each share of informed traders
    parts.append("## 2. Adverse selection: best half-spread by share of informed traders\n")
    rows2 = []
    for p in [0.0, 0.1, 0.2, 0.3, 0.5]:
        cfg = MarketConfig(p_informed=p)
        sweep = [(h, run_many(QuotingStrategy(half_spread=h), cfg, EPISODES, SEED)) for h in spreads]
        h_best, s_best = max(sweep, key=lambda r: r[1].mean_pnl)
        tight = sweep[0][1]
        rows2.append((f"{p:.0%} informed: best h={h_best}", s_best))
        parts.append(f"- {p:.0%} informed: best half-spread **{h_best}** "
                     f"(mean P&L {s_best.mean_pnl:+.2f}); tightest quote h=0.25 makes {tight.mean_pnl:+.2f}")
    write_csv("2_adverse_selection", "setting", rows2)
    parts += ["", table("setting (at its best spread)", rows2), ""]

    # 3. Inventory skew at a fixed spread
    rows3 = [(f"skew {k}", run_many(QuotingStrategy(half_spread=1.5, skew_per_unit=k), base, EPISODES, SEED))
             for k in [0.0, 0.1, 0.25, 0.5]]
    write_csv("3_inventory_skew", "skew_per_unit", rows3)
    parts += ["## 3. Inventory skew (half-spread 1.5, 20% informed)\n", table("setting", rows3), ""]

    (OUT / "results.md").write_text("\n".join(parts) + "\n")
    print("\n".join(parts))


if __name__ == "__main__":
    main()
