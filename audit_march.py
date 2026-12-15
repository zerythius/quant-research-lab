"""Q001 pilot. Read local BI5, reconcile Parquet and report quality only."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median

import duckdb

from src.quant_lab.data.dukascopy import location, records, sha

JST = timezone(timedelta(hours=9))
START = datetime(2024, 3, 1, tzinfo=JST)
MINUTE = timedelta(minutes=1)
DAY = timedelta(days=1)
SIDES = ("BID", "ASK")
HOLIDAY = date(2024, 3, 20)


def in_session(t):
    # DST switch on March 10. Sunday 17:00 through Friday 17:00 New York.
    u = t.astimezone(UTC)
    boundary = 22 if u.date() < date(2024, 3, 10) else 21
    return u.weekday() < 4 or (u.weekday() == 4 and u.hour < boundary) or (
        u.weekday() == 6 and u.hour >= boundary)


def events():
    for n in (5, 10, 15, 20, 25, 30):
        d = START.replace(day=n)
        if d.date() == HOLIDAY:
            continue
        yield n, d - DAY * max(0, d.weekday() - 4)


def stats(values):
    if not values:
        return [0, None, None, None, None, None]
    x = sorted(values)
    def pct(q):
        i, frac = divmod((len(x)-1)*q, 100)
        return round(x[i] + (x[min(i+1, len(x)-1)] - x[i])*frac/100, 4)
    return [len(x), round(mean(x), 4), median(x), pct(95), pct(99), max(x)]


def write(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_inputs(root):
    base = root / "processed/bi5"
    report = base / "run-2024-03-01-2024-03-31.json"
    run = json.loads(report.read_text())
    raw = {side: {} for side in SIDES}
    files = []
    sizes = Counter(run=report.stat().st_size)
    for i in range(32):
        d = date(2024, 2, 29) + i * DAY
        manifest = base / f"manifest/{d}.json"
        if manifest.exists():
            sizes["manifest"] += manifest.stat().st_size
        if d.weekday() == 5:
            continue
        meta = json.loads(manifest.read_text()) if manifest.exists() else {}
        if meta.get("status") != "paired":
            continue
        pq = base / f"bars/2024/{d}.parquet"
        check(sha(pq.read_bytes()) == meta["sha256"], pq)
        sizes["parquet"] += pq.stat().st_size
        files.append(str(pq))
        for side in SIDES:
            p = root / "raw/bi5" / location(d, side, "bi5")[0]
            payload = p.read_bytes()
            check(sha(payload) == meta["inputs"][side]["sha256"], p)
            sizes["bi5"] += len(payload)
            sizes["meta"] += Path(str(p)+".meta").stat().st_size
            for sec, *fields in records(payload, d, "bi5"):
                t = (datetime(d.year, d.month, d.day, tzinfo=UTC)
                     + timedelta(seconds=sec)).astimezone(JST)
                check(t not in raw[side] and t.second == 0, f"duplicate/off grid {t}")
                raw[side][t] = fields
    check(files, "No paired partition")
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        rows = db.execute("""
          SELECT timestamp_utc, bid_open, bid_high, bid_low, bid_close,
                 ask_open, ask_high, ask_low, ask_close, spread_pips
          FROM read_parquet(?) WHERE timestamp_utc >= ? AND timestamp_utc < ?
          ORDER BY timestamp_utc""", [files, START, START+31*DAY]).fetchall()
    spreads = {}
    for ts, *values in rows:
        t = ts.astimezone(JST)
        check(t not in spreads and not (t.second or t.microsecond), ts)
        bid, ask = (raw[side][t] for side in SIDES)
        check(bid[-1] > 0 and ask[-1] > 0, ts)
        check([v*1000 for v in values[:-1]] == bid[:4]+ask[:4], ts)
        check(values[-1]*10 == ask[0]-bid[0] >= 0, ts)
        spreads[t] = float(values[-1])
    return run, raw, spreads, sizes, len(files)


def audit(root, out):
    run, raw, prices, sizes, partitions = read_inputs(root)
    out.mkdir(parents=True, exist_ok=True)
    counts, per_hour, zeros, gaps = Counter(), defaultdict(list), Counter(), []
    active = {}
    for i in range(31*1440):
        t = START + i * MINUTE
        session = in_session(t)
        tag = "open" if session else "closed"
        counts[tag] += 1
        present = [s for s in SIDES if t in raw[s]]
        zero = [s for s in present if raw[s][t][-1] == 0]
        if len(present) == 2:
            counts[tag+"_paired_raw"] += 1
        if zero:
            counts[tag+"_zero_any"] += 1
            counts[tag+"_zero_both"] += int(len(zero)==2)
            for side in zero:
                counts[tag+"_zero_"+side] += 1
            if session:
                zeros[t.hour] += 1
        if t in prices:
            counts[tag+"_valid"] += 1
            if session:
                active[t] = prices[t]
                per_hour[t.hour].append(prices[t])
        elif session:
            reason = "absent" if len(present)<2 else "zero_volume" if zero else "other"
            counts["gap_"+reason] += 1
            gaps.append([t.isoformat(), reason, "+".join(present), "+".join(zero)])
    write(out/"gaps.csv", "time_jst reason present zero", gaps)
    write(out/"hourly.csv", "hour_jst hour_wib n mean median p95 p99 max zero_minutes",
          ([h, (h-2)%24, *stats(per_hour[h]), zeros[h]] for h in range(24)))
    lines = []
    for nominal, d in events():
        fix = d.replace(hour=9, minute=55)
        for side, hours in [("A",[22,23,*range(10)]), ("B",range(11,23))]:
            for h in hours:
                other = d.replace(hour=h) - DAY * int(side=="A" and h>=22)
                begin, end = (other,fix) if side=="A" else (fix,other)
                span = [begin+i*MINUTE for i in range((end-begin)//MINUTE+1)]
                lines.append([nominal, d.day, f"{side}{h:02}", begin.isoformat(), end.isoformat(),
                              int(begin in active), int(end in active),
                              sum(not in_session(t) for t in span),
                              sum(in_session(t) and t not in active for t in span),
                              active.get(fix)])
    write(out/"gotobi.csv", "nominal effective strategy entry_jst exit_jst entry_ok exit_ok closed_minutes gaps fix_pips", lines)
    duration = (datetime.fromisoformat(run["ended_utc"])-datetime.fromisoformat(run["started_utc"])).total_seconds()
    first = date(2019,12,30)
    total = sum((first+i*DAY).weekday()!=5 for i in range((date(2026,12,31)-first).days+1))
    summary = dict(status=run["status"], errors=run["errors"], counts=counts,
                   daily_partitions=partitions, bytes=sizes, elapsed_s=duration,
                   spread_n_mean_median_p95_p99_max=stats(active.values()),
                   top=[(t.isoformat(),active[t]) for t in sorted(active,key=active.get,reverse=True)[:5]],
                   full_partitions=total)
    if run["status"]=="processed" and partitions==27:
        summary.update(projected_hours=duration*total/partitions/3600,
                       projected_MiB=sum(sizes.values())*total/partitions/2**20)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("reports/Q001/2024-03"))
    args = parser.parse_args()
    result = audit(args.root, args.out)
    if result["status"] != "processed" or result["daily_partitions"] != 27:
        raise SystemExit("Incomplete pilot. Inspect errors before using estimates.")
