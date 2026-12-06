"""AegisMM: inventory-aware, toxicity-sensitive market-making agent.

The strategy is deliberately deterministic for a given market state. It uses
microprice, EWMA volatility, order-flow imbalance, inventory skew and hard risk
limits to produce two-sided quotes.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import sqrt
from typing import Optional


@dataclass(frozen=True)
class MarketState:
    timestamp: int
    bid: float
    ask: float
    bid_size: float
    ask_size: float
    trade_imbalance: float = 0.0  # signed recent aggressive volume, normalized [-1, 1]
    last_trade_price: Optional[float] = None

    @property
    def mid(self) -> float:
        return (self.bid + self.ask) / 2.0

    @property
    def microprice(self) -> float:
        total = max(self.bid_size + self.ask_size, 1e-12)
        return (self.ask * self.bid_size + self.bid * self.ask_size) / total


@dataclass(frozen=True)
class Quote:
    bid: Optional[float]
    ask: Optional[float]
    reservation_price: float
    half_spread: float
    toxicity: float
    volatility: float
    reason: str = "normal"


@dataclass
class AgentConfig:
    tick_size: float = 0.01
    base_half_spread: float = 0.025
    volatility_multiplier: float = 1.8
    inventory_skew: float = 0.035
    max_inventory: int = 20
    max_order_size: int = 3
    max_toxicity: float = 0.82
    toxicity_spread_multiplier: float = 2.5
    ewma_alpha: float = 0.12
    min_half_spread: float = 0.01
    max_half_spread: float = 0.50
    max_market_width: float = 1.00
    quote_edge_buffer: float = 0.005


class AegisMarketMaker:
    def __init__(self, config: AgentConfig | None = None):
        self.config = config or AgentConfig()
        self.inventory = 0
        self.cash = 0.0
        self._last_mid: Optional[float] = None
        self._variance = 0.0
        self._flow_ewma = 0.0
        self._last_timestamp: Optional[int] = None

    @property
    def volatility(self) -> float:
        return sqrt(max(self._variance, 0.0))

    @property
    def realized_pnl(self) -> float:
        # Mark-to-market is added by mark_to_market(mid).
        return self.cash

    def update(self, state: MarketState) -> None:
        if state.bid <= 0 or state.ask <= 0 or state.ask < state.bid:
            raise ValueError("Invalid market: require 0 < bid <= ask")
        if state.timestamp < 0 or (self._last_timestamp is not None and state.timestamp <= self._last_timestamp):
            raise ValueError("Timestamps must be strictly increasing")
        mid = state.mid
        if self._last_mid is not None and self._last_mid > 0:
            ret = (mid - self._last_mid) / self._last_mid
            self._variance = (1 - self.config.ewma_alpha) * self._variance + self.config.ewma_alpha * ret * ret
        self._last_mid = mid
        self._flow_ewma = 0.7 * self._flow_ewma + 0.3 * max(-1.0, min(1.0, state.trade_imbalance))
        self._last_timestamp = state.timestamp

    def make_quote(self, state: MarketState) -> Quote:
        self.update(state)
        cfg = self.config
        width = state.ask - state.bid
        if width > cfg.max_market_width:
            return Quote(None, None, state.mid, 0.0, abs(self._flow_ewma), self.volatility, "market_too_wide")

        toxicity = min(1.0, 0.65 * abs(self._flow_ewma) + 0.35 * abs(state.trade_imbalance))
        if toxicity >= cfg.max_toxicity:
            return Quote(None, None, state.mid, 0.0, toxicity, self.volatility, "toxic_flow_pause")

        # Microprice incorporates displayed queue pressure; flow adds a bounded directional signal.
        signal = (state.microprice - state.mid) + 0.015 * self._flow_ewma
        # Inventory-positive means long: lower reservation price to encourage selling.
        inv_ratio = self.inventory / max(cfg.max_inventory, 1)
        reservation = state.mid + signal - cfg.inventory_skew * inv_ratio

        vol_component = cfg.volatility_multiplier * self.volatility * state.mid
        toxicity_component = cfg.toxicity_spread_multiplier * toxicity * cfg.base_half_spread
        half = cfg.base_half_spread + vol_component + toxicity_component
        half = min(cfg.max_half_spread, max(cfg.min_half_spread, half))

        bid = reservation - half
        ask = reservation + half
        # Do not cross the current market; require a small edge beyond touch.
        bid = min(bid, state.bid - cfg.quote_edge_buffer)
        ask = max(ask, state.ask + cfg.quote_edge_buffer)
        bid = self._round_down(bid, cfg.tick_size)
        ask = self._round_up(ask, cfg.tick_size)

        # Hard position guard: stop adding risk at the limit, while allowing risk reduction.
        if self.inventory >= cfg.max_inventory:
            bid = None
        if self.inventory <= -cfg.max_inventory:
            ask = None
        return Quote(bid, ask, reservation, half, toxicity, self.volatility)

    def on_fill(self, side: str, price: float, quantity: int) -> None:
        if side not in ("buy", "sell") or price <= 0 or quantity <= 0:
            raise ValueError("Fill must have side buy/sell, positive price and quantity")
        signed = quantity if side == "buy" else -quantity
        if abs(self.inventory + signed) > self.config.max_inventory:
            raise ValueError("Fill rejected: inventory limit would be breached")
        self.inventory += signed
        self.cash -= signed * price

    def mark_to_market(self, mid: float) -> float:
        return self.cash + self.inventory * mid

    @staticmethod
    def _round_down(value: float, tick: float) -> float:
        return int((value + 1e-12) / tick) * tick

    @staticmethod
    def _round_up(value: float, tick: float) -> float:
        return int((value + tick - 1e-12) / tick) * tick
