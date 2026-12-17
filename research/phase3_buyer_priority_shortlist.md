# Buyer-facing priority shortlist (public evidence only)

**Research cut-off:** 17 December 2026  
**Universe:** 11 P1 records selected from the 30-row inventory  
**Status:** Evaluation shortlist only. No publisher/SSP outreach has been sent, no private media kits or quotes have been received, and no property is approved for activation.

## How to use this shortlist

P1 means the property has enough public identity, advertising-format, or sales-route evidence to justify deeper buyer-side evaluation. It does **not** mean the inventory is available, authorized, competitively priced, or commercially qualified.

The CSV `data/phase3_buyer_priority_shortlist.csv` is the operational row-level version. It preserves separate OTT, CTV and web records even when they share a brand.

## Priority shortlist

| Property | Environment | Why it remains in P1 | Main unresolved gate |
|---|---|---|---|
| JioHotstar | OTT | Official Ads Manager and formats; public app-ads evidence | OTT-only India impressions and transaction path |
| ZEE5 | OTT | Official Ads Manager and documented buying models | India audience, seller path and current quote |
| JioHotstar | CTV | CTV formats and historical publisher-kit claim | Current CTV bundle, impressions and CTV supply path |
| Samsung TV Plus | CTV | Samsung controls ad sales; app-ads file observed | India bundle/seller mapping and current India terms |
| ZEE5 | CTV | CTV formats documented | Exact bundle, India CTV reach and supply path |
| Moneycontrol | Web | Official formats, buying models and sales route | Current property-level quote and audience reconciliation |
| Cricbuzz | Web | Official advertising enquiry route | Current audience, live seller validation and rate card |
| Hindustan Times | Web | Official display, sponsorship and programmatic offering | Property-specific audience and current commercial terms |
| Jagran | Web | Official formats and web sales route | Conflicting audience claims and seller reconciliation |
| Eenadu | Web | Official contacts and historical package rate card | Current package, guaranteed impressions and audience |
| Aaj Tak | Web | Publisher media kit and sales evidence | Separate website audience from app/social reach |

## Buyer-side guardrails

1. Keep OTT, CTV and web as separate inventory lines, even when the publisher brand is the same.
2. Request India-addressable impressions by format, device, operating system, geography and reporting period. Do not accept downloads or broad platform MAU as a substitute.
3. For CTV, require the exact app/bundle ID, India seller scope, household reach/frequency methodology and cross-device deduplication. Co-viewing estimates must not be multiplied into served impressions and represented as verified unique reach.
4. Compare quotes only after normalizing format, duration, buying method, gross/net basis, taxes, fees, minimum spend, targeting, validity and make-good terms.
5. Require current ads.txt/app-ads.txt, sellers.json reconciliation and genuine production bid-request schain for the exact property/environment. A public declaration file alone does not prove a transaction path.
6. Require campaign reporting and quality controls: delivered impressions, viewability/VTR, IVT, frequency, geography and third-party measurement where applicable.

## Pricing context, not quotes

- CBC government procurement reference: ₹70 CPM for specified 10-second mobile/desktop OTT video and ₹150 CPM for specified 10-second CTV video.
- Third-party marketplace observations: JioHotstar CTV ₹120 CPM; ZEE5 CTV ₹351 CPM; Samsung CTV ₹510 CPM; JioHotstar display ₹58 CPM; ZEE5 display ₹131 CPM; ZEE5 video ₹124 CPM.

These are not interchangeable. CBC figures are government procurement benchmarks; marketplace observations are listed base rates and are not publisher-confirmed quotes. See `data/phase3_public_rate_benchmarks.csv` and `research/phase3_ott_ctv_audience_and_rate_benchmarks_2026-12-17.md`.

## Decision

The P1 list is a research prioritization, not an activation recommendation. **Commercially qualified: 0/30.** Do not issue a media order or treat any source CPM as validated until the relevant evidence gates are satisfied.


## November 2026 web traffic context (17 December 2026)

A supplemental Semrush benchmark for Cricbuzz, Aaj Tak, Moneycontrol, Jagran, Hindustan Times and Eenadu is recorded in `data/phase3_web_traffic_benchmarks.csv`. It reports estimated visits and India traffic share, not unique users or ad impressions. The P1 rank order remains based on public evidence readiness and buyer workflow, not raw visits. See `research/phase3_public_audience_traffic_review_2026-12-17.md` for the interpretation and source links.
