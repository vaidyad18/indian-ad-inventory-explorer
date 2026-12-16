#!/usr/bin/env python3
"""Validate Phase 3 repository completeness and source-row accounting."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)

def main():
    source = read_csv(ROOT / "data/source_inventory.csv")
    qualification = read_csv(ROOT / "data/phase3_commercial_qualification_matrix.csv")
    register = read_csv(ROOT / "data/phase3_final_decision_register.csv")
    contacts = read_csv(ROOT / "data/phase3_p1_publisher_outreach_contacts.csv")
    tracker = read_csv(ROOT / "data/phase3_p1_publisher_response_tracker.csv")
    rate_template = read_csv(ROOT / "data/phase3_rate_card_comparison_template.csv")
    valuation_template = read_csv(ROOT / "data/phase3_inventory_valuation_template.csv")

    require(len(source) == 30, f"expected 30 source rows, got {len(source)}")
    require(len(qualification) == 30, f"expected 30 qualification rows, got {len(qualification)}")
    require(len(register) == 30, f"expected 30 final decision rows, got {len(register)}")
    require(len(rate_template) == 10, f"expected 10 rate-card input rows, got {len(rate_template)}")
    require(len(valuation_template) == 30, f"expected 30 valuation scenarios, got {len(valuation_template)}")
    require(len(contacts) == 11, f"expected 11 P1 contact scopes, got {len(contacts)}")
    require(len(tracker) == 11, f"expected 11 P1 response rows, got {len(tracker)}")

    src_names = [r["property_name"] for r in source]
    reg_names = [r["property"] for r in register]
    require(src_names == reg_names, "final decision register order/names differ from source inventory")
    require(len({r["source_row_number"] for r in register}) == 30, "duplicate/missing source row numbers")

    priorities = Counter(r["priority"] for r in register)
    expected = {"P1": 11, "P2": 6, "P3": 13}
    require(dict(priorities) == expected, f"priority distribution mismatch: {dict(priorities)}")
    require(all(r["commercially_qualified"] == "No" for r in register),
            "a property is marked commercially qualified without complete external evidence")
    require(all(r["contact_status"] == "not_sent" for r in tracker),
            "tracker claims outreach was sent; review evidence before accepting")
    require(all(r["response_status"] == "not_contacted" for r in tracker),
            "tracker claims a publisher response without source evidence")

    result = {
        "status": "PASS",
        "source_rows": len(source),
        "qualification_rows": len(qualification),
        "final_decision_rows": len(register),
        "priority_distribution": dict(priorities),
        "p1_contact_scopes": len(contacts),
        "p1_response_tracker_rows": len(tracker),
        "rate_card_template_rows": len(rate_template),
        "valuation_scenario_rows": len(valuation_template),
        "commercially_qualified_rows": 0,
        "note": "All 30 original records are accounted for. External evidence gates remain open."
    }
    out = ROOT / "data/phase3_validation_summary.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
