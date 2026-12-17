#!/usr/bin/env python3
"""Build a consolidated, evidence-safe Phase 3 buyer dashboard."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def build_dashboard(register, tracker, quote_rows, buyer_rows):
    priorities = Counter(row.get("priority", "") for row in register)
    dispositions = Counter()
    for row in register:
        value = (row.get("current_disposition") or "").lower()
        if "hold" in value:
            dispositions["hold"] += 1
        elif "exclude" in value:
            dispositions["exclude_or_unresolved"] += 1
        elif row.get("priority") == "P2":
            dispositions["conditional_investigation"] += 1
        elif row.get("priority") == "P1":
            dispositions["p1_outreach_priority"] += 1

    contact_status = Counter(row.get("contact_status", "") for row in tracker)
    response_status = Counter(row.get("response_status", "") for row in tracker)
    quotes_received = sum(bool((row.get("quote_source") or "").strip() or
                               (row.get("quoted_rate") or "").strip() or
                               (row.get("source_document") or "").strip())
                          for row in quote_rows)
    buyer_completed = sum(
        all((row.get(field) or "").strip() for field in (
            "audience_score_0_5", "price_score_0_5", "delivery_score_0_5",
            "supply_chain_score_0_5", "commercial_terms_score_0_5",
            "format_targeting_score_0_5"))
        for row in buyer_rows
    )
    gates_passed = sum(
        all((row.get(field) or "").strip().lower() == "pass" for field in (
            "india_inventory_rights_gate", "delivery_reporting_gate",
            "supply_chain_authorization_gate", "commercial_terms_gate"))
        for row in buyer_rows
    )
    p1 = [
        f'{row.get("property", "")} ({row.get("inventory_type", "")})'
        for row in register if row.get("priority") == "P1"
    ]
    return {
        "source_rows": len(register),
        "priority_distribution": {key: priorities.get(key, 0) for key in ("P1", "P2", "P3")},
        "disposition_distribution": dict(dispositions),
        "commercially_qualified_rows": sum(
            row.get("commercially_qualified") == "Yes" for row in register),
        "p1_scopes": p1,
        "p1_tracker_rows": len(tracker),
        "outreach_contact_status": dict(contact_status),
        "publisher_response_status": dict(response_status),
        "quote_intake_rows": len(quote_rows),
        "quotes_with_source_or_rate": quotes_received,
        "buyer_evaluation_rows": len(buyer_rows),
        "buyer_evaluations_with_all_scores": buyer_completed,
        "buyer_evaluations_with_all_hard_gates_passed": gates_passed,
        "activation_note": "P1 is an outreach priority, not purchase approval. Public evidence scores and weighted offer scores cannot override missing hard gates."
    }


def render_markdown(data):
    lines = [
        "# Phase 3 Buyer Dashboard",
        "",
        "> Generated from the repository's current CSV records. Blank inputs are reported as pending, not inferred.",
        "",
        "## Portfolio status",
        "",
        f'- Source records: **{data["source_rows"]}**',
        f'- Priority distribution: **P1 {data["priority_distribution"]["P1"]} / P2 {data["priority_distribution"]["P2"]} / P3 {data["priority_distribution"]["P3"]}**',
        f'- Commercially qualified for activation: **{data["commercially_qualified_rows"]}**',
        "",
        "## Current work queues",
        "",
        f'- P1 outreach scopes prepared: **{data["p1_tracker_rows"]}**',
        f'- Outreach status: `{json.dumps(data["outreach_contact_status"], sort_keys=True)}`',
        f'- Publisher response status: `{json.dumps(data["publisher_response_status"], sort_keys=True)}`',
        f'- Quote intake rows: **{data["quote_intake_rows"]}**; rows with a source or quoted rate: **{data["quotes_with_source_or_rate"]}**',
        f'- Buyer evaluation rows: **{data["buyer_evaluation_rows"]}**; fully scored: **{data["buyer_evaluations_with_all_scores"]}**; all hard gates passed: **{data["buyer_evaluations_with_all_hard_gates_passed"]}**',
        "",
        "## P1 shortlist",
        "",
    ]
    lines.extend(f"- {item}" for item in data["p1_scopes"])
    lines += [
        "",
        "## Interpretation and guardrails",
        "",
        data["activation_note"],
        "",
        "A quote is counted only when its source, quoted rate or source document is populated. A buyer evaluation is counted as fully scored only when all six score fields are populated. Hard-gate completion requires all four gates to be explicitly marked `pass`.",
        "",
        "No publisher outreach, response, quote, delivery report or production schain sample is assumed from an empty template.",
        ""
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register", type=Path, default=ROOT / "data/phase3_final_decision_register.csv")
    parser.add_argument("--tracker", type=Path, default=ROOT / "data/phase3_p1_publisher_response_tracker.csv")
    parser.add_argument("--quotes", type=Path, default=ROOT / "data/phase3_rate_card_comparison_template.csv")
    parser.add_argument("--buyer-evaluations", type=Path, default=ROOT / "data/phase3_buyer_evaluation_template.csv")
    parser.add_argument("--json-output", type=Path, default=ROOT / "data/phase3_dashboard_summary.json")
    parser.add_argument("--markdown-output", type=Path, default=ROOT / "research/PHASE3_BUYER_DASHBOARD.md")
    args = parser.parse_args()

    data = build_dashboard(
        read_csv(args.register), read_csv(args.tracker),
        read_csv(args.quotes), read_csv(args.buyer_evaluations))
    if data["source_rows"] != 30 or data["priority_distribution"] != {"P1": 11, "P2": 6, "P3": 13}:
        raise SystemExit("Dashboard input integrity check failed: expected 30 rows and P1/P2/P3 = 11/6/13.")
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    args.markdown_output.write_text(render_markdown(data), encoding="utf-8")
    print(json.dumps(data, indent=2))
    print(f"Markdown dashboard: {args.markdown_output}")
    print(f"JSON summary: {args.json_output}")


if __name__ == "__main__":
    main()
