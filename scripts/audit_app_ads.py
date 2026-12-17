#!/usr/bin/env python3
"""Fetch explicitly mapped app-ads.txt endpoints and parse seller declarations.

This checks the declared file only. It does not establish that an app identifier,
bundle, seller or declaration applies to a particular India bid request.
"""
import csv
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "supply_chain_audit" / "app_ads_endpoints.csv"
OUT = ROOT / "data" / "supply_chain_audit"
SNAPSHOTS = OUT / "app_ads_snapshots"
USER_AGENT = "IndianAdInventoryExplorer-Research/1.0 (+https://github.com/vaidyad18/indian-ad-inventory-explorer)"
TIMEOUT_SECONDS = 20
MAX_BYTES = 10 * 1024 * 1024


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


def parse_app_ads_txt(text):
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
    """Index seller objects by seller_id, retaining duplicate IDs."""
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

def fetch(url):
    safe_https_url(url)
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/plain, */*"})
    with urlopen(req, timeout=TIMEOUT_SECONDS) as response:
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError(f"Response exceeded {MAX_BYTES} bytes")
        final_url = response.geturl()
        safe_https_url(final_url)
        return {
            "status": getattr(response, "status", 200),
            "final_url": final_url,
            "content_type": response.headers.get("Content-Type", ""),
            "body": body.decode("utf-8-sig", errors="replace"),
        }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        targets = list(csv.DictReader(handle))

    checked = datetime.now(timezone.utc).isoformat()
    endpoints, declarations = [], []
    sellers_cache = {}
    for target in targets:
        url = target["app_ads_url"].strip()
        base = {
            "property": target["property"],
            "environment": target["environment"],
            "app_identifier": target["app_identifier"],
            "developer_domain": target["developer_domain"],
            "requested_url": url,
            "checked_at_utc": checked,
        }
        try:
            response = fetch(url)
            host = urlparse(response["final_url"]).hostname or target["developer_domain"]
            safe_host = re.sub(r"[^a-zA-Z0-9.-]+", "_", host)
            snapshot = SNAPSHOTS / f"{safe_host}_app-ads.txt"
            snapshot.write_text(response["body"], encoding="utf-8")
            parsed = annotate_duplicate_declarations(parse_app_ads_txt(response["body"]))
            metadata = parse_metadata_directives(response["body"])
            endpoints.append({
                **base,
                "final_url": response["final_url"],
                "endpoint_domain_status": assess_endpoint_domain(url, response["final_url"]),
                "http_status": response["status"],
                "content_type": response["content_type"],
                "line_count": len(response["body"].splitlines()),
                "seller_declaration_count": len(parsed),
                "metadata_directive_count": len(metadata),
                "unknown_metadata_directive_count": sum(not x["recognized"] for x in metadata),
                "direct_count": sum(x["relationship"] == "DIRECT" for x in parsed),
                "reseller_count": sum(x["relationship"] == "RESELLER" for x in parsed),
                "exact_duplicate_declaration_rows": sum(x["is_exact_duplicate_declaration"] for x in parsed),
                "snapshot_file": str(snapshot.relative_to(ROOT)),
                "status": "fetched" if parsed else "fetched_no_valid_seller_lines",
                "error": "",
            })
            for row in parsed:
                system = row["ad_system_domain"]
                if system not in sellers_cache:
                    sellers_url = "https://" + system + "/sellers.json"
                    try:
                        seller_response = fetch(sellers_url)
                        seller_index = parse_sellers_json(seller_response["body"])
                        seller_host = urlparse(seller_response["final_url"]).hostname or system
                        safe_seller_host = re.sub(r"[^a-zA-Z0-9.-]+", "_", seller_host)
                        seller_snapshot = SNAPSHOTS / (safe_seller_host + "_sellers.json")
                        seller_snapshot.write_text(seller_response["body"], encoding="utf-8")
                        sellers_cache[system] = {"status": "fetched", "url": seller_response["final_url"], "index": seller_index, "snapshot": str(seller_snapshot.relative_to(ROOT)), "error": ""}
                    except Exception as seller_exc:
                        status = "invalid_sellers_json" if isinstance(seller_exc, json.JSONDecodeError) or (isinstance(seller_exc, ValueError) and "sellers.json must be" in str(seller_exc)) else "fetch_error"
                        sellers_cache[system] = {"status": status, "url": sellers_url, "index": {}, "snapshot": "", "error": type(seller_exc).__name__ + ": " + str(seller_exc)}
                lookup = sellers_cache[system]
                matches = lookup["index"].get(row["seller_id"], [])
                if len(matches) == 1:
                    match_status, seller = "matched", matches[0]
                elif len(matches) > 1:
                    match_status, seller = "duplicate_seller_id", {}
                elif lookup["status"] != "fetched":
                    match_status, seller = "sellers_json_unavailable", {}
                else:
                    match_status, seller = "seller_id_not_found", {}
                declarations.append({
                    **base, **row,
                    "sellers_json_status": lookup["status"],
                    "sellers_json_url": lookup["url"],
                    "seller_match_status": match_status,
                    "exact_declaration_count": row["exact_declaration_count"],
                    "is_exact_duplicate_declaration": row["is_exact_duplicate_declaration"],
                    "seller_name": seller.get("name", ""),
                    "seller_domain": seller.get("domain", ""),
                    "seller_type": seller.get("seller_type", ""),
                    "seller_record_quality": assess_seller_record(seller) if match_status == "matched" else "not_assessed",
                    "seller_domain_format_status": assess_seller_domain(seller) if match_status == "matched" else "not_assessed",
                    "owner_domains": ";".join(extract_owner_manager_domains(metadata)[0]),
                    "manager_domains": ";".join(row["domain"] + ("," + row["country"] if row["country"] else "") for row in extract_owner_manager_domains(metadata)[1]),
                    "owner_manager_alignment_status": assess_owner_manager_alignment(seller, metadata) if match_status == "matched" else "not_assessed",
                    "sellers_json_endpoint_domain_status": assess_endpoint_domain(sellers_url, lookup["url"]) if lookup["status"] == "fetched" else "not_assessed",
                    "relationship_consistency_status": assess_relationship_consistency(row["relationship"], seller) if match_status == "matched" else "not_assessed",
                    "is_confidential": seller.get("is_confidential", ""),
                    "sellers_json_snapshot": lookup["snapshot"],
                    "sellers_json_error": lookup["error"],
                })
        except Exception as exc:
            endpoints.append({
                **base, "final_url": "", "http_status": "", "content_type": "",
                "line_count": "", "seller_declaration_count": "", "direct_count": "",
                "reseller_count": "", "snapshot_file": "", "status": "fetch_error",
                "error": f"{type(exc).__name__}: {exc}",
            })

    def write_csv(path, rows):
        fields = list(rows[0]) if rows else ["property", "requested_url", "status"]
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    write_csv(OUT / "app_ads_endpoint_results.csv", endpoints)
    write_csv(OUT / "app_ads_seller_declarations.csv", declarations)
    summary = {
        "checked_at_utc": checked,
        "endpoints_attempted": len(endpoints),
        "endpoints_fetched": sum(x["status"] in {"fetched", "fetched_no_valid_seller_lines"} for x in endpoints),
        "endpoints_with_valid_seller_lines": sum(x["status"] == "fetched" for x in endpoints),
        "endpoints_failed": sum(x["status"] == "fetch_error" for x in endpoints),
        "seller_declarations": len(declarations),
        "seller_ids_matched": sum(x["seller_match_status"] == "matched" for x in declarations),
        "seller_ids_not_found": sum(x["seller_match_status"] == "seller_id_not_found" for x in declarations),
        "seller_json_unavailable": sum(x["seller_match_status"] == "sellers_json_unavailable" for x in declarations),
        "duplicate_seller_ids": sum(x["seller_match_status"] == "duplicate_seller_id" for x in declarations),
        "exact_duplicate_declaration_rows": sum(x["is_exact_duplicate_declaration"] for x in declarations),
        "seller_record_quality_counts": dict(Counter(x["seller_record_quality"] for x in declarations)),
        "relationship_consistency_counts": dict(Counter(x["relationship_consistency_status"] for x in declarations)),
        "seller_domain_format_counts": dict(Counter(x["seller_domain_format_status"] for x in declarations)),
        "owner_manager_alignment_counts": dict(Counter(x["owner_manager_alignment_status"] for x in declarations)),
        "sellers_json_endpoint_domain_counts": dict(Counter(x["sellers_json_endpoint_domain_status"] for x in declarations)),
        "app_ads_endpoint_domain_counts": dict(Counter(x.get("endpoint_domain_status", "not_assessed") for x in endpoints)),
        "scope_warning": "A parsed app-ads.txt declaration does not prove app/bundle mapping, India eligibility, sellers.json identity, bid-request routing, delivery or commercial rights.",
    }
    (OUT / "app_ads_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
