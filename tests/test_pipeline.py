"""Regression checks for the supplied synthetic production data."""
import sys
from pathlib import Path
import unittest
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from pipeline import RAW, clean, kpis, summarize, pareto, scenario
from run_sql import run

class TestProduction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d, cls.rejected, cls.audit = clean(pd.read_csv(RAW))

    def test_audit(self):
        self.assertEqual((len(self.d),len(self.rejected)),(19965,35))
        self.assertEqual(self.audit["duplicate_id_rows_removed"],30)
        self.assertEqual(self.audit["invalid_nonduplicate_rows_removed"],5)
        self.assertTrue(self.d.production_id.is_unique)

    def test_quantity_balance(self):
        self.assertTrue((self.d.net_output_qty+self.d.scrap_qty==self.d.planned_qty).all())
        self.assertEqual(kpis(self.d)["net_output_qty"],29244974)
        self.assertEqual(kpis(self.d)["planned_qty"],30045076)

    def test_weighting(self):
        self.assertAlmostEqual(kpis(self.d)["weighted_attainment_pct"]+kpis(self.d)["weighted_scrap_pct"],100)
        grouped=summarize(self.d,["month"])
        self.assertEqual(grouped.net_output_qty.sum(),kpis(self.d)["net_output_qty"])

    def test_pareto(self):
        p=pareto(self.d)
        self.assertEqual(p.downtime_minutes.sum(),self.d.downtime_minutes.sum())
        self.assertAlmostEqual(p.cumulative_share_pct.iloc[-1],100)
        self.assertEqual(p.iloc[0].downtime_reason,"Mechanical Failure")

    def test_scenario(self):
        self.assertEqual(scenario(self.d)["scenario_saved_hours"],624.55)
        self.assertEqual(scenario(self.d,0)["scenario_saved_hours"],0)
        with self.assertRaises(ValueError): scenario(self.d,1.1)

    def test_sql(self):
        self.assertEqual(run(),10)

if __name__=="__main__": unittest.main()
