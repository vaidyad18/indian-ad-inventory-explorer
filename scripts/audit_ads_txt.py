#!/usr/bin/env python3
"""Fetch publisher ads.txt endpoints and reconcile declared seller IDs to sellers.json.

This is a point-in-time technical check, not proof of bid-request routing, ownership,
traffic quality, India targeting or commercial authorization for a particular deal.
Only endpoints explicitly listed in data/phase3_evidence_tracker.csv are fetched.
"""
import csv
import json
import re
from collections import Counter
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
TRACKER = ROOT / "data" / "phase3_evidence_tracker.csv"
OUT_DIR = ROOT / "data" / "supply_chain_audit"
SNAPSHOT_DIR = OUT_DIR / "snapshots"
USER_AGENT = "IndianAdInventoryExplorer-Research/1.0 (+https://github.com/vaidyad18/indian-ad-inventory-explorer)"
TIMEOUT_SECONDS = 20
MAX_BYTES = 10 * 1024 * 1024

def parse_ads_txt(text):
    """Parse seller records, enforcing the three required and one optional fields."""
    entries = []
    for line_number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line or "=" in line and "," not in line:
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) not in {3, 4}:
            continue
        system, seller_id, relationship = parts[:3]
        if (not normalize_domain_host(system) or not seller_id
                or any(ch.isspace() for ch in seller_id)
                or relationship.upper() not in {"DIRECT", "RESELLER"}):
            continue
        entries.append({
            "line_number": line_number,
            "ad_system_domain": normalize_domain_host(system),
            "seller_id": seller_id,
            "relationship": relationship.upper(),
            "certification_authority_id": parts[3] if len(parts) == 4 else "",
        })
    return entries


def parse_metadata_directives(text):
    """Capture recognized ads.txt variables without treating them as seller rows."""
    recognized = {"CONTACT", "SUBDOMAIN", "INVENTORYPARTNERDOMAIN", "OWNERDOMAIN", "MANAGERDOMAIN"}
    rows = []
    for line_number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line or "=" not in line:
            continue
        name, value = (part.strip() for part in line.split("=", 1))
        if not name or not value:
            continue
        rows.append({
            "line_number": line_number,
            "directive": name.upper(),
            "value": value,
            "recognized": name.upper() in recognized,
        })
    return rows


def extract_owner_manager_domains(metadata):
    """Return normalized owner domains and manager domain/country pairs."""
    owners = []
    managers = []
    for row in metadata:
        if row["directive"] == "OWNERDOMAIN":
            host = normalize_domain_host(row["value"])
            if host:
                owners.append(host)
        elif row["directive"] == "MANAGERDOMAIN":
            parts = [part.strip() for part in row["value"].split(",")]
            host = normalize_domain_host(parts[0] if parts else "")
            country = parts[1].upper() if len(parts) > 1 else ""
            if host and (not country or re.fullmatch(r"[A-Z]{2}", country)):
                managers.append({"domain": host, "country": country})
    return sorted(set(owners)), managers

def assess_owner_manager_alignment(seller, metadata, country="IN"):
    """Compare seller domain with explicit owner and applicable manager domains; review signal only."""
    if not isinstance(seller, dict):
        return "not_assessed"
    seller_domain = normalize_domain_host(seller.get("domain"))
    if not seller_domain:
        return "seller_domain_unavailable_or_invalid"
    owners, managers = extract_owner_manager_domains(metadata)
    manager_matches = [row for row in managers if row["domain"] == seller_domain and row["country"] in {"", country}]
    owner_match = bool(owners and seller_domain == owners[0])
    country_manager_match = any(row["country"] == country for row in manager_matches)
    global_manager_match = any(not row["country"] for row in manager_matches)
    if owner_match and manager_matches:
        return "matches_owner_and_manager_domain"
    if owner_match:
        return "matches_owner_domain"
    if country_manager_match:
        return "matches_manager_domain_country_specific"
    if global_manager_match:
        return "matches_manager_domain_global"
    if not owners and not managers:
        return "owner_manager_metadata_not_present"
    return "not_listed_in_owner_or_applicable_manager_metadata"

def annotate_duplicate_declarations(entries):
    """Mark exact repeated seller declarations without collapsing source lines."""
    keys = [(
        row["ad_system_domain"], row["seller_id"], row["relationship"],
        row["certification_authority_id"],
    ) for row in entries]
    counts = Counter(keys)
    seen = Counter()
    annotated = []
    for row, key in zip(entries, keys):
        seen[key] += 1
        annotated.append({
            **row,
            "exact_declaration_count": counts[key],
            "is_exact_duplicate_declaration": seen[key] > 1,
        })
    return annotated

def parse_sellers_json(payload):
    """Index seller objects by seller_id, preserving ambiguous duplicates."""
    data = json.loads(payload)
    if not isinstance(data, dict) or not isinstance(data.get("sellers"), list):
        raise ValueError("sellers.json must be a JSON object with a sellers array")
    index = {}
    for seller in data["sellers"]:
        if not isinstance(seller, dict):
            continue
        seller_id = seller.get("seller_id")
        if not isinstance(seller_id, str) or not seller_id.strip():
            continue
        index.setdefault(seller_id.strip(), []).append(seller)
    return index

def assess_seller_record(seller):
    """Classify public seller-object completeness without changing ID matching."""
    if not isinstance(seller, dict):
        return "not_assessed"
    seller_type = str(seller.get("seller_type") or "").strip().upper()
    if seller_type not in {"PUBLISHER", "INTERMEDIARY", "BOTH"}:
        return "invalid_or_missing_seller_type"
    confidential = seller.get("is_confidential")
    if not isinstance(confidential, bool):
        return "invalid_or_missing_confidentiality_flag"
    name_present = bool(str(seller.get("name") or "").strip())
    domain_present = bool(str(seller.get("domain") or "").strip())
    if confidential:
        if name_present and domain_present:
            return "confidential_flag_with_public_identity_fields"
        return "confidential_identity_fields_withheld"
    if not name_present or not domain_present:
        return "incomplete_nonconfidential_record"
    return "complete_nonconfidential_record"

def assess_relationship_consistency(relationship, seller):
    """Compare ads.txt relationship with sellers.json seller_type as a review signal only."""
    if not isinstance(seller, dict) or not seller:
        return "not_assessed"
    seller_type = str(seller.get("seller_type") or "").strip().upper()
    relationship = str(relationship or "").strip().upper()
    if relationship not in {"DIRECT", "RESELLER"} or seller_type not in {"PUBLISHER", "INTERMEDIARY", "BOTH"}:
        return "not_assessed_unknown_or_invalid_type"
    if seller_type == "BOTH":
        return "consistent_type_both"
    if relationship == "DIRECT" and seller_type == "PUBLISHER":
        return "consistent_direct_publisher"
    if relationship == "RESELLER" and seller_type == "INTERMEDIARY":
        return "consistent_reseller_intermediary"
    if relationship == "DIRECT" and seller_type == "INTERMEDIARY":
        return "review_direct_intermediary_combination"
    if relationship == "RESELLER" and seller_type == "PUBLISHER":
        return "review_reseller_publisher_combination"
    return "not_assessed_unknown_or_invalid_type"

def normalize_domain_host(value):
    """Return a normalized bare hostname, or an empty string for invalid input."""
    raw = str(value or "").strip().lower().rstrip(".")
    if not raw or "://" in raw or "/" in raw or "@" in raw or any(ch.isspace() for ch in raw):
        return ""
    try:
        parsed = urlparse("//" + raw)
        host = parsed.hostname or ""
        if not host or parsed.port is not None:
            return ""
        return host.encode("idna").decode("ascii")
    except (UnicodeError, ValueError):
        return ""

def assess_endpoint_domain(requested_url, final_url):
    """Compare requested and redirected hosts; a change is a review signal only."""
    requested_host = normalize_domain_host(urlparse(requested_url).hostname)
    final_host = normalize_domain_host(urlparse(final_url).hostname)
    if not requested_host or not final_host:
        return "invalid_endpoint_host"
    if requested_host == final_host:
        return "same_host_no_domain_redirect"
    return "cross_host_redirect_review"

def assess_seller_domain(seller):
    """Validate sellers.json domain syntax without equating it to the ad-system domain."""
    if not isinstance(seller, dict):
        return "not_assessed"
    value = seller.get("domain")
    if not value:
        return "missing_seller_domain"
    if not normalize_domain_host(value):
        return "invalid_seller_domain_format"
    return "valid_seller_domain_format"

def safe_https_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError(f"Only credential-free HTTPS endpoints are allowed: {url!r}")
    return url

def fetch(url):
    safe_https_url(url)
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/plain, application/json, */*"})
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError(f"Response exceeded {MAX_BYTES} bytes: {url}")
        final_url = response.geturl()
        safe_https_url(final_url)
        return {
            "status": getattr(response, "status", 200),
            "final_url": final_url,
            "content_type": response.headers.get("Content-Type", ""),
            "body": body.decode("utf-8-sig", errors="replace"),
        }

def snapshot_name(host, suffix):
    clean = re.sub(r"[^a-zA-Z0-9.-]+", "_", host)
    return SNAPSHOT_DIR / f"{clean}_{suffix}"

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    with TRACKER.open(newline="", encoding="utf-8-sig") as handle:
        tracker = list(csv.DictReader(handle))

    seller_cache = {}
    detail_rows = []
    endpoint_rows = []
    checked_at = datetime.now(timezone.utc).isoformat()

    for row in tracker:
        endpoint = (row.get("public_supply_chain_endpoint") or "").strip()
        if not endpoint or not endpoint.endswith("/ads.txt"):
            continue
        property_name = row.get("source_property_name", "")
        try:
            response = fetch(endpoint)
            host = urlparse(response["final_url"]).hostname or urlparse(endpoint).hostname or "unknown"
            ads_path = snapshot_name(host, "ads.txt")
            ads_path.write_text(response["body"], encoding="utf-8")
            declarations = annotate_duplicate_declarations(parse_ads_txt(response["body"]))
            metadata = parse_metadata_directives(response["body"])
            endpoint_rows.append({
                "property": property_name, "requested_url": endpoint,
                "final_url": response["final_url"], "endpoint_domain_status": assess_endpoint_domain(endpoint, response["final_url"]), "http_status": response["status"],
                "content_type": response["content_type"], "checked_at_utc": checked_at,
                "line_count": len(response["body"].splitlines()),
                "seller_declaration_count": len(declarations),
                "metadata_directive_count": len(metadata),
                "unknown_metadata_directive_count": sum(not x["recognized"] for x in metadata),
                "direct_count": sum(x["relationship"] == "DIRECT" for x in declarations),
                "reseller_count": sum(x["relationship"] == "RESELLER" for x in declarations),
                "exact_duplicate_declaration_rows": sum(x["is_exact_duplicate_declaration"] for x in declarations),
                "snapshot_file": str(ads_path.relative_to(ROOT)), "status": "fetched",
                "error": "",
            })
        except Exception as exc:
            endpoint_rows.append({
                "property": property_name, "requested_url": endpoint, "final_url": "",
                "http_status": "", "content_type": "", "checked_at_utc": checked_at,
                "line_count": "", "seller_declaration_count": "", "direct_count": "",
                "reseller_count": "", "snapshot_file": "", "status": "fetch_error",
                "error": f"{type(exc).__name__}: {exc}",
            })
            continue

        for declaration in declarations:
            system = declaration["ad_system_domain"]
            if system not in seller_cache:
                seller_url = f"https://{system}/sellers.json"
                try:
                    seller_response = fetch(seller_url)
                    seller_index = parse_sellers_json(seller_response["body"])
                    seller_path = snapshot_name(system, "sellers.json")
                    seller_path.write_text(seller_response["body"], encoding="utf-8")
                    seller_cache[system] = {
                        "status": "fetched", "index": seller_index,
                        "url": seller_response["final_url"],
                        "snapshot": str(seller_path.relative_to(ROOT)), "error": "",
                    }
                except Exception as exc:
                    seller_cache[system] = {
                        "status": "invalid_sellers_json" if isinstance(exc, json.JSONDecodeError) or (isinstance(exc, ValueError) and "sellers.json must be" in str(exc)) else "fetch_error",
                        "index": {}, "url": seller_url, "snapshot": "",
                        "error": f"{type(exc).__name__}: {exc}",
                    }
                time.sleep(0.05)

            lookup = seller_cache[system]
            matches = lookup["index"].get(declaration["seller_id"], [])
            if len(matches) == 1:
                match_status = "matched"
                seller = matches[0]
            elif len(matches) > 1:
                match_status = "duplicate_seller_id"
                seller = {}
            elif lookup["status"] != "fetched":
                match_status = "sellers_json_unavailable"
                seller = {}
            else:
                match_status = "seller_id_not_found"
                seller = {}

            detail_rows.append({
                "property": property_name, "ads_txt_url": endpoint,
                "ads_txt_line": declaration["line_number"],
                "ad_system_domain": system, "seller_id": declaration["seller_id"],
                "relationship": declaration["relationship"],
                "exact_declaration_count": declaration["exact_declaration_count"],
                "is_exact_duplicate_declaration": declaration["is_exact_duplicate_declaration"],
                "certification_authority_id": declaration["certification_authority_id"],
                "sellers_json_status": lookup["status"],
                "sellers_json_url": lookup["url"],
                "seller_match_status": match_status,
                "seller_name": seller.get("name", ""),
                "seller_domain": seller.get("domain", ""),
                "seller_type": seller.get("seller_type", ""),
                "seller_record_quality": assess_seller_record(seller) if match_status == "matched" else "not_assessed",
                "seller_domain_format_status": assess_seller_domain(seller) if match_status == "matched" else "not_assessed",
                "owner_domains": ";".join(extract_owner_manager_domains(metadata)[0]),
                "manager_domains": ";".join(row["domain"] + ("," + row["country"] if row["country"] else "") for row in extract_owner_manager_domains(metadata)[1]),
                "owner_manager_alignment_status": assess_owner_manager_alignment(seller, metadata) if match_status == "matched" else "not_assessed",
                "sellers_json_endpoint_domain_status": assess_endpoint_domain(seller_url, lookup["url"]) if lookup["status"] == "fetched" else "not_assessed",
                "relationship_consistency_status": assess_relationship_consistency(declaration["relationship"], seller) if match_status == "matched" else "not_assessed",
                "is_confidential": seller.get("is_confidential", ""),
                "checked_at_utc": checked_at,
                "sellers_json_snapshot": lookup["snapshot"],
                "error": lookup["error"],
            })

    def write_csv(path, rows):
        if not rows:
            return
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    write_csv(OUT_DIR / "ads_txt_endpoint_results.csv", endpoint_rows)
    write_csv(OUT_DIR / "seller_reconciliation_results.csv", detail_rows)
    summary = {
        "checked_at_utc": checked_at,
        "endpoints_attempted": len(endpoint_rows),
        "endpoints_fetched": sum(r["status"] == "fetched" for r in endpoint_rows),
        "endpoints_failed": sum(r["status"] != "fetched" for r in endpoint_rows),
        "seller_declarations": len(detail_rows),
        "seller_ids_matched": sum(r["seller_match_status"] == "matched" for r in detail_rows),
        "seller_ids_not_found": sum(r["seller_match_status"] == "seller_id_not_found" for r in detail_rows),
        "seller_json_unavailable": sum(r["seller_match_status"] == "sellers_json_unavailable" for r in detail_rows),
        "duplicate_seller_ids": sum(r["seller_match_status"] == "duplicate_seller_id" for r in detail_rows),
        "exact_duplicate_declaration_rows": sum(r["is_exact_duplicate_declaration"] for r in detail_rows),
        "seller_record_quality_counts": dict(Counter(r["seller_record_quality"] for r in detail_rows)),
        "relationship_consistency_counts": dict(Counter(r["relationship_consistency_status"] for r in detail_rows)),
        "seller_domain_format_counts": dict(Counter(r["seller_domain_format_status"] for r in detail_rows)),
        "owner_manager_alignment_counts": dict(Counter(r["owner_manager_alignment_status"] for r in detail_rows)),
        "sellers_json_endpoint_domain_counts": dict(Counter(r["sellers_json_endpoint_domain_status"] for r in detail_rows)),
        "ads_txt_endpoint_domain_counts": dict(Counter(r.get("endpoint_domain_status", "not_assessed") for r in endpoint_rows)),
        "scope_warning": "A sellers.json match does not prove the seller handled a real impression or that the impression was India-eligible. Validate actual bid-request schain separately.",
        "app_ads_warning": "OTT/CTV app-ads.txt checks are not attempted unless the exact developer domain is established and explicitly recorded in the tracker.",
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
