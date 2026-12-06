"""Deterministic event-driven market simulator for strategy validation."""
from __future__ import annotations
import random
from dataclasses import dataclass
from statistics import mean
from typing import Dict, List
from market_maker import AegisMarketMaker, AgentConfig, MarketState


@dataclass
class SimulationResult:
    final_pnl: float
    sharpe: float
    max_drawdown: float
    fills: int
    fill_rate: float
    final_inventory: int
    equity_curve: List[float]


def run_simulation(steps: int = 5000, seed: int = 17, adversarial: bool = True) -> SimulationResult:
    rng = random.Random(seed)
    cfg = AgentConfig()
    agent = AegisMarketMaker(cfg)
    mid, spread = 100.0, 0.04
    equity, returns = [], []
    fills = opportunities = 0
    peak = 0.0
    max_dd = 0.0
    previous_equity = 0.0

    for t in range(steps):
        # Regime changes and informed bursts create non-stationary/toxic flow.
        burst = adversarial and (t % 700 in range(0, 35))
        drift = (0.0008 if burst else 0.0) + rng.gauss(0, 0.00035)
        mid *= (1 + drift)
        imbalance = max(-1.0, min(1.0, rng.gauss(0.65 if burst else 0.0, 0.25)))
        spread = 0.04 + (0.08 if burst else 0.0)
        state = MarketState(t, mid - spread / 2, mid + spread / 2,
                            rng.uniform(5, 30), rng.uniform(5, 30), imbalance)
        quote = agent.make_quote(state)
        opportunities += 2
        if quote.bid is not None and rng.random() < (0.12 if not burst else 0.25):
            # A fill at our bid means the agent buys; cap by remaining long capacity.
            qty = min(rng.randint(1, cfg.max_order_size), cfg.max_inventory - agent.inventory)
            if qty > 0:
                agent.on_fill("buy", quote.bid, qty)
                fills += 1
        if quote.ask is not None and rng.random() < (0.12 if not burst else 0.25):
            # A fill at our ask means the agent sells; cap by remaining short capacity.
            qty = min(rng.randint(1, cfg.max_order_size), cfg.max_inventory + agent.inventory)
            if qty > 0:
                agent.on_fill("sell", quote.ask, qty)
                fills += 1

        current = agent.mark_to_market(mid)
        equity.append(current)
        returns.append(current - previous_equity)
        previous_equity = current
        peak = max(peak, current)
        max_dd = max(max_dd, peak - current)

    avg = mean(returns) if returns else 0.0
    variance = mean([(x - avg) ** 2 for x in returns]) if returns else 0.0
    # Per-step Sharpe-like statistic; no annualization because this is simulated event data.
    sharpe = (avg / variance ** 0.5 * (len(returns) ** 0.5)) if variance > 0 else 0.0
    return SimulationResult(agent.mark_to_market(mid), sharpe, max_dd, fills,
                            fills / opportunities if opportunities else 0.0,
                            agent.inventory, equity)


if __name__ == "__main__":
    for label, toxic in (("baseline", False), ("adversarial", True)):
        r = run_simulation(adversarial=toxic)
        print(f"{label:12s} pnl={r.final_pnl:9.4f} sharpe={r.sharpe:7.3f} "
              f"max_dd={r.max_drawdown:8.4f} fills={r.fills:4d} "
              f"fill_rate={r.fill_rate:.3%} inventory={r.final_inventory}")
