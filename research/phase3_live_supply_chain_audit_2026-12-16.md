# Live ads.txt and sellers.json audit - 16 December 2026

**Audit timestamp:** 2026-12-16 12:08:57 UTC  
**Source:** User-downloaded GitHub Actions artifact `phase3-supply-chain-audit`  
**Scope:** Ten HTTPS ads.txt endpoints explicitly listed in the Phase 3 evidence tracker. This is a point-in-time public-file check, not an ad-transaction audit.

## Executive result

- 10 ads.txt endpoints attempted; 9 returned HTTP 200 and one failed with HTTP 403 (NewsBytes).
- The nine fetched files contained 11,165 valid seller declarations: 2,903 DIRECT and 8,262 RESELLER.
- 7,448 declarations (66.7%) resolved to exactly one seller object in the corresponding fetched sellers.json.
- 2,224 declared seller IDs were not found in a fetched sellers.json.
- 1,347 seller lookups could not be completed because the sellers.json endpoint failed or did not return parseable JSON.
- 146 declarations mapped to seller IDs appearing more than once in the corresponding sellers.json. These are ambiguous duplicate seller records, not necessarily duplicate ads.txt lines.

A match rate is a diagnostic count, not a quality score or activation threshold. An unmatched ID can reflect a stale or incomplete seller file, a non-standard endpoint, or a genuine reconciliation gap. It is not proof of fraud. Likewise, a match does not prove that the seller handled an impression.

## Endpoint and seller reconciliation

| Property | ads.txt | Declarations | DIRECT | RESELLER | Matched | Not found | Unavailable | Duplicate IDs | Match % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Moneycontrol | 200 | 826 | 256 | 570 | 572 | 118 | 113 | 23 | 69.2 |
| Cricbuzz | 200 | 1,085 | 132 | 953 | 758 | 211 | 107 | 9 | 69.9 |
| Navbharat Times | 200 | 746 | 106 | 640 | 537 | 113 | 84 | 12 | 72.0 |
| LearnCBSE | 200 | 302 | 49 | 253 | 227 | 35 | 36 | 4 | 75.2 |
| Hindustan Times | 200 | 1,980 | 375 | 1,605 | 1,255 | 494 | 220 | 11 | 63.4 |
| Live Hindustan | 200 | 2,339 | 391 | 1,948 | 1,574 | 520 | 229 | 16 | 67.3 |
| Jagran | 200 | 953 | 323 | 630 | 585 | 126 | 226 | 16 | 61.4 |
| Eenadu | 200 | 1,015 | 270 | 745 | 666 | 227 | 110 | 12 | 65.6 |
| Aaj Tak | 200 | 1,919 | 401 | 1,518 | 1,274 | 380 | 222 | 43 | 66.4 |
| NewsBytes | 403 | - | - | - | - | - | - | - | - |

Counts in the seller columns are declaration-level outcomes. The full endpoint-level result is in [phase3_ads_txt_endpoint_results.csv](../data/supply_chain_audit/phase3_ads_txt_endpoint_results.csv), and the compact reconciliation table is in [phase3_property_reconciliation_summary.csv](../data/supply_chain_audit/phase3_property_reconciliation_summary.csv). The machine-readable totals are in [summary.json](../data/supply_chain_audit/summary.json).

## P1 web-publisher interpretation

The P1 web properties checked were Moneycontrol, Cricbuzz, Hindustan Times, Jagran, Eenadu and Aaj Tak. All six returned HTTP 200 and published parseable ads.txt declarations. Their unique seller-object match rates ranged from 61.4% to 69.9%.

This confirms that public seller declarations can be retrieved and partially reconciled. It does **not** establish that every declared seller is authorized for the specific India inventory being considered, that a seller is active, or that a buyer's impressions travel through the declared path. The not-found and duplicate-ID cases should be sent to the publisher/SSP for explanation before programmatic activation.

Navbharat Times and Live Hindustan were also fetched successfully, but their Phase 3 priority remains unchanged. LearnCBSE was fetched even though it is not a P1 target; its result does not change its hold status. NewsBytes returned HTTP 403, so no current seller-path conclusion can be drawn for that property.

## What this audit does not establish

1. **No bid-request SupplyChain object (schain) was inspected.** Obtain representative OpenRTB bid-request samples from the buying platform/SSP and reconcile every node to the publisher's declared seller path.
2. **No India-specific eligibility was established.** A global ads.txt/sellers.json entry is not evidence that a seller has India inventory rights or India-eligible traffic.
3. **This 16 December website audit did not include app-ads.txt.** A separate Android mobile app-ads audit was subsequently run on 16 December 2026 at 19:23 UTC for JioHotstar, ZEE5 and Aaj Tak. JioHotstar and Aaj Tak returned HTTP 200 with 1,077 and 662 declarations respectively; ZEE5 returned HTTP 403. These are Android mobile app scopes only and do not validate CTV bundle IDs. See `data/supply_chain_audit/app_ads_endpoint_results.csv` and `research/phase3_ott_ctv_app_identity_review_2026-12-16.md`.
4. **No publisher authorization or commercial terms were confirmed.** Obtain written confirmation of the contracting entity, property, format, geography, inventory owner, rate, delivery commitment and make-good terms.
5. **No impression quality or delivery was measured.** Viewability, IVT, frequency, completion, and delivery reporting require campaign or bidstream evidence.

## Required next actions

- Ask each P1 publisher or its nominated SSP to explain seller IDs not found in the fetched sellers.json and IDs that resolve to multiple seller objects.
- Request current ads.txt/app-ads.txt copies from the contracting publisher, including confirmation of the canonical domain and update date.
- Request representative bid-request schain samples for the exact inventory and geography being proposed.
- Confirm India-specific inventory rights and monthly eligible impressions by format/device.
- Keep all P1 properties conditional. **No property is approved for activation based on this audit.**

## Evidence handling

The original downloaded GitHub Actions artifact contains the full 11,165-row `seller_reconciliation_results.csv` and the fetched ads.txt/sellers.json snapshots. The repository stores the endpoint summary and compact property-level reconciliation to keep the committed evidence concise. Preserve the original artifact for row-level follow-up and reruns.


## Later app-ads audit addendum (17 December 2026)

The Android mobile app-ads audit is separate from the website ads.txt results above. It fetched two of three endpoints: JioHotstar (1,077 declarations) and Aaj Tak (662 declarations). ZEE5 returned HTTP 403, so the file could not be retrieved; this is not evidence that ZEE5 lacks app-ads.txt. The seller reconciliation aggregate is diagnostic and must not be attributed to an individual app. No CTV bundle-specific app-ads audit or production schain validation has been completed. The repository's app-ads procedure, endpoint results and seller declarations contain the structured evidence.


## Seller-object quality interpretation

The current audit tooling now reports seller-object quality separately from seller-ID matching. A unique seller-ID match is still recorded as `matched`, while `seller_record_quality` classifies the returned object as `complete_nonconfidential_record`, `confidential_identity_fields_withheld`, `confidential_flag_with_public_identity_fields`, `incomplete_nonconfidential_record`, or `invalid_or_missing_*`. A confidential seller with withheld name/domain is not treated as an unmatched or invalid seller solely because those identity fields are blank. An invalid or incomplete public record is a data-quality follow-up, not proof of unauthorized supply. Summary JSON includes `seller_record_quality_counts`.


## ads.txt relationship versus sellers.json seller type

The audit now adds `relationship_consistency_status` for uniquely matched seller records. `DIRECT` paired with `PUBLISHER`, and `RESELLER` paired with `INTERMEDIARY`, are labelled consistent type combinations; `BOTH` is compatible with either declaration. `DIRECT` plus `INTERMEDIARY` and `RESELLER` plus `PUBLISHER` are flagged for review. Missing/invalid types and non-unique or unavailable seller records are not assessed. This is a screening heuristic, not a standards violation finding: ads.txt relationship describes the publisher's relationship with an account, while sellers.json seller_type describes the seller entity. A flagged combination requires context from the publisher/SSP and must not be treated as proof of unauthorized supply. Summary JSON includes `relationship_consistency_counts`.


The audit now records whether ads.txt/app-ads.txt and sellers.json requests remain on the requested hostname or redirect to a different host. Cross-host redirects are flagged for review, not automatically rejected. It separately validates the syntax of each matched sellers.json `domain` field. **The seller's `domain` is not expected to equal the ad-system hostname**: the ad-system hostname identifies the sellers.json endpoint, while the seller `domain` identifies the seller entity. These fields are deliberately not compared as if they represented the same party. Results are exposed through `endpoint_domain_status`, `sellers_json_endpoint_domain_status` and `seller_domain_format_status`, with summary counts.


The seller-level audit also cross-references each matched `sellers.json` `domain` with the first explicit `OWNERDOMAIN` and applicable `MANAGERDOMAIN` declarations. `OWNERDOMAIN` is compared as the owner business domain; `MANAGERDOMAIN` supports a global/default value and country-specific values, and this project evaluates the India scope (`IN`) plus any global manager. Outcomes distinguish owner matches, global manager matches, India-specific manager matches, and seller domains not listed in the explicit owner/manager metadata. This is a relationship-linkage signal, not proof of authorization or a violation. A seller domain outside those declarations may be a reseller path and must be interpreted with the seller relationship and real bid-request schain. When `OWNERDOMAIN` is absent, this implementation does not infer the implicit file-host owner because a robust public-suffix calculation is not yet implemented. IAB references: [ads.txt 1.1 specification](https://github.com/InteractiveAdvertisingBureau/Supply-Chain-Validation/blob/main/ads.txt%20v1.1.md) and [implementation guide](https://iabtechlab.com/wp-content/uploads/2022/04/Ads.txt-1.1-Implementation-Guide.pdf).
