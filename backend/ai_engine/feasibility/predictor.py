import os
import joblib
import pandas as pd


# ============================================================
# MODEL PATH
# ============================================================

MODEL_PATH = os.path.join(
    "models",
    "feasibility_model.pkl"
)


# ============================================================
# LOAD MODEL
# ============================================================

_model = None


def load_model():

    global _model

    if _model is None:

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Feasibility model not found: {MODEL_PATH}"
            )

        _model = joblib.load(MODEL_PATH)

    return _model


# ============================================================
# PREDICT FEASIBILITY
# ============================================================

def predict_feasibility(data):

    model = load_model()

    row = {
        "crop_type": data.get("crop_type", ""),
        "residue_type": data.get("residue_type", ""),
        "quantity_kg": float(data.get("quantity_kg", 0)),
        "moisture_pct": float(data.get("moisture_pct", 0)),
        "budget_inr": float(data.get("budget_inr", 0)),
        "distance_km": float(data.get("distance_km", 0)),
        "storage_available": data.get(
            "storage_available", "No"
        ),
        "transport_available": data.get(
            "transport_available", "No"
        ),
        "equipment_available": data.get(
            "equipment_available", "No"
        ),
        "pathway": data.get("pathway", "")
    }

    df = pd.DataFrame([row])

    # Prediction
    prediction = int(model.predict(df)[0])

    # Probability
    probabilities = model.predict_proba(df)[0]

    feasible_probability = float(
        probabilities[1]
    )

    feasibility_score = round(
        feasible_probability * 100,
        2
    )

    if feasibility_score >= 75:
        level = "High"

    elif feasibility_score >= 50:
        level = "Medium"

    else:
        level = "Low"

    return {
        "feasible": prediction == 1,
        "feasibility_score": feasibility_score,
        "feasibility_level": level
    }