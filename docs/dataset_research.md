# OAI Dataset Research

**Project:** OA-Detect — Osteoarthritis Risk Marker Screening  
**Phase:** 1 — Dataset Research  
**Primary Source:** [https://nda.nih.gov/oai](https://nda.nih.gov/oai)  
**Secondary Source:** [https://www.oaiknowledgebase.com](https://www.oaiknowledgebase.com)  
**Status:** Research complete — awaiting access approval before download

---

## 1. Study Overview

The **Osteoarthritis Initiative (OAI)** is a multi-center, longitudinal, prospective observational study funded by the U.S. National Institutes of Health (NIH) and private partners. It is one of the largest and most comprehensive OA datasets publicly available for research.

| Attribute | Detail |
|---|---|
| **Study type** | Multi-centre longitudinal prospective observational cohort |
| **Total enrolled** | **4,796 participants** |
| **Age range at baseline** | 45–79 years |
| **Follow-up duration** | Up to 8 years (baseline + 7 annual visits) |
| **Clinical sites** | 4 US centres |
| **Data custodian** | NIH NIMH Data Archive (NDA) |
| **Official access portal** | [https://nda.nih.gov/oai](https://nda.nih.gov/oai) |

### 1.1 Clinical Sites

| Site | Location |
|---|---|
| University of Maryland | Baltimore, MD |
| The Ohio State University | Columbus, OH |
| University of Pittsburgh | Pittsburgh, PA |
| Memorial Hospital of Rhode Island / Brown University | Pawtucket, RI |

---

## 2. Cohort Design

Participants were enrolled into three mutually exclusive subcohorts based on baseline knee status:

| Subcohort | n | Criteria |
|---|---|---|
| **Progression** | 1,389 | Symptomatic radiographic tibiofemoral OA in ≥1 knee at baseline |
| **Incidence** | 3,285 | No symptomatic radiographic OA, but ≥1 high-risk factor (obesity, prior injury, family history, frequent symptoms, etc.) |
| **Control** | 122 | No symptoms, no radiographic OA, no major risk factors |

> [!NOTE]
> For OA-Detect Phase 1, all three subcohorts are relevant. The Progression subcohort provides labelled OA cases; the Incidence subcohort provides high-risk cases useful for binary risk classification; the Control subcohort provides healthy reference participants.

---

## 3. Available Data Modalities

### 3.1 Clinical / Tabular Data

Structured participant data collected at each visit via standardised questionnaires, physical examinations and clinical assessments.

**Primary file:** `AllClinical00.txt` (baseline; `AllClinical01.txt`–`AllClinical11.txt` for follow-ups)  
**Secondary enrollment file:** `Enrollees.sas7bdat` / `enrollees.txt`

**Format:** ASCII pipe-delimited `.txt` files and SAS `.sas7bdat` files  
**Visit codes:** `V00` = baseline (enrollment), `V01` = 12-month, `V02` = 24-month, ... `V11` = 96-month

### 3.2 Knee X-ray Radiograph Data

Bilateral posterior-anterior (PA) fixed-flexion knee radiographs acquired at each annual visit using a standardised Synaflexer positioning frame.

**Semi-quantitative reading file (Boston University):** `kxr_sq_bu00.txt` (baseline)  
**Format:** ASCII `.txt` files for grading scores; DICOM `.dcm` for raw images  
**Coverage:** Both knees (right and left) for each participant at each visit

### 3.3 MRI Data (Out-of-scope for Phase 1)

3T MRI knee sequences (DESS, TSE-IW) acquired annually. Includes MOAKS semi-quantitative scores. This modality is significantly larger in file size and is deferred to a later project phase.

---

## 4. Clinical Features Available at Baseline (V00)

> [!IMPORTANT]
> Variable names below are drawn from documented OAI data dictionaries and published research. The authoritative source is the OAI Variable Guide, available after NDA access approval. Variable names should always be verified against the actual data dictionary before use in code.

### 4.1 Demographics and Anthropometrics

| Feature | Likely Variable(s) | Description |
|---|---|---|
| Participant ID | `ID` | Unique 7-digit numeric participant identifier |
| Age | `V00AGE` | Age in years at baseline |
| Sex | `V00SEX` | Sex (coded: 1=Male, 2=Female per data dictionary) |
| Race/Ethnicity | `P02RACE` | Self-reported racial background |
| Height | `P01HEIGHT` | Height in cm (or mm — verify units in dictionary) |
| Weight | `P01WEIGHT` | Weight in kg |
| BMI | `V00BMI` | Body mass index (kg/m²) |
| Study site | `V00SITE` | Clinical site identifier (1–4) |
| Subcohort | `SUBCOHORT` or `V00COHORT` | Progression / Incidence / Control flag |

### 4.2 Pain and Symptom Questionnaires

**WOMAC (Western Ontario and McMaster Universities OA Index)**  
Assessed for the most symptomatic knee. Scale: 0–100 (higher = worse).

| Feature | Likely Variable(s) | Description |
|---|---|---|
| WOMAC Pain | `V00WOMKP` | Pain subscale total score |
| WOMAC Stiffness | `V00WOMKS` | Stiffness subscale total score |
| WOMAC Function | `V00WOMKF` | Physical function subscale total score |

**KOOS (Knee injury and Osteoarthritis Outcome Score)**  
Extends WOMAC with sport/recreation and QoL subscales. Scale: 0–100 (higher = better).

| Feature | Likely Variable(s) | Description |
|---|---|---|
| KOOS Pain | `V00KOOSPA` | Pain subscale |
| KOOS Symptoms | `V00KOOSSY` | Symptoms subscale |
| KOOS ADL | `V00KOOSAD` | Activities of daily living |
| KOOS Sport/Rec | `V00KOOSSR` | Sport and recreation function |
| KOOS QoL | `V00KOOSQL` | Knee-related quality of life |

### 4.3 Injury and Medical History

| Feature | Likely Variable(s) | Description |
|---|---|---|
| Prior knee injury (right) | `P01INJR` | History of right knee injury |
| Prior knee injury (left) | `P01INJL` | History of left knee injury |
| Prior knee surgery (right) | `P01KSURGR` | Prior surgery on right knee |
| Prior knee surgery (left) | `P01KSURGL` | Prior surgery on left knee |
| Family history of OA | `P01FHIP`, `P01FKNEE` | Family history (hip/knee OA) |
| Comorbidities | `V00CHARLSON` | Charlson Comorbidity Index |

### 4.4 Physical Function Tests

| Feature | Variable Pattern | Description |
|---|---|---|
| Gait speed | `V00GAISP` | 20-metre walk test (m/s) |
| Chair stand | `V00CHAIR` | 5x chair stand time (seconds) |
| Balance | `V00STBAL` | Standing balance test |

---

## 5. Radiographic Grading Features at Baseline (V00)

**Source file:** `kxr_sq_bu00.txt` (Boston University reading centre)

### 5.1 Kellgren-Lawrence (KL) Grade

The standard overall OA severity classification from plain radiographs.

| Grade | Interpretation |
|---|---|
| 0 | No radiographic features of OA |
| 1 | Doubtful narrowing; possible osteophytic lipping |
| 2 | Definite osteophytes; possible joint space narrowing |
| 3 | Multiple osteophytes; definite narrowing; some sclerosis |
| 4 | Large osteophytes; marked narrowing; severe sclerosis; possible deformity |

| Feature | Likely Variable(s) | Description |
|---|---|---|
| KL Grade — Right Knee | `V00XRKLR` | KL grade for right tibiofemoral compartment |
| KL Grade — Left Knee | `V00XRKLLL` | KL grade for left tibiofemoral compartment |
| Participant barcode | `BARCDBU` | Links radiograph reading to image file |
| Reading project | `READPRJ` | Reader project/protocol identifier |

### 5.2 OARSI Semi-Quantitative Features (also in `kxr_sq_bu00.txt`)

| Feature | Description | Scale |
|---|---|---|
| Medial JSN | Medial joint space narrowing | 0–3 |
| Lateral JSN | Lateral joint space narrowing | 0–3 |
| Medial osteophytes (femur) | Medial femoral osteophyte grade | 0–3 |
| Medial osteophytes (tibia) | Medial tibial osteophyte grade | 0–3 |
| Lateral osteophytes | Lateral compartment osteophyte grade | 0–3 |

> [!WARNING]
> Exact column names for OARSI sub-features (e.g., JSN right medial, JSN left lateral) must be verified in the official `kxr_sq_bu00` data dictionary after access is granted. Variable names reported in published literature may reflect a specific release version.

---

## 6. Data Formats and File Sizes

| Data Type | Format | Estimated Size |
|---|---|---|
| Clinical ASCII files (all visits) | Pipe-delimited `.txt` | ~100–500 MB total |
| Clinical SAS files | `.sas7bdat` | ~100–500 MB total |
| Baseline X-ray DICOM images | `.dcm` | ~15–30 MB per image |
| Baseline X-ray DICOMs (all 4,796 participants) | `.dcm` | ~100–200 GB |
| Full MRI dataset (all visits, all sequences) | `.dcm` | Several TB |
| Data dictionaries and documentation | PDF / Excel | < 100 MB |

> [!TIP]
> For Phase 1, only the **clinical ASCII files** and **baseline (V00) X-ray DICOMs** are needed. This represents a tractable ~200 GB subset rather than several TB.

---

## 7. Recommended Baseline Subset for OA-Detect

| Component | Files | Rows | Use |
|---|---|---|---|
| Clinical features | `AllClinical00.txt`, `Enrollees.txt` | ~4,796 | Feature matrix for clinical model |
| KL grades + OARSI | `kxr_sq_bu00.txt` | ~9,592 (bilateral) | Labels for CNN + fusion |
| Baseline X-ray DICOMs | NDA image download (V00 only) | ~9,592 images | CNN training input |

---

## 8. Sources

| Source | URL |
|---|---|
| OAI NDA Portal | https://nda.nih.gov/oai |
| OAI Knowledgebase | https://www.oaiknowledgebase.com |
| OAI Study Design (NIH) | https://www.nih.gov/research-training/accelerating-medicines-partnership/osteoarthritis |
| NIMH Data Archive | https://nda.nih.gov |


---

## 9. Phase 2 — Verified Local Imaging Dataset (2026-11-24)

> [!NOTE]
> This section documents the actual local dataset inspected on 2026-11-24. See `docs/phase2_imaging_inspection.md` for the full detailed report.

**Dataset root:** `C:\Dataset` (not copied to OneDrive project folder)  
**Inspection script:** `scratch_inspect_dataset.py` (read-only)

### 9.1 Structure
Four splits confirmed: `train`, `val`, `test`, `auto_test`. Each contains KL grade subfolders `0` through `4`.

### 9.2 Verified Image Counts

| Grade | train | val | test | auto_test | Total |
|---|---|---|---|---|---|
| 0 | 2,286 | 328 | 639 | 604 | 3,857 |
| 1 | 1,046 | 153 | 296 | 275 | 1,770 |
| 2 | 1,516 | 212 | 447 | 403 | 2,578 |
| 3 | 757 | 106 | 223 | 200 | 1,286 |
| 4 | 173 | 27 | 51 | 44 | 295 |
| **TOTAL** | **5,778** | **826** | **1,656** | **1,526** | **9,786** |

### 9.3 Key Verified Properties
- **Format:** `.png` only, 100% across all splits
- **Dimensions:** 224 × 224 pixels, 100% uniform
- **Color mode:** Grayscale (L), single channel
- **Filename pattern:** `<7-digit OAI ID><L|R>.png` in train/val/test; `<ID>_<n>.png` in auto_test
- **Corrupted files:** None detected (2,000 files sampled)

### 9.4 Data Leakage Finding
`test` and `auto_test` share all 811 participant IDs. These splits are NOT independent. Use `test` for final model evaluation; do not use both.

### 9.5 Binary Distribution
~57.7% KL<2 (negative), ~42.3% KL≥2 (positive) — consistent across all splits.
