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
        trackers = [{"source_row_number": "1", "supply_chain_status": "live_ads_txt_fetched_http_200_sellers_json_partial"}]
        scores = build_scores(sources, trackers)
        self.assertEqual(len(scores), 2)
        self.assertEqual(scores[0]["supply_chain_score_20"], 10)
        self.assertEqual(scores[1]["commercially_qualified"], "No")
        self.assertTrue(scores[1]["key_gaps"])


if __name__ == "__main__":
    unittest.main()
