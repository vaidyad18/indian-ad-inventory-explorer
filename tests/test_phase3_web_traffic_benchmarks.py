import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "phase3_web_traffic_benchmarks.csv"


class WebTrafficBenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with DATA.open(newline="", encoding="utf-8-sig") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_expected_p1_web_scopes_are_present_once(self):
        ids = [row["source_row_number"] for row in self.rows]
        self.assertEqual(ids, ["21", "23", "26", "28", "29", "30"])
        self.assertEqual(len(ids), len(set(ids)))

    def test_all_metrics_are_visits_not_unique_users(self):
        for row in self.rows:
            self.assertEqual(row["metric"], "estimated visits")
            self.assertEqual(row["period"], "Nov 2026")
            self.assertIn("not unique", row["caveat"].lower())

    def test_india_visit_estimate_reconciles(self):
        for row in self.rows:
            visits = float(row["all_country_visits_m"])
            share = float(row["india_share_pct"])
            india_visits = float(row["india_visits_estimate_m"])
            self.assertAlmostEqual(india_visits, visits * share / 100, delta=0.02)

    def test_device_shares_reconcile(self):
        for row in self.rows:
            desktop = float(row["desktop_share_pct"])
            mobile = float(row["mobile_share_pct"])
            self.assertAlmostEqual(desktop + mobile, 100, delta=0.02)
            self.assertTrue(row["source_url"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()
