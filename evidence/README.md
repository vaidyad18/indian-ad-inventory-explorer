# Supply-chain evidence archive

This folder contains point-in-time public-file checks and supporting datasets for the Indian ad inventory review.

## Contents
- `ads_txt_endpoint_results.csv`: results from the website ads.txt endpoint checks.
- `app_ads_endpoint_results.csv` and `app_ads_endpoints.csv`: app-ads.txt endpoint checks and the endpoint input register.
- `app_ads_seller_declarations.csv`: parsed seller declarations from fetched app-ads.txt / sellers.json evidence.
- `app_ads_summary.json`, `summary.json`, and `phase3_property_reconciliation_summary.csv`: aggregate audit outputs.
- `schain_sample_intake_template.jsonl`: template for buyer/SSP-provided OpenRTB SupplyChain samples.

## Important limitations
These are historical snapshots, not live verification. A public ads.txt, app-ads.txt or sellers.json declaration does not prove that a seller handled a specific bid request, that inventory is India-eligible, that traffic is valid, or that a property is commercially approved. No publisher outreach or production bidstream validation is implied. Treat unmatched seller IDs as reconciliation questions, not proof of fraud.

The raw snapshots and research notes are retained in Git history as well. Audit scripts are under `scripts/audits/`.
