# Phase 3 public-only commercial evidence check

**Research date:** 17 December 2026  
**Scope:** Publicly accessible sources only. No publisher, agency, SSP or exchange outreach was made.  
**Decision rule:** Record a numeric price only with its source type and scope. A public booking price or marketplace listing is not relabelled as a publisher quote. A public protocol example is not relabelled as a production bid request.

## Executive result

- **Actual publisher-issued, property-specific negotiated quotes:** not located for the P1 shortlist.
- **Public publisher pricing:** one useful official JioHotstar self-serve offer was found. Other official pages mostly describe buying models or formats without numeric prices.
- **Guaranteed India-specific ad impressions:** no public property-level guarantee located.
- **Production bid-request SupplyChain samples for the shortlisted properties:** none located. Public OpenRTB specification examples exist, but they are illustrative protocol examples, not genuine traffic from these publishers or their SSP routes.
- **Activation status:** unchanged; no property is commercially qualified.

## P1 publisher-by-publisher public evidence

| P1 property | Public pricing / buying evidence found | Actual quote or India delivery guarantee? |
|---|---|---|
| JioHotstar OTT | Official self-serve page states trial pricing of ₹75 CPM video and ₹45 CPM display on entertainment content, with a ₹50,000 starting campaign budget and budgets scaling to ₹10 lakh. Campaign FAQ describes estimates of impressions, reach and eCPM. | **Public self-serve offer found.** Not a negotiated quote, and no guaranteed impression quantity is published. |
| JioHotstar CTV | Same official self-serve offer is visible, but the public page does not clearly provide a separately guaranteed CTV-only price or CTV impression commitment. | **No CTV-specific guarantee found.** Do not assume the general offer maps to CTV. |
| ZEE5 OTT | Official Ads Manager help confirms video CPM/CPCV and display CPM/CPC. It says price varies with targeting level; no numeric current rate is shown in the reviewed official documentation. | No numeric publisher quote or impression guarantee found. |
| ZEE5 CTV | Same pricing-model documentation; no distinct CTV rate or India CTV delivery guarantee found. | No numeric publisher quote or impression guarantee found. |
| Samsung TV Plus CTV | Public Samsung/industry material describes the service and ad-control context. A Samsung Ads media deck located in public search is dated and is not a current India TV Plus rate card. | No current India TV Plus publisher quote or guaranteed impression commitment found. |
| Moneycontrol Web | Current official advertising page lists CPD, CPM and CPC buying options and describes formats. An older detailed rate-card page is publicly indexed but is not treated as current. | No current numeric publisher quote or guaranteed impression commitment found. |
| Cricbuzz Web | Official Advertise With Us page provides an enquiry route and office contact, but no numeric public rate card. | No public numeric quote or guarantee found. |
| Hindustan Times Web | Official HT Group advertising page lists display, sponsored content, newsletter sponsorship and programmatic support; offers a media kit on request. | No public numeric quote or guarantee found. |
| Jagran Web | Official Jagran web advertising page lists ad formats and contact details. Its official self-serve Ads.Jagran.com describes location, platform and impression-volume-based buying and post-campaign reporting, but no fixed numeric rate is exposed in the reviewed page. | Public self-serve booking route found; no publicly visible numeric quote or guaranteed impression commitment. |
| Eenadu Web | No current public digital rate card or numeric web CPM quote verified in this check. Search-engine access to the publisher domain was restricted, so this is not proof that no public material exists. | Not found / not verified. |
| Aaj Tak Web | No current public property-specific digital rate card or guaranteed website impression commitment verified in this check. | Not found / not verified. |

## Important price distinctions

1. **JioHotstar official self-serve pricing:** ₹45 CPM display and ₹75 CPM video are official publicly displayed trial rates, subject to the platform's campaign setup and terms. The page states a ₹50,000 starting campaign budget. These rates are not evidence of a guaranteed number of impressions, a bespoke enterprise deal, or a CTV-specific rate.
2. **ZEE5 official pricing documentation:** establishes available pricing models, not actual numeric prices.
3. **Moneycontrol archived rate-card page:** numeric values are visible in an older public page, but the page's current validity could not be established. It is excluded from current quote comparison.
4. **Third-party marketplace and government procurement benchmarks:** remain in `data/phase3_public_rate_benchmarks.csv` with their original source-type labels. They are not publisher-issued commercial quotes and must not be blended with JioHotstar's self-serve offer.

## Production bid-request / schain evidence check

The public search located:
- IAB Tech Lab's OpenRTB SupplyChain object specification and illustrative complete/incomplete examples.
- IAB's OpenRTB bid-request sample documentation.
- An SSP's public OpenRTB request/response examples.

These examples demonstrate the schema and validation shape only. They do **not** establish that a real production request originated from JioHotstar, ZEE5, Samsung TV Plus, Moneycontrol, Cricbuzz, HT, Jagran, Eenadu or Aaj Tak. No public, provenance-verifiable production bid request containing the actual property, India geography, device/format and complete `source.ext.schain` was found.

Therefore:
- Production schain sample count obtained from public sources: **0**.
- Publisher/SSP transaction-path verification: **not verified**.
- The repository's schain intake template and validator remain tooling, not evidence.
- Do not copy IAB's illustrative sample into the intake folder as if it were a real publisher sample.

## Sources reviewed

- [JioHotstar official self-serve advertising platform](https://ads.hotstar.com/)
- [JioHotstar official self-serve FAQ](https://ads.hotstar.com/frequently-asked-questions/)
- [ZEE5 official Ads Manager pricing-model documentation](https://adsmanagerhelp.zee5.com/portal/en/kb/articles/what-are-the-pricing-models-available)
- [Moneycontrol official advertising page](https://www.moneycontrol.com/advertise-on-moneycontrol.html)
- [Moneycontrol older detailed rate-card page](https://images.moneycontrol.com/advertise/target_tact.html)
- [Cricbuzz official Advertise With Us page](https://cb-prod-web-lb.cricbuzz.com/info/advertise)
- [Hindustan Times Group official advertising page](https://hindustantimesgroup.com/advertise/)
- [Jagran official web advertising page](https://www.jagran.com/advertise-withus.html)
- [Jagran official self-serve advertising FAQ](https://ads.jagran.com/faqs)
- [Jagran official self-serve booking page](https://ads.jagran.com/)
- [IAB Tech Lab OpenRTB SupplyChain object examples](https://github.com/InteractiveAdvertisingBureau/openrtb/blob/main/supplychainobject.md)
- [IAB Tech Lab OpenRTB bid request/response sample documentation](https://iabtechlab.com/wp-content/uploads/2022/04/OpenRTB-2-6_FINAL.pdf)
- [Index Exchange public OpenRTB examples](https://kb.indexexchange.com/dsps/open-rtb/examples_of_openrtb_requests_and_responses.htm)

## Conclusion

The public-only check adds one current official numeric self-serve offer (JioHotstar), confirms ZEE5's pricing models and identifies official buying routes for several web publishers. It does **not** uncover current publisher-issued negotiated quotes, property-level guaranteed India impressions, or genuine production schain samples. Those gaps are intentionally left open. No outreach was performed and no commercial or supply-path pass is awarded.


## Public-source factual validation addendum (17 December 2026)

This addendum records additional first-party evidence located after the initial public-only check. It does not change commercial qualification or claim direct publisher confirmation.

### JioHotstar: first-party audience and targeting evidence

- Reliance Industries' FY 2025-26 Media & Entertainment report states that JioHotstar averaged **451 million monthly active users** during FY 2025-26. This is a platform-level annual average and must not be confused with a current daily audience, India-only ad-addressable users, OTT-only users, or CTV-only users. The app's supplied source input of 35 crore (350 million) is therefore not the same figure; preserve the original input and expose the difference as a source reconciliation item rather than silently overwriting it.
- JioStar's 21 July 2025 CTV playbook release, developed with Ipsos and based on platform analytics plus a June 2025 national study, reports for JioHotstar CTV: 3.1x co-viewing, 90% high/medium affluence, 81% NCCS AB, 61% Top 8 metro concentration, Hindi reach 74%, English reach 53%, and 40% of total watch time from CTV. These are publisher-reported study metrics with a dated scope; they are useful validation anchors, not universal audience splits or additive user counts.
- JioHotstar's current Ads Manager FAQ confirms campaign targeting dimensions including language, platform, age, gender, state/city geography, interests, device price, subscription level and socio-economic status. It also states that the platform estimates reach and impressions, but delivery commitment is on impressions rather than reach. This distinction supports keeping modeled reach separate from committed impressions.
- The official JioHotstar targeting page lists language, geography, gender, age and platform options, including Android TV/Firestick, Android and iOS.

### ZEE5: first-party targeting and buying evidence

- ZEE5 Ads Manager's official targeting documentation confirms first-party age and gender targeting, India city/state geography, interests, language, desktop/mobile/tablet/CTV platforms, OS/device targeting, carrier, time/date, network and frequency capping.
- ZEE5's official pricing documentation confirms video CPM/CPCV and display CPM/CPC models. It says pricing varies with targeting depth, but does not publish a numeric current rate in the reviewed documentation.
- These sources validate that the explorer's targeting dimensions are commercially meaningful options on ZEE5. They do not validate the explorer's estimated demographic percentages, property MAU, metro weights or CPM floor.

### Evidence sources

1. Reliance Industries FY 2025-26 Media & Entertainment report: https://www.ril.com/ar2025-26/media-and-entertainment.html
2. JioStar, “Launches Connected TV Playbook to Decode India’s Premium Living Room Audiences”, 21 July 2025: https://www.jiostar.com/news/jiostar-launches-connected-tv-playbook-to-decode-indias-premium-living-room-audiences/
3. JioHotstar Ads Manager FAQ: https://ads.hotstar.com/frequently-asked-questions/
4. JioHotstar targeting: https://ads.hotstar.com/targeting/
5. ZEE5 Ads Manager targeting features: https://adsmanagerhelp.zee5.com/portal/en/kb/articles/what-are-the-targeting-features-available
6. ZEE5 Ads Manager pricing models: https://adsmanagerhelp.zee5.com/portal/en/kb/articles/what-are-the-pricing-models-available

### Updated interpretation and open gaps

- **JioHotstar overall scale:** a first-party FY 2025-26 average MAU figure is now available (451m). It is not directly comparable to the assignment's supplied 350m input without matching measurement period, geography, platform scope and definition. The source input remains preserved pending reconciliation.
- **JioHotstar CTV:** there is now dated publisher/Ipsos study evidence for audience composition and metro/language signals. Do not transplant those CTV-specific figures to OTT/mobile or treat them as all-platform demographic splits.
- **ZEE5:** first-party documentation validates available targeting controls and pricing models, not numeric audience composition or a current rate card.
- **Other P1 properties:** no new first-party numerical audience or current rate evidence is asserted by this addendum. Existing public-only findings remain as recorded above.
- **No publisher, agency, SSP or exchange was contacted.** Current negotiated quotes, property-level guaranteed India impressions and provenance-verifiable production schain samples remain unverified. No property is commercially qualified for activation.


### Additional publisher evidence: Moneycontrol, HT Media, Jagran and Samsung

- **Moneycontrol:** its official advertising page states 99m+ monthly unique users and publishes a traffic table sourced to Google Analytics, December 2023: 98.5m total unique visitors across web, mobile and app (12m web, 80.2m mobile, 6.3m app), with 2,914m page views. The same page reports a 75% male / 25% female profile, but the source date and methodology are not sufficiently current or detailed to treat this as a current measured gender split. A newer Moneycontrol article citing Comscore reports 49.98m unique visitors in October 2026 across desktop, mobile and social; that is a different measurement source and scope. Keep both with dates and definitions, do not add them or substitute one for another. The official ad page confirms CPD, CPM and CPC buying, web/mobile/app display, video and native formats, and geography/section targeting.
- **Hindustan Times / HT Media:** HT Media's official advertiser page reports 169m users on digital platforms across its portfolio. This is group-wide, not Hindustan Times website-only. The HT title page reports 8.6m daily print readers, sourced to IRS Q4 2019; this is print readership and dated, not digital MAU. Neither figure should be inserted as HT website MAU.
- **Jagran:** Jagran Prakashan's corporate group profile reports 40m+ monthly average unique visitors and 343m monthly average page views across its digital properties. Its FY26 annual-report disclosure cites Comscore MMX Multi-Platform unique visitors, mobile and desktop, March 2026 India, with 119m+ total digital population in the News/Information category across its digital portfolio. These are group/portfolio measures, not Jagran.com-only MAU. The annual report also states Jagran.com ranked among the Top 5 Hindi news websites in March 2026 and No. 1 in April 2026 per Comscore.
- **Samsung TV Plus / Samsung Ads:** Samsung DSP's official TV Plus audience-builder documentation says its exposed TV Plus data scope is limited to contracted content partners in the US, Canada, Spain, UK, France, Italy, Germany, Switzerland and Austria. India is not listed among the supported regions for that specific audience-builder feature. This does not prove Samsung TV Plus has no India inventory; it means this particular Samsung DSP audience-building evidence cannot validate Indian TV Plus audiences. India-specific inventory and seller path remain unverified.

### Additional evidence sources

7. Moneycontrol official advertising page (99m+ monthly unique users; GA December 2023 traffic table): https://www.moneycontrol.com/advertise-on-moneycontrol.html
8. Moneycontrol October 2026 Comscore report (49.98m unique visitors across desktop, mobile and social): https://www.moneycontrol.com/news/business/moneycontrol-remains-india-s-top-business-news-platform-in-october-14096275.html
9. HT Media official advertiser solutions (169m digital-platform users, group-wide): https://www.htmedia.in/advertisers
10. Hindustan Times title page (8.6m daily print readers; IRS Q4 2019): https://www.htmedia.in/hindustan-times
11. Jagran Prakashan corporate group profile (40m+ monthly average unique visitors and 343m monthly page views across digital properties): https://jlink.dainikjagran.com/jlink/about/
12. Jagran Prakashan FY26 annual report / Comscore March 2026 figures: https://www.nseindia.com/get-quotes/equity?symbol=JAGRAN
13. Jagran official advertising enquiries: https://www.jagran.com/advertise-withus.html
14. Samsung DSP TV Plus audience-builder data-scope documentation: https://help.dsp.samsungads.com/docs/tv-plus

### Interpretation guardrails

These publisher/group-wide audience disclosures strengthen identity and scale evidence, but they do not prove the supplied inventory row's property-level India MAU, monetizable ad reach, unique web-only users, gender/age splits, or available impressions. Preserve source metric, scope, date and measurement provider separately. Do not use a portfolio metric as a property MAU. Do not treat the absence of a public number as zero audience.
