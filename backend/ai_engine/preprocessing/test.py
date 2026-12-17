# ==========================================
# CropValor - PREPROCESSING TEST
# ==========================================

from preprocessing import preprocess_input


print("========== PREPROCESSING TEST ==========")


# ==========================================
# TEST INPUT
# ==========================================

test_data = {

    "crop": " rice ",

    "residue_type": " straw ",

    "quantity_kg": "1000",

    "moisture": "20",

    "location": " gujarat ",

    "disposal_method": " burning ",

    # ANN fields
    "storage_available": "Yes",

    "transport_available": "Yes",

    "equipment_available": "Yes",

    "budget_inr": "20000",

    "distance_km": "10"
}


# ==========================================
# RUN PREPROCESSING
# ==========================================

result = preprocess_input(
    test_data
)


# ==========================================
# DISPLAY RESULT
# ==========================================

print("\nCleaned Input:")

print(
    "Crop                  :",
    result["crop"]
)

print(
    "Residue               :",
    result["residue_type"]
)

print(
    "Quantity (kg)         :",
    result["quantity_kg"]
)

print(
    "Moisture (%)          :",
    result["moisture"]
)

print(
    "Location              :",
    result["location"]
)

print(
    "Disposal Method       :",
    result["disposal_method"]
)


print("\nANN Input Fields:")

print(
    "Crop Type             :",
    result["crop_type"]
)

print(
    "Moisture Pct          :",
    result["moisture_pct"]
)

print(
    "Storage Available     :",
    result["storage_available"]
)

print(
    "Transport Available   :",
    result["transport_available"]
)

print(
    "Equipment Available   :",
    result["equipment_available"]
)

print(
    "Budget (INR)          :",
    result["budget_inr"]
)

print(
    "Distance (km)         :",
    result["distance_km"]
)


# ==========================================
# SUCCESS
# ==========================================

print(
    "\n✓ Preprocessing Test Passed"
)

print(
    "========== TEST COMPLETED =========="
)