# Indian Ad Inventory Explorer

A research and due-diligence workspace for evaluating Indian OTT, connected-TV (CTV) and web advertising inventory.

## Project scope

The source inventory contains 30 records:
- 10 OTT properties
- 10 CTV properties
- 10 web publishers

The project preserves the original supplied CPM and monthly-user values while separately evaluating property identity, audience definitions, sellable ad formats, publisher sales routes, commercial terms and programmatic supply-chain transparency.

## Phase 3 status

**Public-source research and buyer-side prioritization are complete. External commercial validation remains open.**

- 30/30 source records have a row-level final decision.
- 11 P1 property scopes are prepared for publisher outreach.
- 6 P2 properties remain conditional investigations.
- 7 properties are on hold.
- 6 are excluded as standalone inventory or pending identity resolution.
- 0 properties are commercially qualified for activation because current property-level India ad impressions, written commercial terms, delivery reports and/or live seller-path evidence remain incomplete.

P1 is an outreach order, not an approval to buy. No publisher outreach or response is represented as completed.

Start with:
- [Phase 3 final report](research/PHASE3_FINAL_REPORT.md)
- [Final decision register](data/phase3_final_decision_register.csv)
- [Commercial qualification matrix](research/phase3_commercial_qualification_matrix.md)
- [P1 outreach pack](research/phase3_p1_publisher_outreach_pack.md)
- [P1 response tracker](data/phase3_p1_publisher_response_tracker.csv)\n- [OTT/CTV app identity review](research/phase3_ott_ctv_app_identity_review_2026-12-16.md)

## Repository layout

- `data/source_inventory.csv`: original input inventory; preserve as supplied.
- `data/normalized_inventory.csv`: Phase 1 normalized source.
- `data/phase2_inventory_review.csv`: row-level Phase 2 evidence baseline, including original CPM and monthly-user values.
- `data/phase3_evidence_tracker.csv`: Phase 3 evidence requirements and notes for all 30 rows.
- `data/phase3_commercial_qualification_matrix.csv`: buyer-side priority and disposition for all 30 rows.
- `data/phase3_final_decision_register.csv`: final per-row evidence gates and activation decision.\n- `data/phase3_public_rate_benchmarks.csv`: dated public OTT/CTV price observations, normalized CPMs and scope caveats.\n- `research/phase3_ott_ctv_audience_and_rate_benchmarks_2026-12-17.md`: India OTT/CTV audience context and buyer-side rate benchmark interpretation.
- `data/phase3_p1_publisher_outreach_contacts.csv`: official P1 enquiry routes.
- `data/phase3_p1_publisher_response_tracker.csv`: empty tracker for actual publisher responses.\n- `data/phase3_schain_sample_request_tracker.csv`: P1 tracker for requesting and validating real OpenRTB schain samples.
- `data/phase3_rate_card_comparison_template.csv`: quote capture template.
- `data/phase3_inventory_valuation_template.csv`: Low/Base/High inventory revenue input scenarios.
- `research/`: evidence reviews, methodology, outreach and final report.
- `scripts/`: audit, quote normalization, inventory valuation, ads.txt/sellers.json and app-ads.txt reconciliation utilities, and validation tools.
- `tests/test_phase3_calculators.py`: unit tests for quote normalization and revenue calculations.

## Run the tools

Run from the repository root with Python 3:

```bash
python scripts/audit_source_data.py
python scripts/normalize_publisher_quotes.py
python scripts/compare_publisher_quotes.py
python scripts/calculate_inventory_valuation.py
python scripts/evaluate_publisher_offers.py
python scripts/score_phase3_evidence.py
python scripts/build_phase3_dashboard.py
python scripts/validate_phase3.py
python scripts/audit_ads_txt.py
python -m unittest discover -s tests
```

The legacy quote normalization script reads `data/phase3_rate_card_comparison_template.csv` and writes `data/phase3_rate_card_comparison_results.csv`. The current all-in comparison workflow uses `scripts/compare_publisher_quotes.py` with `data/phase3_quote_intake_template.csv`.

The inventory valuation script reads `data/phase3_inventory_valuation_template.csv` and writes `data/phase3_inventory_valuation_results.csv`. It calculates INR scenarios only and requires positive eligible impressions and net CPM.

The validator parses every top-level data CSV and checks source-row joins across normalized inventory, Phase 2, the audience register, Phase 3 evidence tracker, qualification matrix and final decision register. It validates source IDs, source values, P1 shortlist/evaluation alignment, P1 contact-route presence, priority counts, no-outreach state and template row counts. The qualification matrix and P1 artifacts may use the documented provisional canonical property label. It writes `data/phase3_validation_summary.json`.

The ads.txt audit fetches only HTTPS endpoints already listed in the Phase 3 evidence tracker, stores point-in-time snapshots under `data/supply_chain_audit/snapshots/`, parses DIRECT/RESELLER declarations and reconciles seller IDs to each ad system's sellers.json, and reports seller-object completeness/confidentiality independently from ID matches, and flags DIRECT/RESELLER versus seller_type combinations for contextual review (not as automatic violations). It writes endpoint and seller-level CSVs plus a JSON summary. It does not verify actual bid-request schain, India eligibility, traffic quality or commercial rights. Android app-ads checks were separately completed for JioHotstar and Aaj Tak; ZEE5 returned HTTP 403. These checks do not establish CTV bundle identity or CTV app-ads scope.\n\nThe app-ads audit fetches only explicitly mapped HTTPS app endpoints in `data/supply_chain_audit/app_ads_endpoints.csv`; see [app-ads audit procedure](research/phase3_app_ads_audit_procedure.md). Run `python scripts/audit_app_ads.py` to save snapshots and parse DIRECT/RESELLER lines and flag exact repeated declaration rows separately from duplicate seller IDs inside sellers.json. This is separate from the website ads.txt audit and does not prove CTV bundle mapping, India eligibility or transaction routing.\n\nThe [OTT/CTV app identity review](research/phase3_ott_ctv_app_identity_review_2026-12-16.md) records verified Android package IDs, Google Play developer domains, limited app-ads endpoint observations, and clearly separates them from unresolved TV-platform bundle IDs.\n\nThe [schain sample request email](research/phase3_schain_sample_request_email.md) is a draft only; no outreach has been sent. Track requests in `data/phase3_schain_sample_request_tracker.csv`. The schain audit compares genuine OpenRTB bid-request samples supplied by the DSP/SSP with ads.txt or app-ads.txt declarations. For Android app samples, include exact `environment` and `app_identifier` fields and pass `data/supply_chain_audit/app_ads_seller_declarations.csv` as the declaration file; this prevents app and CTV scopes from being mixed. See [the intake template](data/supply_chain_audit/schain_sample_intake_template.jsonl), [validation protocol](research/phase3_schain_validation_protocol.md) and run `python scripts/audit_schain.py --samples data/supply_chain_audit/schain_samples.jsonl --declarations /path/to/seller_reconciliation_results.csv`. The full seller-level CSV is available in the downloaded supply-chain audit artifact. The audit preserves source SSP in its result rows. After running the audit, generate a buyer-facing Markdown summary with `python scripts/report_schain_audit.py`; use `--input` and `--output` to override paths. Do not use the placeholder sample as evidence.

## Commercial calculation rules

- Do not infer ad impressions from MAU, downloads, reach, watch time or co-viewing.
- Keep MAU, monthly unique visitors, reach and cumulative downloads distinct.
- Compare CPM, CPD, CPC and CPCV only with their required inputs and definitions.
- Keep currency, gross/net basis, taxes, device, format, geography and validity explicit.
- Do not mark programmatic supply verified from an ads.txt/app-ads.txt URL alone. Reconcile seller IDs to sellers.json and inspect actual bid-request SupplyChain data.
- Do not activate inventory until identity, India audience, sellable impressions, commercial terms and delivery quality pass the applicable gates.

## Branch policy

All repository changes for this workstream are made directly on `main`. No feature branches or pull requests are used.

- `scripts/score_phase3_evidence.py`: deterministic evidence-completeness scoring for the 30 inventory rows. Audience points are joined by source row to `data/phase3_audience_evidence_register.csv` and assigned from its controlled evidence-status field, not keyword matches in free-text notes. Generates `data/phase3_evidence_scores.csv` and `research/phase3_evidence_scoring_report.md`. Scores do not confer commercial qualification.

- `data/phase3_buyer_priority_shortlist.csv` and `research/phase3_buyer_priority_shortlist.md`: buyer-facing P1 shortlist with environment-specific gates, pricing context and no-activation guardrails.

- `data/phase3_quote_intake_template.csv`, `scripts/compare_publisher_quotes.py`, and `research/phase3_quote_comparison_methodology.md`: quote intake and transparent all-in effective CPM comparison for CPM, fixed-package, CPC and CPD offers. Results do not qualify inventory for activation.

- `data/phase3_buyer_evaluation_template.csv`, `scripts/evaluate_publisher_offers.py`, and `research/phase3_buyer_offer_evaluation_methodology.md`: weighted buyer-side offer assessment with explicit hard gates for India rights, delivery reporting, authorized supply path and written commercial terms.


## Consolidated buyer dashboard

Run `python scripts/build_phase3_dashboard.py` to generate `research/PHASE3_BUYER_DASHBOARD.md` and `data/phase3_dashboard_summary.json`. The dashboard summarizes the 30-row decision register, P1 outreach tracker, quote intake and buyer evaluation template. It counts only recorded inputs; blank templates are not treated as publisher responses, quotes or passed qualification gates. The Phase 3 GitHub Actions workflow runs structural validation, dashboard generation, evidence scoring, all quote/buyer/valuation calculator CLIs and the complete unit test suite. It uploads generated scorecards, calculator outputs, dashboard files and the validation summary as a workflow artifact.


## Audience evidence register

`data/phase3_audience_evidence_register.csv` classifies the audience evidence for all 30 source rows, preserving the original supplied monthly-user values and recording metric type, period, geography, environment, measurement source, verification status and permitted use. It distinguishes property-level Comscore disclosures from publisher portfolio metrics, downloads, market-level audience context and unverified source claims. See [audience evidence methodology](research/phase3_audience_evidence_register_methodology.md).


The audit now records whether ads.txt/app-ads.txt and sellers.json requests remain on the requested hostname or redirect to a different host. Cross-host redirects are flagged for review, not automatically rejected. It separately validates the syntax of each matched sellers.json `domain` field. **The seller's `domain` is not expected to equal the ad-system hostname**: the ad-system hostname identifies the sellers.json endpoint, while the seller `domain` identifies the seller entity. These fields are deliberately not compared as if they represented the same party. Results are exposed through `endpoint_domain_status`, `sellers_json_endpoint_domain_status` and `seller_domain_format_status`, with summary counts.


Parser behavior follows the IAB Tech Lab ads.txt 1.1 record shape: three required comma-separated fields and one optional certification-authority field. Recognized metadata variables are captured separately from seller rows, including OWNERDOMAIN, MANAGERDOMAIN, INVENTORYPARTNERDOMAIN, CONTACT and SUBDOMAIN; unknown key/value directives are retained as unrecognized metadata rather than seller records. The parser rejects seller rows with extra fields, invalid ad-system host syntax, whitespace in seller IDs, or invalid relationship values. References: [IAB ads.txt 1.1 specification](https://github.com/InteractiveAdvertisingBureau/Supply-Chain-Validation/blob/main/ads.txt%20v1.1.md) and [IAB Tech Lab ads.txt overview](https://iabtechlab.com/ads-txt/).


The seller-level audit also cross-references each matched `sellers.json` `domain` with the first explicit `OWNERDOMAIN` and applicable `MANAGERDOMAIN` declarations. `OWNERDOMAIN` is compared as the owner business domain; `MANAGERDOMAIN` supports a global/default value and country-specific values, and this project evaluates the India scope (`IN`) plus any global manager. Outcomes distinguish owner matches, global manager matches, India-specific manager matches, and seller domains not listed in the explicit owner/manager metadata. This is a relationship-linkage signal, not proof of authorization or a violation. A seller domain outside those declarations may be a reseller path and must be interpreted with the seller relationship and real bid-request schain. When `OWNERDOMAIN` is absent, this implementation does not infer the implicit file-host owner because a robust public-suffix calculation is not yet implemented. IAB references: [ads.txt 1.1 specification](https://github.com/InteractiveAdvertisingBureau/Supply-Chain-Validation/blob/main/ads.txt%20v1.1.md) and [implementation guide](https://iabtechlab.com/wp-content/uploads/2022/04/Ads.txt-1.1-Implementation-Guide.pdf).
