import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from audit_history import calendar, events, classify, session, CAL


class QualityTests(unittest.TestCase):
    def test_schedule(self):
        plan=list(calendar())
        self.assertEqual(len(plan),355)
        self.assertEqual(len({t for _,t,_,ok in plan if ok}),342)
        with (CAL/"schedule.csv").open() as f:
            self.assertEqual(list(csv.reader(f))[1:],[[str(d),str(t),r,str(int(ok))]
                                                    for d,t,r,ok in plan])
        self.assertEqual(sum(r=="friday_conflict" for _,_,r,_ in plan),7)
        self.assertTrue(all(t.weekday()<5 for _,t,_,ok in plan if ok))

    def test_dst(self):
        self.assertEqual(session(date(2024,3,4)),(420,1440))
        self.assertEqual(session(date(2024,3,11)),(360,1440))
        self.assertEqual(session(date(2024,11,4)),(420,1440))

    def test_missing_not_zero(self):
        row=classify(date(2024,3,5),"ZMR?"+"V"*1436)
        self.assertEqual([row[k] for k in ("zero_volume","raw_missing","rejected","unknown")],[1]*4)

    def test_event_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory)
            summary=events(out,{"2024-03-05":"V"*1440,"2025-01-01":"V"*1440})
            self.assertEqual(summary["fix_valid"],1)
            self.assertEqual(summary["windows"],8208)
            self.assertNotIn("2025-",(out/"windows.csv").read_text())
