# Inventory Explorer: data model and estimation notes

## Source-of-truth boundary

The supplied data/source_inventory.csv remains unchanged. Its 30 rows and four original fields (property name, type, indicative CPM and monthly users) are the source inputs. scripts/audit_source_data.py produces the normalized row-level source ledger. scripts/build_explorer_data.py creates data/explorer_inventory.csv, the deduplicated dataset used by the planner.

The 30 supplied rows map to 26 canonical property records. Brand variants and cross-environment rows are merged for display, but their source row IDs, CPMs and monthly-user inputs are retained by environment. JioHotstar OTT and CTV figures are not added together. Aaj Tak app and web rows are merged as one brand while preserving App and Web/mWeb environments. ZEE5 and JioTV+ variants are handled the same way. The Jio set-top-box device/distribution record is kept separate from JioHotstar and excluded as standalone publisher inventory.

## Field status, estimation and confidence

Every derived field carries a status (Known or Estimated), a method and a confidence label in field_methods. Known is used only where the source type or reviewed publisher documentation supports the field. Estimated values are planning hypotheses, not claimed panel measurements. Confidence describes the quality of the evidence and method, not certainty about an individual user.

| Field | Method |
|---|---|
| Platform | Map app, web and TV product surfaces to Android, iOS, Web and CTV/Smart TV. Exact device-level monetised supply still needs publisher confirmation. |
| Media type | Use official ad-format documentation where present. Otherwise infer a plausible format from the property/content surface and label it Estimated. A video stream is not proof of a sellable video ad format. |
| Environment | Normalize the supplied OTT, CTV and Web type. The Aaj Tak Live TV App source row is mapped to App based on its name, with Estimated status. |
| Geography | Retain India as the planning market. Top-8-metro and state weights are estimated from content/language orientation; they are not measured geo reports. |
| Content category | Map the publisher/app editorial or product proposition into the assignment's fixed taxonomy. |
| Languages | Estimate the supported content languages from the publisher proposition and regional focus. Multi-language profiles deliberately include the Indian-language variants where relevant. |
| Floor CPM | Apply a property-specific 60%-80% planning factor to the supplied indicative CPM. This is a negotiation scenario only, not a publisher quote or market-clearing floor. It never exceeds the corresponding source CPM. The explorer's required CPM range filter operates on this estimated floor; the original source CPM remains separately visible. |
| Gender | Property/category-specific planning prior. Male, Female and Unknown sum to 100%. Unknown means not classified in this model; it is not a third measured demographic estimate. |
| Age | Category/content-specific planning prior for 18-24, 25-34, 35-44, 45-54 and 55+. Shares sum to 100%. |
| Household income | Planning prior for the five monthly household income bands defined in the assignment. Shares sum to 100%. |
| Affinities | Hypotheses based on the content proposition (for example Cricket fans, Movie buffs, investors or young parents), not observed user-level interest segments. |
| Reach | Source monthly-user input × estimated geography share × selected gender share × selected age share × selected income share. Reach by metro further applies the property's Top-8-metro share and estimated metro mix. |

All demographic distributions are deliberately property-specific rather than copied as a single universal split. They remain Low confidence until publisher or panel evidence is supplied. The source monthly-user values are not universally validated as India MAU: the Phase 2 and Phase 3 evidence registers distinguish Comscore unique visitors, platform MAU, downloads, availability claims and unverified inputs. Downloads and group/portfolio figures are not silently substituted for property-level India MAU.

## Reach and overlap guardrails

- Each unique brand's monthly-user figures remain separate by environment.
- When multiple environments are selected, the explorer uses the largest matching environment input rather than summing users across OTT/CTV/app/web. This is conservative and avoids obvious cross-device double-counting; it is not a deduplication study.
- When only one environment is selected, its corresponding source-user and CPM inputs are used.
- Selected gender, age and income segments are combined multiplicatively. This independence assumption is a planning approximation because joint demographic cross-tabs were not supplied.
- Top-8 metros are represented by eight metro weights summing to 100% of the estimated Top-8 share. The Top-8 share is separately estimated as a percentage of the India input.
- State shares are language-led approximations and have Low confidence. If Top-8 metros and named states are selected together, the model uses the larger estimate rather than summing overlapping audiences.
- Combined reach across properties is a simple sum and may overlap. It is never described as deduplicated unique reach.
- Reach is not impressions, ad-addressable inventory or guaranteed delivery. The budget tool separately estimates impressions using budget ÷ CPM × 1,000.

## Inventory status and non-buyable rows

The explorer keeps identity or inventory-scope problems visible instead of pretending they are sellable publisher properties. JioTV+ is an aggregator with no established incremental standalone supply; Jio Set-top Box is a distribution layer; BrowseHere is a browser utility with ad-blocking functionality; Coolita's India supply is unproven; and Fun Drama's exact app identity is unresolved. These are excluded from the default planner result set but remain available through the Include excluded / unresolved properties control.

Other rows can appear as conditional candidates even where India MAU, inventory formats, publisher sales route or commercial terms remain unverified. commercially_qualified stays No because the Phase 3 decision register does not qualify any property for activation. P1 is outreach priority, not buying approval.

## Premium-video candidate flag

The optional Premium-video candidates filter is a cautious planning flag for JioHotstar, ZEE5 and Samsung TV Plus where public publisher/format evidence is stronger. It is not a viewability, brand-safety, audience-quality or deal guarantee. The assignment's test brief preset selects Video inventory and turns this optional flag on to operationalize the brief's 'premium video' requirement. The flag remains a planning classification, not an independent quality certification.

## Reproducibility

Run the following from the repository root:

    python scripts/audit_source_data.py
    python scripts/build_explorer_data.py
    python -m unittest discover -s tests -v
    streamlit run streamlit_app.py

Update the estimation rules in scripts/build_explorer_data.py and this document together when new publisher, panel, geo or commercial evidence replaces a heuristic.
