# Phase 3 - Public audience and traffic evidence update

**Research cut-off:** 17 December 2026  
**Scope:** Public-source update for the 11 P1 inventory scopes and the wider Indian OTT/CTV market. No publisher or SSP outreach was sent.

## Executive interpretation

This pass adds a comparable directional traffic layer for six P1 web domains and clarifies the strongest recent public OTT/CTV audience evidence. It does not convert visits, downloads, watch minutes, device counts or portfolio reach into unique users or sellable impressions.

### Web traffic benchmark: November 2026

The structured row-level data is in `data/phase3_web_traffic_benchmarks.csv`. Semrush Traffic Analytics estimates the following monthly visits and country splits:

| P1 web domain | All-country visits | India share | Estimated India visits | Desktop / mobile |
|---|---:|---:|---:|---:|
| Cricbuzz | 192.64M | 67.91% | 130.82M | 27.24% / 72.76% |
| AajTak.in | 86.75M | 92.70% | 80.42M | 7.14% / 92.86% |
| Moneycontrol.com | 83.13M | 87.46% | 72.71M | 11.46% / 88.54% |
| Jagran.com | 70.21M | 96.47% | 67.73M | 3.87% / 96.13% |
| HindustanTimes.com | 57.58M | 75.84% | 43.67M | 5.87% / 94.13% |
| Eenadu.net | 30.92M | 58.76% | 18.17M | 28.45% / 71.55% |

**Important:** These are estimated visits, not unique visitors, MAU, reach or impressions. They are a directional web-traffic comparison only. The estimated India visit counts are the provider's country breakdown, not independently audited campaign inventory. They must not replace Comscore or publisher-reported unique-user metrics.

Sources:
- [Semrush: Cricbuzz](https://www.semrush.com/website/cricbuzz.com/overview/)
- [Semrush: AajTak](https://www.semrush.com/website/aajtak.in/overview/)
- [Semrush: Moneycontrol](https://www.semrush.com/website/moneycontrol.com/overview/)
- [Semrush: Jagran](https://www.semrush.com/website/jagran.com/overview/)
- [Semrush: Hindustan Times](https://www.semrush.com/website/hindustantimes.com/overview/)
- [Semrush: Eenadu](https://www.semrush.com/website/eenadu.net/overview/)

### OTT and CTV evidence clarified

- **JioHotstar OTT:** Reliance/JioStar FY2025-26 reporting states 451M average MAU in the detailed narrative. Other public reporting cites 390M, while the same annual-report package has a conflicting 114M summary-panel value. Retain the conflict in the audience register. Do not pick a convenient number or treat any platform-level MAU as ad-addressable OTT impressions. The FY26 metric does not split OTT and CTV.
- **ZEE5 OTT:** ZEE's FY26 annual report states around 102 billion streaming minutes for ZEE5 and reports 800M+ monthly omni-channel unique reach for the wider Zee network. The latter is not ZEE5 MAU. Streaming minutes are engagement, not unique users.
- **ZEE5 CTV:** The FY26 annual-report material states 50M connected devices accessed ZEE5 content and that this represents more than 80% of CTV homes in India. This is a connected-device footprint/usage claim, not 50M unique monthly viewers or ad-addressable impressions. Require period, active-device definition, deduplication, India ad eligibility and sellable impression counts.
- **India market context:** Ormax's 2026 primary-research report estimates 664.9M people watched online video at least once in the prior month and 206.9M CTV viewers. It surveyed 15,000 respondents in June-July 2026. These are market-universe estimates, not any named publisher's audience.
- **CTV co-viewing:** The separate WPP Media / The Trade Desk study reported 207M CTV viewers across 62-65M households and high shared viewing. Household co-viewing must be measured separately; do not multiply impressions by household size to create unique reach.
- **Samsung TV Plus:** Samsung's response to TRAI identifies TV Plus as pre-installed on eligible Samsung smart TVs and states Samsung controls the advertising. It supports service identity and sales-control context, not India MAU, eligible impressions, current CPM or app/bundle-specific seller authorization.

Sources:
- [Reliance FY26 annual report](https://www.ril.com/ar2025-26/media-and-entertainment.html)
- [CLSA-referenced India OTT market reporting](https://www.ibef.org/news/india-s-ott-market-expands-to-1-45-billion-monthly-active-users-driven-by-data-smartphones)
- [ZEE FY26 annual report](https://www.zee.com/investor-relations/annual-report-2026/)
- [ZEE5 FY26 CTV and streaming disclosure](https://www.zee.com/investor-relations/annual-report-2026/pdf-zee/kids.pdf)
- [Ormax OTT Audience Report 2026](https://www.ormaxmedia.com/stories/the-ormax-ott-audience-report-2026)
- [Samsung response in TRAI consultation](https://www.trai.gov.in/sites/default/files/2026-04/CP_06042026.pdf)

## Impact on P1 ordering

The P1 ranking remains an evidence-readiness and buyer-workflow order, not a reach leaderboard. The new traffic estimates strengthen the web-side scale context for Cricbuzz, Aaj Tak, Moneycontrol and Jagran, but do not establish unique audience or ad delivery. They do not justify reordering based on raw visits alone. The five OTT/CTV P1 scopes remain ahead because their public ad-product and buying-route evidence is more directly documented, while their device-specific sellable volumes and seller paths remain open.

For web P1:
- **Cricbuzz** has the largest estimated India visits in this sample, but no equivalent current unique-user or guaranteed-impression figure was established.
- **Aaj Tak** has high estimated India domain visits, but the FY26 Comscore claim includes social/multiplatform scope and must remain separate from website traffic. The Comscore app metric is separate again.
- **Moneycontrol** has stronger third-party unique-user evidence than the other web P1 properties: Comscore reported 49.98M total digital unique visitors in October 2026 and 44.86M in March 2026. The publisher needs to clarify web/app scope and provide current ad-addressable impressions.
- **Jagran** has a November Semrush estimate of 67.73M India visits; this does not resolve Comscore's portfolio-level reach and property-specific unique-user ambiguity.
- **Hindustan Times** has a November Semrush estimate of 43.67M India visits; this is domain traffic, not the HT Group's total audience.
- **Eenadu** has 18.17M estimated India visits against 30.92M all-country visits; this is a useful geography warning, not a user count.

## What remains externally blocked

The no-outreach constraint means the following cannot be closed from public research alone:
1. Current India-eligible ad impressions by property, device, format and period.
2. Current publisher-issued rate cards/quotes, net payable rates, guarantees, minimums and make-good terms.
3. Exact CTV bundle IDs and region-specific seller mapping for Samsung Tizen, JioHotstar CTV and ZEE5 CTV.
4. Genuine production OpenRTB schain samples for each proposed route.
5. Campaign delivery reports covering viewability/VTR, IVT, frequency, pacing and make-goods.
6. Publisher confirmation of legal inventory ownership, India rights and the actual sales route for ambiguous apps/services.

**Decision remains 0/30 commercially qualified.** P1 means prioritize buyer-side diligence, not purchase approval. No source CPM or third-party benchmark is treated as a publisher quote.
