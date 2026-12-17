"""
CropValor - ANN Prediction Module

Loads the trained ANN, preprocessor and target encoder
and predicts the utilization pathway from the same
nine frontend inputs used during training.
"""

import os
import pickle

import numpy as np
import pandas as pd
import tensorflow as tf


# ==========================================================
# PATHS
# ==========================================================

CURRENT_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


MODEL_PATH = os.path.join(
    CURRENT_DIR,
    "agro_residue_ann.keras"
)


PREPROCESSOR_PATH = os.path.join(
    CURRENT_DIR,
    "preprocessor.pkl"
)


TARGET_ENCODER_PATH = os.path.join(
    CURRENT_DIR,
    "target_encoder.pkl"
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

    # ------------------------------------------------------
    # MODEL
    # ------------------------------------------------------

    if _model is None:

        if not os.path.exists(
            MODEL_PATH
        ):

            raise FileNotFoundError(

                "ANN model not found:\n"
                f"{MODEL_PATH}\n\n"

                "Please train the ANN first."
            )

        _model = (
            tf.keras.models.load_model(
                MODEL_PATH
            )
        )

    # ------------------------------------------------------
    # PREPROCESSOR
    # ------------------------------------------------------

    if _preprocessor is None:

        if not os.path.exists(
            PREPROCESSOR_PATH
        ):

            raise FileNotFoundError(

                "Preprocessor not found:\n"
                f"{PREPROCESSOR_PATH}\n\n"

                "Please train the ANN first."
            )

        with open(

            PREPROCESSOR_PATH,

            "rb"

        ) as file:

            _preprocessor = (
                pickle.load(file)
            )

    # ------------------------------------------------------
    # TARGET ENCODER
    # ------------------------------------------------------

    if _target_encoder is None:

        if not os.path.exists(
            TARGET_ENCODER_PATH
        ):

            raise FileNotFoundError(

                "Target encoder not found:\n"
                f"{TARGET_ENCODER_PATH}\n\n"

                "Please train the ANN first."
            )

        with open(

            TARGET_ENCODER_PATH,

            "rb"

        ) as file:

            _target_encoder = (
                pickle.load(file)
            )


# ==========================================================
# PREDICTION
# ==========================================================

def predict_utilization(
    data
):

    """
    Predict utilization pathway from frontend inputs.

    Expected input:

    {
        "crop_type": "...",
        "residue_type": "...",
        "quantity_kg": 1000,
        "moisture_pct": 15,
        "storage_available": "Yes",
        "transport_available": "Yes",
        "equipment_available": "Yes",
        "budget_inr": 20000,
        "distance_km": 10
    }
    """

    # ======================================================
    # LOAD MODEL ARTIFACTS
    # ======================================================

    _load_artifacts()


    # ======================================================
    # EXACT FEATURE ORDER
    # ======================================================

    categorical_features = [

        "crop_type",

        "residue_type",

        "storage_available",

        "transport_available",

        "equipment_available",
    ]


    numeric_features = [

        "quantity_kg",

        "moisture_pct",

        "budget_inr",

        "distance_km",
    ]


    feature_columns = (

        categorical_features
        + numeric_features
    )


    # ======================================================
    # BUILD INPUT ROW
    # ======================================================

    row = {}


    for column in feature_columns:

        if column in data:

            row[column] = data[column]

        else:

            if column in categorical_features:

                row[column] = "Unknown"

            else:

                row[column] = 0.0


    # ======================================================
    # DATAFRAME
    # ======================================================

    input_df = pd.DataFrame(

        [row],

        columns=feature_columns
    )


    # ======================================================
    # CLEAN CATEGORICAL INPUTS
    # ======================================================

    for column in categorical_features:

        input_df[column] = (

            input_df[column]

            .fillna("Unknown")

            .astype(str)

            .str.strip()
        )


    # ======================================================
    # CLEAN NUMERIC INPUTS
    # ======================================================

    for column in numeric_features:

        input_df[column] = pd.to_numeric(

            input_df[column],

            errors="coerce"
        )


    input_df[
        numeric_features
    ] = (

        input_df[
            numeric_features
        ]

        .fillna(0.0)
    )


    # ======================================================
    # PREPROCESS
    # ======================================================

    processed = (

        _preprocessor.transform(
            input_df
        )
    )


    processed = np.asarray(

        processed,

        dtype=np.float32
    )


    # ======================================================
    # MODEL PREDICTION
    # ======================================================

    probabilities = (

        _model.predict(

            processed,

            verbose=0

        )[0]
    )


    # ======================================================
    # PREDICTED CLASS
    # ======================================================

    predicted_index = int(

        np.argmax(
            probabilities
        )
    )


    predicted_pathway = (

        _target_encoder
        .inverse_transform(
            [predicted_index]
        )[0]
    )


    # ======================================================
    # CONFIDENCE
    # ======================================================

    confidence = float(

        probabilities[
            predicted_index
        ]
    )


    # ======================================================
    # PROBABILITY DICTIONARY
    # ======================================================

    probability_dict = {

        label:

        round(
            float(
                probabilities[index]
            ),

            6
        )

        for index, label

        in enumerate(
            _target_encoder.classes_
        )
    }


    # ======================================================
    # RANK PREDICTIONS
    # ======================================================

    ranked = sorted(

        probability_dict.items(),

        key=lambda x: x[1],

        reverse=True
    )


    # ======================================================
    # TOP 3
    # ======================================================

    top_predictions = []


    for pathway, probability in ranked[:3]:

        top_predictions.append({

            "pathway":
                pathway,

            "probability":
                probability,

            "probability_percentage":
                round(
                    probability * 100,
                    2
                )
        })


    # ======================================================
    # RETURN RESULT
    # ======================================================

    return {

        "predicted_pathway":
            predicted_pathway,

        "confidence":
            round(
                confidence,
                4
            ),

        "confidence_percentage":
            round(
                confidence * 100,
                2
            ),

        "probabilities":
            probability_dict,

        "top_predictions":
            top_predictions
    }