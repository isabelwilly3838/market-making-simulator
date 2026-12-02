# Market-Making Simulator

How wide should a market maker quote, and what does it cost to trade against people who know more than you?

A small Python simulator of a **market maker** quoting a bid and an ask on the hidden sum of three dice. Dice are revealed one per round, so new information arrives during the game. Two kinds of traders arrive: **informed traders**, who know the true sum, and **noise traders**, who have their own noisy opinion. Everything settles at the true sum.

Standard library only (no installs). Python 3.10+.

## Question

1. Which spread maximises expected P&L, and what does it do to risk?
2. How does the best spread change as more traders are informed (adverse selection)?
3. Does shifting quotes against the inventory ("skew") reduce risk without giving up profit?

## Method

- **Market:** 3 dice, true value 3 to 18. Fair value = revealed dice + 3.5 per unrevealed die (10.5 at the start).
- **Rounds:** one trading round before each reveal (3 rounds), 5 traders per round, 1 unit per trade.
- **Traders:** informed with probability *p* (default 20%): buy if the true sum is above the ask, sell if below the bid. Noise traders: opinion = fair value + Normal(0, 2), and they trade if the opinion is outside the quotes.
- **Market maker:** quotes fair value ± half-spread, minus `skew × inventory`; position limit ±10.
- **P&L decomposition:** P&L = **edge** (how far each trade price was from fair value at that moment, i.e. the spread earned) + **inventory P&L** (what the open position gained or lost as dice were revealed). Losses to informed traders show up in inventory P&L.
- **Monte Carlo:** 5,000 games per setting with a fixed seed, reported with mean, ± 2 standard errors, standard deviation, 5th percentile and P&L / SD.

## Results

Full tables: [`results/results.md`](results/results.md) (CSV files in `results/`).

**1. Spread.** With 20% informed traders, very tight quotes lose money: a half-spread of 0.25 averages **−2.49** per game. The spread earned (+3.40) is wiped out by inventory losses (−5.90). Profit peaks at half-spreads of **1.5 to 2.0** (+5.70 and +5.80). Those two are **statistically tied** (each ± about 0.2), so I would not claim 2.0 is better. Wider than that, too few noise traders trade: at 4.0 only 0.8 trades per game remain.

**2. Adverse selection.** More informed traders means a wider best spread and lower profit:

| Informed traders | Best half-spread | Mean P&L | Tightest quote (0.25) |
|---|---|---|---|
| 0% | 1.5 | +10.20 | +3.34 |
| 10% | 1.5 | +8.00 | +0.55 |
| 20% | 2.0 | +5.80 | −2.49 |
| 30% | 2.0 | +4.28 | −5.29 |
| 50% | 2.5 | +1.48 | −10.82 |

With no informed traders the inventory P&L is about zero (−0.03), which is the expected sanity check, since noise traders are unbiased. A less obvious effect: **wider quotes make the remaining flow more toxic.** At a half-spread of 4.0, 33% of trades are with informed traders against 21% at 0.25, because the wide quote filters out noise traders but not informed ones.

**3. Inventory skew** (half-spread 1.5, 20% informed). Skewing quotes against the position cut the P&L standard deviation from **7.38 to 4.44** and raised the 5th percentile from **−7.0 to 0.0**. Mean P&L also rose slightly (+5.70 to +6.79), so P&L / SD went from 0.77 to 1.53. In this model, managing inventory reduces risk without costing profit.

## Limitations

- A toy market: one asset, a known distribution (fair dice), traders arrive independently, one unit per trade, no competing market makers, no fees or latency.
- Noise traders' opinions are symmetric around fair value; real order flow is not.
- Informed traders know the exact answer; in reality information is partial.
- The parameters (5 traders per round, noise SD 2, position limit 10) are assumptions. The ranking of strategies may change with them.
- Results are from simulation with one seed; the ± 2 SE column shows the sampling uncertainty of each mean.

## Run it

```bash
python3 run_experiments.py               # reproduce results/ (about 3 seconds)
python3 play.py                          # play the market maker yourself
python3 play.py --seed 7 --informed 0.3  # repeatable game, more informed traders
python3 -m unittest discover tests -v    # 15 tests
```

## Files

| File | What it does |
|---|---|
| `mm/game.py` | The dice market and the fair-value formula |
| `mm/strategy.py` | Quotes: fair value ± half-spread, inventory skew, position limits |
| `mm/simulate.py` | Traders, one game, Monte Carlo summary, P&L decomposition |
| `run_experiments.py` | The three experiments; writes `results/` |
| `play.py` | Interactive game: you quote, traders arrive |
| `tests/` | Fair value, quotes, trader logic, P&L accounting, reproducibility |

Built with the help of Claude Code.
