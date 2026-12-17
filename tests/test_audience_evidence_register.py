import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "data" / "phase3_audience_evidence_register.csv"


class AudienceEvidenceRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with REGISTER.open(newline="", encoding="utf-8-sig") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_register_covers_all_30_source_rows_in_order(self):
        self.assertEqual(len(self.rows), 30)
        self.assertEqual([int(row["source_row_number"]) for row in self.rows], list(range(1, 31)))

    def test_all_rows_state_scope_and_permitted_use(self):
        for row in self.rows:
            with self.subTest(row=row["source_row_number"]):
                self.assertTrue(row["audience_evidence_status"])
                self.assertTrue(row["geography_and_environment_scope"])
                self.assertTrue(row["verification_assessment"])
                self.assertTrue(row["permitted_use"])
                self.assertTrue(row["required_next_evidence"])

    def test_download_claims_are_not_monthly_audience_metrics(self):
        download_rows = [row for row in self.rows if row["audience_evidence_status"] == "download_proxy_only"]
        self.assertGreaterEqual(len(download_rows), 5)
        for row in download_rows:
            self.assertIn("not", row["verification_assessment"].lower())
            self.assertIn("do not use", row["permitted_use"].lower())

    def test_broad_portfolio_metrics_are_not_attributed_to_single_sites(self):
        jagran = next(row for row in self.rows if row["source_row_number"] == "28")
        aajtak = next(row for row in self.rows if row["source_row_number"] == "30")
        self.assertIn("portfolio", jagran["permitted_use"].lower())
        self.assertIn("do not label", aajtak["permitted_use"].lower())

    def test_jiohotstar_annual_report_conflict_is_explicit(self):
        jio = self.rows[0]
        self.assertEqual(jio["audience_evidence_status"], "conflicting_publisher_reporting")
        self.assertIn("451M", jio["public_metric_or_claim"])
        self.assertIn("114M", jio["public_metric_or_claim"])


if __name__ == "__main__":
    unittest.main()
