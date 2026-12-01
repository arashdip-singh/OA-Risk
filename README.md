# OA-Detect — Osteoarthritis Risk Marker Screening

> **Status:** 🚧 Project Initialisation Phase — No models trained yet.

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Clinical Motivation](#2-clinical-motivation)
3. [System Architecture](#3-system-architecture)
4. [Project Structure](#4-project-structure)
5. [Technology Stack](#5-technology-stack)
6. [Development Phases](#6-development-phases)
7. [Getting Started](#7-getting-started)
8. [Running the Application](#8-running-the-application)
9. [Data Policy & Ethics](#9-data-policy--ethics)
10. [Contributing](#10-contributing)
11. [License](#11-license)

---

## 1. Project Overview

**OA-Detect** is a hybrid AI/ML research prototype designed for **Osteoarthritis (OA) risk marker screening**. It aims to assist clinicians by integrating two complementary diagnostic signals:

| Signal | Source | Model Type |
|---|---|---|
| Structured clinical features | Patient demographics, BMI, pain scores, lab results | Tabular ML (Scikit-learn) |
| Knee X-ray imaging | Radiographic knee images (DICOM/JPEG) | CNN (TensorFlow/Keras) |
| **Fusion output** | Combines both model predictions | Late-fusion ensemble |

The system is designed as a **decision-support tool** — it does not replace clinical judgement.

---

## 2. Clinical Motivation

Osteoarthritis is the most prevalent musculoskeletal disease globally, affecting over **500 million people**. Early detection and risk stratification are critical for:

- Delaying disease progression through lifestyle intervention.
- Prioritising imaging resources efficiently.
- Enabling personalised preventive care plans.

Traditional screening relies heavily on expensive imaging and manual radiologist review. OA-Detect aims to augment this process using AI-assisted risk scoring.

---

## 3. System Architecture

```
┌──────────────────────┐       ┌──────────────────────┐
│  Clinical Data Input │       │  Knee X-ray Input    │
│  (CSV / Form)        │       │  (JPEG / DICOM)      │
└────────┬─────────────┘       └──────────┬───────────┘
         │                                │
         ▼                                ▼
┌──────────────────────┐       ┌──────────────────────┐
│  Clinical ML Model   │       │  CNN Image Classifier │
│  (Scikit-learn)      │       │  (TensorFlow/Keras)  │
│  Risk Score [0–1]    │       │  KL Grade [0–4]      │
└────────┬─────────────┘       └──────────┬───────────┘
         │                                │
         └──────────────┬─────────────────┘
                        ▼
            ┌───────────────────────┐
            │   Fusion Model        │
            │   (Late Ensemble)     │
            │   Final Risk Score    │
            └───────────┬───────────┘
                        ▼
            ┌───────────────────────┐
            │   Streamlit Dashboard │
            │   Clinical Report     │
            └───────────────────────┘
```

---

## 4. Project Structure

```
OA-Detect/
│
├── data/
│   ├── clinical/           # Structured patient data (excluded from git)
│   └── xray/
│       ├── train/          # Training X-ray images (excluded from git)
│       ├── validation/     # Validation X-ray images (excluded from git)
│       └── test/           # Test X-ray images (excluded from git)
│
├── models/                 # Saved trained model artefacts (excluded from git)
│
├── notebooks/              # Exploratory Jupyter notebooks
│
├── src/                    # Core source modules
│   ├── __init__.py
│   ├── clinical/           # Clinical data pipeline
│   │   ├── __init__.py
│   │   ├── preprocessing.py
│   │   └── model.py
│   ├── imaging/            # X-ray image pipeline
│   │   ├── __init__.py
│   │   ├── preprocessing.py
│   │   └── model.py
│   └── fusion/             # Fusion model logic
│       ├── __init__.py
│       └── model.py
│
├── app/                    # Streamlit web application
│   ├── __init__.py
│   └── streamlit_app.py
│
├── reports/                # Generated reports and figures
│
├── tests/                  # Unit tests
│   ├── __init__.py
│   ├── test_clinical.py
│   └── test_imaging.py
│
├── main.py                 # Project entry point
├── requirements.txt        # Python dependencies
├── README.md               # This file
└── .gitignore              # Git exclusions
```

---

## 5. Technology Stack

| Category | Library | Purpose |
|---|---|---|
| Data manipulation | `pandas`, `numpy` | Feature engineering, data wrangling |
| Machine Learning | `scikit-learn` | Clinical risk model, preprocessing pipelines |
| Deep Learning | `tensorflow`, `keras` | CNN for X-ray classification |
| Computer Vision | `opencv-python`, `Pillow` | Image loading, augmentation, preprocessing |
| Visualisation | `matplotlib`, `seaborn` | EDA plots, ROC curves, confusion matrices |
| Web App | `streamlit` | Interactive clinical dashboard |
| Persistence | `joblib` | Model serialisation |
| Notebooks | `jupyterlab` | Exploration and experimentation |

---

## 6. Development Phases

| Phase | Description | Status |
|---|---|---|
| **Phase 0** | Project initialisation & structure | ✅ Complete |
| **Phase 1** | Data acquisition & EDA (clinical) | 🔜 Planned |
| **Phase 2** | Data acquisition & EDA (X-ray imaging) | 🔜 Planned |
| **Phase 3** | Clinical ML model development | 🔜 Planned |
| **Phase 4** | CNN image classification model | 🔜 Planned |
| **Phase 5** | Fusion model development | 🔜 Planned |
| **Phase 6** | Streamlit dashboard (full) | 🔜 Planned |
| **Phase 7** | Evaluation, reporting & validation | 🔜 Planned |

---

## 7. Getting Started

### Prerequisites

- Python 3.10 or higher
- pip

### Setup

**Step 1 — Clone the repository**
```bash
git clone <your-repo-url>
cd OA-Detect
```

**Step 2 — Create a virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

**Step 3 — Install dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Step 4 — Verify installation**
```bash
python main.py
```

---

## 8. Running the Application

**Launch the Streamlit dashboard:**
```bash
streamlit run app/streamlit_app.py
```

The app will open automatically at `http://localhost:8501`.

---

## 9. Data Policy & Ethics

> ⚠️ **This project does not include any real patient data.**

- No real, synthetic, or anonymised clinical datasets are bundled in this repository.
- All data directories are excluded from version control via `.gitignore`.
- Practitioners using this system must comply with applicable regulations (HIPAA, GDPR, local IRB requirements).
- The system is a **research prototype** and is **not certified for clinical use**.
- Model outputs must always be reviewed by a qualified clinician.

---

## 10. Contributing

Contributions are welcome. Please open an issue first to discuss proposed changes. All contributions must adhere to the project's data ethics policy.

---

## 11. License

This project is released for research and educational purposes. See `LICENSE` for details.

---

*OA-Detect is a research prototype. It is not a medical device and has not been validated for clinical deployment.*
