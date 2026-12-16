import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_schain


class SchainAuditTests(unittest.TestCase):
    def test_all_nodes_match_declaration_file(self):
        status, problems, nodes = audit_schain.inspect_schain(
            {"ver": "1.0", "complete": 1, "nodes": [
                {"asi": "exchange.example", "sid": "seller-1", "hp": 1},
                {"asi": "ssp.example", "sid": "seller-2", "hp": 1},
            ]},
            {("exchange.example", "seller-1"), ("ssp.example", "seller-2")},
        )
        self.assertEqual(status, "all_nodes_found_in_declaration_file")
        self.assertEqual(problems, [])
        self.assertEqual(len(nodes), 2)

    def test_undeclared_node_is_flagged(self):
        status, _, _ = audit_schain.inspect_schain(
            {"ver": "1.0", "complete": 1, "nodes": [
                {"asi": "unknown.example", "sid": "seller-x", "hp": 1},
            ]},
            set(),
        )
        self.assertEqual(status, "contains_undeclared_node")

    def test_incomplete_chain_is_not_passed(self):
        status, _, _ = audit_schain.inspect_schain(
            {"ver": "1.0", "complete": 0, "nodes": [
                {"asi": "exchange.example", "sid": "seller-1", "hp": 1},
            ]},
            {("exchange.example", "seller-1")},
        )
        self.assertEqual(status, "incomplete_chain")

    def test_missing_hp_is_invalid(self):
        status, problems, _ = audit_schain.inspect_schain(
            {"ver": "1.0", "complete": 1, "nodes": [
                {"asi": "exchange.example", "sid": "seller-1"},
            ]},
            {("exchange.example", "seller-1")},
        )
        self.assertEqual(status, "invalid_or_incomplete_sample")
        self.assertIn("node_1_invalid_or_missing_hp", problems)

    def test_extracts_schain_for_each_impression(self):
        request = {"imp": [
            {"id": "a", "ext": {"schain": {"ver": "1.0", "complete": 1, "nodes": []}}},
            {"id": "b", "ext": {"schain": {"ver": "1.0", "complete": 0, "nodes": []}}},
        ]}
        self.assertEqual([x[0] for x in audit_schain.extract_schains(request)], ["a", "b"])

    def test_loads_website_declarations_by_property(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "declarations.csv"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "property", "ad_system_domain", "seller_id"
                ])
                writer.writeheader()
                writer.writerow({
                    "property": "Example Publisher", "ad_system_domain": "EXAMPLE.COM.",
                    "seller_id": "abc",
                })
            declarations = audit_schain.load_declared_sellers(path)
        self.assertIn(
            ("example.com", "abc"),
            declarations[("example publisher", "", "")],
        )

    def test_app_declarations_require_exact_environment_and_package(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "app_declarations.csv"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "property", "environment", "app_identifier",
                    "ad_system_domain", "seller_id"
                ])
                writer.writeheader()
                writer.writerow({
                    "property": "JioHotstar", "environment": "Android mobile",
                    "app_identifier": "in.startv.hotstar",
                    "ad_system_domain": "exchange.example", "seller_id": "mobile-1",
                })
                writer.writerow({
                    "property": "JioHotstar", "environment": "CTV",
                    "app_identifier": "tizen.bundle.example",
                    "ad_system_domain": "exchange.example", "seller_id": "ctv-1",
                })
            declarations = audit_schain.load_declared_sellers(path)
        mobile, scope = audit_schain.select_declared_sellers(declarations, {
            "property": "JioHotstar", "environment": "Android mobile",
            "app_identifier": "in.startv.hotstar",
        })
        ctv, _ = audit_schain.select_declared_sellers(declarations, {
            "property": "JioHotstar", "environment": "CTV",
            "app_identifier": "tizen.bundle.example",
        })
        self.assertEqual(scope, "app_scope")
        self.assertEqual(mobile, {("exchange.example", "mobile-1")})
        self.assertEqual(ctv, {("exchange.example", "ctv-1")})
        self.assertNotEqual(mobile, ctv)

    def test_app_scope_missing_identifier_does_not_fall_back(self):
        declared = {("jiohotstar", "", ""): {("exchange.example", "web-1")}}
        selected, scope = audit_schain.select_declared_sellers(declared, {
            "property": "JioHotstar", "environment": "Android mobile",
        })
        self.assertEqual(selected, set())
        self.assertEqual(scope, "incomplete_app_scope")

    def test_missing_property_is_not_reported_as_undeclared_seller(self):
        status, _, _ = audit_schain.inspect_schain(
            {"ver": "1.0", "complete": 1, "nodes": [
                {"asi": "exchange.example", "sid": "seller-1", "hp": 1},
            ]},
            set(),
            "property_not_found",
        )
        self.assertEqual(status, "scope_not_found")

    def test_missing_exact_app_scope_is_not_reported_as_undeclared_seller(self):
        declared = {
            ("jiohotstar", "android mobile", "in.startv.hotstar"):
                {("exchange.example", "mobile-1")}
        }
        selected, scope = audit_schain.select_declared_sellers(declared, {
            "property": "JioHotstar", "environment": "CTV",
            "app_identifier": "tizen.bundle.example",
        })
        self.assertEqual(selected, set())
        self.assertEqual(scope, "scope_not_found")
        status, _, _ = audit_schain.inspect_schain(
            {"ver": "1.0", "complete": 1, "nodes": [
                {"asi": "exchange.example", "sid": "ctv-1", "hp": 1},
            ]},
            selected,
            scope,
        )
        self.assertEqual(status, "scope_not_found")


    def test_valid_website_sample_metadata(self):
        sample = {"property": "Moneycontrol", "received_at_utc": "2026-12-16T00:00:00Z", "source_ssp": "Example SSP", "inventory_domain": "moneycontrol.com", "format": "display", "device": "web", "geo": "IN", "bid_request": {"imp": []}}
        self.assertEqual(audit_schain.validate_sample_metadata(sample), [])

    def test_app_sample_requires_environment_and_identifier(self):
        sample = {"property": "JioHotstar", "received_at_utc": "2026-12-16T00:00:00Z", "source_ssp": "Example SSP", "inventory_domain": "hotstar.com", "format": "video", "device": "mobile_app", "geo": "IN", "bid_request": {"imp": []}}
        errors = audit_schain.validate_sample_metadata(sample)
        self.assertIn("missing_environment", errors)
        self.assertIn("missing_app_identifier", errors)

    def test_timezone_and_geo_are_validated(self):
        sample = {"property": "Moneycontrol", "received_at_utc": "2026-12-16T00:00:00", "source_ssp": "Example SSP", "inventory_domain": "moneycontrol.com", "format": "display", "device": "web", "geo": "India", "bid_request": {"imp": []}}
        errors = audit_schain.validate_sample_metadata(sample)
        self.assertIn("received_at_utc_missing_timezone", errors)
        self.assertIn("geo_must_be_iso_alpha2", errors)

    def test_bid_request_must_be_object(self):
        sample = {"property": "Moneycontrol", "received_at_utc": "2026-12-16T00:00:00Z", "source_ssp": "Example SSP", "inventory_domain": "moneycontrol.com", "format": "display", "device": "web", "geo": "IN", "bid_request": []}
        self.assertIn("bid_request_must_be_object", audit_schain.validate_sample_metadata(sample))

if __name__ == "__main__":
    unittest.main()
