"""Reconcile the four UTC repairs and publish an immutable, research-only snapshot."""
import argparse
import json
import tempfile
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import duckdb

from audit_history import JST, classify, dates, events, row, write, COLUMNS, session
from recover_q001 import TARGETS
from src.quant_lab.data.dukascopy import location, decode, sha, records
from src.quant_lab.data.pipeline import pair

FIRST, LAST = date(2020, 1, 1), date(2024, 12, 31)
NAME = "Q001_USDJPY_M1_2020-2024_JST_v1.0.0.parquet"
ATTEMPTS = {2020: 1, 2021: 2, 2022: 2, 2023: 2, 2024: 2}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def baseline(root):
    masks, paths = {}, []
    for year, attempt in ATTEMPTS.items():
        name = f"research-{year}-{attempt}"
        paths.append(str(root / name / f"research-{year}.parquet"))
        data = json.loads((root / ("qc-"+name) / "availability.json").read_text())
        for key, mask in data.items():
            d = date.fromisoformat(key)
            if year == 2020 and d == date(2019, 12, 31):
                continue
            require(d.year == year and len(mask) == 1440, f"Bad research boundary {d}")
            masks[key] = bytearray(mask.encode())
    require(set(masks) == {str(d) for d in dates(FIRST, LAST)}, "Incomplete QC days")
    return paths, masks


def repair(db, batch, day, masks):
    require(day in TARGETS, "Outside recovery scope")
    base = batch / "processed/bi5"
    meta = json.loads((base / f"manifest/{day}.json").read_text())
    pq = base / f"bars/{day.year}/{day}.parquet"
    require(sha(pq.read_bytes()) == meta["sha256"], "Parquet hash mismatch")
    bars, zeros = [], set()
    for side in ("BID", "ASK"):
        data = (batch / "raw/bi5" / location(day, side, "bi5")[0]).read_bytes()
        require(sha(data) == meta["inputs"][side]["sha256"], "Raw hash mismatch")
        decoded, bad = decode(data, day, "bi5")
        require(set(bad.values()) <= {"no_volume"}, "Rejected OHLC or conflicts")
        raw = list(records(data, day, "bi5"))
        require(len(raw) == len({r[0] for r in raw}) == 1440, "Incomplete or duplicate raw day")
        zeros.update(sec for sec, *_, volume in raw if volume == 0)
        bars.append(decoded)
    pairs, rejects = pair(*bars)
    require(not rejects and len(pairs)+len(zeros)==1440, f"Unresolved raw minutes {day}")
    start = datetime(day.year,day.month,day.day,tzinfo=UTC)
    numeric = db.execute("""SELECT epoch(timestamp_utc),bid_open,bid_high,bid_low,bid_close,
                   ask_open,ask_high,ask_low,ask_close FROM read_parquet(?) ORDER BY 1""",
                         [str(pq)]).fetchall()
    require(len(numeric) == len(pairs) == meta["rows"], "Unexpected row count")
    for (ts,*prices), (sec,*values) in zip(numeric, pairs, strict=True):
        require(ts == start.timestamp()+sec and [p*1000 for p in prices] == values,
                "Raw/parquet discrepancy")
    counts = Counter()
    for m in range(1440):
        t = (start+timedelta(minutes=m)).astimezone(JST)
        i = t.hour*60+t.minute
        lo,hi = session(t.date())
        mask = masks[str(t.date())]
        require(mask[i] == ord("?"), f"Would overwrite known minute {t}")
        flag = "Z" if m*60 in zeros else "V"
        mask[i] = ord(flag)
        counts[flag if lo<=i<hi else "closed"] += 1
    return str(pq), [day, counts["V"], counts["Z"], counts["closed"],meta["sha256"]]


def qc_delta(root, batch, masks):
    """Only replace the two byte-identical original QC snapshots in later audits."""
    changes = {}
    for year in sorted({d.year for d in TARGETS}):
        src = root / f"qc-research-{year}-{ATTEMPTS[year]}"
        old = json.loads((src / "ledger.json").read_text())
        receipt = {file: sha((src / file).read_bytes()) for file in ("availability.json","ledger.json")}
        recovered = {}
        for day in (d for d in TARGETS if d.year == year):
            key = str(day)
            meta = json.loads((batch / f"processed/bi5/manifest/{key}.json").read_text())
            entry = {side: meta["inputs"][side]["sha256"] for side in ("BID","ASK")}
            require(old[key]["status"] == "error" and all(old[key].get(side,h) == h
                    for side,h in entry.items()), "Changed partial archive")
            flags = masks[key][540:] + masks[str(day+timedelta(days=1))][:540]
            recovered[key] = dict(flags=flags.decode(), ledger=dict(entry, status="paired",
                                                                    parquet=meta["sha256"]))
        changes[f"research-{year}"] = dict(inputs=receipt, recovered=recovered)
    return changes


def export(db, additions, out, masks):
    db.execute("SET threads=1")
    db.execute("SET TimeZone='UTC'")
    db.execute("""CREATE TEMP VIEW old_bars AS SELECT * FROM original
        WHERE timestamp_utc >= TIMESTAMPTZ '2020-01-01 00:00:00+09'
          AND timestamp_utc < TIMESTAMPTZ '2025-01-01 00:00:00+09'""")
    db.read_parquet(additions).create_view("repair")
    db.execute("""COPY (SELECT * FROM old_bars UNION ALL SELECT * FROM repair
        ORDER BY timestamp_utc) TO ? (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 100000)""",
               [str(out)])
    db.read_parquet(str(out)).create_view("frozen")
    invalid = db.execute("""SELECT count(*) FROM frozen WHERE NOT coalesce(
      source='Dukascopy' AND symbol='USDJPY' AND timestamp_utc=date_trunc('minute',timestamp_utc)
      AND bid_low>0 AND ask_low>0 AND bid_open BETWEEN bid_low AND bid_high
      AND ask_open BETWEEN ask_low AND ask_high AND bid_close BETWEEN bid_low AND bid_high
      AND ask_close BETWEEN ask_low AND ask_high AND spread_pips >= 0
      AND spread_pips = 100*(ask_open-bid_open),false)""").fetchone()[0]
    require(invalid == 0, "Invalid frozen candles")
    require(db.execute("""SELECT count(*) FROM (SELECT * FROM old_bars EXCEPT ALL
                          SELECT * FROM frozen)""").fetchone()[0]==0,"Baseline candles changed")
    # Match the complete ordered timeline against the independent JST availability masks.
    origin = int(datetime(2020,1,1,tzinfo=JST).timestamp())
    expected = (origin+60*i for i,flag in enumerate(b''.join(masks[k] for k in sorted(masks)))
                if flag==ord('V'))
    cursor = db.execute("SELECT epoch(timestamp_utc) FROM frozen ORDER BY timestamp_utc")
    while block := cursor.fetchmany(32768):
        for (ts,) in block:
            require(next(expected, None) == ts, "Duplicate or unexpected timestamp")
    require(next(expected,None) is None, "Missing valid timestamps")


def freeze(root, batch, target):
    require(not target.exists(), "Refusing to replace a frozen version")
    sources, masks = baseline(root)
    before = sum((classify(date.fromisoformat(k), v.decode()) for k,v in masks.items()), Counter())
    require(before["unknown"] == 5580, "Unexpected initial gap count")
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as stage, duckdb.connect() as db:
        out = Path(stage)/"release"
        out.mkdir()
        db.read_parquet(sources).create_view("original")
        additions, log = zip(*(repair(db,batch,day,masks) for day in TARGETS))
        write(out/"recovery.csv", "utc_date valid zero_volume closed parquet_sha256",log)
        text = {k:v.decode() for k,v in masks.items()}
        annual, monthly, total = defaultdict(Counter), defaultdict(Counter), Counter()
        daily = []
        for d in dates(FIRST,LAST):
            c = classify(d, text[str(d)])
            annual[d.year].update(c)
            monthly[str(d)[:7]].update(c)
            total.update(c)
            daily.append(row(d,c))
        require(total["scheduled"] == total["valid"]+total["zero_volume"] and
                not total["outside_valid"], "Incomplete or out-of-session observations")
        require(total["valid"] == before["valid"]+sum(r[1] for r in log), "Delta mismatch")
        delta = qc_delta(root, batch, masks)
        (out/"research_qc.json").write_text(json.dumps(delta,indent=2,sort_keys=True)+"\n")
        export(db,list(additions),out/NAME,masks)
        columns = " "+COLUMNS+" coverage_pct"
        write(out/"daily.csv","date"+columns,daily)
        write(out/"monthly.csv","month"+columns,[row(k,v) for k,v in monthly.items()])
        write(out/"annual.csv","year"+columns,[row(k,v) for k,v in annual.items()]+[row("total",total)])
        for key in COLUMNS.split():
            before.setdefault(key,0)
            total.setdefault(key,0)
        info = dict(version="1.0.0", start_jst=str(FIRST), end_jst=str(LAST),
                    dataset=NAME, sha256=sha((out/NAME).read_bytes()), before=before, after=total,
                    gotobi=events(out,text), duckdb=duckdb.__version__)
        (out/"summary.json").write_text(json.dumps(info,indent=2)+"\n")
        (out/"SHA256SUMS").write_text(''.join(f"{sha(p.read_bytes())}  {p.name}\n"
                                             for p in sorted(out.iterdir())))
        out.rename(target)
        print(json.dumps(info,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("recovered_batch",type=Path)
    parser.add_argument("output",type=Path)
    opts=parser.parse_args()
    freeze(opts.root,opts.recovered_batch,opts.output)
