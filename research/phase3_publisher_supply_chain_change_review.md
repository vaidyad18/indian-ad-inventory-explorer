# Phase 3 - Publisher supply-chain change monitoring and validation

**Review date:** 2026-12-16  
**Scope:** Cricbuzz and Navbharat Times (NBT), plus the validation standard applied to public seller declarations.

## 1. Navbharat Times: recent seller-declaration changes

A third-party daily-monitoring result for the exact host `navbharattimes.indiatimes.com` reports ads.txt changes dated 5-13 December 2026. The same seller ID, `d0019ba2-8401-5a74-8f6b-f7cc8615d65d`, repeatedly changed between:

- `flash.id` with relationship `DIRECT`
- `flashb.id` with relationship `RESELLER`

The monitoring result also lists a number of DIRECT seller IDs as "not listed" in the corresponding sellers.json, and some as "no file". This is a lead for reconciliation, not a conclusion that the inventory is unauthorized or fraudulent. Seller files can be stale, unavailable or differently scoped, and the monitoring result is not a publisher-confirmed account record.

Evidence: [PubDelta exact-host change history](https://pubdelta.com/site/navbharattimes.indiatimes.com).

A separate result for `navbharattimes.com` reports Prebid and additional December changes. This is a different host and must not be silently merged with `navbharattimes.indiatimes.com`; first establish whether the publisher treats them as one property, redirect, or separately monetized domain.

Evidence: [PubDelta navbharattimes.com ad-stack page](https://pubdelta.com/site/navbharattimes.com).

## 2. Cricbuzz: live validation remains open

The prior indexed `https://www.cricbuzz.com/ads.txt` snapshot exposed 1,020 lines, but its crawl was around four months old. This pass did not obtain a current Cricbuzz-specific daily-monitoring record or a first-party live response. Therefore the old snapshot remains discovery evidence only. Do not infer current seller relationships from it.

## 3. How seller declarations should be validated

The IAB Tech Lab standards describe three complementary evidence layers:

1. **Publisher ads.txt/app-ads.txt:** declares advertising systems and seller account IDs authorized to sell the publisher/app inventory.
2. **Exchange sellers.json:** identifies the legal entity associated with a seller account ID and its seller type.
3. **OpenRTB SupplyChain object (schain):** identifies the entities participating in the payment path for an individual bid request.

IAB's guidance describes checking seller IDs against sellers.json, matching owner/manager domains and checking that the chain terminates at the inventory owner. Google's documentation explains that schain exposes the parties selling or reselling an individual impression. The MRC January 2026 auction transparency standards call for validating ads.txt seller IDs against sellers.json, ensuring the chain ends at the inventory owner, and reporting chain hops and undeclared supply paths.

Sources:
- [IAB Tech Lab ads.txt/app-ads.txt](https://iabtechlab.com/ads-txt/)
- [IAB sellers.json specification overview](https://www.iab.com/guidelines/sellers-json/)
- [IAB supply-chain implementation guidance](https://github.com/InteractiveAdvertisingBureau/Supply-Chain-Validation/blob/main/Implementation%20Guidance.md)
- [Google Ad Manager SupplyChain object](https://support.google.com/admanager/answer/10368261)
- [MRC Digital Advertising Auction Transparency Standards, January 2026](https://www.mediaratingcouncil.org/sites/default/files/Standards/MRC_Digital_Advertising_Auction_Transparency_Standards_FINAL_0.pdf)

## 4. Practical buyer-side acceptance test

For each exact web domain or app bundle:

- Fetch the publisher file directly over HTTPS, record timestamp, status, final URL, content type and hash.
- Parse valid seller tuples and retain the raw file.
- For each seller tuple, fetch the relevant exchange's sellers.json and match the exact seller ID.
- Check that DIRECT declarations resolve to an appropriate PUBLISHER/BOTH seller identity and that the legal entity/domain matches the publisher's OWNERDOMAIN or MANAGERDOMAIN declarations where applicable.
- Check RESELLER declarations against the named reseller/intermediary and the documented commercial relationship.
- Obtain representative OpenRTB bid requests and validate every schain node, seller ID and completeness flag against the publisher file and sellers.json.
- Ask the publisher or SSP to explain missing seller IDs, DIRECT/RESELLER flips, confidential accounts, or unavailable seller files before rejecting or approving the path.
- Measure actual bid volume, win rate, spend and impressions by seller path. Public files alone do not reveal traffic volume or the path actually used for an impression.

## 5. Current conclusion

| Property | New signal | What can be concluded |
|---|---|---|
| Navbharat Times (`navbharattimes.indiatimes.com`) | Recent third-party daily change history; seller relationship flips and seller-file match warnings | Prioritize live fetch and seller reconciliation; no fraud conclusion |
| Navbharat Times (`navbharattimes.com`) | Separate domain result reports Prebid and December changes | Resolve domain/property relationship before merging evidence |
| Cricbuzz | Prior stale indexed ads.txt only; no fresh record obtained in this pass | Live seller authorization remains unverified |

**No CPM, audience or inventory estimate was changed.** The tracker records these as supply-chain leads, not completed authorization audits.
