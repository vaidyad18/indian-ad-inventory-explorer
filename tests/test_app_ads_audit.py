import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_app_ads


class AppAdsTests(unittest.TestCase):
    def test_parse_valid_direct_and_reseller_lines(self):
        rows = audit_app_ads.parse_app_ads_txt(
            "# comment\nexample.com, pub-1, DIRECT, abc123\nexample.net, reseller-2, RESELLER\n"
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["relationship"], "DIRECT")
        self.assertEqual(rows[1]["seller_id"], "reseller-2")

    def test_ignores_metadata_invalid_and_comments(self):
        rows = audit_app_ads.parse_app_ads_txt(
            "owner=example.com\nexample.com, pub-1, UNKNOWN\n# example.net, x, DIRECT\n"
        )
        self.assertEqual(rows, [])

    def test_only_https_is_allowed(self):
        with self.assertRaises(ValueError):
            audit_app_ads.safe_https_url("http://example.com/app-ads.txt")

    def test_sellers_json_index(self):
        payload = '{"sellers":[{"seller_id":"abc","name":"Publisher","seller_type":"PUBLISHER"}]}'
        index = audit_app_ads.parse_sellers_json(payload)
        self.assertEqual(index["abc"][0]["name"], "Publisher")

    def test_duplicate_seller_ids_are_preserved(self):
        payload = '{"sellers":[{"seller_id":"abc","name":"One"},{"seller_id":"abc","name":"Two"}]}'
        self.assertEqual(len(audit_app_ads.parse_sellers_json(payload)["abc"]), 2)

if __name__ == "__main__":
    unittest.main()
