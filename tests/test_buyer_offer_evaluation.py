import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evaluate_publisher_offers import score_row


class BuyerEvaluationTests(unittest.TestCase):
    def row(self, **updates):
        data = {
            "audience_score_0_5": "5", "price_score_0_5": "4",
            "delivery_score_0_5": "4", "supply_chain_score_0_5": "5",
            "commercial_terms_score_0_5": "4", "format_targeting_score_0_5": "5",
            "audience_evidence": "Source document A, dated 2026-12-01",
            "price_evidence": "Written quote Q-123, dated 2026-12-01",
            "delivery_evidence": "Delivery report D-123",
            "supply_chain_evidence": "ads.txt and schain sample S-123",
            "commercial_terms_evidence": "Signed terms document T-123",
            "format_targeting_evidence": "Publisher format specification F-123",
            "india_inventory_rights_gate": "pass", "delivery_reporting_gate": "pass",
            "supply_chain_authorization_gate": "pass", "commercial_terms_gate": "pass",
        }
        data.update(updates)
        return data

    def test_weighted_score_and_candidate_status(self):
        result = score_row(self.row())
        self.assertEqual(result["weighted_score_100"], 90.0)
        self.assertEqual(result["evaluation_status"], "buyer_shortlist_candidate")

    def test_score_without_evidence_note_is_insufficient(self):
        result = score_row(self.row(price_evidence=""))
        self.assertEqual(result["evaluation_status"], "insufficient_scoring_evidence")
    def test_pending_gate_prevents_candidate_status(self):
        result = score_row(self.row(commercial_terms_gate="pending"))
        self.assertEqual(result["evaluation_status"], "review_required_pending_gates")
        self.assertEqual(result["weighted_score_100"], 90.0)

    def test_failed_gate_blocks_even_with_maximum_score(self):
        result = score_row(self.row(india_inventory_rights_gate="fail"))
        self.assertEqual(result["weighted_score_100"], 90.0)
        self.assertEqual(result["evaluation_status"], "blocked_gate_failed")

    def test_missing_dimension_is_not_treated_as_zero_score(self):
        result = score_row(self.row(audience_score_0_5=""))
        self.assertEqual(result["weighted_score_100"], "")
        self.assertEqual(result["evaluation_status"], "insufficient_scoring_evidence")

    def test_out_of_range_score_is_invalid(self):
        result = score_row(self.row(price_score_0_5="6"))
        self.assertEqual(result["evaluation_status"], "invalid_input")

    def test_nan_score_is_invalid(self):
        result = score_row(self.row(price_score_0_5="NaN"))
        self.assertEqual(result["evaluation_status"], "invalid_input")
        self.assertIn("must be finite", result["validation_errors"])

    def test_infinite_score_is_invalid(self):
        result = score_row(self.row(price_score_0_5="Infinity"))
        self.assertEqual(result["evaluation_status"], "invalid_input")


if __name__ == "__main__":
    unittest.main()
