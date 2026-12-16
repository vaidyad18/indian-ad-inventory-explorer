import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_schain


class SchainAuditTests(unittest.TestCase):
    def test_all_nodes_match_ads_txt(self):
        status, problems, nodes = audit_schain.inspect_schain(
            {"ver": "1.0", "complete": 1, "nodes": [
                {"asi": "exchange.example", "sid": "seller-1", "hp": 1},
                {"asi": "ssp.example", "sid": "seller-2", "hp": 1},
            ]},
            {("exchange.example", "seller-1"), ("ssp.example", "seller-2")},
        )
        self.assertEqual(status, "all_nodes_found_in_ads_txt")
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

    def test_loads_declarations_by_property_and_normalizes_domain(self):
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
        self.assertIn(("example.com", "abc"), declarations["example publisher"])


if __name__ == "__main__":
    unittest.main()
