# Buyer-side publisher offer evaluation model

This is separate from the public-evidence completeness score. Use it only after an actual publisher/authorized seller offer and supporting evidence have been received. Do not fill scores from assumptions, public marketplace prices, downloads, platform-wide audience claims or the existing source CPM column.

## Weighted dimensions

| Dimension | Weight | What a reviewer should assess |
|---|---:|---|
| India audience | 25% | India-only unique reach/impressions, measurement source, recency, scope, deduplication and device split |
| Price | 20% | Effective all-in CPM or comparable unit cost after fees/taxes, against like-for-like format and guarantee |
| Delivery | 20% | Guaranteed impressions, pacing, make-goods, viewability/VTR, IVT, frequency and reporting |
| Supply chain | 20% | Exact property/app/bundle, authorized seller IDs, ads.txt/app-ads.txt, sellers.json and genuine schain |
| Commercial terms | 10% | Contracting entity, currency, validity, cancellation, payment, minimums, rights and liability |
| Format and targeting | 5% | Available formats, device/OS, geography, contextual/audience targeting and creative specifications |

Each dimension is rated 0-5 with evidence notes. Weighted points equal rating / 5 × dimension weight. The model does not auto-assign ratings.

## Hard qualification gates

All four gates must be marked `pass` before a row can become a buyer shortlist candidate:
1. India inventory rights and exact property scope.
2. Delivery reporting and measurable quality commitments.
3. Authorized supply-chain path for the proposed buying route.
4. Written commercial terms from the contracting entity.

A `fail` blocks the offer regardless of score. A `pending` gate keeps it in review. `not_applicable` is allowed only with a written explanation in reviewer notes and should be used sparingly; it does not substitute for a required gate.

## Status bands

- 80-100: buyer shortlist candidate, only when all hard gates pass.
- 65-79.99: conditional candidate, only when all hard gates pass.
- Below 65: do not prioritize.
- Any failed gate: blocked.
- Any pending gate: review required.
- Missing score evidence: insufficient scoring evidence.
- Invalid score or gate value: invalid input.

A candidate status is not an authorization to buy. Procurement/legal review, final insertion order, delivery monitoring and campaign measurement remain necessary.

## Run

```powershell
python scripts/evaluate_publisher_offers.py
```

Optional paths:

```powershell
python scripts/evaluate_publisher_offers.py --input data/my_evaluations.csv --output data/my_results.csv
```

The committed template contains the 11 existing P1 inventory scopes with blank dimension scores and pending hard gates. The generated result should therefore show review-required or insufficient-evidence statuses, not invented scores.
