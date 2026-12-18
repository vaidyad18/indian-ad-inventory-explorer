# Phase 3 - OTT/CTV app identity and supply-chain evidence

**Review date:** 2026-12-16  
**Properties:** JioHotstar, ZEE5 and Samsung TV Plus.

## 1. JioHotstar - app-ads.txt endpoint

The candidate endpoint `https://www.hotstar.com/app-ads.txt` was discoverable as text/plain. The available indexed retrieval did not expose the seller lines, so the file cannot yet be parsed or reconciled. This is an endpoint observation only, not seller authorization verification.

Required next evidence:
- Exact Android TV, Android mobile and iOS store URLs and bundle/package IDs.
- Developer website exactly as listed in each store.
- Current full app-ads.txt contents and crawl date.
- Seller account reconciliation against sellers.json and actual bid-request SupplyChain objects.

Source: [Hotstar app-ads.txt candidate](https://www.hotstar.com/app-ads.txt).

## 2. ZEE5 - app identity

The Google Play India listing identifies:
- App: Zee 5
- Package: `com.graymatrix.did`
- Developer: Z5X Global FZ-LLC
- Store monetization disclosure: Contains ads
- Store downloads: 100M+ (cumulative, not India MAU)

This resolves the Android app package and identifies the named developer entity. It does not prove that the app's India inventory is sold by Z5X Global FZ-LLC, that the full download count is Indian, or that any specific reseller is authorized. The store listing's public Website link must be followed and its exact domain checked for app-ads.txt. The file and seller accounts remain unverified in this pass.

Source: [Google Play India listing](https://play.google.com/store/apps/details?gl=IN&hl=en&id=com.graymatrix.did).

## 3. Samsung TV Plus - strongest CTV ownership and ad-control evidence

Samsung's response to TRAI provides unusually useful first-party CTV evidence:
- Samsung TV Plus is a secure OTT application preinstalled on Samsung Smart TV models from 2017 onward, and on select other Samsung devices.
- It had over 150 linear channels in India as of September 5, 2025.
- Samsung says it controls the advertising itself and does not depend on content partners to control ad content.
- Samsung describes FAST commercial arrangements as a combination of ad-inventory sharing and revenue sharing, varying by partner/content type.
- Samsung says it collects aggregated and anonymized viewing information, including total viewership, average watch time, device type, session duration and engagement trends.

This materially supports Samsung's role as the ad-control platform and confirms a partner revenue-share model. It still does not disclose India-specific monthly active users, addressable impressions, ad fill, the commercial seller account IDs, or the contractual share for individual channels.

Sources:
- [Samsung response in TRAI consultation, April 2026](https://www.trai.gov.in/sites/default/files/2026-04/CP_06042026.pdf#page=95)
- [TRAI recommendations, Samsung responses and FAST commercial model](https://trai.gov.in/sites/default/files/2026-10/Recommendations_26102026.pdf#page=178).

## 4. Samsung app-ads.txt

Samsung's official developer documentation says CTV app developers can provide a developer URL for app-ads.txt, and that Samsung uses the app's bundle ID and store URL as identifiers in ad tags or bid requests.

Samsung's public `https://www.samsung.com/app-ads.txt` endpoint is accessible as a text file. It includes:
- Owner domain declaration `OWNERDOMAIN=samsung.com`.
- A TV Plus apps-ads section marked version `250115`.
- Additional region-labelled sections, with seller declarations and partner-domain declarations.

Important limitation: the file is a multi-product, multi-region declaration. The presence of a seller in this global file does not, by itself, prove that seller is authorized for Samsung TV Plus India inventory. The relevant app-store/bundle metadata and region section must be mapped to India. Seller IDs should then be reconciled with sellers.json and sample bid requests.

Sources:
- [Samsung Developer - entering app information and app-ads.txt](https://developer.samsung.com/tv-seller-office/guides/applications/entering-application-information.html)
- [Samsung app-ads.txt](https://www.samsung.com/app-ads.txt).

## 5. Standard interpretation

Google explains that app-ads.txt is fetched from the developer website linked in the app-store listing. For CTV, some app stores/platforms do not support the workflow; non-participating inventory is not automatically proof of fraud, but requires a buyer-specific risk decision.

Sources:
- [Google Ad Manager - app-ads.txt and CTV limitations](https://support.google.com/admanager/answer/7544382)
- [Google Authorized Sellers guidance](https://support.google.com/displayvideo/answer/7509551)
- [Google AdMob app-ads.txt guidance](https://developers.google.com/admob/android/app-ads).

## Current conclusion

| Property | Identity evidence | Ad/supply evidence | Still missing |
|---|---|---|---|
| JioHotstar | Brand and app service confirmed | app-ads.txt endpoint observed, contents not parsed | Exact store IDs, seller lines, India-specific seller mapping, delivery |
| ZEE5 | Android package and developer entity confirmed | Store declares ads; no seller file validated | Exact developer URL, app-ads.txt, India audience and sellable delivery |
| Samsung TV Plus | First-party platform ownership/ad control confirmed | Official multi-region app-ads.txt and FAST revenue-share model | India-specific bundle/seller mapping, India reach, impressions, commercial terms |

None of these three records should yet be marked fully commercially validated. Preserve the original source CPM and audience values until exact like-for-like evidence is available.
