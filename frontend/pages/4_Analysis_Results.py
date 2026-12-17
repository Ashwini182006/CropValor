import json
import re
import requests
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

import pandas as pd
import plotly.express as px
import streamlit as st

from branding import PAGE_ICON

from responsive_layout import apply_responsive_layout
from components.charts import render_chart
from components.header import render_page_header
from components.result_card import render_result
from config import API_BASE_URL
from auth_guard import require_login
from services.dashboard_service import extract_analyses, get_analyses

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Analysis Result - CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_responsive_layout()
require_login("pages/4_Analysis_Results.py")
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

GREEN = "#14532D"
LIGHT_GREEN = "#8FBC9B"
DARK_GREEN = "#14532D"
PALE_GREEN = "#F0F7F2"
BORDER_GREEN = "#C8E3D0"


# =========================================================
# 2. GLOBAL STYLING
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: Inter, sans-serif;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: #FFFFFF;
    }

    [data-testid="stMainBlockContainer"] {
        padding-top: 0.75rem !important;
    }

    [data-testid="stSidebar"] {
        background: #14532D;
    }

    [data-testid="stSidebar"] * {
        color: #E2E8F0;
    }

    .section-title {
        color: #14532D;
        font-size: 21px;
        font-weight: 800;
        margin: 12px 0 14px 0;
    }

    .important-heading {
        color: #14532D;
        font-size: 23px;
        font-weight: 800;
        margin-top: 18px;
        margin-bottom: 12px;
    }

    .impact-disclaimer {
        color: #334155 !important;
        background: #F0F7F2;
        border-left: 5px solid #14532D;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 14px;
        font-weight: 500;
        line-height: 1.7;
        margin: 8px 0 16px 0;
    }

    [data-testid="stMetric"] {
        background: #F0F7F2;
        border: 1px solid #C8E3D0;
        border-radius: 12px;
        padding: 14px;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #F0F7F2;
        border-color: #C8E3D0;
        border-radius: 12px;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 9px;
        font-weight: 700;
    }

    div.stButton > button[kind="primary"] {
        background: #14532D;
        border-color: #14532D;
        color: #FFFFFF;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #14532D;
        border-color: #14532D;
        color: #FFFFFF;
    }

    .empty-state {
        position: relative;
        display: flex;
        align-items: center;
        gap: 20px;
        box-sizing: border-box;
        width: 100%;
        margin: 0 0 12px 0;
        padding: 12px 22px;
        overflow: hidden;
        border: 1px solid #DCE9DF;
        border-radius: 18px;
        background: linear-gradient(110deg, #FFFFFF 45%, #F1F8F3 100%);
        box-shadow: 0 10px 28px rgba(22, 78, 50, 0.06);
    }

    .empty-state:after {
        position: absolute;
        top: -70px;
        right: 4%;
        width: 190px;
        height: 190px;
        border: 1px solid rgba(35, 103, 71, 0.08);
        border-radius: 50%;
        box-shadow: 0 0 0 22px rgba(35, 103, 71, 0.025),
                    0 0 0 48px rgba(35, 103, 71, 0.018);
        content: "";
        pointer-events: none;
    }

    .empty-state-icon {
        display: inline-flex;
        flex: 0 0 42px;
        align-items: center;
        justify-content: center;
        width: 42px;
        height: 42px;
        border-radius: 13px;
        background: #EAF5ED;
        color: #14532D;
        font-size: 22px;
    }

    .empty-state-content {
        position: relative;
        z-index: 1;
    }

    .empty-state-eyebrow {
        margin-bottom: 4px;
        color: #14532D;
        font-size: 9px;
        font-weight: 800;
        letter-spacing: 1.4px;
        text-transform: uppercase;
    }

    .empty-state h1 {
        margin: 0 0 4px 0;
        color: #14532D;
        font-size: clamp(21px, 2vw, 25px);
        font-weight: 800;
        letter-spacing: -0.8px;
        line-height: 1.2;
    }

    .empty-state-copy {
        max-width: 760px;
        margin: 0;
        color: #5C6F63;
        font-size: 13px;
        line-height: 1.45;
    }

    @media (max-width: 640px) {
        .empty-state {
            align-items: flex-start;
            gap: 14px;
            margin-top: 0;
            padding: 12px;
            border-radius: 14px;
        }

        .empty-state-icon {
            flex-basis: 38px;
            width: 38px;
            height: 38px;
            border-radius: 11px;
            font-size: 20px;
        }

        .empty-state h1 {
            font-size: 19px;
        }

        .empty-state-copy {
            font-size: 12px;
        }
    }

    div.stDownloadButton > button[kind="primary"] {
        background: #14532D;
        border-color: #14532D;
        color: #FFFFFF;
        white-space: nowrap;
    }

    div.stDownloadButton > button[kind="primary"]:hover {
        background: #14532D;
        border-color: #14532D;
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 4. HELPER FUNCTIONS
# =========================================================
def as_dict(value):
    return value if isinstance(value, dict) else {}


def as_list(value):
    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    if value is None:
        return []
    return [value]


def first_value(mapping, *keys, default=None):
    mapping = as_dict(mapping)

    for key in keys:
        value = mapping.get(key)
        if value is not None and value != "":
            return value

    return default


def number(value, default=0.0):
    try:
        if isinstance(value, str):
            value = (
                value.replace("₹", "")
                .replace(",", "")
                .replace("%", "")
                .strip()
            )

        return float(value)

    except (TypeError, ValueError):
        return default


def fmt_num(value, digits=2):
    if value is None or value == "":
        return "N/A"

    return f"{number(value):,.{digits}f}"


def fmt_money(value):
    if value is None or value == "":
        return "N/A"

    return f"₹{fmt_num(value, 2)}"


def clean_text(value, fallback="Not available"):
    if value is None or value == "":
        return fallback

    if isinstance(value, (dict, list, tuple)):
        return json.dumps(
            value,
            ensure_ascii=False,
            indent=2,
            default=str,
        )

    return str(value)


def normalize_step(step):
    text = clean_text(step).strip()

    for _ in range(3):
        updated = re.sub(
            r"^\s*(?:step\s*)?\d+\s*[:.)-]\s*",
            "",
            text,
            flags=re.IGNORECASE,
        )

        if updated == text:
            break

        text = updated

    return text.strip()


def display_dict_table(data, label="Details"):
    data = as_dict(data)

    if not data:
        st.info(f"{label} data is not available.")
        return

    rows = []

    for key, value in data.items():
        if isinstance(value, (dict, list, tuple)):
            value = json.dumps(
                value,
                ensure_ascii=False,
                default=str,
            )

        rows.append({
            "Detail": str(key).replace("_", " ").title(),
            "Value": str(value),
        })

    st.dataframe(
        pd.DataFrame(rows),
        width="stretch",
        hide_index=True,
    )


def green_chart_layout(fig, height=350):
    fig.update_layout(
        height=height,
        plot_bgcolor="#F5FAF6",
        paper_bgcolor="#FFFFFF",
        font=dict(color=DARK_GREEN),
        margin=dict(l=20, r=45, t=65, b=30),
    )

    return fig


# =========================================================
# 5. PDF REPORT TEXT
# =========================================================
def make_report_text(analysis_id, result):
    inp = as_dict(result.get("input"))
    pred = as_dict(result.get("prediction"))
    decision = as_dict(result.get("decision"))
    decision_details = as_dict(decision.get("decision_result"))
    rec = as_dict(result.get("recommendation"))
    impact = as_dict(result.get("impact"))
    qimpact = as_dict(result.get("quantitative_impact"))
    base_impact = as_dict(qimpact.get("base_impact"))
    shap = as_dict(result.get("shap"))
    knowledge = as_dict(result.get("knowledge"))

    for key in (
        "estimated_value",
        "estimated_cost",
        "net_profit",
        "rate_per_kg",
        "co2_reduction",
        "trees_equivalent",
    ):
        if impact.get(key) in (None, "") and base_impact.get(key) is not None:
            impact[key] = base_impact[key]

    pathway = first_value(
        decision,
        "recommended_pathway",
        "utilization",
        "utilization_pathway",
        "selected_pathway",
        default=None,
    )

    if pathway is None:
        pathway = first_value(
            decision_details,
            "recommended_pathway",
            "utilization",
            "utilization_pathway",
            "selected_pathway",
            default=None,
        )

    if pathway is None:
        pathway = first_value(
            rec,
            "pathway",
            "recommended_pathway",
            default=first_value(
                pred,
                "pathway",
                "predicted_pathway",
                default="Not available",
            ),
        )

    predicted_pathway = first_value(
        pred, "pathway", "predicted_pathway", default=pathway
    )
    confidence = first_value(pred, "confidence_percentage", default=None)
    if confidence is None:
        confidence_value = first_value(pred, "confidence", default=None)
        confidence = number(confidence_value) * 100 if confidence_value is not None and number(confidence_value) <= 1 else confidence_value

    arii_score = first_value(qimpact, "arii", default=None)
    arii_category = first_value(qimpact, "arii_category", default="Not available")
    arii_breakdown = as_dict(qimpact.get("arii_breakdown"))

    feasibility = first_value(
        decision,
        "feasibility",
        "decision_level",
        default=first_value(decision_details, "feasibility", default="Not available"),
    )
    feasibility_score = first_value(
        decision,
        "feasibility_score",
        "score",
        default=first_value(decision_details, "feasibility_score", default=None),
    )

    lines = [
        "ANALYSIS SUMMARY",
        f"AI suggested use: {predicted_pathway}",
        f"Recommended use: {pathway}",
        f"AI confidence: {fmt_num(confidence, 2)}%" if confidence is not None else "AI confidence: Not available",
        f"Overall impact score (ARII): {fmt_num(arii_score, 2)} / 100" if arii_score is not None else "Overall impact score (ARII): Not available",
        "",
        "IMPORTANT NOTE",
        "Predictions and financial/environmental figures are estimates, not guarantees. Actual outcomes depend on local prices, transport, processing conditions, equipment and resources. The AI confidence percentage does not guarantee real-world success.",
        "",
        "1. YOUR FARM DETAILS",
    ]

    farm_items = [
        ("Crop", first_value(inp, "crop", "crop_type", default="Not specified")),
        ("Residue type", first_value(inp, "residue_type", default="Not specified")),
        ("Quantity", f"{fmt_num(first_value(inp, 'quantity_kg', 'quantity'), 2)} kg"),
        ("Moisture", f"{fmt_num(first_value(inp, 'moisture_pct', 'moisture'), 2)}%"),
        ("Location", first_value(inp, "location", default="Not specified")),
        ("Storage available", first_value(inp, "storage_available", default="Not specified")),
        ("Transport available", first_value(inp, "transport_available", default="Not specified")),
        ("Equipment available", first_value(inp, "equipment_available", default="Not specified")),
        ("Available budget", fmt_money(first_value(inp, "budget_inr", "budget"))),
        ("Distance to processing facility", f"{fmt_num(first_value(inp, 'distance_km', 'distance'), 2)} km"),
        ("Disposal method", first_value(inp, "disposal_method", default="Not specified")),
    ]

    for label, value in farm_items:
        lines.append(f"{label}: {value}")

    lines.extend([
        "",
        "2. AI PREDICTION AND POSSIBLE USES",
        f"AI suggested use: {predicted_pathway}",
        f"AI confidence: {fmt_num(confidence, 2)}%" if confidence is not None else "AI confidence: Not available",
    ])

    probabilities = as_dict(pred.get("probabilities"))
    top_predictions = []
    for label, value in probabilities.items():
        probability = number(value)
        percentage = probability * 100 if 0 <= probability <= 1 else probability
        top_predictions.append((str(label), percentage))

    top_predictions.sort(key=lambda pair: pair[1], reverse=True)
    if top_predictions:
        lines.append("Most likely uses:")
        for label, percentage in top_predictions[:3]:
            lines.append(f"- {label}: {percentage:.2f}% likelihood according to the model")

    lines.extend([
        "",
        "3. RECOMMENDED USE AND OTHER OPTIONS",
        f"Recommended use: {pathway}",
        f"Feasibility: {feasibility}",
    ])
    if feasibility_score is not None:
        lines.append(f"Feasibility score: {fmt_num(feasibility_score, 1)} / 100")

    reasoning = as_list(first_value(
        decision,
        "reasoning",
        default=first_value(decision_details, "reasoning", default=[]),
    ))
    if reasoning:
        lines.append("Why this pathway was recommended:")
        for item in reasoning:
            lines.append(f"- {clean_text(item)}")

    alternatives = as_list(first_value(
        decision,
        "alternative_pathways",
        "alternatives",
        default=first_value(
            decision_details,
            "alternative_pathways",
            "alternatives",
            default=[],
        ),
    ))
    if alternatives:
        lines.append("Other options to consider: " + ", ".join(str(item) for item in alternatives))

    lines.extend([
        "",
        "4. RECOMMENDATION AND STEPS TO FOLLOW",
    ])
    recommendation_text = first_value(
        rec, "recommendation", "summary", "message", default=None
    )
    if recommendation_text:
        lines.append(clean_text(recommendation_text))

    process = as_list(rec.get("process"))
    if process:
        lines.append("Recommended process:")
        for index, step in enumerate(process, start=1):
            lines.append(f"Step {index}. {normalize_step(step)}")

    for label, key in [
        ("Moisture advice", "moisture_advice"),
        ("Expected product", "expected_product"),
        ("Possible useful output", "possible_useful_output"),
    ]:
        value = rec.get(key)
        if value not in (None, ""):
            lines.append(f"{label}: {clean_text(value)}")

    precautions = as_list(rec.get("precautions"))
    if precautions:
        lines.append("Precautions:")
        for item in precautions:
            lines.append(f"- {clean_text(item)}")

    lines.extend([
        "",
        "5. ESTIMATED MONEY AND ENVIRONMENTAL BENEFITS",
        f"Estimated value: {fmt_money(impact.get('estimated_value'))}",
        f"Estimated cost: {fmt_money(impact.get('estimated_cost'))}",
        f"Estimated net profit: {fmt_money(impact.get('net_profit'))}",
        f"Estimated value per kg: {fmt_money(impact.get('rate_per_kg'))}",
    ])
    if impact.get("co2_reduction") not in (None, ""):
        lines.append(f"Estimated CO2 reduction: {fmt_num(impact.get('co2_reduction'), 2)} kg")
    if impact.get("trees_equivalent") not in (None, ""):
        lines.append(f"Equivalent tree benefit: {fmt_num(impact.get('trees_equivalent'), 1)}")

    lines.extend([
        "",
        "6. OVERALL FARM-RESIDUE IMPACT SCORE (ARII)",
        f"Overall impact score (ARII): {fmt_num(arii_score, 2)} / 100" if arii_score is not None else "Overall impact score (ARII): Not available",
        f"ARII category: {arii_category}",
        "The ARII score summarizes this residue assessment using the project's indicators. It is a guide, not a guarantee of practical or financial success.",
    ])

    metric_labels = {
        "useful_output_kg": "Estimated useful output",
        "utilization_efficiency": "Utilization efficiency",
        "economic_value": "Economic value component",
        "resource_feasibility": "Resource feasibility component",
        "environmental_benefit": "Environmental benefit component",
    }
    if arii_breakdown:
        lines.append("ARII component indicators:")
        for key, value in arii_breakdown.items():
            label = metric_labels.get(key, key.replace("_", " ").title())
            lines.append(f"- {label}: {fmt_num(value, 2)}")

    quantitative_metrics = as_dict(qimpact.get("quantitative_metrics"))
    for key, label in [
        ("useful_output_kg", "Estimated useful output"),
        ("utilization_efficiency", "Utilization efficiency"),
    ]:
        value = quantitative_metrics.get(key)
        if value not in (None, ""):
            unit = " kg" if key == "useful_output_kg" else "%"
            lines.append(f"{label}: {fmt_num(value, 2)}{unit}")

    lines.extend([
        "",
        "7. WHAT INFLUENCED THE AI RESULT",
    ])
    if shap.get("available") is False:
        lines.append("A feature-level explanation was not available for this analysis.")
        if shap.get("explanation"):
            lines.append(clean_text(shap.get("explanation")))
    else:
        explanation = shap.get("explanation")
        if explanation:
            lines.append(clean_text(explanation))

        shap_labels = {
            "moisture_pct": "Residue moisture",
            "moisture": "Residue moisture",
            "storage_available": "Storage availability",
            "distance_km": "Distance to processing facility",
            "equipment_available": "Equipment availability",
            "transport_available": "Transport availability",
            "quantity_kg": "Residue quantity",
            "crop_type": "Crop type",
            "crop": "Crop type",
            "budget_inr": "Available budget",
            "residue_type": "Residue type",
        }

        features = as_list(shap.get("features"))
        feature_rows = []
        for item in features:
            if not isinstance(item, dict):
                continue
            feature = str(item.get("feature", "Unknown feature"))
            direction = str(item.get("direction", "neutral")).lower()
            impact_value = number(item.get("impact"), 0.0)
            if direction == "positive":
                meaning = "Supported the selected pathway."
                effect = "Positive - supports this pathway"
            elif direction == "negative":
                meaning = "Reduced support for the selected pathway."
                effect = "Negative - reduced support"
            else:
                meaning = "Had little influence on this prediction."
                effect = "Neutral - little influence"
            feature_rows.append((
                shap_labels.get(feature, feature.replace("_", " ").title()),
                clean_text(item.get("value")),
                impact_value,
                effect,
                meaning,
            ))

        feature_rows.sort(key=lambda row: abs(row[2]), reverse=True)
        if feature_rows:
            lines.append("Positive means the factor supported the selected pathway; negative means it reduced support; neutral means it had little influence.")
            lines.append("The impact value is a relative model value, not a percentage, money amount, or probability. A larger absolute value indicates stronger influence compared with the other factors listed.")
            for label, value, impact_value, effect, meaning in feature_rows:
                lines.append(f"{label} ({value}): Impact {impact_value:+.4f}. {effect}. {meaning}")

    lines.extend([
        "",
        "8. AGRICULTURAL KNOWLEDGE BASE",
    ])
    knowledge_results = as_list(knowledge.get("results"))
    if knowledge.get("success") and knowledge_results:
        lines.append(f"Relevant knowledge records retrieved: {len(knowledge_results)}")
        for index, item in enumerate(knowledge_results[:3], start=1):
            item = as_dict(item)
            metadata = as_dict(item.get("metadata"))
            text_value = first_value(item, "text", "knowledge", "content", default=None)
            if text_value is None:
                text_value = first_value(metadata, "text", "knowledge", "description", default=None)
            if text_value:
                lines.append(f"Reference {index}: {clean_text(text_value)}")
    else:
        lines.append("No reference records were retrieved for this analysis. The recommendation above is based on the available analysis result.")

    return "\n".join(lines)


# =========================================================
# 6. PDF GENERATOR
# =========================================================
def create_pdf_report(analysis_id, result):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="CropValor Detailed Farm Residue Analysis Report",
        author="CropValor",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "AgroTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=24,
        textColor=colors.HexColor(GREEN),
        alignment=TA_CENTER,
        spaceAfter=5,
    )

    subtitle_style = ParagraphStyle(
        "AgroSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor(DARK_GREEN),
        alignment=TA_CENTER,
        spaceAfter=12,
    )

    section_style = ParagraphStyle(
        "AgroSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor(GREEN),
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "AgroBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#26352B"),
        spaceAfter=3,
        wordWrap="CJK",
    )

    story = [
        Paragraph("CropValor", title_style),
        Paragraph("Detailed Farm Residue Analysis Report", subtitle_style),
        Paragraph(f"<b>Analysis ID:</b> {escape(str(analysis_id or 'N/A'))}", body_style),
        Paragraph(
            f"<b>Report generated:</b> {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            body_style,
        ),
        Spacer(1, 8),
    ]

    section_names = {
        "ANALYSIS SUMMARY",
        "IMPORTANT NOTE",
        "1. YOUR FARM DETAILS",
        "2. AI PREDICTION AND POSSIBLE USES",
        "3. RECOMMENDED USE AND OTHER OPTIONS",
        "4. RECOMMENDATION AND STEPS TO FOLLOW",
        "5. ESTIMATED MONEY AND ENVIRONMENTAL BENEFITS",
        "6. OVERALL FARM-RESIDUE IMPACT SCORE (ARII)",
        "7. WHAT INFLUENCED THE AI RESULT",
        "8. AGRICULTURAL KNOWLEDGE BASE",
    }

    for line in make_report_text(analysis_id, result).splitlines():
        line = line.strip()

        if not line:
            story.append(Spacer(1, 3))
            continue

        safe_line = (
            line.replace("₹", "INR ")
            .replace("CO₂", "CO2")
            .replace("–", "-")
            .replace("—", "-")
            .replace("•", "-")
        )
        safe_line = safe_line.encode("latin-1", errors="replace").decode("latin-1")

        if safe_line in section_names:
            story.append(Paragraph(escape(safe_line), section_style))
        elif safe_line.startswith("- "):
            story.append(Paragraph(escape(safe_line), body_style))
        elif safe_line.startswith("Step "):
            story.append(Paragraph(f"<b>{escape(safe_line.split('.', 1)[0] + '.')}</b>{escape(safe_line.split('.', 1)[1] if '.' in safe_line else '')}", body_style))
        else:
            story.append(Paragraph(escape(safe_line), body_style))

    def draw_footer(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor(BORDER_GREEN))
        canvas.line(
            18 * mm,
            14 * mm,
            A4[0] - 18 * mm,
            14 * mm,
        )
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#52665A"))
        canvas.drawString(
            18 * mm,
            9 * mm,
            "CropValor | Detailed Farm Residue Analysis Report",
        )
        canvas.drawRightString(
            A4[0] - 18 * mm,
            9 * mm,
            f"Page {document.page}",
        )
        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=draw_footer,
        onLaterPages=draw_footer,
    )

    buffer.seek(0)
    return buffer.getvalue()


# =========================================================
# 7. LOAD ANALYSIS RESULT
# =========================================================
raw_response = st.session_state.get("analysis_response")
analysis_id = st.session_state.get("analysis_id")
old_result = st.session_state.get("analysis_result")

result = {}

if isinstance(raw_response, dict):
    if isinstance(raw_response.get("result"), dict):
        result = raw_response["result"]
        analysis_id = raw_response.get("analysis_id", analysis_id)

    elif any(
        key in raw_response
        for key in ("input", "prediction", "knowledge", "recommendation")
    ):
        result = raw_response

if not result and isinstance(old_result, dict):
    if isinstance(old_result.get("result"), dict):
        result = old_result["result"]
        analysis_id = old_result.get("analysis_id", analysis_id)

    elif any(
        key in old_result
        for key in ("input", "prediction", "knowledge", "recommendation")
    ):
        result = old_result

if not result:
    analyses = []
    history_error = None
    access_token = st.session_state.get("access_token")

    try:
        history_response = get_analyses(
            API_BASE_URL,
            {"Authorization": f"Bearer {access_token}"},
        )
        history_response.raise_for_status()
        analyses = extract_analyses(history_response.json())
    except requests.exceptions.RequestException as error:
        history_error = str(error)
    except ValueError as error:
        history_error = f"Invalid history response: {error}"

    total_analyses = len(analyses)
    report_keys = (
        "report_generated",
        "report_id",
        "report_url",
        "pdf_url",
        "report_file",
    )
    reports_generated = sum(
        any(record.get(key) for key in report_keys)
        for record in analyses
        if isinstance(record, dict)
    )
    count_analyses = str(total_analyses) if history_error is None else "—"
    count_reports = str(reports_generated) if history_error is None else "—"
    empty_title = (
        "Unable to Load Analyses"
        if history_error
        else "No Analysis Yet"
        if total_analyses == 0
        else "No Analysis Selected"
    )
    empty_copy = (
        "Your analysis history could not be loaded. Please try again shortly."
        if history_error
        else "You haven't analyzed any agricultural residue yet.<br>"
        "Start your first analysis to see results and insights here."
        if total_analyses == 0
        else "Your saved analyses are ready to view.<br>"
        "Choose an analysis from your history to see its results."
    )

    if history_error:
        st.warning(f"Could not load analysis counts: {history_error}")

    st.markdown(
        """
        <style>
        html,
        body,
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        section.main,
        [data-testid="stMainBlockContainer"] {
            background: #FFFFFF !important;
        }

        [data-testid="stMainBlockContainer"] {
            width: 100% !important;
            max-width: none !important;
            padding: 1.4rem clamp(18px, 2vw, 30px) 1.5rem !important;
        }

        .results-page-heading {
            position: relative;
            display: flex;
            align-items: center;
            justify-content: space-between;
            min-height: 88px;
            margin: 0 0 16px;
        }

        .results-page-heading h1 {
            margin: 0;
            color: #14532D;
            font-size: clamp(36px, 4vw, 46px);
            font-weight: 800;
            letter-spacing: -1px;
            line-height: 1.08;
        }

        .results-page-heading p {
            margin: 4px 0 0;
            color: #60746A;
            font-size: 15px;
        }

        .results-page-section {
            margin-top: 3px;
            color: #3D6954;
            font-size: 14px;
            font-weight: 650;
        }

        .results-heading-decoration {
            color: #82B99A;
            font-size: 38px;
            opacity: 0.65;
        }

        .results-metrics {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 20px;
            margin: 0 0 22px;
        }

        .results-metric-card {
            display: flex;
            align-items: center;
            min-height: 92px;
            box-sizing: border-box;
            padding: 15px 18px;
            border: 1px solid #DCE8E0;
            border-radius: 11px;
            background: rgba(255, 255, 255, 0.78);
            box-shadow: 0 2px 8px rgba(31, 79, 57, 0.035);
        }

        .results-metric-icon {
            display: flex;
            align-items: center;
            justify-content: center;
            flex: 0 0 58px;
            width: 58px;
            height: 58px;
            margin-right: 16px;
            border-radius: 50%;
            background: #E7F3E9;
            color: #14532D;
        }

        .results-metric-icon svg {
            width: 31px;
            height: 31px;
        }

        .results-metric-label {
            color: #385D4B;
            font-size: 14px;
            font-weight: 600;
        }

        .results-metric-value {
            margin-top: 1px;
            color: #14532D;
            font-size: 30px;
            font-weight: 750;
            line-height: 1.1;
        }

        .results-metric-arrow {
            margin-left: auto;
            color: #66A77E;
            font-size: 25px;
        }

        .results-empty-card {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            box-sizing: border-box;
            width: 100%;
            min-height: 0;
            padding: 0;
            border: 0;
            border-radius: 0;
            background: transparent;
            text-align: center;
        }

        .st-key-results_empty_panel {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            box-sizing: border-box;
            width: 100%;
            min-height: 410px;
            margin-top: 0.25rem;
            padding: 24px 20px 22px;
            border: 1px solid #DCE6DF;
            border-radius: 12px;
            background: #FFFFFF;
            text-align: center;
        }

        .st-key-results_empty_panel [data-testid="stVerticalBlock"] {
            width: 100%;
            gap: 0.25rem;
        }

        .results-empty-illustration {
            width: min(210px, 45vw);
            height: 150px;
            margin-bottom: 4px;
        }

        .results-empty-card h2 {
            margin: 0;
            color: #245E47;
            font-size: 22px;
            font-weight: 700;
        }

        .results-empty-copy {
            margin: 8px 0 16px;
            color: #687B72;
            font-size: 14px;
            line-height: 1.55;
        }

        .st-key-results_empty_panel [data-testid="stButton"] {
            display: flex;
            justify-content: center;
            width: 100%;
            margin: 12px auto 0;
            position: relative;
            z-index: 1;
        }

        .st-key-results_empty_panel [data-testid="stButton"] button {
            width: min(100%, 320px);
            min-height: 48px;
            border: 0;
            border-radius: 9px;
            background: #176247;
            color: #FFFFFF;
            font-size: 14px;
            font-weight: 650;
            box-shadow: 0 4px 10px rgba(23, 98, 71, 0.16);
        }

        .st-key-results_empty_panel [data-testid="stButton"] button:hover {
            border-color: #124D38;
            background: #124D38;
            color: #FFFFFF;
        }

        .results-upload-hint {
            margin-top: 12px;
            margin-bottom: 0;
            color: #809088;
            font-size: 12px;
            text-align: center;
        }

        .results-page-footer {
            display: flex;
            align-items: center;
            gap: 9px;
            margin-top: 2px;
            color: #809088;
            font-size: 12px;
        }

        .results-page-footer span {
            color: #6E8A7A;
            font-size: 16px;
        }

        @media (max-width: 700px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1rem 0.85rem 1.25rem !important;
            }

            .results-metrics {
                grid-template-columns: 1fr;
                gap: 12px;
            }

            .results-empty-card {
                min-height: 0;
                padding: 0;
            }

            .st-key-results_empty_panel {
                min-height: 370px;
                padding: 22px 14px;
            }

            .results-empty-illustration {
                height: 120px;
            }

            .results-empty-copy {
                font-size: 13px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    render_page_header(
        "CropValor",
        "View and manage your agricultural residue analysis reports.",
        section_label="Analysis Results",
    )
    st.markdown(
        f"""
        <div class="results-metrics">
            <div class="results-metric-card">
                <div class="results-metric-icon" aria-hidden="true">
                    <svg viewBox="0 0 32 32" fill="none">
                        <path d="M9 3.5h9l7 7V27a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V5.5a2 2 0 0 1 2-2Z" stroke="currentColor" stroke-width="2"/>
                        <path d="M18 4v7h7M11 16h10M11 20h10M11 24h7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                </div>
                <div>
                    <div class="results-metric-label">Total Analyses</div>
                    <div class="results-metric-value">{count_analyses}</div>
                </div>
                <div class="results-metric-arrow" aria-hidden="true">›</div>
            </div>
            <div class="results-metric-card">
                <div class="results-metric-icon" aria-hidden="true">
                    <svg viewBox="0 0 32 32" fill="none">
                        <path d="M5 27h23M8 24V15h4v9M15 24V9h4v15M22 24V5h4v19" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </div>
                <div>
                    <div class="results-metric-label">Reports Generated</div>
                    <div class="results-metric-value">{count_reports}</div>
                </div>
                <div class="results-metric-arrow" aria-hidden="true">›</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="results_empty_panel"):
        st.markdown(
            f"""
            <div class="results-empty-card">
                <svg class="results-empty-illustration" viewBox="0 0 220 160" fill="none" aria-hidden="true">
                    <path d="M36 126c-9-28 4-67 38-79 32-12 48 13 76 4 18-6 34 9 37 31 4 28-16 47-43 48H57c-10 0-17-1-21-4Z" fill="#E9F5EA"/>
                    <path d="M54 100c-18-4-25-16-24-29 17 1 27 12 29 28M67 80c-3-18 6-30 20-36 5 16-1 29-17 38M162 108c13-9 24-8 34-1-9 12-20 14-34 5" fill="#78B889"/>
                    <path d="M66 48c-10-8-12-18-7-28 11 5 15 14 11 27M49 92c-12-8-15-18-10-29 13 5 18 15 14 29" fill="#A8D6A7"/>
                    <rect x="76" y="35" width="76" height="91" rx="9" fill="#FFFFFF" stroke="#9BC9A6" stroke-width="2"/>
                    <path d="M104 66c1-13 9-21 22-22-1 13-8 21-22 22Z" fill="#3E9564"/>
                    <path d="M109 66c-12-1-18-8-18-19 11 0 18 6 19 18Z" fill="#72B87F"/>
                    <path d="M109 67v10" stroke="#14532D" stroke-width="2" stroke-linecap="round"/>
                    <path d="M91 100v13M105 94v19M119 87v26" stroke="#78B889" stroke-width="7" stroke-linecap="round"/>
                    <path d="M89 119h47" stroke="#B7CBC0" stroke-width="3" stroke-linecap="round"/>
                    <circle cx="157" cy="91" r="21" fill="#FFFFFF" fill-opacity=".92" stroke="#14532D" stroke-width="5"/>
                    <path d="m172 107 18 20" stroke="#14532D" stroke-width="7" stroke-linecap="round"/>
                    <path d="M61 132h112" stroke="#D0E5D3" stroke-width="3" stroke-linecap="round"/>
                </svg>
                <h2>{empty_title}</h2>
                <div class="results-empty-copy">{empty_copy}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(
            "＋  Start New Analysis   →",
            type="primary",
            width="stretch",
        ):
            st.switch_page("pages/2_New_Analysis.py")
        st.markdown(
            '<div class="results-upload-hint">☁ &nbsp; Upload residue data or an image to get started.</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="results-page-footer"><span>ⓘ</span> Your analysis history and generated reports will appear here.</div>',
        unsafe_allow_html=True,
    )

    st.stop()


# =========================================================
# 8. EXTRACT RESULT DATA
# =========================================================
inp = as_dict(result.get("input"))
pred = as_dict(result.get("prediction"))
decision = as_dict(result.get("decision"))
recommendation = as_dict(result.get("recommendation"))
impact = as_dict(result.get("impact")).copy()
qimpact = as_dict(result.get("quantitative_impact"))
metrics = as_dict(qimpact.get("quantitative_metrics"))
arii_breakdown = as_dict(qimpact.get("arii_breakdown"))
shap = as_dict(result.get("shap"))
knowledge = as_dict(result.get("knowledge"))
base_impact = as_dict(qimpact.get("base_impact"))

for key in (
    "estimated_value",
    "estimated_cost",
    "net_profit",
    "rate_per_kg",
):
    if impact.get(key) in (None, "") and base_impact.get(key) is not None:
        impact[key] = base_impact[key]

prediction_pathway = first_value(
    pred,
    "pathway",
    "predicted_pathway",
    default="Not available",
)

prediction_confidence = first_value(
    pred,
    "confidence_percentage",
    default=None,
)

if prediction_confidence is None:
    prediction_confidence = number(pred.get("confidence")) * 100

decision_details = as_dict(decision.get("decision_result"))

final_pathway = first_value(
    decision,
    "recommended_pathway",
    "utilization",
    "utilization_pathway",
    "selected_pathway",
    default=None,
)

if final_pathway is None:
    final_pathway = first_value(
        decision_details,
        "recommended_pathway",
        "utilization",
        "utilization_pathway",
        "selected_pathway",
        default=None,
    )

if final_pathway is None:
    final_pathway = first_value(
        recommendation,
        "pathway",
        "recommended_pathway",
        default=prediction_pathway,
    )

feasibility_level = first_value(
    decision,
    "feasibility",
    "decision_level",
    default="Not available",
)

feasibility_score = first_value(
    decision,
    "feasibility_score",
    "score",
    "feasibility_percentage",
    default=None,
)

arii_score = first_value(qimpact, "arii", default=None)

arii_category = first_value(
    qimpact,
    "arii_category",
    default="Not available",
)


# =========================================================
# 9. PAGE HEADER
# =========================================================
render_page_header(
    "AI Analysis Result",
    "Complete analysis generated by the CropValor backend.",
)

if analysis_id is not None:
    st.caption(f"Analysis ID: {analysis_id}")


# =========================================================
# 10. OVERVIEW CARDS - 3 + 2 LAYOUT
# =========================================================
st.markdown("### Analysis Overview")

with st.container(border=True):
    st.markdown("**Model Prediction Overview**")

    cols1 = st.columns(3)

    cols1[0].metric(
        "ANN Prediction",
        clean_text(prediction_pathway),
    )

    cols1[1].metric(
        "Final Recommendation",
        clean_text(final_pathway),
    )

    cols1[2].metric(
        "ANN Confidence",
        f"{fmt_num(prediction_confidence, 2)}%",
    )

with st.container(border=True):
    st.markdown("**Feasibility & Impact Overview**")

    cols2 = st.columns(2)

    cols2[0].metric(
        "Feasibility",
        clean_text(feasibility_level),
    )

    cols2[1].metric(
        "ARII Score",
        f"{fmt_num(arii_score, 2)}/100"
        if arii_score is not None
        else "N/A",
    )


# =========================================================
# 11. FARMER INPUT DETAILS - TABLE IN BOX
# =========================================================
st.markdown(
    '<div class="section-title">1. Farmer Input Details</div>',
    unsafe_allow_html=True,
)

input_items = [
    ("Crop", first_value(inp, "crop", "crop_type", default="N/A")),
    ("Residue Type", first_value(inp, "residue_type", default="N/A")),
    ("Quantity", f"{fmt_num(inp.get('quantity_kg'), 2)} kg"),
    (
        "Moisture",
        f"{fmt_num(first_value(inp, 'moisture', 'moisture_pct'), 2)}%",
    ),
    ("Location", first_value(inp, "location", default="N/A")),
    ("Budget", fmt_money(inp.get("budget_inr"))),
    ("Distance", f"{fmt_num(inp.get('distance_km'), 2)} km"),
    ("Disposal Method", first_value(inp, "disposal_method", default="N/A")),
]

input_rows = [
    {
        "Farmer Input": label,
        "Details": clean_text(value),
    }
    for label, value in input_items
]

with st.container(border=True):
    st.subheader("Farmer & Residue Information")

    st.dataframe(
        pd.DataFrame(input_rows),
        width="stretch",
        hide_index=True,
        height=340,
        column_config={
            "Farmer Input": st.column_config.TextColumn(
                "Farmer Input",
                width="medium",
            ),
            "Details": st.column_config.TextColumn(
                "Details",
                width="large",
            ),
        },
    )

    with st.expander("Resource availability details"):
        resource_rows = [
            {
                "Resource": str(key).replace("_", " ").title(),
                "Availability": clean_text(value),
            }
            for key, value in {
                key: inp.get(key, "Not available")
                for key in (
                    "storage_available",
                    "transport_available",
                    "equipment_available",
                )
            }.items()
        ]

        st.dataframe(
            pd.DataFrame(resource_rows),
            width="stretch",
            hide_index=True,
        )


# =========================================================
# 12. ANN PREDICTION & PATHWAY PROBABILITIES
# =========================================================
st.markdown(
    '<div class="section-title">2. ANN Prediction & Pathway Probabilities</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    render_result("### ANN Predicted Pathway")
    st.subheader(clean_text(prediction_pathway))

    st.progress(
        max(0.0, min(1.0, number(prediction_confidence) / 100))
    )

    st.write(
        f"Model confidence: **{fmt_num(prediction_confidence, 2)}%**"
    )

    st.caption(
        "ANN prediction is the model's predicted class. The final pathway "
        "may differ after the rule-based Decision Engine evaluates feasibility."
    )

    probs = as_dict(pred.get("probabilities"))

    if probs:
        chart_data = []

        for name, value in probs.items():
            pct = number(value)

            if 0 <= pct <= 1:
                pct *= 100

            chart_data.append({
                "Pathway": str(name),
                "Probability (%)": pct,
            })

        chart_data.sort(
            key=lambda row: row["Probability (%)"],
            reverse=True,
        )

        probability_df = pd.DataFrame(chart_data)

        fig = px.bar(
            probability_df,
            x="Probability (%)",
            y="Pathway",
            orientation="h",
            color="Pathway",
            color_discrete_sequence=[GREEN, LIGHT_GREEN],
            text="Probability (%)",
            title="Pathway Probability Distribution",
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False,
        )

        green_chart_layout(
            fig,
            max(300, len(chart_data) * 65),
        )

        fig.update_layout(
            showlegend=False,
            xaxis_title="Probability (%)",
            yaxis_title="Utilization Pathway",
        )

        render_chart(fig, width="stretch")

    else:
        top_predictions = as_list(
            first_value(pred, "top_predictions", "top_3", default=[])
        )

        if top_predictions:
            st.dataframe(
                top_predictions,
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("Pathway probability data is not available.")


# =========================================================
# 13. DECISION ENGINE & ALTERNATIVES
# =========================================================
st.markdown(
    '<div class="section-title">3. Decision Engine & Alternatives</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    d1, d2, d3 = st.columns(3)

    d1.metric("Final Selected Pathway", clean_text(final_pathway))
    d2.metric("Decision Level", clean_text(feasibility_level))

    d3.metric(
        "Feasibility Score",
        f"{fmt_num(feasibility_score, 2)}/100"
        if feasibility_score is not None
        else "Not provided",
    )

    reasoning = first_value(
        decision,
        "reasoning",
        default=first_value(
            decision_details,
            "reasoning",
            default=[],
        ),
    )

    if reasoning:
        st.markdown(
            '<div class="important-heading">'
            'Why This Pathway Was Selected'
            '</div>',
            unsafe_allow_html=True,
        )

        for reason in as_list(reasoning):
            st.markdown(f"- {clean_text(reason)}")

    scores = as_dict(decision.get("scores"))

    if not scores:
        scores = as_dict(decision_details.get("scores"))

    if scores:
        st.markdown("### Pathway Score Comparison")

        score_rows = [
            {
                "Pathway": str(key),
                "Decision Score": number(value),
            }
            for key, value in scores.items()
        ]

        score_rows.sort(
            key=lambda row: row["Decision Score"],
            reverse=True,
        )

        score_df = pd.DataFrame(score_rows)

        fig = px.bar(
            score_df,
            x="Decision Score",
            y="Pathway",
            orientation="h",
            color="Pathway",
            color_discrete_sequence=[GREEN, LIGHT_GREEN],
            text="Decision Score",
            title="Pathway Score Comparison",
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
        )

        green_chart_layout(
            fig,
            max(280, len(score_rows) * 60),
        )

        fig.update_layout(showlegend=False)

        render_chart(fig, width="stretch")

        st.dataframe(
            score_df,
            width="stretch",
            hide_index=True,
        )

    else:
        st.info("Decision pathway scores were not returned by the backend.")

    alternatives = as_list(
        first_value(
            decision,
            "alternative_pathways",
            "alternatives",
            default=first_value(
                decision_details,
                "alternative_pathways",
                "alternatives",
                default=[],
            ),
        )
    )

    if alternatives:
        st.markdown("### Alternative Pathways")

        for item in alternatives:
            st.markdown(f"- {clean_text(item)}")


# =========================================================
# 14. AI RECOMMENDATION & PRACTICAL STEPS
# =========================================================
st.markdown(
    '<div class="section-title">4. AI Recommendation & Practical Steps</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    summary = first_value(
        recommendation,
        "recommendation",
        "summary",
        "message",
        default=None,
    )

    if summary:
        st.info(clean_text(summary))

    st.markdown("### Recommended Process")

    process = as_list(recommendation.get("process"))

    if process:
        for index, step in enumerate(process, start=1):
            st.markdown(f"**Step {index}.** {normalize_step(step)}")
    else:
        st.write("Process steps are not available.")

    st.divider()

    st.markdown("### Moisture Advice")
    st.write(clean_text(recommendation.get("moisture_advice")))

    st.divider()

    st.markdown("### Expected Product")
    st.success(clean_text(recommendation.get("expected_product")))

    st.markdown("### Possible Useful Output")
    st.write(clean_text(recommendation.get("possible_useful_output")))

    st.divider()

    st.markdown("### Precautions")

    precautions = as_list(recommendation.get("precautions"))

    if precautions:
        for item in precautions:
            st.markdown(f"- {clean_text(item)}")
    else:
        st.write("No precautions were returned by the backend.")

    source = first_value(
        recommendation,
        "source",
        default="Not available",
    )

    st.caption(f"Recommendation source: {clean_text(source)}")

    if "fallback" in str(source).lower():
        st.warning(
            "Ollama was unavailable for this run. The backend returned its "
            "built-in fallback recommendation."
        )


# =========================================================
# 15. ECONOMIC IMPACT
# =========================================================
st.markdown(
    '<div class="section-title">5. Economic Impact</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="impact-disclaimer">
        These figures are estimates based on available inputs and model
        assumptions. Actual prices and costs may vary.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):
    st.subheader("Estimated Economic Results")

    econ_cols = st.columns(4)

    econ_cols[0].metric(
        "Estimated Value",
        fmt_money(impact.get("estimated_value")),
    )

    econ_cols[1].metric(
        "Estimated Cost",
        fmt_money(impact.get("estimated_cost")),
    )

    econ_cols[2].metric(
        "Estimated Net Profit",
        fmt_money(impact.get("net_profit")),
    )

    econ_cols[3].metric(
        "Estimated Value per kg",
        fmt_money(impact.get("rate_per_kg")),
    )


# =========================================================
# 16. AGRO-RESIDUE IMPACT INDEX (ARII)
# =========================================================
st.markdown(
    '<div class="section-title">6. ARII Score - Residue Utilization Suitability</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    if arii_score is not None:
        st.markdown("### Your ARII Result")

        st.metric(
            "Agro-Residue Impact Index",
            f"{fmt_num(arii_score, 2)}/100",
        )

        st.progress(
            max(0.0, min(1.0, number(arii_score) / 100))
        )

        st.markdown("### What does this score mean?")

        st.write(
            "The ARII score is an indicator generated by the CropValor "
            "model using the available analysis data. It helps you understand "
            "the result of the residue utilization assessment."
        )

        st.markdown("**ARII Category**")
        st.write(clean_text(arii_category))

        st.caption(
            "The score and category are based on the backend calculation. "
            "Interpret them using the scoring rules defined by the project."
        )

    else:
        st.info(
            "The ARII score was not provided for this analysis. "
            "Please check the analysis result returned by the backend."
        )

    if arii_breakdown:
        st.markdown("### Factors Included in the ARII Score")

        arii_rows = [
            {
                "Component": str(key).replace("_", " ").title(),
                "Score": number(value),
            }
            for key, value in arii_breakdown.items()
        ]

        arii_df = pd.DataFrame(arii_rows)

        fig = px.bar(
            arii_df,
            x="Score",
            y="Component",
            orientation="h",
            color="Component",
            color_discrete_sequence=[GREEN, LIGHT_GREEN],
            text="Score",
            title="ARII Component Breakdown",
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
        )

        green_chart_layout(
            fig,
            max(280, len(arii_rows) * 60),
        )

        fig.update_layout(
            showlegend=False,
            xaxis_title="Component Score",
            yaxis_title="",
        )

        render_chart(fig, width="stretch")

        st.dataframe(
            arii_df,
            width="stretch",
            hide_index=True,
        )

    else:
        st.info(
            "Component-level ARII details are not available "
            "for this analysis."
        )


# =========================================================
# 17. EXPLAINABLE AI (SHAP) - PLAIN LANGUAGE
# =========================================================
st.markdown(
    '<div class="section-title">7. What Influenced the AI Result</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    st.info(
        "Positive means a factor supported the pathway selected by the AI. "
        "Negative means it reduced support for that pathway. Neutral means "
        "it made little difference. The impact value is a relative model value, "
        "not a percentage, money amount, or probability. A larger absolute "
        "value means stronger influence compared with the other factors listed."
    )

    if shap.get("available") is False:
        st.warning(
            clean_text(
                shap.get("explanation"),
                "SHAP explanation could not be generated.",
            )
        )

    else:
        explanation = shap.get("explanation")

        if explanation:
            st.write(clean_text(explanation))

        feature_labels = {
            "moisture_pct": "Residue moisture",
            "moisture": "Residue moisture",
            "storage_available": "Storage availability",
            "distance_km": "Distance to processing facility",
            "equipment_available": "Equipment availability",
            "transport_available": "Transport availability",
            "quantity_kg": "Residue quantity",
            "crop_type": "Crop type",
            "crop": "Crop type",
            "budget_inr": "Available budget",
            "residue_type": "Residue type",
        }

        features = as_list(shap.get("features"))
        shap_rows = []

        for item in features:
            if not isinstance(item, dict):
                continue

            feature = str(item.get("feature", "Unknown feature"))
            direction = str(item.get("direction", "neutral")).lower()
            impact_value = number(item.get("impact"), 0.0)

            if direction == "positive":
                effect = "Positive - supports this pathway"
                meaning = "This factor helped the AI support the selected pathway."
            elif direction == "negative":
                effect = "Negative - reduces support"
                meaning = "This factor made the AI less supportive of the selected pathway."
            else:
                effect = "Neutral - little influence"
                meaning = "This factor had little influence on this prediction."

            shap_rows.append({
                "feature": feature,
                "Farm factor": feature_labels.get(
                    feature,
                    feature.replace("_", " ").title(),
                ),
                "Your value": clean_text(item.get("value")),
                "Impact value": impact_value,
                "direction": direction,
                "Effect on this result": effect,
                "What it means": meaning,
            })

        shap_rows.sort(
            key=lambda row: abs(row["Impact value"]),
            reverse=True,
        )

        if shap_rows:
            display_rows = []

            for row in shap_rows:
                display_rows.append({
                    "Farm factor": row["Farm factor"],
                    "Your value": row["Your value"],
                    "Impact value": f"{row['Impact value']:+.4f}",
                    "Effect on this result": row["Effect on this result"],
                    "What it means": row["What it means"],
                })

            st.dataframe(
                pd.DataFrame(display_rows),
                width="stretch",
                hide_index=True,
            )

            st.markdown("### How to read the Impact value")
            st.write(
                "The plus or minus sign shows the direction of influence. "
                "A positive value supports the selected pathway; a negative "
                "value works against it. The size of the value indicates the "
                "relative strength of influence compared with other listed "
                "factors. For example, an impact of -0.20 does not mean -20%; "
                "it means this factor reduced support in the model explanation."
            )

            chart_df = pd.DataFrame([
                {
                    "Farm factor": row["Farm factor"],
                    "Impact value": row["Impact value"],
                    "Effect": (
                        "Supports pathway"
                        if row["direction"] == "positive"
                        else "Reduces support"
                        if row["direction"] == "negative"
                        else "Little influence"
                    ),
                }
                for row in shap_rows
            ])

            fig = px.bar(
                chart_df.sort_values("Impact value"),
                x="Impact value",
                y="Farm factor",
                orientation="h",
                color="Effect",
                color_discrete_map={
                    "Supports pathway": GREEN,
                    "Reduces support": LIGHT_GREEN,
                    "Little influence": "#B8C9BE",
                },
                text="Impact value",
                title="How Farm Factors Influenced the AI Result",
            )

            fig.update_traces(
                texttemplate="%{text:.4f}",
                textposition="outside",
                cliponaxis=False,
            )

            green_chart_layout(
                fig,
                max(300, len(shap_rows) * 55),
            )

            fig.update_layout(
                xaxis_title="Impact value (not a percentage)",
                yaxis_title="Farm factor",
            )

            render_chart(fig, width="stretch")

        else:
            st.info("SHAP feature-level details are not available for this analysis.")
            if shap.get("explanation"):
                st.write(clean_text(shap.get("explanation")))


# =========================================================
# 18. AGRICULTURAL KNOWLEDGE BASE
# NOTE: This section is intentionally unchanged.
# =========================================================
st.markdown(
    '<div class="section-title">8. Agricultural Knowledge Base</div>',
    unsafe_allow_html=True,
)

knowledge = as_dict(result.get("knowledge"))
knowledge_results = as_list(knowledge.get("results", []))

with st.container(border=True):
    k1, k2 = st.columns(2)

    k1.metric(
        "Retrieval Status",
        "Available" if knowledge_results else "No records received",
    )

    k2.metric(
        "Records Retrieved",
        len(knowledge_results),
    )

    if knowledge_results:
        display_rows = []

        for item in knowledge_results:
            item = as_dict(item)
            meta = as_dict(item.get("metadata"))

            display_rows.append({
                "ID": item.get("id", meta.get("id", "N/A")),
                "Similarity Score": item.get(
                    "score",
                    item.get("similarity", "N/A"),
                ),
                "Crop": meta.get("crop", item.get("crop", "N/A")),
                "Residue": meta.get(
                    "residue_type",
                    item.get("residue_type", "N/A"),
                ),
                "Pathway": meta.get(
                    "pathway",
                    item.get("pathway", "N/A"),
                ),
                "Knowledge": meta.get(
                    "text",
                    meta.get(
                        "knowledge",
                        meta.get(
                            "description",
                            item.get(
                                "text",
                                item.get("knowledge", ""),
                            ),
                        ),
                    ),
                ),
            })

        st.dataframe(
            pd.DataFrame(display_rows),
            width="stretch",
            hide_index=True,
        )

    else:
        st.warning(
            "The current analysis response does not contain knowledge records. "
            "Check the backend response and New Analysis page."
        )

        if knowledge.get("error"):
            st.error(f"Knowledge retrieval error: {knowledge.get('error')}")

    with st.expander("Knowledge Base Debug Details"):
        st.write("Top-level result keys:", list(result.keys()))
        st.write("Knowledge key exists:", "knowledge" in result)
        st.write("Knowledge success:", knowledge.get("success"))
        st.write("Knowledge keys:", list(knowledge.keys()))
        st.write("Records received:", len(knowledge_results))

        if knowledge:
            st.json(knowledge)
        else:
            st.info("No knowledge object exists in this result.")

try:
    pdf_data = create_pdf_report(analysis_id, result)
    st.download_button(
        label="Download PDF Report",
        data=pdf_data,
        file_name=f"CropValor_Analysis_{analysis_id or 'Report'}.pdf",
        mime="application/pdf",
        type="primary",
    )
except Exception as exc:
    st.error(
        "PDF generation failed. Check that ReportLab is installed. "
        f"Details: {exc}"
    )
