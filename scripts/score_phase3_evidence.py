#!/usr/bin/env python3
"""Score inventory evidence coverage; this is not a media-quality or activation score."""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "data" / "phase2_inventory_review.csv"
DEFAULT_TRACKER = ROOT / "data" / "phase3_evidence_tracker.csv"
DEFAULT_OUTPUT = ROOT / "data" / "phase3_evidence_scores.csv"
DEFAULT_REPORT = ROOT / "research" / "phase3_evidence_scoring_report.md"

def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))

def score_record(source, tracker=None):
    tracker = tracker or {}
    status = (source.get("phase2_status") or "").lower()
    confidence = (source.get("evidence_confidence") or "").lower()
    evidence = " ".join([
        source.get("verified_evidence_and_findings", ""),
        source.get("audience_metric_assessment", ""),
        tracker.get("notes", ""),
    ]).lower()
    supply = (tracker.get("supply_chain_status") or "").lower()
    prop_type = (source.get("source_type") or "").lower()

    identity = {"high": 20, "medium": 14, "low": 6}.get(confidence, 8)
    if any(x in status for x in ("ambiguous", "identity_conflict")):
        identity = min(identity, 4)
    if "aggregator" in status or "device_or_distribution" in status or "blocking_product" in status:
        identity = min(identity, 10)

    if any(x in status for x in ("verified_property_and_ad_formats", "verified_ad_formats", "publisher_advertising_confirmed", "publisher_media_kit")):
        inventory = 18
    elif any(x in status for x in ("publisher_advertising_contact", "rate_card_available")):
        inventory = 15
    elif "app_listing" in status or "global_ad_supported" in status:
        inventory = 7
    elif "aggregator" in status or "device_or_distribution" in status or "blocking_product" in status:
        inventory = 0
    elif "ad_supply_unverified" in status or "not_established" in status:
        inventory = 2
    else:
        inventory = 5
    if "ad formats" in evidence and inventory:
        inventory = min(20, inventory + 2)

    audience = 0
    if "comscore" in evidence and any(x in evidence for x in ("march 2026", "2026", "2025", "2024")):
        audience = 17
    elif "annual report" in evidence and ("monthly active" in evidence or "mau" in evidence):
        audience = 18
    elif "google analytics" in evidence or "monthly active users" in evidence or "average monthly" in evidence:
        audience = 12
    elif "downloads" in evidence:
        audience = 2
    elif "audience" in evidence and ("claim" in evidence or "users" in evidence):
        audience = 5
    # Explicit scope caveats override broad keyword matches such as annual report + MAU.
    if (re.search(r"\bnot\b.{0,80}\b(mau|monthly active users|monthly unique visitors)\b", evidence)
            or "not independently validated" in evidence
            or "not india" in evidence
            or "not property-specific" in evidence
            or "not app-only" in evidence
            or "not website-only" in evidence):
        audience = min(audience, 8)
    if "downloads are" in evidence or "downloads not" in evidence or "cumulative" in evidence:
        audience = min(audience, 3)
    if any(x in status for x in ("aggregator", "device_or_distribution", "blocking_product", "ambiguous")):
        audience = 0
    if prop_type == "ctv" and "android mobile" in evidence:
        audience = min(audience, 4)

    commercial = 0
    if "rate_card_available" in status:
        commercial = 12
    elif "publisher_advertising_confirmed" in status or "publisher_media_kit" in status:
        commercial = 8
    elif "advertising_contact_confirmed" in status:
        commercial = 6
    elif "pricing_models" in status or "third_party_rates" in status:
        commercial = 4
    elif "publisher" in status:
        commercial = 3
    if "package_pricing_not_cpm" in status:
        commercial = min(commercial, 8)
    if "no numeric" in evidence or ("rate card" in evidence and "not" in evidence):
        commercial = min(commercial, 6)
    if "aggregator" in status or "device_or_distribution" in status or "blocking_product" in status:
        commercial = 0

    public_file = 0
    if "fetched" in supply or "live_ads_txt" in supply or "public_file_audit" in supply:
        public_file = 8
    elif "endpoint" in supply and "not_checked" not in supply:
        public_file = 3
    elif tracker.get("public_supply_chain_endpoint"):
        public_file = 2
    if "app_ads" in supply and "fetched" in supply:
        public_file = 7
    if prop_type == "ctv" and ("android" in supply or "mapping_unverified" in supply):
        public_file = min(public_file, 2)
    sellers_json = 3 if "reconciled" in supply or "seller_reconciliation" in supply else 0
    if "partial" in supply:
        sellers_json = 2
    schain = 0  # No genuine production samples received.
    supply_score = min(11, public_file + sellers_json + schain)

    total = identity + inventory + audience + commercial + supply_score
    blockers = []
    if audience < 12: blockers.append("India audience metric not sufficiently comparable")
    if commercial < 8:
        blockers.append("Publisher buying route or pricing evidence is weak")
    if "rate_card_available" not in status or "package_pricing_not_cpm" in status:
        blockers.append("Current comparable property-specific CPM/package terms still require confirmation")
    if supply_score < 11: blockers.append("Public seller path incomplete and/or no production schain")
    if "ctv" in prop_type: blockers.append("Exact CTV bundle and India scope require validation")
    if any(x in status for x in ("aggregator", "device_or_distribution", "blocking_product", "ambiguous")):
        blockers.append("Inventory identity/independent sellable supply unresolved")
    band = "Strong public evidence" if total >= 70 else "Moderate public evidence" if total >= 50 else "Limited public evidence"
    return {
        "source_row_number": source.get("source_row_number", ""),
        "property": source.get("source_property_name", ""),
        "inventory_type": source.get("source_type", ""),
        "identity_score_20": identity,
        "inventory_score_20": inventory,
        "audience_score_25": audience,
        "commercial_score_15": commercial,
        "supply_chain_score_20": supply_score,
        "evidence_score_100": total,
        "evidence_band": band,
        "commercially_qualified": "No",
        "key_gaps": "; ".join(dict.fromkeys(blockers)) or "Production delivery evidence still required",
    }

def build_scores(sources, trackers):
    source_ids = [str(row.get("source_row_number", "")).strip() for row in sources]
    tracker_ids = [str(row.get("source_row_number", "")).strip() for row in trackers]
    if any(not value for value in source_ids + tracker_ids):
        raise ValueError("Source and tracker rows must have non-blank source_row_number values")
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("Duplicate source_row_number in source records")
    if len(set(tracker_ids)) != len(tracker_ids):
        raise ValueError("Duplicate source_row_number in evidence tracker")
    if set(source_ids) != set(tracker_ids):
        missing = sorted(set(source_ids) - set(tracker_ids))
        unexpected = sorted(set(tracker_ids) - set(source_ids))
        raise ValueError(f"Evidence tracker row coverage mismatch; missing={missing}, unexpected={unexpected}")
    by_row = {str(x["source_row_number"]).strip(): x for x in trackers}
    for source in sources:
        number = str(source["source_row_number"]).strip()
        tracker = by_row[number]
        if tracker.get("source_property_name") != source.get("source_property_name"):
            raise ValueError(f"Source row {number}: tracker property does not match Phase 2")
        if tracker.get("source_type") != source.get("source_type"):
            raise ValueError(f"Source row {number}: tracker inventory type does not match Phase 2")
    return [score_record(row, by_row[str(row["source_row_number"]).strip()]) for row in sources]

def build_report(scores):
    lines = [
        "# Phase 3 evidence coverage scorecard", "",
        "This is a transparent evidence-completeness score, not a property-quality, reach, performance, or activation score. It rewards documented evidence and penalizes unsupported claims. A high score does not mean a property is commercially qualified.", "",
        "## Scoring rubric", "",
        "| Dimension | Weight | What earns points |",
        "|---|---:|---|",
        "| Identity | 20 | Confidence that the named property, app or service is correctly identified |",
        "| Sellable inventory | 20 | Public evidence of advertising formats and a real monetization surface |",
        "| India audience | 25 | Dated, scoped, attributable audience evidence; downloads and broad market totals earn little or nothing |",
        "| Commercial | 15 | Publisher buying route, pricing model or rate-card evidence; public marketplace estimates are not publisher quotes |",
        "| Supply chain | 20 | Public ads.txt/app-ads.txt and sellers.json evidence; production schain and delivery verification are currently absent |",
        "",
        "All records remain commercially unqualified. No genuine production schain samples were received, so no record can receive points for transaction-level path validation. A score is not a substitute for India inventory rights, rate confirmation, or delivery quality.", "",
        "## Ranked evidence coverage", "",
        "| Rank | Property | Type | Score | Band | Qualification |",
        "|---:|---|---|---:|---|---|",
    ]
    ordered = sorted(scores, key=lambda x: (-int(x["evidence_score_100"]), int(x["source_row_number"])))
    for rank, row in enumerate(ordered, 1):
        lines.append(f'| {rank} | {row["property"]} | {row["inventory_type"]} | {row["evidence_score_100"]}/100 | {row["evidence_band"]} | No |')
    lines.extend(["", "## Score interpretation", "",
        "- 70-100: Strong public evidence coverage. Still not activation approval.",
        "- 50-69: Moderate public evidence coverage; material evidence gaps remain.",
        "- 0-49: Limited public evidence coverage.",
        "- Scores are generated by deterministic rules in `scripts/score_phase3_evidence.py`; review the dimension-level CSV and source notes before using them.",
        "- Scores are not audience rankings. They must not be used to compare raw user counts across web, OTT and CTV.",
        "", "## Universal unresolved gates", "",
        "1. India-addressable impressions by property, device, format and period.",
        "2. Current property-specific net/gross commercial terms, taxes, fees and buying route.",
        "3. Publisher rights and authorized seller path for the exact inventory.",
        "4. Genuine production OpenRTB schain samples for programmatic supply.",
        "5. Independent delivery-quality evidence: viewability/VTR, IVT, frequency, and reporting.",
        "", "## Method limitations", "",
        "The model uses Phase 2 source classifications and Phase 3 evidence-tracker notes. It does not crawl or independently revalidate every source at run time. Rules are deliberately conservative and use text/status categories; scores are triage aids, not statistical probabilities. Changes to source descriptions can change scores. All original source CPM and monthly-user fields remain untouched.",
        ""])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--tracker", default=str(DEFAULT_TRACKER))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--report", default=str(DEFAULT_REPORT))
    args = parser.parse_args()
    sources, trackers = read_csv(args.source), read_csv(args.tracker)
    scores = build_scores(sources, trackers)
    if len(scores) != 30:
        raise SystemExit(f"Expected 30 source records; found {len(scores)}. No output written.")
    out = Path(args.output); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(scores[0]))
        writer.writeheader(); writer.writerows(scores)
    report = Path(args.report); report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(build_report(scores), encoding="utf-8")
    print(f"Wrote {len(scores)} evidence scores to {out}")
    print(f"Wrote ranked report to {report}")
    print("Commercially qualified: 0 (score does not grant qualification)")

if __name__ == "__main__":
    main()
