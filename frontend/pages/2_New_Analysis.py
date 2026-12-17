import os
import json
import logging

import requests
import streamlit as st

from branding import PAGE_ICON

from responsive_layout import apply_responsive_layout
from components.header import render_page_header
from components.loading_state import spinner
from config import API_BASE_URL
from services.analysis_service import submit_analysis


# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="New Analysis - CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_responsive_layout()


# Require authentication before rendering this protected page.
from auth_guard import require_login
require_login("pages/2_New_Analysis.py")
st.markdown(
    """
    <style>
    [data-testid="stSidebarNav"] {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# API CONFIGURATION
# ============================================================
ANALYZE_URL = f"{API_BASE_URL}/api/analyze"


# ============================================================
# LOGGING
# ============================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("cropvalor.frontend")


# ============================================================
# STYLING
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', sans-serif !important;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    section.main {
        background: #FFFFFF !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 100% !important;
        padding: 0.35rem clamp(1rem, 2vw, 2rem) 2rem !important;
    }

    [data-testid="stSidebar"] {
        background-color: #14532D !important;
        min-width: 260px !important;
    }

    [data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }

    .analysis-header {
        position: relative;
        box-sizing: border-box;
        width: 100%;
        margin: 0 0 14px 0;
        padding: 7px 16px 8px;
        overflow: hidden;
        border: 1px solid #DCE8DF;
        border-radius: 12px;
        background: linear-gradient(100deg, #FFFFFF 48%, #F3F8F4 100%);
        box-shadow: 0 5px 16px rgba(29, 43, 36, 0.04);
    }

    .analysis-header:after {
        position: absolute;
        top: -80px;
        right: 5%;
        width: 150px;
        height: 150px;
        border: 1px solid rgba(29, 43, 36, 0.07);
        border-radius: 50%;
        box-shadow: 0 0 0 18px rgba(29, 43, 36, 0.025),
                    0 0 0 40px rgba(29, 43, 36, 0.018);
        content: "";
        pointer-events: none;
    }

    .analysis-header-eyebrow {
        position: relative;
        z-index: 1;
        margin-bottom: 3px;
        color: #14532D;
        font-size: 9px;
        font-weight: 750;
        letter-spacing: 1.3px;
        text-transform: uppercase;
    }

    .analysis-header-title {
        position: relative;
        z-index: 1;
        margin: 0;
        color: #14532D;
        font-size: clamp(20px, 2vw, 24px);
        font-weight: 800;
        letter-spacing: -0.6px;
        line-height: 1.2;
    }

    .analysis-header-caption {
        position: relative;
        z-index: 1;
        margin: 3px 0 0 0;
        color: #65746B;
        font-size: 12px;
        line-height: 1.4;
    }

    div[data-baseweb="input"],
    .stNumberInput input,
    .stTextInput input {
        box-sizing: border-box !important;
        background-color: #FFFFFF !important;
        color: #2D3748 !important;
        border: 1px solid #2E6A4F !important;
        border-radius: 8px !important;
    }

    [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stSelectbox"] [role="combobox"] {
        box-sizing: border-box !important;
        border: 1px solid #2E6A4F !important;
        border-radius: 8px !important;
        background-color: #FFFFFF !important;
        outline: 1px solid #2E6A4F !important;
        outline-offset: -1px !important;
    }

    div[data-baseweb="input"],
    .stNumberInput input,
    .stTextInput input {
        box-shadow: 0 0 0 1px #2E6A4F !important;
    }

    [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div,
    [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within [role="combobox"] {
        border-color: #14532D !important;
        outline: 2px solid #14532D !important;
        outline-offset: -2px !important;
    }

    div[data-baseweb="input"]:focus-within,
    .stNumberInput input:focus,
    .stTextInput input:focus {
        border-color: #14532D !important;
        box-shadow: 0 0 0 2px rgba(35, 103, 71, 0.2) !important;
        outline: none !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid #2E6A4F !important;
        border-radius: 12px !important;
        background: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(22, 78, 50, 0.05);
    }

    .section-header {
        font-size: 15px;
        font-weight: 600;
        color: #2E6A4F;
        margin: 0 0 12px 0;
        border-bottom: 1px solid #D8E8DD;
        padding-bottom: 8px;
    }

    div.stButton > button {
        background-color: #2E6A4F !important;
        color: white !important;
        border-radius: 9px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# DEBUG HELPER
# ============================================================
def inspect_api_response(api_data):
    """
    Inspect the actual FastAPI response and log Knowledge Base details.
    These logs appear in the FastAPI terminal because the API backend
    also logs the response before sending it.
    """
    api_data = api_data if isinstance(api_data, dict) else {}
    api_result = api_data.get("result", {})
    api_result = api_result if isinstance(api_result, dict) else {}

    knowledge = api_result.get("knowledge", {})
    knowledge = knowledge if isinstance(knowledge, dict) else {}

    knowledge_records = knowledge.get("results", [])
    if not isinstance(knowledge_records, list):
        knowledge_records = []

    debug_info = {
        "api_success": api_data.get("success"),
        "top_level_api_keys": list(api_data.keys()),
        "result_keys": list(api_result.keys()),
        "knowledge_key_exists": "knowledge" in api_result,
        "knowledge_success": knowledge.get("success"),
        "knowledge_records_count": len(knowledge_records),
        "knowledge_error": knowledge.get("error"),
    }

    # Streamlit process terminal/log
    logger.info("========== FRONTEND API RESPONSE DEBUG ==========")
    logger.info("API success: %s", debug_info["api_success"])
    logger.info("Top-level API keys: %s", debug_info["top_level_api_keys"])
    logger.info("Result keys: %s", debug_info["result_keys"])
    logger.info("Knowledge key exists: %s", debug_info["knowledge_key_exists"])
    logger.info("Knowledge success: %s", debug_info["knowledge_success"])
    logger.info("Knowledge records: %s", debug_info["knowledge_records_count"])
    logger.info("Knowledge error: %s", debug_info["knowledge_error"])
    logger.info("=================================================")

    return debug_info


# ============================================================
# FORM
# ============================================================
render_page_header(
    "New Residue Analysis",
    "Enter residue details to receive a utilization recommendation.",
)

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True, key="crop_information_card"):
        st.markdown(
            "<div class='section-header'>Crop Information</div>",
            unsafe_allow_html=True,
        )

        crop = st.selectbox(
            "Crop",
            [
                "Wheat", "Rice", "Maize", "Sugarcane", "Soybean",
                "Cotton", "Groundnut", "Bajra", "Banana",
                "Chickpea", "Mustard", "Sorghum",
            ],
        )

        res_type = st.selectbox(
            "Residue Type",
            [
                "Straw", "Husk", "Stalk", "Chaff", "Bagasse",
                "Trash", "Shell", "Haulm", "Cob",
                "Pseudostem", "Leaf Residue",
            ],
        )

        quantity = st.number_input(
            "Quantity Available (kg)",
            min_value=1.0,
            value=500.0,
            step=100.0,
        )

        moisture = st.slider(
            "Moisture Content (%)",
            min_value=0.0,
            max_value=100.0,
            value=14.5,
        )

    with st.container(border=True, key="financial_information_card"):
        st.markdown(
            "<div class='section-header'>Financial Information</div>",
            unsafe_allow_html=True,
        )

        budget = st.number_input(
            "Estimated Budget (₹)",
            min_value=0.0,
            value=5000.0,
            step=500.0,
        )


with col2:
    with st.container(border=True, key="location_card"):
        st.markdown(
            "<div class='section-header'>Location</div>",
            unsafe_allow_html=True,
        )

        loc = st.text_input("Location Details", value="Surat")
        dist = st.slider(
            "Collection Distance Limit (km)",
            min_value=0,
            max_value=200,
            value=10,
        )

    with st.container(border=True, key="resources_card"):
        st.markdown(
            "<div class='section-header'>Resources</div>",
            unsafe_allow_html=True,
        )

        storage = st.selectbox(
            "Storage Availability",
            ["Yes", "No"],
            index=0,
        )

        transport = st.selectbox(
            "Transport Availability",
            ["Yes", "No"],
            index=0,
        )

        equipment = st.selectbox(
            "Equipment Availability",
            ["Yes", "No"],
            index=1,
        )

        st.checkbox("Baler Available", value=True, key="baler_available")


# ============================================================
# SUBMIT ANALYSIS
# ============================================================
if st.button("Analyze Residue →", width="stretch"):
    if not loc.strip():
        st.error("Please enter the location.")
        st.stop()

    input_data = {
        "crop": crop,
        "residue_type": res_type,
        "quantity_kg": float(quantity),
        "moisture": float(moisture),
        "location": loc.strip(),
        "disposal_method": "Not Specified",
        "storage_available": storage,
        "transport_available": transport,
        "equipment_available": equipment,
        "budget_inr": float(budget),
        "distance_km": float(dist),
    }

    # Prevent a previous analysis from being mistaken for this new run.
    st.session_state.pop("analysis_response", None)
    st.session_state.pop("analysis_result", None)
    st.session_state.pop("analysis_id", None)

    logger.info("========== NEW ANALYSIS REQUEST ==========")
    logger.info("POST %s", ANALYZE_URL)
    logger.info("Input summary: crop=%s, residue=%s, quantity_kg=%s, location=%s",
                crop, res_type, quantity, loc.strip())
    logger.info("==========================================")

    # The login page stores the JWT returned by FastAPI in session state.
    # Protected backend endpoints require it in the Authorization header.
    access_token = st.session_state.get("access_token")

    if not access_token:
        st.error("Your login session is missing or has expired. Please log in again.")
        st.session_state["is_authenticated"] = False
        st.stop()

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    response = None
    try:
        with spinner(
            "Analyzing residue, retrieving agricultural knowledge, "
            "and generating recommendations..."
        ):
            response = submit_analysis(ANALYZE_URL, input_data, headers)

            if response.status_code == 401:
                logger.warning("Analysis API rejected the current access token (401).")
                st.error(
                    "Your login token was rejected or has expired. "
                    "Please log out, log in again, and retry."
                )
                st.stop()

            response.raise_for_status()

            try:
                data = response.json()
            except ValueError as exc:
                raise ValueError(
                    "The backend returned a response that is not valid JSON."
                ) from exc

        if not isinstance(data, dict):
            st.error("The backend returned an unexpected response format.")
            st.write("Response type:", type(data).__name__)
            st.stop()

        # Log response structure and Knowledge Base status.
        debug_info = inspect_api_response(data)

        if not data.get("success"):
            st.error("The backend did not mark this analysis as successful.")
            st.json(data)
            st.stop()

        api_result = data.get("result")
        if not isinstance(api_result, dict):
            st.error(
                "The API response does not contain a valid 'result' object."
            )
            st.json(data)
            st.stop()

        # Save the complete response and inner result separately.
        st.session_state["analysis_response"] = data
        st.session_state["analysis_result"] = api_result
        st.session_state["analysis_id"] = data.get("analysis_id")
        st.session_state["analysis_debug_info"] = debug_info

        # Show a small diagnostic before navigating.
        knowledge = api_result.get("knowledge", {})
        knowledge = knowledge if isinstance(knowledge, dict) else {}
        records = knowledge.get("results", [])
        records = records if isinstance(records, list) else []

        if records:
            st.success(
                f"Analysis complete. {len(records)} agricultural knowledge "
                "records were returned by the backend."
            )
        else:
            st.warning(
                "Analysis completed, but the API response contains 0 Knowledge "
                "Base records. The result page will show the available details."
            )
            if knowledge.get("error"):
                st.caption(f"Knowledge retrieval message: {knowledge['error']}")

        logger.info(
            "Saved analysis_id=%s; knowledge_records=%d",
            data.get("analysis_id"),
            len(records),
        )

        st.switch_page("pages/4_Analysis_Results.py")

    except requests.exceptions.ConnectionError:
        logger.exception("Could not connect to the CropValor backend.")
        st.error(
            "Backend connection failed. Check that FastAPI is running and "
            f"accessible at {API_BASE_URL}."
        )

    except requests.exceptions.Timeout:
        logger.exception("The analysis request timed out.")
        st.error(
            "Analysis took longer than expected. Check the FastAPI and Ollama "
            "terminals before retrying."
        )
        st.caption(f"Backend endpoint: {ANALYZE_URL}")

    except requests.exceptions.HTTPError:
        logger.exception("The backend returned an HTTP error.")
        status_code = response.status_code if response is not None else "unknown"
        st.error(f"The API returned HTTP {status_code}.")
        try:
            st.json(response.json() if response is not None else {})
        except ValueError:
            st.code(
                response.text if response is not None
                else "No response body available."
            )

    except requests.exceptions.RequestException as exc:
        logger.exception("A network error occurred during analysis.")
        st.error(f"Request error: {exc}")

    except ValueError as exc:
        logger.exception("Invalid API response.")
        st.error(str(exc))

    except Exception as exc:
        logger.exception("Unexpected error during analysis.")
        st.error(f"Error during analysis: {exc}")


# ============================================================
# OPTIONAL SESSION DIAGNOSTICS
# ============================================================
with st.expander("Technical diagnostics"):
    st.write("API endpoint:", ANALYZE_URL)

    saved_response = st.session_state.get("analysis_response")
    if isinstance(saved_response, dict):
        saved_result = saved_response.get("result", {})
        saved_result = saved_result if isinstance(saved_result, dict) else {}
        saved_knowledge = saved_result.get("knowledge", {})
        saved_knowledge = (
            saved_knowledge if isinstance(saved_knowledge, dict) else {}
        )
        saved_records = saved_knowledge.get("results", [])
        saved_records = saved_records if isinstance(saved_records, list) else []

        st.write("Saved analysis ID:", saved_response.get("analysis_id"))
        st.write("Saved result contains knowledge:", "knowledge" in saved_result)
        st.write("Knowledge success:", saved_knowledge.get("success"))
        st.write("Knowledge records:", len(saved_records))
        st.write("Knowledge error:", saved_knowledge.get("error"))

        if saved_knowledge:
            st.json(saved_knowledge)
    else:
        st.info("No analysis response is currently saved in this session.")
