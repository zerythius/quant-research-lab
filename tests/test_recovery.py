import unittest
from datetime import datetime, UTC, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from recover_q001 import TARGETS, recover
from freeze_q001 import freeze, repair
from audit_history import session, JST


class RecoveryTests(unittest.TestCase):
    def test_scope(self):
        self.assertEqual([str(d) for d in TARGETS],
                         ["2021-04-30","2023-09-04","2023-11-08","2023-11-09"])
        count=0
        for day in TARGETS:
            for i in range(1440):
                t=(datetime.combine(day,datetime.min.time(),UTC)+timedelta(minutes=i)).astimezone(JST)
                lo,hi=session(t.date())
                count+=lo<=60*t.hour+t.minute<hi
        self.assertEqual(count,5580)

    def test_holdout_rejected(self):
        with self.assertRaisesRegex(ValueError, "Outside recovery scope"):
            repair(None,None,datetime(2025,1,2).date(),{})

    def test_cannot_replace(self):
        with TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "Refusing"):
                freeze(None,None,Path(temp))

    @patch("recover_q001.process")
    def test_only_targets(self,process):
        process.return_value={"inputs":{"ASK":{}, "BID":{}}, "status":"paired","rows":10}
        with TemporaryDirectory() as temp:
            recover(Path(temp))
        self.assertEqual(tuple(c.args[2] for c in process.call_args_list),TARGETS)
        self.assertTrue(all(c.args[1].delay==5 for c in process.call_args_list))

    def test_qc_delta_requires_original_hashes(self):
        import hashlib
        import json
        from collect_quality import apply_research_qc
        with TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root/"research-2021"
            folder.mkdir()
            mask, ledger = folder/"availability.json", folder/"ledger.json"
            day, nxt = "2021-04-30", "2021-05-01"
            original = {day:"V"*540+"?"*900, nxt:"?"*540+"Z"*900}
            mask.write_text(json.dumps(original))
            ledger.write_text(json.dumps({day:{"status":"error"}}))
            hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (mask,ledger)}
            patch_file = root/"patch.json"
            delta = {day:dict(flags="Z"*900+"V"*540,ledger={"status":"paired"})}
            patch_file.write_text(json.dumps({folder.name:dict(inputs=hashes,recovered=delta)}))
            with patch("collect_quality.PATCH",patch_file):
                original_ledger = ledger.read_bytes()
                ledger.write_bytes(original_ledger+b" ")
                apply_research_qc(root)
                self.assertEqual(json.loads(mask.read_text()),original)
                ledger.write_bytes(original_ledger)
                apply_research_qc(root)
                self.assertEqual(json.loads(mask.read_text()),{day:"V"*540+"Z"*900,nxt:"V"*540+"Z"*900})
                self.assertEqual(json.loads(ledger.read_text())[day]["status"],"paired")
