# Phase 3 - Commercial and supply-chain due diligence

**Status:** Completed for public-source research, prioritization, scoring framework and reproducible validation; external evidence gates remain open  
**Working branch:** `main` only  
**Baseline:** 30 source rows reviewed in Phase 2. Supplied CPM and monthly-user values remain unchanged.

## Objective

Determine which inventory records are commercially usable, independently measurable and transparently authorized for sale. Phase 3 must distinguish a real publisher property from an app/device/aggregator, and a public ad-sales claim from proof of available, authorized inventory.

## Workstreams

1. **Identity and ownership**
   - Confirm legal publisher, app developer, canonical property, app/package ID, device/OS coverage and India availability.
   - Resolve ambiguous app names before attributing metrics or sellers.
2. **Supply-chain authorization**
   - For web domains, locate and capture the live `/ads.txt` file.
   - For mobile and CTV apps, obtain the exact store listing and developer website, then locate the developer-domain `/app-ads.txt`.
   - Record seller system domain, publisher account ID, DIRECT/RESELLER relationship, TAG ID where present, file URL, retrieval date and evidence snapshot.
   - Where relevant, inspect sellers.json and the OpenRTB SupplyChain object. A listed seller is not by itself proof of viewability, traffic quality or delivered volume.
3. **Audience validation**
   - Require India-only audience, explicit metric (MAU, monthly unique users, unique visitors, reach), measurement source, reporting period, device scope and methodology.
   - Never substitute downloads for MAU or add app, web, CTV and aggregator audiences without deduplication.
4. **Inventory and delivery**
   - Request format/device/OS breakdown, India-eligible impressions, ad load, fill, completion/viewability, invalid-traffic controls and recent delivery reports.
   - Distinguish owned-and-operated inventory from syndication, aggregation and device UI placements.
5. **Commercial validation**
   - Obtain current publisher-issued rate card or written sales quote.
   - Normalize format, duration, device, geography, targeting, buying route, gross/net, taxes, minimum spend, validity and guaranteed/non-guaranteed delivery before comparing CPM.
6. **Overlap and eligibility**
   - Build brand/property relationships and quantify audience overlap.
   - Mark records as eligible, conditional, duplicate/overlapping, unsupported or rejected only when evidence supports the decision.

## Evidence standard

Evidence priority: publisher/developer first-party documentation; official store listings and platform documentation; IAB or regulator standards; named measurement-provider reports; then reputable industry partners. Third-party estimates are leads, not publisher confirmation.

A missing public file or missing public media kit is **unknown**, not proof that inventory is unauthorized or unavailable. Record exact URLs, access date, status code/response, and the relevant excerpt or archived evidence. Do not invent seller IDs or infer app developer domains.

## Acceptance gates

A record cannot be marked **commercially validated** until identity, India audience, sellable inventory, authorized sales path and commercial terms are evidenced. If any gate is missing, keep it conditional and list the exact outstanding evidence.

## Phase 3 completion state

- All 30 original rows have been carried into a final decision register.
- Public-source identity, audience, inventory-format and sales-route research is consolidated in the Phase 3 research files.
- P1 outreach, publisher response tracking, rate-card normalization and revenue-scenario templates are prepared.
- No publisher emails have been sent and no publisher responses, quotes, inventory guarantees or campaign reports have been fabricated.
- No property passes the complete commercial activation gate. Live seller reconciliation, actual bid-request schain, property-level India ad impressions and current publisher-issued commercial terms remain outstanding.
- The final disposition is a buyer-side research decision, not approval to transact.

## Final deliverables

- [Phase 3 final report](research/PHASE3_FINAL_REPORT.md)
- [Final row-level decision register](data/phase3_final_decision_register.csv)
- [Commercial qualification matrix](research/phase3_commercial_qualification_matrix.md)
- [P1 publisher outreach pack](research/phase3_p1_publisher_outreach_pack.md)
- [P1 response tracker](data/phase3_p1_publisher_response_tracker.csv)
- [Rate-card normalization guide](research/phase3_rate_card_normalization_guide.md)
- [Inventory valuation methodology](research/phase3_inventory_valuation_methodology.md)
- [Validation script](scripts/validate_phase3.py)

## Initial work queue

See [`phase3_evidence_tracker.csv`](data/phase3_evidence_tracker.csv). It carries all 30 Phase 2 rows forward. Web ads.txt URLs are candidate endpoints only and remain unchecked; app-ads.txt endpoints are intentionally blank until the exact app listing and developer domain are established.

## Standards and references

- [IAB Tech Lab - ads.txt and app-ads.txt](https://iabtechlab.com/ads-txt/)
- [Google - About app-ads.txt](https://support.google.com/admob/answer/9787936)
- [Google Ad Manager - CTV app-ads.txt and inventorypartnerdomain guidance](https://support.google.com/displayvideo/answer/7509551)
- [Microsoft Xandr - ads.txt/app-ads.txt seller FAQ](https://learn.microsoft.com/en-us/xandr/industry-reference/ads-txt---app-ads-txt-faq-for-sellers)

## Guardrails

- Preserve original source CPM and monthly-user values.
- Never call a candidate endpoint verified until it has been fetched and parsed.
- Never interpret cumulative downloads as monthly audience.
- Never equate ad-supported app status with proven India ad sales.
- Never call an aggregator's combined audience incremental reach without overlap evidence.


## Public-source audience update (17 December 2026)

The public-source research queue has been extended with a six-domain November 2026 Semrush traffic benchmark and an OTT/CTV audience clarification memo. See [public audience and traffic review](research/phase3_public_audience_traffic_review_2026-12-17.md) and [web traffic dataset](data/phase3_web_traffic_benchmarks.csv). These are directional visits and market/portfolio/device metrics only; they do not establish unique audience or sellable impressions. No outreach was sent. The remaining activation gates still require publisher/SSP evidence.
