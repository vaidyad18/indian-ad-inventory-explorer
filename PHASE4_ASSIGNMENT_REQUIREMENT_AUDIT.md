# Phase 4 - Assignment requirement audit

**Audit date:** 17 December 2026  
**Repository baseline:** `main` after Phase 3 public-only research merge  
**Audit purpose:** Check the implemented explorer against the assignment requirements preserved in the project history and repository documentation. This phase is an acceptance audit, not another round of speculative research.

## Audit basis and limitation

The assignment brief shared in the project conversation described an Indian OTT/CTV/app/web inventory explorer, with a live link or runnable build, buyer-facing filters, derived inventory/audience fields, reach calculations, property detail with methodology/confidence, data-quality handling, and a specified evaluation/test scenario. The repository contains a walkthrough of the scenario and its implementation, but does not contain a verbatim copy of the complete original brief or its complete scoring rubric. Therefore, the functional requirements below can be audited against the recorded brief and implementation; exact rubric weights and any omitted wording remain **not independently auditable** until the original brief is available in the repository.

## Requirement-by-requirement result

| ID | Requirement | Evidence in repository | Result | Remaining action |
|---|---|---|---|---|
| R1 | Cover the supplied Indian OTT, CTV, app and web inventory | `data/source_inventory.csv`, normalization and builder; 30 source rows map to 26 canonical properties | PASS | Preserve source rows and mapping |
| R2 | Keep original source values traceable | Source CSV is retained; normalized ledger and property detail preserve source row IDs, names, CPM and users by environment | PASS | No change |
| R3 | Provide a runnable explorer | Streamlit app, pinned-compatible dependency ranges, Windows/Unix launch scripts and deployment guide | PASS (runnable) / PARTIAL (live URL) | Publish and smoke-test a public hosted URL before claiming live deployment |
| R4 | Filter by inventory/platform dimensions | Platform, media type, environment, geography, content category, language and floor CPM controls | PASS | No change |
| R5 | Filter by audience dimensions | Affinity, gender, age band and household-income controls | PASS | No change |
| R6 | Combine filters predictably | OR within selected values in one dimension and AND across dimensions; selections retained until Apply/Clear | PASS | No change |
| R7 | Show true match count and buyer-relevant summary metrics | True match count, average source CPM, average estimated floor CPM and combined modeled reach | PASS | Keep overlap disclaimer visible |
| R8 | Show derived audience and inventory fields | Canonical property detail includes platform, media, environment, geography, category, language, affinity, demographics and metro distribution | PASS | No change |
| R9 | Explain method and confidence for derived values | `field_methods` rendered in a field-level status/confidence/method table; `EXPLORER_METHODS.md` documents assumptions | PASS | Keep estimates visibly labelled |
| R10 | Calculate filtered reach | Source monthly-user input multiplied by selected demographic shares and geography share; environment values are not added | PASS with disclosed modeling limitations | Do not present as measured or deduplicated reach |
| R11 | Show metro estimates and demographic breakdowns | Top-8 metro chart and gender/age/income estimated-user tables | PASS | No change |
| R12 | Handle duplicate, excluded and unresolved inventory | 30-to-26 canonical mapping; non-sellable or unresolved records excluded by default but inspectable | PASS | Keep excluded rows accessible |
| R13 | Surface data-quality/evidence limitations | Per-property audience evidence, publisher evidence, data-quality flags, source links and inventory status | PASS | No change |
| R14 | Provide the evaluation/test brief preset | `Load evaluation brief` preselects Female, 25-34, Top 8 metros, Hindi OR English, Video, premium-video candidates and ₹250 CPM ceiling | PASS with wording fix | Ensure the caption identifies the ceiling as estimated floor CPM, matching the actual filter and walkthrough |
| R15 | Provide buyer planning actions | Budget-to-impression estimate, property shortlist, results CSV and shortlist CSV export | PASS | Continue to label impressions as estimates, not delivery guarantees |
| R16 | Provide a documented deployment route | `DEPLOYMENT.md` describes Streamlit Community Cloud setup and private-window smoke checks | PASS (instructions) / PARTIAL (live deployment) | A real public app URL still needs deployment verification |
| R17 | Meet the exact assignment scoring rubric | Complete verbatim scoring rubric is not stored in the repository | NOT VERIFIABLE | Reconcile against the original assignment brief; do not invent weights |
| R18 | Meet the assignment deadline/submission format | Deadline and final submission destination are not recorded in repository docs | NOT VERIFIABLE | Confirm against the original brief / hiring-team instructions |

## Issue found and corrected in this audit

The evaluation preset applies its ₹250 ceiling through `active_floor()`, so the filter is on **estimated floor CPM**. The app caption said **source CPM**, which contradicted the actual filter and the assignment walkthrough. The caption has been corrected to say **estimated floor CPM below ₹250**. The original source CPM remains visible in results and property detail.

## Acceptance checks

The repository has two relevant automated workflows:
- Explorer validation: canonical data build, unit tests, Python syntax and Streamlit startup checks.
- Phase 3 validation: source/evidence integrity, scoring/dashboard and commercial calculator tests.

The Phase 3 validation passed for the preceding public-only research PR. This Phase 4 change must receive fresh workflow results before being called CI-verified. A GitHub Actions pass does not replace a browser-based public deployment smoke test.

## Phase 4 exit criteria

Phase 4 can be closed when:
1. The wording correction is merged and both relevant validation workflows pass.
2. The original assignment brief's complete scoring rubric, deadline and submission instructions are reconciled. Until then, those items stay explicitly marked not verifiable.
3. The hosted app is opened in a private browser and the evaluation preset, property detail, method/confidence table, CSV export and shortlist export are smoke-tested. If no live app exists, the runnable build remains the deliverable and the live-link requirement is not claimed as complete.

## Current decision

The core functional requirements recorded in the project history are implemented. The audit found one user-facing wording inconsistency and two acceptance items that cannot be verified from the repository alone: the exact scoring rubric/deadline and a live hosted URL. The code correction is included in this Phase 4 branch; no external commercial evidence is fabricated or required to pass the software-feature audit.
