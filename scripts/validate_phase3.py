#!/usr/bin/env python3
"""Validate Phase 3 repository completeness and source-row accounting."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration:
            raise SystemExit(f"FAIL: {path}: CSV is empty")
        require(bool(header) and all(name.strip() for name in header),
                f"{path}: CSV header contains blank column names")
        require(len(set(header)) == len(header),
                f"{path}: CSV header contains duplicate column names")
        rows = []
        for line_number, values in enumerate(reader, start=2):
            if not values:
                continue
            require(len(values) == len(header),
                    f"{path}: row {line_number} has {len(values)} columns; expected {len(header)}")
            rows.append(dict(zip(header, values)))
        return rows

def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)

def main():
    # Parse every data CSV, not only the files used in the checks below.
    data_csv_files = sorted((ROOT / "data").glob("*.csv"))
    require(bool(data_csv_files), "no CSV files found under data/")
    for csv_path in data_csv_files:
        read_csv(csv_path)

    source = read_csv(ROOT / "data/source_inventory.csv")
    phase2 = read_csv(ROOT / "data/phase2_inventory_review.csv")
    qualification = read_csv(ROOT / "data/phase3_commercial_qualification_matrix.csv")
    register = read_csv(ROOT / "data/phase3_final_decision_register.csv")
    contacts = read_csv(ROOT / "data/phase3_p1_publisher_outreach_contacts.csv")
    tracker = read_csv(ROOT / "data/phase3_p1_publisher_response_tracker.csv")
    rate_template = read_csv(ROOT / "data/phase3_rate_card_comparison_template.csv")
    valuation_template = read_csv(ROOT / "data/phase3_inventory_valuation_template.csv")

    require(len(source) == 30, f"expected 30 source rows, got {len(source)}")
    require(len(phase2) == 30, f"expected 30 Phase 2 baseline rows, got {len(phase2)}")
    require(len(qualification) == 30, f"expected 30 qualification rows, got {len(qualification)}")
    require(len(register) == 30, f"expected 30 final decision rows, got {len(register)}")
    require(len(rate_template) == 10, f"expected 10 rate-card input rows, got {len(rate_template)}")
    require(len(valuation_template) == 30, f"expected 30 valuation scenarios, got {len(valuation_template)}")
    require(len(contacts) == 11, f"expected 11 P1 contact scopes, got {len(contacts)}")
    require(len(tracker) == 11, f"expected 11 P1 response rows, got {len(tracker)}")

    src_names = [r["property_name"] for r in source]
    require([r["source_property_name"] for r in phase2] == src_names, "Phase 2 baseline names/order differ from source inventory")
    for i, (src, baseline) in enumerate(zip(source, phase2), start=1):
        require(src["property_name"] == baseline["source_property_name"], f"row {i}: source property changed")
        require(int(src["cpm_inr"]) == int(baseline["source_cpm_inr"]), f"row {i}: source CPM changed")
        require(int(src["monthly_users"].replace(",", "")) == int(baseline["source_monthly_users"]), f"row {i}: source monthly-user value changed")
    reg_names = [r["property"] for r in register]
    require(src_names == reg_names, "final decision register order/names differ from source inventory")
    require(len({r["source_row_number"] for r in register}) == 30, "duplicate/missing source row numbers")

    expected = {"P1": 11, "P2": 6, "P3": 13}
    priorities = Counter(r["priority"] for r in register)
    qualification_priorities = Counter(r["priority"] for r in qualification)
    require(dict(qualification_priorities) == expected, f"qualification priority distribution mismatch: {dict(qualification_priorities)}")
    scope_names = []
    for row in register:
        if row["priority"] != "P1":
            continue
        name, kind = row["property"], row["inventory_type"]
        if name == "JioHotstar":
            scope_names.append(f"JioHotstar {kind}")
        elif name == "ZEE5: Movies, TV Shows, Series":
            scope_names.append(f"ZEE5 {kind}")
        else:
            scope_names.append({
                "moneycontrol.com": "Moneycontrol Web",
                "cricbuzz.com": "Cricbuzz Web",
                "hindustantimes.com": "Hindustan Times Web",
                "jagran.com": "Jagran Web",
                "eenadu.net": "Eenadu Web",
                "aajtak.in": "Aaj Tak Web",
                "SAMSUNG TV PLUS": "Samsung TV Plus CTV",
            }.get(name, name))
    require([r["property"] for r in contacts] == scope_names, "P1 contacts do not match the final decision register scopes/order")
    require([r["property"] for r in tracker] == scope_names, "P1 response tracker does not match final decision register scopes/order")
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
        "phase2_baseline_rows": len(phase2),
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
