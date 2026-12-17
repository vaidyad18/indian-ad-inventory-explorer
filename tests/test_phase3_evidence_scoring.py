import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from score_phase3_evidence import build_scores, score_record


class EvidenceScoringTests(unittest.TestCase):
    def test_commercial_qualification_never_follows_from_score(self):
        source = {
            "source_row_number": "1", "source_property_name": "Example OTT",
            "source_type": "OTT", "evidence_confidence": "high",
            "phase2_status": "verified_property_and_ad_formats",
            "verified_evidence_and_findings": "Publisher ad formats confirmed",
            "audience_metric_assessment": "451M platform MAU claim",
        }
        result = score_record(source, {"supply_chain_status": "app_ads_fetched"})
        self.assertEqual(result["commercially_qualified"], "No")
        self.assertEqual(result["supply_chain_score_20"], 7)

    def test_downloads_do_not_receive_audience_mau_score(self):
        source = {
            "source_row_number": "2", "source_property_name": "Download App",
            "source_type": "OTT", "evidence_confidence": "medium",
            "phase2_status": "app_listing_ads_claim_only",
            "verified_evidence_and_findings": "Google Play listing says Contains ads and 100M+ downloads.",
            "audience_metric_assessment": "Downloads are cumulative/global and not India MAU.",
        }
        result = score_record(source, {})
        self.assertLessEqual(result["audience_score_25"], 3)
        self.assertEqual(result["commercially_qualified"], "No")

    def test_build_scores_joins_tracker_by_source_row_and_preserves_count(self):
        sources = [
            {"source_row_number": "1", "source_property_name": "A", "source_type": "Web",
             "evidence_confidence": "high", "phase2_status": "publisher_advertising_confirmed"},
            {"source_row_number": "2", "source_property_name": "B", "source_type": "CTV",
             "evidence_confidence": "low", "phase2_status": "source_app_identity_ambiguous"},
        ]
        trackers = [
            {"source_row_number": "1", "source_property_name": "A", "source_type": "Web",
             "supply_chain_status": "live_ads_txt_fetched_http_200_sellers_json_partial"},
            {"source_row_number": "2", "source_property_name": "B", "source_type": "CTV",
             "supply_chain_status": "not_checked"},
        ]
        scores = build_scores(sources, trackers)
        self.assertEqual(len(scores), 2)
        self.assertEqual(scores[0]["supply_chain_score_20"], 10)
        self.assertEqual(scores[1]["commercially_qualified"], "No")
        self.assertTrue(scores[1]["key_gaps"])

    def test_duplicate_tracker_row_is_rejected(self):
        source = [{"source_row_number": "1", "source_property_name": "A", "source_type": "Web"}]
        trackers = [
            {"source_row_number": "1", "source_property_name": "A", "source_type": "Web"},
            {"source_row_number": "1", "source_property_name": "A", "source_type": "Web"},
        ]
        with self.assertRaisesRegex(ValueError, "Duplicate source_row_number in evidence tracker"):
            build_scores(source, trackers)

    def test_missing_tracker_row_is_rejected(self):
        source = [
            {"source_row_number": "1", "source_property_name": "A", "source_type": "Web"},
            {"source_row_number": "2", "source_property_name": "B", "source_type": "CTV"},
        ]
        trackers = [{"source_row_number": "1", "source_property_name": "A", "source_type": "Web"}]
        with self.assertRaisesRegex(ValueError, "coverage mismatch; missing=\['2'\]"):
            build_scores(source, trackers)

    def test_tracker_property_mismatch_is_rejected(self):
        source = [{"source_row_number": "1", "source_property_name": "A", "source_type": "Web"}]
        trackers = [{"source_row_number": "1", "source_property_name": "Different", "source_type": "Web"}]
        with self.assertRaisesRegex(ValueError, "tracker property does not match"):
            build_scores(source, trackers)
    def test_property_scope_caveat_caps_broad_annual_report_mau_match(self):
        source = {
            "source_row_number": "3", "source_property_name": "ZEE5",
            "source_type": "OTT", "evidence_confidence": "high",
            "phase2_status": "verified_ad_formats_and_pricing_models",
            "verified_evidence_and_findings": "Annual report reports 800M monthly unique reach.",
            "audience_metric_assessment": "This is not ZEE5 app MAU; do not attribute group-wide reach to ZEE5.",
        }
        result = score_record(source, {})
        self.assertLessEqual(result["audience_score_25"], 8)

    def test_advertising_confirmation_does_not_imply_current_rate_card(self):
        source = {
            "source_row_number": "4", "source_property_name": "Example Publisher",
            "source_type": "Web", "evidence_confidence": "high",
            "phase2_status": "publisher_advertising_confirmed",
            "verified_evidence_and_findings": "Official advertising page confirms sales contact; no numeric rate card.",
        }
        result = score_record(source, {})
        self.assertEqual(result["commercial_score_15"], 6)
        self.assertIn("Current comparable property-specific CPM/package terms still require confirmation",
                      result["key_gaps"])


if __name__ == "__main__":
    unittest.main()
