"""
Clinical Model Training Runner — OA-Detect Phase 3B
====================================================
Trains and compares Logistic Regression, Random Forest, and XGBoost on the
clean baseline features from C:\\Dataset\\clinical\\Mauritania_KneePain_772x40_Synthetic.csv.

Selects the best model on validation ROC-AUC (with F1 tie-breaker), evaluates
all three models on the held-out test split, and saves:
  - models/clinical_best_model.joblib
  - models/clinical_feature_schema.json
  - models/clinical_metrics.json

Usage:
    python -m src.clinical.train
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.clinical.model import (
    DEFAULT_MODEL_PATH,
    XGBOOST_AVAILABLE,
    build_candidate_pipelines,
    evaluate_model,
    save_model,
    train,
)
from src.clinical.preprocessing import (
    BASELINE_FEATURES,
    DEFAULT_CLINICAL_PATH,
    EXCLUDED_LEAKAGE_COLUMNS,
    extract_feature_schema,
    load_clinical_data,
    prepare_features_and_target,
    split_clinical_data,
)


DEFAULT_SCHEMA_PATH = Path("models/clinical_feature_schema.json")
DEFAULT_METRICS_PATH = Path("models/clinical_metrics.json")


def run_training(
    clinical_path: Path = DEFAULT_CLINICAL_PATH,
    model_path: Path = DEFAULT_MODEL_PATH,
    schema_path: Path = DEFAULT_SCHEMA_PATH,
    metrics_path: Path = DEFAULT_METRICS_PATH,
    random_state: int = 42,
) -> dict[str, Any]:
    """Run leak-free clinical preprocessing, model comparison, and evaluation."""
    print("=" * 70)
    print("  OA-Detect Phase 3B — Clinical ML Training & Model Comparison")
    print("=" * 70)
    print(f"Dataset path       : {clinical_path}")
    print(f"XGBoost available  : {XGBOOST_AVAILABLE}")

    df = load_clinical_data(clinical_path, require_target=True)
    X, y = prepare_features_and_target(df)
    assert y is not None

    X_train, X_val, X_test, y_train, y_val, y_test = split_clinical_data(
        X, y, val_size=0.15, test_size=0.15, random_state=random_state
    )

    print(f"Total records      : {len(df)}  (features used: {X.shape[1]})")
    print(f"Excluded leakage   : {list(EXCLUDED_LEAKAGE_COLUMNS)}")
    print(f"Split [train]      : {len(X_train)}  (KL>=2: {int(y_train.sum())})")
    print(f"Split [val  ]      : {len(X_val)}  (KL>=2: {int(y_val.sum())})")
    print(f"Split [test ]      : {len(X_test)}  (KL>=2: {int(y_test.sum())})")
    print("=" * 70)

    # Extract feature schema from training split only (no test leakage)
    feature_schema = extract_feature_schema(X_train)
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    with open(schema_path, "w", encoding="utf-8") as f:
        json.dump(feature_schema, f, indent=2)

    candidates = build_candidate_pipelines(random_state=random_state)
    fitted_models = {}
    val_results: dict[str, dict[str, Any]] = {}
    test_results: dict[str, dict[str, Any]] = {}

    for name, pipeline in candidates.items():
        fitted = train(pipeline, X_train, y_train)
        fitted_models[name] = fitted
        val_metrics = evaluate_model(fitted, X_val, y_val)
        test_metrics = evaluate_model(fitted, X_test, y_test)
        val_results[name] = val_metrics
        test_results[name] = test_metrics

        print(
            f"[{name:19s}] "
            f"VAL AUC={val_metrics['roc_auc']:.4f} F1={val_metrics['f1']:.4f} | "
            f"TEST AUC={test_metrics['roc_auc']:.4f} "
            f"Acc={test_metrics['accuracy']:.4f} "
            f"F1={test_metrics['f1']:.4f}"
        )

    # Select best model on validation ROC-AUC, with F1 as tie-breaker
    best_model_name = max(
        val_results.keys(),
        key=lambda n: (
            val_results[n]["roc_auc"] or 0.0,
            val_results[n]["f1"],
        ),
    )
    best_model = fitted_models[best_model_name]
    save_model(best_model, model_path)

    payload: dict[str, Any] = {
        "dataset_path": str(clinical_path),
        "n_total": int(len(df)),
        "n_features": int(len(BASELINE_FEATURES)),
        "baseline_features": BASELINE_FEATURES,
        "excluded_leakage_columns": list(EXCLUDED_LEAKAGE_COLUMNS),
        "splits": {
            "train": {"n": int(len(X_train)), "pos": int(y_train.sum())},
            "val": {"n": int(len(X_val)), "pos": int(y_val.sum())},
            "test": {"n": int(len(X_test)), "pos": int(y_test.sum())},
        },
        "best_model_name": best_model_name,
        "best_model_path": str(model_path),
        "validation_metrics": val_results,
        "test_metrics": test_results,
    }

    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print("=" * 70)
    print(f"Selected best model : {best_model_name} "
          f"(val_auc={val_results[best_model_name]['roc_auc']:.4f})")
    print(f"Saved model         : {model_path}")
    print(f"Saved schema        : {schema_path}")
    print(f"Saved metrics       : {metrics_path}")
    print("=" * 70)

    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train and compare OA-Detect clinical ML models."
    )
    parser.add_argument("--clinical-path", type=Path, default=DEFAULT_CLINICAL_PATH)
    parser.add_argument("--model-path", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--schema-path", type=Path, default=DEFAULT_SCHEMA_PATH)
    parser.add_argument("--metrics-path", type=Path, default=DEFAULT_METRICS_PATH)
    args = parser.parse_args()

    run_training(
        clinical_path=args.clinical_path,
        model_path=args.model_path,
        schema_path=args.schema_path,
        metrics_path=args.metrics_path,
    )


if __name__ == "__main__":
    main()
