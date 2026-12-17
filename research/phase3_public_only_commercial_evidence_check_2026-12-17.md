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
