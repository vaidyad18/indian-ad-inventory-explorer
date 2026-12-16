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

The parser extracts valid DIRECT and RESELLER declarations. It does not reconcile sellers.json or prove the app identifier is mapped to that file, that a declaration is valid for India, or that a seller appeared in a real bid request. Use actual bid-request schain samples for transaction-path checks.

A successful HTTP response with zero valid seller lines is recorded separately from a parsed seller file. A failed request is not evidence that the publisher has no authorized sellers.
