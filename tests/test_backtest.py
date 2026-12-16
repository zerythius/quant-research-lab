"""Synthetic prices only. Never load a research or holdout price file."""
import subprocess
import tempfile
import tomllib
import unittest
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch

import duckdb

from audit_history import JST
from backtest_q001 import run
from src.quant_lab.backtesting.metrics import metrics
from src.quant_lab.backtesting.replay import Order, replay, timeline
from src.quant_lab.backtesting.snapshot import DATA, STUDY, load_clock, status, ticks, verify
from src.quant_lab.execution.quotes import Costs, Quote, settle
from src.quant_lab.strategies.gotobi import schedule, variations

CFG = tomllib.loads((STUDY/"config.toml").read_text())
DAY = date(2024, 3, 5)
START = datetime(2024, 3, 5, 3, tzinfo=JST)
END = START.replace(hour=9, minute=55)
LONG = Order(DAY, "gotobi", "A03", "long", START, END)
Q1, Q2 = Quote(D("150.00"), D("150.003")), Quote(D("150.06"), D("150.069"))


class Pricing(unittest.TestCase):
    def test_long_buy_ask_sell_bid(self):
        r = settle("long", Q1, Q2, Costs(D("0.4")))
        self.assertEqual((r["entry_fill"], r["exit_fill"]), (Q1.ask, Q2.bid))
        self.assertEqual(r["baseline_pips"], 4)
        self.assertEqual(r["spread_pips"], D("0.3"))
        self.assertEqual(r["quoted_pips"], D("5.7"))
        self.assertEqual(r["net_pips"], D("5.3"))

    def test_short_sell_bid_buy_ask(self):
        r = settle("short", Q1, Q2, Costs(D("0.4")))
        self.assertEqual((r["entry_fill"], r["exit_fill"]), (Q1.bid, Q2.ask))
        self.assertEqual(r["baseline_pips"], -8)
        self.assertEqual(r["spread_pips"], D("0.9"))
        self.assertEqual(r["net_pips"], D("-7.3"))

    def test_flat_cost_once(self):
        for side in ("long","short"):
            self.assertEqual(settle(side, Q1, Q1, Costs(D("0.7")))["net_pips"], -1)

    def test_invalid_inputs(self):
        for x in ("-1", "NaN", "Infinity"):
            with self.assertRaises(ValueError):
                Costs(D(x))
        for bid, ask in (("0","1"),("2","1"),("1","NaN")):
            with self.assertRaises(ValueError):
                Quote(D(bid), D(ask))

    def test_break_even_and_drawdown(self):
        r = metrics([D(x) for x in (-2, -1, 0, 3)])
        self.assertEqual((r["win_pct"], r["max_drawdown_pips"], r["max_losing_streak"]), (25, 3, 2))
        self.assertEqual(r["profit_factor"], 1)


class Chronology(unittest.TestCase):
    def test_missing_exit_retains_entry(self):
        result, = replay(timeline([LONG]), [(START,Q1),(END,None)], Costs())
        self.assertEqual(result, (LONG,Q1,None,None))

    def test_missing_entry_never_filled(self):
        result, = replay(timeline([LONG]), [(START,None),(END,Q2)], Costs())
        self.assertEqual(result, (LONG,None,Q2,None))

    def test_future_quote_cannot_change_open_or_completed_pnl(self):
        short = Order(DAY, "gotobi", "B15", "short", END, END.replace(hour=15, minute=0))
        seen = []
        def feed():
            for t, q in [(START,Q1), (END,Q2), (short.exit,None)]:
                seen.append(t)
                yield t, q
        stream = replay(timeline([LONG, short]), feed(), Costs())
        self.assertEqual(next(stream)[3]["net_pips"], D("5.7"))
        self.assertEqual(seen, [START, END])
        self.assertEqual(next(stream)[1:], (Q2,None,None))

    def test_wrong_or_duplicate_clock(self):
        for times in ([END,START], [START,START], [START], [START, END+timedelta(minutes=1)]):
            with self.assertRaises(ValueError):
                list(replay(timeline([LONG]), [(t,Q1) for t in times], Costs()))
        with self.assertRaises(ValueError):
            timeline([LONG, LONG])

    def test_order_boundaries(self):
        for t in (START.replace(second=1), START.replace(tzinfo=None), END):
            with self.assertRaises(ValueError):
                Order(DAY,"control","A03","long",t,END)

    def test_monday_no_friday_substitution(self):
        o = list(variations(date(2024,3,11), "control", CFG))[1]
        self.assertEqual(o.entry.isoformat(), "2024-03-10T23:00:00+09:00")
        self.assertEqual(status(o.entry, set()), "closed")
        self.assertEqual(status(END, set()), "zero_volume")
        self.assertEqual(END.astimezone(UTC).strftime("%H:%M"), "00:55")

    def test_calendar(self):
        orders = list(schedule(CFG))
        g = {o.day for o in orders if o.group == "gotobi"}
        c = {o.day for o in orders if o.group == "control"}
        self.assertFalse(g & c)
        self.assertEqual(len(g),342)
        self.assertEqual(len(orders),24*len(g|c))
        self.assertIn(date(2020,1,3),g)
        self.assertNotIn(date(2020,1,1),g|c)
        self.assertIn(date(2024,3,6),c)
        with self.assertRaises(ValueError):
            list(variations(date(2025,1,6),"control",CFG))

    def test_exact_join_ignores_future_and_close(self):
        with duckdb.connect() as db:
            db.execute("CREATE TABLE clock(ts TIMESTAMPTZ)")
            db.execute("INSERT INTO clock VALUES (?), (?)", [START,END])
            db.execute("""CREATE TABLE bars AS SELECT ?::TIMESTAMPTZ timestamp_utc,
                150.000 bid_open,150.003 ask_open,999 bid_close UNION ALL
                SELECT ?::TIMESTAMPTZ,1.00,1.01,999""", [START,END+timedelta(minutes=1)])
            self.assertEqual(list(ticks(db)),[(START,Q1),(END,None)])


class Guardrails(unittest.TestCase):
    def test_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p/DATA).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                verify(p)

    def test_duplicate_parquet_rejected(self):
        with tempfile.TemporaryDirectory() as folder, duckdb.connect() as db:
            p = Path(folder)/"mock.parquet"
            db.execute("""COPY (SELECT 'Dukascopy' AS source,'USDJPY' AS symbol,
                TIMESTAMPTZ '2024-03-05 00:55:00+00' AS timestamp_utc, 150 bid_open,151 ask_open
                FROM range(2)) TO ? (FORMAT PARQUET)""", [str(p)])
            with self.assertRaises(ValueError):
                load_clock(db,p,timeline([LONG]))

    @patch("backtest_q001.verify")
    @patch("backtest_q001.subprocess.run",side_effect=subprocess.CalledProcessError(1,"tests"))
    def test_no_price_read_when_tests_fail(self, command, verify_data):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(subprocess.CalledProcessError):
                run(Path(folder),Path(folder)/"out",Costs())
            verify_data.assert_not_called()
