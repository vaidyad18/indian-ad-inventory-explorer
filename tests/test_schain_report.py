import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from report_schain_audit import build_report


class SchainReportTests(unittest.TestCase):
    def test_report_summarizes_statuses_samples_properties_and_ssps(self):
        rows = [
            {"line_number": "1", "sample_id": "s1", "sample_validation_status": "valid",
             "status": "all_nodes_found_in_declaration_file", "declaration_scope_status": "app_scope",
             "property": "JioHotstar", "source_ssp": "SSP A", "matched_nodes": "2", "unmatched_nodes": "0"},
            {"line_number": "1", "sample_id": "s1", "sample_validation_status": "valid",
             "status": "contains_undeclared_node", "declaration_scope_status": "app_scope",
             "property": "JioHotstar", "source_ssp": "SSP A", "matched_nodes": "1", "unmatched_nodes": "1"},
            {"line_number": "2", "sample_id": "s2", "sample_validation_status": "invalid",
             "status": "sample_metadata_invalid", "declaration_scope_status": "scope_not_found",
             "property": "Moneycontrol", "source_ssp": "SSP B", "matched_nodes": "0", "unmatched_nodes": "0"},
        ]
        report = build_report(rows, generated_at="2026-12-17 00:00 UTC")
        self.assertIn("Impression-level schain records: **3**", report)
        self.assertIn("Distinct intake samples: **2**", report)
        self.assertIn("Metadata-valid samples: **1**", report)
        self.assertIn("Metadata-rejected samples: **1**", report)
        self.assertIn("JioHotstar", report)
        self.assertIn("SSP A", report)
        self.assertIn("contains_undeclared_node", report)
        self.assertIn("scope_not_found", report)

    def test_empty_rows_produce_zero_counts(self):
        report = build_report([], generated_at="2026-12-17 00:00 UTC")
        self.assertIn("Impression-level schain records: **0**", report)
        self.assertIn("Distinct intake samples: **0**", report)


if __name__ == "__main__":
    unittest.main()
