"""Paired open quotes. All prices in JPY per USD, costs in round-trip pips."""
from dataclasses import dataclass
from decimal import Decimal as D

PIP = D("0.01")


@dataclass(frozen=True)
class Quote:
    bid: D
    ask: D

    def __post_init__(self):
        if not all(x.is_finite() for x in (self.bid, self.ask)) or not 0 < self.bid <= self.ask:
            raise ValueError("Invalid open quote")


@dataclass(frozen=True)
class Costs:
    commission: D = D(0)

    def __post_init__(self):
        if not self.commission.is_finite() or self.commission < 0:
            raise ValueError("Commission must be finite and nonnegative")


def settle(side, entry, exit_quote, costs):
    if side == "long":
        gross = (exit_quote.bid - entry.bid) / PIP
        buy, sell = entry.ask, exit_quote.bid
        start, end = buy, sell
    elif side == "short":
        gross = (entry.bid - exit_quote.bid) / PIP
        buy, sell = exit_quote.ask, entry.bid
        start, end = sell, buy
    else:
        raise ValueError("Unknown side")
    quoted = (sell - buy) / PIP
    # Relative to the bid-to-bid reference the ask is paid on the buy leg only.
    return dict(entry_fill=start, exit_fill=end, bid_move_pips=gross,
                baseline_pips=gross - D(2), spread_pips=gross - quoted,
                quoted_pips=quoted, commission_pips=costs.commission,
                net_pips=quoted - costs.commission)
