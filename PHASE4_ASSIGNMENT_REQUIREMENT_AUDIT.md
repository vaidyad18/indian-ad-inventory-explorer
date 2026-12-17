# Phase 4 - Assignment requirement audit

**Audit date:** 17 December 2026  
**Repository:** `vaidyad18/indian-ad-inventory-explorer`  
**Brief audited:** *Product Owner take-home assignment – SpendOptix inventory explorer*, dated 15 December 2026, six pages.

## Audit basis

This version is reconciled against the original six-page assignment PDF, not only the earlier project summary. The brief's primary instruction is to build a working explorer for Indian OTT, CTV, app and web inventory from 30 source records, deriving all other fields with consistent heuristics and documenting status, method and confidence. It explicitly prioritizes data accuracy over visual polish.

The assignment says the source monthly-user figures are intended as India MAU but may contain missing or incorrect values. The repository's evidence registers appropriately challenge those figures rather than treating every supplied number as verified MAU.

## Original scoring rubric and current assessment

| Scoring area | Weight | What the brief evaluates | Repository evidence | Assessment |
|---|---:|---|---|---|
| Data accuracy | 40% | Correct properties returned by filters; realistic categories, languages, platforms, audiences and reach | Property-specific profiles, source/evidence registers, multi-language coverage, explicit audience priors, geography and reach model | **PARTIAL / highest residual risk.** Many demographic, metro and state values are estimates, not measured publisher/panel data. Source user inputs are not uniformly validated as India MAU. The model is transparent, but its accuracy cannot be established from heuristics alone. |
| Data quality handling | 10% | Duplicates, variants, outliers and non-Indian properties identified and handled | 30 source rows retained and consolidated to 26 canonical properties; Aaj Tak and JioTV+ variants normalized; excluded/unresolved items explained; CPM statistical review flags retained | **PARTIAL.** Duplicate/identity handling is tested. CPM review flags are screening candidates, explicitly not confirmed market outliers; original CPMs are preserved rather than silently altered. Review flags should remain visible to planners. India availability is unproven for some excluded rows. |
| UI and usability | 30% | Filters work together; test brief is quick to answer | Streamlit filters, OR within dimensions, AND across dimensions, persistent values, Apply/Clear, true match count, sorting, empty state, detail view, evaluation preset | **PASS for implemented behavior; hosted browser smoke test pending.** |
| Product thinking visible in the build | 10% | Sensible planner-focused extras | Budget-to-impression estimate, shortlist, CSV exports, property detail, evidence notes and excluded-item inspection | **PASS.** |
| Clarity of labels and explanations | 10% | Estimated status, method and confidence are clear | Field-level `Known/Estimated`, `High/Medium/Low`, method table, methods guide, reach and commercial caveats | **PASS.** |

The brief states that a score of **70/100 or higher** advances to the walkthrough round. This audit does not assign a predicted score: the 40% data-accuracy category depends on how well estimated values match real inventory, which cannot be proven by code tests alone.

## Requirement-by-requirement result

| ID | Original requirement | Evidence in repository | Result / remaining action |
|---|---|---|---|
| R1 | Work from the supplied 30-property, four-column CSV | `data/source_inventory.csv` is retained; normalized ledger preserves source row IDs | PASS |
| R2 | Derive platform: Android, iOS, Web, CTV/Smart TV | Property profiles and field methods | Implemented; device-level monetized supply remains an estimate where publisher confirmation is absent |
| R3 | Derive media type: Display and Video | Property profiles, publisher format evidence and field methods | Implemented; inferred formats are labelled Estimated |
| R4 | Derive environment: App, OTT, CTV, Web/mWeb | Normalized source type and explicit Aaj Tak app mapping | PASS with Aaj Tak mapping documented as Estimated |
| R5 | Derive geography: National, Top 8 metros or named states | Language-led state weights and metro estimates | Implemented as low-confidence planning assumptions, not measured geo reports |
| R6 | Derive content categories and controlled Indian-language list | Property-specific category/language profiles; tests check controlled list and JioHotstar/ZEE5 Tamil/Telugu inclusion | PASS for required taxonomy and tested language coverage; broader factual accuracy remains part of data-accuracy risk |
| R7 | Derive floor CPM, never above source CPM | Environment-specific source/floor CPM; builder and tests enforce floor <= source CPM | PASS; floor is an estimated planning factor, not a quote |
| R8 | Gender split Male/Female/Unknown sums to 100, with user counts reconciling to reach | Builder percentage validation and reach reconciliation tests | PASS |
| R9 | Age bands and household-income bands sum to 100 | Explicit property profiles and data tests | PASS |
| R10 | Affinity segments | Property-specific editorial/device hypotheses | Implemented and labelled Estimated |
| R11 | Reach by metro and current filters, next to India reach; no zero reach for live inventory | Reach calculation, metro chart, positive input/top-8 checks for default planner properties | PASS for model invariants; figures remain estimated and not deduplicated |
| R12 | Inventory filters: Platform, Media type, Environment, Geography, Content category, Language, Floor CPM range | Streamlit filter form | PASS |
| R13 | Audience filters: Affinity, Gender, Age, Household income | Streamlit filter form | PASS |
| R14 | OR within a filter and AND across different filters | `property_matches` and UI logic tests | PASS |
| R15 | Filters persist; Apply and Clear all | Streamlit session state and form controls | PASS by implementation; browser interaction still to be smoke-tested |
| R16 | True match count and average CPM | True match count and average source CPM shown; estimated floor average also shown | PASS |
| R17 | Sort every numeric column: CPM, floor CPM, reach, audience shares | Numeric result columns are included in the sort selector | PASS by code inspection |
| R18 | Empty state tells planner which filter to loosen | Empty-state guidance names geography, language, audience and floor CPM | PASS |
| R19 | Detail view shows every derived field, method and confidence | Property detail and `field_methods` table; `EXPLORER_METHODS.md` | PASS |
| R20 | Consolidate duplicate/name variants, including Aaj Tak app and web | 30-to-26 mapping; Aaj Tak app/web environments remain separate under one property; tests assert mapping | PASS |
| R21 | Flag and handle CPM outliers | Type-level statistical screen marks Sun NXT, Plex and Samsung rows for review; note says this is not a confirmed market outlier | PARTIAL. Review is surfaced, but no source CPM is silently changed. Human/source validation is needed to decide whether any is genuinely anomalous. |
| R22 | Exclude or clearly flag properties not serving Indian audiences | Public evidence review and excluded-by-default records with reasons | PARTIAL. Some properties' India supply is unproven; they are excluded from default planning rather than asserted to be definitively non-Indian. |
| R23 | Keep live-property reach non-zero | Builder checks positive monthly-user inputs and Top-8 shares for included properties; reach uses positive rounding for positive eligible inputs | PASS for current live/default records |
| R24 | Evaluation brief: women 25–34, metros, Hindi and English, premium video, under ₹250 CPM | `Load evaluation brief` selects Female, 25-34, Top 8 metros, Hindi OR English, Video, premium-video candidates and floor CPM ceiling ₹250 | PASS. Caption corrected to say estimated floor CPM; source CPM remains separately visible. |
| R25 | Provide budget/reach estimate, shortlist or CSV extras | Budget ÷ CPM × 1,000, shortlist, results and shortlist CSV exports | PASS |
| R26 | Submit a live link or runnable build that opens without login, or a one-command repo | Runnable Streamlit project, launch scripts and deployment guide | **PARTIAL until final delivery check.** A hosted public URL and incognito smoke test have not been verified in this audit. |
| R27 | Explain AI usage in submission email | Assignment explicitly permits and encourages AI and asks for disclosure | Submission email must state where/how AI was used. No email has been sent by this audit. |

## Data-quality notes that must be explained in the walkthrough

- The 30 original rows are preserved and map to 26 canonical properties. Duplicate brand rows are consolidated for display while environment-specific inputs remain separate.
- JioHotstar OTT and CTV inputs are not added together. Aaj Tak App and Web/mWeb are one canonical brand with separate environments.
- JioTV+ is an aggregator and Jio Set-top Box is a distribution/device layer; neither is treated as incremental independent publisher supply.
- Sun NXT, Plex and Samsung have statistical CPM review flags. The audit explicitly describes these as review candidates, not confirmed market outliers. Source CPMs are preserved.
- The model uses differentiated, property-specific demographic priors, but these are not measured audience panels. State and metro weights are also estimated.
- The source monthly-user values are not uniformly verified India MAU. Downloads, portfolio reach, MAU, unique visitors and impressions are not interchangeable.
- Combined reach across properties is a simple sum, not deduplicated. Filtered reach is a modeled monthly-user estimate, not ad impressions or guaranteed delivery.
- Commercial qualification remains separate from profile completeness; no property is approved for activation based on the current evidence register.

## Submission instructions from the original brief

- Deliver one thing: a live link or runnable build of the explorer.
- If hosted, it must open without login. The brief names Vercel, Netlify, Streamlit Cloud, Replit or similar.
- If sharing a repository, it should run with one command.
- Send links/files to `srn@spendoptix.ai`.
- Email subject: `Product Owner assignment – [your name]`.
- Mention where and how AI tools were used.
- The brief says three days from receiving it and estimates 8–10 hours of work. It does not print a fixed calendar deadline; do not infer one without confirming the actual receipt time/instructions.

## Validation already completed

Phase 4 PR #6 and PR #7 were merged into `main`. PR #7 adds regression coverage for the exact evaluation brief and the distinction between source CPM and estimated floor CPM. Both required GitHub Actions workflows passed on PR #7 head commit `b3da45c6be0c299246a63f219a39b0193c033f5f`:
- **Explorer validation**: canonical explorer data build, complete unit-test suite, Python syntax check and Streamlit startup smoke test;
- **Phase 3 validation**: source-row integrity, evidence scoring, buyer dashboard and commercial calculator regression checks.

The evaluation-brief regression asserts that JioHotstar and ZEE5 match the configured filters and that their estimated floor CPM is below ₹250. It also asserts that JioHotstar's source CPM and estimated floor CPM remain distinct and ordered correctly. Samsung TV Plus is excluded by the current estimated floor-CPM threshold. These are tests of the implemented model, not proof that the modeled audiences or prices are factually accurate.

This verifies the app build and automated checks. It does not prove public hosting, real-world audience accuracy or publisher inventory availability.

## Remaining Phase 4 exit criteria

1. Run a browser smoke test against the hosted app in a private/incognito window, if a public deployment exists. Test the evaluation preset, a selected property detail, method/confidence table, numeric sorting, and both CSV downloads.
2. If there is no hosted URL, retain the one-command runnable repository as the deliverable and do not claim a live deployment.
3. Keep the 40% data-accuracy risk explicit in the walkthrough. Do not present estimated demographic/geography profiles or source MAU inputs as verified facts.
4. Prepare the submission email with the required AI-use disclosure, but do not send it without the user's explicit instruction.

## Current decision

The core explorer requirements are implemented and the Phase 4 code/doc change is merged with passing Explorer CI. The remaining material acceptance item is public deployment/browser verification. The largest scoring risk is data accuracy because several audience and geography fields are estimates by design. This audit does not certify publisher supply, negotiated pricing or commercial activation.
