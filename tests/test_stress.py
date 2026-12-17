"""Exploratory execution diagnostics with synthetic quotes."""
import unittest
from datetime import date, datetime, timedelta
from fractions import Fraction as F

from audit_history import JST
from stress_q001 import SCENARIOS, average, shift, stress
from src.quant_lab.backtesting.replay import Order


class StressTests(unittest.TestCase):
    def setUp(self):
        self.day = date(2024,3,5)
        self.long = Order(self.day,"gotobi","A23","long",datetime(2024,3,4,23,tzinfo=JST),
                          datetime(2024,3,5,9,55,tzinfo=JST))

    def test_fixed_scenarios(self):
        self.assertEqual(len(SCENARIOS),25)
        self.assertEqual(len(set(SCENARIOS)),25)
        self.assertEqual(shift(self.long,0,0),self.long)
        for offset in (-10,-5,-2,-1,1,2,5,10):
            self.assertTrue({(offset,0),(0,offset),(offset,offset)} <= set(SCENARIOS))
            changed = shift(self.long,offset,offset)
            self.assertEqual(changed.exit-changed.entry,self.long.exit-self.long.entry)
            self.assertEqual(changed.day,self.long.day)
            self.assertEqual(changed.entry-self.long.entry,timedelta(minutes=offset))

    def test_no_boundary_crossing(self):
        order = Order(date(2024,12,31),"control","X","short",
                      datetime(2024,12,31,15,tzinfo=JST), datetime(2024,12,31,23,55,tzinfo=JST))
        with self.assertRaises(ValueError):
            shift(order,0,10)

    def test_cost_once_and_flat_is_not_win(self):
        r = stress([20,10,-10,30],F(1))
        self.assertEqual((r["win_pct"],r["mean"],r["profit_factor"]),(50,.25,1.5))
        self.assertEqual(r["max_drawdown"],2)
        with self.assertRaises(ValueError):
            stress([10],F(-1))

    def test_break_even_exact(self):
        values = [23,10,-15,9,12,-8]
        be = average(values)
        self.assertEqual(be,F(31,60))
        result = stress(values,be)
        self.assertEqual((result["mean"],result["sum_pips"],result["profit_factor"]),(0,0,1))

    def test_uniform_cost_cancels_in_delta(self):
        for extra in (F(0), F(3,2), F(8)):
            g = stress([12,-10,16], extra)
            c = stress([22,-8], extra)
            self.assertAlmostEqual(g["mean"]-c["mean"],-0.1)
