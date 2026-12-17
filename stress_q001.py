"""Q001 Phase 4B. Exploratory execution shocks only. No search or rule changes."""
import argparse
import csv
import json
import platform
import tempfile
from collections import defaultdict
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path

import duckdb

from src.quant_lab.backtesting.metrics import write
from src.quant_lab.backtesting.replay import replay, timeline
from src.quant_lab.backtesting.snapshot import DATA, PINS, digest, load_clock, status, ticks, verify
from src.quant_lab.execution.quotes import Costs
from src.quant_lab.strategies.gotobi import schedule, FIRST, STOP

ROOT = Path(__file__).resolve().parent
FOCUS = ("A23", "B15", "A03")
OFFSETS = (-10, -5, -2, -1, 1, 2, 5, 10)
SCENARIOS = [(0, 0)] + [pair for t in OFFSETS for pair in ((t, 0), (0, t), (t, t))]
GROUPS = ("gotobi", "control")
GRID = tuple(F(i, 2) for i in range(17))  # additional round-trip pips
LABEL = "exploratory"


def shift(order, start, end):
    changed = replace(order, entry=order.entry + timedelta(minutes=start),
                      exit=order.exit + timedelta(minutes=end))
    if not FIRST <= changed.entry.date() <= changed.exit.date() < STOP:
        raise ValueError("Outside frozen period")
    return changed


def check_phase3b(root):
    checks = ROOT / "reports/Q001/phase-3b/SHA256SUMS"
    if digest(checks) != "15d96ce504f815a8861fb6ae225e6dd9064c8b792c2015ec664a8eb99fad0869":
        raise ValueError("Phase 3B hashes changed")
    for line in checks.read_text().splitlines():
        sha, name = line.split()
        if (root/name).is_symlink() or digest(root/name) != sha:
            raise ValueError(f"Changed Phase 3B input {name}")
    manifest = json.loads((root/"manifest.json").read_text())
    for name, sha in manifest["code_sha256"].items():
        if digest(ROOT/name) != sha:
            raise ValueError(f"Changed baseline module {name}")
    expected = {}
    for name in ("trades", "exclusions"):
        with (root/(name+".csv")).open(newline="") as handle:
            for r in csv.DictReader(handle):
                if r["strategy"] in FOCUS:
                    expected[r["strategy"], r["group"], r["day"]] = r
    return expected


def compare_base(record, o, result, flags):
    if (o.entry.isoformat(), o.exit.isoformat()) != (record["entry_jst"], record["exit_jst"]):
        raise ValueError("Clock changed")
    if result is None:
        if flags != (record["entry_status"], record["exit_status"]):
            raise ValueError("Different exclusion")
    elif any(v != D(record[k]) for k, v in result.items()):
        raise ValueError("Different baseline settlement")


def collect(snapshot, baseline, cfg):
    expected = check_phase3b(baseline)
    orders = [o for o in schedule(cfg) if o.strategy in FOCUS]
    times = sorted({t for o in orders for change in OFFSETS+(0,)
                    for t in (o.entry+timedelta(minutes=change), o.exit+timedelta(minutes=change))})
    with duckdb.connect() as db:
        present = load_clock(db, snapshot/DATA, times)
        quotes = dict(ticks(db))
    if list(quotes) != times:
        raise ValueError("Clock mismatch")
    books, missing = defaultdict(dict), []
    for a, b in SCENARIOS:
        actions = timeline(shift(o, a, b) for o in orders)
        stream = ((t, quotes[t]) for t in actions)
        for o, start, end, r in replay(actions, stream, Costs()):
            flags = status(o.entry, present), status(o.exit, present)
            if (start is not None, end is not None) != tuple(x == "valid" for x in flags):
                raise ValueError("Clock and quote mismatch")
            if a == b == 0:
                compare_base(expected.pop((o.strategy, o.group, str(o.day))), o, r, flags)
            if r is None:
                missing.append(dict(analysis=LABEL, strategy=o.strategy, group=o.group, day=o.day,
                                    entry_min=a, exit_min=b, entry_jst=o.entry.isoformat(),
                                    exit_jst=o.exit.isoformat(), entry_status=flags[0],
                                    exit_status=flags[1], opened=int(start is not None)))
            else:
                books[o.strategy, o.group, a, b][o.day] = r
    if expected or sum(map(len, books.values()))+len(missing) != len(SCENARIOS)*len(orders):
        raise ValueError("Incomplete comparison")
    return books, missing


def rounded(x):
    return round(float(x), 8) if x is not None else None


def average(values):
    if not values:
        raise ValueError("Empty cohort")
    return F(sum(values), len(values)*10)


def tenths(book, days, field):
    values = [book[d][field]*10 for d in days]
    if not all(v == int(v) for v in values):
        raise ValueError("Unexpected pip precision")
    return list(map(int, values))


def stress(values, extra):
    """Values in integer tenths, extra in rational pips. No rounding at break-even."""
    if extra < 0 or not values:
        raise ValueError("Invalid cost or cohort")
    den = extra.denominator
    scaled = [v*den - 10*extra.numerator for v in values]
    gain = sum(v for v in scaled if v > 0)
    loss = gain - sum(scaled)
    equity = peak = dd = 0
    for v in scaled:
        equity += v
        peak = max(peak, equity)
        dd = max(dd, peak-equity)
    return dict(n=len(values), mean=rounded(average(values)-extra),
                sum_pips=rounded(F(gain-loss, 10*den)),
                win_pct=rounded(F(100*sum(v > 0 for v in scaled), len(values))),
                profit_factor=rounded(F(gain, loss)) if loss else None,
                max_drawdown=rounded(F(dd, 10*den)))


def summarize(books):
    timing, costs = [], []
    for s in FOCUS:
        common = {g:set.intersection(*(set(books[s,g,a,b]) for a,b in SCENARIOS)) for g in GROUPS}
        for a, b in SCENARIOS:
            for scope in ("paired", "available", "common"):
                info = dict(analysis=LABEL, strategy=s, entry_min=a, exit_min=b, sample=scope)
                for model, field in (("bid_ask", "quoted_pips"), ("fixed_2", "baseline_pips")):
                    row, samples, changes = dict(info, model=model), [], []
                    for g, prefix in zip(GROUPS, ("g","c")):
                        ref, book = books[s,g,0,0], books[s,g,a,b]
                        dates = book.keys() & ref.keys()
                        if scope == "common":
                            dates = common[g]
                        elif scope == "available":
                            dates = book.keys()
                        days = sorted(dates)
                        values = tenths(book, days, field)
                        original = tenths(ref, sorted(ref) if scope == "available" else days, field)
                        samples.append(values)
                        changes.append(average(values)-average(original))
                        row.update({prefix+"_"+k:v for k,v in stress(values,F(0)).items()})
                        row[prefix+"_ref"] = rounded(average(original))
                        row[prefix+"_change"] = rounded(changes[-1])
                        row[prefix+"_lost"] = len(ref.keys()-book.keys())
                        row[prefix+"_added"] = len(book.keys()-ref.keys())
                    gotobi, control = samples
                    delta = average(gotobi) - average(control)
                    row.update(delta=rounded(delta), delta_change=rounded(changes[0]-changes[1]))
                    timing.append(row)
                    if model != "bid_ask":
                        continue
                    be = average(gotobi)
                    for fee in sorted(set(GRID) | ({be} if be >= 0 else set())):
                        line = dict(info, extra_pips=rounded(fee), at_g_break_even=int(fee == be),
                                    delta=rounded(delta))
                        for prefix, values in zip(("g","c"), samples):
                            line.update({prefix+"_"+k:v for k,v in stress(values,fee).items()})
                        costs.append(line)
    return timing, costs


def run(snapshot, baseline, output):
    if output.exists():
        raise FileExistsError("Use a fresh directory")
    cfg = verify(snapshot)
    books, missing = collect(snapshot, baseline, cfg)
    timing, costs = summarize(books)
    manifest = dict(analysis=LABEL, scope="2020-2024 JST", dataset="v1.0.0", pins=PINS,
                    holdout_accessed=False, strategies=FOCUS, entry_exit_min=SCENARIOS,
                    fixed_cost_pips=2, extra_roundtrip_grid=[float(x) for x in GRID],
                    include_exact_gotobi_break_even=True, python=platform.python_version(),
                    duckdb=duckdb.__version__, code_sha256=digest(Path(__file__)),
                    trades_sha256=digest(baseline/"trades.csv"), valid=sum(map(len,books.values())),
                    exclusions=len(missing))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        out = Path(tmp)/"results"
        out.mkdir()
        write(out/"timing.csv", timing)
        write(out/"costs.csv", costs)
        write(out/"exclusions.csv", missing)
        write(out/"baseline_costs.csv", (r for r in costs if r["sample"]=="paired" and
                                         r["entry_min"] == r["exit_min"] == 0))
        write(out/"paired.csv", (r for r in timing if r["sample"]=="paired" and r["model"]=="bid_ask"))
        (out/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
        (out/"SHA256SUMS").write_text("".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir())))
        out.rename(output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("snapshot","baseline","output"):
        cli.add_argument(arg,type=Path)
    opts = cli.parse_args()
    run(opts.snapshot,opts.baseline,opts.output)
