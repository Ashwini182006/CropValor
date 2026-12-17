
# ============================================================
# CropValor - ADMIN PANEL
# Professional UI | Live Backend | Existing Functionality
# ============================================================

import os

import pandas as pd
import requests
import streamlit as st

from branding import PAGE_ICON

from responsive_layout import apply_responsive_layout
from components.header import render_page_header
from config import API_BASE_URL as API_URL
from services.admin_service import (
    api_delete_user as service_delete_user,
    api_get as service_api_get,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Admin Panel | CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_responsive_layout()


# ============================================================
# AUTHENTICATION
# ============================================================

from auth_guard import require_login

require_login("pages/9_Admin.py")


# ============================================================
# API CONFIGURATION
# ============================================================

token = (
    st.session_state.get("access_token")
    or st.session_state.get("token")
    or st.session_state.get("auth_token")
)

if not token:
    st.error("Your login session is missing. Please log in again.")
    st.stop()

HEADERS = {"Authorization": f"Bearer {token}"}


# ============================================================
# PROFESSIONAL WHITE AND GREEN DESIGN
# ============================================================

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    :root {
        --primary: #14532D;
        --primary-dark: #14532D;
        --primary-light: #E8F5ED;
        --page-bg: #FFFFFF;
        --card-bg: #FFFFFF;
        --text-main: #202B36;
        --text-muted: #697586;
        --border: #E2E7ED;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* MAIN PAGE: PURE WHITE */

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background: #FFFFFF !important;
        color: var(--text-main);
    }

    [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: 100% !important;
        padding-top: 1.7rem;
        padding-bottom: 2.5rem;
    }

    /* SIDEBAR: GREEN, LIKE OTHER PAGES */

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"] {
        background: #14532D !important;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid #0E281B;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.3rem;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #E8F5ED !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.25) !important;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"] {
        border-radius: 8px;
        margin: 3px 0;
        transition: background 0.2s ease;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
        background: #14532D !important;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"] p {
        color: #FFFFFF !important;
        font-weight: 500;
    }
    
    /* SIDEBAR BUTTONS — GREEN LIKE SIGNUP PAGE */
    [data-testid="stSidebar"] .stButton > button,
    [data-testid="stSidebar"] [data-testid="stPopover"] button {
    background: #14532D !important;
    color: #FFFFFF !important;
    border: 1px solid #14532D !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    }
    
    [data-testid="stSidebar"] .stButton > button *,
    [data-testid="stSidebar"] [data-testid="stPopover"] button * {
    color: #FFFFFF !important;
    }
    
    [data-testid="stSidebar"] .stButton > button:hover,
    [data-testid="stSidebar"] [data-testid="stPopover"] button:hover {
    background: #14532D !important;
    color: #FFFFFF !important;
    border-color: #14532D !important;
    }

    /* HEADINGS */

    h1 {
        color: #1D2939 !important;
        font-size: 2rem !important;
        font-weight: 750 !important;
        letter-spacing: -0.7px;
    }

    h2, h3, h4 {
        color: #263445 !important;
        font-weight: 700 !important;
        letter-spacing: -0.3px;
    }

    [data-testid="stCaptionContainer"] {
        color: var(--text-muted);
    }

    /* HEADER */

    .admin-hero {
        background: #FFFFFF;
        border: 1px solid #E1E7E3;
        border-left: 5px solid #14532D;
        border-radius: 12px;
        padding: 25px 28px;
        margin-bottom: 18px;
        box-shadow: 0 3px 12px rgba(16, 24, 40, 0.035);
    }

    .admin-hero-title {
        color: #1D2939;
        font-size: 28px;
        line-height: 1.35;
        font-weight: 800;
        letter-spacing: -0.6px;
        margin-bottom: 7px;
    }

    .admin-hero-subtitle {
        color: #667085;
        font-size: 14px;
        line-height: 1.7;
    }

    .admin-hero-badge {
        display: inline-block;
        background: #E8F5ED;
        color: #21633F;
        border: 1px solid #CDE8D6;
        border-radius: 6px;
        padding: 6px 10px;
        margin-top: 13px;
        font-size: 12px;
        font-weight: 700;
    }

    /* METRIC CARDS */

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E7ED;
        border-radius: 11px;
        padding: 18px;
        box-shadow: 0 2px 7px rgba(16, 24, 40, 0.025);
        min-height: 108px;
        transition: border-color 0.2s ease,
                    box-shadow 0.2s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: #B6D8C2;
        box-shadow: 0 4px 13px rgba(16, 24, 40, 0.06);
    }

    [data-testid="stMetricLabel"] {
        color: #667085 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
    }

    [data-testid="stMetricValue"] {
        color: #21633F !important;
        font-size: 28px !important;
        font-weight: 800 !important;
    }

    /* TABS */

    [data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid #DDE4E9;
    }

    [data-testid="stTabs"] button[data-baseweb="tab"] {
        color: #596579;
        font-size: 14px;
        font-weight: 600;
        border-radius: 8px 8px 0 0;
        padding: 11px 17px;
    }

    [data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
        color: #21633F;
        background: #EAF5EE;
    }

    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        background: #14532D;
    }

    /* TABLES */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #DDE4EA;
        border-radius: 9px;
        overflow: hidden;
        background: #FFFFFF;
    }

    /* INPUTS */

    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stNumberInput"] input {
        border-radius: 8px;
        background: #FFFFFF;
    }

    [data-testid="stTextInput"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stMultiSelect"] label,
    [data-testid="stCheckbox"] label {
        color: #344054;
        font-weight: 600;
    }

    /* BUTTONS */

    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 40px;
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"],
    [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        background: #14532D;
        border: 1px solid #14532D;
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"]:hover,
    [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
        background: #14532D;
        border-color: #14532D;
        color: #FFFFFF;
    }

    .stDownloadButton > button {
        background: #FFFFFF;
        color: #21633F;
        border: 1px solid #B8D8C3;
    }

    .stDownloadButton > button:hover {
        background: #EAF5EE;
        color: #14532D;
        border-color: #87B99A;
    }

    /* ALERTS AND EXPANDERS */

    [data-testid="stAlert"] {
        border-radius: 9px;
    }

    [data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #E1E7ED;
        border-radius: 9px;
        overflow: hidden;
    }

    hr {
        border-color: #E0E6EB !important;
    }

    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1rem;
        }

        .admin-hero {
            padding: 19px;
        }

        .admin-hero-title {
            font-size: 23px;
        }

        [data-testid="stMetric"] {
            padding: 13px;
        }

        [data-testid="stMetricValue"] {
            font-size: 23px !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# API HELPERS
# ============================================================

def api_get(endpoint, timeout=30):
    return service_api_get(API_URL, endpoint, HEADERS, timeout)


def api_delete_user(user_id):
    return service_delete_user(API_URL, user_id, HEADERS)


def safe_df(items):
    """Convert list data to a DataFrame safely."""
    if isinstance(items, list):
        return pd.DataFrame(items)
    return pd.DataFrame()


def csv_bytes(frame):
    """Return CSV data with UTF-8 BOM for spreadsheet compatibility."""
    return frame.to_csv(index=False).encode("utf-8-sig")


def apply_text_search(frame, query, columns):
    """Search selected columns without changing source data."""
    if frame.empty or not query.strip():
        return frame

    mask = pd.Series(False, index=frame.index)

    for column in columns:
        if column in frame.columns:
            mask |= (
                frame[column]
                .fillna("")
                .astype(str)
                .str.contains(
                    query.strip(),
                    case=False,
                    regex=False,
                    na=False,
                )
            )

    return frame[mask]


# ============================================================
# VERIFY ADMIN ROLE
# ============================================================

me_payload = api_get("/api/auth/me", timeout=15)
verified_user = me_payload.get("user", {})

if not isinstance(verified_user, dict) or not verified_user:
    st.error("Unable to verify your account. Please log in again.")
    st.stop()

st.session_state["user"] = verified_user
user = verified_user

if str(user.get("role", "")).strip().lower() != "admin":
    st.error("You are not authorized to access the Admin Panel.")
    st.info("This page is available only to an administrator.")
    st.stop()


# ============================================================
# HEADER
# ============================================================

render_page_header(
    "Admin Panel",
    "Manage registered users, monitor crop residue analyses, and review platform statistics.",
)

st.caption(
    f"Signed in as: {user.get('name', 'Admin')} "
    f"({user.get('email', '')})"
)


# ============================================================
# LOAD LIVE DASHBOARD STATISTICS
# ============================================================

dashboard = api_get("/api/admin/stats")

stats = dashboard.get("stats", {})
crops = dashboard.get("crop_statistics", [])
pathways = dashboard.get("pathway_statistics", [])

if not isinstance(stats, dict):
    stats = {}

if not isinstance(crops, list):
    crops = []

if not isinstance(pathways, list):
    pathways = []


# ============================================================
# PLATFORM OVERVIEW
# ============================================================

st.markdown("### Platform Overview")
st.caption("A snapshot of registered accounts and analysis activity.")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Registered Users", stats.get("total_users", 0))
col2.metric("Regular Users", stats.get("regular_users", 0))
col3.metric("Total Analyses", stats.get("total_analyses", 0))
col4.metric("Analyses Today", stats.get("today_analyses", 0))

st.divider()


# ============================================================
# DASHBOARD TABS
# ============================================================

overview_tab, users_tab, analyses_tab = st.tabs(
    [
        "Overview",
        "Users",
        "Analyses",
    ]
)


# ============================================================
# TAB 1: OVERVIEW
# ============================================================

with overview_tab:
    crop_df = safe_df(crops)
    pathway_df = safe_df(pathways)

    # GRAPHS SIDE BY SIDE

    graph_left, graph_right = st.columns(2, gap="large")

    with graph_left:
        st.subheader("Most Analysed Crops")

        if not crop_df.empty and {"crop", "count"}.issubset(crop_df.columns):
            crop_chart = crop_df[["crop", "count"]].copy()
            crop_chart["count"] = pd.to_numeric(
                crop_chart["count"],
                errors="coerce",
            ).fillna(0)

            st.bar_chart(
                crop_chart.set_index("crop")["count"],
                color="#39895B",
                width="stretch",
            )
        else:
            st.info("Crop statistics will appear when analyses are recorded.")

    with graph_right:
        st.subheader("Recommended Pathways")

        if not pathway_df.empty and {"pathway", "count"}.issubset(pathway_df.columns):
            pathway_chart = pathway_df[["pathway", "count"]].copy()
            pathway_chart["count"] = pd.to_numeric(
                pathway_chart["count"],
                errors="coerce",
            ).fillna(0)

            st.bar_chart(
                pathway_chart.set_index("pathway")["count"],
                color="#75A987",
                width="stretch",
            )
        else:
            st.info(
                "Pathway statistics will appear when recommendations are available."
            )

    # TABLES ONE BELOW ANOTHER

    st.divider()
    st.subheader("Crop Analysis Table")

    if not crop_df.empty and {"crop", "count"}.issubset(crop_df.columns):
        st.dataframe(
            crop_chart.rename(
                columns={
                    "crop": "Crop",
                    "count": "Total Analyses",
                }
            ),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("No crop table data available.")

    st.subheader("Recommended Pathways Table")

    if not pathway_df.empty and {"pathway", "count"}.issubset(pathway_df.columns):
        st.dataframe(
            pathway_chart.rename(
                columns={
                    "pathway": "Pathway",
                    "count": "Total Analyses",
                }
            ),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("No pathway table data available.")

    st.divider()
    st.subheader("Platform Summary")

    summary1, summary2, summary3 = st.columns(3)

    summary1.metric("Admin Accounts", stats.get("admin_count", 0))
    summary2.metric("Crop Types Analysed", len(crops))
    summary3.metric("Recommendation Pathways", len(pathways))


# ============================================================
# TAB 2: REGISTERED USERS
# ============================================================

with users_tab:
    st.subheader("Registered Users")

    st.caption(
        "Search accounts, review user details, view analysis history, "
        "and export records."
    )

    users_payload = api_get("/api/admin/users")
    users = users_payload.get("data", [])
    users_df = safe_df(users)

    if users_df.empty:
        st.info("No registered users found.")

    else:
        search_users = st.text_input(
            "Search by name, email, ID, or role",
            placeholder="Enter a name, email, ID, or role...",
            key="admin_search_users",
        )

        filtered_users = apply_text_search(
            users_df,
            search_users,
            ["id", "name", "email", "role", "created_at"],
        )

        role_values = (
            sorted(
                filtered_users["role"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )
            if "role" in filtered_users.columns
            else []
        )

        if role_values:
            selected_roles = st.multiselect(
                "Filter by role",
                options=role_values,
                default=role_values,
                key="admin_user_roles",
            )

            filtered_users = filtered_users[
                filtered_users["role"].astype(str).isin(selected_roles)
            ]

        user_col1, user_col2 = st.columns(2)

        user_col1.metric("Users in Database", len(users_df))
        user_col2.metric("Users Matching Filters", len(filtered_users))

        preferred_user_columns = [
            "id",
            "name",
            "email",
            "role",
            "created_at",
            "analysis_count",
        ]

        shown_user_columns = [
            column
            for column in preferred_user_columns
            if column in filtered_users.columns
        ]

        st.dataframe(
            filtered_users[shown_user_columns],
            width="stretch",
            hide_index=True,
        )

        st.download_button(
            "Export Filtered Users to CSV",
            data=csv_bytes(filtered_users),
            file_name="cropvalor_users.csv",
            mime="text/csv",
            key="export_users_csv",
        )

        st.divider()
        st.subheader("User Analysis History")

        selectable_users = users_df.copy()

        selectable_users["selector_label"] = selectable_users.apply(
            lambda row: (
                f"#{row.get('id')} · "
                f"{row.get('name', 'Unknown')} · "
                f"{row.get('email', '')}"
            ),
            axis=1,
        )

        choices = selectable_users["selector_label"].tolist()

        selected_label = st.selectbox(
            "Select a user",
            choices,
            key="admin_user_history_select",
        )

        selected_row = selectable_users[
            selectable_users["selector_label"] == selected_label
        ].iloc[0]

        selected_id = int(selected_row["id"])

        if st.button(
            "Load Selected User's Analyses",
            key="load_user_analyses",
        ):
            st.session_state["admin_selected_user_id"] = selected_id

        history_user_id = st.session_state.get("admin_selected_user_id")

        if history_user_id is not None:
            history_payload = api_get(
                f"/api/admin/users/{int(history_user_id)}/analyses"
            )

            history_user = history_payload.get("user", {})
            history_df = safe_df(history_payload.get("data", []))

            st.markdown(
                f"**History for:** "
                f"{history_user.get('name', 'Selected user')} · "
                f"{history_payload.get('count', len(history_df))} records"
            )

            if history_df.empty:
                st.info("This user has no analysis records.")
            else:
                st.dataframe(
                    history_df,
                    width="stretch",
                    hide_index=True,
                )

                st.download_button(
                    "Export This User's Analyses",
                    data=csv_bytes(history_df),
                    file_name=f"user_{history_user_id}_analyses.csv",
                    mime="text/csv",
                    key=f"export_user_{history_user_id}_analyses",
                )

        st.divider()
        st.subheader("Delete User")

        st.warning(
            "Deleting a user is permanent and also deletes their "
            "analysis history. Administrator accounts cannot be deleted here."
        )

        deletable = users_df.copy()

        if "role" in deletable.columns:
            deletable = deletable[
                deletable["role"].astype(str).str.lower() != "admin"
            ]

        if deletable.empty:
            st.info("There are no regular users available to delete.")

        else:
            deletable["delete_label"] = deletable.apply(
                lambda row: (
                    f"#{row.get('id')} · "
                    f"{row.get('name', 'Unknown')} · "
                    f"{row.get('email', '')}"
                ),
                axis=1,
            )

            delete_label = st.selectbox(
                "Choose a regular user",
                deletable["delete_label"].tolist(),
                key="admin_delete_user_select",
            )

            delete_row = deletable[
                deletable["delete_label"] == delete_label
            ].iloc[0]

            delete_id = int(delete_row["id"])

            st.markdown(
                f"**Selected User:** {delete_row.get('name', 'Unknown')}"
            )
            st.markdown(f"**Email:** {delete_row.get('email', '')}")

            if "analysis_count" in delete_row.index:
                st.markdown(
                    f"**Analysis Records:** "
                    f"{delete_row.get('analysis_count', 0)}"
                )

            confirm_delete = st.checkbox(
                "I understand this action is permanent and confirm deletion.",
                key=f"confirm_delete_user_{delete_id}",
            )

            if st.button(
                "Delete Selected User",
                type="primary",
                disabled=not confirm_delete,
                key="admin_delete_user_button",
            ):
                success, message = api_delete_user(delete_id)

                if success:
                    st.success(message)

                    st.session_state.pop(
                        "admin_selected_user_id",
                        None,
                    )
                    st.session_state.pop(
                        f"confirm_delete_user_{delete_id}",
                        None,
                    )

                    st.rerun()
                else:
                    st.error(message)


# ============================================================
# TAB 3: ANALYSIS RECORDS
# ============================================================

with analyses_tab:
    st.subheader("All Analysis Records")

    st.caption(
        "Search saved analyses, filter by crop, inspect records, "
        "and export results."
    )

    analyses_payload = api_get("/api/admin/analyses")
    analyses = analyses_payload.get("data", [])
    analyses_df = safe_df(analyses)

    if analyses_df.empty:
        st.info("No analysis records found yet.")

    else:
        filter_col1, filter_col2 = st.columns([2, 1])

        with filter_col1:
            search_analysis = st.text_input(
                "Search analyses",
                placeholder=(
                    "Crop, residue, location, pathway, or user ID..."
                ),
                key="admin_search_analyses",
            )

        with filter_col2:
            crop_options = (
                sorted(
                    analyses_df["crop"]
                    .fillna("Unknown")
                    .astype(str)
                    .unique()
                    .tolist()
                )
                if "crop" in analyses_df.columns
                else []
            )

            selected_crop = st.selectbox(
                "Crop Filter",
                ["All crops"] + crop_options,
                key="admin_analysis_crop_filter",
            )

        filtered_analyses = apply_text_search(
            analyses_df,
            search_analysis,
            [
                "id",
                "user_id",
                "crop",
                "residue_type",
                "location",
                "prediction",
                "utilization",
                "recommendation",
                "created_at",
            ],
        )

        if (
            selected_crop != "All crops"
            and "crop" in filtered_analyses.columns
        ):
            filtered_analyses = filtered_analyses[
                filtered_analyses["crop"]
                .fillna("Unknown")
                .astype(str)
                == selected_crop
            ]

        analysis_col1, analysis_col2 = st.columns(2)

        analysis_col1.metric("Total Records", len(analyses_df))
        analysis_col2.metric(
            "Records Matching Filters",
            len(filtered_analyses),
        )

        preferred_analysis_columns = [
            "id",
            "user_id",
            "crop",
            "residue_type",
            "quantity_kg",
            "moisture",
            "location",
            "prediction",
            "utilization",
            "feasibility",
            "confidence",
            "estimated_value",
            "estimated_cost",
            "net_profit",
            "co2_reduction",
            "created_at",
        ]

        display_columns = [
            column
            for column in preferred_analysis_columns
            if column in filtered_analyses.columns
        ]

        st.dataframe(
            filtered_analyses[display_columns],
            width="stretch",
            hide_index=True,
        )

        st.download_button(
            "Export Filtered Analyses to CSV",
            data=csv_bytes(filtered_analyses),
            file_name="cropvalor_analyses.csv",
            mime="text/csv",
            key="export_analyses_csv",
        )

        st.divider()
        st.subheader("Inspect Analysis Record")

        record_ids = (
            filtered_analyses["id"].tolist()
            if "id" in filtered_analyses.columns
            else []
        )

        if record_ids:
            selected_analysis_id = st.selectbox(
                "Select Analysis ID",
                record_ids,
                key="admin_inspect_analysis_id",
            )

            selected_record = filtered_analyses[
                filtered_analyses["id"] == selected_analysis_id
            ].iloc[0].to_dict()

            with st.expander("View Full Analysis Details"):
                st.json(selected_record, expanded=False)
        else:
            st.info("No records match the selected filters.")


# ============================================================
# FOOTER
# ============================================================

st.divider()

footer_left, footer_right = st.columns([3, 1])

with footer_left:
    st.caption(
        "CropValor · Administrator Workspace · Live Backend Data"
    )

with footer_right:
    if st.button(
        "Refresh Dashboard",
        width="stretch",
        key="admin_footer_refresh",
    ):
        st.rerun()
