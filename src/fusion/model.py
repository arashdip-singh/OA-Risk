"""
Hybrid Late-Fusion Model — OA-Detect Phase 4
==============================================
Combines out-of-sample probabilities from:
  1. Phase 3A Imaging CNN (EfficientNetB0, KL >= 2 probability)
  2. Phase 3B Clinical ML Pipeline (Random Forest / LR / XGBoost)

Supports multimodal weighted fusion, automatic single-modality fallbacks
(imaging_only / clinical_only), clinical-radiographic discordance detection,
and a future-ready supervised meta-learner hook for matched OAI cohorts.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_IMAGING_WEIGHT: float = 0.65
DEFAULT_CLINICAL_WEIGHT: float = 0.35
DEFAULT_DECISION_THRESHOLD: float = 0.40
DEFAULT_DISCORDANCE_THRESHOLD: float = 0.35

LOW_RISK_CUTOFF: float = 0.35
HIGH_RISK_CUTOFF: float = 0.65


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _validate_prob(value: float | None, name: str) -> float | None:
    """Validate that an optional probability is finite and within [0.0, 1.0]."""
    if value is None:
        return None
    prob = float(value)
    if not np.isfinite(prob) or prob < 0.0 or prob > 1.0:
        raise ValueError(
            f"{name} must be a finite probability in [0.0, 1.0], got {value!r}."
        )
    return prob


def categorise_risk(score: float) -> str:
    """
    Map a continuous OA risk probability in [0, 1] to a screening tier.

    Tiers:
      - ``< 0.35``          → ``"Low Risk"``
      - ``0.35 <= s < 0.65`` → ``"Moderate / Borderline Risk"``
      - ``>= 0.65``         → ``"High Risk"``
    """
    prob = _validate_prob(score, "score")
    assert prob is not None
    if prob < LOW_RISK_CUTOFF:
        return "Low Risk"
    if prob < HIGH_RISK_CUTOFF:
        return "Moderate / Borderline Risk"
    return "High Risk"


# ---------------------------------------------------------------------------
# Hybrid Fusion Engine
# ---------------------------------------------------------------------------

class HybridFusionScreener:
    """
    Late-fusion screening engine combining imaging and clinical probabilities.
    """

    def __init__(
        self,
        imaging_weight: float = DEFAULT_IMAGING_WEIGHT,
        clinical_weight: float = DEFAULT_CLINICAL_WEIGHT,
        decision_threshold: float = DEFAULT_DECISION_THRESHOLD,
        discordance_threshold: float = DEFAULT_DISCORDANCE_THRESHOLD,
    ) -> None:
        if imaging_weight < 0.0 or clinical_weight < 0.0:
            raise ValueError("Modality weights must be non-negative.")
        total_w = imaging_weight + clinical_weight
        if total_w <= 0.0:
            raise ValueError("At least one modality weight must be positive.")

        if not (0.0 <= decision_threshold <= 1.0):
            raise ValueError("decision_threshold must be in [0.0, 1.0].")
        if not (0.0 < discordance_threshold <= 1.0):
            raise ValueError("discordance_threshold must be in (0.0, 1.0].")

        # Normalize weights so they always sum to 1.0
        self.imaging_weight: float = float(imaging_weight / total_w)
        self.clinical_weight: float = float(clinical_weight / total_w)
        self.decision_threshold: float = float(decision_threshold)
        self.discordance_threshold: float = float(discordance_threshold)
        self.meta_learner: LogisticRegression | None = None

    def screen(
        self,
        imaging_prob: float | None = None,
        clinical_prob: float | None = None,
        use_meta_learner: bool = False,
    ) -> dict[str, Any]:
        """
        Compute fused OA screening score, risk tier, and discordance status.

        Automatically selects:
          - ``multimodal`` when both probabilities are provided
          - ``imaging_only`` when clinical_prob is None
          - ``clinical_only`` when imaging_prob is None
        """
        img_p = _validate_prob(imaging_prob, "imaging_prob")
        clin_p = _validate_prob(clinical_prob, "clinical_prob")

        if img_p is None and clin_p is None:
            raise ValueError(
                "At least one of imaging_prob or clinical_prob must be provided."
            )

        discordance_detected = False
        discordance_gap: float | None = None
        discordance_note: str | None = None

        if img_p is not None and clin_p is not None:
            mode = "multimodal"
            if use_meta_learner:
                if self.meta_learner is None:
                    raise RuntimeError(
                        "Meta-learner has not been fitted yet. Call fit_meta_learner() first."
                    )
                meta_X = pd.DataFrame(
                    [{"imaging_prob": img_p, "clinical_prob": clin_p}]
                )
                final_score = float(self.meta_learner.predict_proba(meta_X)[0, 1])
                img_w_used = None
                clin_w_used = None
            else:
                final_score = float(
                    self.imaging_weight * img_p + self.clinical_weight * clin_p
                )
                img_w_used = self.imaging_weight
                clin_w_used = self.clinical_weight

            discordance_gap = float(abs(img_p - clin_p))
            if discordance_gap >= self.discordance_threshold:
                discordance_detected = True
                if clin_p > img_p:
                    discordance_note = (
                        "Symptomatic / Functional Discordance: High clinical symptom "
                        "burden despite mild/absent radiographic changes."
                    )
                else:
                    discordance_note = (
                        "Silent Structural OA: Radiographic joint changes present "
                        "with low reported symptoms."
                    )
        elif img_p is not None:
            mode = "imaging_only"
            final_score = img_p
            img_w_used = 1.0
            clin_w_used = 0.0
        else:
            assert clin_p is not None
            mode = "clinical_only"
            final_score = clin_p
            img_w_used = 0.0
            clin_w_used = 1.0

        return {
            "mode": mode,
            "final_score": float(final_score),
            "screening_positive": bool(final_score >= self.decision_threshold),
            "decision_threshold": self.decision_threshold,
            "risk_tier": categorise_risk(final_score),
            "imaging_prob": img_p,
            "clinical_prob": clin_p,
            "imaging_weight_used": img_w_used,
            "clinical_weight_used": clin_w_used,
            "discordance_detected": discordance_detected,
            "discordance_gap": discordance_gap,
            "discordance_note": discordance_note,
        }

    def fit_meta_learner(
        self,
        probs_df: pd.DataFrame,
        y: np.ndarray,
        C: float = 1.0,
    ) -> LogisticRegression:
        """
        Future-ready supervised late-fusion meta-learner hook.

        Designed for matched institutional OAI cohorts (AllClinical00 +
        kxr_sq_bu00) where paired out-of-fold imaging and clinical
        probabilities share the same participant-knee ground truth.
        """
        required_cols = ["imaging_prob", "clinical_prob"]
        missing = [c for c in required_cols if c not in probs_df.columns]
        if missing:
            raise ValueError(f"probs_df missing required columns: {missing}")

        X_meta = probs_df[required_cols].astype(float)
        if ((X_meta < 0.0) | (X_meta > 1.0)).any().any() or X_meta.isna().any().any():
            raise ValueError("All meta-learner probabilities must be finite and in [0, 1].")

        y_arr = np.asarray(y, dtype=int).ravel()
        if len(X_meta) != len(y_arr):
            raise ValueError("probs_df and y must have the same number of rows.")

        meta_clf = LogisticRegression(C=C, max_iter=1000, random_state=42)
        meta_clf.fit(X_meta, y_arr)
        self.meta_learner = meta_clf
        return meta_clf

    def predict_meta(self, probs_df: pd.DataFrame) -> np.ndarray:
        """Predict fused OA probabilities using the fitted meta-learner."""
        if self.meta_learner is None:
            raise RuntimeError(
                "Meta-learner has not been fitted yet. Call fit_meta_learner() first."
            )
        X_meta = probs_df[["imaging_prob", "clinical_prob"]].astype(float)
        return np.asarray(self.meta_learner.predict_proba(X_meta)[:, 1], dtype=float)


def fuse(
    imaging_prob: float | None = None,
    clinical_prob: float | None = None,
    imaging_weight: float = DEFAULT_IMAGING_WEIGHT,
    clinical_weight: float = DEFAULT_CLINICAL_WEIGHT,
    decision_threshold: float = DEFAULT_DECISION_THRESHOLD,
) -> dict[str, Any]:
    """Convenience functional wrapper around HybridFusionScreener.screen()."""
    screener = HybridFusionScreener(
        imaging_weight=imaging_weight,
        clinical_weight=clinical_weight,
        decision_threshold=decision_threshold,
    )
    return screener.screen(imaging_prob=imaging_prob, clinical_prob=clinical_prob)
