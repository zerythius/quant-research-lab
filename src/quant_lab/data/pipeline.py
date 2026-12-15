"""Fetch and audit daily USDJPY data without computing returns."""
import argparse
import json
import lzma
import sys
from datetime import UTC, date, datetime, timedelta, timezone
from http.client import HTTPException
from pathlib import Path

import duckdb

from .dukascopy import AccessError, DailyConnection, acquire, sha, write_json

JST = timezone(timedelta(hours=9))
FIRST = date(2019, 12, 31)
CAP = date(2026, 12, 31)
DAY = timedelta(days=1)
FIELDS = [f"{side}_{part}" for side in ("bid", "ask") for part in ("open", "high", "low", "close")]


def cutoff(now):
    # A complete UTC archive must be available even for the final partial JST day.
    return min(CAP, now.astimezone(UTC).date() - DAY)


def pair(bid, ask):
    rows, rejects = [], {}
    for sec in sorted(bid.keys() | ask.keys()):
        if sec not in bid or sec not in ask:
            rejects[sec] = "missing_bid" if sec not in bid else "missing_ask"
        elif ask[sec][0] < bid[sec][0]:
            rejects[sec] = "crossed_open"
        else:
            rows.append([sec, *bid[sec], *ask[sec]])
    return rows, rejects


def export(db, day, rows, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".part")
    price_sql = ", ".join(f"CAST({k}/1000 AS DECIMAL(12,3)) AS {k}" for k in FIELDS)
    columns = ", ".join(f"unnest(?::BIGINT[]) AS {k}" for k in ["sec", *FIELDS])
    # Decode a complete UTC day in one vectorized query.
    sql = f"""
        CREATE OR REPLACE TEMP TABLE daily AS
          SELECT 'Dukascopy' AS source, 'USDJPY' AS symbol,
                 TIMESTAMPTZ '{day} 00:00:00+00' + sec * INTERVAL 1 SECOND AS timestamp_utc,
                 {price_sql},
                 CAST((ask_open-bid_open)/10 AS DECIMAL(10,1)) AS spread_pips
          FROM (SELECT {columns})
          ORDER BY sec
    """
    try:
        db.execute(sql, [list(col) for col in zip(*rows)])
        db.table("daily").write_parquet(str(tmp), compression="zstd")
        tmp.replace(out)
    finally:
        tmp.unlink(missing_ok=True)


def process(db, args, day, base):
    label = day.isoformat()
    out = base / "bars" / str(day.year) / f"{label}.parquet"
    marker = base / "manifest" / f"{label}.json"
    if marker.exists() and out.exists() and not args.rebuild:
        old = json.loads(marker.read_text())
        if old.get("status") == "paired" and sha(out.read_bytes()) == old["sha256"]:
            if all((args.root / m["raw"]).is_file() and
                   sha((args.root / m["raw"]).read_bytes()) == m["sha256"]
                   for m in old["inputs"].values()):
                return old
    out.unlink(missing_ok=True)
    marker.unlink(missing_ok=True)
    info = {"day_utc": label, "inputs": {}, "format": args.format, "rows": 0}
    if day.weekday() == 5:
        info["status"] = "scheduled_saturday"
    else:
        bars, bad = {}, {}
        for side in ("BID", "ASK"):
            bars[side], bad[side], info["inputs"][side] = acquire(args.root, day, side, args)
        rows, bad["pair"] = pair(bars["BID"], bars["ASK"])
        info.update(rows=len(rows), rejected=bad, unpaired_or_absent=1440-len(rows))
        if not rows:
            raise ValueError("no paired observations")
        export(db, day, rows, out)
        info.update(status="paired", sha256=sha(out.read_bytes()),
                    first_second=rows[0][0], last_second=rows[-1][0])
    write_json(marker, info)
    return info


def run(args):
    base = args.root / "processed" / args.format
    report = base / f"run-{args.start}-{args.end}.json"
    audit = {"start_jst": str(args.start), "end_jst": str(args.end), "status": "running",
             "started_utc": datetime.now(UTC).isoformat(), "days": {}, "errors": {}}
    write_json(report, audit)
    day = args.start - DAY
    failed = 0
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        while day <= args.end:
            try:
                result = process(db, args, day, base)
                audit["days"][str(day)] = [result["status"], result["rows"]]
                failed = 0
            except (AccessError, OSError, HTTPException, ValueError, KeyError, TypeError,
                    ArithmeticError, lzma.LZMAError) as exc:
                msg = f"{type(exc).__name__}: {exc}"
                audit["errors"][str(day)] = msg
                write_json(base / "manifest" / f"{day}.json", {"status": "error", "error": msg})
                print(day, msg, file=sys.stderr)
                failed += 1
                if isinstance(exc, AccessError) or failed >= 3:
                    break
            if day.day == 1:
                print(f"{day}: {len(audit['days'])} UTC partitions checked", flush=True)
            day += DAY
        files = [str(base / "bars" / d[:4] / f"{d}.parquet")
                 for d, (status, _) in audit["days"].items() if status == "paired"]
        audit["months_jst"] = []
        if files:
            audit["months_jst"] = db.execute("""
                WITH bars AS (SELECT timestamp_utc + INTERVAL 9 HOUR AS jst FROM read_parquet(?))
                SELECT strftime(jst, '%Y-%m'), count(*), count(distinct jst),
                       count(*) FILTER (WHERE strftime(jst,'%H:%M')='09:55')
                FROM bars WHERE jst >= ? AND jst < ? GROUP BY 1 ORDER BY 1
            """, [files, args.start, args.end + DAY]).fetchall()
    ok = bool(audit["months_jst"]) and not audit["errors"]
    audit.update(status="processed" if ok else "incomplete", ended_utc=datetime.now(UTC).isoformat())
    write_json(report, audit)
    print(audit["status"], report)
    return 0 if ok else 1


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, default=FIRST)
    parser.add_argument("--end", type=date.fromisoformat, default=cutoff(datetime.now(UTC)))
    parser.add_argument("--format", choices=["bi5", "json"], default="bi5")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--delay", type=float, default=5.0)
    parser.add_argument("--root", type=Path, default=Path("data"))
    parser.add_argument("--reuse-connection", action="store_true",
                        help="Reuse one TLS connection for serial HTTPS downloads on a direct network")
    args = parser.parse_args()
    if not FIRST <= args.start <= args.end <= cutoff(datetime.now(UTC)):
        parser.error("Use completed dates from 2019-12-31 through 2026 at latest")
    if not 0.5 <= args.delay <= 3600:
        parser.error("--delay must be 0.5 to 3600 seconds")
    if not args.reuse_connection:
        return run(args)
    args.client = DailyConnection()
    try:
        return run(args)
    finally:
        args.client.close()


if __name__ == "__main__":
    sys.exit(cli())
