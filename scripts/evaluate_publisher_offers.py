#!/usr/bin/env python3
"""Score buyer-side publisher offers using evidence-backed ratings and hard qualification gates."""
import argparse
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "phase3_buyer_evaluation_template.csv"
DEFAULT_OUTPUT = ROOT / "data" / "phase3_buyer_evaluation_results.csv"
WEIGHTS = {
    "audience": 25,
    "price": 20,
    "delivery": 20,
    "supply_chain": 20,
    "commercial_terms": 10,
    "format_targeting": 5,
}
SCORE_FIELDS = {key: f"{key}_score_0_5" for key in WEIGHTS}
GATES = (
    "india_inventory_rights_gate",
    "delivery_reporting_gate",
    "supply_chain_authorization_gate",
    "commercial_terms_gate",
)
VALID_GATE_STATES = {"pass", "fail", "pending"}


def score_row(row):
    out = dict(row)
    points = {}
    missing = []
    invalid = []
    for dimension, field in SCORE_FIELDS.items():
        raw = (row.get(field) or "").strip()
        evidence_field = field.replace("_score_0_5", "_evidence")
        if not raw:
            missing.append(field)
            continue
        if not (row.get(evidence_field) or "").strip():
            missing.append(evidence_field)
        try:
            value = float(raw)
        except ValueError:
            invalid.append(f"{field} must be numeric from 0 to 5")
            continue
        if not math.isfinite(value):
            invalid.append(f"{field} must be finite")
            continue
        if not 0 <= value <= 5:
            invalid.append(f"{field} must be between 0 and 5")
            continue
        points[dimension] = value / 5 * WEIGHTS[dimension]

    gate_states = {gate: (row.get(gate) or "pending").strip().lower() for gate in GATES}
    for gate, state in gate_states.items():
        if state not in VALID_GATE_STATES:
            invalid.append(f"{gate} must be one of {', '.join(sorted(VALID_GATE_STATES))}")

    out.update({f"{name}_weighted_points": round(points.get(name, 0), 2) for name in WEIGHTS})
    complete = not missing and not invalid
    total = round(sum(points.values()), 2) if complete else ""
    failed = [gate for gate, state in gate_states.items() if state == "fail"]
    pending = [gate for gate, state in gate_states.items() if state == "pending"]
    if invalid:
        status = "invalid_input"
    elif failed:
        status = "blocked_gate_failed"
    elif missing:
        status = "insufficient_scoring_evidence"
    elif pending:
        status = "review_required_pending_gates"
    elif total >= 80:
        status = "buyer_shortlist_candidate"
    elif total >= 65:
        status = "conditional_candidate"
    else:
        status = "do_not_prioritize"

    out["weighted_score_100"] = total
    out["evaluation_status"] = status
    out["failed_gates"] = "; ".join(failed)
    out["pending_gates"] = "; ".join(pending)
    out["validation_errors"] = "; ".join(invalid)
    out["qualification_note"] = (
        "A score never overrides a failed or pending hard gate. Candidate status is not purchase approval; "
        "confirm contract, delivery, legal rights and live supply path."
    )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    with args.input.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = list(reader.fieldnames or []) + [
            *(f"{name}_weighted_points" for name in WEIGHTS),
            "weighted_score_100", "evaluation_status", "failed_gates",
            "pending_gates", "validation_errors", "qualification_note",
        ]
    results = [score_row(row) for row in rows]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    counts = {}
    for row in results:
        counts[row["evaluation_status"]] = counts.get(row["evaluation_status"], 0) + 1
    print(f"Evaluated {len(results)} publisher rows.")
    for status, count in sorted(counts.items()):
        print(f"{status}: {count}")
    print(f"Results: {args.output}")


if __name__ == "__main__":
    main()
