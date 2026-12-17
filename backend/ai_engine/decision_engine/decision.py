"""
CropValor - Rule Based Decision Engine

This engine evaluates agricultural residue using the same
9 operational inputs available in the frontend.

The decision engine is used for:
1. Runtime decision support
2. Generating transparent derived labels for ANN training

The ANN does NOT use the original utilization_pathway column
as its training target.

Instead, the ANN learns the pathway selected by this
transparent decision engine.
"""

from typing import Dict, Any


# ==========================================================
# PATHWAYS
# ==========================================================

PATHWAYS = [
    "Composting",
    "Mulching",
    "Biomass Fuel",
    "Briquette Production",
    "Pellet Production",
    "Biochar",
    "Animal Bedding",
]


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def _text(value) -> str:
    """
    Convert any value to normalized lowercase text.
    """
    if value is None:
        return ""

    return str(value).strip().lower()


def _num(value, default=0.0) -> float:
    """
    Safely convert a value to float.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _is_yes(value) -> bool:
    """
    Normalize boolean-like frontend values.
    """
    return _text(value) in {
        "yes",
        "available",
        "true",
        "1",
        "y",
        "required",
    }


# ==========================================================
# MAIN DECISION ENGINE
# ==========================================================

def make_decision(data: Dict[str, Any]) -> Dict[str, Any]:

    # ------------------------------------------------------
    # INPUTS
    # ------------------------------------------------------

    crop = _text(data.get("crop_type"))
    residue = _text(data.get("residue_type"))

    quantity = _num(
        data.get("quantity_kg")
    )

    moisture = _num(
        data.get("moisture_pct")
    )

    budget = _num(
        data.get("budget_inr")
    )

    distance = _num(
        data.get("distance_km")
    )

    storage_yes = _is_yes(
        data.get("storage_available")
    )

    transport_yes = _is_yes(
        data.get("transport_available")
    )

    equipment_yes = _is_yes(
        data.get("equipment_available")
    )

    # ------------------------------------------------------
    # INITIAL SCORES
    # ------------------------------------------------------

    scores = {
        pathway: 0.0
        for pathway in PATHWAYS
    }

    reasons = {
        pathway: []
        for pathway in PATHWAYS
    }

    residue_text = (
        residue + " " + crop
    )

    # ======================================================
    # 1. MOISTURE
    # ======================================================

    if moisture <= 15:

        scores["Biomass Fuel"] += 18
        scores["Briquette Production"] += 20
        scores["Pellet Production"] += 20
        scores["Biochar"] += 15

        reasons["Biomass Fuel"].append(
            "Low moisture is suitable for fuel utilization."
        )

        reasons["Briquette Production"].append(
            "Low moisture supports densification."
        )

        reasons["Pellet Production"].append(
            "Low moisture supports pellet production."
        )

        reasons["Biochar"].append(
            "Low moisture is suitable for thermal conversion."
        )

    elif moisture <= 25:

        scores["Biochar"] += 16
        scores["Composting"] += 14
        scores["Mulching"] += 12

        reasons["Biochar"].append(
            "Moderate moisture can be handled for biochar processing."
        )

        reasons["Composting"].append(
            "Moderate moisture supports biological decomposition."
        )

        reasons["Mulching"].append(
            "Moderate moisture is acceptable for mulching."
        )

    else:

        scores["Composting"] += 24
        scores["Mulching"] += 20
        scores["Animal Bedding"] += 8

        reasons["Composting"].append(
            "High moisture favors biological decomposition."
        )

        reasons["Mulching"].append(
            "High moisture makes thermal processing less attractive."
        )

    # ======================================================
    # 2. QUANTITY
    # ======================================================

    if quantity < 300:

        scores["Mulching"] += 18
        scores["Composting"] += 16
        scores["Animal Bedding"] += 15

        reasons["Mulching"].append(
            "Small quantities can be directly utilized."
        )

        reasons["Composting"].append(
            "Small quantities are manageable for composting."
        )

        reasons["Animal Bedding"].append(
            "Small quantities can support local bedding use."
        )

    elif quantity < 1000:

        scores["Composting"] += 12
        scores["Mulching"] += 12
        scores["Animal Bedding"] += 10
        scores["Biochar"] += 7

    elif quantity < 3000:

        scores["Biomass Fuel"] += 10
        scores["Briquette Production"] += 14
        scores["Pellet Production"] += 12
        scores["Biochar"] += 12

    else:

        scores["Biomass Fuel"] += 16
        scores["Briquette Production"] += 20
        scores["Pellet Production"] += 20
        scores["Biochar"] += 18

        reasons["Briquette Production"].append(
            "Large residue quantity supports densification."
        )

        reasons["Pellet Production"].append(
            "Large residue quantity supports pellet-scale processing."
        )

    # ======================================================
    # 3. EQUIPMENT
    # ======================================================

    if equipment_yes:

        scores["Briquette Production"] += 14
        scores["Pellet Production"] += 14
        scores["Biochar"] += 10
        scores["Biomass Fuel"] += 8

        reasons["Briquette Production"].append(
            "Processing equipment is available."
        )

        reasons["Pellet Production"].append(
            "Processing equipment is available."
        )

        reasons["Biochar"].append(
            "Equipment availability supports processing."
        )

    else:

        scores["Composting"] += 12
        scores["Mulching"] += 14
        scores["Animal Bedding"] += 12

        reasons["Composting"].append(
            "Specialized processing equipment is not required."
        )

        reasons["Mulching"].append(
            "Mulching requires comparatively low processing."
        )

        reasons["Animal Bedding"].append(
            "Direct utilization is possible without heavy machinery."
        )

    # ======================================================
    # 4. STORAGE
    # ======================================================

    if storage_yes:

        scores["Biomass Fuel"] += 6
        scores["Briquette Production"] += 7
        scores["Pellet Production"] += 7
        scores["Biochar"] += 6

    else:

        scores["Mulching"] += 8
        scores["Composting"] += 8
        scores["Animal Bedding"] += 6

        reasons["Mulching"].append(
            "Limited storage favors direct/local utilization."
        )

        reasons["Composting"].append(
            "Composting avoids long-term dry storage requirements."
        )

    # ======================================================
    # 5. TRANSPORT
    # ======================================================

    if transport_yes:

        scores["Briquette Production"] += 5
        scores["Pellet Production"] += 5
        scores["Biochar"] += 4
        scores["Biomass Fuel"] += 4

    else:

        scores["Mulching"] += 7
        scores["Composting"] += 7
        scores["Animal Bedding"] += 6

    # ======================================================
    # 6. DISTANCE
    # ======================================================

    if distance <= 5:

        scores["Composting"] += 6
        scores["Mulching"] += 7
        scores["Animal Bedding"] += 6

    elif distance <= 20:

        scores["Biochar"] += 4
        scores["Biomass Fuel"] += 4

    else:

        scores["Mulching"] += 8
        scores["Composting"] += 6

        reasons["Mulching"].append(
            "Long transport distance favors local utilization."
        )

    # ======================================================
    # 7. BUDGET
    # ======================================================

    if budget < 5000:

        scores["Mulching"] += 10
        scores["Composting"] += 10
        scores["Animal Bedding"] += 8

        reasons["Mulching"].append(
            "Low budget favors low-cost utilization."
        )

        reasons["Composting"].append(
            "Composting generally requires lower processing investment."
        )

    elif budget < 20000:

        scores["Biochar"] += 7
        scores["Biomass Fuel"] += 7
        scores["Briquette Production"] += 5

    else:

        scores["Briquette Production"] += 10
        scores["Pellet Production"] += 10
        scores["Biochar"] += 8

    # ======================================================
    # 8. RESIDUE TYPE
    # ======================================================

    if any(
        word in residue_text
        for word in [
            "straw",
            "rice",
            "wheat",
            "paddy",
            "cereal",
        ]
    ):

        scores["Briquette Production"] += 6
        scores["Pellet Production"] += 6
        scores["Biomass Fuel"] += 5

    if any(
        word in residue_text
        for word in [
            "sugarcane",
            "bagasse",
        ]
    ):

        scores["Biomass Fuel"] += 8
        scores["Briquette Production"] += 8
        scores["Pellet Production"] += 6

    if any(
        word in residue_text
        for word in [
            "cotton",
            "cotton stalk",
        ]
    ):

        scores["Biochar"] += 8
        scores["Biomass Fuel"] += 6
        scores["Briquette Production"] += 6

    if any(
        word in residue_text
        for word in [
            "leaf",
            "leaves",
            "vegetable",
            "fruit",
            "organic",
        ]
    ):

        scores["Composting"] += 10
        scores["Mulching"] += 8

    if any(
        word in residue_text
        for word in [
            "wood",
            "sawdust",
            "wood chip",
        ]
    ):

        scores["Biomass Fuel"] += 8
        scores["Briquette Production"] += 8
        scores["Pellet Production"] += 8

    # ======================================================
    # 9. COMBINATION RULES
    # ======================================================

    if moisture > 30:

        scores["Briquette Production"] -= 8
        scores["Pellet Production"] -= 10
        scores["Biomass Fuel"] -= 5

    if (
        quantity >= 2000
        and equipment_yes
        and moisture <= 20
    ):

        scores["Briquette Production"] += 15
        scores["Pellet Production"] += 15

    if (
        quantity < 500
        and not equipment_yes
    ):

        scores["Mulching"] += 10
        scores["Composting"] += 10

    if (
        moisture > 30
        and quantity < 1000
    ):

        scores["Composting"] += 12

    # ======================================================
    # ADDITIONAL SIMPLE RULES
    # ======================================================

    # Very small residue without equipment:
    # prioritize direct/local pathways.

    if (
        quantity <= 250
        and not equipment_yes
        and budget < 10000
    ):

        scores["Mulching"] += 8
        scores["Composting"] += 6

    # Dry and large residue with equipment:
    # strongly favor densification.

    if (
        quantity >= 3000
        and moisture <= 15
        and equipment_yes
    ):

        scores["Briquette Production"] += 8
        scores["Pellet Production"] += 8

    # Very wet residue:
    # composting should dominate thermal pathways.

    if moisture >= 35:

        scores["Composting"] += 8
        scores["Mulching"] += 5

        scores["Briquette Production"] -= 5
        scores["Pellet Production"] -= 5

    # ======================================================
    # FINAL RANKING
    # ======================================================

    ranked = sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    recommended_pathway = ranked[0][0]

    top_score = ranked[0][1]
    second_score = ranked[1][1]

    # ======================================================
    # CONFIDENCE
    # ======================================================

    margin = max(
        0.0,
        top_score - second_score
    )

    confidence = min(
        0.98,
        max(
            0.55,
            0.65 + margin / 100
        )
    )

    if confidence >= 0.85:
        decision_level = "High"

    elif confidence >= 0.70:
        decision_level = "Medium"

    else:
        decision_level = "Low"

    # ======================================================
    # REASONS
    # ======================================================

    final_reasons = reasons[
        recommended_pathway
    ]

    if not final_reasons:

        final_reasons = [
            f"{recommended_pathway} has the highest "
            "suitability score for the provided conditions."
        ]

    # ======================================================
    # RESULT
    # ======================================================

    return {

        "recommended_pathway":
            recommended_pathway,

        "utilization":
            recommended_pathway,

        "decision_level":
            decision_level,

        "feasibility":
            decision_level,

        "confidence":
            round(confidence, 4),

        "confidence_percentage":
            round(confidence * 100, 2),

        "scores": {
            key: round(value, 2)
            for key, value in ranked
        },

        "reasoning":
            final_reasons,

        "alternative_pathways": [
            item[0]
            for item in ranked[1:4]
        ],
    }


# ==========================================================
# TRAINING LABEL GENERATOR
# ==========================================================

def generate_training_label(
    row: Dict[str, Any]
) -> str:

    """
    Generates the ANN training label from the same
    decision engine used by the application.

    This is a DERIVED LABEL.

    The original dataset utilization_pathway is NOT
    used as the ANN target.
    """

    result = make_decision(row)

    return result[
        "recommended_pathway"
    ]