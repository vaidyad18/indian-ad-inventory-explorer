#!/usr/bin/env python3
"""Fetch explicitly mapped app-ads.txt endpoints and parse seller declarations.

This checks the declared file only. It does not establish that an app identifier,
bundle, seller or declaration applies to a particular India bid request.
"""
import csv
import json
import re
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


def safe_https_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError(f"Only credential-free HTTPS endpoints are allowed: {url!r}")
    return url


def parse_app_ads_txt(text):
    rows = []
    for line_number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 3:
            continue
        system, seller_id, relationship = parts[:3]
        if not system or not seller_id or relationship.upper() not in {"DIRECT", "RESELLER"}:
            continue
        rows.append({
            "line_number": line_number,
            "ad_system_domain": system.lower().rstrip("."),
            "seller_id": seller_id,
            "relationship": relationship.upper(),
            "certification_authority_id": parts[3] if len(parts) > 3 else "",
        })
    return rows


def parse_sellers_json(payload):
    """Index seller objects by seller_id, retaining duplicate IDs."""
    data = json.loads(payload)
    sellers = data.get("sellers", []) if isinstance(data, dict) else []
    index = {}
    for seller in sellers:
        if not isinstance(seller, dict) or not seller.get("seller_id"):
            continue
        index.setdefault(str(seller["seller_id"]), []).append(seller)
    return index

def fetch(url):
    safe_https_url(url)
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/plain, */*"})
    with urlopen(req, timeout=TIMEOUT_SECONDS) as response:
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError(f"Response exceeded {MAX_BYTES} bytes")
        return {
            "status": getattr(response, "status", 200),
            "final_url": response.geturl(),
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
            parsed = parse_app_ads_txt(response["body"])
            endpoints.append({
                **base,
                "final_url": response["final_url"],
                "http_status": response["status"],
                "content_type": response["content_type"],
                "line_count": len(response["body"].splitlines()),
                "seller_declaration_count": len(parsed),
                "direct_count": sum(x["relationship"] == "DIRECT" for x in parsed),
                "reseller_count": sum(x["relationship"] == "RESELLER" for x in parsed),
                "snapshot_file": str(snapshot.relative_to(ROOT)),
                "status": "fetched" if parsed else "fetched_no_valid_seller_lines",
                "error": "",
            })
            for row in parsed:
                declarations.append({
                    **base,
                    **row,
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
        "scope_warning": "A parsed app-ads.txt declaration does not prove app/bundle mapping, India eligibility, sellers.json identity, bid-request routing, delivery or commercial rights.",
    }
    (OUT / "app_ads_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
