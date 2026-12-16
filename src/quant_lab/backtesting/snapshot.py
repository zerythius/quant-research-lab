"""Read only the pinned Q001 research snapshot, never a range or a glob."""
import csv
import hashlib
import tomllib
from collections import Counter
from decimal import Decimal
from pathlib import Path

from audit_history import JST, session
from ..strategies.gotobi import FIRST, STOP
from ..execution.quotes import Quote

STUDY = Path(__file__).resolve().parents[3] / "research/Q001-gotobi"
DATA = "Q001_USDJPY_M1_2020-2024_JST_v1.0.0.parquet"
PINS = {
    DATA: "e53c28bc2d1dee6ec654fad531021191714a252e646c5e78cdb125832e63d63a",
    "windows.csv": "a134bbad07e5e2ebbe895fa5cc4505a4e6d1fe719c87cc5c319e5bd24f23b06c",
    "config.toml": "b53d7248a677d100b21c20b2ac0cf1dbc86a8fcacb4b30ee50bb0121cc50e797",
    "japan-2020-2024.txt": "5b32af3f507176d23aa4021c527ec1952dde455bcd538e6b93040c5ad5d15b34",
}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def verify(root):
    for file in (root/DATA, root/"windows.csv", STUDY/"config.toml",
                 STUDY/"calendar/japan-2020-2024.txt"):
        if file.is_symlink() or digest(file) != PINS[file.name]:
            raise ValueError(f"Invalid snapshot SHA-256 or symlink for {file.name}")
    return tomllib.loads((STUDY/"config.toml").read_text(), parse_float=Decimal)


def load_clock(db, path, actions):
    db.execute("SET TimeZone='UTC'")
    db.read_parquet(str(path)).create_view("bars")
    counts = db.execute("""
        SELECT count(*), count(distinct timestamp_utc),
               count(*) FILTER (WHERE NOT coalesce(
                  timestamp_utc >= TIMESTAMPTZ '2020-01-01 00:00:00+09'
                  AND timestamp_utc < TIMESTAMPTZ '2025-01-01 00:00:00+09'
                  AND timestamp_utc=date_trunc('minute', timestamp_utc)
                  AND symbol='USDJPY' AND source='Dukascopy'
                  AND bid_open>0 AND ask_open>=bid_open, false))
        FROM bars""").fetchone()
    if counts != (1861975, 1861975, 0):
        raise ValueError("Invalid bar count, timestamp, instrument or open")
    if any(not FIRST <= t.astimezone(JST).date() < STOP for t in actions):
        raise ValueError("Clock outside research boundary")
    db.execute("CREATE TEMP TABLE clock AS SELECT unnest(?::TIMESTAMPTZ[]) AS ts",
               [list(actions)])
    rows = db.execute("""SELECT ts FROM clock JOIN bars ON ts=timestamp_utc""").fetchall()
    return {ts.astimezone(JST) for ts, in rows}


def status(t, present):
    lo, hi = session(t.date())
    if not lo <= 60*t.hour + t.minute < hi:
        if t in present:
            raise ValueError("Unexpected quote outside session")
        return "closed"
    # Valid ONLY for this pinned freeze with no unknown, rejected or raw-missing minutes.
    return "valid" if t in present else "zero_volume"


def key(order):
    return order.day.isoformat(), order.strategy, order.entry.isoformat(), order.exit.isoformat()


def audit(orders, present, windows):
    # Timestamp-only cross-check. The eligibility file is never supplied to replay.
    expected = {}
    with windows.open(newline="") as handle:
        for r in csv.DictReader(handle):
            k = (r["effective"], r["strategy"], r["entry_jst"], r["exit_jst"])
            if k in expected:
                raise ValueError("Duplicate audit row")
            expected[k] = r["entry"], r["exit"], int(r["eligible"])
    flags, reasons = {}, Counter()
    for o in orders:
        a, b = status(o.entry, present), status(o.exit, present)
        valid = a == b == "valid"
        flags[o] = a, b
        if o.group == "gotobi":
            if expected.pop(key(o), None) != (a, b, int(valid)):
                raise ValueError(f"Window mismatch {key(o)}")
            reasons["valid" if valid else ("closed" if "closed" in (a,b) else "zero_volume")] += 1
    if expected or reasons != {"valid":7764, "closed":392, "zero_volume":52}:
        raise ValueError("Unexpected exclusion counts")
    return flags


def ticks(db):
    # One ordered record per scheduled minute. Missing quotes stay absent.
    cur = db.execute("""SELECT ts, bid_open, ask_open FROM clock
                        LEFT JOIN bars ON timestamp_utc=ts ORDER BY ts""")
    while block := cur.fetchmany(1024):
        for t, bid, ask in block:
            yield t.astimezone(JST), None if bid is None and ask is None else Quote(bid, ask)
