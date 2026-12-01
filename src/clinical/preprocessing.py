"""
Clinical Data Preprocessing — OA-Detect Phase 3B
=================================================
Handles loading, schema validation, leakage exclusion, stratified splitting,
and leak-free ColumnTransformer preprocessing for structured clinical data.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ---------------------------------------------------------------------------
# Constants & Schema
# ---------------------------------------------------------------------------

DEFAULT_CLINICAL_PATH: Path = Path(
    r"C:\Dataset\clinical\Mauritania_KneePain_772x40_Synthetic.csv"
)

TARGET_COLUMN: str = "KL_Grade"

# Columns that MUST be excluded from model input X (target, IDs, and
# post-baseline / follow-up / adherence / outcome variables).
EXCLUDED_LEAKAGE_COLUMNS: tuple[str, ...] = (
    "KL_Grade",
    "Followup_VAS",
    "Recurrence",
    "HealthEdu_Attendance",
    "Attendance_Rate",
    "Completion_Rate",
    "Exercise_Adherence",
    "Medication_Adherence",
    "HealthEdu_Score",
    "Rehab_Sessions",
    "patient_id",
    "ID",
)

NUMERIC_FEATURES: list[str] = [
    "Age",
    "Gender",
    "Height_cm",
    "Weight_kg",
    "BMI",
    "Smoking",
    "Disease_Duration_Months",
    "Previous_Knee_Injury",
    "Previous_Surgery",
    "Diabetes",
    "Hypertension",
    "VAS",
    "WOMAC_Pain",
    "WOMAC_Function",
    "ROM",
    "Morning_Stiffness",
    "Swelling",
    "NSAID",
    "Physical_Therapy",
    "Exercise_Frequency",
    "Walking_Time",
    "Sleep_Duration",
    "PHQ9",
    "GAD7",
    "Pain_Catastrophizing",
    "Health_Literacy",
    "Self_Management",
]

CATEGORICAL_FEATURES: list[str] = [
    "Education_Level",
    "Occupation",
    "Sleep_Quality",
]

BASELINE_FEATURES: list[str] = NUMERIC_FEATURES + CATEGORICAL_FEATURES


# ---------------------------------------------------------------------------
# Data Loading & Validation
# ---------------------------------------------------------------------------

def _is_openxml_excel(filepath: Path) -> bool:
    """Return True if the file starts with the ZIP/OpenXML magic header."""
    with open(filepath, "rb") as f:
        header = f.read(4)
    return header == b"PK\x03\x04"


def load_clinical_data(
    filepath: str | Path = DEFAULT_CLINICAL_PATH,
    require_target: bool = True,
) -> pd.DataFrame:
    """
    Load clinical data from CSV or Excel (.xlsx / misnamed .csv OpenXML).

    Args:
        filepath:       Path to clinical data file.
        require_target: Whether to require ``KL_Grade`` during validation.

    Returns:
        Validated DataFrame.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError:        If required columns are missing or file is empty.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Clinical data file not found: {path}")

    if path.suffix.lower() in {".xlsx", ".xls"} or _is_openxml_excel(path):
        df = pd.read_excel(path, engine="openpyxl")
    else:
        df = pd.read_csv(path)

    if df.empty:
        raise ValueError(f"Clinical data file is empty: {path}")

    validate_schema(df, require_target=require_target)
    return df


def validate_schema(df: pd.DataFrame, require_target: bool = True) -> None:
    """
    Validate that the DataFrame contains all required baseline clinical columns.

    Args:
        df:             Input DataFrame.
        require_target: If True, also require ``KL_Grade``.

    Raises:
        ValueError: If any required column is absent.
    """
    required = list(BASELINE_FEATURES)
    if require_target:
        required.append(TARGET_COLUMN)

    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(
            f"Clinical DataFrame is missing required columns: {missing}"
        )


# ---------------------------------------------------------------------------
# Feature/Target Preparation & Splitting
# ---------------------------------------------------------------------------

def prepare_features_and_target(
    df: pd.DataFrame,
    target_col: str = TARGET_COLUMN,
) -> tuple[pd.DataFrame, np.ndarray | None]:
    """
    Strictly select clean baseline predictor columns X (dropping IDs, target,
    and post-baseline leakage columns) and construct binary OA target y
    (KL >= 2 -> 1, KL < 2 -> 0) when target_col is present.
    """
    validate_schema(df, require_target=False)

    # Explicitly select only vetted baseline features
    X = df[BASELINE_FEATURES].copy()

    # Safety assertion: ensure no excluded leakage column ever enters X
    leaked = set(X.columns) & set(EXCLUDED_LEAKAGE_COLUMNS)
    if leaked:
        raise RuntimeError(f"Leakage columns detected in X: {sorted(leaked)}")

    y: np.ndarray | None = None
    if target_col in df.columns:
        y = (df[target_col].to_numpy(dtype=float) >= 2).astype(int)

    return X, y


def split_clinical_data(
    X: pd.DataFrame,
    y: np.ndarray,
    val_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, np.ndarray, np.ndarray, np.ndarray]:
    """
    Perform a stratified 70% train / 15% val / 15% test split.

    Returns:
        (X_train, X_val, X_test, y_train, y_val, y_test)
    """
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        stratify=y,
        random_state=random_state,
    )

    val_fraction_of_remaining = val_size / (1.0 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val,
        y_train_val,
        test_size=val_fraction_of_remaining,
        stratify=y_train_val,
        random_state=random_state,
    )

    return (
        X_train.reset_index(drop=True),
        X_val.reset_index(drop=True),
        X_test.reset_index(drop=True),
        y_train,
        y_val,
        y_test,
    )


def build_preprocessor(
    numeric_features: list[str] | None = None,
    categorical_features: list[str] | None = None,
) -> ColumnTransformer:
    """
    Construct an unfitted leak-free ColumnTransformer.

    Must be placed inside a scikit-learn Pipeline so median/mode statistics
    and scaling parameters are learned strictly on the training split.
    """
    num_cols = numeric_features if numeric_features is not None else NUMERIC_FEATURES
    cat_cols = (
        categorical_features
        if categorical_features is not None
        else CATEGORICAL_FEATURES
    )

    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            ),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, num_cols),
            ("cat", categorical_transformer, cat_cols),
        ],
        remainder="drop",
    )


def extract_feature_schema(df: pd.DataFrame) -> dict[str, Any]:
    """
    Extract feature ranges, medians, and categories from the training DataFrame
    for downstream Streamlit UI form generation.
    """
    schema: dict[str, Any] = {
        "numeric": {},
        "categorical": {},
        "excluded_leakage_columns": list(EXCLUDED_LEAKAGE_COLUMNS),
        "target_definition": "binary_oa = 1 if KL_Grade >= 2 else 0",
    }

    for col in NUMERIC_FEATURES:
        series = df[col].dropna()
        unique_vals = sorted(series.unique().tolist())
        is_binary = set(unique_vals).issubset({0, 1, 0.0, 1.0})
        schema["numeric"][col] = {
            "min": float(series.min()),
            "max": float(series.max()),
            "median": float(series.median()),
            "mean": float(series.mean()),
            "is_binary": bool(is_binary),
        }

    for col in CATEGORICAL_FEATURES:
        series = df[col].dropna()
        vals = sorted([int(v) for v in series.unique().tolist()])
        schema["categorical"][col] = {
            "values": vals,
            "mode": int(series.mode().iloc[0]),
        }

    return schema
