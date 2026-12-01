"""
OA-Detect: Osteoarthritis Risk Marker Screening
================================================
Project entry point.

Usage:
    python main.py

This script verifies the environment and prints project status.
No model training is performed at this stage.
"""

import sys
import os

# ── Suppress noisy startup warnings ──────────────────────────────────────────
# TF oneDNN info messages go to stderr; suppress them before any import.
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")   # ERROR only
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")  # disable oneDNN info msgs

# Matplotlib: point config dir to a writable location inside the project so
# it never tries to write to a potentially read-only home directory.
_mpl_dir = os.path.join(os.path.dirname(__file__), ".cache", "matplotlib")
os.makedirs(_mpl_dir, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", _mpl_dir)


def check_environment() -> dict:
    """
    Verify that core dependencies are importable and report versions.

    Returns:
        dict: Mapping of library name to version string or error message.
    """
    checks = {}

    libraries = [
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("sklearn", "scikit-learn"),
        ("tensorflow", "tensorflow"),
        ("cv2", "opencv-python"),
        ("streamlit", "streamlit"),
        ("matplotlib", "matplotlib"),
        ("joblib", "joblib"),
    ]

    for module_name, display_name in libraries:
        try:
            mod = __import__(module_name)
            version = getattr(mod, "__version__", "unknown")
            checks[display_name] = f"✅  {version}"
        except ImportError:
            checks[display_name] = "❌  NOT INSTALLED"

    return checks


def print_banner() -> None:
    """Print the OA-Detect project banner."""
    banner = """
╔══════════════════════════════════════════════════════════╗
║          OA-Detect: Osteoarthritis Risk Screening        ║
║                  Hybrid AI/ML Prototype                  ║
║              Phase 0 — Project Initialisation            ║
╚══════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_project_structure() -> None:
    """Print an overview of the project layout."""
    structure = """
Project Structure:
  OA-Detect/
  ├── data/
  │   ├── clinical/          ← Structured patient records (not committed)
  │   └── xray/
  │       ├── train/         ← Training X-ray images (not committed)
  │       ├── validation/    ← Validation images (not committed)
  │       └── test/          ← Test images (not committed)
  ├── models/                ← Saved model artefacts (not committed)
  ├── notebooks/             ← Jupyter exploration notebooks
  ├── src/                   ← Core source modules
  ├── app/                   ← Streamlit web application
  ├── reports/               ← Generated reports and figures
  ├── tests/                 ← Unit tests
  ├── main.py                ← This file
  ├── requirements.txt       ← Python dependencies
  ├── README.md              ← Project documentation
  └── .gitignore             ← Version control exclusions
"""
    print(structure)


def main() -> None:
    """Run environment verification and project status summary."""
    print_banner()

    print("Python version:", sys.version)
    print("Working directory:", os.getcwd())
    print()

    print("── Dependency Check ──────────────────────────────────────")
    env = check_environment()
    for lib, status in env.items():
        print(f"  {lib:<20} {status}")
    print()

    print_project_structure()

    print("── Next Steps ────────────────────────────────────────────")
    print("  1. Activate your virtual environment.")
    print("  2. Run: pip install -r requirements.txt")
    print("  3. Launch the dashboard: streamlit run app/streamlit_app.py")
    print("  4. Open notebooks/ for data exploration.")
    print()
    print("Status: Phase 0 — Initialisation complete. No models trained.")
    print("═" * 58)


if __name__ == "__main__":
    main()
