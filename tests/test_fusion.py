"""
Unit tests for the hybrid late-fusion module — OA-Detect Phase 4.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


class TestHybridFusionScreener:
    """Tests for src/fusion/model.py"""

    def test_multimodal_weighted_fusion(self):
        from src.fusion.model import HybridFusionScreener

        screener = HybridFusionScreener(
            imaging_weight=0.65, clinical_weight=0.35, decision_threshold=0.40
        )
        res = screener.screen(imaging_prob=0.80, clinical_prob=0.60)

        assert res["mode"] == "multimodal"
        assert res["final_score"] == pytest.approx(0.65 * 0.80 + 0.35 * 0.60)
        assert res["screening_positive"] is True
        assert res["risk_tier"] == "High Risk"
        assert res["discordance_detected"] is False
        assert res["discordance_note"] is None

    def test_imaging_only_and_clinical_only_fallbacks(self):
        from src.fusion.model import HybridFusionScreener

        screener = HybridFusionScreener()

        img_res = screener.screen(imaging_prob=0.45, clinical_prob=None)
        assert img_res["mode"] == "imaging_only"
        assert img_res["final_score"] == pytest.approx(0.45)
        assert img_res["screening_positive"] is True
        assert img_res["risk_tier"] == "Moderate / Borderline Risk"
        assert img_res["discordance_detected"] is False

        clin_res = screener.screen(imaging_prob=None, clinical_prob=0.20)
        assert clin_res["mode"] == "clinical_only"
        assert clin_res["final_score"] == pytest.approx(0.20)
        assert clin_res["screening_positive"] is False
        assert clin_res["risk_tier"] == "Low Risk"
        assert clin_res["discordance_detected"] is False

    def test_risk_tier_boundaries(self):
        from src.fusion.model import categorise_risk

        assert categorise_risk(0.0) == "Low Risk"
        assert categorise_risk(0.349) == "Low Risk"
        assert categorise_risk(0.35) == "Moderate / Borderline Risk"
        assert categorise_risk(0.649) == "Moderate / Borderline Risk"
        assert categorise_risk(0.65) == "High Risk"
        assert categorise_risk(1.0) == "High Risk"

    def test_discordance_detection_symptomatic_and_silent(self):
        from src.fusion.model import HybridFusionScreener

        screener = HybridFusionScreener(discordance_threshold=0.35)

        # High clinical burden, low radiographic probability
        symptomatic = screener.screen(imaging_prob=0.15, clinical_prob=0.80)
        assert symptomatic["discordance_detected"] is True
        assert symptomatic["discordance_gap"] == pytest.approx(0.65)
        assert "Symptomatic / Functional Discordance" in symptomatic["discordance_note"]

        # High radiographic probability, low clinical symptom burden
        silent = screener.screen(imaging_prob=0.85, clinical_prob=0.20)
        assert silent["discordance_detected"] is True
        assert silent["discordance_gap"] == pytest.approx(0.65)
        assert "Silent Structural OA" in silent["discordance_note"]

    def test_invalid_inputs_raise_value_error(self):
        from src.fusion.model import HybridFusionScreener

        screener = HybridFusionScreener()

        with pytest.raises(ValueError):
            screener.screen(imaging_prob=None, clinical_prob=None)

        with pytest.raises(ValueError):
            screener.screen(imaging_prob=1.2, clinical_prob=0.5)

        with pytest.raises(ValueError):
            screener.screen(imaging_prob=0.5, clinical_prob=-0.1)

        with pytest.raises(ValueError):
            HybridFusionScreener(imaging_weight=0.0, clinical_weight=0.0)

    def test_meta_learner_hook(self):
        from src.fusion.model import HybridFusionScreener

        screener = HybridFusionScreener()
        probs_df = pd.DataFrame(
            {
                "imaging_prob": [0.1, 0.2, 0.8, 0.9, 0.15, 0.85],
                "clinical_prob": [0.2, 0.1, 0.7, 0.95, 0.25, 0.80],
            }
        )
        y = np.array([0, 0, 1, 1, 0, 1])

        screener.fit_meta_learner(probs_df, y)
        preds = screener.predict_meta(probs_df)
        assert preds.shape == (6,)
        assert np.all((preds >= 0.0) & (preds <= 1.0))

        res = screener.screen(
            imaging_prob=0.85, clinical_prob=0.80, use_meta_learner=True
        )
        assert res["mode"] == "multimodal"
        assert res["final_score"] > 0.5
