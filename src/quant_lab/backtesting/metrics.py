"""Descriptive statistics only. No pooling of time variants."""
import csv
from collections import defaultdict
from decimal import Decimal as D
from statistics import median


def write(path, rows):
    rows = iter(rows)
    first = next(rows)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(first), lineterminator="\n")
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(rows)


def mean(values):
    return round(sum(values, D(0)) / len(values), 6) if values else None


def metrics(values):
    n = len(values)
    gain = sum((x for x in values if x > 0), D(0))
    loss = -sum((x for x in values if x < 0), D(0))
    peak = equity = dd = D(0)
    streak = worst = 0
    for value in values:
        equity += value
        peak = max(peak, equity)
        dd = max(dd, peak - equity)
        streak = streak + 1 if value < 0 else 0
        worst = max(streak, worst)
    return dict(n=n, mean_pips=mean(values), median_pips=median(values) if n else None,
                win_pct=mean([D(100) * (v > 0) for v in values]),
                sum_pips=equity, profit_factor=round(gain/loss, 6) if loss else None,
                max_drawdown_pips=dd, max_losing_streak=worst,
                mean_without_best=mean(sorted(values)[:-1]),
                mean_without_worst=mean(sorted(values)[1:]))


def summarize(trades):
    groups = defaultdict(list)
    for r in sorted(trades, key=lambda t: t["day"]):
        y = r["day"].year
        for period in ("2020-2024", "2020-2021" if y < 2022 else "2022-2024", str(y)):
            groups[period, r["strategy"], r["group"]].append(r)
    for (period, variant, group), rows in sorted(groups.items()):
        for model in ("baseline", "net"):
            yield dict(period=period, strategy=variant, group=group, model=model,
                       mean_quote_spread_pips=mean([r["spread_pips"] for r in rows]),
                       **metrics([r[model+"_pips"] for r in rows]))


def sensitivity(trades, extras):
    groups = defaultdict(list)
    for r in trades:
        groups[r["strategy"], r["group"]].append(r["net_pips"])
    for (variant, group), values in sorted(groups.items()):
        for extra in extras:
            yield dict(strategy=variant, group=group, extra_pips=extra,
                       **metrics([v-extra for v in values]))


def coverage(flags):
    counts = defaultdict(lambda: dict(planned=0, valid=0, closed=0, zero_volume=0))
    for o, pair in flags.items():
        reason = "valid" if pair == ("valid", "valid") else (
            "closed" if "closed" in pair else "zero_volume")
        for dimension, value in (("all", "all"), ("weekday", o.day.isoweekday()),
                                 ("year", o.day.year), ("month", str(o.day)[:7])):
            bucket = counts[dimension, value, o.group, o.strategy]
            bucket["planned"] += 1
            bucket[reason] += 1
    for (dimension, value, group, variant), bucket in sorted(counts.items()):
        yield dict(dimension=dimension, value=value, group=group, strategy=variant, **bucket)
