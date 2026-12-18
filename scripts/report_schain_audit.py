#!/usr/bin/env python3
"""Generate a buyer-facing Markdown summary from schain reconciliation CSV."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "supply_chain_audit" / "schain_reconciliation_results.csv"
DEFAULT_OUTPUT = ROOT / "research" / "phase3_schain_evidence_report.md"

def _value(row, key):
    return str(row.get(key) or "").strip()

def build_report(rows, generated_at=None):
    """Build a Markdown report; counts are impression-level unless noted."""
    generated_at = generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    total = len(rows)
    statuses = Counter(_value(row, "status") or "missing_status" for row in rows)
    scopes = Counter(_value(row, "declaration_scope_status") or "missing_scope_status" for row in rows)
    samples = {}
    for row in rows:
        key = (_value(row, "line_number"), _value(row, "sample_id"))
        if key not in samples:
            samples[key] = _value(row, "sample_validation_status") or "not_recorded"
    sample_statuses = Counter(samples.values())
    property_stats = defaultdict(Counter)
    ssp_stats = defaultdict(Counter)
    for row in rows:
        status = _value(row, "status") or "missing_status"
        property_stats[_value(row, "property") or "(missing)"][status] += 1
        ssp_stats[_value(row, "source_ssp") or "(not present in result CSV)"][status] += 1
    matched_nodes = sum(int(_value(row, "matched_nodes") or 0) for row in rows)
    unmatched_nodes = sum(int(_value(row, "unmatched_nodes") or 0) for row in rows)
    lines = [
        "# OpenRTB schain evidence report", "",
        f"Generated: {generated_at}", "",
        "> Buyer-side diagnostic only. A declaration match does not prove sample authenticity, India eligibility, contractual authorization, inventory ownership or delivered impressions.",
        "", "## Overall summary", "",
        f"- Impression-level schain records: **{total}**",
        f"- Distinct intake samples: **{len(samples)}**",
        f"- Metadata-valid samples: **{sample_statuses.get('valid', 0)}**",
        f"- Metadata-rejected samples: **{sample_statuses.get('invalid', 0)}**",
        f"- Seller nodes matched to declaration snapshots: **{matched_nodes}**",
        f"- Seller nodes not matched: **{unmatched_nodes}**",
        "", "## Impression status counts", "", "| Status | Count |", "|---|---:|"
    ]
    lines.extend(f"| {status} | {count} |" for status, count in sorted(statuses.items()))
    lines.extend(["", "## Declaration scope counts", "", "| Scope status | Count |", "|---|---:|"])
    lines.extend(f"| {status} | {count} |" for status, count in sorted(scopes.items()))
    for heading, groups in (("Property breakdown", property_stats), ("Source SSP breakdown", ssp_stats)):
        lines.extend(["", f"## {heading}", "", "| Name | Status | Count |", "|---|---|---:|"])
        for name in sorted(groups):
            for status, count in sorted(groups[name].items()):
                lines.append(f"| {name} | {status} | {count} |")
    lines.extend([
        "", "## Interpretation and follow-up", "",
        "- all_nodes_found_in_declaration_file means every observed (asi, sid) pair appears in the selected declaration snapshot. It is not an activation approval.",
        "- contains_undeclared_node requires the publisher or SSP to explain the seller path and provide current supporting declarations.",
        "- scope_not_found means the exact property/app declaration scope was unavailable; it must not be interpreted as proof of undeclared sellers.",
        "- incomplete_chain, invalid_or_incomplete_sample, sample_metadata_invalid, schain_missing and invalid_json require corrected or additional evidence.",
        "- Validate sellers.json identity, India targeting, publisher rights, commercial terms and delivery quality separately before any buying decision.",
        "", "## Evidence limitations", "",
        "This report summarizes only the rows supplied in the schain reconciliation CSV. It does not independently authenticate production bid requests, verify timestamps or geography, resolve seller legal entities, or establish contractual rights. The current reconciliation output preserves the source SSP label supplied with each sample. SSP labels are reported as provided and are not independently verified.",
        ""
    ])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="Schain reconciliation results CSV")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Markdown report path")
    args = parser.parse_args()
    with Path(args.input).open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit("No schain reconciliation rows found; report not written.")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_report(rows), encoding="utf-8")
    print(f"Report written: {output}")
    print(f"Impression-level records: {len(rows)}")

if __name__ == "__main__":
    main()
