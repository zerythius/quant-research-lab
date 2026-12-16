"""Replay scheduled orders in time order without using future eligibility at entry."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime

from ..execution.quotes import settle


@dataclass(frozen=True)
class Order:
    day: date
    group: str
    strategy: str
    side: str
    entry: datetime
    exit: datetime

    def __post_init__(self):
        if any(t.utcoffset() is None or t.second or t.microsecond for t in (self.entry, self.exit)):
            raise ValueError("Expected timezone-aware minute opens")
        if self.entry >= self.exit or self.side not in ("long", "short"):
            raise ValueError("Invalid order")


def timeline(orders):
    actions = defaultdict(list)
    seen = set()
    for order in orders:
        key = order.day, order.strategy
        if key in seen:
            raise ValueError("Duplicate order")
        seen.add(key)
        actions[order.entry].append(order)
        actions[order.exit].append(order)
    return dict(sorted(actions.items()))


def replay(actions, ticks, costs):
    """Ticks contain exactly one (time, Quote or None) per scheduled minute.

    An entry is recorded even if its eventual exit cannot be observed. Such
    trades are censored at exit, with no synthetic liquidation or P&L.
    """
    opened = {}
    for (now, orders), (timestamp, quote) in zip(actions.items(), ticks, strict=True):
        if timestamp != now:
            raise ValueError("Quote clock mismatch")
        for order in orders:
            if now == order.entry:
                opened[order] = quote
            else:
                start = opened.pop(order)
                result = None
                if start is not None and quote is not None:
                    result = settle(order.side, start, quote, costs)
                yield order, start, quote, result
    if opened:
        raise ValueError("Unresolved orders")
