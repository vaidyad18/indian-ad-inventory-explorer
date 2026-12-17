import json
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

    def test_invalid_sellers_json_is_rejected(self):
        with self.assertRaises(json.JSONDecodeError):
            audit_app_ads.parse_sellers_json("{not-json")
    def test_sellers_json_requires_sellers_array(self):
        for payload in ("{}", '{"sellers": {}}', '{"sellers": null}', "[]"):
            with self.subTest(payload=payload):
                with self.assertRaisesRegex(ValueError, "sellers array"):
                    audit_app_ads.parse_sellers_json(payload)

    def test_sellers_json_ignores_malformed_seller_entries(self):
        payload = '{"sellers":[null,{},{"seller_id":""},{"seller_id":" valid-id ","name":"Valid"}]}'
        index = audit_app_ads.parse_sellers_json(payload)
        self.assertEqual(index["valid-id"][0]["name"], "Valid")
        self.assertEqual(len(index), 1)
    def test_exact_duplicate_declarations_are_flagged_without_collapsing(self):
        parsed = audit_app_ads.parse_app_ads_txt(
            "exchange.example, seller-1, RESELLER, cert-1\n"
            "exchange.example, seller-1, RESELLER, cert-1\n"
            "exchange.example, seller-1, DIRECT, cert-1\n"
        )
        rows = audit_app_ads.annotate_duplicate_declarations(parsed)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["exact_declaration_count"], 2)
        self.assertFalse(rows[0]["is_exact_duplicate_declaration"])
        self.assertTrue(rows[1]["is_exact_duplicate_declaration"])
        self.assertEqual(rows[2]["exact_declaration_count"], 1)
    def test_seller_record_quality_classifies_confidential_and_incomplete_records(self):
        cases = [
            ({"seller_type": "INTERMEDIARY", "is_confidential": True}, "confidential_identity_fields_withheld"),
            ({"seller_type": "PUBLISHER", "is_confidential": False, "name": "Pub"}, "incomplete_nonconfidential_record"),
            ({"seller_type": "UNKNOWN", "is_confidential": False, "name": "Pub", "domain": "pub.example"}, "invalid_or_missing_seller_type"),
            ({"seller_type": "BOTH", "is_confidential": "false", "name": "Pub", "domain": "pub.example"}, "invalid_or_missing_confidentiality_flag"),
            ({"seller_type": "PUBLISHER", "is_confidential": False, "name": "Pub", "domain": "pub.example"}, "complete_nonconfidential_record"),
        ]
        for seller, expected in cases:
            with self.subTest(seller=seller):
                self.assertEqual(audit_app_ads.assess_seller_record(seller), expected)

    def test_confidential_record_with_identity_fields_is_flagged_for_review(self):
        seller = {"seller_type": "INTERMEDIARY", "is_confidential": True, "name": "Visible", "domain": "visible.example"}
        self.assertEqual(audit_app_ads.assess_seller_record(seller), "confidential_flag_with_public_identity_fields")
    def test_relationship_and_seller_type_consistency_is_a_review_signal(self):
        cases = [
            ("DIRECT", {"seller_type": "PUBLISHER"}, "consistent_direct_publisher"),
            ("RESELLER", {"seller_type": "INTERMEDIARY"}, "consistent_reseller_intermediary"),
            ("DIRECT", {"seller_type": "BOTH"}, "consistent_type_both"),
            ("RESELLER", {"seller_type": "BOTH"}, "consistent_type_both"),
            ("DIRECT", {"seller_type": "INTERMEDIARY"}, "review_direct_intermediary_combination"),
            ("RESELLER", {"seller_type": "PUBLISHER"}, "review_reseller_publisher_combination"),
            ("DIRECT", {"seller_type": "UNKNOWN"}, "not_assessed_unknown_or_invalid_type"),
            ("INVALID", {"seller_type": "PUBLISHER"}, "not_assessed_unknown_or_invalid_type"),
        ]
        for relationship, seller, expected in cases:
            with self.subTest(relationship=relationship, seller=seller):
                self.assertEqual(audit_app_ads.assess_relationship_consistency(relationship, seller), expected)

    def test_relationship_consistency_is_not_assessed_without_unique_seller_record(self):
        self.assertEqual(audit_app_ads.assess_relationship_consistency("DIRECT", {}), "not_assessed")
    def test_endpoint_domain_redirect_detection(self):
        self.assertEqual(audit_app_ads.assess_endpoint_domain("https://ssp.example/sellers.json", "https://ssp.example/sellers.json"), "same_host_no_domain_redirect")
        self.assertEqual(audit_app_ads.assess_endpoint_domain("https://ssp.example/sellers.json", "https://cdn.example/sellers.json"), "cross_host_redirect_review")
        self.assertEqual(audit_app_ads.assess_endpoint_domain("https://ssp.example/sellers.json", "http://cdn.example/sellers.json"), "cross_host_redirect_review")

    def test_seller_domain_format_is_not_compared_to_ad_system_domain(self):
        self.assertEqual(audit_app_ads.assess_seller_domain({"domain": "publisher.example"}), "valid_seller_domain_format")
        self.assertEqual(audit_app_ads.assess_seller_domain({"domain": "PUBLISHER.example."}), "valid_seller_domain_format")
        self.assertEqual(audit_app_ads.assess_seller_domain({"domain": "https://publisher.example/path"}), "invalid_seller_domain_format")
        self.assertEqual(audit_app_ads.assess_seller_domain({"domain": "publisher.example:443"}), "invalid_seller_domain_format")
        self.assertEqual(audit_app_ads.assess_seller_domain({"domain": ""}), "missing_seller_domain")
        self.assertEqual(audit_app_ads.assess_seller_domain({}), "missing_seller_domain")
    def test_parser_rejects_malformed_record_field_counts_and_domains(self):
        body = "good-ssp.example, seller-1, DIRECT\n"
        body += "extra.example, seller-2, RESELLER, cert, unexpected\n"
        body += "bad domain, seller-3, DIRECT\n"
        body += "valid.example, seller id with spaces, DIRECT\n"
        body += "valid.example, seller-4, DIRECT, cert\n"
        rows = audit_app_ads.parse_app_ads_txt(body)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["seller_id"], "seller-1")
        self.assertEqual(rows[1]["certification_authority_id"], "cert")

    def test_metadata_directives_are_captured_separately_from_seller_rows(self):
        body = "# comment\nOWNERDOMAIN=publisher.example\nMANAGERDOMAIN=manager.example, IN\nINVENTORYPARTNERDOMAIN=content.example\nCUSTOMVAR=value\nexchange.example, seller-1, DIRECT\n"
        rows = audit_app_ads.parse_metadata_directives(body)
        self.assertEqual([x["directive"] for x in rows], ["OWNERDOMAIN", "MANAGERDOMAIN", "INVENTORYPARTNERDOMAIN", "CUSTOMVAR"])
        self.assertEqual(sum(x["recognized"] for x in rows), 3)
        self.assertEqual(len(audit_app_ads.parse_app_ads_txt(body)), 1)
    def test_owner_and_manager_domain_alignment_is_neutral_linkage_signal(self):
        metadata = audit_app_ads.parse_metadata_directives("OWNERDOMAIN=publisher.example\nMANAGERDOMAIN=manager.example, IN\n")
        self.assertEqual(audit_app_ads.extract_owner_manager_domains(metadata), (["publisher.example"], [{"domain": "manager.example", "country": "IN"}]))
        self.assertEqual(audit_app_ads.assess_owner_manager_alignment({"domain": "publisher.example"}, metadata), "matches_owner_domain")
        self.assertEqual(audit_app_ads.assess_owner_manager_alignment({"domain": "manager.example"}, metadata), "matches_manager_domain_country_specific")
        self.assertEqual(audit_app_ads.assess_owner_manager_alignment({"domain": "other.example"}, metadata), "not_listed_in_owner_or_applicable_manager_metadata")
        global_metadata = audit_app_ads.parse_metadata_directives("MANAGERDOMAIN=globalmanager.example\n")
        self.assertEqual(audit_app_ads.assess_owner_manager_alignment({"domain": "globalmanager.example"}, global_metadata), "matches_manager_domain_global")
        us_metadata = audit_app_ads.parse_metadata_directives("MANAGERDOMAIN=usmanager.example, US\n")
        self.assertEqual(audit_app_ads.assess_owner_manager_alignment({"domain": "usmanager.example"}, us_metadata), "not_listed_in_owner_or_applicable_manager_metadata")
        multi_owner = audit_app_ads.parse_metadata_directives("OWNERDOMAIN=first.example\nOWNERDOMAIN=second.example\n")
        self.assertEqual(audit_app_ads.extract_owner_manager_domains(multi_owner)[0], ["first.example"])
        self.assertEqual(audit_app_ads.assess_owner_manager_alignment({"domain": "publisher.example"}, []), "owner_manager_metadata_not_present")
        self.assertEqual(audit_app_ads.assess_owner_manager_alignment({"domain": ""}, metadata), "seller_domain_unavailable_or_invalid")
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
