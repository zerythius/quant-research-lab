"""Closed-gate contract tests. No real holdout path or market-data reader."""
import os
import subprocess
import sys
import tomllib
import unittest
from datetime import date, time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import verify_q001_lock as lock
from src.quant_lab.strategies.gotobi import variations, STOP
from src.quant_lab.backtesting.snapshot import PINS, DATA


class LockedRegistration(unittest.TestCase):
    def test_default_closed_even_with_environment_overrides(self):
        with patch.dict(os.environ, {"PHASE5_APPROVED":"1","HOLDOUT_ENABLED":"true"}):
            cfg = lock.policy()
        self.assertEqual(cfg["holdout"], "LOCKED")
        self.assertIs(cfg["phase5_authorized"], False)
        self.assertEqual(cfg["interim_looks"], 0)
        self.assertEqual(cfg["parquet_sha256"], PINS[DATA])
        self.assertEqual(STOP, cfg["oos_start"])

    def test_tampered_registration_stops_before_any_bundle(self):
        raw = (lock.ROOT/lock.DIR/"LOCK.toml").read_text()
        with patch.object(lock,"repo_path") as repo, patch.object(lock,"bundle_hashes") as load:
            repo.return_value.read_text.return_value = raw.replace("phase5_authorized = false",
                                                                    "phase5_authorized = true")
            with self.assertRaisesRegex(ValueError,"closed"):
                lock.check(Path("."))
            load.assert_not_called()

    def test_reject_foreign_names_before_io(self):
        with patch.object(Path,"open",side_effect=AssertionError("file read")):
            for name in ("holdout-2025.zip","vault-2026-1.zip","../foo","unknown.parquet",
                         "qc-holdout-2025-1.zip","/tmp/fake.csv"):
                with self.assertRaises(PermissionError):
                    lock.bundle_hashes(Path("."),name)
                with self.assertRaises(PermissionError):
                    lock.repo_path(name)
            with self.assertRaises(PermissionError):
                lock.bundle_hashes(Path("holdout"),lock.BUNDLES[1])

    def test_no_retargeting_or_decoding_of_changed_archive(self):
        with TemporaryDirectory() as temp, patch.object(lock,"ZipFile") as decoder:
            tmp = Path(temp)
            mock = tmp/"mock"
            mock.write_bytes(b"synthetic")
            one,two = lock.BUNDLES[:2]
            (tmp/one).symlink_to(mock)
            with self.assertRaises(PermissionError):
                lock.bundle_hashes(tmp,one)
            (tmp/two).write_bytes(b"other")
            with self.assertRaisesRegex(ValueError,"Unexpected source"):
                lock.bundle_hashes(tmp,two)
            decoder.assert_not_called()

    def test_no_phase5_command(self):
        r = subprocess.run([sys.executable,str(lock.ROOT/"verify_q001_lock.py"),"--phase5"],
                           capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
        self.assertIn("unrecognized arguments",r.stderr)

    def test_no_oos_schedule_or_automated_evaluation(self):
        for d in (date(2025,1,1),date(2026,12,31)):
            with self.assertRaisesRegex(ValueError,"Outside in-sample"):
                list(variations(d,"gotobi",{}))
        for path in (lock.ROOT/".github/workflows").glob("*.yml"):
            self.assertNotRegex(path.read_text(),r"(backtest|validate|stress|regime)_q001[.]py|phase[_-]?5")

    def test_strategy_contract(self):
        cfg = lock.policy()
        base = tomllib.loads((lock.ROOT/lock.DIR.parent/"config.toml").read_text())
        orders = {o.strategy:o for o in variations(date(2024,3,5),"gotobi",base)}
        for name in ("A23","B15","A03"):
            o = orders[name]
            s = cfg[name]
            self.assertEqual((o.side,(o.entry.date()-o.day).days,o.entry.time(),o.exit.time()),
                             (s["direction"],s["entry_day"],s["entry"],s["exit"]))
        self.assertEqual(cfg["filters"],[])
        self.assertEqual(cfg["A03"]["role"],"descriptive")
        self.assertEqual(cfg["event_days"],base["gotobi_days"])
        self.assertEqual(cfg["B15"]["entry"],time(9,55))

    def test_no_secondary_promotion(self):
        cfg = lock.policy()
        p, s = cfg["primary"],cfg["secondary"]
        self.assertEqual(p["family"],["A23.delta","A23.gotobi","B15.delta","B15.gotobi"])
        self.assertEqual(s["family"],["A23.friday_regular_minus_shifted"])
        self.assertEqual(s["gate"],"both_primary_strategies_PASS")
        self.assertEqual((p["model"],p["adjustment"],p["alpha"]),("quoted_pips","holm",.05))
        self.assertEqual((p["replications"],p["seed"],p["block_months"]),(10000,20261216,3))
        self.assertEqual(cfg["robustness"]["required_delay_pairs_minutes"],
                         [[0,0],[1,0],[0,1],[1,1],[5,5]])
