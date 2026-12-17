
import io
import json
import os
from datetime import datetime

import requests
import streamlit as st

from branding import PAGE_ICON

from responsive_layout import apply_responsive_layout
from components.header import render_page_header
from config import API_BASE_URL
from services.report_service import get_history

from auth_guard import require_login
from components.loading_state import spinner


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Analysis Reports | CropValor",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_responsive_layout()

require_login("pages/5_Report.py")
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
# PAGE AND SIDEBAR STYLES
# ============================================================

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background-color: #FFFFFF !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 100% !important;
        width: 100% !important;
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
    }

    [data-testid="stSidebar"] {
        background: #14532D !important;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] a {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] .stButton > button {
        background: #14532D !important;
        color: #FFFFFF !important;
        border: 1px solid #14532D !important;
        border-radius: 8px !important;
        font-weight: 650 !important;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: #14532D !important;
    }

    div[data-testid="stDownloadButton"] button {
        background-color: #14532D;
        color: #FFFFFF;
        border: 1px solid #14532D;
        border-radius: 8px;
        font-weight: 600;
    }

    div[data-testid="stDownloadButton"] button:hover {
        background-color: #14532D;
        color: #FFFFFF;
        border-color: #14532D;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 13px;
        border-color: #E1E9E3;
    }

    .st-key-report_overview_id,
    .st-key-report_overview_id [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_overview_date,
    .st-key-report_overview_date [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_overview_status,
    .st-key-report_overview_status [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_overview_residue,
    .st-key-report_overview_residue [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_overview_use,
    .st-key-report_overview_use [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_metric_quantity,
    .st-key-report_metric_quantity [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_metric_output,
    .st-key-report_metric_output [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_metric_moisture,
    .st-key-report_metric_moisture [data-testid="stVerticalBlockBorderWrapper"],
    .st-key-report_metric_value,
    .st-key-report_metric_value [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #EAF5EE !important;
        border: 1px solid #D3E9DB !important;
        border-radius: 13px !important;
    }

    @media (max-width: 700px) {
        [data-testid="stMainBlockContainer"] {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

HISTORY_URL = f"{API_BASE_URL}/api/history"
access_token = st.session_state.get("access_token")


def get_session_analysis_record():
    response = st.session_state.get("analysis_response")
    result = response.get("result") if isinstance(response, dict) else None
    if not isinstance(result, dict):
        result = st.session_state.get("analysis_result")
    if not isinstance(result, dict):
        return None

    analysis_id = (
        response.get("analysis_id")
        if isinstance(response, dict)
        else None
    ) or st.session_state.get("analysis_id")
    return {
        "id": analysis_id,
        "analysis_id": analysis_id,
        "full_result": result,
    }


def as_dict(value):
    return value if isinstance(value, dict) else {}


def parse_mapping(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def first_value(*values, default="Not available"):
    for value in values:
        if value is not None and str(value).strip():
            return value
    return default


def display_value(value, default="Not available"):
    if isinstance(value, dict):
        value = first_value(
            value.get("pathway"),
            value.get("name"),
            value.get("label"),
            value.get("recommendation"),
            value.get("value"),
            default=default,
        )
    elif isinstance(value, (list, tuple)):
        value = ", ".join(str(item) for item in value if item is not None)
    return str(value) if value is not None and str(value).strip() else default


def format_quantity(value):
    try:
        quantity = float(value)
    except (TypeError, ValueError):
        return display_value(value)
    return (
        f"{quantity / 1000:,.2f} tonnes"
        if quantity >= 1000
        else f"{quantity:,.2f} kg"
    )


def format_measurement(value, suffix):
    if value is None or str(value).strip() == "":
        return "Not available"
    return f"{value}{suffix}"


def format_report_date(value):
    if not value:
        return "Not available"
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.strftime("%d %b %Y, %I:%M %p")
    except (ValueError, TypeError):
        return str(value)


def get_history_records(payload):
    if isinstance(payload, list):
        return [record for record in payload if isinstance(record, dict)]
    if isinstance(payload, dict):
        for key in ("data", "history", "analyses", "records", "results"):
            value = payload.get(key)
            if isinstance(value, list):
                return [record for record in value if isinstance(record, dict)]
    return []


def get_record_result(record):
    result = parse_mapping(record.get("full_result"))
    if not result:
        result = parse_mapping(record.get("result"))
    return result


def build_report(record):
    result = get_record_result(record)
    input_data = as_dict(result.get("input"))
    prediction = as_dict(result.get("prediction"))
    decision = as_dict(result.get("decision"))
    recommendation = as_dict(result.get("recommendation"))
    impact = as_dict(result.get("impact"))
    quantitative_impact = as_dict(result.get("quantitative_impact"))
    quantitative_metrics = as_dict(
        quantitative_impact.get("quantitative_metrics")
    )
    base_impact = as_dict(quantitative_impact.get("base_impact"))
    record_recommendation = parse_mapping(record.get("recommendation_data"))

    report_id = first_value(
        record.get("id"),
        record.get("analysis_id"),
        default="Not available",
    )
    residue = display_value(first_value(
        record.get("residue_type"),
        input_data.get("residue_type"),
        input_data.get("crop"),
        record.get("crop"),
    ))
    quantity = format_quantity(first_value(
        record.get("quantity_kg"),
        input_data.get("quantity_kg"),
        input_data.get("quantity"),
        default=None,
    ))
    pathway = display_value(first_value(
        decision.get("recommended_pathway"),
        decision.get("utilization"),
        decision.get("utilization_pathway"),
        recommendation.get("pathway"),
        recommendation.get("recommended_pathway"),
        record.get("utilization"),
        record.get("recommendation"),
        record.get("prediction"),
        prediction.get("pathway"),
        prediction.get("predicted_pathway"),
    ))
    prediction_label = display_value(first_value(
        quantitative_impact.get("arii_category"),
        prediction.get("predicted_value"),
        prediction.get("value_category"),
        prediction.get("label"),
        decision.get("decision_level"),
        record.get("decision_level"),
        default="Not available",
    ))
    yield_value = first_value(
        quantitative_metrics.get("useful_output_kg"),
        prediction.get("estimated_output"),
        prediction.get("product_output"),
        recommendation.get("estimated_output"),
        recommendation.get("yield"),
        quantitative_impact.get("estimated_output"),
        recommendation.get("expected_product"),
        recommendation.get("possible_useful_output"),
        default=None,
    )
    recommendation_text = first_value(
        recommendation.get("recommendation"),
        recommendation.get("recommendation_text"),
        record_recommendation.get("recommendation"),
        record_recommendation.get("recommendation_text"),
        result.get("final_recommendation"),
        result.get("recommendation_text"),
        record.get("recommendation"),
        default=None,
    )
    if isinstance(recommendation_text, (dict, list)):
        recommendation_text = display_value(recommendation_text)
    if recommendation_text is None:
        recommendation_text = (
            f"Consider {pathway} for {residue}. Verify local processing "
            "options, costs, product quality, and safety requirements "
            "before making a decision."
        )

    confidence = first_value(
        prediction.get("confidence_percentage"),
        decision.get("confidence_percentage"),
        record.get("confidence"),
        prediction.get("confidence"),
        default=None,
    )
    try:
        confidence = float(confidence)
        if confidence <= 1:
            confidence *= 100
        confidence = f"{confidence:.1f}%"
    except (TypeError, ValueError):
        confidence = "Not available"

    estimated_value = first_value(
        impact.get("estimated_value"),
        base_impact.get("estimated_value"),
        record.get("estimated_value"),
        default=None,
    )
    try:
        estimated_value = f"₹{float(estimated_value):,.2f}"
    except (TypeError, ValueError):
        estimated_value = "Not available"

    process_steps = recommendation.get("process")
    if isinstance(process_steps, list):
        process_steps = [
            display_value(step)
            for step in process_steps
            if display_value(step) != "Not available"
        ]
    else:
        process_steps = []
    if not process_steps:
        process_steps = [
            "Check that the residue is clean and stored appropriately.",
            f"Confirm local facilities and requirements for {pathway}.",
            "Compare collection, transport, equipment, and processing costs.",
            "Check local demand and follow applicable safety guidance.",
        ]

    collection_date = (
        input_data.get("collection_date")
        or record.get("collection_date")
        or record.get("created_at")
    )

    return {
        "brand": "CropValor",
        "tagline": "From Residue to a Greener Tomorrow",
        "report_id": f"AR-{report_id}",
        "report_title": (
            f"{display_value(input_data.get('crop') or record.get('crop'))} "
            f"{residue} Analysis"
            if input_data.get("crop") or record.get("crop")
            else f"{residue} Analysis"
        ),
        "generated": format_report_date(
            record.get("created_at")
            or record.get("created_on")
            or record.get("timestamp")
            or record.get("date")
        ),
        "status": "Completed",
        "crop": display_value(input_data.get("crop") or record.get("crop")),
        "residue": residue,
        "quantity": quantity,
        "location": display_value(
            input_data.get("location") or record.get("location")
        ),
        "collection_date": format_report_date(collection_date),
        "moisture": format_measurement(
            first_value(
                input_data.get("moisture_pct"),
                input_data.get("moisture"),
                record.get("moisture"),
                default=None,
            ),
            "%",
        ),
        "ash": format_measurement(
            first_value(
                input_data.get("ash_content"),
                input_data.get("ash"),
                record.get("ash"),
                default=None,
            ),
            "%",
        ),
        "primary_use": pathway,
        "yield": format_quantity(yield_value),
        "predicted_value": prediction_label,
        "confidence": confidence,
        "estimated_value": estimated_value,
        "components": display_value(
            prediction.get("main_materials")
            or prediction.get("components")
            or recommendation.get("main_materials")
        ),
        "method": display_value(
            recommendation.get("processing_method")
            or recommendation.get("method")
            or decision.get("processing_method")
            or prediction.get("processing_method")
        ),
        "processing_time": display_value(
            recommendation.get("processing_time")
            or recommendation.get("estimated_processing_time")
            or prediction.get("processing_time")
        ),
        "recommendation": str(recommendation_text),
        "steps": process_steps,
    }


history_expired = False
history_records = []

try:
    with spinner("Loading your saved analyses..."):
        history_response = get_history(
            HISTORY_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=20,
        )
    if history_response.status_code == 401:
        history_expired = True
    else:
        history_response.raise_for_status()
        history_records = get_history_records(history_response.json())
except requests.exceptions.ConnectionError:
    st.error("Unable to connect to the analysis service.")
    st.stop()
except requests.exceptions.Timeout:
    st.error("Loading your analyses timed out. Please try again.")
    st.stop()
except requests.exceptions.HTTPError as error:
    st.error(f"Could not load saved analyses: {error}")
    st.stop()
except (requests.exceptions.RequestException, ValueError) as error:
    st.error(f"Could not load saved analyses: {error}")
    st.stop()

session_analysis = get_session_analysis_record()
if session_analysis:
    session_analysis_id = session_analysis.get("analysis_id")
    already_in_history = any(
        str(record.get("id") or record.get("analysis_id"))
        == str(session_analysis_id)
        for record in history_records
    )
    if not already_in_history:
        history_records.insert(0, session_analysis)


def request_login_again():
    st.session_state["auth_redirect_page"] = "pages/5_Report.py"
    for key in (
        "access_token",
        "token",
        "auth_token",
        "user",
        "logged_in",
    ):
        st.session_state.pop(key, None)
    st.switch_page("pages/8_Login.py")


if history_expired:
    if session_analysis:
        st.warning(
            "Your login session expired. This report uses the latest analysis "
            "available in this session. Log in again to view all saved reports."
        )
    else:
        render_page_header(
            "Analysis Reports",
            "Review your crop residue insights and generated reports.",
        )
        st.error("Your login session expired. Please log in again.")
        if st.button("Log in again", type="primary"):
            request_login_again()
        st.stop()

    if st.button("Log in to view all saved reports"):
        request_login_again()

if not history_records:
    render_page_header(
        "Analysis Reports",
        "Review your crop residue insights and generated reports.",
    )
    st.info("You do not have any saved analyses to include in a report yet.")
    if st.button("Start a New Analysis", type="primary"):
        st.switch_page("pages/2_New_Analysis.py")
    st.stop()


render_page_header(
    "Analysis Reports",
    "Review your crop residue insights, AI predictions, "
    "and recommended processing pathways.",
)

selected_record = history_records[0]
report = build_report(selected_record)

# ============================================================
# PDF REPORT GENERATOR
# ============================================================

def generate_pdf(data):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        KeepTogether,
    )

    buffer = io.BytesIO()
    page_width, page_height = A4

    green = colors.HexColor("#14532D")
    dark_green = colors.HexColor("#173D2B")
    light_green = colors.HexColor("#EAF5EE")
    pale_green = colors.HexColor("#F5F9F6")
    border = colors.HexColor("#DCE7DF")
    text_color = colors.HexColor("#26352C")
    muted = colors.HexColor("#667568")

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
        title="CropValor Analysis Report",
        author="CropValor",
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportBrand",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=28,
        textColor=dark_green,
        alignment=TA_CENTER,
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="ReportTagline",
        parent=styles["Normal"],
        fontSize=9,
        leading=14,
        textColor=muted,
        alignment=TA_CENTER,
        spaceAfter=16,
    ))

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=22,
        textColor=dark_green,
        spaceBefore=5,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="ReportSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=dark_green,
        spaceBefore=13,
        spaceAfter=7,
        keepWithNext=True,
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=14,
        textColor=text_color,
        spaceAfter=7,
    ))

    styles.add(ParagraphStyle(
        name="ReportSmall",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8,
        leading=12,
        textColor=muted,
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="ReportLabel",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=muted,
    ))

    styles.add(ParagraphStyle(
        name="ReportValue",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=12,
        textColor=text_color,
    ))

    styles.add(ParagraphStyle(
        name="ReportCallout",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=14,
        textColor=dark_green,
    ))

    styles.add(ParagraphStyle(
        name="ReportCenter",
        parent=styles["BodyText"],
        fontSize=8,
        leading=12,
        textColor=muted,
        alignment=TA_CENTER,
    ))

    def safe_text(value):
        return (
            str(value)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    def para(value, style="ReportBody"):
        return Paragraph(safe_text(value), styles[style])

    def make_table(rows):
        table_data = [
            [para(label, "ReportLabel"), para(value, "ReportValue")]
            for label, value in rows
        ]

        table = Table(
            table_data,
            colWidths=[52 * mm, 112 * mm],
            hAlign="LEFT",
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.white),
            ("BACKGROUND", (0, 0), (0, -1), pale_green),
            ("GRID", (0, 0), (-1, -1), 0.45, border),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))

        return table

    def draw_page(canvas, doc):
        canvas.saveState()

        canvas.setStrokeColor(green)
        canvas.setLineWidth(2)
        canvas.line(
            18 * mm,
            page_height - 12 * mm,
            page_width - 18 * mm,
            page_height - 12 * mm,
        )

        canvas.setStrokeColor(border)
        canvas.setLineWidth(0.5)
        canvas.line(
            18 * mm,
            15 * mm,
            page_width - 18 * mm,
            15 * mm,
        )

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(muted)
        canvas.drawString(
            18 * mm,
            9 * mm,
            "CropValor | Crop Residue Report",
        )
        canvas.drawRightString(
            page_width - 18 * mm,
            9 * mm,
            f"Page {doc.page}",
        )

        canvas.restoreState()

    story = []

    story.append(para(data["brand"], "ReportBrand"))
    story.append(para(data["tagline"], "ReportTagline"))
    story.append(para("CROP RESIDUE ANALYSIS REPORT", "ReportSmall"))
    story.append(para(data["report_title"], "ReportTitle"))
    story.append(para(
        "This report summarises the residue information, possible uses, "
        "and practical points to consider before making a decision."
    ))

    story.append(make_table([
        ("Report ID", data["report_id"]),
        ("Report Status", data["status"]),
        ("Report Date", data["generated"]),
    ]))

    story.append(para("1. Your Results at a Glance", "ReportSection"))
    story.append(para(
        "A quick overview of the residue and the suggested use."
    ))

    story.append(make_table([
        ("Crop", data["crop"]),
        ("Residue Type", data["residue"]),
        ("Available Quantity", data["quantity"]),
        ("Suggested Use", data["primary_use"]),
        ("Estimated Product Output", data["yield"]),
        ("Predicted Value Category", data["predicted_value"]),
        ("AI Confidence", data["confidence"]),
        ("Estimated Economic Value", data["estimated_value"]),
    ]))

    story.append(para("2. Information You Provided", "ReportSection"))
    story.append(para(
        "These details describe the crop residue considered in this report."
    ))

    story.append(make_table([
        ("Residue Type", data["residue"]),
        ("Quantity", data["quantity"]),
        ("Location", data["location"]),
        ("Collection Date", data["collection_date"]),
        ("Moisture Content", data["moisture"]),
        ("Ash Content", data["ash"]),
    ]))

    story.append(para("3. Understanding Your Result", "ReportSection"))
    story.append(para(
        "The analysis suggests "
        + data["primary_use"]
        + " as a possible way to use your "
        + data["residue"].lower()
        + ". The estimated output shown is "
        + data["yield"]
        + "."
    ))
    story.append(para(
        "This amount is an estimate, not a guarantee. Actual output and "
        "quality depend on residue condition, equipment, processing "
        "method, and material lost during processing."
    ))

    story.append(para(
        f"4. Suggested Use: {data['primary_use']}",
        "ReportSection",
    ))
    story.append(para(
        f"The suggested pathway for this analysis is {data['primary_use']}. "
        "Confirm that the process and resulting product are suitable for "
        "your residue and intended use."
    ))
    story.append(para(
        "Check the availability of suitable processing facilities and "
        "local demand before spending money on processing."
    ))

    story.append(para("5. Practical Next Steps", "ReportSection"))

    for index, step in enumerate(data["steps"], start=1):
        story.append(para(f"{index}. {step}", "ReportBody"))

    story.append(para("6. Useful Terms Explained", "ReportSection"))
    story.append(make_table([
        ("Moisture Content",
         "How much water is present in the residue."),
        ("Ash Content",
         "Material left after a sample is burned under test conditions."),
        ("Estimated Output",
         "Possible product amount after processing; actual output may differ."),
        ("Predicted Value",
         "A model category, not a guaranteed selling price or profit."),
    ]))

    story.append(para("7. Recommendation", "ReportSection"))

    recommendation_table = Table(
        [[para(data["recommendation"], "ReportCallout")]],
        colWidths=[164 * mm],
    )

    recommendation_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), light_green),
        ("BOX", (0, 0), (-1, -1), 0.8, border),
        ("LINEBEFORE", (0, 0), (0, -1), 4, green),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 11),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    story.append(KeepTogether(recommendation_table))

    story.append(para("8. Safety and Cost Checks", "ReportSection"))
    story.append(para(
        "Do not burn crop residue in the open. Conversion processes "
        "should use suitable equipment, proper ventilation, and trained "
        "supervision. Follow local safety requirements."
    ))
    story.append(para(
        "An AI prediction does not guarantee income. Earnings depend on "
        "selling price, product quality, transport, processing costs, "
        "and buyer demand."
    ))

    story.append(para("Important Disclaimer", "ReportSection"))
    story.append(para(
        "This report provides general guidance based on the information "
        "shown. It does not guarantee output, product quality, selling "
        "price, or profit. Confirm local conditions before making "
        "financial or operational decisions.",
        "ReportSmall",
    ))

    story.append(Spacer(1, 7 * mm))
    story.append(para("CropValor", "ReportCenter"))
    story.append(para(
        "Turning agricultural residue into valuable opportunities.",
        "ReportCenter",
    ))

    document.build(
        story,
        onFirstPage=draw_page,
        onLaterPages=draw_page,
    )

    buffer.seek(0)
    return buffer.getvalue()


# ============================================================
# PAGE HEADING AND DOWNLOAD
# ============================================================

download_spacer, download_col = st.columns(
    [8, 1.7],
    vertical_alignment="center",
)

with download_col:
    try:
        pdf_bytes = generate_pdf(report)

        st.download_button(
            label="Download PDF",
            data=pdf_bytes,
            file_name=f"CropValor_Report_{report['report_id']}.pdf",
            mime="application/pdf",
            key="analysis_report_pdf_download",
            width="stretch",
        )
    except ImportError:
        st.warning(
            "Install ReportLab using: python -m pip install reportlab"
        )
    except Exception as error:
        st.error(f"Could not generate PDF: {error}")


st.divider()


# ============================================================
# REPORT OVERVIEW CARD
# ============================================================

st.subheader("Report Overview")

overview_row_one = st.columns(3, gap="small")

with overview_row_one[0]:
    with st.container(border=True, key="report_overview_id"):
        st.caption("REPORT ID")
        st.write(report["report_id"])

with overview_row_one[1]:
    with st.container(border=True, key="report_overview_date"):
        st.caption("REPORT DATE")
        st.write(report["generated"])

with overview_row_one[2]:
    with st.container(border=True, key="report_overview_status"):
        st.caption("REPORT STATUS")
        st.markdown("**Completed**")

overview_row_two = st.columns(2, gap="small")

with overview_row_two[0]:
    with st.container(border=True, key="report_overview_residue"):
        st.caption("RESIDUE TYPE")
        st.write(report["residue"])

with overview_row_two[1]:
    with st.container(border=True, key="report_overview_use"):
        st.caption("SUGGESTED USE")
        st.write(report["primary_use"])


# ============================================================
# ANALYSIS AT A GLANCE - FOUR CARDS
# ============================================================

st.subheader("Analysis at a Glance")
st.caption("A quick summary of the analysis results.")

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)

with metric_col1:
    with st.container(border=True, key="report_metric_quantity"):
        st.caption("RESIDUE QUANTITY")
        st.markdown(f"## {report['quantity']}")
        st.caption("Total available residue")

with metric_col2:
    with st.container(border=True, key="report_metric_output"):
        st.caption("ESTIMATED OUTPUT")
        st.markdown(f"## {report['yield']}")
        st.caption("Estimated output for the suggested pathway")

with metric_col3:
    with st.container(border=True, key="report_metric_moisture"):
        st.caption("MOISTURE CONTENT")
        st.markdown(f"## {report['moisture']}")
        st.caption("Reported moisture level")

with metric_col4:
    with st.container(border=True, key="report_metric_value"):
        st.caption("PREDICTED VALUE")
        st.markdown(f"## {report['predicted_value']}")
        st.caption("Analysis category")

st.caption(
    "Estimated output and predicted value are indicative only. "
    "Actual results may differ."
)

st.divider()


# ============================================================
# INPUT INFORMATION + AI PREDICTION CARDS
# ============================================================

st.subheader("Analysis Details")

input_col, prediction_col = st.columns(2, gap="medium")

with input_col:
    with st.container(border=True):
        st.subheader("Input Information")
        st.caption("Residue details provided for analysis.")

        st.write("**Residue Type**")
        st.write(report["residue"])
        st.divider()

        st.write("**Crop**")
        st.write(report["crop"])
        st.divider()

        st.write("**Quantity**")
        st.write(report["quantity"])
        st.divider()

        st.write("**Location**")
        st.write(report["location"])
        st.divider()

        st.write("**Collection Date**")
        st.write(report["collection_date"])
        st.divider()

        st.write("**Moisture Content**")
        st.write(report["moisture"])
        st.divider()

        st.write("**Ash Content**")
        st.write(report["ash"])

with prediction_col:
    with st.container(border=True):
        st.subheader("AI Prediction")
        st.caption("Possible use suggested by the analysis.")

        st.write("**Suggested Use**")
        st.success(report["primary_use"])
        st.divider()

        st.write("**Estimated Product Output**")
        st.write(report["yield"])
        st.divider()

        st.write("**Predicted Value Category**")
        st.info(report["predicted_value"])
        st.divider()

        st.write("**AI Confidence**")
        st.write(report["confidence"])
        st.divider()

        st.write("**Estimated Economic Value**")
        st.write(report["estimated_value"])
        st.divider()

        st.write("**Main Materials**")
        st.write(report["components"])
        st.divider()

        st.write("**Processing Method**")
        st.write(report["method"])
        st.divider()

        st.write("**Estimated Processing Time**")
        st.write(report["processing_time"])


st.divider()


# ============================================================
# AI RECOMMENDATION
# ============================================================

st.subheader("AI Recommendation")
st.caption("Suggested utilisation pathway for the selected residue.")

with st.container(border=True):
    st.markdown("### Recommended Pathway")
    st.success(report["primary_use"])
    st.write(report["recommendation"])

    st.divider()

    recommendation_col1, recommendation_col2 = st.columns(2)

    with recommendation_col1:
        st.caption("SUGGESTED PROCESSING METHOD")
        st.write(f"**{report['method']}**")

    with recommendation_col2:
        st.caption("ESTIMATED PRODUCT OUTPUT")
        st.write(f"**{report['yield']}**")


# ============================================================
# PRACTICAL NEXT STEPS
# ============================================================

st.subheader("What Should You Do Next?")
st.caption("Practical checks before deciding how to process the residue.")

with st.container(border=True):
    for index, step in enumerate(report["steps"], start=1):
        st.markdown(f"**{index}. {step}**")
        if index < len(report["steps"]):
            st.divider()


# ============================================================
# DISCLAIMER
# ============================================================

st.subheader("Important Disclaimer")

st.warning(
    "This report provides general guidance based on the information "
    "shown. Predictions and estimated outputs are not guarantees of "
    "product quality, selling price, or profit. Confirm local conditions, "
    "processing costs, and safety requirements before investing."
)


# ============================================================
# FOOTER
# ============================================================

st.divider()
st.markdown("### CropValor")
st.caption(
    "From Residue to a Greener Tomorrow — Turning agricultural "
    "residue into valuable opportunities."
)
