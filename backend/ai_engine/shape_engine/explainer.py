"""
CropValor
SHAP Explainability Engine

Explains how the nine farmer inputs influenced
the ANN utilization pathway prediction.
"""

import os
import pickle

import numpy as np
import pandas as pd
import shap
import tensorflow as tf


# ==========================================================
# PATHS
# ==========================================================

CURRENT_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

ANN_DIR = os.path.join(
    os.path.dirname(CURRENT_DIR),
    "ann"
)

MODEL_PATH = os.path.join(
    ANN_DIR,
    "agro_residue_ann.keras"
)

PREPROCESSOR_PATH = os.path.join(
    ANN_DIR,
    "preprocessor.pkl"
)

TARGET_ENCODER_PATH = os.path.join(
    ANN_DIR,
    "target_encoder.pkl"
)


# ==========================================================
# FEATURES
# ==========================================================

CATEGORICAL_FEATURES = [
    "crop_type",
    "residue_type",
    "storage_available",
    "transport_available",
    "equipment_available",
]

NUMERIC_FEATURES = [
    "quantity_kg",
    "moisture_pct",
    "budget_inr",
    "distance_km",
]

FEATURE_COLUMNS = (
    CATEGORICAL_FEATURES
    + NUMERIC_FEATURES
)


# ==========================================================
# CACHED ARTIFACTS
# ==========================================================

_model = None
_preprocessor = None
_target_encoder = None


# ==========================================================
# LOAD ARTIFACTS
# ==========================================================

def _load_artifacts():

    global _model
    global _preprocessor
    global _target_encoder

    if _model is None:

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"ANN model not found: {MODEL_PATH}"
            )

        _model = tf.keras.models.load_model(
            MODEL_PATH
        )

    if _preprocessor is None:

        if not os.path.exists(
            PREPROCESSOR_PATH
        ):
            raise FileNotFoundError(
                f"Preprocessor not found: "
                f"{PREPROCESSOR_PATH}"
            )

        with open(
            PREPROCESSOR_PATH,
            "rb"
        ) as file:

            _preprocessor = pickle.load(file)

    if _target_encoder is None:

        if not os.path.exists(
            TARGET_ENCODER_PATH
        ):
            raise FileNotFoundError(
                f"Target encoder not found: "
                f"{TARGET_ENCODER_PATH}"
            )

        with open(
            TARGET_ENCODER_PATH,
            "rb"
        ) as file:

            _target_encoder = pickle.load(file)


# ==========================================================
# BUILD RAW DATAFRAME
# ==========================================================

def _build_input_dataframe(data):

    row = {}

    for column in FEATURE_COLUMNS:

        if column in data:

            row[column] = data[column]

        else:

            if column in CATEGORICAL_FEATURES:
                row[column] = "Unknown"

            else:
                row[column] = 0.0

    df = pd.DataFrame(
        [row],
        columns=FEATURE_COLUMNS
    )

    # ------------------------------------------------------
    # CATEGORICAL CLEANING
    # ------------------------------------------------------

    for column in CATEGORICAL_FEATURES:

        df[column] = (
            df[column]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

    # ------------------------------------------------------
    # NUMERIC CLEANING
    # ------------------------------------------------------

    for column in NUMERIC_FEATURES:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df[NUMERIC_FEATURES] = (
        df[NUMERIC_FEATURES]
        .fillna(0.0)
    )

    return df


# ==========================================================
# PREPROCESS
# ==========================================================

def _preprocess(data):

    input_df = _build_input_dataframe(
        data
    )

    processed = _preprocessor.transform(
        input_df
    )

    return np.asarray(
        processed,
        dtype=np.float32
    )


# ==========================================================
# EXPLAIN PREDICTION
# ==========================================================

def explain_prediction(data):

    """
    Generate SHAP explanation for the
    predicted ANN utilization pathway.
    """

    _load_artifacts()

    # ------------------------------------------------------
    # RAW INPUT
    # ------------------------------------------------------

    input_df = _build_input_dataframe(
        data
    )

    processed_input = _preprocess(
        data
    )

    # ------------------------------------------------------
    # ANN PREDICTION
    # ------------------------------------------------------

    probabilities = _model.predict(
        processed_input,
        verbose=0
    )[0]

    predicted_index = int(
        np.argmax(probabilities)
    )

    predicted_pathway = (
        _target_encoder
        .inverse_transform(
            [predicted_index]
        )[0]
    )

    # ------------------------------------------------------
    # FEATURE NAMES AFTER PREPROCESSING
    # ------------------------------------------------------

    try:

        processed_feature_names = (
            _preprocessor
            .get_feature_names_out()
        )

    except Exception:

        processed_feature_names = [
            f"feature_{i}"
            for i in range(
                processed_input.shape[1]
            )
        ]

    processed_feature_names = list(
        processed_feature_names
    )

    # ------------------------------------------------------
    # PREDICTION FUNCTION FOR SHAP
    # ------------------------------------------------------

    def model_predict(x):

        x = np.asarray(
            x,
            dtype=np.float32
        )

        return _model.predict(
            x,
            verbose=0
        )

    # ------------------------------------------------------
    # BACKGROUND
    #
    # Use zero baseline in processed space.
    # This keeps SHAP independent from a huge
    # background dataset.
    # ------------------------------------------------------

    background = np.zeros(
        (
            1,
            processed_input.shape[1]
        ),
        dtype=np.float32
    )

    # ------------------------------------------------------
    # SHAP EXPLAINER
    # ------------------------------------------------------

    explainer = shap.KernelExplainer(
        model_predict,
        background
    )

    shap_values = explainer.shap_values(
        processed_input,
        nsamples=100
    )

    # ------------------------------------------------------
    # HANDLE SHAP OUTPUT FORMAT
    # ------------------------------------------------------

    if isinstance(
        shap_values,
        list
    ):

        class_shap = np.asarray(
            shap_values[predicted_index]
        )[0]

    else:

        values = np.asarray(
            shap_values
        )

        if values.ndim == 3:

            class_shap = values[
                0,
                :,
                predicted_index
            ]

        elif values.ndim == 2:

            class_shap = values[0]

        else:

            class_shap = values

    # ------------------------------------------------------
    # PROCESSED FEATURE SHAP VALUES
    # ------------------------------------------------------

    feature_impacts = []

    for index, feature_name in enumerate(
        processed_feature_names
    ):

        if index >= len(class_shap):
            continue

        impact = float(
            class_shap[index]
        )

        feature_impacts.append({

            "feature":
                str(feature_name),

            "impact":
                round(impact, 6),

            "direction":
                (
                    "positive"
                    if impact > 0
                    else
                    "negative"
                    if impact < 0
                    else
                    "neutral"
                )
        })

    # ------------------------------------------------------
    # SORT BY ABSOLUTE IMPACT
    # ------------------------------------------------------

    feature_impacts.sort(
        key=lambda item:
        abs(item["impact"]),
        reverse=True
    )

    # ------------------------------------------------------
    # GROUP ONE-HOT FEATURES BACK TO RAW FEATURES
    # ------------------------------------------------------

    grouped = {}

    for item in feature_impacts:

        name = item["feature"]

        clean_name = name

        if "__" in clean_name:
            clean_name = (
                clean_name
                .split("__", 1)[1]
            )

        raw_feature = None

        for feature in FEATURE_COLUMNS:

            if clean_name.startswith(
                feature
            ):

                raw_feature = feature
                break

        if raw_feature is None:

            raw_feature = clean_name

        if raw_feature not in grouped:

            grouped[raw_feature] = 0.0

        grouped[raw_feature] += (
            item["impact"]
        )

    # ------------------------------------------------------
    # RAW FEATURE EXPLANATION
    # ------------------------------------------------------

    raw_explanations = []

    for feature, impact in grouped.items():

        if feature in input_df.columns:

            value = input_df.iloc[0][
                feature
            ]

        else:

            value = "Not Available"

        if impact > 0.01:

            direction = "positive"

            description = (
                "increased support for "
                "this pathway"
            )

        elif impact < -0.01:

            direction = "negative"

            description = (
                "reduced support for "
                "this pathway"
            )

        else:

            direction = "neutral"

            description = (
                "had little influence "
                "on this prediction"
            )

        raw_explanations.append({

            "feature":
                feature,

            "value":
                str(value),

            "impact":
                round(
                    float(impact),
                    6
                ),

            "direction":
                direction,

            "description":
                description
        })

    raw_explanations.sort(
        key=lambda item:
        abs(item["impact"]),
        reverse=True
    )

    # ------------------------------------------------------
    # NATURAL LANGUAGE EXPLANATION
    # ------------------------------------------------------

    top_features = (
        raw_explanations[:3]
    )

    explanation_parts = []

    for item in top_features:

        feature = item["feature"]
        direction = item["direction"]

        if direction == "positive":

            explanation_parts.append(
                f"{feature} positively "
                f"influenced the recommendation"
            )

        elif direction == "negative":

            explanation_parts.append(
                f"{feature} reduced support "
                f"for the recommendation"
            )

        else:

            explanation_parts.append(
                f"{feature} had limited "
                f"influence on the recommendation"
            )

    if explanation_parts:

        natural_explanation = (
            "The ANN prediction for "
            f"{predicted_pathway} was mainly "
            "influenced by "
            + ", ".join(
                explanation_parts
            )
            + "."
        )

    else:

        natural_explanation = (
            "SHAP could not identify "
            "strong feature influences "
            "for this prediction."
        )

    # ------------------------------------------------------
    # RETURN
    # ------------------------------------------------------

    return {

        "available": True,

        "predicted_pathway":
            predicted_pathway,

        "confidence_percentage":
            round(
                float(
                    probabilities[
                        predicted_index
                    ]
                ) * 100,
                2
            ),

        "features":
            raw_explanations,

        "processed_features":
            feature_impacts,

        "explanation":
            natural_explanation
    }