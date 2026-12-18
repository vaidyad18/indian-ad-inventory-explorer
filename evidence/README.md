# Supply-chain evidence archive

This folder contains point-in-time public-file checks and supporting datasets for the Indian ad inventory review. The files are retained to make the research trail auditable and to distinguish public declarations from verified transaction-level supply.

## Contents

- `data/supply_chain_audit/ads_txt_endpoint_results.csv`: results from website ads.txt endpoint checks.
- `data/supply_chain_audit/app_ads_endpoints.csv`: app-ads.txt endpoint input register.
- `data/supply_chain_audit/app_ads_endpoint_results.csv`: app-ads.txt endpoint check results.
- `data/supply_chain_audit/app_ads_seller_declarations.csv`: parsed seller declarations from fetched app-ads.txt / sellers.json evidence.
- `data/supply_chain_audit/app_ads_summary.json` and `summary.json`: aggregate audit outputs.
- `data/supply_chain_audit/property_reconciliation_summary.csv`: property-level reconciliation summary.
- `data/supply_chain_audit/schain_sample_intake_template.jsonl`: template for buyer/SSP-provided OpenRTB SupplyChain samples.

The property evidence tracker is `data/evidence_tracker.csv`. Research interpretation and dated audit notes are under `research/`. Reproducible audit utilities are under `scripts/`.

## Important limitations

These are historical snapshots, not live verification. A public ads.txt, app-ads.txt or sellers.json declaration does not prove that a seller handled a specific bid request, that inventory is India-eligible, that traffic is valid, or that a property is commercially approved. No publisher outreach or production bidstream validation is implied. Unmatched seller IDs are reconciliation questions, not proof of fraud.

The SupplyChain intake file is a template, not a production bidstream sample. Do not infer a verified transaction path from the presence of public seller declarations alone.
