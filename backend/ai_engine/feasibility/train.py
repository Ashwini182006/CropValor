import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


# ============================================================
# PATHS
# ============================================================

DATA_PATH = "data/historical_feasibility.csv"
MODEL_PATH = "models/feasibility_model.pkl"


# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("Dataset loaded")
print("Rows:", len(df))


# ============================================================
# FEATURES
# ============================================================

FEATURES = [
    "crop_type",
    "residue_type",
    "quantity_kg",
    "moisture_pct",
    "budget_inr",
    "distance_km",
    "storage_available",
    "transport_available",
    "equipment_available",
    "pathway"
]

TARGET = "feasible"


X = df[FEATURES]
y = df[TARGET]


# ============================================================
# CATEGORICAL + NUMERICAL FEATURES
# ============================================================

categorical_features = [
    "crop_type",
    "residue_type",
    "storage_available",
    "transport_available",
    "equipment_available",
    "pathway"
]

numeric_features = [
    "quantity_kg",
    "moisture_pct",
    "budget_inr",
    "distance_km"
]


# ============================================================
# PREPROCESSING
# ============================================================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numeric",
            "passthrough",
            numeric_features
        )
    ]
)


# ============================================================
# MODEL
# ============================================================

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced"
)


# ============================================================
# PIPELINE
# ============================================================

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)


# ============================================================
# TRAIN / TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# ============================================================
# TRAIN
# ============================================================

print("\nTraining feasibility model...")

pipeline.fit(X_train, y_train)


# ============================================================
# EVALUATION
# ============================================================

y_pred = pipeline.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))


# ============================================================
# SAVE MODEL
# ============================================================

os.makedirs("models", exist_ok=True)

joblib.dump(
    pipeline,
    MODEL_PATH
)

print("\nModel saved successfully:")
print(MODEL_PATH)