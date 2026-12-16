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
| Aaj Tak Live TV app | `in.AajTak.headlines` | TV Today Network Limited | [Google Play India](https://play.google.com/store/apps/details?id=in.AajTak.headlines&hl=en_IN) | Android app identity and developer. Listing declares ads and shows 100M+ downloads. Downloads are not MAU or sellable impressions. Do not confuse this with the separate Aaj Tak News app listing/package. |

## Samsung TV Plus CTV identity

Samsung's India support page describes TV Plus as an ad-supported service on Samsung TVs, projectors and Smart Monitors. A Samsung response published in TRAI's 2026 consultation material identifies Samsung India Electronics Pvt. Limited as the TV manufacturer, Samsung TV Plus as the OTT application, Tizen as the operating system, and says the service is pre-installed rather than downloaded from a conventional app store.

This establishes the TV platform context, but the reviewed public evidence does **not** supply a definitive India Tizen app bundle/package identifier suitable for app-ads.txt mapping. Do not substitute the Android package `com.samsung.android.tvplus`.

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

- JioHotstar OTT and ZEE5 OTT: Android package identity is now established; developer-domain/app-ads mapping and actual seller lines remain unverified.
- Aaj Tak Live TV app: Android package identity is established for the P2 app scope; it remains separate from the P1 Aaj Tak web property and does not validate the earlier audience comparator by itself.
- JioHotstar CTV, ZEE5 CTV and Samsung TV Plus CTV: exact TV-platform bundle identity remains an external dependency.
- No app-ads.txt seller path, transaction schain, India eligibility, delivery volume or commercial right is validated by this review.
