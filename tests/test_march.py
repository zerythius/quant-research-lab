import unittest

from audit_march import START, DAY, MINUTE, events, in_session, stats


class MarchTests(unittest.TestCase):
    def test_effective_dates(self):
        self.assertEqual([(n,d.day) for n,d in events()],
                         [(5,5), (10,8), (15,15), (25,25), (30,29)])

    def test_clock(self):
        for day, hour in ((4,7), (11,6), (25,6)):
            t = START.replace(day=day, hour=hour)
            self.assertFalse(in_session(t-MINUTE))
            self.assertTrue(in_session(t))
        for day, hour in ((2,7), (9,7), (16,6), (30,6)):
            t = START.replace(day=day, hour=hour)
            self.assertTrue(in_session(t-MINUTE))
            self.assertFalse(in_session(t))
        self.assertFalse(in_session(START.replace(day=25)-DAY+23*60*MINUTE))
        self.assertEqual(sum(in_session(START+i*MINUTE) for i in range(31*1440)), 30660)

    def test_percentile(self):
        self.assertEqual(stats([1,3,0,2]), [4,1.5,1.5,2.85,2.97,3])
        self.assertEqual(stats([])[0], 0)
