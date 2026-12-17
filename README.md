# Indian Ad Inventory Explorer

A buyer-side planning tool and due-diligence workspace for Indian OTT, connected TV (CTV), app and web advertising inventory. Built for the SpendOptix Product Owner take-home assignment.

## Start here

The primary deliverable is the interactive Streamlit explorer.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

python -m pip install -r requirements.txt
python scripts/build_explorer_data.py
streamlit run streamlit_app.py
```

The app runs locally at the URL printed by Streamlit (normally http://localhost:8501). It can also build `data/explorer_inventory.csv` automatically on first launch if that generated file is absent. For a one-command setup and launch, run `run_windows.bat` on Windows or `bash run_unix.sh` on macOS/Linux. See [DEPLOYMENT.md](DEPLOYMENT.md) for Streamlit Community Cloud setup and the final pre-share checklist.

## What the explorer does

- Starts from the supplied 30-row inventory and consolidates duplicate property/environment records into 26 canonical properties while retaining every original source-row ID.
- Covers OTT, CTV and web inventory, including platform, media type, environment, geography, content category, language and indicative source CPM and estimated floor CPM.
- Supports multi-select audience filters for affinity, gender, age band and household income, plus geography and a floor-CPM range filter.
- Uses OR within a selected filter dimension and AND across different dimensions.
- Keeps filter selections until the user applies or clears them.
- Shows true match count, average source CPM, average indicative floor CPM and combined modeled reach.
- Supports numeric sorting, property-level detail, demographic breakdowns, Top 8 metro estimates, methodology/confidence disclosures, CSV export and shortlisting.
- Includes a campaign budget-to-impressions calculator. It keeps impressions separate from monthly users and modeled reach.

Use **Load evaluation brief** to load the assignment's example targeting scenario. The **Include excluded / unresolved properties** control makes held or excluded rows inspectable without silently treating them as eligible inventory.

## Data integrity and interpretation

The original source values are retained separately from derived planning fields. Audience profiles, state/metro distributions, affinities and floor CPMs are estimates unless a property-specific source is explicitly documented. Each derived field carries a method and confidence label in the property detail view.

Important guardrails:

- Monthly users, monthly unique visitors, downloads, reach and ad impressions are different metrics.
- Do not derive impressions from MAU or modeled reach.
- Reach is a planning estimate, not deduplicated cross-device or cross-publisher reach.
- Combined reach is a simple sum and may contain overlap.
- A source CPM is not a publisher-confirmed net rate card. The floor CPM is an indicative planning floor, not a negotiated offer.
- No property is marked commercially qualified for activation unless the final decision register supports it. The current register does not approve any property for activation.
- ads.txt/app-ads.txt and sellers.json observations do not by themselves prove the live bid-request supply path. Actual OpenRTB SupplyChain samples and commercial evidence remain necessary.

See [Explorer methods and limitations](EXPLORER_METHODS.md) for formulas and field-level assumptions.

## Assignment acceptance audit

- [Phase 4 assignment requirement audit](PHASE4_ASSIGNMENT_REQUIREMENT_AUDIT.md)

## Research and due diligence

The repository also preserves the research needed to explain property identity, audience evidence, commercial qualification and programmatic supply-chain risks:

- [Phase 3 final report](research/PHASE3_FINAL_REPORT.md)
- [Final decision register](data/phase3_final_decision_register.csv)
- [Commercial qualification matrix](research/phase3_commercial_qualification_matrix.md)
- [P1 publisher outreach pack](research/phase3_p1_publisher_outreach_pack.md)
- [P1 response tracker](data/phase3_p1_publisher_response_tracker.csv)
- [OTT/CTV app identity review](research/phase3_ott_ctv_app_identity_review_2026-12-16.md)
- [OTT/CTV audience and rate benchmarks](research/phase3_ott_ctv_audience_and_rate_benchmarks_2026-12-17.md)
- [Public-only commercial and production schain evidence check](research/phase3_public_only_commercial_evidence_check_2026-12-17.md)
- [Supply-chain audit procedure](research/phase3_app_ads_audit_procedure.md)
- [Repository file guide](REPO_FILE_GUIDE.md)

Public-source research and buyer-side prioritization are complete; external commercial validation remains open. P1 is an outreach priority, not buying approval. No publisher outreach or response is represented as completed.

## Validation

Run the canonical data builder and complete unit test suite:

```bash
python scripts/build_explorer_data.py
python -m unittest discover -s tests -v
python -m py_compile streamlit_app.py scripts/build_explorer_data.py
```

GitHub Actions includes:
- **Explorer validation** for the app data builder, full unit suite and Python syntax.
- **Phase 3 validation** for source-row integrity, evidence scoring, buyer dashboard and commercial calculators.
- **Supply-chain audit** as a manual network audit. Public endpoints may rate-limit or block CI; fetch failures must be interpreted as endpoint observations, not automatically as code defects.

## Repository structure

- `streamlit_app.py`: interactive explorer.
- `scripts/build_explorer_data.py`: builds the canonical explorer dataset from source and evidence registers.
- `data/source_inventory.csv`: original 30-row assignment input.
- `data/normalized_inventory.csv`: normalized source-row ledger.
- `data/phase2_inventory_review.csv`, `data/phase3_audience_evidence_register.csv`, `data/phase3_final_decision_register.csv`: evidence and decision inputs.
- `data/explorer_inventory.csv`: generated app dataset; reproducible and not manually edited.
- `scripts/`, `tests/`: audit tools, commercial calculators and regression tests.
- `research/`: supporting evidence, methodology, outreach drafts and final report.

See [Assignment walkthrough](ASSIGNMENT_WALKTHROUGH.md) for the 30-to-26 data decisions, reach/filter explanation and top-five buyer ranking. See [Repository file guide](REPO_FILE_GUIDE.md) for a file-by-file explanation. Research records, audit outputs and blank intake templates are retained because they support traceability; they are not all runtime dependencies of the app.
