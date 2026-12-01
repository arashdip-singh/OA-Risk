"""
Clinical ML Model — OA-Detect Phase 3B
=======================================
Scikit-learn & XGBoost pipelines for binary OA screening (KL >= 2 vs KL < 2)
from structured baseline clinical features.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline

from src.clinical.preprocessing import build_preprocessor

try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_MODEL_PATH: Path = Path("models/clinical_best_model.joblib")


# ---------------------------------------------------------------------------
# Pipeline Builders
# ---------------------------------------------------------------------------

def build_pipeline(
    model_name: str = "logistic_regression",
    random_state: int = 42,
) -> Pipeline:
    """
    Construct an unfitted leak-free Pipeline (ColumnTransformer + classifier).

    Args:
        model_name:   One of 'logistic_regression', 'random_forest', 'xgboost'.
        random_state: Random seed for reproducibility.

    Returns:
        Unfitted sklearn.pipeline.Pipeline.
    """
    preprocessor = build_preprocessor()

    if model_name == "logistic_regression":
        clf = LogisticRegression(max_iter=1000, random_state=random_state)
    elif model_name == "random_forest":
        clf = RandomForestClassifier(
            n_estimators=200,
            max_depth=8,
            random_state=random_state,
            n_jobs=-1,
        )
    elif model_name == "xgboost":
        if XGBOOST_AVAILABLE:
            clf = XGBClassifier(
                n_estimators=200,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                eval_metric="logloss",
                random_state=random_state,
                n_jobs=-1,
            )
        else:
            clf = HistGradientBoostingClassifier(
                max_iter=200,
                max_depth=4,
                learning_rate=0.05,
                random_state=random_state,
            )
    else:
        raise ValueError(
            f"Unknown model_name '{model_name}'. "
            "Expected 'logistic_regression', 'random_forest', or 'xgboost'."
        )

    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", clf),
        ]
    )


def build_candidate_pipelines(random_state: int = 42) -> dict[str, Pipeline]:
    """Return all three candidate clinical pipelines for comparison."""
    return {
        "logistic_regression": build_pipeline("logistic_regression", random_state),
        "random_forest": build_pipeline("random_forest", random_state),
        "xgboost": build_pipeline("xgboost", random_state),
    }


# ---------------------------------------------------------------------------
# Training, Evaluation & Inference
# ---------------------------------------------------------------------------

def train(pipeline: Pipeline, X_train: pd.DataFrame, y_train: np.ndarray) -> Pipeline:
    """Fit the clinical pipeline strictly on training data."""
    pipeline.fit(X_train, y_train)
    return pipeline


def predict(model: Pipeline, X: pd.DataFrame) -> np.ndarray:
    """Return predicted OA probabilities in [0, 1] for positive class (KL >= 2)."""
    probs = model.predict_proba(X)[:, 1]
    return np.asarray(probs, dtype=float)


def compute_clinical_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, Any]:
    """Compute binary clinical evaluation metrics."""
    y_true_arr = np.asarray(y_true, dtype=int).ravel()
    y_prob_arr = np.asarray(y_prob, dtype=float).ravel()
    y_pred_arr = (y_prob_arr >= threshold).astype(int)

    unique_classes = np.unique(y_true_arr)
    roc_auc = (
        float(roc_auc_score(y_true_arr, y_prob_arr))
        if len(unique_classes) > 1
        else None
    )

    return {
        "accuracy": float(accuracy_score(y_true_arr, y_pred_arr)),
        "precision": float(precision_score(y_true_arr, y_pred_arr, zero_division=0)),
        "recall": float(recall_score(y_true_arr, y_pred_arr, zero_division=0)),
        "f1": float(f1_score(y_true_arr, y_pred_arr, zero_division=0)),
        "roc_auc": roc_auc,
        "confusion_matrix": confusion_matrix(
            y_true_arr, y_pred_arr, labels=[0, 1]
        ).tolist(),
        "threshold": float(threshold),
        "n_samples": int(len(y_true_arr)),
    }


def evaluate_model(
    model: Pipeline,
    X: pd.DataFrame,
    y: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, Any]:
    """Evaluate a fitted clinical pipeline on X and y."""
    y_prob = predict(model, X)
    return compute_clinical_metrics(y, y_prob, threshold=threshold)


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def save_model(
    model: Pipeline,
    path: str | Path = DEFAULT_MODEL_PATH,
) -> None:
    """Serialise the fitted clinical Pipeline to disk with joblib."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, out_path)


def load_model(path: str | Path = DEFAULT_MODEL_PATH) -> Pipeline:
    """Load a serialised clinical Pipeline from disk."""
    return joblib.load(Path(path))
