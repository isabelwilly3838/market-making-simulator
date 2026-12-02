# Results

5,000 simulated games per row, seed 2026. P&L in points of the dice sum. ± 2 SE is roughly a 95% interval for the mean.

## 1. Spread (20% informed traders)

Best mean P&L: **half-spread 2.0**

| setting | mean P&L | ± 2 SE | SD | P&L / SD | 5th pct | edge | inventory P&L | trades | informed share |
|---|---|---|---|---|---|---|---|---|---|
| half-spread 0.25 | -2.49 | 0.27 | 9.45 | -0.26 | -19.5 | +3.40 | -5.90 | 13.6 | 21% |
| half-spread 0.5 | +0.29 | 0.26 | 9.10 | +0.03 | -16.5 | +5.92 | -5.63 | 11.8 | 19% |
| half-spread 1.0 | +3.98 | 0.23 | 8.19 | +0.49 | -10.5 | +9.35 | -5.37 | 9.4 | 21% |
| half-spread 1.5 | +5.70 | 0.21 | 7.38 | +0.77 | -7.0 | +10.29 | -4.59 | 6.9 | 21% |
| half-spread 2.0 | +5.80 | 0.19 | 6.66 | +0.87 | -5.5 | +9.98 | -4.18 | 5.0 | 24% |
| half-spread 2.5 | +5.17 | 0.17 | 5.87 | +0.88 | -4.0 | +7.96 | -2.79 | 3.2 | 21% |
| half-spread 3.0 | +3.95 | 0.14 | 5.10 | +0.77 | -3.0 | +6.28 | -2.32 | 2.1 | 25% |
| half-spread 4.0 | +1.75 | 0.10 | 3.49 | +0.50 | -1.5 | +3.13 | -1.38 | 0.8 | 33% |

## 2. Adverse selection: best half-spread by share of informed traders

- 0% informed: best half-spread **1.5** (mean P&L +10.20); tightest quote h=0.25 makes +3.34
- 10% informed: best half-spread **1.5** (mean P&L +8.00); tightest quote h=0.25 makes +0.55
- 20% informed: best half-spread **2.0** (mean P&L +5.80); tightest quote h=0.25 makes -2.49
- 30% informed: best half-spread **2.0** (mean P&L +4.28); tightest quote h=0.25 makes -5.29
- 50% informed: best half-spread **2.5** (mean P&L +1.48); tightest quote h=0.25 makes -10.82

| setting (at its best spread) | mean P&L | ± 2 SE | SD | P&L / SD | 5th pct | edge | inventory P&L | trades | informed share |
|---|---|---|---|---|---|---|---|---|---|
| 0% informed: best h=1.5 | +10.20 | 0.19 | 6.79 | +1.50 | -0.5 | +10.23 | -0.03 | 6.8 | 0% |
| 10% informed: best h=1.5 | +8.00 | 0.20 | 7.22 | +1.11 | -4.0 | +10.24 | -2.24 | 6.8 | 10% |
| 20% informed: best h=2.0 | +5.80 | 0.19 | 6.66 | +0.87 | -5.5 | +9.98 | -4.18 | 5.0 | 24% |
| 30% informed: best h=2.0 | +4.28 | 0.19 | 6.67 | +0.64 | -7.0 | +10.28 | -6.00 | 5.1 | 35% |
| 50% informed: best h=2.5 | +1.48 | 0.17 | 6.15 | +0.24 | -10.0 | +8.15 | -6.68 | 3.3 | 51% |

## 3. Inventory skew (half-spread 1.5, 20% informed)

| setting | mean P&L | ± 2 SE | SD | P&L / SD | 5th pct | edge | inventory P&L | trades | informed share |
|---|---|---|---|---|---|---|---|---|---|
| skew 0.0 | +5.70 | 0.21 | 7.38 | +0.77 | -7.0 | +10.29 | -4.59 | 6.9 | 21% |
| skew 0.1 | +6.28 | 0.18 | 6.39 | +0.98 | -4.2 | +10.50 | -4.23 | 7.0 | 22% |
| skew 0.25 | +6.72 | 0.15 | 5.32 | +1.26 | -2.0 | +10.10 | -3.38 | 7.0 | 21% |
| skew 0.5 | +6.79 | 0.13 | 4.44 | +1.53 | +0.0 | +9.16 | -2.38 | 7.0 | 18% |

