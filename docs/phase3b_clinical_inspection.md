# Phase 3B — Clinical Dataset Inspection & Schema Report

**Inspection date:** 2026-11-25  
**Dataset file:** `C:\Dataset\clinical\Mauritania_KneePain_772x40_Synthetic.csv`  
**Provenance:** Public Kaggle benchmark clinical dataset (*HEARM Knee Pain Recurrence Dataset*, synthetic 772×40 clinical tabular benchmark modeled on Mauritania Friendship Hospital knee pain cohort), used for Phase 3B prototype modeling while formal NIH NDA OAI clinical access is pending.  
**File format note:** Although named `.csv`, raw byte inspection (`PK\x03\x04...docProps/app.xml`) confirmed the file is an OpenXML `.xlsx` workbook and must be loaded with `pandas.read_excel(..., engine="openpyxl")` (with `.csv` fallback if converted).

---

## 1. Dataset Dimensions & Integrity

| Property | Observed Value |
|---|---|
| Rows (patient records) | **772** |
| Columns | **40** |
| Missing values | **0** across all 40 columns |
| Participant ID column | None present in this benchmark file |

---

## 2. Target Variable Selection

| Candidate Column | Values | Distribution | Decision |
|---|---|---|---|
| `KL_Grade` | `0, 1, 2, 3, 4` | `0`: 90, `1`: 291, `2`: 278, `3`: 101, `4`: 12 | **Selected Target** — mapped to binary `KL >= 2` (391 pos, 50.6%) vs `KL < 2` (381 neg, 49.4%) to match Phase 3A imaging endpoint. |
| `Recurrence` | `0, 1` | `0`: 249, `1`: 523 | **Excluded** (post-baseline outcome). |

---

## 3. Excluded Columns (Target & Post-Baseline Leakage)

To prevent data leakage when predicting baseline OA risk (`KL >= 2`), the following **10 columns** are strictly excluded from input features `X`:

| Column | Reason for Exclusion |
|---|---|
| `KL_Grade` | Target variable |
| `Followup_VAS` | Post-baseline follow-up pain measurement |
| `Recurrence` | Post-baseline knee pain recurrence outcome |
| `HealthEdu_Attendance` | Post-baseline program attendance |
| `Attendance_Rate` | Post-baseline program attendance rate |
| `Completion_Rate` | Post-baseline program completion rate |
| `Exercise_Adherence` | Post-baseline adherence outcome |
| `Medication_Adherence` | Post-baseline adherence outcome |
| `HealthEdu_Score` | Post-baseline education assessment |
| `Rehab_Sessions` | Post-baseline rehabilitation count |

---

## 4. Clean Baseline Predictor Features (30 Columns)

### Numeric / Binary Clinical Predictors (27)
- **Demographics & Anthropometrics:** `Age`, `Gender`, `Height_cm`, `Weight_kg`, `BMI`, `Smoking`
- **Medical & Knee History:** `Disease_Duration_Months`, `Previous_Knee_Injury`, `Previous_Surgery`, `Diabetes`, `Hypertension`
- **Clinical Symptoms & Function:** `VAS`, `WOMAC_Pain`, `WOMAC_Function`, `ROM`, `Morning_Stiffness`, `Swelling`
- **Baseline Treatments:** `NSAID`, `Physical_Therapy`
- **Lifestyle & Psychosocial:** `Exercise_Frequency`, `Walking_Time`, `Sleep_Duration`, `PHQ9`, `GAD7`, `Pain_Catastrophizing`, `Health_Literacy`, `Self_Management`

### Categorical Predictors (3)
- `Education_Level` (`1, 2, 3, 4`)
- `Occupation` (`1, 2, 3, 4`)
- `Sleep_Quality` (`1, 2, 3`)

---

## 5. Preprocessing & Split Strategy

- **Split:** Stratified 70% `train` (540) / 15% `val` (116) / 15% `test` (116), `random_state=42`.
- **Leak-free `ColumnTransformer`:** Fitted strictly on `train`:
  - Numeric: `SimpleImputer(strategy="median")` + `StandardScaler()`
  - Categorical: `SimpleImputer(strategy="most_frequent")` + `OneHotEncoder(handle_unknown="ignore")`
