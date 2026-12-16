# Phase 3 - OpenRTB SupplyChain (schain) validation protocol

## Purpose

The ads.txt audit established that nine of ten candidate web endpoints were retrievable and that seller declarations could be partially reconciled to sellers.json. It did not observe a real bid request. This protocol defines the next evidence request and a reproducible comparison once the buyer receives genuine samples.

## Request from the DSP / SSP

For each P1 property and each proposed buying route, request at least 3-5 representative, recent OpenRTB bid-request samples, with:

- the exact publisher/property and inventory domain or app bundle;
- country targeting and confirmation the sample represents India traffic;
- device and format (web display, web video, mobile app, CTV);
- timestamp (UTC), SSP/exchange name and buying route;
- the complete `imp[].ext.schain` object, not a screenshot or a manually retyped chain;
- confirmation that identifiers are redacted consistently without altering `asi`, `sid`, `hp`, `ver` or `complete`.

Do not request personal data, user IDs, IP addresses, device IDs, bid prices or other fields unnecessary for seller-path validation. The recipient should provide a minimally redacted sample under an approved secure channel and confirm it is a real production request, not a synthetic example.

## Validation logic

Before seller matching, each sample must include `property`, `received_at_utc` with an explicit timezone, `source_ssp`, `inventory_domain`, `format`, `device`, `geo` as a two-letter country code, and `bid_request` as an object. Samples marked `mobile_app` or `ctv` must also include `environment` and `app_identifier`. Invalid metadata is reported as `sample_metadata_invalid` and must not be treated as a successful seller-path result.


1. Locate `schain` at each impression's `imp[].ext.schain`.
2. Check `ver=1.0`, `complete=1`, a non-empty `nodes` array, and required node fields `asi`, `sid`, `hp`.
3. Confirm that an exact declaration scope exists before comparing seller pairs. A missing property or app scope must be reported as `scope_not_found`, not as a list of undeclared sellers. Compare each (asi, sid) pair only after scope is established. For web, use the ads.txt seller reconciliation CSV. For Android app inventory, use `app_ads_seller_declarations.csv` and include both `environment` and `app_identifier` in the sample. The validator requires an exact property + environment + app identifier match and will not fall back to another environment.
4. Keep results per impression and per property. Do not merge different publishers, app bundles, formats, geographies or SSP routes.
5. Escalate any undeclared node, incomplete chain, missing field, unsupported version or absent sample to the DSP/SSP and publisher for written explanation.

A match means only that the pair appears in the supplied public ads.txt snapshot. It does not prove the sample is authentic, that the seller is contractually authorized for the deal, that the request was India-eligible, or that the final impression was delivered. Compare the sellers.json object and seller type as a separate step; the current parser records the public declaration comparison only.

## Tool usage

The script `scripts/audit_schain.py` reads JSON Lines with one object per line. Each object must contain `property` and `bid_request`. App samples must also contain exact `environment` and `app_identifier` values matching the app-ads declaration CSV. This prevents mobile and CTV declarations from being mixed.

The full seller-level `seller_reconciliation_results.csv` is currently retained in the downloaded GitHub Actions artifact and is not committed because it is a large row-level snapshot. Extract it from that artifact and pass it explicitly:

```bash
python scripts/audit_schain.py \
  --samples data/supply_chain_audit/schain_samples.jsonl \
  --declarations /path/to/seller_reconciliation_results.csv
```

Output: `data/supply_chain_audit/schain_reconciliation_results.csv`. The result preserves the sample's `source_ssp` label. Generate a buyer-facing Markdown summary with `python scripts/report_schain_audit.py`; pass `--input` or `--output` to override the defaults.

A blank sample template is available at `data/supply_chain_audit/schain_sample_intake_template.jsonl`. Replace the example with actual redacted production samples. Never treat the example placeholder node as evidence.

## Decision outcomes

- `all_nodes_found_in_declaration_file`: every node pair was found in this property's declaration snapshot; proceed to independent identity, sellers.json, India rights and contract checks.
- `contains_undeclared_node`: at least one node was not found in the property declaration snapshot; request explanation and current files.
- `incomplete_chain`: `complete=0`; the path is explicitly incomplete and cannot be treated as a full chain.
- `invalid_or_incomplete_sample`: required structure or node fields are missing/invalid.
- `schain_missing`: no schain was supplied for an impression.
- `scope_not_found`: no matching property/declaration scope exists, or app identity is incomplete. This is not evidence that individual sellers are undeclared.\n- `sample_metadata_invalid`: required provenance or inventory metadata is missing or malformed.
- `invalid_json`: sample line could not be parsed.

No status by itself approves inventory. Programmatic activation remains blocked until the complete transaction path, India eligibility, publisher rights, commercial terms and delivery-quality evidence are independently established.
