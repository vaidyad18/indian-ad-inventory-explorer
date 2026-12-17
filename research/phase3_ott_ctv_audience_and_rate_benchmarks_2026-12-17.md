# India OTT/CTV audience and pricing benchmark update

**Research date:** 17 December 2026  
**Scope:** Publicly available market-level audience context and third-party rate observations for the existing OTT/CTV shortlist.  
**Use:** Planning benchmarks only. This is not a publisher media plan, verified rate card, inventory forecast or activation recommendation.

## Executive findings

1. Ormax's 2026 report is reported as estimating 664.9 million Indian online-video viewers and 206.9 million CTV viewers. These are market-level audience-universe estimates, not audience or ad-addressable reach for any individual property. The IBEF summary says the report's survey covered 15,000 respondents across urban and rural India in June-July 2026. [IBEF summary of Ormax OTT Audience Report 2026](https://www.ibef.org/news/india-s-ott-audience-rises-11-to-665-million-connected-tv-audience-surges-60-in-2026-ormax)

2. A separate WPP Media / The Trade Desk study executed by Ormax is reported as estimating 207 million CTV viewers across 62-65 million households. Its dedicated CTV research included 3,000 urban CTV viewers, with household sizing modelled by WPP Media. The same reporting highlights co-viewing: more than 80% of viewing shared, and an estimated 2.5 household members reached by one CTV ad impression. Do not multiply served impressions by 2.5 and call the result verified unique reach; use it as a reason to request household-level reach/frequency methodology. [IAB SEA+India summary](https://iabseaindia.com/blog/the-connected-tv-era-207-million-viewers-are-redefining-indias-television-market/) · [Exchange4Media coverage](https://www.exchange4media.com/digital-news/indias-ctv-audience-hits-207-million-as-rural-viewing-doubles-reshaping-tv-advertising-157474.html)

3. Ormax launched StreamView in January 2026, describing the absence of a centralised measurement system and the lack of objective, independent third-party reporting of OTT viewership in India. This is a useful warning against treating platform MAU, downloads, or different publisher claims as directly comparable without definitions and measurement periods. [Ormax StreamView product note](https://www.ormaxmedia.com/insights/stories/product-launch-ormax-streamview.html)

## Public rate observations

The structured dataset is `data/phase3_public_rate_benchmarks.csv`. It preserves each rate's format, device, unit, source type, date and caveat.

### Government procurement reference

Trade-press reports on the Central Bureau of Communication (CBC) OTT empanelment published the following L-1 benchmarks for government campaigns:

| Format | Device | Reported rate |
|---|---|---:|
| Non-skippable video, 10-second creative | Mobile/Desktop | ₹70 CPM |
| Non-skippable video, 10-second creative | CTV | ₹150 CPM |
| Live-event video, 10-second creative | Mobile/Desktop | ₹125 CPM |
| Display pause ad | Specified OTT placements | ₹80 CPM |
| Home-screen masthead | Mobile/Desktop/CTV | ₹45 CPM |

These are government procurement/empanelment benchmarks, not commercial open-market rate cards for all buyers. Rates are reported exclusive of GST. The published CBC RFP specifies the procurement framework, minimum 80% VTR, third-party ad-server measurement and retention of campaign data; it is not itself the final rate schedule. [Exchange4Media report on CBC rates](https://www.exchange4media.com/digital-news/mib-opens-ott-advertising-pipeline-with-jiohotstar-zee5-amazon-mx-player-and-fancode-157771.html) · [CBC OTT RFP PDF](https://cbcindia.gov.in/cbc/public/uploads/website_advisory/InvitingapplicationsfortheOver-The-TopOTTPlatformsforempanelmentwithCBCforpublicityofCentralGovernmentadvertisements-Reg-1556-advisoryFile.pdf)

### Third-party marketplace observations

The Media Ant public listings observed on 17 December 2026 showed:

- JioHotstar CTV video: ₹0.12 per impression, normalized to ₹120 CPM.
- ZEE5 CTV video: ₹0.351 per impression, normalized to ₹351 CPM.
- Samsung CTV video: ₹0.51 per impression, normalized to ₹510 CPM.
- JioHotstar display banner: ₹0.058 per impression, normalized to ₹58 CPM.
- ZEE5 display banner: ₹0.131 per impression, normalized to ₹131 CPM.
- ZEE5 video: ₹0.124 per impression, normalized to ₹124 CPM.

These are marketplace-listed base rates, not direct publisher quotes. The Samsung CTV listing is not proof that the listed supply is specifically India Samsung TV Plus inventory. The marketplace also shows audience figures that should not be imported into the property register without separate scope and methodology validation. [The Media Ant CTV listings](https://sst.themediaant.com/ctv?templateId=6960c8946ee3ce02bf74002b) · [The Media Ant digital listings](https://www.themediaant.com/digital?targetingFilters=Language&templateId=590c4eef8ead0ea97af7c385) · [ZEE5 listing detail](https://tmatesting.themediaant.com/digital/zee5-advertising)

## Buyer interpretation

- Do not average CBC procurement rates and marketplace rates into one CPM. They represent different buying contexts, formats and commercial scopes.
- Do not compare video CPM with display CPM without preserving format and duration.
- Do not treat a marketplace listing as proof of inventory availability, deal access, guaranteed impressions, India targeting, publisher authorization or net payable cost.
- Do not treat market-wide OTT/CTV audience totals as reach for JioHotstar, ZEE5 or Samsung TV Plus.
- For CTV, require household-level reach and frequency methodology, deduplication across devices, and clear treatment of co-viewing.
- Preserve taxes, platform fees, agency fees, service costs, minimum spends, targeting premiums, creative duration and make-good terms as separate fields when a real quote becomes available.

## Impact on Phase 3 decisions

This update improves the external benchmark layer but does not change the 30-property decision register or the 11 P1 outreach priorities. No publisher or SSP outreach has been sent. No new publisher-specific India audience, production schain, contractual right or delivery-quality evidence has been established.

**Commercial qualification remains 0/30.** Use the new benchmark CSV as context for planning and future quote comparisons only.
