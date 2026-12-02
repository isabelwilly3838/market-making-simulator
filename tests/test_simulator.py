"""Run with:  python3 -m unittest discover tests -v"""

import random
import unittest

from mm.game import DiceMarket, fair_value
from mm.simulate import MarketConfig, _trader_side, run_episode, run_many
from mm.strategy import Quote, QuotingStrategy


class FairValueTests(unittest.TestCase):
    def test_nothing_revealed(self):
        self.assertEqual(fair_value([], 3), 10.5)

    def test_partly_revealed(self):
        self.assertEqual(fair_value([6], 3), 13.0)
        self.assertEqual(fair_value([1, 2], 3), 6.5)

    def test_all_revealed_is_exact(self):
        self.assertEqual(fair_value([4, 5, 6], 3), 15)

    def test_too_many_revealed(self):
        with self.assertRaises(ValueError):
            fair_value([1, 2, 3, 4], 3)


class MarketTests(unittest.TestCase):
    def test_reveal_order_and_settlement(self):
        m = DiceMarket(n_dice=3, rng=random.Random(1))
        revealed = [m.reveal_next() for _ in range(3)]
        self.assertEqual(revealed, m.dice)
        self.assertEqual(m.public_fair_value, m.true_value)
        with self.assertRaises(RuntimeError):
            m.reveal_next()


class StrategyTests(unittest.TestCase):
    def test_symmetric_quote(self):
        q = QuotingStrategy(half_spread=1.0).quote(10.5, inventory=0)
        self.assertEqual((q.bid, q.ask), (9.5, 11.5))
        self.assertEqual(q.spread, 2.0)

    def test_skew_lowers_prices_when_long(self):
        q = QuotingStrategy(half_spread=1.0, skew_per_unit=0.25).quote(10.5, inventory=4)
        self.assertEqual(q.mid, 9.5)  # long 4 units -> shifted down by 1.0

    def test_crossed_quote_rejected(self):
        with self.assertRaises(ValueError):
            Quote(bid=11, ask=10)

    def test_position_limits(self):
        s = QuotingStrategy(max_position=2)
        self.assertFalse(s.can_buy(2))
        self.assertFalse(s.can_sell(-2))
        self.assertTrue(s.can_buy(1) and s.can_sell(-1))


class TraderTests(unittest.TestCase):
    def test_informed_trader_only_trades_when_quote_is_wrong(self):
        rng = random.Random(0)
        # true value 15: above the ask -> buys; inside the quote -> no trade
        self.assertEqual(_trader_side(rng, True, 15, 10.5, 9.5, 11.5, 2.0), 1)
        self.assertEqual(_trader_side(rng, True, 10, 10.5, 9.5, 11.5, 2.0), 0)
        self.assertEqual(_trader_side(rng, True, 5, 10.5, 9.5, 11.5, 2.0), -1)


class EpisodeTests(unittest.TestCase):
    def test_pnl_splits_into_edge_and_inventory(self):
        r = run_episode(QuotingStrategy(), MarketConfig(), random.Random(3))
        self.assertAlmostEqual(r.edge + r.inventory_pnl, r.pnl)

    def test_edge_is_half_spread_per_trade_without_skew(self):
        r = run_episode(QuotingStrategy(half_spread=1.5), MarketConfig(), random.Random(5))
        self.assertAlmostEqual(r.edge, 1.5 * r.trades)

    def test_no_informed_traders_means_positive_expected_pnl(self):
        s = run_many(QuotingStrategy(half_spread=1.0), MarketConfig(p_informed=0.0), episodes=2000, seed=1)
        self.assertGreater(s.mean_pnl - 3 * s.se_pnl, 0)

    def test_tight_spread_loses_to_informed_traders(self):
        s = run_many(QuotingStrategy(half_spread=0.25), MarketConfig(p_informed=0.5), episodes=2000, seed=1)
        self.assertLess(s.mean_pnl + 3 * s.se_pnl, 0)

    def test_same_seed_same_result(self):
        a = run_many(QuotingStrategy(), episodes=300, seed=42)
        b = run_many(QuotingStrategy(), episodes=300, seed=42)
        self.assertEqual(a.mean_pnl, b.mean_pnl)


if __name__ == "__main__":
    unittest.main()
