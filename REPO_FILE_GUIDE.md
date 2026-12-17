# Repository file guide

The repository grew as a research workspace before the actual planner app was created. Not every file is loaded by the Streamlit app. Files that are not runtime dependencies may still be evidence, a reproducible audit, a test or an intentionally blank intake template. They have not been deleted merely to make the tree look smaller.

## Assignment review notes

- `ASSIGNMENT_WALKTHROUGH.md`: concise explanation of source-row cleaning, merge decisions, field estimation, reach/filter logic, evaluation preset, top-five buyer ranking and review questions.

## Required to run the explorer

| Path | Purpose |
|---|---|
| streamlit_app.py | The planner interface: filters, result sorting, property detail, reach, shortlist and CSV export. |
| requirements.txt | Streamlit and pandas runtime packages. |
| run_windows.bat / run_unix.sh | Create a local virtual environment, install dependencies, build the dataset and launch the app in one step. |
| data/source_inventory.csv | Original 30-row assignment input. |
| data/normalized_inventory.csv | Normalized source-row ledger used by the explorer data builder. |
| data/phase2_inventory_review.csv | Property-level evidence notes used to label inventory and audience confidence. |
| data/phase3_audience_evidence_register.csv | Audience metric classification and permitted-use notes. |
| data/phase3_final_decision_register.csv | Priority, exclusions and commercial qualification guardrails. |
| scripts/build_explorer_data.py | Builds the 26-property canonical dataset from the above files. |
| data/explorer_inventory.csv | Generated runtime data. The app creates it on first launch if missing. |
| EXPLORER_METHODS.md | Required explanation of how estimated fields and reach are calculated. |

## Input, normalization and validation

- data/source_inventory.csv: preserve as the supplied input.
- scripts/audit_source_data.py: normalizes source names, CPM values and user counts; creates data/normalized_inventory.csv.
- scripts/validate_phase3.py: validates source-row joins and supporting Phase 3 registers.
- tests/test_source_normalization.py, tests/test_csv_structure_validation.py: regression tests for normalization and CSV/source-row integrity.
- tests/test_explorer_data.py: validates the canonical explorer dataset, percentage totals, floors, language coverage and source-row preservation.
- tests/test_explorer_ui_logic.py: validates floor-CPM filtering and exact reconciliation of gender, age and income user counts to filtered reach.

## Phase 2 / Phase 3 evidence (not directly loaded by the app)

- data/phase1_audit_summary.json and data/phase2_research.json: earlier audit/research outputs.
- data/phase2_inventory_review.csv: property-by-property identity, format, audience and CPM evidence.
- data/phase3_audience_evidence_register.csv: classifies the supplied monthly-user number and explains what it may and may not be used for.
- data/phase3_evidence_tracker.csv, data/phase3_commercial_qualification_matrix.csv and data/phase3_final_decision_register.csv: publisher, supply-chain, commercial and activation gates.
- research/: detailed evidence reviews, methodologies, publisher routes, rate interpretation, outreach drafts and final report.
- PHASE3_DUE_DILIGENCE.md and research/PHASE3_FINAL_REPORT.md: consolidated due-diligence narrative.

## Supply-chain audit (supporting evidence; manual, not app runtime)

- scripts/audit_ads_txt.py, scripts/audit_app_ads.py: fetch and parse publisher ads.txt/app-ads.txt declarations and reconcile seller records.
- scripts/audit_schain.py, scripts/report_schain_audit.py: inspect actual OpenRTB SupplyChain samples supplied for audit.
- data/supply_chain_audit/: endpoint results, seller declarations, summaries and sample-intake template. Large CSV files are retained because they are audit evidence, not application dependencies.
- research/phase3_schain_validation_protocol.md and research/phase3_app_ads_audit_procedure.md: explain safe scope and limitations.
- tests/test_ads_txt_audit.py, tests/test_app_ads_audit.py, tests/test_schain_audit.py, tests/test_schain_report.py: tests for these audit tools.

## Commercial analysis tools (supporting, not required by the planner UI)

- scripts/normalize_publisher_quotes.py, scripts/compare_publisher_quotes.py: normalize and compare actual publisher quotes. Templates are blank until real quotes arrive.
- scripts/evaluate_publisher_offers.py: assess real publisher offers against hard gates.
- scripts/calculate_inventory_valuation.py: estimate scenarios only when eligible impressions and net CPM are supplied.
- scripts/score_phase3_evidence.py, scripts/build_phase3_dashboard.py: summarize evidence completeness and buyer-side status.
- data/phase3_*_template.csv: controlled intake templates; blank rows are intentional and must not be filled with invented publisher responses.
- tests/test_phase3_calculators.py, tests/test_publisher_quote_comparison.py, tests/test_buyer_offer_evaluation.py, tests/test_phase3_evidence_scoring.py, tests/test_phase3_dashboard.py: tests for these supporting tools.

## Automation

- .github/workflows/explorer-validation.yml: builds the canonical dataset, runs all tests, checks Python syntax and smoke-tests Streamlit startup on relevant pull requests or manual dispatch.
- .github/workflows/phase3-validation.yml: Phase 3 validation on relevant pull requests or manual dispatch, including the shared Streamlit/pandas dependencies needed by the full test suite. It no longer runs on every push.
- .github/workflows/supply-chain-audit.yml: manual network audit only. It can produce errors when public endpoints rate-limit or block CI; those fetch outcomes are evidence, not necessarily code defects.

## Why there are many files

The repository contains three distinct layers: (1) the planner app and its runtime data, (2) reproducible analysis/audit tools and their tests, and (3) the evidence and documentation needed to explain why a property is or is not safe to plan or buy. Only layer 1 is needed to launch the app. Layers 2 and 3 are retained to make the work auditable and to avoid presenting unverified inventory as fact.
