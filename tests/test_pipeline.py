import json
import lzma
import tempfile
import unittest
from argparse import Namespace
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import duckdb

from src.quant_lab.data import dukascopy as feed
from src.quant_lab.data import pipeline as pipe

D = date(2024, 3, 5)


def bar(sec=3300, price=150000, vol=1):
    return feed.RECORD.pack(sec, price, price+1, price-2, price+3, vol)


def pack(*bars):
    return lzma.compress(b"".join(bars), format=lzma.FORMAT_ALONE)


class PipelineTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.args = Namespace(start=D, end=D, format="bi5", root=self.root,
                              delay=1, offline=False, rebuild=False)

    def test_dates(self):
        self.assertIn("/2020/00/02/", feed.location(date(2020, 1, 2), "ASK", "bi5")[1])
        self.assertEqual(pipe.cutoff(datetime(2027, 2, 1, tzinfo=UTC)), pipe.CAP)
        self.assertEqual(pipe.cutoff(datetime(2026, 12, 16, tzinfo=UTC)), date(2026, 12, 15))

    def test_bi5_and_duplicates(self):
        payload = pack(bar(), bar(), bar(60), bar(60, 150002), bar(120, vol=0))
        bars, bad = feed.decode(payload, D, "bi5")
        self.assertEqual(bars, {3300: (150000, 150003, 149998, 150001)})
        self.assertEqual(bad, {60: "conflict", 120: "no_volume"})

    def test_corrupt(self):
        for payload in (pack(bar(1)), pack(b"x"), b"<html>"):
            with self.assertRaises((ValueError, lzma.LZMAError)):
                feed.decode(payload, D, "bi5")

    def test_json_gap(self):
        data = dict(open=150, high=150, low=150, close=150, multiplier=0.001,
                    timestamp=1709596800000, shift=60000, times=[0, 2],
                    opens=[0, 2], highs=[3, 2], lows=[-2, 2], closes=[1, 2], volumes=[1, 1])
        bars, _ = feed.decode(json.dumps(data), D, "json")
        self.assertEqual(list(bars), [0, 120])
        self.assertEqual(bars[120], (150002, 150005, 150000, 150003))

    def test_alignment(self):
        rows, bad = pipe.pair({0: (8,), 60: (2,)}, {0: (7,), 120: (3,)})
        self.assertFalse(rows)
        self.assertEqual(bad, {0: "crossed_open", 60: "missing_ask", 120: "missing_bid"})

    @patch.object(feed, "download")
    def test_resume_and_parquet(self, fetch):
        bid, ask = pack(bar()), pack(bar(price=150012))
        fetch.side_effect = [bid, feed.AccessError("429")]
        self.assertEqual(pipe.run(self.args), 1)
        self.assertFalse(list(self.root.rglob("*.parquet")))
        fetch.side_effect = [ask, bid, ask]
        self.assertEqual(pipe.run(self.args), 0)
        self.assertEqual(fetch.call_count, 5)
        base = self.root / "processed/bi5"
        file = base / "bars/2024/2024-03-05.parquet"
        with duckdb.connect() as db:
            result = db.execute("""SELECT epoch(timestamp_utc), bid_high, ask_open, spread_pips
                                   FROM read_parquet(?)""", [str(file)]).fetchone()
        self.assertEqual(result, (1709600100, Decimal("150.003"), Decimal("150.012"), Decimal("1.2")))
        report = json.loads(next(base.glob("run-*.json")).read_text())
        self.assertEqual(report["months_jst"], [["2024-03", 1, 1, 1]])
        self.args.offline = True
        file.write_bytes(b"broken")
        self.assertEqual(pipe.run(self.args), 0)
        self.assertEqual(file.read_bytes()[:4], b"PAR1")
        self.assertEqual(pipe.run(self.args), 0)
        self.assertEqual(fetch.call_count, 5)
        (self.root / "raw/bi5" / feed.location(D, "ASK", "bi5")[0]).write_bytes(b"bad")
        self.assertEqual(pipe.run(self.args), 1)
        self.assertFalse(file.exists())

    @patch.object(feed, "urlopen")
    @patch.object(feed.time, "sleep")
    def test_rate_limit(self, sleep, get):
        get.side_effect = feed.HTTPError("https://example.org", 429, "rate limit", {}, None)
        with self.assertRaises(feed.AccessError):
            feed.download("https://example.org", 1)
        self.assertEqual(get.call_count, 1)
