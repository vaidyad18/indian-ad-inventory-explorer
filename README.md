# Indian Ad Inventory Explorer

A Streamlit app for exploring Indian OTT, connected TV (CTV), app and web advertising inventory. Built for the SpendOptix Product Owner take-home assignment.

**Live app:** https://indian-ad-inventory-explorer.streamlit.app/

## Run locally

Requirements: Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS/Linux
# source .venv/bin/activate

python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app builds its derived dataset from the committed source files on first launch. No API keys or secrets are required.

## What it does

- Explores canonical inventory properties across OTT, CTV and web.
- Combines multi-select values with OR within a filter and AND across filter dimensions.
- Supports audience, language, geography, platform, format and CPM filtering.
- Shows match count, average CPM and modeled reach.
- Provides numeric sorting, property-level detail, audience breakdowns, CSV export and shortlisting.
- Includes a campaign budget-to-impressions calculator and an evaluation-brief preset.
- Labels estimated fields with their estimation method and confidence.

## Data and interpretation

The supplied source inventory is deliberately imperfect. The app normalizes variants and separates distinct environments where appropriate. The original source rows and supporting evidence are retained in `data/`; the data-building logic is in `scripts/build_explorer_data.py`.

Audience profiles, geography, affinities, reach and floor CPMs may be modeled estimates. They are not publisher guarantees or user-level measurement. Monthly users, unique visitors, downloads, modeled reach and ad impressions are different metrics. Combined reach is not deduplicated across properties.

Source CPMs are indicative inputs, not negotiated publisher quotes. An estimated floor CPM is a planning reference, not an approved deal price. Supply-chain declarations alone do not prove a live bid-request path. Treat the explorer as a planning and due-diligence aid, not an activation approval system.

## Project structure

- `streamlit_app.py`: Streamlit application.
- `data/`: original source inventory, normalized inputs, evidence registers and dated supply-chain audit outputs.
- `scripts/build_explorer_data.py`: generates the canonical explorer dataset.
- `scripts/audit_ads_txt.py`, `scripts/audit_app_ads.py` and `scripts/audit_schain.py`: reproducible public-file and buyer-supplied bidstream audit utilities.
- `research/`: dated research notes, methodology and limitations.
- `evidence/`: guide to the supporting supply-chain evidence archive.
- `requirements.txt`: runtime dependencies.
- `.streamlit/config.toml`: Streamlit configuration.
- `.github/workflows/`: automated validation workflows.
- `tests/`: regression and data-validation tests.

## Validation

Install dependencies, then run:

```bash
python -m unittest discover -s tests -v
```

For submission context, scope, AI-use disclosure and known limitations, see [SUBMISSION.md](SUBMISSION.md). Windows users can also start the app with `run_windows.bat`; macOS/Linux users can use `./run_unix.sh`.
