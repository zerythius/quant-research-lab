"""Phase 4. Validate the pinned Phase 3B fixed-cost baseline, in sample only."""
import argparse
import csv
import json
import platform
import tempfile
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

import numpy as np

from src.quant_lab.backtesting.metrics import write
from src.quant_lab.backtesting.snapshot import PINS, STUDY, digest, verify
from src.quant_lab.statistics.resampling import bootstrap, circular_months, holm, permutation

ROOT = Path(__file__).resolve().parent
PRIMARY = ("A23", "B15")
FOCUS = PRIMARY + ("A03",)
CHECKS = ROOT / "reports/Q001/phase-3b/SHA256SUMS"
PROTOCOL = STUDY/"PROTOCOL.md"
EXTREME = date(2022, 12, 20)


def read_sample(root):
    if digest(CHECKS) != "15d96ce504f815a8861fb6ae225e6dd9064c8b792c2015ec664a8eb99fad0869":
        raise ValueError("Phase 3B hashes changed")
    for line in CHECKS.read_text().splitlines():
        h, name = line.split()
        if (root/name).is_symlink() or digest(root/name) != h:
            raise ValueError(f"Unexpected Phase 3B input: {name}")
    rows, seen = defaultdict(list), set()
    with (root/"trades.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            s, d, group = r["strategy"], date.fromisoformat(r["day"]), r["group"]
            value = Decimal(r["baseline_pips"]) * 10
            if (not 2020 <= d.year <= 2024 or group not in ("gotobi", "control")
                    or (s,d) in seen or int(value) != value):
                raise ValueError("Invalid in-sample observation")
            rows[s].append((d, group=="gotobi", int(value)))
            seen.add((s,d))
    if len(rows) != 24 or len(seen) != 27493 or (EXTREME,True,4336) not in rows["B15"]:
        raise ValueError("Incomplete baseline")
    return {s:sorted(r) for s,r in rows.items()}


def family(results, alpha):
    adj = holm({(s,h):results[s][h+"_p"] for s in PRIMARY for h in ("delta", "gotobi")})
    for s, r in results.items():
        for h in ("delta","gotobi"):
            r[h+"_holm"] = adj.get((s,h))
        r["supported"] = (int(all(r[h] > 0 and adj[s,h] < alpha for h in ("delta", "gotobi")))
                          if s in PRIMARY else None)


def validate(snapshot, baseline, target):
    if target.exists():
        raise FileExistsError("Use a new directory")
    if digest(PROTOCOL) != "8056bee1cacd63583b8609ab15b44ac453d24c32567dc9eccaf3abb2a4fe8215":
        raise ValueError("Protocol changed")
    cfg = verify(snapshot)["inference"]
    data = read_sample(baseline)
    seed, draws, size = cfg["seed"], cfg["resamples"], cfg["block_months"]
    alpha = float(cfg["alpha"])
    full = circular_months(60, size, draws, seed)
    results, strata, series = {}, [], {}
    for s in sorted(data):
        stats, samples = bootstrap(data[s], 2020, full)
        perm, cells, placebo = permutation(data[s], draws, seed)
        results[s] = dict(strategy=s, **stats, **perm)
        strata.extend(dict(strategy=s, **c) for c in cells)
        if s in FOCUS:
            series.update({s+"_"+k:v for k,v in dict(samples, placebo=placebo).items()})
    family(results, alpha)
    periods, influence, jackknife = [], [], []
    for start,end in [(2020,2021),(2022,2024)] + [(y,y) for y in range(2020,2025)]:
        idx = circular_months(12*(end-start+1), size, draws, seed)
        for s in FOCUS:
            rows = [r for r in data[s] if start <= r[0].year <= end]
            stats,_ = bootstrap(rows, start, idx)
            periods.append(dict(first_year=start,last_year=end,strategy=s,**stats))
    for s in FOCUS:
        rows = data[s]
        g = [r for r in rows if r[1]]
        for case, item in (("drop_best", max(g,key=lambda r:r[2])),
                           ("drop_worst", min(g,key=lambda r:r[2]))):
            reduced = [r for r in rows if r != item]
            stats,_ = bootstrap(reduced, 2020, full)
            perm,_,_ = permutation(reduced, draws, seed)
            if case == "drop_best" and s == "B15" and item[0] != EXTREME:
                raise ValueError("Unexpected extreme")
            # Sensitivity only. Change this one strategy, leave the other primary intact.
            alternative = {k:v.copy() for k,v in results.items()}
            alternative[s].update(stats)
            family(alternative, alpha)
            influence.append(dict(case=case, day=item[0], removed_pips=item[2]/10,
                                  **alternative[s]))
            influence[-1].update(perm)
        for y in range(2020,2025):
            event = [v for d,e,v in rows if d.year != y and e]
            control = [v for d,e,v in rows if d.year != y and not e]
            mg, mc = sum(event)/(10*len(event)), sum(control)/(10*len(control))
            jackknife.append(dict(strategy=s, excluded_year=y, n_g=len(event), n_c=len(control),
                                  gotobi=mg, control=mc, delta=mg-mc))
    manifest = dict(scope="2020-2024 JST", holdout_accessed=False, dataset="v1.0.0",
                    baseline="baseline_pips", fixed_cost_pips=2, inputs=PINS,
                    protocol_sha256=digest(PROTOCOL), phase3b_checksums_sha256=digest(CHECKS),
                    trades_sha256=digest(baseline/"trades.csv"), primary=PRIMARY, alpha=alpha,
                    engine_sha256=digest(Path(__file__)),
                    resampling_sha256=digest(ROOT/"src/quant_lab/statistics/resampling.py"),
                    seed=seed, draws=draws, months=60, block_months=size,
                    rng="PCG64", numpy=np.__version__, python=platform.python_version())
    target.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        out = Path(tmp)/"validation"
        out.mkdir()
        write(out/"tests.csv",results.values())
        write(out/"subperiods.csv",periods)
        write(out/"outliers.csv",influence)
        write(out/"leave_year_out.csv",jackknife)
        write(out/"strata.csv",strata)
        write(out/"replications.csv",(dict(draw=i+1, **{k:v[i] for k,v in series.items()})
                                      for i in range(draws)))
        (out/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
        (out/"SHA256SUMS").write_text("".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir())))
        out.rename(target)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("snapshot", "baseline", "output"):
        cli.add_argument(arg, type=Path)
    args = cli.parse_args()
    validate(args.snapshot, args.baseline, args.output)
