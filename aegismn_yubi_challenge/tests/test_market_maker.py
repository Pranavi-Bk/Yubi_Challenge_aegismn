import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from market_maker import AegisMarketMaker, AgentConfig, MarketState
from simulator import run_simulation

class AgentTests(unittest.TestCase):
    def test_quotes_are_non_crossing_and_tick_aligned(self):
        a = AegisMarketMaker()
        s = MarketState(1, 99.98, 100.02, 10, 12, 0.0)
        q = a.make_quote(s)
        self.assertIsNotNone(q.bid); self.assertIsNotNone(q.ask)
        self.assertLess(q.bid, s.bid); self.assertGreater(q.ask, s.ask)
        self.assertAlmostEqual(q.bid / .01, round(q.bid / .01), places=7)
        self.assertAlmostEqual(q.ask / .01, round(q.ask / .01), places=7)

    def test_inventory_limit_blocks_risk_increasing_side(self):
        c = AgentConfig(max_inventory=2)
        a = AegisMarketMaker(c)
        a.on_fill("buy", 100, 2)
        q = a.make_quote(MarketState(1, 99.98, 100.02, 10, 10))
        self.assertIsNone(q.bid)
        self.assertIsNotNone(q.ask)

    def test_fill_cannot_breach_inventory_limit(self):
        a = AegisMarketMaker(AgentConfig(max_inventory=2))
        with self.assertRaises(ValueError): a.on_fill("buy", 100, 3)

    def test_toxic_flow_pause(self):
        a = AegisMarketMaker(AgentConfig(max_toxicity=0.5))
        q = a.make_quote(MarketState(1, 99.98, 100.02, 10, 10, 1.0))
        # First sample's EWMA dampens the signal; repeated toxic samples must pause.
        for t in range(2, 20): q = a.make_quote(MarketState(t, 99.98, 100.02, 10, 10, 1.0))
        self.assertEqual(q.reason, "toxic_flow_pause")
        self.assertIsNone(q.bid); self.assertIsNone(q.ask)

    def test_bad_timestamp_rejected(self):
        a = AegisMarketMaker()
        a.make_quote(MarketState(3, 99.9, 100.1, 5, 5))
        with self.assertRaises(ValueError): a.make_quote(MarketState(3, 99.9, 100.1, 5, 5))

    def test_simulator_reproducible(self):
        x, y = run_simulation(steps=200, seed=9), run_simulation(steps=200, seed=9)
        self.assertAlmostEqual(x.final_pnl, y.final_pnl)
        self.assertEqual(x.fills, y.fills)

if __name__ == "__main__": unittest.main()
