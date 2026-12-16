# Phase 3 - Rate-card normalization

Use this template when publisher quotes arrive. It prevents headline CPMs, fixed-day sponsorships, CPC and completed-view pricing from being compared as if they were the same product.

## Files

- `data/phase3_rate_card_comparison_template.csv`: one row per P1 property; enter only values stated in the publisher quote.
- `scripts/normalize_publisher_quotes.py`: calculates a limited comparable metric where the required inputs exist.
- Output: `data/phase3_rate_card_comparison_results.csv`.

## Required handling

- Keep each quote in its original currency. The script does not convert currencies.
- Preserve whether the quote is gross or net. A tax-inclusive cost is calculated only when a tax percentage is entered; it does not rewrite the quoted rate.
- For CPD, enter the guaranteed impression count. The script calculates price / guaranteed impressions × 1,000. Do not use forecast impressions as guaranteed delivery.
- For CPC, enter CTR as a percentage (for example, 0.5 for 0.5%). The implied CPM is only a modelled equivalent and depends on the CTR definition and measurement.
- For CPCV, enter completed video views. The script calculates cost per 1,000 completed views, not impression CPM.
- For CPM, the quoted CPM is retained. Check whether the quote includes targeting, taxes, platform fees and make-goods.
- The targeting surcharge column records the publisher's quoted surcharge and is not folded into the normalized metric because its basis may be per impression, per CPM, per package or percentage. Confirm its unit and incorporate it only after the publisher defines the basis.
- Never compare rows across currencies, inventory scopes, devices, video durations, audience definitions or gross/net bases without normalization and explicit caveats.

## Run

From the repository root:

```bash
python scripts/normalize_publisher_quotes.py
```

The script writes only rows with a quote or a validation note. With the current blank template, it will report zero quote results. No sample rates or audience values are fabricated.

## Commercial review checklist

Before using a normalized figure:
1. Confirm quote validity date, inventory scope, geography, device and format.
2. Confirm guaranteed versus forecast impressions.
3. Confirm gross/net, taxes, platform fee, agency fee and targeting surcharge.
4. Confirm whether make-goods are included in guaranteed delivery.
5. Keep CPC-derived and CPCV-derived metrics distinct from quoted impression CPM.
6. Validate measurement definitions and delivery reports before recommending a buy.
