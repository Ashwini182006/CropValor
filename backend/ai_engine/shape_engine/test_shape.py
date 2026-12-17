from ai_engine.shape_engine.explainer import (
    explain_prediction
)


sample_input = {

    "crop_type": "Rice",

    "residue_type": "Straw",

    "quantity_kg": 2000,

    "moisture_pct": 20,

    "storage_available": "Yes",

    "transport_available": "Yes",

    "equipment_available": "No",

    "budget_inr": 20000,

    "distance_km": 12
}


result = explain_prediction(
    sample_input
)


print("\n" + "=" * 60)

print("CropValor - SHAP TEST")

print("=" * 60)


print(
    "\nPredicted pathway:",
    result["predicted_pathway"]
)


print(
    "Confidence:",
    result["confidence_percentage"],
    "%"
)


print(
    "\nFeature influence:"
)


for feature in result["features"]:

    print(
        f"{feature['feature']:25} "
        f"{feature['direction']:10} "
        f"{feature['impact']}"
    )


print(
    "\nExplanation:"
)

print(
    result["explanation"]
)


print("\nDone.")