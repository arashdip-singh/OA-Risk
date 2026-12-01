"""
Unit tests for the clinical data pipeline — OA-Detect Phase 3B.

All tests run cleanly on tiny synthetic DataFrames in memory / tmp_path
without requiring external dataset files.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest


@pytest.fixture()
def synthetic_clinical_df() -> pd.DataFrame:
    """Create a small, deterministic clinical DataFrame matching the 40-col schema."""
    from src.clinical.preprocessing import (
        CATEGORICAL_FEATURES,
        EXCLUDED_LEAKAGE_COLUMNS,
        NUMERIC_FEATURES,
    )

    rng = np.random.default_rng(42)
    n_rows = 40
    data: dict[str, np.ndarray] = {}

    for col in NUMERIC_FEATURES:
        if col in {
            "Gender",
            "Smoking",
            "Previous_Knee_Injury",
            "Previous_Surgery",
            "Diabetes",
            "Hypertension",
            "Swelling",
            "NSAID",
            "Physical_Therapy",
        }:
            data[col] = rng.integers(0, 2, size=n_rows)
        else:
            data[col] = rng.uniform(10.0, 80.0, size=n_rows)

    for col in CATEGORICAL_FEATURES:
        data[col] = rng.integers(1, 4, size=n_rows)

    # Add target and leakage columns that must be excluded from X
    data["KL_Grade"] = np.array([0, 1, 2, 3, 4] * (n_rows // 5))
    for leak_col in EXCLUDED_LEAKAGE_COLUMNS:
        if leak_col not in data and leak_col not in {"patient_id", "ID"}:
            data[leak_col] = rng.uniform(0.0, 100.0, size=n_rows)

    return pd.DataFrame(data)


class TestClinicalPreprocessing:
    """Tests for src/clinical/preprocessing.py"""

    def test_validate_schema_missing_column_raises(self, synthetic_clinical_df: pd.DataFrame):
        from src.clinical.preprocessing import validate_schema

        broken = synthetic_clinical_df.drop(columns=["Age"])
        with pytest.raises(ValueError, match="missing required columns"):
            validate_schema(broken)

    def test_prepare_features_excludes_leakage_and_maps_target(
        self, synthetic_clinical_df: pd.DataFrame
    ):
        from src.clinical.preprocessing import (
            BASELINE_FEATURES,
            EXCLUDED_LEAKAGE_COLUMNS,
            prepare_features_and_target,
        )

        X, y = prepare_features_and_target(synthetic_clinical_df)

        assert list(X.columns) == BASELINE_FEATURES
        assert set(X.columns).isdisjoint(set(EXCLUDED_LEAKAGE_COLUMNS))
        assert y is not None
        assert len(y) == len(synthetic_clinical_df)
        assert set(np.unique(y)).issubset({0, 1})

    def test_prepare_features_inference_only(self, synthetic_clinical_df: pd.DataFrame):
        from src.clinical.preprocessing import prepare_features_and_target

        infer_df = synthetic_clinical_df.drop(columns=["KL_Grade"])
        X, y = prepare_features_and_target(infer_df)

        assert len(X) == len(infer_df)
        assert y is None

    def test_split_clinical_data_stratified(self, synthetic_clinical_df: pd.DataFrame):
        from src.clinical.preprocessing import (
            prepare_features_and_target,
            split_clinical_data,
        )

        X, y = prepare_features_and_target(synthetic_clinical_df)
        assert y is not None
        X_tr, X_val, X_te, y_tr, y_val, y_te = split_clinical_data(X, y)

        assert len(X_tr) + len(X_val) + len(X_te) == len(X)
        assert len(y_tr) == len(X_tr)
        assert len(y_val) == len(X_val)
        assert len(y_te) == len(X_te)


class TestClinicalModel:
    """Tests for src/clinical/model.py"""

    def test_candidate_pipelines_train_predict_and_handle_nans(
        self, synthetic_clinical_df: pd.DataFrame
    ):
        from src.clinical.model import (
            build_candidate_pipelines,
            evaluate_model,
            predict,
            train,
        )
        from src.clinical.preprocessing import (
            prepare_features_and_target,
            split_clinical_data,
        )

        X, y = prepare_features_and_target(synthetic_clinical_df)
        assert y is not None
        X_tr, _, X_te, y_tr, _, y_te = split_clinical_data(X, y)

        # Inject a NaN and unseen category in test to verify leak-free robustness
        X_te_noisy = X_te.copy()
        X_te_noisy.loc[0, "BMI"] = np.nan
        X_te_noisy.loc[0, "Occupation"] = 99

        for name, pipe in build_candidate_pipelines(random_state=42).items():
            fitted = train(pipe, X_tr, y_tr)
            probs = predict(fitted, X_te_noisy)
            assert probs.shape == (len(X_te_noisy),)
            assert np.all((probs >= 0.0) & (probs <= 1.0))

            metrics = evaluate_model(fitted, X_te_noisy, y_te)
            assert "accuracy" in metrics and "f1" in metrics and "roc_auc" in metrics

    def test_save_and_load_joblib_model(
        self, synthetic_clinical_df: pd.DataFrame, tmp_path: Path
    ):
        from src.clinical.model import (
            build_pipeline,
            load_model,
            predict,
            save_model,
            train,
        )
        from src.clinical.preprocessing import prepare_features_and_target

        X, y = prepare_features_and_target(synthetic_clinical_df)
        assert y is not None
        fitted = train(build_pipeline("logistic_regression"), X, y)

        model_file = tmp_path / "clinical_test.joblib"
        save_model(fitted, model_file)
        assert model_file.exists()

        reloaded = load_model(model_file)
        np.testing.assert_allclose(predict(fitted, X), predict(reloaded, X))
