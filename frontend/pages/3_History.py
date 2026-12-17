
import json
import re

import pandas as pd
import requests
import streamlit as st

from branding import PAGE_ICON

from responsive_layout import apply_responsive_layout
from components.header import render_page_header
from components.confirmation_dialog import confirm_action
from components.loading_state import spinner
from config import API_BASE_URL
from services.history_service import (
    delete_analysis,
    get_history,
    translate_recommendation,
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Analysis History | CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_responsive_layout()

from auth_guard import require_login

require_login("pages/3_History.py")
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

HISTORY_URL = f"{API_BASE_URL}/api/history"
LOGIN_PAGE = "pages/8_Login.py"
RESULT_PAGE = "pages/4_Analysis_Results.py"

# =========================================================
# AUTHENTICATION
# =========================================================
access_token = st.session_state.get("access_token")
current_user = st.session_state.get("user")

if not access_token or not isinstance(current_user, dict):
    st.warning("Please login to view your analysis history.")

    if st.button("Go to Login", type="primary"):
        st.switch_page(LOGIN_PAGE)

    st.stop()


def get_auth_headers():
    return {"Authorization": f"Bearer {access_token}"}


def clear_login_session():
    for key in (
        "access_token",
        "user",
        "logged_in",
        "analysis_id",
        "analysis_response",
        "analysis_result",
    ):
        st.session_state.pop(key, None)


def handle_unauthorized():
    clear_login_session()
    st.error("Your session has expired. Please login again.")

    if st.button("Login Again", type="primary"):
        st.switch_page(LOGIN_PAGE)

    st.stop()


# =========================================================
# TRANSLATION AND TEXT CLEANING
# =========================================================
CHINESE_FALLBACKS = {
    "生物炭": "Biochar",
    "棉花秸秆": "cotton stalks",
    "秸秆": "crop residue",
    "高温热解": "high-temperature pyrolysis",
    "土壤改良": "soil improvement",
    "养分固定": "nutrient retention",
    "土壤肥力": "soil fertility",
    "减少化肥依赖": "reduce dependence on chemical fertilizers",
    "温室气体排放": "greenhouse gas emissions",
    "处理方式": "processing method",
    "预计产品": "Expected Product",
    "推荐流程": "Recommended Process",
    "注意事项": "Precautions",
    "适宜的湿度": "suitable moisture level",
    "运输成本": "transportation cost",
    "存储条件": "storage conditions",
    "肥料": "soil amendment",
    "设备": "equipment",
    "安全": "safety",
    "干燥": "dry",
    "粉碎": "shred",
    "热解处理": "pyrolysis",
    "空气中": "air",
    "作物生长": "crop growth",
    "减少": "reduce",
    "提高": "improve",
    "避免": "avoid",
    "适用于": "suitable for",
    "我们推荐使用": "We recommend using",
    "为了充分利用": "To make effective use of",
    "作为肥料使用": "used as a soil amendment",
    "无需特殊设备或存储条件": (
        "does not require special storage conditions; "
        "suitable processing equipment is still required"
    ),
    "只需少量的预算和运输成本": (
        "may require a modest budget and transportation costs"
    ),
    "在处理过程中": "During processing",
    "应确保": "ensure that",
    "妥善保存": "store properly",
    "避免暴露在空气中": "avoid unnecessary exposure to air",
    "通常为": "typically",
    "一般为": "generally",
    "最为适宜": "is generally suitable",
    "以免影响": "to avoid affecting",
    "处理后的秸秆": "the processed crop residue",
    "可以作为肥料使用": "may be used as a soil amendment",
}


def contains_chinese(value):
    return bool(
        isinstance(value, str)
        and re.search(r"[\u4e00-\u9fff]", value)
    )


def clean_text(value):
    if value is None:
        return ""

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)

    text = str(value).strip()
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", text)
    text = re.sub(r"(?<!_)_([^_]+)_(?!_)", r"\1", text)

    return text.strip()


@st.cache_data(show_spinner=False, ttl=3600)
def translate_to_english(text):
    text = clean_text(text)

    if not text or not contains_chinese(text):
        return text

    prompt = f"""
Translate the following Chinese agricultural recommendation
into clear, professional English.

Rules:
- Return only the English translation.
- Preserve technical meaning, quantities, percentages and units.
- Do not add new claims or recommendations.
- Do not return Chinese characters.
- Keep list instructions concise.

Text:
{text}
"""

    try:
        response = translate_recommendation(prompt)

        response.raise_for_status()
        translated = response.json().get("response", "").strip()

        if translated and not contains_chinese(translated):
            return clean_text(translated)

    except (
        requests.exceptions.RequestException,
        ValueError,
        TypeError,
    ):
        pass

    fallback = text

    for chinese, english in sorted(
        CHINESE_FALLBACKS.items(),
        key=lambda item: len(item[0]),
        reverse=True,
    ):
        fallback = fallback.replace(chinese, english)

    if contains_chinese(fallback):
        return (
            "English translation is unavailable. "
            "Please check that the local Ollama service is running."
        )

    return fallback


def display_value(value, default="Not available"):
    if value is None or value == "":
        return default

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)

    text = translate_to_english(str(value))
    return text if text else default


def display_paragraph(value):
    text = display_value(value)

    if text != "Not available":
        st.write(text)


def show_list(items):
    if items is None or items == "":
        st.caption("No details available.")
        return

    if isinstance(items, str):
        text = items.replace("\r\n", "\n").replace("\r", "\n")
        lines = text.split("\n")
        cleaned_lines = []

        for line in lines:
            line = line.strip()
            line = re.sub(r"^\s*[-*•]\s+", "", line)
            line = re.sub(r"^\s*\d+[.)]\s+", "", line)

            if line:
                cleaned_lines.append(line)

        if not cleaned_lines:
            st.caption("No details available.")
            return

        for line in cleaned_lines:
            st.markdown(f"- {display_value(line)}")

        return

    if isinstance(items, dict):
        items = list(items.values())

    if isinstance(items, list):
        if not items:
            st.caption("No details available.")
            return

        for item in items:
            if isinstance(item, dict):
                label = (
                    item.get("text")
                    or item.get("description")
                    or item.get("step")
                    or item.get("name")
                    or json.dumps(item, ensure_ascii=False)
                )
            else:
                label = clean_text(item)

            label = re.sub(r"^\s*[-*•]\s+", "", str(label))
            label = re.sub(r"^\s*\d+[.)]\s+", "", label)

            st.markdown(f"- {display_value(label)}")

        return

    st.markdown(f"- {display_value(items)}")


def format_number(value, decimals=2):
    try:
        if value is None or value == "":
            return "Not available"

        return f"{float(value):,.{decimals}f}"

    except (TypeError, ValueError):
        return display_value(value)


def format_currency(value):
    try:
        if value is None or value == "":
            return "Not available"

        return f"₹{float(value):,.2f}"

    except (TypeError, ValueError):
        return display_value(value)


def get_confidence(prediction):
    percentage = prediction.get("confidence_percentage")

    if percentage is not None:
        return format_number(percentage) + "%"

    confidence = prediction.get("confidence")

    try:
        confidence = float(confidence)

        if 0 <= confidence <= 1:
            confidence *= 100

        return f"{confidence:.2f}%"

    except (TypeError, ValueError):
        return display_value(confidence)


def find_value(obj, names, depth=0):
    if depth > 8:
        return None

    if isinstance(obj, dict):
        for name in names:
            for key, value in obj.items():
                if (
                    isinstance(key, str)
                    and key.lower() == name.lower()
                    and value is not None
                ):
                    return value

        for value in obj.values():
            found = find_value(value, names, depth + 1)

            if found is not None:
                return found

    elif isinstance(obj, list):
        for value in obj:
            found = find_value(value, names, depth + 1)

            if found is not None:
                return found

    return None


def parse_json(value):
    if isinstance(value, (dict, list)):
        return value

    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return {}

    return {}


def get_records(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in ("history", "analyses", "records", "data", "results"):
            value = data.get(key)

            if isinstance(value, list):
                return value

            if isinstance(value, dict):
                nested = get_records(value)

                if nested:
                    return nested

    return []


def get_analysis_result(record):
    result = parse_json(record.get("full_result"))

    if not result:
        result = parse_json(record.get("result"))

    if not result:
        result = record

    return result if isinstance(result, dict) else {}


def get_section(result, key):
    value = result.get(key, {})
    return value if isinstance(value, dict) else {}


# =========================================================
# NORMALIZE SAVED HISTORY RECORD
# =========================================================
def normalize_record(record):
    result = get_analysis_result(record)

    analysis_id = record.get(
        "id",
        record.get("analysis_id", "N/A"),
    )

    input_data = get_section(result, "input")
    prediction_data = get_section(result, "prediction")
    decision_data = get_section(result, "decision")
    recommendation_data = get_section(result, "recommendation")
    impact_data = get_section(result, "impact")

    crop = (
        record.get("crop")
        or input_data.get("crop")
        or input_data.get("crop_type")
        or find_value(result, ["crop", "crop_type"])
    )

    residue = (
        record.get("residue_type")
        or input_data.get("residue_type")
        or find_value(result, ["residue_type", "residue"])
    )

    quantity = record.get("quantity_kg")

    if quantity is None:
        quantity = input_data.get("quantity_kg")

    if quantity is None:
        quantity = find_value(result, ["quantity_kg", "quantity"])

    try:
        quantity_number = float(quantity)

        quantity_display = (
            f"{quantity_number / 1000:,.2f} tonnes"
            if quantity_number >= 1000
            else f"{quantity_number:,.2f} kg"
        )

    except (TypeError, ValueError):
        quantity_number = None
        quantity_display = display_value(quantity)

    prediction_value = (
        prediction_data.get("pathway")
        or find_value(
            result,
            [
                "predicted_product",
                "prediction_label",
                "predicted_value",
                "predicted_product_name",
            ],
        )
        or prediction_data.get("prediction")
    )

    if isinstance(prediction_value, dict):
        prediction_value = (
            prediction_value.get("pathway")
            or prediction_value.get("label")
            or prediction_value.get("prediction")
            or display_value(prediction_value)
        )

    recommendation_value = (
        recommendation_data.get("pathway")
        or decision_data.get("recommended_pathway")
        or decision_data.get("utilization")
        or find_value(
            result,
            [
                "final_recommendation",
                "recommended_product",
                "recommended_solution",
            ],
        )
        or recommendation_data.get("recommendation")
    )

    if isinstance(recommendation_value, dict):
        recommendation_value = (
            recommendation_value.get("pathway")
            or recommendation_value.get("name")
            or recommendation_value.get("recommendation")
            or display_value(recommendation_value)
        )

    estimated_value = (
        impact_data.get("estimated_value")
        or impact_data.get("estimated_value_inr")
    )

    date_value = (
        record.get("created_at")
        or record.get("created_on")
        or record.get("timestamp")
        or record.get("date")
    )

    parsed_date = pd.to_datetime(date_value, errors="coerce")

    date_display = (
        parsed_date.strftime("%d %b %Y, %I:%M %p")
        if pd.notna(parsed_date)
        else display_value(date_value)
    )

    return {
        "Analysis ID": str(analysis_id),
        "Date": date_display,
        "_date": parsed_date,
        "Crop": display_value(crop),
        "Residue": display_value(residue),
        "Quantity": quantity_display,
        "_quantity_kg": quantity_number,
        "Prediction": display_value(prediction_value),
        "Recommendation": display_value(recommendation_value),
        "Confidence": get_confidence(prediction_data),
        "Estimated Value": format_currency(estimated_value),
        "_raw": record,
        "_result": result,
    }


# =========================================================
# RESPONSIVE STYLING
# =========================================================
st.markdown("""
<style>
@import url(
'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
);

:root {
    --primary: #14532D;
    --primary-dark: #14532D;
    --border: #E1E8E3;
    --text: #172B21;
    --muted: #718078;
}

html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    font-family: 'Inter', sans-serif !important;
    background: #FFFFFF !important;
}

[data-testid="stMainBlockContainer"] {
    width: 100% !important;
    max-width: 100% !important;
    box-sizing: border-box !important;
    margin: 0 !important;
    padding: 1.5rem 2rem 3rem 2rem !important;
}

[data-testid="stSidebar"] {
    background: #14532D !important;
    min-width: 250px;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

h1, h2, h3 {
    color: var(--text) !important;
    letter-spacing: -0.35px;
    overflow-wrap: anywhere;
}

[data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

[data-testid="stMetric"] {
    width: 100%;
    min-width: 0;
    box-sizing: border-box;
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px;
    min-height: 108px;
    box-shadow: 0 3px 12px rgba(20, 55, 35, 0.04);
    overflow-wrap: anywhere;
}

[data-testid="stMetricLabel"] {
    color: #68786D !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: var(--primary-dark) !important;
    font-weight: 750 !important;
    font-size: clamp(17px, 1.7vw, 28px) !important;
    overflow-wrap: anywhere;
}

.stButton > button,
.stDownloadButton > button {
    width: 100%;
    min-height: 42px;
    box-sizing: border-box;
    border-radius: 9px;
    font-weight: 600;
    white-space: normal;
    overflow-wrap: anywhere;
}

.stButton > button[kind="primary"] {
    background: var(--primary);
    border: 1px solid var(--primary);
    color: #FFFFFF;
}

.stButton > button[kind="primary"]:hover {
    background: var(--primary-dark);
    border-color: var(--primary-dark);
    color: #FFFFFF;
}

[data-testid="stSelectbox"],
[data-testid="stTextInput"],
[data-testid="stDateInput"],
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    width: 100%;
    max-width: 100%;
    min-width: 0;
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
}

[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p {
    overflow-wrap: anywhere;
}

hr {
    border-color: #E8EEE9 !important;
}

.history-selected {
    background: #E8F5ED;
    border-left: 4px solid #14532D;
    padding: 14px 17px;
    border-radius: 9px;
    margin-bottom: 12px;
}

.history-selected-title {
    font-size: 17px;
    font-weight: 750;
    color: #14532D;
}

.history-selected-meta {
    font-size: 12px;
    color: #61766A;
    margin-top: 4px;
}

@media (max-width: 992px) {
    [data-testid="stMainBlockContainer"] {
        padding: 1.25rem !important;
    }
}

@media (max-width: 600px) {
    [data-testid="stMainBlockContainer"] {
        padding: 0.75rem !important;
    }

    h1 {
        font-size: 1.65rem !important;
    }

    h2 {
        font-size: 1.3rem !important;
    }

    h3 {
        font-size: 1.08rem !important;
    }

    [data-testid="stMetric"] {
        padding: 11px;
        min-height: 88px;
        border-radius: 11px;
    }

    [data-testid="stMetricLabel"] {
        font-size: 11px !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 17px !important;
    }
}


/* CONSISTENT FILTER CARD COLORS */

.filter-header {
    background: #EAF5EE;
    border: 1px solid #D3E9DB;
    border-left: 5px solid #14532D;
    border-radius: 14px;
    padding: 20px 22px;
    margin: 12px 0 18px 0;
}

.filter-header-title {
    color: #14532D;
    font-size: 22px;
    font-weight: 750;
    margin-bottom: 5px;
}

.filter-header-subtitle {
    color: #64748B;
    font-size: 13px;
}

.filter-card {
    background: #EAF5EE;
    border: 1px solid #D3E9DB;
    border-radius: 13px;
    padding: 14px;
    margin-bottom: 8px;
    min-height: 65px;
}

.filter-card-label {
    color: #14532D;
    font-size: 13px;
    font-weight: 750;
    margin-bottom: 2px;
}

/* SIDEBAR LOGOUT BUTTON - GREEN THEME */
[data-testid="stSidebar"] button[kind="secondary"],
[data-testid="stSidebar"] .stButton > button {
    background: #14532D !important;
    color: #FFFFFF !important;
    border: 1px solid #14532D !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease-in-out;
}

[data-testid="stSidebar"] button[kind="secondary"]:hover,
[data-testid="stSidebar"] .stButton > button:hover {
    background: #14532D !important;
    color: #FFFFFF !important;
    border-color: #14532D !important;
}


</style>
""", unsafe_allow_html=True)


# =========================================================
# COMPLETE ANALYSIS DETAILS
# =========================================================
def display_analysis_details(result):
    input_data = get_section(result, "input")
    prediction = get_section(result, "prediction")
    shap = get_section(result, "shap")
    decision = get_section(result, "decision")
    recommendation = get_section(result, "recommendation")
    impact = get_section(result, "impact")
    quantitative = get_section(result, "quantitative_impact")
    knowledge = get_section(result, "knowledge")

    # INPUT DETAILS
    st.markdown("### Input Details")

    input_fields = [
        ("Crop", input_data.get("crop", input_data.get("crop_type"))),
        ("Residue Type", input_data.get("residue_type")),
        ("Quantity", f'{format_number(input_data.get("quantity_kg"))} kg'),
        (
            "Moisture",
            f'{format_number(input_data.get("moisture_pct", input_data.get("moisture")))}%',
        ),
        ("Location", input_data.get("location")),
        ("Budget", format_currency(input_data.get("budget_inr"))),
        ("Storage Available", input_data.get("storage_available")),
        ("Transport Available", input_data.get("transport_available")),
        ("Equipment Available", input_data.get("equipment_available")),
        ("Distance", f'{format_number(input_data.get("distance_km"))} km'),
        ("Disposal Method", input_data.get("disposal_method")),
    ]

    input_cols = st.columns(4, gap="medium")

    for index, (label, value) in enumerate(input_fields):
        with input_cols[index % 4]:
            st.markdown(f"**{label}**")
            st.write(display_value(value))

    # AI PREDICTION
    st.divider()
    st.markdown("### AI Prediction")

    pred_cols = st.columns(2, gap="medium")

    pred_cols[0].metric(
        "Predicted Pathway",
        display_value(prediction.get("pathway")),
    )

    pred_cols[1].metric(
        "Confidence",
        get_confidence(prediction),
    )

    probabilities = prediction.get("probabilities", {})

    if isinstance(probabilities, dict) and probabilities:
        probability_rows = []

        for pathway, probability in probabilities.items():
            try:
                probability = float(probability)

                if 0 <= probability <= 1:
                    probability *= 100

                probability_rows.append({
                    "Pathway": display_value(pathway),
                    "Probability (%)": round(probability, 2),
                })

            except (TypeError, ValueError):
                continue

        if probability_rows:
            probability_df = pd.DataFrame(probability_rows).sort_values(
                "Probability (%)",
                ascending=False,
            )

            st.markdown("**Prediction Probabilities**")
            st.dataframe(
                probability_df,
                width="stretch",
                hide_index=True,
            )

            st.bar_chart(
                probability_df.set_index("Pathway")["Probability (%)"]
            )

    top_predictions = prediction.get("top_predictions", [])

    if isinstance(top_predictions, list) and top_predictions:
        with st.expander("View Top Predictions"):
            top_rows = []

            for item in top_predictions:
                if isinstance(item, dict):
                    top_rows.append({
                        "Pathway": display_value(item.get("pathway")),
                        "Probability (%)": item.get(
                            "probability_percentage",
                            item.get("probability", 0),
                        ),
                    })

            if top_rows:
                st.dataframe(
                    pd.DataFrame(top_rows),
                    width="stretch",
                    hide_index=True,
                )

    # DECISION ENGINE
    st.divider()
    st.markdown("### Decision Engine")

    decision_cols = st.columns(3, gap="medium")

    decision_cols[0].metric(
        "Recommended Pathway",
        display_value(
            decision.get("recommended_pathway")
            or decision.get("utilization")
        ),
    )

    decision_cols[1].metric(
        "Feasibility",
        display_value(decision.get("feasibility")),
    )

    decision_cols[2].metric(
        "Feasibility Score",
        f'{format_number(decision.get("feasibility_score"), 0)}/100',
    )

    if decision.get("reasoning"):
        st.markdown("**Decision Reasoning**")
        show_list(decision["reasoning"])

    scores = decision.get("scores")

    if isinstance(scores, dict) and scores:
        score_df = pd.DataFrame([
            {"Pathway": display_value(name), "Score": score}
            for name, score in scores.items()
        ])

        st.markdown("**Pathway Scores**")
        st.dataframe(
            score_df.sort_values("Score", ascending=False),
            width="stretch",
            hide_index=True,
        )

    if decision.get("alternative_pathways"):
        st.markdown("**Alternative Pathways**")
        show_list(decision["alternative_pathways"])

    # FINAL RECOMMENDATION
    st.divider()
    st.markdown("### Final Recommendation")

    recommendation_text = (
        recommendation.get("recommendation")
        or result.get("final_recommendation")
        or result.get("recommendation_text")
    )

    if isinstance(recommendation_text, dict):
        recommendation_text = (
            recommendation_text.get("recommendation")
            or recommendation_text.get("text")
            or json.dumps(recommendation_text, ensure_ascii=False)
        )

    if recommendation_text:
        st.success(display_value(recommendation_text))
    else:
        st.info("No recommendation text was saved for this analysis.")

    rec_cols = st.columns(2, gap="medium")

    with rec_cols[0]:
        st.markdown("**Expected Product**")
        display_paragraph(recommendation.get("expected_product"))

    with rec_cols[1]:
        st.markdown("**Recommendation Source**")
        st.write(display_value(recommendation.get("source")))

    if recommendation.get("process"):
        st.markdown("**Recommended Process**")
        show_list(recommendation["process"])

    if recommendation.get("moisture_advice"):
        st.markdown("**Moisture Advice**")
        display_paragraph(recommendation["moisture_advice"])

    if recommendation.get("precautions"):
        st.markdown("**Precautions**")
        show_list(recommendation["precautions"])

    if recommendation.get("possible_useful_output"):
        st.markdown("**Possible Useful Output**")
        display_paragraph(recommendation["possible_useful_output"])

    knowledge_used = recommendation.get("knowledge_used")

    if knowledge_used is not None:
        if isinstance(knowledge_used, str):
            knowledge_used = knowledge_used.strip().lower() in {
                "yes", "true", "1", "used",
            }

        st.caption(
            "Knowledge used by recommendation engine: "
            + ("Yes" if knowledge_used else "No")
        )

    # SHAP
    st.divider()
    st.markdown("### Explainable AI — SHAP")

    if shap.get("available"):
        shap_cols = st.columns(2, gap="medium")

        shap_cols[0].metric(
            "Explained Pathway",
            display_value(shap.get("predicted_pathway")),
        )

        shap_cols[1].metric(
            "Prediction Confidence",
            f'{format_number(shap.get("confidence_percentage"))}%',
        )

        features = shap.get("features", [])

        if isinstance(features, list) and features:
            feature_rows = []

            for feature in features:
                if isinstance(feature, dict):
                    feature_rows.append({
                        "Feature": display_value(feature.get("feature")),
                        "Input Value": display_value(feature.get("value")),
                        "SHAP Impact": feature.get("impact", 0),
                        "Direction": display_value(feature.get("direction")),
                        "Explanation": display_value(
                            feature.get("description")
                        ),
                    })

            if feature_rows:
                shap_df = pd.DataFrame(feature_rows)

                st.dataframe(
                    shap_df,
                    width="stretch",
                    hide_index=True,
                )

                numeric_shap = pd.to_numeric(
                    shap_df["SHAP Impact"],
                    errors="coerce",
                )

                chart_df = pd.DataFrame({
                    "Feature": shap_df["Feature"],
                    "Impact": numeric_shap,
                }).dropna()

                if not chart_df.empty:
                    st.markdown("**Feature Impact Chart**")
                    st.bar_chart(chart_df.set_index("Feature"))

        if shap.get("explanation"):
            st.markdown("**SHAP Explanation**")
            display_paragraph(shap["explanation"])

    else:
        st.info("SHAP explanation is not available for this analysis.")

    # ECONOMIC AND ENVIRONMENTAL IMPACT
    st.divider()
    st.markdown("### Economic & Environmental Impact")

    base_impact = quantitative.get("base_impact", {})
    metrics = quantitative.get("quantitative_metrics", {})
    breakdown = quantitative.get("arii_breakdown", {})

    if not isinstance(base_impact, dict):
        base_impact = {}

    if not isinstance(metrics, dict):
        metrics = {}

    if not isinstance(breakdown, dict):
        breakdown = {}

    def impact_value(key):
        value = impact.get(key)

        if value is None:
            value = base_impact.get(key)

        return value

    impact_cols = st.columns(4, gap="medium")

    impact_cols[0].metric(
        "Estimated Value",
        format_currency(impact_value("estimated_value")),
    )

    impact_cols[1].metric(
        "Estimated Cost",
        format_currency(impact_value("estimated_cost")),
    )

    impact_cols[2].metric(
        "Net Profit",
        format_currency(impact_value("net_profit")),
    )

    impact_cols[3].metric(
        "CO₂ Reduction",
        f'{format_number(impact_value("co2_reduction"))} kg',
    )

    extra_cols = st.columns(3, gap="medium")

    extra_cols[0].metric(
        "Rate per KG",
        format_currency(impact_value("rate_per_kg")),
    )

    extra_cols[1].metric(
        "Useful Output",
        f'{format_number(metrics.get("useful_output_kg"))} kg',
    )

    extra_cols[2].metric(
        "Utilization Efficiency",
        f'{format_number(metrics.get("utilization_efficiency"))}%',
    )

    trees = impact_value("trees_equivalent")

    if trees is not None:
        st.caption(f"Trees Equivalent: {format_number(trees)}")

    # ARII
    arii = quantitative.get("arii")

    if arii is not None:
        try:
            arii_number = float(arii)

            st.divider()
            st.markdown("### ARII Impact Score")

            arii_cols = st.columns(2, gap="medium")

            arii_cols[0].metric(
                "ARII Score",
                f"{arii_number:.2f}/100",
            )

            arii_cols[1].metric(
                "Impact Category",
                display_value(quantitative.get("arii_category")),
            )

            st.progress(max(0.0, min(1.0, arii_number / 100)))

            if breakdown:
                breakdown_df = pd.DataFrame([
                    {
                        "Component": str(name).replace("_", " ").title(),
                        "Score": score,
                    }
                    for name, score in breakdown.items()
                ])

                st.dataframe(
                    breakdown_df,
                    width="stretch",
                    hide_index=True,
                )

        except (TypeError, ValueError):
            st.caption("ARII score is not available in numeric format.")

    # KNOWLEDGE BASE
    if knowledge:
        st.divider()
        st.markdown("### Knowledge Base")

        if knowledge.get("success"):
            st.success("Knowledge retrieval completed successfully.")

            if knowledge.get("context"):
                st.markdown("**Retrieved Knowledge**")
                display_paragraph(knowledge["context"])

            if knowledge.get("results"):
                st.markdown("**Knowledge Results**")
                show_list(knowledge["results"])

        else:
            st.info("Knowledge-base retrieval was unavailable.")

            if knowledge.get("error"):
                st.caption(
                    "Details: " + display_value(knowledge["error"])
                )


# =========================================================
# PAGE HEADER
# =========================================================
render_page_header(
    "Analysis History",
    "Review your previous crop residue analyses, "
    "recommendations, and environmental impact.",
)

refresh_spacer, refresh_column = st.columns(
    [8, 1.3],
    gap="medium",
    vertical_alignment="center",
)

with refresh_column:
    if st.button("Refresh", width="stretch"):
        st.rerun()


# =========================================================
# FETCH SAVED HISTORY
# =========================================================
try:
    with spinner("Loading your saved analyses..."):
        response = get_history(
            HISTORY_URL,
            headers=get_auth_headers(),
            timeout=30,
        )

    if response.status_code == 401:
        handle_unauthorized()

    response.raise_for_status()
    records = get_records(response.json())

except requests.exceptions.ConnectionError:
    st.error(
        "Backend se connection nahi ho raha. "
        "Pehle FastAPI server start karo."
    )

    st.code(
        r".\.venv\Scripts\python.exe -m uvicorn backend.app:app "
        "--reload --host 127.0.0.1 --port 8000",
        language="powershell",
    )
    st.stop()

except requests.exceptions.Timeout:
    st.error("History API ka response bahut late aa raha hai.")
    st.stop()

except requests.exceptions.HTTPError as exc:
    st.error(f"History API error: {exc}")
    st.stop()

except (requests.exceptions.RequestException, ValueError) as exc:
    st.error(f"History load nahi ho saki: {exc}")
    st.stop()


# =========================================================
# PREPARE DATA
# =========================================================
rows = [
    normalize_record(record)
    for record in records
    if isinstance(record, dict)
]

df = pd.DataFrame(rows)

if df.empty:
    st.info(
        "Abhi koi saved analysis nahi mili. "
        "New Analysis page par jaakar pehli analysis run karo."
    )

    if st.button("Create New Analysis", type="primary"):
        st.switch_page("pages/2_New_Analysis.py")

    st.stop()



# =========================================================
# FILTERS - CONSISTENT CARD COLORS
# =========================================================

st.divider()

st.markdown(
    """
    <div class="filter-header">
        <div class="filter-header-title">
            Filter Analyses
        </div>
        <div class="filter-header-subtitle">
            Use the filters below to find a specific saved analysis.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

filter1, filter2, filter3 = st.columns(3, gap="medium")

crop_options = ["All Crops"] + sorted(
    df["Crop"].dropna().astype(str).unique().tolist()
)

recommendation_options = ["All"] + sorted(
    df["Recommendation"].dropna().astype(str).unique().tolist()
)

with filter1:
    st.markdown(
        """
        <div class="filter-card">
            <div class="filter-card-label">Crop Type</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_crop = st.selectbox(
        "Crop Type",
        crop_options,
        key="history_crop_filter",
        label_visibility="collapsed",
    )

with filter2:
    st.markdown(
        """
        <div class="filter-card">
            <div class="filter-card-label">Date Range</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_date = st.selectbox(
        "Date Range",
        ["All Time", "Past Week", "Past Month"],
        key="history_date_filter",
        label_visibility="collapsed",
    )

with filter3:
    st.markdown(
        """
        <div class="filter-card">
            <div class="filter-card-label">Recommended Pathway</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_recommendation = st.selectbox(
        "Recommended Pathway",
        recommendation_options,
        key="history_pathway_filter",
        label_visibility="collapsed",
    )

# =========================================================
# APPLY FILTERS
# =========================================================
filtered = df.copy()

if selected_crop != "All Crops":
    filtered = filtered[
        filtered["Crop"] == selected_crop
    ]

if selected_recommendation != "All":
    filtered = filtered[
        filtered["Recommendation"] == selected_recommendation
    ]

now = pd.Timestamp.now()

if selected_date == "Past Week":
    filtered = filtered[
        filtered["_date"].notna()
        & (filtered["_date"] >= now - pd.Timedelta(days=7))
    ]
elif selected_date == "Past Month":
    filtered = filtered[
        filtered["_date"].notna()
        & (filtered["_date"] >= now - pd.Timedelta(days=30))
    ]

# =========================================================
# HISTORY OVERVIEW
# =========================================================
st.divider()
st.markdown("## History Overview")
st.caption("Summary of your saved analysis activity.")

total_quantity_kg = pd.to_numeric(
    df["_quantity_kg"],
    errors="coerce",
).fillna(0).sum()

crop_type_count = (
    df["Crop"].replace("Not available", pd.NA).nunique()
)

summary1, summary2, summary3, summary4 = st.columns(
    4,
    gap="medium",
)

with summary1:
    st.metric("Total Analyses", f"{len(df):,}")

with summary2:
    st.metric("Matching Results", f"{len(filtered):,}")

with summary3:
    quantity_label = (
        f"{total_quantity_kg / 1000:,.2f} tonnes"
        if total_quantity_kg >= 1000
        else f"{total_quantity_kg:,.0f} kg"
    )
    st.metric("Total Residue", quantity_label)

with summary4:
    st.metric("Crop Types", f"{crop_type_count:,}")


# =========================================================
# SAVED ANALYSES TABLE
# =========================================================
st.divider()
st.markdown("## Saved Analyses")
st.caption(
    "Select an analysis from the table to view its complete "
    "prediction, recommendation, and impact details."
)

if filtered.empty:
    st.warning("Selected filters ke liye koi analysis nahi mili.")
    st.stop()

filtered = filtered.sort_values(
    "_date",
    ascending=False,
    na_position="last",
).copy()

# Keep IDs as plain text. Do not add a # prefix.
filtered["Analysis ID"] = filtered["Analysis ID"].astype(str)

table_df = filtered[
    [
        "Analysis ID",
        "Date",
        "Crop",
        "Residue",
        "Quantity",
        "Prediction",
        "Recommendation",
        "Confidence",
        "Estimated Value",
    ]
].rename(
    columns={
        "Analysis ID": "ID",
        "Crop": "Crop",
        "Residue": "Residue Type",
        "Quantity": "Quantity",
        "Prediction": "AI Prediction",
        "Recommendation": "Recommended Pathway",
        "Confidence": "Confidence",
        "Estimated Value": "Estimated Value",
    }
)

# Highlight key information in the saved analyses table.
def style_history_table(data):
    styled = data.style

    styled = styled.set_properties(
        **{
            "background-color": "#FFFFFF",
            "color": "#24372C",
            "border-color": "#E1E8E3",
            "padding": "10px",
        }
    )

    if "ID" in data.columns:
        styled = styled.set_properties(
            subset=["ID"],
            **{
                "color": "#14532D",
                "font-weight": "700",
            },
        )

    for column in ("AI Prediction", "Recommended Pathway"):
        if column in data.columns:
            styled = styled.set_properties(
                subset=[column],
                **{
                    "background-color": "#E8F5ED",
                    "color": "#14532D",
                    "font-weight": "700",
                },
            )

    if "Quantity" in data.columns:
        styled = styled.set_properties(
            subset=["Quantity"],
            **{
                "font-weight": "600",
                "color": "#334C3D",
            },
        )

    return styled


st.dataframe(
    style_history_table(table_df),
    width="stretch",
    hide_index=True,
    height=min(480, 44 * (len(table_df) + 1)),
)

st.caption(f"Showing {len(filtered)} saved analysis record(s).")

# Select an analysis using its ID. IDs have no # sign.
id_options = filtered["Analysis ID"].tolist()

saved_selected_id = str(
    st.session_state.get("history_selected_id", "")
)

if saved_selected_id not in id_options:
    saved_selected_id = id_options[0]

selected_index = id_options.index(saved_selected_id)

select_col, view_col = st.columns([3, 1], gap="medium")

with select_col:
    selected_id = st.selectbox(
        "Select Analysis ID",
        options=id_options,
        index=selected_index,
        format_func=lambda value: str(value),
        key="history_table_selected_id",
    )

with view_col:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

    if st.button(
        "View Analysis Details",
        type="primary",
        width="stretch",
        key="view_selected_history",
    ):
        st.session_state["history_selected_id"] = str(selected_id)
        st.rerun()

# Use the current selection even on the first page render.
st.session_state["history_selected_id"] = str(selected_id)

selected_rows = filtered[
    filtered["Analysis ID"].astype(str) == str(selected_id)
]

if selected_rows.empty:
    st.info("Please select a saved analysis.")
    st.stop()

selected_row = selected_rows.iloc[0]
result = selected_row["_result"]
raw_record = selected_row["_raw"]

analysis_id = raw_record.get(
    "id",
    raw_record.get("analysis_id", selected_id),
)


# =========================================================
# SELECTED ANALYSIS SUMMARY
# =========================================================
st.divider()
st.markdown("## Selected Analysis")

st.markdown(
    f"""
    <div class="history-selected">
        <div class="history-selected-title">
            {selected_row["Crop"]}
        </div>
        <div class="history-selected-meta">
            Analysis ID: {selected_id} · {selected_row["Date"]}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

sum1, sum2, sum3, sum4 = st.columns(4, gap="medium")

sum1.metric("Residue Type", selected_row["Residue"])
sum2.metric("Quantity", selected_row["Quantity"])
sum3.metric("AI Prediction", selected_row["Prediction"])
sum4.metric("Recommended Pathway", selected_row["Recommendation"])


# =========================================================
# COMPLETE ANALYSIS DETAILS
# =========================================================
st.markdown("## Complete Analysis Details")
st.caption(
    f"Detailed report for analysis {selected_id}. "
    "Expand the section below to view all saved details."
)

with st.expander("View Complete Saved Analysis", expanded=True):
    display_analysis_details(result)


# =========================================================
# OPEN / DELETE ACTIONS
# =========================================================
st.divider()
st.markdown("## Manage This Analysis")

action_col1, action_col2 = st.columns(2, gap="medium")

with action_col1:
    if st.button(
        "Open Analysis Result",
        type="primary",
        width="stretch",
        key=f"open_analysis_{analysis_id}",
    ):
        st.session_state["analysis_id"] = analysis_id

        st.session_state["analysis_response"] = {
            "success": True,
            "analysis_id": analysis_id,
            "result": result,
        }

        st.session_state["analysis_result"] = result
        st.switch_page(RESULT_PAGE)

with action_col2:
    confirm_delete = confirm_action(
        "I confirm that I want to delete this analysis",
        key=f"confirm_delete_{analysis_id}",
    )

    if st.button(
        "Delete Analysis",
        type="secondary",
        width="stretch",
        disabled=not confirm_delete,
        key=f"delete_analysis_{analysis_id}",
    ):
        delete_url = f"{HISTORY_URL}/{analysis_id}"

        try:
            with spinner("Deleting analysis..."):
                delete_response = delete_analysis(
                    delete_url,
                    headers=get_auth_headers(),
                    timeout=30,
                )

            if delete_response.status_code == 401:
                handle_unauthorized()

            elif delete_response.status_code == 404:
                st.error(
                    "Analysis not found, or you do not have "
                    "permission to delete it."
                )

            else:
                delete_response.raise_for_status()
                st.success("Analysis deleted successfully.")

                if str(
                    st.session_state.get("analysis_id", "")
                ) == str(analysis_id):
                    st.session_state.pop("analysis_id", None)
                    st.session_state.pop("analysis_response", None)
                    st.session_state.pop("analysis_result", None)

                st.session_state.pop("history_selected_id", None)
                st.session_state.pop("history_table_selected_id", None)
                st.rerun()

        except requests.exceptions.ConnectionError:
            st.error("Backend se connection nahi ho raha.")

        except requests.exceptions.Timeout:
            st.error("Delete request timed out. Please try again.")

        except requests.exceptions.HTTPError as exc:
            st.error(f"Analysis delete nahi ho saki: {exc}")

        except requests.exceptions.RequestException as exc:
            st.error(f"Request failed: {exc}")


# =========================================================
# FOOTER
# =========================================================
st.divider()
st.caption(
    "CropValor · Turning Farm Waste into a Greener Tomorrow"
)
