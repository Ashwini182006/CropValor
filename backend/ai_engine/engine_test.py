# ==========================================
# CropValor - MAIN ENGINE TEST
# ==========================================

from engine import analyze_residue


print("========== CropValor ENGINE TEST ==========")


# ==========================================
# TEST INPUT
# ==========================================

test_data = {

    # Basic residue information
    "crop": "Rice",

    "residue_type": "Straw",

    "quantity_kg": 1000,

    "moisture": 20,

    "location": "Gujarat",

    "disposal_method": "Burning",

    # ANN required fields
    "storage_available": "Yes",

    "transport_available": "Yes",

    "equipment_available": "Yes",

    "budget_inr": 20000,

    "distance_km": 10
}


# ==========================================
# RUN COMPLETE AI ANALYSIS
# ==========================================

try:

    result = analyze_residue(
        test_data
    )


    # ======================================
    # DISPLAY PREDICTION
    # ======================================

    print("\n========== AI PREDICTION ==========")

    print(
        "Utilization Pathway :",
        result["prediction"]["pathway"]
    )

    print(
        "Confidence           :",
        result["prediction"]["confidence"],
        "%"
    )


    # ======================================
    # DISPLAY DECISION
    # ======================================

    print("\n========== DECISION ==========")

    print(
        "Utilization :",
        result["decision"]["utilization"]
    )

    print(
        "Feasibility :",
        result["decision"]["feasibility"]
    )


    # ======================================
    # DISPLAY RECOMMENDATION
    # ======================================

    print("\n========== RECOMMENDATION ==========")

    print(
        "Recommendation :",
        result["recommendation"]["recommendation"]
    )

    print(
        "Process        :",
        result["recommendation"]["process"]
    )

    print(
        "Moisture Advice:",
        result["recommendation"]["moisture_advice"]
    )


    # ======================================
    # DISPLAY IMPACT
    # ======================================

    print("\n========== IMPACT ==========")

    print(
        "Estimated Value : ₹",
        result["impact"]["estimated_value"]
    )

    print(
        "CO2 Reduction   :",
        result["impact"]["co2_reduction"],
        "kg"
    )


    # ======================================
    # SUCCESS
    # ======================================

    print(
        "\n✓ COMPLETE AI ENGINE TEST PASSED"
    )


except Exception as error:

    print(
        "\n❌ AI ENGINE TEST FAILED"
    )

    print(
        "Error:",
        error
    )


print(
    "\n========== TEST COMPLETED =========="
)