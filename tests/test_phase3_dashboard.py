import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_phase3_dashboard import build_dashboard, render_markdown


class Phase3DashboardTests(unittest.TestCase):
    def test_dashboard_counts_only_recorded_evidence(self):
        register = [
            {"priority": "P1", "property": "Publisher A", "inventory_type": "OTT",
             "current_disposition": "Outreach priority; conditional", "commercially_qualified": "No"},
            {"priority": "P2", "property": "Publisher B", "inventory_type": "Web",
             "current_disposition": "Conditional investigation", "commercially_qualified": "No"},
            {"priority": "P3", "property": "Publisher C", "inventory_type": "Web",
             "current_disposition": "Hold", "commercially_qualified": "No"},
        ]
        tracker = [{"contact_status": "not_sent", "response_status": "not_contacted"}]
        quotes = [{"quote_source": "", "quoted_rate": "", "source_document": ""}]
        buyer = [{
            "audience_score_0_5": "", "price_score_0_5": "",
            "delivery_score_0_5": "", "supply_chain_score_0_5": "",
            "commercial_terms_score_0_5": "", "format_targeting_score_0_5": "",
            "india_inventory_rights_gate": "pending", "delivery_reporting_gate": "pending",
            "supply_chain_authorization_gate": "pending", "commercial_terms_gate": "pending",
        }]
        result = build_dashboard(register, tracker, quotes, buyer)
        self.assertEqual(result["commercially_qualified_rows"], 0)
        self.assertEqual(result["quotes_with_source_or_rate"], 0)
        self.assertEqual(result["buyer_evaluations_with_all_scores"], 0)
        self.assertEqual(result["buyer_evaluations_with_all_hard_gates_passed"], 0)
        self.assertEqual(result["outreach_contact_status"], {"not_sent": 1})

    def test_markdown_contains_activation_guardrail(self):
        data = {
            "source_rows": 30, "priority_distribution": {"P1": 11, "P2": 6, "P3": 13},
            "commercially_qualified_rows": 0, "p1_tracker_rows": 11,
            "outreach_contact_status": {"not_sent": 11},
            "publisher_response_status": {"not_contacted": 11},
            "quote_intake_rows": 10, "quotes_with_source_or_rate": 0,
            "buyer_evaluation_rows": 11, "buyer_evaluations_with_all_scores": 0,
            "buyer_evaluations_with_all_hard_gates_passed": 0,
            "p1_scopes": ["Publisher A (OTT)"],
            "activation_note": "P1 is an outreach priority, not purchase approval.",
        }
        report = render_markdown(data)
        self.assertIn("not purchase approval", report)
        self.assertIn("No publisher outreach", report)


if __name__ == "__main__":
    unittest.main()
