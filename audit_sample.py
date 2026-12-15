"""Audit the fixed Q001 sample, without computing returns."""
import argparse
import json
import os
from pathlib import Path

import duckdb

from src.quant_lab.data.dukascopy import sha, write_json

DATE = "2024-03-05"
DAYS = ("2024-03-04", DATE)


def audit(base):
    run = json.loads((base / f"run-{DATE}-{DATE}.json").read_text())
    if run["status"] != "processed":
        return {"status": "unavailable", "errors": run.get("errors", {})}
    files = []
    for day in DAYS:
        meta = json.loads((base / "manifest" / f"{day}.json").read_text())
        file = base / "bars" / "2024" / f"{day}.parquet"
        if meta["status"] != "paired" or sha(file.read_bytes()) != meta["sha256"]:
            raise ValueError(f"Invalid partition {day}")
        files.append(str(file))
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        db.execute("""
            CREATE TEMP TABLE sample AS SELECT *,
                timestamp_utc + INTERVAL 9 HOUR AS jst
            FROM read_parquet(?)
            WHERE timestamp_utc >= TIMESTAMPTZ '2024-03-05 00:00:00+09'
              AND timestamp_utc <  TIMESTAMPTZ '2024-03-06 00:00:00+09'
        """, [files])
        result = db.execute("""
            SELECT count(*) AS rows, count(DISTINCT timestamp_utc) AS unique_minutes,
              min(timestamp_utc)::VARCHAR AS start_utc, max(timestamp_utc)::VARCHAR AS end_utc,
              count(*) FILTER (WHERE date_trunc('minute',timestamp_utc) != timestamp_utc) AS off_grid,
              count(*) FILTER (WHERE NOT coalesce(
                least(bid_low, ask_low) >= 140 AND greatest(bid_high,ask_high) <= 160
                AND bid_open BETWEEN bid_low AND bid_high AND ask_open BETWEEN ask_low AND ask_high
                AND bid_close BETWEEN bid_low AND bid_high AND ask_close BETWEEN ask_low AND ask_high
                AND symbol='USDJPY' AND source='Dukascopy', false)) AS scale_or_ohlc_errors,
              min(bid_low)::DOUBLE AS bid_low, max(ask_high)::DOUBLE AS ask_high,
              count(*) FILTER (WHERE NOT coalesce(spread_pips >= 0 AND
                  spread_pips = (ask_open-bid_open)*100, false)) AS spread_errors,
              min(spread_pips)::DOUBLE AS min_pips, median(spread_pips)::DOUBLE AS median_pips,
              quantile_cont(spread_pips,0.95)::DOUBLE AS p95_pips, max(spread_pips)::DOUBLE AS max_pips,
              count(*) FILTER (WHERE spread_pips=0) AS zero_spreads
            FROM sample
        """)
        info = dict(zip([col[0] for col in result.description], result.fetchone()))
        info["missing_jst"] = [row[0] for row in db.execute("""
            SELECT strftime(t, '%H:%M') FROM generate_series(
              TIMESTAMPTZ '2024-03-05 00:00:00+00', TIMESTAMPTZ '2024-03-05 23:59:00+00',
              INTERVAL 1 MINUTE) AS slots(t) ANTI JOIN sample ON jst=t ORDER BY t
        """).fetchall()]
        info["fix_0955_jst"] = db.execute("""
            SELECT bid_open::DOUBLE, ask_open::DOUBLE, spread_pips::DOUBLE
            FROM sample WHERE timestamp_utc=TIMESTAMPTZ '2024-03-05 00:55:00+00'
        """).fetchone()
    ok = (info["rows"] == info["unique_minutes"] == 1440 and info["fix_0955_jst"]
          and not any(info[k] for k in ("off_grid", "scale_or_ohlc_errors", "spread_errors",
                                         "missing_jst")) and info["max_pips"] > 0)
    info["status"] = "passed" if ok else "review"
    return info


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["bi5", "json"], default="bi5")
    args = parser.parse_args()
    base = Path("data/processed") / args.format
    result = audit(base)
    write_json(base / f"audit-{DATE}.json", result)
    summary = {k: v for k, v in result.items() if k != "missing_jst"}
    if "missing_jst" in result:
        summary["missing_minutes"] = len(result["missing_jst"])
    message = json.dumps(summary, indent=2)
    print(message)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"## USDJPY M1 · {DATE} JST\n\n```json\n{message}\n```\n")
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
