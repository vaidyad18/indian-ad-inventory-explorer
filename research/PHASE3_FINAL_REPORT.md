# Phase 3 - Final commercial due-diligence report

**Research cut-off:** 17 December 2026  
**Universe:** 30 source records (10 OTT, 10 CTV, 10 Web)  
**Repository branch:** `main`  
**Decision status:** Public-source research and buyer-side prioritization complete; external commercial and live supply-path validation remains open.

## Executive decision

Phase 3 has completed the public-evidence review, property triage, publisher outreach preparation, rate-card normalization framework, revenue scenario model and reproducible data checks.

**No property is commercially qualified for activation yet.** This is the correct result from the evidence available. No publisher has supplied a current property-specific package of India addressable impressions, current written commercial terms, delivery quality evidence and, where programmatic buying is proposed, seller-ID and bid-request supply-chain proof.

The original 30 source CPM and monthly-user values have been preserved. They are not validated market prices or comparable audience measures merely because they appear in the source inventory.

## Consolidated buyer dashboard

A reproducible dashboard is generated from the current decision register, P1 response tracker, rate-card comparison template and buyer-evaluation template. It reports recorded outreach, quote and evaluation inputs without treating blank fields as evidence. Run `python scripts/build_phase3_dashboard.py`; outputs are `research/PHASE3_BUYER_DASHBOARD.md` and `data/phase3_dashboard_summary.json`. The GitHub Actions validation workflow also builds and uploads these outputs.

## Final disposition

| Priority / disposition | Rows | Interpretation |
|---|---:|---|
| P1 outreach priority | 11 | Strongest public identity, ad-format or publisher sales evidence; still conditional, not approved |
| P2 conditional investigation | 6 | Potential property, but one or more material identity, monetization, audience or seller-path questions remain |
| Hold | 7 | Insufficient evidence of India monetizable inventory or commercial route |
| Exclude / unresolved identity | 6 | Aggregator, device utility, non-publisher layer or unresolved source identity |
| **Total** | **30** | All original source rows accounted for |

P1 consists of JioHotstar OTT, JioHotstar CTV, ZEE5 OTT, Samsung TV Plus CTV, ZEE5 CTV, Moneycontrol Web, Cricbuzz Web, Hindustan Times Web, Jagran Web, Eenadu Web and Aaj Tak Web.

P2 consists of Aaj Tak Live TV app, Sun NXT, TCL Channel, Xiaomi TV+, Navbharat Times and Live Hindustan.

Hold consists of DramaBox, Viki, Plex, Soda Reels, MovieArk, NewsBytes and LearnCBSE.

Exclude / unresolved consists of JioTV+ OTT, JioTV+ CTV, Jio set-top box, BrowseHere, Fun Drama and Coolita Channel.

The canonical row-level decision register is [`data/phase3_final_decision_register.csv`](../data/phase3_final_decision_register.csv). It records each evidence gate and the next evidence required.

## What the public evidence supports

### OTT and CTV

- JioHotstar's official Ads Manager FAQ documents display Fence Ads and pre-roll/mid-roll video formats, campaign estimates for impressions/reach/eCPM, and that campaign commitment is focused on impressions rather than reach. It supports a real self-serve buying route, but the campaign estimator is not a substitute for an actual delivery report or a guaranteed cross-platform audience. The same FAQ lists `adsmanager.support@jiostar.com` for support. [JioHotstar Ads Manager FAQ](https://ads.hotstar.com/frequently-asked-questions/)
- ZEE5's official Ads Manager documentation distinguishes video CPM/CPCV and display CPM/CPC, with targeting-related pricing differences. Its published completion-rate claims are publisher statements, not independently audited campaign results. [ZEE5 pricing models](https://adsmanagerhelp.zee5.com/portal/en/kb/articles/what-are-the-pricing-models-available)
- Samsung's TRAI response supports Samsung's role in controlling TV Plus advertising and describes FAST channel/content-partner revenue-sharing arrangements. The public Samsung app-ads file is multi-region and multi-product; a seller entry cannot be attributed to India TV Plus without mapping the exact bundle and regional declaration. [TRAI consultation document](https://www.trai.gov.in/sites/default/files/2026-04/CP_06042026.pdf)
- Ormax's 2026 report estimates 664.9M Indian online-video viewers and 206.9M CTV viewers, with a prior-month viewing definition. These are market-level audience-universe estimates, not the reach or ad-addressable audience of any named platform. [Ormax OTT Audience Report 2026](https://www.ormaxmedia.com/stories/the-ormax-ott-audience-report-2026)
- FICCI-EY's 2026 report includes Samsung Ads-provided 2025 CTV viewing analysis and explicitly notes that the supplied proprietary ACR data was not independently verified by EY. It is contextual market evidence only. [FICCI-EY 2026 report](https://aidcf.com/wp-content/uploads/FICCI-EY-Media-and-Entertainment-Report-2026_reduced.pdf)

### Web publishers

- Moneycontrol officially lists CPD, CPM and CPC buying, high-impact, display, video and native formats across web/mobile/app, and provides `mcsales@nw18.com`. Its current headline and older detailed audience table have different dates/measurement bases. No public numeric publisher rate card was found. [Moneycontrol advertising](https://www.moneycontrol.com/advertise-on-moneycontrol.html)
- Cricbuzz has an official Advertise With Us enquiry form and office phone, but no numeric public rate card on that page. [Cricbuzz advertising](https://cb-prod-web-lb.cricbuzz.com/info/advertise)
- HT Group lists display, sponsored content, newsletter sponsorship and programmatic support through Google AdSense and Google Ad Manager. It provides `advertise@hindustantimesgroup.com`. This is group-level evidence; HT.com and LiveHindustan.com still need property-level inventory and audience proof. [HT Group advertising](https://hindustantimesgroup.com/advertise/)
- Jagran's official page lists desktop and mobile rich-media formats and a web advertising contact. Its self-serve material has audience claims that do not have a consistent metric definition/period in the reviewed pages. [Jagran advertising](https://www.jagran.com/advertise-withus.html) · [Jagran self-serve](https://ads.jagran.com/how-to-use)
- Eenadu has publisher contacts and historical fixed-price homepage roadblock packages. A fixed package is not CPM unless the publisher provides the relevant guaranteed or delivered impression count.
- Aaj Tak's FY26 audience claims include multiplatform/social scope. They cannot be read as website-only MAU or added to the app audience.

## Property-level audience evidence update

A 30-row audience evidence register now separates measured property metrics from publisher portfolio claims, downloads, availability, market-wide estimates and unverified source values. It flags the conflicting JioHotstar FY26 MAU figures (451M in the detailed narrative versus 114M in the summary panel), records Moneycontrol's 44.86M Comscore total digital unique visitors for March 2026, and keeps Jagran's 119M+ portfolio-level figure and Aaj Tak's 150M multiplatform figure out of single-site MAU comparisons. Aaj Tak's separate 2.0M mobile-app monthly unique visitors for August 2026 remains app-specific and requires exact source-row package mapping. See [`data/phase3_audience_evidence_register.csv`](../data/phase3_audience_evidence_register.csv) and [methodology](phase3_audience_evidence_register_methodology.md).

## Audience and overlap rules

1. Keep MAU, monthly unique visitors, reach, app downloads, streaming minutes and cumulative installs as separate metrics.
2. Keep web, app, CTV, social and linear-TV scopes separate unless a source documents deduplication.
3. Do not sum Aaj Tak web/app/social audiences or Zee network reach with ZEE5 platform audience.
4. Do not multiply CTV MAU by co-viewing factor to claim unique users. Household co-viewing is a different measurement.
5. Audience scale does not imply sellable ad impressions. Require publisher-reported eligible impressions by device, geography, format and period.

## Supply-chain standard and current limitation

IAB Tech Lab describes ads.txt/app-ads.txt as publisher declarations of authorized sellers. Sellers.json identifies seller entities, and the OpenRTB SupplyChain object exposes the intermediaries in the transaction. These are complementary controls, not interchangeable evidence. [IAB ads.txt/app-ads.txt](https://iabtechlab.com/ads-txt/) · [IAB sellers.json](https://iabtechlab.com/sellers-json/) · [OpenRTB SupplyChain object](https://github.com/InteractiveAdvertisingBureau/openrtb/blob/main/supplychainobject.md)

The Navbharat Times third-party change-monitoring lead (DIRECT/RESELLER relationship changes and seller-file match warnings) requires a current publisher/SSP explanation. It is not proof of fraud. Cricbuzz's indexed ads.txt observation is stale. The other candidate URLs are not treated as live-verified seller lists. No actual bid-request schain samples were received or verified for any row.

**Programmatic activation gate remains failed/unverified for all 30 rows.** For direct IO, buyers must still confirm contracting entity, inventory owner, delivery guarantees and make-good terms.

## Commercial normalization and valuation

The repository now contains:
- `data/phase3_rate_card_comparison_template.csv` and `scripts/normalize_publisher_quotes.py` for CPM, CPD, CPC and CPCV quote handling.
- `data/phase3_inventory_valuation_template.csv` and `scripts/calculate_inventory_valuation.py` for Low/Base/High revenue scenarios.
- `scripts/audit_ads_txt.py` to fetch tracked HTTPS ads.txt endpoints, preserve point-in-time snapshots, parse DIRECT/RESELLER entries and reconcile seller IDs to sellers.json.
- A manually triggered GitHub Actions workflow at `.github/workflows/supply-chain-audit.yml` to run the live supply-chain audit and retain evidence artifacts.
- Methodology documents that prohibit inventing impressions from MAU or treating forecasts as guaranteed delivery.

No rate or revenue scenario is populated because current publisher-issued quotes and eligible impression volumes are not available. Third-party directory estimates are not used as publisher quotes.

Unit tests are provided in `tests/test_phase3_calculators.py` for CPM, CPD, CPC, CPCV and revenue-scenario calculations. The repository validation script checks source/Phase 2 value preservation, all 30 row mappings, priority counts, P1 tracker alignment and the six November 2026 web-traffic benchmark rows. The GitHub Actions Phase 3 workflow runs the structural validator, dashboard builder, evidence scoring, quote comparison, buyer-offer evaluation, inventory valuation and the complete unittest suite. The latest successful run is the acceptance record for the code and data at its recorded commit; later commits must be covered by a subsequent run before being described as CI-verified.

## Outreach readiness

The P1 contact list and response tracker now include **11 property scopes**, including separate ZEE5 OTT and CTV requests. Official support contacts and generic enquiry forms are labelled accurately. No outreach has been sent, and no publisher response or quote is implied.

- [P1 contacts](../data/phase3_p1_publisher_outreach_contacts.csv)
- [Outreach pack](phase3_p1_publisher_outreach_pack.md)
- [Response tracker](../data/phase3_p1_publisher_response_tracker.csv)
- [Response workflow](phase3_p1_publisher_response_workflow.md)

## Final activation gates

A property may be activated only after all applicable gates are evidenced:

1. Exact legal publisher, canonical domain, app package/bundle and inventory owner.
2. India-specific audience metric with source, period, device/property scope and deduplication.
3. India-eligible monthly ad impressions by format and device, plus ad load and delivery evidence.
4. Current written publisher quote/rate card with currency, gross/net, taxes, minimums, validity, targeting, deal type and guaranteed versus forecast delivery.
5. For programmatic: current ads.txt/app-ads.txt, seller IDs matched to sellers.json, and representative bid-request schain reconciled to the inventory owner.
6. Sample campaign reporting for impressions, viewability/video completion, IVT filtration, frequency and make-goods.

Until then, P1 means **contact first**, not **buy now**.

## Completion statement

The public-source research and internal Phase 3 deliverables are complete to the extent possible without publisher cooperation or live ad-tech access. The commercial validation itself is **not complete**: the missing items above are external dependencies. The final register deliberately preserves those unknowns and does not award a false pass.


## Live supply-chain audit update (16 December 2026)

A manual GitHub Actions run was downloaded and reviewed. Ten tracked ads.txt endpoints were attempted: nine returned HTTP 200 and NewsBytes returned HTTP 403. The nine fetched files contained 11,165 seller declarations. Of these, 7,448 (66.7%) resolved to exactly one seller object in the corresponding fetched sellers.json; 2,224 IDs were not found, 1,347 lookups were unavailable, and 146 IDs were ambiguous because multiple seller objects shared the ID. These are declaration-level diagnostics, not a quality score. An unmatched ID is not proof of fraud, and a match is not proof of transaction routing or India eligibility.

The full interpretation and publisher-level table are in [the live supply-chain audit report](phase3_live_supply_chain_audit_2026-12-16.md). Compact machine-readable results are in [endpoint results](../data/supply_chain_audit/ads_txt_endpoint_results.csv), [property reconciliation summary](../data/supply_chain_audit/phase3_property_reconciliation_summary.csv) and [summary JSON](../data/supply_chain_audit/summary.json). The evidence tracker has been updated for the ten attempted endpoints. No app-ads.txt or bid-request schain validation was completed, so the programmatic activation gate remains unverified for every property.


## Next-stage transaction-path validation tooling

The repository now includes a schain intake template, a validation protocol and `scripts/audit_schain.py`. The utility accepts real, minimally redacted OpenRTB JSONL samples and compares every impression's `imp[].ext.schain.nodes[].(asi,sid)` pair against the matching property's seller declarations from the downloaded audit artifact. It flags missing/invalid fields, incomplete chains and undeclared nodes. It does not fetch bid requests, authenticate sample provenance, establish India eligibility or approve inventory. No actual schain samples have been received or tested yet; this is tooling and a collection protocol only.

- [Schain validation protocol](phase3_schain_validation_protocol.md)
- [Sample intake template](../data/supply_chain_audit/schain_sample_intake_template.jsonl)
- [Schain audit script](../scripts/audit_schain.py)


## OTT/CTV app identity review (16 December 2026)

Official Google Play listings now establish Android package IDs for JioHotstar (`in.startv.hotstar`), ZEE5 (`com.graymatrix.did`), Samsung TV Plus Android (`com.samsung.android.tvplus`) and Aaj Tak Live TV (`in.AajTak.headlines`). These are Android app identifiers only. They must not be assumed to represent Android TV, Google TV or Samsung Tizen CTV inventory. Samsung's own India support material and its response in TRAI's consultation establish the TV Plus/Tizen service context, but the reviewed evidence does not provide a definitive India Tizen bundle identifier for app-ads mapping.

The app identity review records official listing links, developer names, scope limitations and the exact questions to ask before checking app-ads.txt. Android app identity does not establish the developer-domain mapping, seller authorization, India eligibility, schain or monetizable impressions. See [OTT/CTV app identity review](phase3_ott_ctv_app_identity_review_2026-12-16.md).


## App developer domain and identifier verification update (16 December 2026)

The app identity review was extended using official Google Play and Samsung TV Seller Office documentation. Google Play lists `www.hotstar.com` for JioHotstar and `www.zee5.com` for ZEE5. The Hotstar `/app-ads.txt` endpoint and Aaj Tak's `/app-ads.txt` endpoint returned text/plain in web retrieval, but seller lines were not exposed, so neither is marked parsed or verified. The ZEE5 endpoint requires a direct recheck. Google documentation confirms that app-ads discovery uses the developer website listed in the store listing and the root `/app-ads.txt` path.

The reviewed Aaj Tak News – AajTak Live TV Google Play listing identifies `com.aajtak.tv`, replacing the earlier unverified `in.AajTak.headlines` reference in the app identity review. Aaj Tak has similarly named app listings, so exact inventory-to-package mapping still requires confirmation. Samsung's official Seller Office documentation says the ad-supported app developer enters the developer URL and Samsung generates the bundle ID; this is the correct route to obtain the India Tizen identifier. The Android TV Plus package is not a substitute for that bundle ID.

See [OTT/CTV app identity review](phase3_ott_ctv_app_identity_review_2026-12-16.md). These findings do not establish seller authorization, actual schain, India eligibility or commercial approval.


## App-ads.txt audit tooling (16 December 2026)

A separate app-ads.txt audit utility and explicit input map have been added for three Android mobile apps: JioHotstar, ZEE5 and Aaj Tak News – AajTak Live TV. The input records the Android package, developer domain and evidence basis separately. The script fetches only these listed HTTPS endpoints, stores snapshots, parses valid DIRECT/RESELLER declarations and records fetch failures separately from successful responses with no valid seller lines.

This is intentionally not a CTV audit: Samsung Tizen, Android TV and Google TV app identifiers must be confirmed by the relevant platform owner before their endpoints are added. The utility does not reconcile sellers.json or establish India eligibility, bid-request routing, delivery or commercial rights. See [app-ads audit procedure](phase3_app_ads_audit_procedure.md), [endpoint input map](../data/supply_chain_audit/app_ads_endpoints.csv) and [audit script](../scripts/audit_app_ads.py). Parser tests are included in `tests/test_app_ads_audit.py`; they have not been represented as executed in this hosted repository session.


## App-ads seller reconciliation enhancement

The app-ads audit utility now fetches each declared ad system's sellers.json and reconciles each app-ads seller ID. It preserves four distinct outcomes: unique match, ID not found, duplicate seller ID and sellers.json unavailable. Seller snapshots are retained for review. A match is a public-file identity check only, not proof of India eligibility, contractual authorization, app/bundle mapping or transaction routing. Additional parser tests cover sellers.json indexing and duplicate IDs; execution is not claimed in this hosted repository session.


## Android app-ads.txt audit results (16 December 2026, 19:23 UTC)

A local run of `python scripts/audit_app_ads.py` attempted the three explicitly mapped Android mobile app endpoints. JioHotstar (`in.startv.hotstar`, `hotstar.com`) returned HTTP 200 and yielded 1,077 valid seller declarations (319 DIRECT and 758 RESELLER). Aaj Tak News – AajTak Live TV (`com.aajtak.tv`, `aajtak.in`) returned HTTP 200 and yielded 662 valid declarations (116 DIRECT and 546 RESELLER). ZEE5 (`com.graymatrix.did`, `zee5.com`) returned HTTP 403; no seller declarations were available from that request.

Across the 1,739 declarations from the two fetched files, sellers.json reconciliation reported 1,157 unique seller matches, 328 IDs not found, 228 lookups unavailable and 26 duplicate seller IDs. These are aggregate counts across both fetched apps; the totals must not be interpreted as app-specific match rates. A 403 is an access failure, not evidence that ZEE5 has no app-ads.txt or authorized sellers. A public sellers.json match is not proof of India eligibility, contractual authorization, app-to-inventory mapping or actual transaction routing.

The audited scope is Android mobile only. The Aaj Tak app identifier is a candidate mapping and must still be confirmed against the exact inventory offered; no CTV package/bundle is validated by this run. Raw snapshots were retained locally and were not committed as hundreds of individual files. The committed structured outputs are [app endpoint results](../data/supply_chain_audit/app_ads_endpoint_results.csv), [seller declaration reconciliation](../data/supply_chain_audit/app_ads_seller_declarations.csv), [summary JSON](../data/supply_chain_audit/app_ads_summary.json) and [endpoint input map](../data/supply_chain_audit/app_ads_endpoints.csv).

This audit improves public-file evidence but does not change the activation decision: actual production bid-request schain samples, India-specific eligibility, commercial terms and delivery-quality evidence remain outstanding.


## App-aware schain validator update (17 December 2026)

The schain validator now accepts either website ads.txt reconciliation output or app-ads seller declaration output. Declaration matching is scoped by property; app samples must additionally provide the exact environment and app identifier. The validator does not fall back from an incomplete app identity to a property-only match, preventing Android mobile declarations from being accidentally used to validate a CTV or other app environment. The JSONL intake template now includes both a web example and an Android mobile example.

The validator and tests were updated, but the test suite has not been executed in this hosted repository session. No production schain samples have been received; this is a tooling enhancement only.


## No-outreach public-evidence update (17 December 2026)

This update records work completed without publisher or SSP outreach. It does not change any property's commercial qualification or activation status.

### Android app-ads.txt observations

The local Android app-ads audit was recorded for three explicitly mapped mobile apps:

- JioHotstar (`in.startv.hotstar`): HTTP 200; 1,077 declarations (319 DIRECT, 758 RESELLER).
- ZEE5 (`com.graymatrix.did`): HTTP 403; no declarations retrieved. This is an access restriction, not evidence that the file or authorized sellers do not exist.
- Aaj Tak News – AajTak Live TV (`com.aajtak.tv`): HTTP 200; 662 declarations (116 DIRECT, 546 RESELLER).

Across the two fetched app files, the audit recorded 1,157 unique sellers.json matches, 328 IDs not found, 228 lookups unavailable and 26 duplicate IDs. These are aggregate results and must not be attributed to an individual app. Aaj Tak's package remains a candidate mapping until the exact offered inventory is confirmed. Android app results do not establish CTV app/bundle identity or CTV seller authorization.

### Schain validation tooling

The schain validator now checks sample provenance metadata, requires exact app environment and app identifier for app inventory, and distinguishes missing declaration scope from undeclared seller nodes. It preserves the supplied source SSP label in output. A report generator produces a Markdown summary from an existing schain reconciliation CSV.

The repository test suite was run by the user locally on 17 December 2026: **33 tests passed**. This verifies the current unit-test suite, not real-world inventory or transaction paths.

No genuine production OpenRTB schain samples are present in the repository. The intake JSONL is a template only. Consequently, no transaction-level seller-path conclusion can be made and the schain report cannot yet be populated from genuine samples.

### No-outreach operating position

No publisher or SSP emails have been sent as part of this update. Work can continue using public sources and already-collected files, but the following gates remain open: exact India-addressable impressions by device and format, current commercial terms, CTV bundle mapping, India-specific seller authorization, production schain, and delivery-quality evidence.

**Decision remains unchanged: zero of the 30 properties are commercially qualified for activation.** P1 denotes research priority only. Public ads.txt/app-ads.txt declarations and sellers.json matches are diagnostic evidence, not transaction proof or commercial approval.


## India OTT/CTV audience and rate benchmark update (17 December 2026)

A separate public benchmark layer has been added in [the audience and rate benchmark memo](phase3_ott_ctv_audience_and_rate_benchmarks_2026-12-17.md) and [the structured rate dataset](../data/phase3_public_rate_benchmarks.csv).

Market context: Ormax's 2026 report is reported as estimating 664.9M Indian online-video viewers and 206.9M CTV viewers. A separate WPP Media / The Trade Desk study executed by Ormax is reported as estimating 207M CTV viewers across 62-65M households. These are market-wide estimates, not reach figures for any named platform. Co-viewing and household-level measurement make it inappropriate to equate one CTV impression with one unique individual or to inflate impressions into verified reach.

Pricing context: the benchmark CSV separates CBC government procurement L-1 rates from third-party marketplace listings. CBC rates are not commercial publisher quotes. Marketplace rates are listed base prices, not verified deal prices or proof of availability. Format, device, duration, tax and buying context remain separate; do not blend these rates into a single market CPM.

This research does not change property priorities or qualification. No publisher/SSP outreach was sent and no new transaction-level or publisher-specific audience evidence was obtained. Commercial qualification remains 0/30.


## Evidence coverage scoring model (17 December 2026)

A deterministic evidence-completeness scoring utility is now available at `scripts/score_phase3_evidence.py`. It joins the 30 Phase 2 inventory records to the Phase 3 evidence tracker by source row and scores five dimensions: identity (20), sellable inventory (20), India audience (25), commercial evidence (15), and supply-chain evidence (20).

The tool generates `data/phase3_evidence_scores.csv` and `research/phase3_evidence_scoring_report.md`. It deliberately gives little credit to cumulative downloads, broad market-level audience totals and unverified marketing claims. Public ads.txt/app-ads.txt and sellers.json checks receive limited credit; no production schain or delivery-quality points are awarded because genuine samples and campaign delivery evidence are absent.

The score measures evidence coverage only. It is not a reach, inventory quality, performance, fraud, or activation score. **All 30 records remain commercially unqualified.** The original source CPM and monthly-user values are not modified. Run locally with `python scripts/score_phase3_evidence.py`; unit tests are in `tests/test_phase3_evidence_scoring.py`.


## Buyer-facing P1 shortlist (17 December 2026)

A separate buyer-facing shortlist is available in `research/phase3_buyer_priority_shortlist.md`, with a row-level CSV at `data/phase3_buyer_priority_shortlist.csv`. It preserves the 11 P1 scopes across OTT, CTV and web, identifies the buyer case and the critical pre-buy gates, and keeps pricing observations separate from publisher quotes. P1 remains a research priority only. No outreach was sent and no property is commercially qualified for activation.


## Publisher quote comparison tooling

A quote intake template and deterministic normalization script have been added: `data/phase3_quote_intake_template.csv`, `scripts/compare_publisher_quotes.py`, and `research/phase3_quote_comparison_methodology.md`. The tool calculates all-in effective CPM from supplied quote terms for CPM, fixed-package, CPC and CPD buying models, while preserving currency and input limitations. It does not infer missing terms, verify delivery or supply authorization, or change the 0/30 commercial qualification status.


## Buyer-side offer evaluation model

Added `data/phase3_buyer_evaluation_template.csv`, `scripts/evaluate_publisher_offers.py`, `tests/test_buyer_offer_evaluation.py`, and `research/phase3_buyer_offer_evaluation_methodology.md`. The model weights India audience (25%), price (20%), delivery (20%), supply chain (20%), commercial terms (10%), and format/targeting (5%). It requires explicit passes for India inventory rights, delivery reporting, authorized supply-chain path and written commercial terms; a high numerical score cannot override a failed or pending gate. The template intentionally contains blank ratings and pending gates. No buyer scores or new commercial qualifications are claimed until actual offer evidence is entered and reviewed.


## Public audience and web traffic update (17 December 2026)

A six-domain November 2026 Semrush Traffic Analytics benchmark has been added in [the structured dataset](../data/phase3_web_traffic_benchmarks.csv) and [the research memo](phase3_public_audience_traffic_review_2026-12-17.md). The six domains are Cricbuzz, Aaj Tak, Moneycontrol, Jagran, Hindustan Times and Eenadu. The dataset retains all-country visits, India share, estimated India visits and device mix. These are third-party estimated visits, not unique visitors, MAU, reach or ad impressions; they must not replace Comscore or publisher metrics.

The same memo clarifies current public OTT/CTV context: JioHotstar's conflicting FY26 audience claims; ZEE5's FY26 streaming minutes and wider Zee omni-channel reach; ZEE5's reported connected-device footprint; Ormax's India market-level OTT/CTV audience universe; and Samsung's TRAI disclosure about TV Plus identity and ad control. These measures remain distinct and do not create a property-level ad-impression forecast.

The P1 order is retained as an evidence-readiness/buyer-workflow ranking, not a reach ranking. Raw traffic estimates do not justify reordering without comparable unique-user, sellable-impression, quote and delivery evidence. No publisher outreach was sent. Commercial qualification remains 0/30.


## Validation update for the web traffic benchmark

The Phase 3 structural validator now checks that the six web benchmark rows map to the intended P1 web source rows, remain explicitly labelled as November 2026 estimated visits, reconcile India visit estimates to the reported country share, and have device shares summing to 100%. A focused four-test unit module covers those same safeguards. The Phase 3 workflow path filters now include Phase 3 research notes and datasets, so changes to these evidence files are not silently skipped by pull-request validation. The new checks still require a fresh workflow run; no new run is claimed here.


## Audience register refresh (17 December 2026)

The 30-row audience evidence register has been refreshed with the latest public-source distinctions. JioHotstar now records the separate 390M CLSA-referenced claim alongside the 451M detailed annual-report narrative and 114M summary-panel conflict. ZEE5's FY26 streaming minutes and Zee portfolio reach are explicitly separated from ZEE5 MAU. ZEE5 CTV's 50M connected-device footprint is recorded as devices, not people or unique viewers. Samsung's TRAI disclosure is used for service/ad-control context only. Moneycontrol's Comscore-reported October 2026 total digital unique visitors (49.98M) is added alongside March 2026 (44.86M), without blending the periods. Aaj Tak's FY26 multiplatform/social audience, mobile-app metrics and website traffic remain separate.

The supplementary November web-traffic benchmark is stored separately because Semrush reports visits, not unique users. This preserves metric integrity and the original supplied monthly-user inputs. See [updated audience evidence register](../data/phase3_audience_evidence_register.csv), [web traffic dataset](../data/phase3_web_traffic_benchmarks.csv), and [public audience review](phase3_public_audience_traffic_review_2026-12-17.md).


## Public-only commercial and production schain check (17 December 2026)

A further public-source-only review was completed without contacting publishers, agencies, SSPs or exchanges. The findings are recorded in [the public-only commercial evidence check](phase3_public_only_commercial_evidence_check_2026-12-17.md).

The review found an official JioHotstar self-serve trial offer showing ₹45 CPM display and ₹75 CPM video on entertainment content, with a ₹50,000 starting campaign budget. These are public self-serve prices, not negotiated enterprise terms, a CTV-specific rate confirmation or guaranteed impression delivery. They have been added to `data/phase3_public_rate_benchmarks.csv` with an explicit official self-serve source type.

ZEE5's official documentation confirms CPM/CPCV video and CPM/CPC display models but no numeric rate. Moneycontrol's current page confirms CPD/CPM/CPC buying but does not publish a current numeric rate. Cricbuzz and HT publish advertising enquiry/media-kit routes; Jagran publishes web formats and a self-serve booking flow whose cost depends on location and impression volume. No current public numeric publisher quote was verified for Samsung TV Plus, Eenadu or Aaj Tak. An older Moneycontrol rate-card page was found but excluded from current quote comparison because its validity could not be established.

No public property-specific guarantee of India-addressable ad impressions was found. Public OpenRTB/IAB and SSP examples are illustrative protocol documentation, not genuine production bid requests from any shortlisted publisher. **Zero provenance-verifiable production schain samples were found.** The schain validator remains tooling only.

No outreach was performed. Publisher-issued negotiated quotes, guaranteed India impressions and production bid-request verification remain open external evidence gates. Commercial qualification remains 0/30.
