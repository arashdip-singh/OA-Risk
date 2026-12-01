# OAI Dataset Schema Reference

**Project:** OA-Detect — Osteoarthritis Risk Marker Screening  
**Source:** OAI NIH NDA — Baseline Visit (V00)  
**Status:** Schema documented from official OAI publications and data dictionaries.

> [!WARNING]
> Variable names in this document are drawn from published OAI research, the OAI Knowledgebase, and confirmed data dictionary references. They represent the most accurate published information available without direct data access. After access is granted, all variable names **must be verified** against the actual downloaded data dictionary PDFs before use in production code. Variable names may differ slightly between OAI data release versions.

---

## 1. Dataset Inventory

### 1.1 Core Clinical Files (Baseline)

| File | Format | Description |
|---|---|---|
| `AllClinical00.txt` | Pipe-delimited ASCII | Comprehensive baseline clinical, demographic, and questionnaire data |
| `AllClinical00.sas7bdat` | SAS binary | Same as above in SAS format |
| `Enrollees.txt` | Pipe-delimited ASCII | Cohort enrollment, subcohort flag, eligibility indicators |

### 1.2 Radiographic Reading Files (Baseline)

| File | Format | Description |
|---|---|---|
| `kxr_sq_bu00.txt` | Pipe-delimited ASCII | Baseline semi-quantitative X-ray readings (Boston University reading centre) |
| `kxr_sq_bu00.sas7bdat` | SAS binary | Same as above in SAS format |

### 1.3 Image Files (Baseline X-ray)

| Component | Format | Description |
|---|---|---|
| Bilateral PA knee radiographs | DICOM `.dcm` | Raw bilateral fixed-flexion radiographs |
| File organisation | Directory tree by `ParticipantID / VisitCode / Series` | Standard DICOM hierarchy |

### 1.4 Documentation Files (included with download)

| File type | Contents |
|---|---|
| Data dictionary PDFs | Column names, data types, value labels, questionnaire mapping |
| Variable guide | Master cross-reference of all OAI variable names across visits |
| Protocol documents | Study design, examination procedures, acquisition protocols |

---

## 2. `AllClinical00.txt` — Key Column Schema

### 2.1 Identifiers and Cohort Variables

| Column | Type | Values / Range | Description |
|---|---|---|---|
| `ID` | Integer | 7-digit unique code | Participant unique identifier — primary key across all files |
| `V00SITE` | Integer | 1–4 | Clinical site (1=Maryland, 2=OSU, 3=Pittsburgh, 4=Rhode Island) |
| `V00AGE` | Float | 45–79 | Age in years at baseline |
| `V00SEX` | Integer | 1=Male, 2=Female | Sex at baseline |
| `P02RACE` | Integer | Coded categories | Self-reported race/ethnicity |
| `SUBCOHORT` | Integer | 1=Progression, 2=Incidence, 3=Control | Cohort assignment |
| `V00BMI` | Float | ~15–60 | Body mass index (kg/m²) |
| `P01HEIGHT` | Float | cm (verify units) | Standing height |
| `P01WEIGHT` | Float | kg (verify units) | Body weight |

### 2.2 WOMAC Questionnaire Variables (V00)

Scale range: 0–100 (higher = worse symptoms). Administered for the index (most symptomatic) knee.

| Column | Description | Scale |
|---|---|---|
| `V00WOMKP` | WOMAC Pain subscale total | 0–100 |
| `V00WOMKS` | WOMAC Stiffness subscale total | 0–100 |
| `V00WOMKF` | WOMAC Physical Function subscale total | 0–100 |

> [!NOTE]
> OAI stores WOMAC item-level responses (5 pain items, 2 stiffness items, 17 function items) as individual variables in addition to subscale totals. The subscale totals listed above are the most commonly used in ML feature sets.

### 2.3 KOOS Questionnaire Variables (V00)

Scale range: 0–100 (higher = better function / fewer symptoms).

| Column | Description | Scale |
|---|---|---|
| `V00KOOSPA` | KOOS Pain subscale | 0–100 |
| `V00KOOSSY` | KOOS Symptoms subscale | 0–100 |
| `V00KOOSAD` | KOOS Activities of Daily Living | 0–100 |
| `V00KOOSSR` | KOOS Sport and Recreation function | 0–100 |
| `V00KOOSQL` | KOOS Quality of Life | 0–100 |

### 2.4 Injury and Medical History Variables

| Column | Description | Type / Values |
|---|---|---|
| `P01INJR` | Right knee injury history | Binary (0/1 or Yes/No — verify coding) |
| `P01INJL` | Left knee injury history | Binary |
| `P01KSURGR` | Right knee prior surgery | Binary |
| `P01KSURGL` | Left knee prior surgery | Binary |
| `P01FKNEE` | Family history of knee OA | Binary |
| `V00CHARLSON` | Charlson Comorbidity Index | Integer (0+) |

### 2.5 Physical Performance Variables

| Column | Description | Units |
|---|---|---|
| `V00GAISP` | 20-metre walk test gait speed | m/s |
| `V00CHAIR` | 5x Chair Stand test time | seconds |
| `V00STBAL` | Standing balance time | seconds |

---

## 3. `kxr_sq_bu00.txt` — Key Column Schema

This file contains **bilateral** (per-knee-side) radiographic readings. Each participant appears in up to two rows — one for the right knee and one for the left — or lateral designation is encoded within columns.

### 3.1 Identifiers

| Column | Description |
|---|---|
| `ID` | Participant identifier — foreign key linking to `AllClinical00.txt` |
| `BARCDBU` | Boston University barcode — links the reading record to the DICOM image file |
| `READPRJ` | Reading project identifier — specifies the reader protocol version |
| `SIDE` | Knee side indicator (Right / Left — verify exact coding values) |
| `V00VISITMO` | Visit month code (00 = baseline) |

### 3.2 Kellgren-Lawrence (KL) Grade

| Column | Knee | Scale | Description |
|---|---|---|---|
| `V00XRKLR` | Right | 0–4 | KL grade for the right tibiofemoral joint |
| `V00XRKLL` | Left | 0–4 | KL grade for the left tibiofemoral joint |

> [!NOTE]
> Some OAI data releases use a single `SIDE`-indexed row per participant (one row per knee) with a single `V00XRKL` column. Others provide both right and left in the same row with `R`/`L` suffixes. Verify row structure after download by inspecting the actual file header.

### 3.3 OARSI Semi-Quantitative Features

Scale: 0–3 (0=absent, 1=mild, 2=moderate, 3=severe) for each compartment and feature.

| Feature category | Compartments covered | Description |
|---|---|---|
| Joint Space Narrowing (JSN) | Medial tibiofemoral, Lateral tibiofemoral | Per-compartment narrowing grade |
| Osteophytes (femur) | Medial, Lateral | Femoral osteophyte grade |
| Osteophytes (tibia) | Medial, Lateral | Tibial osteophyte grade |
| Attrition | Medial, Lateral | Bone attrition grade |
| Sclerosis | Medial, Lateral | Subchondral sclerosis grade |

> [!WARNING]
> OARSI sub-feature column names follow a pattern like `V00XRJSMR` (Joint Space Medial Right) but vary by data release. The specific column names **must be confirmed from the data dictionary** before use. Do not hard-code these names based on assumptions.

---

## 4. DICOM Image Metadata

Each baseline knee X-ray DICOM file contains standard DICOM header fields that map to clinical identifiers:

| DICOM Tag | Tag Number | OAI Mapping |
|---|---|---|
| Patient ID | (0010,0020) | Maps to OAI `ID` |
| Study Date | (0008,0020) | Baseline acquisition date |
| Series Description | (0008,103E) | Image type (e.g., "Bilateral PA Fixed Flexion") |
| Rows / Columns | (0028,0010) / (0028,0011) | Image pixel dimensions |
| Pixel Spacing | (0028,0030) | Physical spacing in mm/pixel |

### Key X-ray Acquisition Details

| Parameter | Value |
|---|---|
| Projection | Posterior-Anterior (PA) fixed-flexion |
| Positioning | Synaflexer frame (standardised across all sites) |
| Coverage | **Bilateral** (both knees in one image frame) |
| Modality | Radiograph (CR or DX) |
| Format | DICOM `.dcm` |

> [!IMPORTANT]
> OAI X-ray DICOMs contain **both knees in a single wide image**. ML workflows must split each bilateral radiograph into individual left and right knee crops before training or inference. This is a required preprocessing step documented in the imaging pipeline.

---

## 5. Data Types and Missing Values

| Data category | Typical missing value code | Notes |
|---|---|---|
| Clinical numeric | `.` (SAS null) or empty field | Standard SAS/ASCII convention |
| Clinical categorical | `9`, `99`, `999` | "Unknown" or "Not applicable" codes |
| KL grade | `9` | Unreadable or missing radiograph |
| WOMAC / KOOS | Partial completion flags | Available via item-level columns |

---

## 6. Data Release Versioning

OAI clinical data has been released in multiple versions over time. Variable names and coding can vary between versions:

| Version pattern | Example | Notes |
|---|---|---|
| Public Release v0.2.2 | Older format | Fewer follow-up visits |
| Public Release v1.2.1 | Mid-period release | Additional biomarker variables |
| Public Release ≥3.x | Current on NDA | Most complete; recommended for new projects |

> [!IMPORTANT]
> Always download the **latest available release** from the NDA portal. Record the exact version number in the project's data provenance log.

---

## 7. Python Loading Reference (Post-Access)

```python
import pandas as pd

# Clinical data (pipe-delimited)
clinical_df = pd.read_csv(
    "data/clinical/AllClinical00.txt",
    sep="|",
    low_memory=False,
    na_values=[".", "", " ", "9", "99", "999"]  # verify NA codes from dictionary
)

# Radiographic reading data
xray_grades_df = pd.read_csv(
    "data/clinical/kxr_sq_bu00.txt",
    sep="|",
    low_memory=False
)

# Enrollment file
enrollees_df = pd.read_csv(
    "data/clinical/Enrollees.txt",
    sep="|"
)

# SAS format (alternative)
import pyreadstat
clinical_df, meta = pyreadstat.read_sas7bdat("data/clinical/AllClinical00.sas7bdat")
```

> [!NOTE]
> `pyreadstat` must be installed: `pip install pyreadstat`. It is not currently in `requirements.txt` — add it when preparing for Phase 1 data loading.
