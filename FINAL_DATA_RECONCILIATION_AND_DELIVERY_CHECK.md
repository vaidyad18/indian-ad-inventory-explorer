# Final data reconciliation and delivery verification

**Audit date:** 17 December 2026  
**Repository:** `vaidyad18/indian-ad-inventory-explorer`  
**Scope:** Final pass against the assignment's 30 source rows, current Phase 3 evidence registers, public-source research, app behavior reported by the user, and available CI history.

## 1. Data reconciliation decisions

The original `data/source_inventory.csv` remains the immutable assignment input. No supplied monthly-user or source-CPM values are overwritten by newer external metrics. The normalized ledger continues to preserve all 30 source rows and the 26 canonical property mapping.

| Property / source row | New public evidence | Reconciliation decision |
|---|---|---|
| JioHotstar OTT (row 1) | RIL FY26 annual-report narrative reports 451M average MAU; a separate summary panel reports 114M; third-party reporting cites 390M. The issuer report therefore contains an unresolved internal discrepancy, and the third-party figure has a separate basis. | Preserve the supplied 350M input. Record all three public claims with source, period and scope. Do not substitute any of them into the app or treat platform MAU as OTT-only or impressions. |
| JioHotstar CTV (row 12) | JioStar's June 2025 CTV playbook reports CTV-specific study findings, including 61% Top 8 metro audience, 90% high/medium affluence and 81% NCCS AB. | Use only as dated CTV-specific context. Do not transfer these percentages to JioHotstar OTT or use them as current measured demographic cross-tabs. Keep the historic 52M+ CTV MAU claim separately dated. |
| ZEE5 OTT / CTV (rows 4 and 19) | Official Ads Manager documentation describes targeting dimensions and CPM/CPC/CPCV buying models. FY26 reporting includes streaming minutes and connected-device footprint, not a verified property-level monthly unique audience or eligible ad impressions. | Retain the supplied 79M OTT and 7.5M CTV inputs as unverified source inputs. Do not convert streaming minutes, group reach or connected-device footprint into MAU, people or impressions. |
| Moneycontrol Web (row 21) | Official advertising page provides GA December 2023 figures and buying formats; an October 2026 Comscore-reported article reports 49.98M total digital unique visitors. | Preserve the 44.86M supplied input. Record dated measurement claims separately and do not conflate GA traffic with Comscore total-digital visitors or infer web-only uniques/impressions. |
| Hindustan Times Web (row 26) | HT Media reports 169M users across group digital platforms; Hindustan Times title page reports 8.6M daily print readers from IRS Q4 2019. | Neither is HT.com-only digital MAU. Keep the 60M supplied input unverified. |
| Jagran Web (row 28) | Jagran group reports 40M+ monthly average unique visitors and 343M monthly average page views across digital properties; FY26 annual-report/Comscore reporting includes 119M+ News & Information total digital population across a wider portfolio. | Neither group metric is Jagran.com-only MAU. Keep the 50M supplied input unverified. |
| Samsung TV Plus CTV (row 18) | Samsung DSP's documented TV Plus Audience Builder coverage lists selected non-India regions and does not list India. | This limits the scope of that specific audience-builder evidence only. It does not prove no India inventory exists. Keep India audience, seller path and addressable impressions unverified. |
| Cricbuzz Web (row 23) | Official advertising page provides an enquiry route, but no numeric public media kit was established in this pass. | Do not infer a numeric audience or rate from the enquiry page. Keep supplied 60M unverified. |
| Eenadu / Aaj Tak Web | No new property-only India web unique-visitor and eligible-impression evidence established in this pass. | Keep supplied inputs unverified; do not substitute app, social, group or third-party traffic figures for website-only MAU. |

## 2. App data and model integrity

- Source input values remain unchanged. Derived audience, geography, affinity and floor-CPM assumptions remain labelled as estimates with method and confidence.
- JioHotstar OTT and CTV user inputs remain separate and are not summed.
- ZEE5 OTT and CTV remain separate environments under the same canonical property; the supplied values are not converted into deduplicated people.
- Portfolio reach, device footprint, downloads, streaming minutes, monthly active users, monthly unique visitors, modeled reach and ad impressions remain distinct metric types.
- No public metric discovered in this pass justifies replacing a supplied row with a verified property-specific monthly audience or eligible impression count.
- No property becomes commercially qualified from this research. Publisher quotes, written inventory terms, exact app/bundle IDs, authorized seller path, production OpenRTB SupplyChain samples and delivery evidence remain activation gates.

## 3. Existing app validation evidence

The user has reported and shown live-app checks for:
- Main inventory table rendering.
- Evaluation brief preset returning JioHotstar and ZEE5.
- JioHotstar detail view, including audience and metro estimates, CPM values, and method/confidence disclosures.
- Numeric sorting in both directions.
- CSV export.

Automated validation was previously completed on merged PR #7. The Explorer validation and Phase 3 validation workflows passed on PR #7 head commit `b3da45c6be0c299246a63f219a39b0193c033f5f` (workflow runs 50035581338 and 50035581488).

These checks establish implemented behavior and regression coverage, not factual accuracy of modeled audience profiles or commercial availability.

## 4. Final delivery checks and limitations

| Check | Result | Evidence / limitation |
|---|---|---|
| 30 source rows retained and mapped to 26 canonical properties | PASS | Source and normalized CSVs inspected. |
| Evaluation brief regression | PASS | PR #7 automated test passed; user also observed the expected two live results. |
| Numeric sorting and CSV export | PASS | User confirmed both in the deployed app. |
| Detail view and method/confidence disclosure | PASS | User screenshots showed the detail view and disclosure. |
| Public/incognito access | NOT INDEPENDENTLY VERIFIED | The live URL could not be inspected by the available web viewer. User should confirm in a private browser window on a signed-out session. |
| Fresh clone, dependency install and local test suite | BLOCKED IN THIS ENVIRONMENT | A clean Git clone was attempted, but this execution environment could not resolve github.com (DNS/network restriction). This is not a repository test failure. Prior GitHub Actions validation passed. |
| Submission email and AI-use disclosure | PREPAREDNESS ONLY | The assignment requires an email and AI-use disclosure. No email has been sent. |

## 5. Public-source reference list

- RIL FY26 Media & Entertainment annual-report narrative: https://www.ril.com/ar2025-26/media-and-entertainment.html
- JioStar CTV playbook release: https://www.jiostar.com/news/jiostar-launches-connected-tv-playbook-to-decode-indias-premium-living-room-audiences/
- JioHotstar Ads Manager FAQ: https://ads.hotstar.com/frequently-asked-questions/
- ZEE5 Ads Manager targeting: https://adsmanagerhelp.zee5.com/portal/en/kb/articles/what-are-the-targeting-features-available
- ZEE5 Ads Manager pricing models: https://adsmanagerhelp.zee5.com/portal/en/kb/articles/what-are-the-pricing-models-available
- Moneycontrol advertising page: https://www.moneycontrol.com/advertise-on-moneycontrol.html
- Moneycontrol October 2026 Comscore report: https://www.moneycontrol.com/news/business/moneycontrol-remains-india-s-top-business-news-platform-in-october-14096275.html
- HT Media advertiser page: https://www.htmedia.in/advertisers
- Hindustan Times title page: https://www.htmedia.in/hindustan-times
- Jagran group profile: https://jlink.dainikjagran.com/jlink/about/
- Jagran FY26 annual-report PDF: https://nsearchives.nseindia.com/corporate/JAGRAN_21082026182334_JPLNOTICEANDANNUALREPORT21082026.pdf
- Samsung TV Plus Audience Builder scope: https://help.dsp.samsungads.com/docs/tv-plus
- Cricbuzz advertising page: https://cb-prod-web-lb.cricbuzz.com/info/advertise

## 6. Final status

The project is functionally complete for the assignment walkthrough based on the implemented feature set, prior passing CI and user-run live checks. The principal remaining uncertainty is factual data accuracy, especially property-specific India audiences and monetizable impressions. Two external checks remain unverified from this environment: private/incognito hosted access and a fresh local clone/install/test. Neither should be represented as completed until actually performed.

Do not alter the original source inputs or claim publisher confirmation, guaranteed reach, negotiated pricing or activation-ready supply.
