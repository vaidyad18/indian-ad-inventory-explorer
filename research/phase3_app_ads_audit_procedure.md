# App-ads.txt audit procedure

The repository now has a separate app-ads.txt audit input because app declarations must be mapped to a specific app environment and developer domain. Do not mix app-ads endpoints into the website ads.txt tracker.

## Current input scope

`data/supply_chain_audit/app_ads_endpoints.csv` contains three Android mobile app mappings whose package IDs and developer domains were found in the reviewed Google Play listings:
- JioHotstar: `in.startv.hotstar` / `hotstar.com`
- ZEE5: `com.graymatrix.did` / `zee5.com`
- Aaj Tak News – AajTak Live TV: `com.aajtak.tv` / `aajtak.in`

This is not a CTV app inventory. Do not add Samsung Tizen, Android TV or Google TV endpoints until the platform owner confirms the exact bundle/package identifier and canonical developer domain for that environment.

## Run

From the repository root:

```bash
python scripts/audit_app_ads.py
```

The script fetches only HTTPS URLs explicitly listed in the input CSV, stores point-in-time snapshots under `data/supply_chain_audit/app_ads_snapshots/`, and writes:
- `app_ads_endpoint_results.csv`
- `app_ads_seller_declarations.csv`
- `app_ads_summary.json`

The parser extracts valid DIRECT and RESELLER declarations, fetches each declared ad system's sellers.json once, and classifies seller IDs as `matched`, `seller_id_not_found`, `duplicate_seller_id` or `sellers_json_unavailable`. Seller snapshots are retained alongside app-ads snapshots. A match means only that the ID resolves to one seller object in the fetched public file. It does not prove the app identifier is mapped to that file, India eligibility, contractual authorization or that a seller appeared in a real bid request. Use actual bid-request schain samples for transaction-path checks.

A successful HTTP response with zero valid seller lines is recorded separately from a parsed seller file. A failed request is not evidence that the publisher has no authorized sellers.


## Recorded run result (16 December 2026, 19:23 UTC)

The three configured Android endpoints were checked:
- JioHotstar: HTTP 200; 1,077 valid declarations (319 DIRECT, 758 RESELLER).
- ZEE5: HTTP 403; no declarations retrieved. Treat this as an access restriction, not proof that the file or authorized sellers do not exist.
- Aaj Tak News – AajTak Live TV: HTTP 200; 662 valid declarations (116 DIRECT, 546 RESELLER).

Across the two fetched files (1,739 declarations total), sellers.json reconciliation returned 1,157 unique matches, 328 IDs not found, 228 lookups unavailable and 26 duplicate IDs. These are aggregate counts, not per-app match rates. The run is Android mobile only; no CTV bundle mapping or actual bid-request routing is established. Structured outputs are committed in the same directory. Raw individual snapshots may be retained locally as supporting evidence and need not be committed one by one.
