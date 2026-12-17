# ============================================================
# CropValor
# QUANTITATIVE IMPACT ENGINE + ARII
# ============================================================
#
# This module extends the existing Impact Engine.
#
# Existing Impact Engine:
#     impact.py
#
# New calculations:
#     - Useful Output
#     - Utilization Efficiency
#     - Economic Score
#     - Resource Feasibility Score
#     - Environmental Benefit Score
#     - ARII (CropValor Impact Index)
#
# ARII is a project-specific proposed scoring framework.
# ============================================================


from .impact import calculate_impact


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def clamp(value, minimum=0.0, maximum=100.0):
    """
    Keep a value within a fixed range.
    """

    return max(
        minimum,
        min(maximum, float(value))
    )


# ============================================================
# USEFUL OUTPUT CALCULATION
# ============================================================

def calculate_useful_output(
    quantity_kg,
    utilization,
    moisture
):
    """
    Estimate useful output from the available residue.

    The output factors are project-level assumptions.
    They should be documented as estimated/reference
    factors in the project report.
    """

    quantity_kg = float(quantity_kg)
    moisture = float(moisture)

    utilization = str(
        utilization
    ).strip()

    # --------------------------------------------------------
    # Estimated conversion/output factors
    # --------------------------------------------------------

    output_factors = {

        "Pellet Production": 0.80,

        "Briquette Production": 0.85,

        "Biochar": 0.30,

        "Biochar Production": 0.30,

        "Biomass Fuel": 0.75,

        "Biomass Energy": 0.70,

        "Animal Feed": 0.80,

        "Composting": 0.75,

        "Animal Bedding": 0.85,

        "Mulching": 0.90,
    }

    output_factor = output_factors.get(
        utilization,
        0.70
    )

    # --------------------------------------------------------
    # Moisture adjustment
    # --------------------------------------------------------

    if moisture > 50:
        moisture_adjustment = 0.85

    elif moisture > 30:
        moisture_adjustment = 0.95

    else:
        moisture_adjustment = 1.00

    useful_output = (
        quantity_kg
        * output_factor
        * moisture_adjustment
    )

    return round(
        max(0.0, useful_output),
        2
    )


# ============================================================
# UTILIZATION EFFICIENCY
# ============================================================

def calculate_utilization_efficiency(
    quantity_kg,
    useful_output_kg
):
    """
    Calculate percentage of residue converted into
    useful output.
    """

    quantity_kg = float(quantity_kg)
    useful_output_kg = float(
        useful_output_kg
    )

    if quantity_kg <= 0:
        return 0.0

    efficiency = (
        useful_output_kg
        / quantity_kg
    ) * 100

    return round(
        clamp(efficiency),
        2
    )


# ============================================================
# ECONOMIC SCORE
# ============================================================

def calculate_economic_score(
    estimated_value,
    estimated_cost
):
    """
    Convert economic performance into a 0-100 score.

    Higher net economic benefit results in a higher score.
    """

    estimated_value = float(
        estimated_value
    )

    estimated_cost = float(
        estimated_cost
    )

    if estimated_value <= 0:
        return 0.0

    # --------------------------------------------------------
    # Economic return ratio
    # --------------------------------------------------------

    net_value = (
        estimated_value
        - estimated_cost
    )

    return_ratio = (
        net_value
        / estimated_value
    ) * 100

    return round(
        clamp(return_ratio),
        2
    )


# ============================================================
# RESOURCE FEASIBILITY SCORE
# ============================================================

def calculate_resource_feasibility(
    feasibility_score
):
    """
    Use the Smart Feasibility Engine's score.

    The Smart Feasibility Engine is responsible for
    evaluating practical factors such as:

        - Quantity
        - Moisture
        - Budget
        - Equipment
        - Storage
        - Transport
        - Distance

    This module does not duplicate that calculation.
    """

    if feasibility_score is None:
        return 0.0

    return round(
        clamp(feasibility_score),
        2
    )


# ============================================================
# ENVIRONMENTAL BENEFIT SCORE
# ============================================================

def calculate_environmental_score(
    quantity_kg,
    utilization,
    co2_reduction
):
    """
    Convert estimated CO2 reduction into a project-level
    environmental benefit score.

    The pathway factors are project-specific assumptions.
    """

    quantity_kg = float(quantity_kg)
    co2_reduction = float(
        co2_reduction
    )

    utilization = str(
        utilization
    ).strip()

    # --------------------------------------------------------
    # Expected environmental strength by pathway
    # --------------------------------------------------------

    pathway_scores = {

        "Biochar": 90,

        "Biochar Production": 90,

        "Pellet Production": 75,

        "Briquette Production": 72,

        "Biomass Fuel": 68,

        "Biomass Energy": 68,

        "Composting": 78,

        "Mulching": 82,

        "Animal Feed": 65,

        "Animal Bedding": 60,
    }

    pathway_score = pathway_scores.get(
        utilization,
        60
    )

    # --------------------------------------------------------
    # Normalize estimated CO2 benefit
    #
    # This is intentionally capped so that extremely large
    # residue quantities do not automatically produce an
    # unlimited score.
    # --------------------------------------------------------

    if quantity_kg <= 0:
        co2_score = 0.0

    else:

        co2_per_kg = (
            co2_reduction
            / quantity_kg
        )

        # Project reference scale
        co2_score = (
            co2_per_kg
            / 1.30
        ) * 100

        co2_score = clamp(
            co2_score
        )

    # --------------------------------------------------------
    # Combine pathway and estimated environmental benefit
    # --------------------------------------------------------

    environmental_score = (
        pathway_score * 0.60
        + co2_score * 0.40
    )

    return round(
        clamp(environmental_score),
        2
    )


# ============================================================
# ARII CALCULATION
# ============================================================

def calculate_arii(
    economic_score,
    resource_feasibility,
    utilization_efficiency,
    environmental_score
):
    """
    Calculate CropValor Impact Index (ARII).

    ARII is a proposed project-specific framework.

    Four dimensions:

        Economic Value              25%
        Resource Feasibility       25%
        Residue Utilization        25%
        Environmental Benefit     25%

    Final score:
        0 - 100
    """

    economic_score = clamp(
        economic_score
    )

    resource_feasibility = clamp(
        resource_feasibility
    )

    utilization_efficiency = clamp(
        utilization_efficiency
    )

    environmental_score = clamp(
        environmental_score
    )

    arii = (

        economic_score * 0.25

        + resource_feasibility * 0.25

        + utilization_efficiency * 0.25

        + environmental_score * 0.25

    )

    return round(
        clamp(arii),
        2
    )


# ============================================================
# ARII INTERPRETATION
# ============================================================

def get_arii_category(arii):
    """
    Convert ARII score into a simple interpretation.

    This is only a project UI interpretation and not
    an official agricultural standard.
    """

    arii = float(arii)

    if arii >= 80:
        return "High Overall Impact"

    elif arii >= 60:
        return "Moderate Overall Impact"

    elif arii >= 40:
        return "Low Overall Impact"

    else:
        return "Very Low Overall Impact"


# ============================================================
# MAIN QUANTITATIVE IMPACT FUNCTION
# ============================================================

def calculate_quantitative_impact(
    quantity_kg,
    utilization,
    moisture,
    feasibility_score
):
    """
    Main Quantitative Impact Engine.

    This function:

        1. Calls the existing Impact Engine.
        2. Uses its economic/environmental outputs.
        3. Calculates useful output.
        4. Calculates utilization efficiency.
        5. Calculates four ARII dimensions.
        6. Calculates final ARII.
    """

    # ========================================================
    # INPUT VALIDATION
    # ========================================================

    quantity_kg = float(
        quantity_kg
    )

    moisture = float(
        moisture
    )

    utilization = str(
        utilization
    ).strip()

    if quantity_kg < 0:
        quantity_kg = 0.0

    moisture = clamp(
        moisture,
        0.0,
        100.0
    )

    # ========================================================
    # STEP 1
    # EXISTING IMPACT ENGINE
    # ========================================================

    base_impact = calculate_impact(

        quantity_kg=quantity_kg,

        utilization=utilization,

        moisture=moisture
    )

    # ========================================================
    # EXISTING IMPACT VALUES
    # ========================================================

    estimated_value = float(
        base_impact.get(
            "estimated_value",
            0.0
        )
    )

    estimated_cost = float(
        base_impact.get(
            "estimated_cost",
            0.0
        )
    )

    net_profit = float(
        base_impact.get(
            "net_profit",
            0.0
        )
    )

    co2_reduction = float(
        base_impact.get(
            "co2_reduction",
            0.0
        )
    )

    trees_equivalent = float(
        base_impact.get(
            "trees_equivalent",
            0.0
        )
    )

    rate_per_kg = float(
        base_impact.get(
            "rate_per_kg",
            0.0
        )
    )

    # ========================================================
    # STEP 2
    # USEFUL OUTPUT
    # ========================================================

    useful_output_kg = calculate_useful_output(

        quantity_kg=quantity_kg,

        utilization=utilization,

        moisture=moisture
    )

    # ========================================================
    # STEP 3
    # UTILIZATION EFFICIENCY
    # ========================================================

    utilization_efficiency = (
        calculate_utilization_efficiency(

            quantity_kg=quantity_kg,

            useful_output_kg=useful_output_kg
        )
    )

    # ========================================================
    # STEP 4
    # ECONOMIC SCORE
    # ========================================================

    economic_score = (
        calculate_economic_score(

            estimated_value=estimated_value,

            estimated_cost=estimated_cost
        )
    )

    # ========================================================
    # STEP 5
    # RESOURCE FEASIBILITY
    # ========================================================

    resource_feasibility = (
        calculate_resource_feasibility(

            feasibility_score=feasibility_score
        )
    )

    # ========================================================
    # STEP 6
    # ENVIRONMENTAL BENEFIT
    # ========================================================

    environmental_score = (
        calculate_environmental_score(

            quantity_kg=quantity_kg,

            utilization=utilization,

            co2_reduction=co2_reduction
        )
    )

    # ========================================================
    # STEP 7
    # ARII
    # ========================================================

    arii = calculate_arii(

        economic_score=economic_score,

        resource_feasibility=resource_feasibility,

        utilization_efficiency=utilization_efficiency,

        environmental_score=environmental_score
    )

    # ========================================================
    # STEP 8
    # ARII CATEGORY
    # ========================================================

    arii_category = get_arii_category(
        arii
    )

    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {

        # ----------------------------------------------------
        # EXISTING IMPACT RESULTS
        # ----------------------------------------------------

        "base_impact": {

            "estimated_value": round(
                estimated_value,
                2
            ),

            "estimated_cost": round(
                estimated_cost,
                2
            ),

            "net_profit": round(
                net_profit,
                2
            ),

            "rate_per_kg": round(
                rate_per_kg,
                2
            ),

            "co2_reduction": round(
                co2_reduction,
                2
            ),

            "trees_equivalent": round(
                trees_equivalent,
                1
            ),

            "utilization": utilization
        },

        # ----------------------------------------------------
        # NEW QUANTITATIVE METRICS
        # ----------------------------------------------------

        "quantitative_metrics": {

            "useful_output_kg": round(
                useful_output_kg,
                2
            ),

            "utilization_efficiency": round(
                utilization_efficiency,
                2
            )
        },

        # ----------------------------------------------------
        # ARII BREAKDOWN
        # ----------------------------------------------------

        "arii_breakdown": {

            "economic_value": round(
                economic_score,
                2
            ),

            "resource_feasibility": round(
                resource_feasibility,
                2
            ),

            "utilization_efficiency": round(
                utilization_efficiency,
                2
            ),

            "environmental_benefit": round(
                environmental_score,
                2
            )
        },

        # ----------------------------------------------------
        # FINAL ARII
        # ----------------------------------------------------

        "arii": round(
            arii,
            2
        ),

        "arii_category": arii_category
    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    result = calculate_quantitative_impact(

        quantity_kg=2000,

        utilization="Biochar",

        moisture=20,

        feasibility_score=82
    )

    print("\n")
    print("=" * 60)
    print("CropValor - QUANTITATIVE IMPACT RESULT")
    print("=" * 60)

    print("\nBase Impact:")
    print(
        result["base_impact"]
    )

    print("\nQuantitative Metrics:")
    print(
        result["quantitative_metrics"]
    )

    print("\nARII Breakdown:")
    print(
        result["arii_breakdown"]
    )

    print("\nARII:")
    print(
        result["arii"]
    )

    print("\nARII Category:")
    print(
        result["arii_category"]
    )

    print("=" * 60)