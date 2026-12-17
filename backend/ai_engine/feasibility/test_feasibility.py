"""
CropValor
Historical Feasibility Model - Test File

File:
backend/ai_engine/feasibility/test_feasibility.py

Run from this folder:
    python test_feasibility.py
"""

from predictor import predict_feasibility


def test_case(name, data):
    print("\n" + "=" * 60)
    print(f"TEST CASE: {name}")
    print("=" * 60)

    print("\nInput:")
    for key, value in data.items():
        print(f"  {key}: {value}")

    try:
        result = predict_feasibility(data)

        print("\nPrediction:")
        print(f"  Feasible: {result['feasible']}")
        print(f"  Feasibility Score: {result['feasibility_score']}/100")
        print(f"  Feasibility Level: {result['feasibility_level']}")

    except FileNotFoundError as e:
        print("\nERROR:")
        print(e)
        print("\nFirst train the model using:")
        print("  python train.py")

    except Exception as e:
        print("\nERROR:")
        print(type(e).__name__, "-", e)


# ============================================================
# TEST CASE 1
# ============================================================

case_1 = {
    "crop_type": "Rice",
    "residue_type": "Straw",
    "quantity_kg": 2000,
    "moisture_pct": 20,
    "budget_inr": 20000,
    "distance_km": 12,
    "storage_available": "Yes",
    "transport_available": "Yes",
    "equipment_available": "Yes",
    "pathway": "Briquette Production"
}


# ============================================================
# TEST CASE 2
# ============================================================

case_2 = {
    "crop_type": "Wheat",
    "residue_type": "Straw",
    "quantity_kg": 500,
    "moisture_pct": 35,
    "budget_inr": 5000,
    "distance_km": 40,
    "storage_available": "No",
    "transport_available": "No",
    "equipment_available": "No",
    "pathway": "Pellet Production"
}


# ============================================================
# TEST CASE 3
# ============================================================

case_3 = {
    "crop_type": "Rice",
    "residue_type": "Straw",
    "quantity_kg": 1500,
    "moisture_pct": 18,
    "budget_inr": 15000,
    "distance_km": 8,
    "storage_available": "Yes",
    "transport_available": "Yes",
    "equipment_available": "Yes",
    "pathway": "Biochar"
}


# ============================================================
# RUN TESTS
# ============================================================

if __name__ == "__main__":

    print("\n" + "#" * 60)
    print("# CropValor - FEASIBILITY MODEL TEST")
    print("#" * 60)

    test_case("High Feasibility Example", case_1)
    test_case("Low Feasibility Example", case_2)
    test_case("Alternative Pathway Example", case_3)

    print("\n" + "#" * 60)
    print("# TEST COMPLETED")
    print("#" * 60)
