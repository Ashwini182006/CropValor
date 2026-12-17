
import os
import requests
import streamlit as st

from branding import PAGE_ICON
import pandas as pd
import plotly.express as px

from responsive_layout import apply_responsive_layout
from config import API_BASE_URL
from components.empty_state import render_empty_state
from components.header import render_page_header
from components.charts import render_chart
from services.dashboard_service import get_analyses, numeric_total
from components.metric_card import render_metric_card


# ============================================================
# API CONFIGURATION
# ============================================================

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Dashboard - CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_responsive_layout()


# Require authentication before rendering this protected page.
from auth_guard import require_login
require_login("pages/1_Dashboard.py")


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [data-testid="stSidebar"], .stApp {
    font-family: 'Inter', sans-serif !important;
}

[data-testid="stMainBlockContainer"],
.block-container {
    padding-top: 0rem !important;
    margin-top: 0rem !important;
}

[data-testid="stSidebar"] {
    background-color: #14532D !important;
    min-width: 260px !important;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}

.metric-box {
    background: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #E2E8F0;
    text-align: center;
    box-shadow: 0 4px 6px rgba(0,0,0,0.02);
}

.m-title {
    font-size: 12px;
    color: #718096;
    font-weight: 500;
}

.m-val {
    font-size: 22px;
    font-weight: 700;
    color: #1D2939;
}

.m-change {
    font-size: 11px;
    color: #10B981;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# AUTHENTICATION CHECK
# ============================================================

access_token = st.session_state.get("access_token")
current_user = st.session_state.get("user")

if not access_token or not isinstance(current_user, dict):
    st.warning("Please log in to access your dashboard.")

    if st.button("Go to Login"):
        st.switch_page("pages/8_Login.py")

    st.stop()

# ============================================================
# DASHBOARD TITLE
# ============================================================

render_page_header(
    "Residue Analytics Overview",
    "Your personal crop residue analysis summary and impact overview."
)


# ============================================================
# FETCH AUTHENTICATED USER'S ANALYSES
# ============================================================

headers = {
    "Authorization": f"Bearer {access_token}"
}

analyses = []

try:
    response = get_analyses(API_BASE_URL, headers)

    # Handle an expired or invalid token
    if response.status_code == 401:
        st.session_state.pop("access_token", None)
        st.session_state.pop("user", None)
        st.session_state.pop("logged_in", None)

        st.warning(
            "Your session has expired. Please log in again."
        )

        if st.button("Go to Login", key="expired_login"):
            st.switch_page("pages/8_Login.py")

        st.stop()

    response.raise_for_status()
    payload = response.json()

    # Support either a list response or {"data": [...]}
    if isinstance(payload, list):
        analyses = payload

    elif isinstance(payload, dict):
        analyses = payload.get("data", [])

    else:
        analyses = []

    if not isinstance(analyses, list):
        analyses = []

except requests.exceptions.ConnectionError:
    st.error(
        "Dashboard could not connect to the analysis backend. "
        "Please make sure FastAPI is running."
    )
    st.stop()

except requests.exceptions.Timeout:
    st.error(
        "The backend took too long to respond. Please try again."
    )
    st.stop()

except requests.exceptions.HTTPError as exc:
    st.error("Unable to load your analysis history.")
    st.caption(str(exc))
    st.stop()

except (requests.exceptions.RequestException, ValueError) as exc:
    st.error("An error occurred while loading your dashboard.")
    st.caption(str(exc))
    st.stop()


# ============================================================
# CALCULATE USER-SPECIFIC METRICS
# ============================================================

total_analyses = len(analyses)

total_quantity = numeric_total(analyses, "quantity_kg")

avg_confidence = (
    numeric_total(analyses, "confidence") / total_analyses
    if total_analyses
    else 0
)

estimated_value = numeric_total(analyses, "estimated_value")
co2_reduction = numeric_total(analyses, "co2_reduction")

successful = sum(
    bool(item.get("recommendation"))
    for item in analyses
    if isinstance(item, dict)
)


# ============================================================
# METRICS
# ============================================================

m1, m2, m3, m4, m5, m6 = st.columns(6)

metrics = [
    (
        "Total Analyses",
        f"{total_analyses:,}",
        "Your saved analyses"
    ),
    (
        "Residue Analyzed",
        f"{total_quantity:,.0f} kg",
        "Total quantity"
    ),
    (
        "Average Confidence",
        f"{avg_confidence:.1f}%",
        "Across your analyses"
    ),
    (
        "Estimated Economic Value",
        f"₹{estimated_value:,.0f}",
        "Estimated total"
    ),
    (
        "CO₂ Reduction",
        f"{co2_reduction:,.0f} kg",
        "Estimated total"
    ),
    (
        "Recommendations",
        f"{successful:,}",
        "With recommendation"
    )
]

for col, (title, value, change) in zip(
    [m1, m2, m3, m4, m5, m6],
    metrics
):
    render_metric_card(col, title, value, change)


st.markdown("<br>", unsafe_allow_html=True)


# ============================================================
# EMPTY STATE
# ============================================================

if not analyses:
    if render_empty_state(
        "No saved analyses yet. Run a new analysis to populate "
        "your personal dashboard.",
        "Create New Analysis",
    ):
        st.switch_page("pages/2_New_Analysis.py")

    st.stop()


# ============================================================
# PREPARE DATAFRAME
# ============================================================

df = pd.DataFrame(analyses)

for column in ("crop", "disposal_method", "prediction"):
    if column not in df.columns:
        df[column] = "Unknown"

df["crop"] = df["crop"].fillna("Unknown")
df["disposal_method"] = df["disposal_method"].fillna(
    "Not specified"
)
df["prediction"] = df["prediction"].fillna(
    "Not available"
)

df["quantity_kg"] = pd.to_numeric(
    df["quantity_kg"]
    if "quantity_kg" in df.columns
    else pd.Series(0, index=df.index),
    errors="coerce"
).fillna(0)


# ============================================================
# CHART DATA
# ============================================================

df_bar = df.groupby(
    "crop",
    as_index=False
).agg(
    Quantity=("quantity_kg", "sum"),
    Count=("crop", "size")
).rename(
    columns={"crop": "Crop"}
)

df_pie1 = df.groupby(
    "disposal_method",
    as_index=False
).size().rename(
    columns={
        "disposal_method": "Method",
        "size": "Value"
    }
)

df_pie2 = df.groupby(
    "prediction",
    as_index=False
).size().rename(
    columns={
        "prediction": "Rec",
        "size": "Value"
    }
)


# ============================================================
# ROW 1 - BAR CHARTS
# ============================================================

c1, c2 = st.columns(2)

with c1:
    st.markdown("### 1) Residue Quantity by Crop")

    st.bar_chart(
        df_bar.set_index("Crop")["Quantity"],
        color="#2E6A4F",
        width="stretch"
    )

with c2:
    st.markdown("### 2) Analysis Count by Crop")

    st.bar_chart(
        df_bar.set_index("Crop")["Count"],
        color="#52B788",
        width="stretch"
    )


# ============================================================
# ROW 2 - PIE CHARTS
# ============================================================

c3, c4 = st.columns(2)

with c3:
    st.markdown("### 3) Disposal Method Distribution")

    fig1 = px.pie(
        df_pie1,
        values="Value",
        names="Method",
        color_discrete_sequence=[
            "#1A3E2D",
            "#2E6A4F",
            "#52B788",
            "#A3E635"
        ]
    )

    fig1.update_layout(
        margin=dict(t=20, b=20, l=10, r=10),
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    render_chart(fig1, width="stretch")


with c4:
    st.markdown("### 4) Recommendation Distribution")

    fig2 = px.pie(
        df_pie2,
        values="Value",
        names="Rec",
        color_discrete_sequence=[
            "#2D3748",
            "#2E6A4F",
            "#48BB78",
            "#38B2AC"
        ]
    )

    fig2.update_layout(
        margin=dict(t=20, b=20, l=10, r=10),
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    render_chart(fig2, width="stretch")
