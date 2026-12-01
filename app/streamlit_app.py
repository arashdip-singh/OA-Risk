"""
OA-Detect: Dark-Teal Glassmorphic Medical SaaS Dashboard — Phase 5
===================================================================
Integrates:
  - Phase 3A: EfficientNetB0 X-ray binary OA classifier (.keras)
  - Phase 3B: Clinical ML pipeline (.joblib + feature schema)
  - Phase 4 : HybridFusionScreener (late fusion + discordance detection)

Launch with:
    streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import io
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

# ── Suppress TF / matplotlib startup noise ────────────────────────────────────
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

_mpl_dir = PROJECT_ROOT / ".cache" / "matplotlib"
_mpl_dir.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_mpl_dir))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
import streamlit as st

from src.clinical.model import load_model as load_clinical_model
from src.clinical.model import predict as predict_clinical
from src.clinical.preprocessing import BASELINE_FEATURES
from src.fusion.model import HybridFusionScreener, categorise_risk
from src.imaging.model import load_model as load_imaging_model
from src.imaging.model import predict as predict_imaging


# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------

MODELS_DIR = PROJECT_ROOT / "models"
CLINICAL_MODEL_PATH = MODELS_DIR / "clinical_best_model.joblib"
CLINICAL_SCHEMA_PATH = MODELS_DIR / "clinical_feature_schema.json"
CLINICAL_METRICS_PATH = MODELS_DIR / "clinical_metrics.json"
IMAGING_MODEL_PATH = MODELS_DIR / "imaging_efficientnet_b0.keras"
IMAGING_METRICS_PATH = MODELS_DIR / "imaging_metrics.json"
LOCAL_TEST_XRAY_DIR = Path(r"C:\Dataset\test")

NAV_OPTIONS = [
    "🏠 Home",
    "📋 1. Symptoms",
    "🩻 2. X-ray Scan",
    "📊 3. Risk Report",
]

st.set_page_config(
    page_title="OA-Detect | Smart Knee OA Screening",
    page_icon="🦴",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------------------------
# Custom CSS & Visual Components (Dark-Teal Glassmorphic SaaS Theme)
# ---------------------------------------------------------------------------

def inject_custom_css() -> None:
    """Inject dark-teal glassmorphic SaaS CSS and hide left sidebar."""
    st.markdown(
        """
        <style>
        /* Hide left sidebar completely */
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }

        /* Deep slate app background & top header blend */
        [data-testid="stAppViewContainer"] {
            background: radial-gradient(circle at top right, #0f2942 0%, #0b1120 45%, #0b1120 100%);
            color: #f8fafc;
        }
        [data-testid="stHeader"] {
            background: rgba(11, 17, 32, 0.75);
            backdrop-filter: blur(8px);
        }

        /* Proper top spacing so navbar is never clipped by Streamlit toolbar */
        .block-container {
            padding-top: 2.5rem !important;
            padding-bottom: 2.5rem;
            max-width: 1240px;
        }

        /* Typography */
        h1, h2, h3, h4, p, label, span {
            color: #f8fafc;
        }

        /* Top Navbar shell */
        .top-nav-brand {
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 0.2rem 0;
        }
        .top-nav-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #f8fafc;
            letter-spacing: -0.02em;
            line-height: 1.15;
        }
        .top-nav-sub {
            font-size: 0.78rem;
            color: #38bdf8;
            font-weight: 500;
        }
        .status-pill {
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid #334155;
            border-radius: 999px;
            padding: 0.42rem 0.85rem;
            font-size: 0.80rem;
            font-weight: 600;
            color: #e2e8f0;
            text-align: center;
            white-space: nowrap;
        }

        /* Hero Banner */
        .hero-banner {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.95) 0%, rgba(14, 116, 144, 0.45) 55%, rgba(20, 184, 166, 0.30) 100%);
            border: 1px solid rgba(56, 189, 248, 0.30);
            padding: 2.1rem 2.3rem;
            border-radius: 16px;
            margin-bottom: 1.25rem;
            box-shadow: 0 12px 32px rgba(2, 6, 23, 0.45);
            backdrop-filter: blur(12px);
        }
        .hero-banner h1 {
            margin: 0 0 0.45rem 0;
            font-size: 2.05rem;
            font-weight: 700;
            color: #f8fafc;
        }
        .hero-banner p {
            margin: 0;
            font-size: 1.02rem;
            color: #cbd5e1;
            max-width: 740px;
            line-height: 1.5;
        }

        /* Elevated Glass Cards */
        .glass-card {
            background: rgba(17, 24, 39, 0.78);
            border: 1px solid #334155;
            border-radius: 14px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 4px 18px rgba(2, 6, 23, 0.30);
            backdrop-filter: blur(10px);
            height: 100%;
            transition: border-color 0.2s ease, transform 0.2s ease;
        }
        .glass-card:hover {
            border-color: #14b8a6;
        }
        .glass-card h4 {
            margin: 0 0 0.45rem 0;
            color: #f8fafc;
            font-size: 1.02rem;
            font-weight: 600;
        }
        .glass-card p {
            margin: 0;
            color: #94a3b8;
            font-size: 0.90rem;
            line-height: 1.48;
        }
        .kpi-value {
            font-size: 1.75rem;
            font-weight: 700;
            color: #2dd4bf;
            margin: 0.25rem 0;
        }

        /* Step Progress Bar */
        .step-bar {
            display: flex;
            gap: 0.75rem;
            margin: 0.5rem 0 1.25rem 0;
            flex-wrap: wrap;
        }
        .step-pill {
            flex: 1;
            min-width: 180px;
            padding: 0.62rem 1rem;
            border-radius: 12px;
            font-size: 0.88rem;
            font-weight: 600;
            text-align: center;
            border: 1px solid #334155;
            background: rgba(17, 24, 39, 0.65);
            color: #94a3b8;
        }
        .step-pill.active {
            background: rgba(14, 165, 233, 0.16);
            border-color: #0ea5e9;
            color: #38bdf8;
        }
        .step-pill.done {
            background: rgba(20, 184, 166, 0.16);
            border-color: #14b8a6;
            color: #2dd4bf;
        }

        /* Risk Banners (High contrast dark-teal palette) */
        .risk-banner {
            border-radius: 14px;
            padding: 1.2rem 1.4rem;
            margin: 0.75rem 0 1rem 0;
            border: 1px solid transparent;
        }
        .risk-low {
            background: rgba(6, 78, 59, 0.45);
            border-color: #10b981;
            color: #d1fae5;
        }
        .risk-mod {
            background: rgba(120, 53, 15, 0.45);
            border-color: #f59e0b;
            color: #fef3c7;
        }
        .risk-high {
            background: rgba(127, 29, 29, 0.48);
            border-color: #ef4444;
            color: #fee2e2;
        }

        /* Auto-calculated BMI Pill */
        .bmi-pill {
            display: inline-block;
            padding: 0.38rem 0.9rem;
            border-radius: 999px;
            background: rgba(14, 165, 233, 0.16);
            color: #38bdf8;
            font-weight: 600;
            font-size: 0.88rem;
            border: 1px solid rgba(56, 189, 248, 0.45);
            margin-top: 0.35rem;
        }

        /* Buttons, Expanders, Form & Metrics Polish */
        .stButton > button {
            border-radius: 12px !important;
            font-weight: 600 !important;
            transition: all 0.18s ease !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #0ea5e9 0%, #14b8a6 100%) !important;
            border: none !important;
            color: #04121f !important;
        }
        .stButton > button[kind="secondary"] {
            background: rgba(30, 41, 59, 0.85) !important;
            border: 1px solid #334155 !important;
            color: #e2e8f0 !important;
        }
        .stButton > button[kind="secondary"]:hover {
            border-color: #38bdf8 !important;
            color: #ffffff !important;
        }
        [data-testid="stForm"],
        [data-testid="stExpander"] {
            background: rgba(17, 24, 39, 0.72) !important;
            border: 1px solid #334155 !important;
            border-radius: 14px !important;
        }
        [data-testid="stMetric"] {
            background: rgba(17, 24, 39, 0.78);
            border: 1px solid #334155;
            border-radius: 14px;
            padding: 0.9rem 1.1rem;
        }
        [data-testid="stMetricValue"] {
            color: #2dd4bf !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_top_navbar() -> str:
    """Render sleek horizontal Top Navigation Bar (brand + 4 nav pills + case status + reset)."""
    current = st.session_state.get("nav_page", "🏠 Home")
    clin_p = st.session_state.get("clinical_prob")
    img_p = st.session_state.get("imaging_prob")

    c_brand, c_nav, c_status = st.columns([2.1, 4.7, 2.4], vertical_alignment="center")

    with c_brand:
        st.markdown(
            """
            <div class="top-nav-brand">
                <div class="top-nav-title">🦴 OA-Detect</div>
                <div class="top-nav-sub">AI Knee Osteoarthritis Screening</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c_nav:
        n_cols = st.columns(4)
        for idx, opt in enumerate(NAV_OPTIONS):
            btn_type = "primary" if current == opt else "secondary"
            if n_cols[idx].button(opt, key=f"top_nav_{idx}", type=btn_type, use_container_width=True):
                if current != opt:
                    navigate_to(opt)

    with c_status:
        s_col, r_col = st.columns([2.2, 1.0], vertical_alignment="center")
        sym_txt = "✅" if clin_p is not None else "⏳"
        xr_txt = "✅" if img_p is not None else "⏳"
        s_col.markdown(
            f'<div class="status-pill">Symptoms: {sym_txt} | X-ray: {xr_txt}</div>',
            unsafe_allow_html=True,
        )
        if r_col.button("Reset", key="top_reset_btn", use_container_width=True):
            reset_case_state()
            st.rerun()

    st.markdown("<hr style='border:0; border-top:1px solid #1e293b; margin:0.65rem 0 1rem 0;'>", unsafe_allow_html=True)
    return current


def render_step_progress(current_page: str) -> None:
    """Render a clean 3-step screening progress bar."""
    clin_done = st.session_state.get("clinical_prob") is not None
    img_done = st.session_state.get("imaging_prob") is not None
    rep_done = st.session_state.get("fusion_result") is not None

    def _cls(is_active: bool, is_done: bool) -> str:
        if is_active:
            return "active"
        if is_done:
            return "done"
        return ""

    s1 = _cls(current_page == "📋 1. Symptoms", clin_done)
    s2 = _cls(current_page == "🩻 2. X-ray Scan", img_done)
    s3 = _cls(current_page == "📊 3. Risk Report", rep_done)

    i1 = "✅" if clin_done and current_page != "📋 1. Symptoms" else ("🔵" if current_page == "📋 1. Symptoms" else "1️⃣")
    i2 = "✅" if img_done and current_page != "🩻 2. X-ray Scan" else ("🔵" if current_page == "🩻 2. X-ray Scan" else "2️⃣")
    i3 = "✅" if rep_done and current_page != "📊 3. Risk Report" else ("🔵" if current_page == "📊 3. Risk Report" else "3️⃣")

    st.markdown(
        f"""
        <div class="step-bar">
            <div class="step-pill {s1}">{i1} Step 1: Symptoms</div>
            <div class="step-pill {s2}">{i2} Step 2: X-ray Scan</div>
            <div class="step-pill {s3}">{i3} Step 3: Risk Report</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _risk_guidance(tier: str) -> str:
    """Return plain-English guidance for a risk tier."""
    if tier == "High Risk":
        return (
            "Indicators suggest elevated likelihood of knee osteoarthritis (KL ≥ 2). "
            "Consider scheduling an orthopedic or primary care evaluation for formal clinical confirmation."
        )
    if tier == "Moderate / Borderline Risk":
        return (
            "Borderline or mixed indicators detected. Early lifestyle measures, targeted physiotherapy, "
            "and routine clinical follow-up are recommended."
        )
    return (
        "Current indicators suggest low likelihood of radiographic knee osteoarthritis (KL < 2). "
        "Maintain regular low-impact activity and healthy joint habits."
    )


def _render_risk_card(tier: str, prob: float, title: str = "Estimated OA Risk") -> None:
    """Render a color-coded dark-glass risk card with plain-English guidance."""
    pct = f"{prob * 100:.1f}%"
    if tier == "High Risk":
        css_cls, icon = "risk-high", "🔴"
    elif tier == "Moderate / Borderline Risk":
        css_cls, icon = "risk-mod", "🟡"
    else:
        css_cls, icon = "risk-low", "🟢"

    st.markdown(
        f"""
        <div class="risk-banner {css_cls}">
            <div style="font-size:1.15rem; font-weight:700; margin-bottom:0.3rem;">
                {icon} {title}: {tier} ({pct})
            </div>
            <div style="font-size:0.94rem; opacity:0.95;">{_risk_guidance(tier)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Cached Artifact Loaders (Preserved)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="Loading clinical ML pipeline...")
def get_clinical_artifacts() -> tuple[Any | None, dict[str, Any] | None, str | None]:
    """Load trained clinical pipeline (.joblib) and feature schema (.json)."""
    if not CLINICAL_MODEL_PATH.exists():
        return None, None, f"Missing clinical model: {CLINICAL_MODEL_PATH}"
    if not CLINICAL_SCHEMA_PATH.exists():
        return None, None, f"Missing clinical schema: {CLINICAL_SCHEMA_PATH}"
    try:
        model = load_clinical_model(CLINICAL_MODEL_PATH)
        with open(CLINICAL_SCHEMA_PATH, "r", encoding="utf-8") as f:
            schema = json.load(f)
        return model, schema, None
    except Exception as exc:
        return None, None, f"Failed to load clinical artifacts: {exc}"


@st.cache_resource(show_spinner="Loading EfficientNetB0 X-ray model...")
def get_imaging_model() -> tuple[Any | None, str | None]:
    """Load trained EfficientNetB0 Keras model (.keras)."""
    if not IMAGING_MODEL_PATH.exists():
        return None, f"Missing imaging model: {IMAGING_MODEL_PATH}"
    try:
        model = load_imaging_model(IMAGING_MODEL_PATH)
        return model, None
    except Exception as exc:
        return None, f"Failed to load imaging model: {exc}"


@st.cache_data
def load_json_file(path_str: str) -> dict[str, Any] | None:
    """Safely load a JSON metrics file."""
    path = Path(path_str)
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Session State & Helpers (Preserved)
# ---------------------------------------------------------------------------

def init_session_state() -> None:
    """Initialise persistent case variables across all 4 dashboard pages."""
    defaults: dict[str, Any] = {
        "case_id": "",
        "knee_side": "Right",
        "clinical_prob": None,
        "clinical_inputs": None,
        "clinical_risk_tier": None,
        "imaging_prob": None,
        "xray_filename": None,
        "imaging_risk_tier": None,
        "fusion_result": None,
        "nav_page": "🏠 Home",
        "_redirect_page": None,
        "clinical_preset": None,
        "xray_preview_bytes": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    if st.session_state.get("_redirect_page"):
        st.session_state["nav_page"] = st.session_state["_redirect_page"]
        st.session_state["_redirect_page"] = None


def navigate_to(page_name: str) -> None:
    """Programmatically switch pages cleanly via redirect before rerun."""
    st.session_state["_redirect_page"] = page_name
    st.rerun()


def reset_case_state() -> None:
    """Clear current patient/case predictions from session state."""
    for key in (
        "case_id",
        "clinical_prob",
        "clinical_inputs",
        "clinical_risk_tier",
        "imaging_prob",
        "xray_filename",
        "imaging_risk_tier",
        "fusion_result",
        "clinical_preset",
        "xray_preview_bytes",
    ):
        st.session_state[key] = "" if key == "case_id" else None
    st.session_state["knee_side"] = "Right"


def preprocess_uploaded_xray(pil_img: Image.Image) -> np.ndarray:
    """
    Convert an uploaded PIL image to EfficientNetB0-ready (224, 224, 3) float32
    array in [0, 255] (grayscale-normalized -> 3-channel RGB, NO /255.0).
    """
    gray = pil_img.convert("L")
    rgb = gray.convert("RGB")
    resized = rgb.resize((224, 224), resample=Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32)
    return arr


# ---------------------------------------------------------------------------
# Page 1: Home
# ---------------------------------------------------------------------------

def page_home() -> None:
    """Render sleek dark-teal Home page."""
    st.markdown(
        """
        <div class="hero-banner">
            <h1>🦴 Smart Knee Osteoarthritis Screening</h1>
            <p>
                Combine everyday knee symptoms with AI radiograph analysis in two simple steps
                to screen for early osteoarthritis markers (KL ≥ 2) and receive a unified report.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_cta, _ = st.columns([1.5, 3.5])
    with c_cta:
        if st.button("Start New Screening →", type="primary", use_container_width=True):
            navigate_to("📋 1. Symptoms")

    st.markdown("#### Guided 3-Step Workflow")
    w1, w2, w3 = st.columns(3)
    with w1:
        st.markdown(
            """
            <div class="glass-card">
                <h4>Step 1: Quick Symptoms</h4>
                <p>Answer 8 simple questions — or click a one-click patient preset — to estimate
                clinical osteoarthritis risk in seconds.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with w2:
        st.markdown(
            """
            <div class="glass-card">
                <h4>Step 2: X-ray Upload</h4>
                <p>Drop in a knee X-ray image (.png/.jpg) or test with a built-in OAI sample scan
                powered by EfficientNetB0.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with w3:
        st.markdown(
            """
            <div class="glass-card">
                <h4>Step 3: Hybrid Risk Score</h4>
                <p>Review your combined screening tier, check for symptom vs X-ray discordance,
                and download your screening report.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### Validated AI Benchmarks")
    img_metrics = load_json_file(str(IMAGING_METRICS_PATH))
    clin_metrics = load_json_file(str(CLINICAL_METRICS_PATH))

    img_auc = (
        f"{img_metrics['test_metrics']['roc_auc']*100:.1f}%"
        if img_metrics and "test_metrics" in img_metrics
        else "86.7%"
    )
    img_n = (
        f"{img_metrics['test_metrics']['n_samples']:,} held-out X-rays"
        if img_metrics and "test_metrics" in img_metrics
        else "1,656 held-out X-rays"
    )
    best_name = clin_metrics.get("best_model_name", "random_forest") if clin_metrics else "random_forest"
    clin_acc = (
        f"{clin_metrics['test_metrics'][best_name]['accuracy']*100:.1f}%"
        if clin_metrics and "test_metrics" in clin_metrics
        else "97.4%"
    )
    clin_n = (
        f"{clin_metrics['test_metrics'][best_name]['n_samples']} held-out records"
        if clin_metrics and "test_metrics" in clin_metrics
        else "116 held-out records"
    )

    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            f"""
            <div class="glass-card">
                <h4>🩻 X-ray ROC-AUC</h4>
                <div class="kpi-value">{img_auc}</div>
                <p>EfficientNetB0 · {img_n}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="glass-card">
                <h4>📋 Clinical Accuracy</h4>
                <div class="kpi-value">{clin_acc}</div>
                <p>Random Forest · {clin_n}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            """
            <div class="glass-card">
                <h4>⚖️ Multimodal Late Fusion</h4>
                <div class="kpi-value">Hybrid + Safe</div>
                <p>Single-modality fallback & discordance alerts</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")
    with st.expander("ℹ️ Clinical & Dataset Notes", expanded=False):
        st.markdown(
            """
            - **Medical Screening Disclaimer:** OA-Detect is a research and screening-support
              prototype only. It is **not** a certified medical device and must **not** be used
              as a standalone clinical diagnosis.
            - **Imaging Cohort (Phase 3A):** Trained and evaluated on the public OAI-derived
              Knee Osteoarthritis X-ray dataset (`train`: 5,778 | `val`: 826 | `test`: 1,656).
              The overlapping `auto_test` split was strictly excluded to prevent participant leakage.
            - **Clinical Benchmark (Phase 3B):** Trained and evaluated on the public Kaggle HEARM
              knee pain clinical benchmark (`772` records, `30` clean baseline features; `10`
              post-baseline follow-up/adherence columns excluded to prevent leakage).
            - **Fusion Architecture (Phase 4):** Because the public imaging and clinical cohorts
              do not share participant IDs, OA-Detect combines both outputs via weighted late fusion
              with automatic single-modality fallback and discordance flagging.
            """
        )


# ---------------------------------------------------------------------------
# Page 2: 1. Symptoms
# ---------------------------------------------------------------------------

def _build_preset_defaults(schema: dict[str, Any], preset_key: str | None) -> dict[str, Any]:
    """Build baseline feature defaults from training medians/modes or a named preset."""
    num_schema = schema["numeric"]
    cat_schema = schema["categorical"]

    vals: dict[str, Any] = {}
    for col, meta in num_schema.items():
        vals[col] = int(round(meta["median"])) if meta["is_binary"] else float(round(meta["median"], 2))
    for col, meta in cat_schema.items():
        vals[col] = int(meta["mode"])

    overrides: dict[str, dict[str, Any]] = {
        "healthy": {
            "Age": 38.0,
            "Height_cm": 170.0,
            "Weight_kg": 66.0,
            "BMI": 22.84,
            "VAS": 3.15,
            "WOMAC_Pain": 6.80,
            "WOMAC_Function": 25.00,
            "ROM": 134.50,
            "Morning_Stiffness": 4.50,
            "Disease_Duration_Months": 4.0,
            "Swelling": 0,
            "Previous_Knee_Injury": 0,
            "Previous_Surgery": 0,
            "NSAID": 0,
            "Exercise_Frequency": 4.5,
            "Pain_Catastrophizing": 16.0,
        },
        "moderate": {
            "Age": 54.0,
            "Height_cm": 164.0,
            "Weight_kg": 76.5,
            "BMI": 28.44,
            "VAS": 5.60,
            "WOMAC_Pain": 12.65,
            "WOMAC_Function": 43.56,
            "ROM": 122.91,
            "Morning_Stiffness": 19.74,
            "Swelling": 0,
            "Previous_Knee_Injury": 0,
            "NSAID": 1,
        },
        "severe": {
            "Age": 68.0,
            "Height_cm": 160.0,
            "Weight_kg": 86.0,
            "BMI": 33.59,
            "VAS": 8.20,
            "WOMAC_Pain": 17.10,
            "WOMAC_Function": 60.50,
            "ROM": 104.00,
            "Morning_Stiffness": 38.00,
            "Disease_Duration_Months": 48.0,
            "Swelling": 1,
            "Previous_Knee_Injury": 1,
            "Previous_Surgery": 1,
            "NSAID": 1,
            "Exercise_Frequency": 1.0,
            "Pain_Catastrophizing": 34.0,
        },
    }

    if preset_key in overrides:
        for k, v in overrides[preset_key].items():
            if k in num_schema:
                min_v = float(round(num_schema[k]["min"], 2))
                max_v = float(round(num_schema[k]["max"], 2))
                vals[k] = v if num_schema[k]["is_binary"] else min(max_v, max(min_v, float(v)))
            else:
                vals[k] = v
    return vals


def page_clinical() -> None:
    """Render beginner-friendly clinical assessment with 1-click presets."""
    render_step_progress("📋 1. Symptoms")
    st.title("📋 Step 1: Quick Symptom Check")

    model, schema, err = get_clinical_artifacts()
    if err or model is None or schema is None:
        st.error(err or "Clinical model artifacts could not be loaded.")
        return

    num_schema = schema["numeric"]
    cat_schema = schema["categorical"]

    st.markdown("**Quick-fill with a patient preset** (auto-fills all 30 clinical fields):")
    p1, p2, p3 = st.columns(3)
    if p1.button("🟢 Healthy Knee", use_container_width=True):
        st.session_state["clinical_preset"] = "healthy"
        st.rerun()
    if p2.button("🟡 Moderate Pain", use_container_width=True):
        st.session_state["clinical_preset"] = "moderate"
        st.rerun()
    if p3.button("🔴 Severe Symptoms", use_container_width=True):
        st.session_state["clinical_preset"] = "severe"
        st.rerun()

    defaults = _build_preset_defaults(schema, st.session_state.get("clinical_preset"))

    with st.form("clinical_assessment_form"):
        st.markdown("#### Everyday Knee & Body Inputs")
        c1, c2 = st.columns(2)

        def _slider(container, col_name: str, label: str, step: float = 0.5) -> float:
            meta = num_schema[col_name]
            min_v = float(round(meta["min"], 2))
            max_v = float(round(meta["max"], 2))
            def_v = min(max_v, max(min_v, float(defaults[col_name])))
            return float(
                container.slider(label, min_value=min_v, max_value=max_v, value=def_v, step=step)
            )

        inputs: dict[str, Any] = {}

        with c1:
            d1, d2 = c1.columns(2)
            knee_side_choice = d1.selectbox(
                "Assessed Knee Side",
                options=["Right", "Left"],
                index=0 if st.session_state["knee_side"] == "Right" else 1,
            )
            inputs["Gender"] = int(
                d2.selectbox(
                    "Sex / Gender",
                    options=[0, 1],
                    index=int(defaults["Gender"]),
                    format_func=lambda v: "Female" if v == 0 else "Male",
                )
            )
            inputs["Age"] = _slider(c1, "Age", "Age (years)", step=1.0)
            h_meta, w_meta = num_schema["Height_cm"], num_schema["Weight_kg"]
            inputs["Height_cm"] = float(
                c1.number_input(
                    "Height (cm)",
                    min_value=float(round(h_meta["min"], 2)),
                    max_value=float(round(h_meta["max"], 2)),
                    value=float(defaults["Height_cm"]),
                    step=0.01,
                    format="%.2f",
                )
            )
            inputs["Weight_kg"] = float(
                c1.number_input(
                    "Weight (kg)",
                    min_value=float(round(w_meta["min"], 2)),
                    max_value=float(round(w_meta["max"], 2)),
                    value=float(defaults["Weight_kg"]),
                    step=0.01,
                    format="%.2f",
                )
            )
            raw_bmi = inputs["Weight_kg"] / ((inputs["Height_cm"] / 100.0) ** 2)
            bmi_meta = num_schema["BMI"]
            inputs["BMI"] = float(
                min(round(bmi_meta["max"], 2), max(round(bmi_meta["min"], 2), round(raw_bmi, 2)))
            )
            st.markdown(
                f'<span class="bmi-pill">Auto-calculated BMI: {inputs["BMI"]:.1f} kg/m²</span>',
                unsafe_allow_html=True,
            )

        with c2:
            inputs["VAS"] = _slider(c2, "VAS", "Knee Pain Level (VAS 3–9)", step=0.1)
            inputs["Morning_Stiffness"] = _slider(
                c2, "Morning_Stiffness", "Morning Stiffness (minutes)", step=0.5
            )
            inputs["WOMAC_Function"] = _slider(
                c2, "WOMAC_Function", "Walking & Daily Activity Difficulty (WOMAC)", step=0.5
            )
            inputs["Previous_Knee_Injury"] = int(
                c2.toggle("Previous Knee Injury", value=bool(defaults["Previous_Knee_Injury"]))
            )
            st.session_state["case_id"] = c2.text_input(
                "Optional Case Label",
                value=st.session_state["case_id"],
                placeholder="e.g., CASE-001",
            )

        with st.expander(
            "⚙️ Advanced Medical Parameters (Auto-filled with clinical medians)",
            expanded=False,
        ):
            a1, a2 = st.columns(2)

            def _adv_num(container, col_name: str, label: str) -> None:
                meta = num_schema[col_name]
                if meta["is_binary"]:
                    inputs[col_name] = int(
                        container.checkbox(label, value=bool(defaults[col_name]))
                    )
                else:
                    min_v = float(round(meta["min"], 2))
                    max_v = float(round(meta["max"], 2))
                    def_v = min(max_v, max(min_v, float(defaults[col_name])))
                    inputs[col_name] = float(
                        container.number_input(
                            label,
                            min_value=min_v,
                            max_value=max_v,
                            value=def_v,
                            step=0.01,
                            format="%.2f",
                        )
                    )

            _adv_num(a1, "ROM", "Knee Range of Motion (degrees)")
            _adv_num(a1, "WOMAC_Pain", "WOMAC Pain Subscale")
            _adv_num(a1, "Disease_Duration_Months", "Symptom Duration (months)")
            _adv_num(a1, "Swelling", "Joint Swelling Present")
            _adv_num(a1, "Previous_Surgery", "Previous Knee Surgery")
            _adv_num(a1, "NSAID", "Current NSAID Use")
            _adv_num(a1, "Physical_Therapy", "Prior Physical Therapy")
            _adv_num(a1, "Diabetes", "Diabetes")
            _adv_num(a1, "Hypertension", "Hypertension")
            _adv_num(a1, "Smoking", "Current Smoker")

            _adv_num(a2, "Exercise_Frequency", "Exercise Frequency (sessions/wk)")
            _adv_num(a2, "Walking_Time", "Daily Walking Time (min)")
            _adv_num(a2, "Sleep_Duration", "Sleep Duration (hours)")
            _adv_num(a2, "PHQ9", "PHQ-9 Depression Score")
            _adv_num(a2, "GAD7", "GAD-7 Anxiety Score")
            _adv_num(a2, "Pain_Catastrophizing", "Pain Catastrophizing Score")
            _adv_num(a2, "Health_Literacy", "Health Literacy Score")
            _adv_num(a2, "Self_Management", "Self-Management Score")
            inputs["Education_Level"] = int(
                a2.selectbox(
                    "Education Level (1–4)",
                    options=cat_schema["Education_Level"]["values"],
                    index=cat_schema["Education_Level"]["values"].index(int(defaults["Education_Level"])),
                )
            )
            inputs["Occupation"] = int(
                a2.selectbox(
                    "Occupation Category (1–4)",
                    options=cat_schema["Occupation"]["values"],
                    index=cat_schema["Occupation"]["values"].index(int(defaults["Occupation"])),
                )
            )
            inputs["Sleep_Quality"] = int(
                a2.selectbox(
                    "Sleep Quality (1–3)",
                    options=cat_schema["Sleep_Quality"]["values"],
                    index=cat_schema["Sleep_Quality"]["values"].index(int(defaults["Sleep_Quality"])),
                )
            )

        submitted = st.form_submit_button(
            "🔍 Calculate Symptom Risk", type="primary", use_container_width=True
        )

    if submitted:
        st.session_state["knee_side"] = knee_side_choice
        ordered_row = {col: inputs[col] for col in BASELINE_FEATURES}
        input_df = pd.DataFrame([ordered_row])
        prob = float(predict_clinical(model, input_df)[0])
        tier = categorise_risk(prob)

        st.session_state["clinical_prob"] = prob
        st.session_state["clinical_inputs"] = ordered_row
        st.session_state["clinical_risk_tier"] = tier
        st.rerun()

    if st.session_state["clinical_prob"] is not None:
        st.markdown("---")
        prob = st.session_state["clinical_prob"]
        tier = st.session_state["clinical_risk_tier"]
        _render_risk_card(tier, prob, title="Clinical Symptom Risk")
        st.progress(min(max(prob, 0.0), 1.0))

        n1, n2 = st.columns([1.4, 1.4])
        with n1:
            if st.button("Next: Upload Knee X-ray →", type="primary", use_container_width=True):
                navigate_to("🩻 2. X-ray Scan")
        with n2:
            if st.button("View Risk Report Now →", use_container_width=True):
                navigate_to("📊 3. Risk Report")


# ---------------------------------------------------------------------------
# Page 3: 2. X-ray Scan
# ---------------------------------------------------------------------------

def _load_first_sample_from_grade(grade: str) -> tuple[Image.Image | None, str | None]:
    """Load the first PNG sample from C:\\Dataset\\test\\<grade> with masked ID."""
    grade_dir = LOCAL_TEST_XRAY_DIR / grade
    if not grade_dir.exists():
        return None, None
    files = sorted([f for f in grade_dir.iterdir() if f.suffix.lower() == ".png"])
    if not files:
        return None, None
    img = Image.open(files[0])
    return img, f"demo_sample_kl{grade}.png"


def page_xray() -> None:
    """Render clean two-column X-ray upload + 3 sample buttons & result preview."""
    render_step_progress("🩻 2. X-ray Scan")
    st.title("🩻 Step 2: Knee X-ray Scan")

    img_model, err = get_imaging_model()
    if err or img_model is None:
        st.error(err or "Imaging model could not be loaded.")
        return

    left_col, right_col = st.columns([1.15, 1.25], gap="large")

    selected_image: Image.Image | None = None
    source_name: str | None = None

    with left_col:
        st.markdown("#### Upload Radiograph")
        uploaded = st.file_uploader(
            "Drag & drop or browse a Knee X-ray (.png / .jpg / .jpeg)",
            type=["png", "jpg", "jpeg"],
        )

        if uploaded is not None:
            raw_bytes = uploaded.getvalue()
            selected_image = Image.open(io.BytesIO(raw_bytes))
            source_name = uploaded.name
        elif LOCAL_TEST_XRAY_DIR.exists():
            st.markdown("#### Or Try a Held-Out OAI Sample Scan")
            demo_grade: str | None = None
            if st.button("🟢 Sample: Healthy Knee (KL 0)", use_container_width=True):
                demo_grade = "0"
            if st.button("🟡 Sample: Mild OA (KL 2)", use_container_width=True):
                demo_grade = "2"
            if st.button("🔴 Sample: Severe OA (KL 4)", use_container_width=True):
                demo_grade = "4"

            if demo_grade is not None:
                selected_image, source_name = _load_first_sample_from_grade(demo_grade)
                if selected_image is None:
                    st.warning(f"No sample PNG found in {LOCAL_TEST_XRAY_DIR / demo_grade}.")

    if selected_image is not None and source_name is not None:
        preprocessed = preprocess_uploaded_xray(selected_image)

        buf = io.BytesIO()
        selected_image.convert("RGB").save(buf, format="PNG")
        st.session_state["xray_preview_bytes"] = buf.getvalue()

        with st.spinner("Analyzing radiograph with EfficientNetB0..."):
            res = predict_imaging(img_model, preprocessed)

        prob = float(res["probability"])
        tier = categorise_risk(prob)

        changed = (
            st.session_state.get("xray_filename") != source_name
            or st.session_state.get("imaging_prob") != prob
        )
        st.session_state["imaging_prob"] = prob
        st.session_state["xray_filename"] = source_name
        st.session_state["imaging_risk_tier"] = tier
        if changed:
            st.rerun()

    with right_col:
        if st.session_state["imaging_prob"] is not None:
            prob = st.session_state["imaging_prob"]
            tier = st.session_state["imaging_risk_tier"]

            if st.session_state.get("xray_preview_bytes"):
                st.image(
                    st.session_state["xray_preview_bytes"],
                    caption=f"Active Scan: {st.session_state['xray_filename']} (224×224 RGB)",
                    use_container_width=True,
                )

            _render_risk_card(tier, prob, title="Radiographic OA Risk (KL ≥ 2)")
            st.progress(min(max(prob, 0.0), 1.0))

            if st.button("View Combined Risk Report →", type="primary", use_container_width=True):
                navigate_to("📊 3. Risk Report")
        else:
            st.markdown(
                """
                <div class="glass-card">
                    <h4>🩻 Ready for Radiograph Analysis</h4>
                    <p>Upload a knee X-ray on the left or click one of the 3 sample knee scans
                    to run EfficientNetB0 inference and preview your radiographic OA probability.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Page 4: 3. Risk Report
# ---------------------------------------------------------------------------

def _build_markdown_report(
    fusion_res: dict[str, Any],
    case_id: str,
    knee_side: str,
    xray_filename: str | None,
) -> str:
    """Format a clean downloadable Markdown screening summary."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# OA-Detect — Osteoarthritis Risk Screening Report",
        "",
        f"- **Generated:** {timestamp}",
        f"- **Case Label:** {case_id or 'Unspecified'}",
        f"- **Knee Side:** {knee_side}",
        f"- **Fusion Mode:** `{fusion_res['mode']}`",
        f"- **Decision Threshold:** `{fusion_res['decision_threshold']:.2f}`",
        "",
        "## Screening Result",
        f"- **Final Hybrid Score:** **{fusion_res['final_score']*100:.1f}%**",
        f"- **Risk Tier:** **{fusion_res['risk_tier']}**",
        f"- **Screening Positive (≥ threshold):** {'Yes' if fusion_res['screening_positive'] else 'No'}",
        "",
        "## Modality Breakdown",
        "- **Clinical ML Probability:** "
        + (f"{fusion_res['clinical_prob']*100:.1f}%" if fusion_res["clinical_prob"] is not None else "Not provided"),
        "- **Imaging CNN Probability:** "
        + (f"{fusion_res['imaging_prob']*100:.1f}% ({xray_filename or 'uploaded'})"
           if fusion_res["imaging_prob"] is not None else "Not provided"),
        "",
    ]

    if fusion_res["discordance_detected"]:
        lines.extend(
            [
                "## Clinical–Radiographic Discordance Alert",
                f"- **Probability Gap:** {fusion_res['discordance_gap']*100:.1f}%",
                f"- **Interpretation:** {fusion_res['discordance_note']}",
                "",
            ]
        )

    lines.extend(
        [
            "---",
            "*Disclaimer: OA-Detect is a research prototype for screening support only "
            "and does not constitute a standalone clinical diagnosis.*",
        ]
    )
    return "\n".join(lines)


def page_report() -> None:
    """Render dark-teal executive risk report, discordance callout, and export."""
    render_step_progress("📊 3. Risk Report")
    st.title("📊 Step 3: Combined OA Risk Report")

    clin_p = st.session_state.get("clinical_prob")
    img_p = st.session_state.get("imaging_prob")

    if clin_p is None and img_p is None:
        st.info(
            "No screening results yet. Complete **📋 1. Symptoms** "
            "and/or **🩻 2. X-ray Scan** to generate your report."
        )
        b1, b2 = st.columns(2)
        if b1.button("Go to Step 1: Symptoms →", type="primary", use_container_width=True):
            navigate_to("📋 1. Symptoms")
        if b2.button("Go to Step 2: X-ray Scan →", use_container_width=True):
            navigate_to("🩻 2. X-ray Scan")
        return

    with st.expander("⚙️ Adjust Fusion Weights & Decision Threshold", expanded=False):
        c1, c2 = st.columns(2)
        img_w = c1.slider("Imaging Weight (multimodal)", 0.0, 1.0, 0.65, 0.05)
        clin_w = round(1.0 - img_w, 2)
        c1.caption(f"Clinical Weight (auto-complement): **{clin_w:.2f}**")
        thresh = c2.slider("Screening Decision Threshold", 0.10, 0.90, 0.40, 0.05)

    screener = HybridFusionScreener(
        imaging_weight=img_w,
        clinical_weight=clin_w,
        decision_threshold=thresh,
    )
    fusion_res = screener.screen(imaging_prob=img_p, clinical_prob=clin_p)
    st.session_state["fusion_result"] = fusion_res

    _render_risk_card(
        fusion_res["risk_tier"],
        fusion_res["final_score"],
        title=f"Combined Screening Result ({fusion_res['mode'].replace('_', ' ').title()})",
    )
    st.progress(min(max(fusion_res["final_score"], 0.0), 1.0))

    if fusion_res["discordance_detected"]:
        st.warning(
            f"⚠️ **Clinical–Radiographic Discordance Alert** "
            f"(Gap: {fusion_res['discordance_gap']*100:.1f}%): "
            f"{fusion_res['discordance_note']}"
        )

    st.markdown("### Modality Breakdown")
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            f"""
            <div class="glass-card">
                <h4>📋 Symptom Score</h4>
                <div class="kpi-value">{f"{clin_p*100:.1f}%" if clin_p is not None else "Not Run"}</div>
                <p>Clinical ML pipeline</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"""
            <div class="glass-card">
                <h4>🩻 X-ray Score</h4>
                <div class="kpi-value">{f"{img_p*100:.1f}%" if img_p is not None else "Not Run"}</div>
                <p>EfficientNetB0 radiograph CNN</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m3:
        decision_txt = "Screening Positive" if fusion_res["screening_positive"] else "Screening Negative"
        st.markdown(
            f"""
            <div class="glass-card">
                <h4>⚖️ Combined Hybrid Score</h4>
                <div class="kpi-value">{fusion_res['final_score']*100:.1f}%</div>
                <p>{decision_txt} (threshold {thresh*100:.0f}%)</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")

    # Dark-themed comparison chart blending cleanly with #0B1120 / #111827
    labels, values, colors = [], [], []
    if clin_p is not None:
        labels.append("Symptoms (Clinical ML)")
        values.append(clin_p * 100)
        colors.append("#38bdf8")
    if img_p is not None:
        labels.append("X-ray (EfficientNetB0)")
        values.append(img_p * 100)
        colors.append("#f59e0b")
    labels.append("Combined Hybrid Score")
    values.append(fusion_res["final_score"] * 100)
    colors.append("#14b8a6" if not fusion_res["screening_positive"] else "#ef4444")

    fig, ax = plt.subplots(figsize=(7.5, 2.5))
    fig.patch.set_facecolor("#111827")
    ax.set_facecolor("#111827")
    bars = ax.barh(labels, values, color=colors, height=0.52)
    ax.axvline(
        thresh * 100,
        color="#f8fafc",
        linestyle="--",
        linewidth=1.2,
        label=f"Screening Threshold ({thresh*100:.0f}%)",
    )
    ax.set_xlim(0, 108)
    ax.set_xlabel("Estimated OA Risk Probability (%)", color="#cbd5e1")
    ax.tick_params(colors="#e2e8f0")
    for spine in ("bottom", "left"):
        ax.spines[spine].set_color("#334155")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    leg = ax.legend(loc="lower right", facecolor="#1e293b", edgecolor="#334155")
    for text in leg.get_texts():
        text.set_color("#f8fafc")
    for bar, val in zip(bars, values):
        ax.text(
            min(val + 1.5, 97),
            bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%",
            va="center",
            color="#f8fafc",
            fontweight="bold",
        )
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    report_md = _build_markdown_report(
        fusion_res=fusion_res,
        case_id=st.session_state.get("case_id", ""),
        knee_side=st.session_state.get("knee_side", "Right"),
        xray_filename=st.session_state.get("xray_filename"),
    )
    st.download_button(
        label="⬇️ Download Screening Report (.md)",
        data=report_md,
        file_name="oa_detect_screening_report.md",
        mime="text/markdown",
        type="primary",
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# Main Router
# ---------------------------------------------------------------------------

def main() -> None:
    """Initialise session state, inject styling, and route via top navbar."""
    init_session_state()
    inject_custom_css()
    mode = render_top_navbar()

    if mode == "🏠 Home":
        page_home()
    elif mode == "📋 1. Symptoms":
        page_clinical()
    elif mode == "🩻 2. X-ray Scan":
        page_xray()
    elif mode == "📊 3. Risk Report":
        page_report()


if __name__ == "__main__":
    main()
