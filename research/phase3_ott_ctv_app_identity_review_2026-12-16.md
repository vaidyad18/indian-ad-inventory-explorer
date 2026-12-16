# Phase 3 - OTT/CTV app identity and bundle mapping review

**Review date:** 16 December 2026  
**Scope:** Official Google Play listings and Samsung's own India support/consultation material.  
**Purpose:** Establish exact Android package identifiers where publicly verifiable, while keeping mobile app identifiers separate from CTV/TV app identifiers.

## Verified Android listing identifiers

| Property | Android package | Store-listed developer | Official listing | What this establishes |
|---|---|---|---|---|
| JioHotstar | `in.startv.hotstar` | JIOSTAR INDIA PRIVATE LIMITED | [Google Play India](https://play.google.com/store/apps/details?id=in.startv.hotstar&hl=en_IN) | Android app identity and developer. Listing declares ads. It does not identify the separate TV app bundle or prove India ad-addressable impressions. |
| ZEE5 | `com.graymatrix.did` | Z5X Global FZ-LLC | [Google Play India](https://play.google.com/store/apps/details?id=com.graymatrix.did&hl=en_IN) | Android app identity and developer. Listing declares ads. 100M+ downloads are cumulative installs, not MAU. It does not identify the separate CTV bundle. |
| Samsung TV Plus (Android app) | `com.samsung.android.tvplus` | Samsung Electronics Co., Ltd. | [Google Play India](https://play.google.com/store/apps/details?id=com.samsung.android.tvplus&hl=en_IN) | Android app identity only. This is not proof of the Samsung Smart TV Tizen app identifier or the regional CTV ad-supply mapping. |
| Aaj Tak News – AajTak Live TV | `com.aajtak.tv` | TV Today Network Limited | [Google Play India](https://play.google.com/store/apps/details?id=com.aajtak.tv&hl=en_IN) | Current reviewed listing identifies this Android app, declares ads and links the developer website `www.aajtak.in`. The listing describes Smart TV use, but does not by itself establish the CTV app/bundle ID used in bid requests. |

## Developer domains and public app-ads.txt endpoint observations

The Google Play listings expose the following developer websites:

- JioHotstar Android listing: `www.hotstar.com`.
- ZEE5 Android listing: `www.zee5.com`.
- Aaj Tak News – AajTak Live TV listing: `www.aajtak.in`.

The following conventional root endpoints were opened during this review:

| Domain | Endpoint | Observation | What remains unverified |
|---|---|---|---|
| `www.hotstar.com` | [hotstar.com/app-ads.txt](https://www.hotstar.com/app-ads.txt) | Endpoint returned as text/plain in web retrieval. The seller lines were not exposed in the retrieved content. | Fetch and parse current body; confirm this is the developer domain for the exact Android app and whether entries cover the India OTT/CTV deal route. |
| `www.aajtak.in` | [aajtak.in/app-ads.txt](https://www.aajtak.in/app-ads.txt) | Endpoint returned as text/plain in web retrieval. The seller lines were not exposed in the retrieved content. | Fetch and parse current body; confirm app/developer mapping and relevant app inventory. |
| `www.zee5.com` | [zee5.com/app-ads.txt](https://www.zee5.com/app-ads.txt) | No usable body was retrieved in this review. | Recheck endpoint directly and request the publisher's canonical app-ads URL if unavailable. |

A text/plain response or reachable URL is not proof that the file contains valid seller declarations. Google says app-ads.txt is located at the root domain of the developer website listed in the app store and that the listing's developer website is used to discover the file. [Google app-ads.txt guidance](https://developers.google.com/admob/android/app-ads).

## Samsung TV Plus CTV identity

Samsung's official TV Seller Office documentation says an ad-supported app developer enters its developer URL in the In-app AD section; Samsung validates the root `app-ads.txt` endpoint and automatically generates the bundle ID. It also says the bundle ID and app-store URL are displayed in the app metadata and should be used in ad tags or bid requests. This is a concrete verification route, but it means the India Tizen bundle ID cannot be safely inferred from the Android package `com.samsung.android.tvplus`. [Samsung TV Seller Office: application information](https://developer.samsung.com/tv-seller-office/guides/applications/entering-application-information.html).

Samsung's launch checklist separately distinguishes Seller Office App ID from Tizen package ID. The buyer should request the **bundle ID used in bid requests**, not assume those identifiers are interchangeable. [Samsung TV Seller Office: launch checklist](https://developer.samsung.com/tv-seller-office/checklists-for-distribution/launch-checklist.html).

Sources:
- [Samsung India: How to use TV Plus](https://www.samsung.com/in/support/tv-audio-video/how-to-use-tv-plus-on-your-smart-tv-projector-or-smart-monitor/)
- [TRAI consultation document, Samsung response](https://trai.gov.in/sites/default/files/2026-04/CP_06042026.pdf)

## Required follow-up before app-ads.txt checks

For each OTT/CTV buying scope, request the publisher/platform owner or DSP/SSP to confirm:

1. Exact app package/bundle identifier for the **specific device environment** (Android mobile, Android TV/Google TV, Samsung Tizen, etc.).
2. Canonical developer/publisher domain used for the app-ads.txt declaration.
3. Current app-ads.txt URL and the seller account IDs relevant to India inventory.
4. Whether the same app identifier and seller file apply to the exact India inventory and buying route being evaluated.

Do not infer a developer domain from a support email, store listing website field, brand name or app package. Do not use the Android package as a CTV identifier unless the platform owner confirms it.

## Decision impact

- JioHotstar OTT and ZEE5 OTT: Android package identity is established. Google Play lists `www.hotstar.com` and `www.zee5.com` as developer websites. The Hotstar app-ads endpoint was retrievable as text/plain but its seller lines were not exposed; the ZEE5 endpoint needs a direct recheck. No seller authorization is verified.
- Aaj Tak News – AajTak Live TV: the reviewed Google Play listing identifies package `com.aajtak.tv` and developer website `www.aajtak.in`. This supersedes the earlier unverified package reference `in.AajTak.headlines` in the previous review. Its app-ads endpoint was retrievable as text/plain, but seller lines were not exposed. The app remains separate from the P1 Aaj Tak web property and does not validate the earlier audience comparator by itself.
- JioHotstar CTV, ZEE5 CTV and Samsung TV Plus CTV: exact TV-platform bundle identity remains an external dependency.
- No app-ads.txt seller path, transaction schain, India eligibility, delivery volume or commercial right is validated by this review.


## Correction and evidence handling note

The earlier draft of this review named `in.AajTak.headlines` for Aaj Tak Live TV. The Google Play listing reviewed on 16 December 2026 for **Aaj Tak News – AajTak Live TV** identifies `com.aajtak.tv`; the prior identifier is not retained as a verified package. Aaj Tak also has multiple similarly named apps, so confirm the exact app listing/package against the actual inventory scope before using it in an allowlist or schain analysis.
