# Assignment walkthrough

This note is a concise explanation of the explorer's data decisions and how to defend the planning model in a review. It supplements the working app; it does not replace the source registers or the detailed [Explorer methods](EXPLORER_METHODS.md).

## 1. How the 30 supplied records were cleaned

The original `data/source_inventory.csv` is preserved. The normalization step standardizes names, inventory types, CPM and monthly-user values, while retaining a stable source-row ID for every supplied record. The explorer then groups records into 26 canonical properties. The original 30 rows remain traceable through `source_row_ids` and the per-environment CPM/user dictionaries.

The builder fails rather than silently dropping a source row, using an unknown property profile, or accepting incomplete demographic distributions.

## 2. What was merged and what was kept separate

- Duplicate brand records are combined into one property detail when they represent the same publisher/product, but the environment-specific source values remain separate.
- JioHotstar OTT and CTV are shown under one brand but their user inputs are not added together.
- Aaj Tak app and web records remain separately visible as App and Web/mWeb environments.
- ZEE5 and JioTV+ naming variants are normalized to their canonical products.
- Jio set-top box remains separate from JioHotstar because a device/distribution layer is not the same thing as a publisher property.
- Aggregators, utilities, unresolved app identities and unproven India supply remain visible but are excluded from the default planner set.

## 3. How derived fields were researched and labelled

Publisher product pages, ad-manager documentation, media kits, public audience disclosures and the repository's Phase 2/3 evidence registers are used where available. Where public evidence does not support a property-specific value, the app uses an explicit planning heuristic and labels it **Estimated**, with a method and confidence level.

A high confidence label is not a guarantee of campaign performance. Demographic priors, language-led geography, metro distribution, affinities and floor CPM are planning assumptions until replaced with publisher or panel evidence. See the field-by-field table in [EXPLORER_METHODS.md](EXPLORER_METHODS.md).

## 4. How the audience, metro and filtered-reach estimates work

For a property, the planning calculation is:

`Filtered reach = source monthly-user input × selected gender share × selected age share × selected household-income share × selected geography share`

The demographic selections are multiplied because joint cross-tabs were not supplied. This is an independence approximation, not a measured joint audience. State and metro weights are estimated, and named states may overlap with Top 8 metros. The model avoids adding overlapping geography estimates. Cross-environment user counts are not summed; the largest relevant environment input is used where more than one environment is selected.

Within one filter dimension, selected values use OR (for example Hindi OR English). Across dimensions, filters use AND (for example Female AND age 25–34 AND Top 8 metros AND Video). Combined reach across different properties is a simple sum and is not deduplicated.

## 5. How the evaluation scenario is represented

The **Load evaluation brief** preset selects:
- Female audience
- Age 25–34
- Top 8 metros
- Hindi OR English
- Video media
- Premium-video candidate properties
- Estimated floor CPM below ₹250

The app displays both the source CPM and the estimated floor CPM. The scenario's ₹250 ceiling is applied to the estimated floor CPM. Original source CPM remains visible for comparison.

The results include the actual match count, average source CPM, average estimated floor CPM, modeled filtered reach, numeric sorting, property detail, metro estimates, CSV export and shortlist controls.

## Top-five buyer-priority ranking

The Phase 3 buyer shortlist ranks the following first five based on public identity, ad-format and buying-route evidence. This is an outreach/evaluation order only; none is approved for activation.

| Rank | Property / environment | Why it is in the first five | Critical evidence still required |
|---:|---|---|---|
| 1 | JioHotstar OTT | Official ad formats and Ads Manager buying route | India OTT addressable impressions, current quote, app-specific seller path, schain and delivery report |
| 2 | ZEE5 OTT | Official Ads Manager documents CPM/CPC/CPCV models and ad formats | India OTT audience/impressions, current quote, app-specific seller path, schain and delivery report |
| 3 | JioHotstar CTV | Publisher CTV formats and historical audience claim | Current India CTV impressions, exact bundle IDs, CTV seller mapping, schain and delivery evidence |
| 4 | Samsung TV Plus CTV | Samsung controls TV Plus ad sales; public app-ads evidence exists | India-specific bundle/seller mapping, addressable impressions, rate card and delivery report |
| 5 | ZEE5 CTV | CTV property and ad formats have public evidence | Exact CTV bundle, India device reach/impressions, CTV-specific quote, seller authorization and schain |

The full 11-row priority list, evidence basis and gates are in [data/phase3_buyer_priority_shortlist.csv](data/phase3_buyer_priority_shortlist.csv).

## Five review questions to be ready for

1. **How did you clean the 30 records?** Explain source preservation, stable row IDs, normalization and 30-to-26 canonical grouping.
2. **Why did you merge some rows but not others?** Explain brand/environment deduplication, non-additive user counts and why device/aggregator layers stay separate.
3. **How did you research and estimate missing fields?** Separate publisher-supported facts from heuristics; show status, method and confidence in the property detail.
4. **How is filtered reach calculated?** Walk through demographic shares, geography, metro estimates, overlap assumptions and why reach is not impressions.
5. **How does the tool apply filters and support a real buyer decision?** Demonstrate OR within a dimension, AND across dimensions, the evaluation preset, CPM comparison, true result count, detail view, shortlist and export. State the limitations before claiming inventory is buyable.

## Non-negotiable limitations

- The supplied monthly-user numbers are not uniformly verified India MAU.
- Downloads, portfolio reach, MAU, unique visitors, modeled reach and ad impressions are not interchangeable.
- Demographic and geography profiles are estimates, not observed user-level data.
- A source CPM is not a confirmed rate card; an estimated floor is not a negotiated quote.
- ads.txt/app-ads.txt and sellers.json checks do not prove the live bid-request path. Actual OpenRTB SupplyChain samples, commercial terms and delivery reports are still required.
- No publisher outreach is represented as completed, and no property is commercially qualified for activation in the current decision register.
