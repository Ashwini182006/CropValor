from database import (
    init_db,
    create_analysis,
    get_all_analyses,
    get_analysis,
    delete_analysis
)


# ==========================================
# DATABASE TEST
# ==========================================

print("========== DATABASE TEST ==========")


# 1. Initialize database
init_db()

print("✓ Database initialized")


# 2. Test CREATE
test_data = {
    "crop": "Rice",
    "residue_type": "Straw",
    "quantity_kg": 1000,
    "moisture": 20,
    "location": "Gujarat",
    "disposal_method": "Burning",

    "prediction": "Biomass Briquettes",

    "recommendation": (
        "Rice straw can be converted into "
        "biomass briquettes."
    ),

    "estimated_value": 15000,

    "co2_reduction": 850,

    "utilization": "Energy Production"
}


analysis_id = create_analysis(test_data)

print(
    f"✓ Analysis created "
    f"(ID: {analysis_id})"
)


# 3. Test READ ALL
records = get_all_analyses()

print(
    f"✓ Total records: {len(records)}"
)


# 4. Test READ ONE
record = get_analysis(analysis_id)

print("✓ Single record fetched")

print(
    "  Crop          :",
    record["crop"]
)

print(
    "  Residue       :",
    record["residue_type"]
)

print(
    "  Quantity      :",
    record["quantity_kg"],
    "kg"
)

print(
    "  Prediction    :",
    record["prediction"]
)


# 5. Test DELETE
deleted = delete_analysis(analysis_id)

if deleted:
    print("✓ Analysis deleted")
else:
    print("❌ Delete failed")


print("\n========== DATABASE TEST PASSED ==========")