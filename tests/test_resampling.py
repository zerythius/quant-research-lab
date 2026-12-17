"""Small deterministic checks without research prices."""
import unittest
from datetime import date

import numpy as np

from src.quant_lab.statistics.resampling import bootstrap, circular_months, holm, permutation
from validate_q001 import family


class ResamplingTests(unittest.TestCase):
    def test_calendar_wrapping_and_repeatability(self):
        a = circular_months(5, 3, 100, 17)
        np.testing.assert_array_equal(a, circular_months(5, 3, 100, 17))
        self.assertEqual(a.shape, (100, 5))
        self.assertTrue(np.any(a[:,0]==4))
        for i in (1,2,4):
            np.testing.assert_array_equal(a[:,i], (a[:,i-1]+1)%5)

    def test_trade_weight_not_equal_month_weight_and_empty_month(self):
        rows = [(date(2020,1,2),True,10), (date(2020,1,3),True,20),
                (date(2020,1,6),False,10), (date(2020,3,5),True,60),
                (date(2020,3,6),False,30)]
        r,sim = bootstrap(rows,2020,np.array([[0,1,2],[0,0,1],[2,2,2]]))
        self.assertEqual((r["gotobi"],r["control"],r["delta"]),(3,2,1))
        np.testing.assert_allclose(sim["delta"],[1,0.5,3])
        self.assertEqual(r["gotobi_p"], 2/4)  # 6 == 2 times the mean, tie counts
        self.assertEqual(r["delta_p"], 2/4)
        self.assertAlmostEqual(r["delta_lo"],.525)
        self.assertAlmostEqual(r["delta_hi"],2.9)
        with self.assertRaises(ValueError):
            bootstrap(rows,2020,np.array([[1,1,1]]))

    def test_holm_step_down(self):
        p = holm(dict(a=.03,b=.01,c=.011,d=.9))
        self.assertEqual(p,dict(a=.06,b=.04,c=.04,d=.9))
        with self.assertRaises(ValueError):
            holm(dict(a=None))

    def test_both_tests_required_and_secondary_excluded(self):
        res = {s:dict(gotobi=1,delta=1,gotobi_p=.01,delta_p=.01)
               for s in ("A03","A23","B15")}
        res["B15"]["gotobi_p"] = .05
        family(res,.05)
        self.assertEqual(res["A23"]["supported"],1)
        self.assertEqual(res["B15"]["supported"],0)
        self.assertIsNone(res["A03"]["delta_holm"])
        self.assertIsNone(res["A03"]["supported"])

    def test_stratified_label_shuffle(self):
        rows = [(date(2020,1,7),True,40),(date(2020,1,14),False,0),
                (date(2020,1,15),False,20),(date(2020,2,4),True,60)]
        info, cells, sims = permutation(rows,10000,22)
        self.assertEqual((info["strata"],info["fixed"]),(3,2))
        self.assertEqual(set(sims), {0.,4.})
        self.assertTrue(.48 < info["placebo_p"] < .52)
        self.assertEqual(info["placebo_p"],(1+sum(sims>=4))/10001)
        self.assertEqual(sum(c["n_g"] for c in cells),2)

    def test_no_exchangeability_counts_ties(self):
        rows = [(date(2023,1,5),True,60),(date(2023,1,6),False,-10)]
        info, _, _ = permutation(rows,100,1)
        self.assertEqual(info["placebo_p"],1)
        self.assertEqual(info["fixed"],2)
