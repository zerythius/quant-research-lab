"""Phase 3B. Run the test suite first, then replay only the frozen 2020–24 data."""
import argparse
import json
import platform
import subprocess
import sys
import tempfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

import duckdb

from src.quant_lab.backtesting.metrics import coverage, sensitivity, summarize, write
from src.quant_lab.backtesting.replay import replay, timeline
from src.quant_lab.backtesting.snapshot import DATA, PINS, audit, digest, load_clock, ticks, verify
from src.quant_lab.execution.quotes import Costs
from src.quant_lab.strategies.gotobi import schedule

ROOT = Path(__file__).resolve().parent


def run(root, target, costs):
    if target.exists():
        raise FileExistsError("Use a new output directory")
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                   cwd=ROOT, check=True)
    cfg = verify(root)
    orders = list(schedule(cfg))
    actions = timeline(orders)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as stage, duckdb.connect() as db:
        out = Path(stage)/"results"
        out.mkdir()
        present = load_clock(db, root/DATA, actions)
        flags = audit(orders, present, root/"windows.csv")
        write(out/"coverage.csv", coverage(flags))
        trades, excluded = [], []
        for o, start, end, result in replay(actions, ticks(db), costs):
            a, b = flags[o]
            if (start is not None, end is not None) != (a == "valid", b == "valid"):
                raise ValueError("Replay and timestamp audit disagree")
            info = dict(day=o.day, group=o.group, strategy=o.strategy, side=o.side,
                        entry_jst=o.entry.isoformat(), exit_jst=o.exit.isoformat())
            if result is None:
                excluded.append(dict(info, entry_status=a, exit_status=b, opened=int(start is not None)))
            else:
                trades.append(dict(info, **result))
        if len(trades) + len(excluded) != len(orders):
            raise ValueError("Unaccounted orders")
        write(out/"trades.csv", trades)
        write(out/"exclusions.csv", excluded)
        write(out/"summary.csv", summarize(trades))
        write(out/"costs.csv", sensitivity(trades, cfg["extra_cost_pips"]))
        manifest = dict(dataset="v1.0.0", hashes=PINS, python=platform.python_version(),
                        duckdb=duckdb.__version__, start_jst="2020-01-01", end_jst="2024-12-31",
                        baseline_fixed_pips=2, commission_roundtrip_pips=str(costs.commission),
                        financing=None, slippage=None, holdout_accessed=False,
                        valid=Counter(r["group"] for r in trades),
                        excluded=Counter(r["group"] for r in excluded))
        code = [Path(__file__), ROOT/"audit_history.py", ROOT/"src/quant_lab/strategies/gotobi.py",
                ROOT/"src/quant_lab/execution/quotes.py", *sorted((ROOT/"src/quant_lab/backtesting").glob("*.py"))]
        manifest["code_sha256"] = {str(p.relative_to(ROOT)):digest(p) for p in code}
        (out/"manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True)+"\n")
        (out/"SHA256SUMS").write_text("".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir())))
        out.rename(target)
        print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Extracted v1.0.0 directory")
    parser.add_argument("output", type=Path)
    parser.add_argument("--commission-pips", type=Decimal, default=Decimal(0),
                        help="Round-trip commission in pips, default 0 (unknown)")
    args = parser.parse_args()
    run(args.snapshot.resolve(), args.output.resolve(), Costs(args.commission_pips))
