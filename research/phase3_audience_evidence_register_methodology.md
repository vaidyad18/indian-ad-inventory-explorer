# Phase 3 audience evidence register

**Research cut-off:** 17 December 2026  
**Coverage:** All 30 original source rows  
**Purpose:** Separate the supplied monthly-user values from publicly supportable audience metrics, preserving metric definition, geography, period and property scope.

## Key findings

- **30/30 source rows are classified.** The register does not silently replace the original supplied monthly-user values.
- **JioHotstar has an issuer-reporting conflict requiring clarification.** The FY2025-26 RIL/JioStar annual-report page's detailed narrative states 451M average MAUs, while the same page's summary panel states 114M. These figures are not reconciled in the public page. The register flags the conflict rather than selecting one. Neither figure is ad-addressable impressions or a mobile/CTV split.
- **Moneycontrol has a useful dated third-party metric.** Moneycontrol reported Comscore India total digital unique visitors of 44.86M for March 2026. The public statement does not provide a clean web-only versus app-only split or ad-eligible impression count.
- **Jagran has portfolio-level Comscore context, not a Jagran.com audience count.** Its FY26 annual report reports 119M+ News & Information total digital population for March 2026 and a #4 Hindi News rank for Jagran.com. The 119M+ figure must not be assigned to jagran.com alone.
- **Aaj Tak has a broad multiplatform metric and a separate app metric.** TV Today's FY26 annual report reports 150M average monthly unique visitors for Hindi News entities using Comscore multiplatform data that includes social. A separate Comscore Mobile Metrix table in DB Corp's FY27 Q2 filing lists Aaj Tak mobile-app monthly unique visitors at 2.0M in Aug 2026. Neither figure is equivalent to aajtak.in website-only MAU.
- **Downloads, channel counts, availability, market-wide audience and third-party estimates are not property MAU.** They are marked as proxy/context or unverified evidence and are not used as audience inputs for valuation.
- **CTV audience evidence remains weak at property level.** Ormax estimates India's overall CTV audience at 206.9M in 2026, but this is a market universe, not reach for JioHotstar CTV, Samsung TV Plus, ZEE5 CTV or another named property.

## Interpretation rules

1. Monthly users, monthly unique visitors, reach, app downloads, subscriptions, watch minutes, visits and impressions remain separate measures.
2. A measurement period, geography and platform scope must accompany every audience number.
3. Portfolio, group, social, web/app and cross-device figures must not be assigned to an individual property unless the source explicitly supports that mapping.
4. Market-wide OTT/CTV audience estimates are context only. They are not a proxy for a named publisher's reach.
5. Audience evidence alone does not establish sellable ad impressions, fill, ad load, viewability, IVT, commercial rights or delivery quality.
6. No audience figure in this register qualifies any inventory for activation.

## Sources

- [RIL/JioStar FY2025-26 media and entertainment report](https://www.ril.com/ar2025-26/media-and-entertainment.html): conflicting 451M detailed narrative and 114M summary-panel JioHotstar MAU figures.
- [Ormax OTT Audience Report 2026](https://www.ormaxmedia.com/stories/the-ormax-ott-audience-report-2026): 664.9M India online-video audience and 206.9M CTV audience; market-level definitions based on recent viewing.
- [Moneycontrol's Comscore March 2026 report](https://www.moneycontrol.com/news/business/moneycontrol-retains-no-1-position-in-business-news-readership-beats-the-economic-times-13896447.html): 44.86M India total digital unique visitors.
- [Jagran Prakashan FY2025-26 annual report](https://nsearchives.nseindia.com/corporate/JAGRAN_21082026182334_JPLNOTICEANDANNUALREPORT21082026.pdf): 119M+ News & Information digital population and category rankings; not Jagran.com-only unique visitors.
- [TV Today FY2025-26 annual report](https://assets.stockscans.in/docs/ppvmu8q7lpqfwuq68ftghpdh.pdf): 150M average monthly unique visitors for Hindi News entities on Comscore multiplatform including social.
- [DB Corp Q2 FY2026-27 investor filing](https://storage.googleapis.com/webimages.dbcorp.in/investor/DBCL_Outcome_02nd_quarter_%20half_year_ended_September_30_2026.pdf): Aaj Tak mobile app 2.0M monthly unique visitors in Aug 2026, Comscore Mobile Metrix.

## Files

- `data/phase3_audience_evidence_register.csv`: 30-row property-level classification and permitted-use register.
- `tests/test_audience_evidence_register.py`: coverage, scope and anti-misclassification tests.

The register is a due-diligence aid. It does not claim independent access to the underlying paid Comscore/Ormax datasets; it records public disclosures of those measurements and their stated scope.
