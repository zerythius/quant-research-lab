"""Calendar and causal classification checks using synthetic prices."""
import math
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal as D

from audit_history import JST, dates
from regime_q001 import event_map, labels, prior_at, measure, rolling_windows, quantile


class RegimeTests(unittest.TestCase):
    def setUp(self):
        self.days = [d for d in dates(date(2020,1,1),date(2021,9,1)) if d.weekday()<5]
        self.prices = {d:100+math.sin(i/7)+math.cos(i/3) for i,d in enumerate(self.days)}

    def test_no_future_leak(self):
        t = datetime.combine(self.days[115],datetime.min.time(),JST).replace(hour=17)
        original = labels(self.prices)
        revised = labels({d:v if d<t.date() else v*2 for d,v in self.prices.items()})
        self.assertEqual({k:v for k,v in original.items() if k<t},
                         {k:v for k,v in revised.items() if k<t})
        self.assertNotEqual(original[t]["sigma_pct"],revised[t]["sigma_pct"])
        self.assertEqual(original[t]["lower_pct"],revised[t]["lower_pct"])
        self.assertEqual(original[t]["upper_pct"],revised[t]["upper_pct"])
        self.assertLess(prior_at(sorted(original),t),t)
        self.assertEqual(prior_at(sorted(original),t+timedelta(minutes=1)),t)

    def test_time_boundaries(self):
        with self.assertRaises(ValueError):
            prior_at([],datetime(2025,1,2,tzinfo=JST))
        with self.assertRaises(ValueError):
            prior_at([],datetime(2023,1,1))
        self.assertIsNone(prior_at([],datetime(2020,1,1,tzinfo=JST)))

    def test_warmup_and_history(self):
        data = list(labels(self.prices).values())
        self.assertEqual(data[59]["regime"],"warmup")
        self.assertEqual(data[60]["prior_n"],60)
        self.assertNotEqual(data[60]["regime"],"warmup")
        self.assertEqual(data[-1]["prior_n"],252)
        self.assertAlmostEqual(data[-1]["lower_pct"],quantile([r["sigma_pct"] for r in data[-253:-1]],1/3))

    def test_missing_close_not_bridged(self):
        del self.prices[self.days[10]]
        self.assertEqual(min(labels(self.prices)).date(),self.days[22])

    def test_nominal_assignment(self):
        mapping = event_map()
        self.assertEqual(mapping[date(2020,1,3)],date(2020,1,5))
        self.assertEqual(sum(d!=n for d,n in mapping.items()),100)

    def test_rolling_boundaries(self):
        periods=list(rolling_windows())
        self.assertEqual(len(periods),49)
        self.assertEqual(periods[0],("2020-01","2020-12"))
        self.assertEqual(periods[-1],("2024-01","2024-12"))

    def test_comparison_and_empty_cell(self):
        e=[dict(weekday=5,x=D(4)),dict(weekday=5,x=D(0))]
        c=[dict(weekday=2,x=D(-3)),dict(weekday=5,x=D(1))]
        result=measure(e,c,"x")
        self.assertEqual(result["delta"],3)
        self.assertEqual(result["weekday_weighted_delta"],1)
        self.assertEqual(result["g_win_pct"],50)
        self.assertIsNone(measure([],c,"x")["delta"])
        self.assertIsNone(measure(e,[],"x")["weekday_weighted_delta"])

    def test_exact_jst_close(self):
        import duckdb
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from regime_q001 import closes
        with TemporaryDirectory() as tmp, duckdb.connect() as db:
            p = Path(tmp)/"mock.parquet"
            db.execute("""COPY (SELECT TIMESTAMPTZ '2024-02-20 07:59:00+00' AS timestamp_utc,
                150.000 bid_close,150.006 ask_close UNION ALL
                SELECT TIMESTAMPTZ '2024-02-20 08:00:00+00',151,151)
                TO ? (FORMAT PARQUET)""", [str(p)])
            self.assertEqual(closes(db,p),{date(2024,2,20):150.003})
