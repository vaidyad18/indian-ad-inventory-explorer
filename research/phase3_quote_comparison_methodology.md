# Publisher quote intake and normalization

Use `data/phase3_quote_intake_template.csv` to record one quote per property, format, device and buying model. Do not overwrite the original source CPM column or substitute public marketplace benchmarks for a publisher quote.

## Fields to capture

- Quote identity: property, inventory type, format, device, quote type, quote date, source and notes.
- Commercial basis: quoted rate, currency, included days, guaranteed impressions and forecast clicks where applicable.
- Cost add-ons: platform, agency and targeting fee percentages; ad-serving fee per 1,000 impressions; tax percentage.
- Delivery context: viewability, VTR and invalid-traffic percentage. These are recorded for comparison but do not automatically change price.

Supported quote types are CPM, FIXED_PACKAGE, CPC and CPD. For CPM, the calculator uses guaranteed impressions if supplied, otherwise forecast impressions. Fixed packages and CPD require guaranteed impressions. CPC uses forecast clicks and a guaranteed or forecast impression basis.

## Run

```powershell
python scripts/compare_publisher_quotes.py
```

To use another input/output file:

```powershell
python scripts/compare_publisher_quotes.py --input data/my_quotes.csv --output data/my_quote_comparison.csv
```

The output includes media cost, fees before tax, tax, all-in cost and effective all-in CPM. Only INR rows are normalized. Non-INR rows are flagged for explicit dated FX conversion rather than silently converted.

## Formula and limitations

`media_cost` depends on the quote type. Percentage fees are applied additively to media cost; ad-serving fees are applied per 1,000 comparison impressions. Tax is applied to media cost plus those fees. Effective all-in CPM is:

`all_in_cost / comparison_impressions * 1000`

This is a transparent modelling convention, not a claim about each supplier's actual invoice or tax base. Confirm contractual fee bases, GST treatment, billing currency, minimum spends, make-goods, measurement and delivery definitions before comparing offers. A forecast impression denominator is not a guarantee. Viewability, VTR and IVT are shown as reported inputs only and are not independently verified.

A lower effective CPM does not establish better value. Compare audience scope, format, geography, reach/frequency, viewability, VTR, IVT, delivery guarantees and supply-chain authorization separately. The calculator never marks a property commercially qualified or approved for activation.
