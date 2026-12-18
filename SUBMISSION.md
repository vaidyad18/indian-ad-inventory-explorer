# SpendOptix Assignment Submission

## Deliverable

**Live inventory explorer:** https://indian-ad-inventory-explorer.streamlit.app/

**Source code:** https://github.com/vaidyad18/indian-ad-inventory-explorer

The app is built with Streamlit and can also be run locally using the instructions in [README.md](README.md).

## Assignment coverage

The explorer is designed around the supplied inventory brief and its evaluation scenario:

> Reach women 25–34 in metros, Hindi and English, on premium video, under ₹250 CPM.

It provides combined filters, match counts, average CPM, numeric sorting, property details, estimated-field methodology and confidence, CSV export, shortlisting, and a budget-to-impressions calculator.

## Data handling

- Normalizes duplicate names and variants into canonical properties while preserving source-row traceability.
- Keeps OTT, CTV, app and web environments distinct where they represent different inventory contexts.
- Flags or excludes unresolved and unsuitable records rather than silently treating them as eligible.
- Distinguishes source inputs from modeled audience, geography, reach and floor-CPM estimates.
- Keeps monthly users, unique visitors, reach and impressions conceptually separate.

## Important limitations

This is a research-backed planning prototype, not a verified publisher rate card or activation platform. Several audience and reach fields are estimates. Cross-property reach is not deduplicated. Source CPMs are indicative, and floor CPMs are modeled planning references. Publisher confirmation, negotiated quotes, guaranteed delivery and live OpenRTB supply-path evidence remain outside the verified scope. No property should be interpreted as commercially approved solely because it appears in a filtered result.

## Supporting repository contents

The repository retains the original 30-row source file, normalized inputs, evidence registers, dated supply-chain audit outputs, research notes, reproducible audit scripts and regression tests. These materials are included to make the assumptions and evidence trail reviewable, not to imply that every property has passed commercial or bidstream validation. See [evidence/README.md](evidence/README.md) for the evidence archive guide.

## AI-use disclosure

AI tools were used to assist with coding, debugging, structuring research, reviewing data-quality issues, drafting documentation and refining the interface. The implementation, source distinctions, assumptions and limitations were reviewed during development. Estimated values are identified as estimates rather than represented as verified publisher facts.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

See [README.md](README.md) for the full setup and project structure.
