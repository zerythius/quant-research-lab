import datetime as dt
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "research/Q001-gotobi"
CFG = tomllib.loads((STUDY / "config.toml").read_text(encoding="utf-8"))


class ProtocolTest(unittest.TestCase):
    def test_windows(self):
        self.assertEqual(CFG["long"]["entry_hours"], [22, 23, *range(10)])
        self.assertEqual(CFG["long"]["previous_day_hours"], [22, 23])
        self.assertEqual(CFG["short"]["exit_hours"], list(range(11, 23)))

    def test_primary(self):
        self.assertEqual(CFG["long"]["primary"], 23)
        self.assertEqual(CFG["short"]["primary"], 15)
        self.assertEqual(CFG["long"]["benchmark"], 3)
        self.assertEqual(CFG["fix"], dt.time(9, 55))

    def test_calendar_and_period(self):
        self.assertEqual(CFG["timezone"], "Asia/Tokyo")
        self.assertEqual(CFG["gotobi_days"], list(range(5, 31, 5)))
        self.assertEqual(CFG["start"], dt.date(2020, 1, 1))
        self.assertEqual(CFG["holdout_start"], dt.date(2025, 1, 1))
        self.assertEqual(CFG["end_cap"], dt.date(2026, 12, 31))

    def test_baseline(self):
        self.assertEqual(CFG["pip_size"], 0.01)
        self.assertEqual(CFG["spread_pips"], 2)
        self.assertEqual(CFG["inference"]["adjustment"], "holm")
        self.assertEqual(CFG["inference"]["resamples"], 10_000)
