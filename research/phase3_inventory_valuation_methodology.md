# Phase 3 - Publisher inventory valuation model

## Purpose

Estimate monthly gross inventory revenue potential from publisher-supplied or otherwise evidenced inventory inputs. The model is a scenario calculator, not a forecast or a claim about current publisher revenue.

## Inputs

The CSV contains Low, Base and High rows for each of the ten P1 property/inventory scopes. Populate each scenario independently and cite the evidence in the row.

- `audience_metric_value/unit/source/period/scope`: contextual audience evidence only. Keep MAU, monthly unique visitors, reach and downloads distinct. Audience values are not converted into impressions.
- `monthly_eligible_ad_impressions`: monthly impressions actually eligible for sale for the specific property, geography, device and format. Prefer publisher delivery or inventory reports.
- `fill_rate_percent`: the share of eligible impressions expected to be filled. Record the source and assumptions.
- `net_cpm`: net publisher revenue per thousand filled impressions, after agreed discounts/fees as defined in the quote. Do not enter a gross media rate as net CPM.
- `currency`: preserve the quote currency. Do not combine currencies in a ranking without an explicit FX source and date.

## Formula

`Monthly revenue = eligible monthly impressions × fill rate × net CPM ÷ 1,000`

`Annualized run-rate = monthly revenue × 12`

Annualized run-rate is a straight-line arithmetic equivalent, not a seasonal or guaranteed annual forecast. It excludes unentered costs, taxes, agency/platform fees and revenue shares.

## Run

```bash
python scripts/calculate_inventory_valuation.py
```

The script writes `data/phase3_inventory_valuation_results.csv`. Blank or incomplete scenarios remain marked `insufficient_data`. It rejects negative impressions/CPM and fill rates outside 0-100%.

## Decision safeguards

1. Never infer ad impressions from MAU, downloads, reach, watch time or co-viewing.
2. Match property, India geography, device, format, period and ad placement before comparing rows.
3. Use the publisher's actual net CPM definition. If only gross CPM is available, keep it in the rate-card comparison and do not label it net.
4. Do not add CTV co-viewing as extra unique viewers or multiply audience by ad load without publisher evidence.
5. Keep programmatic and direct-sold inventory separate when their economics or authorization differ.
6. Treat low/base/high as explicit assumptions, not statistical confidence intervals.
7. A scenario with no eligible impression evidence is not calculable, even if audience size is known.
