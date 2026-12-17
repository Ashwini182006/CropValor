# CropValor

CropValor is a crop-residue utilization platform with a Streamlit interface and
a FastAPI backend. It combines farmer inputs, analysis results, recommendations,
impact estimates, history, and downloadable reports.

The UI brand palette uses forest green (`#14532D`), fresh green (`#22C55E`),
harvest gold (`#D4A72C`), and soft off-white (`#F8FAF7`). The scalable brand
assets live in `assets/`: `cropvalor_logo.svg` is the full lockup,
`cropvalor_icon.svg` is the compact/sidebar mark, and `cropvalor_favicon.svg`
is the browser icon. The original generated mark is retained as a legacy
reference and is no longer used by the UI.

## Run
From this folder, install dependencies and start the app:

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Project structure

- `streamlit_app.py` is the app entry point and runs `Home.py`.
- `pages/` keeps the nine existing Streamlit page paths.
- `components/` contains shared navigation, headings, metric cards, form inputs,
  chart/loading/error/empty states, result rendering, and confirmation controls.
- `services/` contains shared HTTP and domain API operations.
- `utils/` contains shared session, validation, formatting, and error helpers.
- `styles/` holds the existing CSS and shared theme colors.
- `tests/` contains focused unit tests for the shared API client, validators, and
  API error presentation.

The existing page-specific layouts and CSS remain in their page files. Shared
operations route through the corresponding modules while preserving page
paths, request endpoints, status handling, and application behavior.

## Backend

From the project root, start the API with:

```bash
python -m uvicorn backend.app:app --reload
```
