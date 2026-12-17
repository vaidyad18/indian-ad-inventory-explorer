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

def index_rows(rows, key, label):
    indexed = {}
    for row in rows:
        value = (row.get(key) or "").strip()
        require(bool(value), f"{label}: blank {key}")
        require(value not in indexed, f"{label}: duplicate {key}={value}")
        indexed[value] = row
    return indexed

def validate_source_row_links(source, normalized, phase2, audience, tracker, qualification, register):
    require(len(source) == 30, "source inventory must contain exactly 30 ordered records")
    expected_ids = {str(i) for i in range(1, 31)}
    collections = [
        ("normalized inventory", normalized, "source_row_number"),
        ("Phase 2 review", phase2, "source_row_number"),
        ("audience evidence register", audience, "source_row_number"),
        ("Phase 3 evidence tracker", tracker, "source_row_number"),
        ("final decision register", register, "source_row_number"),
    ]
    for label, rows, key in collections:
        indexed = index_rows(rows, key, label)
        require(set(indexed) == expected_ids,
                f"{label}: source row IDs must be exactly 1-30; missing={sorted(expected_ids-set(indexed))}, unexpected={sorted(set(indexed)-expected_ids)}")
        for number, row in indexed.items():
            src = source[int(number)-1]
            name = row.get("property_name") or row.get("source_property_name") or row.get("property") or ""
            kind = row.get("type") or row.get("source_type") or row.get("inventory_type") or ""
            require(name == src["property_name"], f"{label} row {number}: property mismatch")
            require(kind == src["type"], f"{label} row {number}: inventory type mismatch")
    norm = index_rows(normalized, "source_row_number", "normalized inventory")
    qualification_by_id = index_rows(qualification, "source_row_number", "commercial qualification matrix")
    for number, row in qualification_by_id.items():
        normalized_row = norm[number]
        allowed_names = {source[int(number)-1]["property_name"],
                         normalized_row.get("canonical_property_name_provisional")}
        require(row.get("property") in allowed_names,
                "commercial qualification matrix row " + number + ": property must match source or provisional canonical name")
        require(row.get("source_type") == normalized_row.get("type"),
                "commercial qualification matrix row " + number + ": inventory type mismatch")
    type_counts = Counter()
    for number in sorted(norm, key=int):
        row = norm[number]
        prefix = "OTT" if row["type"] == "OTT" else "CTV" if row["type"] == "CTV" else "WEB"
        type_counts[prefix] += 1
        expected_id = "SRC-" + prefix + "-" + str(type_counts[prefix]).zfill(3)
        require(row.get("source_row_id") == expected_id,
                "normalized inventory row " + number + ": expected " + expected_id + ", got " + str(row.get("source_row_id")))
def main():
    # Parse every data CSV, not only the files used in the checks below.
    data_csv_files = sorted((ROOT / "data").glob("*.csv"))
    require(bool(data_csv_files), "no CSV files found under data/")
    for csv_path in data_csv_files:
        read_csv(csv_path)

    source = read_csv(ROOT / "data/source_inventory.csv")
    normalized = read_csv(ROOT / "data/normalized_inventory.csv")
    phase2 = read_csv(ROOT / "data/phase2_inventory_review.csv")
    audience = read_csv(ROOT / "data/phase3_audience_evidence_register.csv")
    evidence_tracker = read_csv(ROOT / "data/phase3_evidence_tracker.csv")
    qualification = read_csv(ROOT / "data/phase3_commercial_qualification_matrix.csv")
    register = read_csv(ROOT / "data/phase3_final_decision_register.csv")
    contacts = read_csv(ROOT / "data/phase3_p1_publisher_outreach_contacts.csv")
    tracker = read_csv(ROOT / "data/phase3_p1_publisher_response_tracker.csv")
    rate_template = read_csv(ROOT / "data/phase3_rate_card_comparison_template.csv")
    valuation_template = read_csv(ROOT / "data/phase3_inventory_valuation_template.csv")
    web_traffic = read_csv(ROOT / "data/phase3_web_traffic_benchmarks.csv")

    require(len(source) == 30, f"expected 30 source rows, got {len(source)}")
    require(len(normalized) == 30, f"expected 30 normalized rows, got {len(normalized)}")
    require(len(phase2) == 30, f"expected 30 Phase 2 baseline rows, got {len(phase2)}")
    require(len(audience) == 30, f"expected 30 audience evidence rows, got {len(audience)}")
    require(len(evidence_tracker) == 30, f"expected 30 evidence tracker rows, got {len(evidence_tracker)}")
    require(len(qualification) == 30, f"expected 30 qualification rows, got {len(qualification)}")
    require(len(register) == 30, f"expected 30 final decision rows, got {len(register)}")
    require(len(rate_template) == 10, f"expected 10 rate-card input rows, got {len(rate_template)}")
    require(len(valuation_template) == 30, f"expected 30 valuation scenarios, got {len(valuation_template)}")
    require(len(web_traffic) == 6, f"expected 6 web traffic benchmark rows, got {len(web_traffic)}")
    expected_web_ids = ["21", "23", "26", "28", "29", "30"]
    require([row["source_row_number"] for row in web_traffic] == expected_web_ids,
            "web traffic benchmarks must map to the six P1 web source rows in source order")
    for row in web_traffic:
        require(row["metric"] == "estimated visits" and row["period"] == "Nov 2026",
                "web traffic benchmark must remain labelled as November 2026 estimated visits")
        visits = float(row["all_country_visits_m"])
        share = float(row["india_share_pct"])
        india_visits = float(row["india_visits_estimate_m"])
        desktop = float(row["desktop_share_pct"])
        mobile = float(row["mobile_share_pct"])
        require(visits > 0 and 0 <= share <= 100 and india_visits >= 0,
                "web traffic benchmark contains invalid visit/share values")
        require(abs(india_visits - visits * share / 100) <= 0.02,
                "India visits estimate does not reconcile to all-country visits and India share")
        require(abs(desktop + mobile - 100) <= 0.02,
                "desktop and mobile shares must sum to 100%")
        require(row["source_url"].startswith("https://"),
                "web traffic benchmark source URL must use HTTPS")
    require(len(contacts) == 11, f"expected 11 P1 contact scopes, got {len(contacts)}")
    require(len(tracker) == 11, f"expected 11 P1 response rows, got {len(tracker)}")

    src_names = [r["property_name"] for r in source]
    validate_source_row_links(source, normalized, phase2, audience, evidence_tracker, qualification, register)
    norm = index_rows(normalized, "source_row_number", "normalized inventory")
    require([r["source_property_name"] for r in phase2] == src_names, "Phase 2 baseline names/order differ from source inventory")
    for i, (src, baseline) in enumerate(zip(source, phase2), start=1):
        require(src["property_name"] == baseline["source_property_name"], f"row {i}: source property changed")
        source_cpm = int(src["cpm_inr"])
        source_users = int(src["monthly_users"].replace(",", ""))
        require(source_cpm > 0 and source_users > 0, f"row {i}: source CPM and monthly-user values must be positive")
        require(source_cpm == int(baseline["source_cpm_inr"]), f"row {i}: source CPM changed")
        require(source_users == int(baseline["source_monthly_users"]), f"row {i}: source monthly-user value changed")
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
    for contact, response in zip(contacts, tracker):
        require(bool(contact["official_contact_or_route"].strip()) and bool(response["contact_route"].strip()),
                "P1 contact route missing for " + contact["property"])
    buyer = read_csv(ROOT / "data/phase3_buyer_evaluation_template.csv")
    shortlist = read_csv(ROOT / "data/phase3_buyer_priority_shortlist.csv")
    expected_p1_ids = [r["source_row_number"] for r in register if r["priority"] == "P1"]
    require([r["source_row_number"] for r in buyer] == expected_p1_ids, "buyer evaluation template rows do not match P1 register")
    require([r["source_row_number"] for r in shortlist] == expected_p1_ids, "buyer shortlist rows do not match P1 register")
    for label, rows in (("P1 buyer evaluation", buyer), ("P1 shortlist", shortlist)):
        for row in rows:
            number = row["source_row_number"]
            src = source[int(number)-1]
            canonical = norm[number].get("canonical_property_name_provisional")
            require((row.get("property") or "") in {src["property_name"], canonical}, f"{label}: property mismatch")
            require((row.get("inventory_type") or "") == src["type"], f"{label}: inventory type mismatch")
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
        "normalized_rows": len(normalized),
        "phase2_baseline_rows": len(phase2),
        "audience_evidence_rows": len(audience),
        "phase3_evidence_tracker_rows": len(evidence_tracker),
        "qualification_rows": len(qualification),
        "final_decision_rows": len(register),
        "priority_distribution": dict(priorities),
        "p1_contact_scopes": len(contacts),
        "p1_response_tracker_rows": len(tracker),
        "rate_card_template_rows": len(rate_template),
        "valuation_scenario_rows": len(valuation_template),
        "web_traffic_benchmark_rows": len(web_traffic),
        "commercially_qualified_rows": 0,
        "note": "All 30 original records are accounted for. External evidence gates remain open."
    }
    out = ROOT / "data/phase3_validation_summary.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
