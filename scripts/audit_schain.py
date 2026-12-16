#!/usr/bin/env python3
"""Compare supplied OpenRTB schain samples with publisher ads.txt declarations.

Input is JSON Lines: one object per line with a property label and bid_request.
This is a buyer-side reconciliation aid, not proof of inventory ownership,
India eligibility, bidstream authenticity, or commercial authorization.
"""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DECLARATIONS = ROOT / "data" / "supply_chain_audit" / "seller_reconciliation_results.csv"
DEFAULT_OUTPUT = ROOT / "data" / "supply_chain_audit" / "schain_reconciliation_results.csv"


def load_declared_sellers(path):
    declared = {}
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            prop = (row.get("property") or "").strip().casefold()
            asi = (row.get("ad_system_domain") or "").strip().lower().rstrip(".")
            sid = (row.get("seller_id") or "").strip()
            if prop and asi and sid:
                declared.setdefault(prop, set()).add((asi, sid))
    return declared


def extract_schains(bid_request):
    """Yield (impression_id, schain) from standard imp[].ext.schain locations."""
    if not isinstance(bid_request, dict):
        return
    impressions = bid_request.get("imp", [])
    if not isinstance(impressions, list):
        return
    for index, impression in enumerate(impressions):
        if not isinstance(impression, dict):
            continue
        ext = impression.get("ext", {})
        if isinstance(ext, dict) and isinstance(ext.get("schain"), dict):
            yield str(impression.get("id", index)), ext["schain"]


def inspect_schain(schain, declared_pairs):
    ver = str(schain.get("ver", ""))
    complete = schain.get("complete")
    nodes = schain.get("nodes")
    problems = []
    node_results = []
    if ver != "1.0":
        problems.append("unsupported_or_missing_schain_version")
    if complete not in (0, 1, False, True):
        problems.append("invalid_or_missing_complete_flag")
    if not isinstance(nodes, list) or not nodes:
        problems.append("missing_or_empty_nodes")
        nodes = []

    for position, node in enumerate(nodes, start=1):
        if not isinstance(node, dict):
            problems.append(f"node_{position}_not_an_object")
            continue
        asi = str(node.get("asi", "")).strip().lower().rstrip(".")
        sid = str(node.get("sid", "")).strip()
        hp = node.get("hp")
        if not asi or not sid:
            problems.append(f"node_{position}_missing_asi_or_sid")
        if hp not in (0, 1, False, True):
            problems.append(f"node_{position}_invalid_or_missing_hp")
        is_declared = bool(asi and sid and (asi, sid) in declared_pairs)
        node_results.append({
            "position": position,
            "asi": asi,
            "sid": sid,
            "hp": hp,
            "seller_name": node.get("name", ""),
            "seller_domain": node.get("domain", ""),
            "declared_in_ads_txt": is_declared,
        })

    if complete == 0 or complete is False:
        status = "incomplete_chain"
    elif problems:
        status = "invalid_or_incomplete_sample"
    elif any(not node["declared_in_ads_txt"] for node in node_results):
        status = "contains_undeclared_node"
    else:
        status = "all_nodes_found_in_ads_txt"

    return status, problems, node_results


def audit_samples(samples_path, declarations_path):
    declared = load_declared_sellers(declarations_path)
    results = []
    with Path(samples_path).open(encoding="utf-8-sig") as handle:
        for line_number, raw in enumerate(handle, start=1):
            if not raw.strip():
                continue
            try:
                sample = json.loads(raw)
            except json.JSONDecodeError as exc:
                results.append({
                    "line_number": line_number, "property": "", "sample_id": "",
                    "impression_id": "", "schain_version": "", "complete": "",
                    "node_count": 0, "matched_nodes": 0, "unmatched_nodes": 0,
                    "status": "invalid_json", "problems": str(exc),
                    "nodes_json": "[]",
                })
                continue

            prop = str(sample.get("property", "")).strip()
            sample_id = str(sample.get("sample_id", line_number))
            bid_request = sample.get("bid_request", {})
            chains = list(extract_schains(bid_request))
            if not chains:
                results.append({
                    "line_number": line_number, "property": prop,
                    "sample_id": sample_id, "impression_id": "",
                    "schain_version": "", "complete": "", "node_count": 0,
                    "matched_nodes": 0, "unmatched_nodes": 0,
                    "status": "schain_missing", "problems": "No imp[].ext.schain found",
                    "nodes_json": "[]",
                })
                continue

            for impression_id, schain in chains:
                status, problems, nodes = inspect_schain(
                    schain, declared.get(prop.casefold(), set())
                )
                matched = sum(node["declared_in_ads_txt"] for node in nodes)
                results.append({
                    "line_number": line_number, "property": prop,
                    "sample_id": sample_id, "impression_id": impression_id,
                    "schain_version": schain.get("ver", ""),
                    "complete": schain.get("complete", ""),
                    "node_count": len(nodes), "matched_nodes": matched,
                    "unmatched_nodes": len(nodes) - matched, "status": status,
                    "problems": ";".join(problems),
                    "nodes_json": json.dumps(nodes, separators=(",", ":")),
                })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", required=True, help="JSONL file of bid-request samples")
    parser.add_argument("--declarations", default=str(DEFAULT_DECLARATIONS),
                        help="seller_reconciliation_results.csv from the ads.txt audit artifact")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    args = parser.parse_args()

    results = audit_samples(args.samples, args.declarations)
    if not results:
        raise SystemExit("No samples found; no output written.")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    counts = {}
    for row in results:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print(json.dumps({
        "impression_schains_audited": len(results),
        "status_counts": counts,
        "output": str(output),
        "warning": "A declared-node match is only a text comparison. Verify source authenticity, inventory context, geography and contract rights separately.",
    }, indent=2))


if __name__ == "__main__":
    main()
