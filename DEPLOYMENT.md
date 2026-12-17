# Deployment guide

The app is a standard Streamlit project and can be deployed from this public GitHub repository without adding credentials or secrets.

## Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) using the GitHub account that can access this repository.
2. Choose **Create app** and select repository `vaidyad18/indian-ad-inventory-explorer`.
3. Select branch `main`.
4. Set the main file path to `streamlit_app.py`.
5. Deploy. Streamlit installs the packages from the root `requirements.txt`.
6. Wait for the first build. The app creates `data/explorer_inventory.csv` from the committed source and evidence registers if the generated file is absent.

No API keys, database credentials or Streamlit secrets are required by the current app.

## Local run

From the repository root, after Python and dependencies are installed:

```bash
streamlit run streamlit_app.py
```

The terminal prints the local URL, normally `http://localhost:8501`.

## Before sharing the live URL

- Open the app in a private/incognito browser window to confirm it does not require your GitHub login.
- Click **Load evaluation brief** and confirm the results render.
- Open at least one result and inspect the method/confidence table and demographic user counts.
- Test CSV export and shortlist export.
- Do not describe modeled reach, estimated floor CPM or premium-video candidate status as publisher-verified facts.
- Keep the current commercial status visible: no property is commercially qualified for activation until publisher audience, inventory, written terms, seller path and delivery evidence are verified.

If Streamlit Community Cloud reports a build error, inspect its app logs before changing dependencies or source files. Do not add secrets unless a future feature actually requires them.
