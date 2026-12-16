#!/usr/bin/env python3
"""Compare supplied OpenRTB schain samples with ads.txt/app-ads.txt declarations.

Input is JSON Lines: one object per line with property and bid_request.
For app inventory, also supply environment and app_identifier so declarations
cannot be mixed across mobile, CTV, or different app packages.
This is a buyer-side comparison, not proof of inventory ownership, India
eligibility, bidstream authenticity, or commercial authorization.
"""
import argparse
import csv
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DECLARATIONS = ROOT / "data" / "supply_chain_audit" / "seller_reconciliation_results.csv"
DEFAULT_OUTPUT = ROOT / "data" / "supply_chain_audit" / "schain_reconciliation_results.csv"


def _norm(value):
    return str(value or "").strip().casefold()


def load_declared_sellers(path):
    """Load declarations keyed by property, environment and app identifier.

    Website ads.txt exports may omit environment/app_identifier. App-ads.txt
    exports include both, and are therefore kept in a separate exact scope.
    """
    declared = {}
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            prop = _norm(row.get("property"))
            environment = _norm(row.get("environment"))
            app_identifier = _norm(row.get("app_identifier"))
            asi = str(row.get("ad_system_domain") or "").strip().lower().rstrip(".")
            sid = str(row.get("seller_id") or "").strip()
            if prop and asi and sid:
                key = (prop, environment, app_identifier)
                declared.setdefault(key, set()).add((asi, sid))
    return declared


def select_declared_sellers(declared, sample):
    """Select only the declaration scope explicitly identified by a sample."""
    prop = _norm(sample.get("property"))
    environment = _norm(sample.get("environment"))
    app_identifier = _norm(sample.get("app_identifier"))
    if not prop:
        return set(), "missing_property"
    property_exists = any(key[0] == prop for key in declared)
    if not property_exists:
        return set(), "property_not_found"
    # App samples must carry both fields. Never fall back to a property-only
    # match when an app identity is partially supplied.
    if environment or app_identifier:
        if not environment or not app_identifier:
            return set(), "incomplete_app_scope"
        key = (prop, environment, app_identifier)
        if key not in declared:
            return set(), "scope_not_found"
        return declared[key], "app_scope"
    key = (prop, "", "")
    if key not in declared:
        return set(), "scope_not_found"
    return declared[key], "property_scope"


def validate_sample_metadata(sample):
    """Validate provenance and inventory metadata before seller matching."""
    if not isinstance(sample, dict):
        return ["sample_not_an_object"]
    errors = []
    required = ("property", "received_at_utc", "source_ssp", "inventory_domain", "format", "device", "geo")
    for field in required:
        if not str(sample.get(field) or "").strip():
            errors.append("missing_" + field)
    timestamp = str(sample.get("received_at_utc") or "").strip()
    if timestamp:
        try:
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                errors.append("received_at_utc_missing_timezone")
        except ValueError:
            errors.append("received_at_utc_invalid")
    geo = str(sample.get("geo") or "").strip()
    if geo and not re.fullmatch("[A-Za-z]{2}", geo):
        errors.append("geo_must_be_iso_alpha2")
    device = _norm(sample.get("device")).replace(" ", "_")
    if device in {"mobile_app", "ctv"}:
        if not str(sample.get("environment") or "").strip():
            errors.append("missing_environment")
        if not str(sample.get("app_identifier") or "").strip():
            errors.append("missing_app_identifier")
    if not isinstance(sample.get("bid_request"), dict):
        errors.append("bid_request_must_be_object")
    return errors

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


def inspect_schain(schain, declared_pairs, declaration_scope_status="matched"):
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
            "declared_in_declaration_file": is_declared,
        })

    if complete == 0 or complete is False:
        status = "incomplete_chain"
    elif problems:
        status = "invalid_or_incomplete_sample"
    elif not declared_pairs and declaration_scope_status in {
        "property_not_found", "scope_not_found", "incomplete_app_scope", "missing_property"
    }:
        status = "scope_not_found"
    elif any(not node["declared_in_declaration_file"] for node in node_results):
        status = "contains_undeclared_node"
    else:
        status = "all_nodes_found_in_declaration_file"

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
                    "line_number": line_number, "property": "", "environment": "",
                    "app_identifier": "", "source_ssp": "", "sample_id": "", "impression_id": "",
                    "schain_version": "", "complete": "", "node_count": 0,
                    "matched_nodes": 0, "unmatched_nodes": 0,
                    "declaration_scope_status": "", "sample_validation_status": "not_checked", "sample_validation_errors": "", "status": "invalid_json",
                    "problems": str(exc), "nodes_json": "[]",
                })
                continue

            if not isinstance(sample, dict):
                sample = {}
            metadata_errors = validate_sample_metadata(sample)
            metadata_status = "invalid" if metadata_errors else "valid"
            prop = str(sample.get("property", "")).strip()
            environment = str(sample.get("environment", "")).strip()
            app_identifier = str(sample.get("app_identifier", "")).strip()
            source_ssp = str(sample.get("source_ssp", "")).strip()
            sample_id = str(sample.get("sample_id", line_number))
            declared_pairs, scope_status = select_declared_sellers(declared, sample)
            bid_request = sample.get("bid_request", {})
            chains = list(extract_schains(bid_request))
            if not chains:
                results.append({
                    "line_number": line_number, "property": prop,
                    "environment": environment, "app_identifier": app_identifier,
                    "source_ssp": source_ssp,
                    "sample_id": sample_id, "impression_id": "",
                    "schain_version": "", "complete": "", "node_count": 0,
                    "matched_nodes": 0, "unmatched_nodes": 0,
                    "declaration_scope_status": scope_status,
                    "sample_validation_status": metadata_status,
                    "sample_validation_errors": ";".join(metadata_errors),
                    "status": "sample_metadata_invalid" if metadata_errors else "schain_missing", "problems": "No imp[].ext.schain found",
                    "nodes_json": "[]",
                })
                continue

            for impression_id, schain in chains:
                status, problems, nodes = inspect_schain(schain, declared_pairs, scope_status)
                if metadata_errors:
                    status = "sample_metadata_invalid"
                matched = sum(node["declared_in_declaration_file"] for node in nodes)
                results.append({
                    "line_number": line_number, "property": prop,
                    "environment": environment, "app_identifier": app_identifier,
                    "source_ssp": source_ssp,
                    "sample_id": sample_id, "impression_id": impression_id,
                    "schain_version": schain.get("ver", ""),
                    "complete": schain.get("complete", ""),
                    "node_count": len(nodes), "matched_nodes": matched,
                    "unmatched_nodes": len(nodes) - matched,
                    "declaration_scope_status": scope_status,
                    "sample_validation_status": metadata_status,
                    "sample_validation_errors": ";".join(metadata_errors),
                    "status": status, "problems": ";".join(problems),
                    "nodes_json": json.dumps(nodes, separators=(",", ":")),
                })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", required=True, help="JSONL file of bid-request samples")
    parser.add_argument("--declarations", default=str(DEFAULT_DECLARATIONS),
                        help="ads.txt or app-ads.txt seller declaration CSV")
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
        "warning": "A declaration match is only a text comparison. Verify sample provenance, inventory identity, geography and contract rights separately.",
    }, indent=2))


if __name__ == "__main__":
    main()
