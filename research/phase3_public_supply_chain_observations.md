# Phase 3 - Initial public supply-chain observations

**Checked:** 2026-12-16  
**Scope:** Initial web-index observations only. These are not a live crawl or a full seller authorization audit.

## Cricbuzz

- Candidate endpoint: https://www.cricbuzz.com/ads.txt
- The web index exposed a plain-text file with 1,020 lines; its crawl age was shown as four months.
- The indexed content includes both DIRECT and RESELLER declarations across multiple exchanges/SSPs. Examples include Index Exchange, PubMatic, Magnite/Rubicon, OpenX, Smaato and Media.net.
- This establishes that a public ads.txt document was discoverable in the indexed snapshot. It does **not** establish that every listed account is current, belongs to Cricbuzz, or is authorized for the specific inventory being evaluated.
- Evidence: [indexed file](https://www.cricbuzz.com/ads.txt), [DIRECT/RESELLER examples](https://www.cricbuzz.com/ads.txt).

## Navbharat Times

- Candidate endpoint: https://navbharattimes.indiatimes.com/ads.txt
- The web index exposed a plain-text file with 729 lines; its crawl age was shown as four months.
- The indexed content includes DIRECT and RESELLER declarations, including records grouped under exchange/SSP and publisher-network labels.
- As with Cricbuzz, this is evidence of a discoverable declaration file, not final validation of current seller authorization or ownership of every seller account.
- Evidence: [indexed file](https://navbharattimes.indiatimes.com/ads.txt), [DIRECT/RESELLER examples](https://navbharattimes.indiatimes.com/ads.txt).

## Interpretation and next checks

IAB describes ads.txt as a publisher-controlled declaration of authorized sellers. app-ads.txt extends the mechanism to apps distributed through mobile and connected-TV app stores. Google notes that CTV app-ads.txt may also refer to an inventory-sharing partner through `inventorypartnerdomain`, which must be carried in bid requests where applicable.

Therefore, the next verification pass must:
1. Fetch the files directly with timestamps and HTTP response metadata.
2. Parse and deduplicate seller tuples: exchange domain, seller account ID, relationship and TAG ID.
3. Reconcile seller IDs with the exchange's sellers.json and any claimed publisher relationship.
4. Obtain sample bid-request/OpenRTB SupplyChain evidence for the exact property and inventory.
5. For apps/CTV, resolve the exact app listing and developer website before checking app-ads.txt.

A file containing many reseller lines is not automatically suspicious, and a DIRECT line is not by itself proof of actual direct monetization. Treat both as evidence requiring reconciliation.

## Standards references

- [IAB Tech Lab ads.txt/app-ads.txt](https://iabtechlab.com/ads-txt/)
- [Google app-ads.txt overview](https://support.google.com/admob/answer/9787936)
- [Google Authorized Sellers and CTV inventorypartnerdomain guidance](https://support.google.com/displayvideo/answer/7509551)
- [Microsoft Xandr seller FAQ](https://learn.microsoft.com/en-us/xandr/industry-reference/ads-txt---app-ads-txt-faq-for-sellers)
