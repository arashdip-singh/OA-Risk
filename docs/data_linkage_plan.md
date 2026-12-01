# Data Linkage Plan

**Project:** OA-Detect — Osteoarthritis Risk Marker Screening  
**Phase:** 1 — Dataset Research and Linkage Design  
**Status:** Planned — to be implemented after data access is granted

---

## 1. Objective

Connect the OAI clinical (tabular) dataset and the OAI knee X-ray (imaging) dataset at the **participant level and knee level** to create a unified dataset suitable for training the OA-Detect hybrid fusion model.

The linkage must produce one record per **participant-knee-side** containing:
- Clinical features (from `AllClinical00.txt`)
- KL grade label (from `kxr_sq_bu00.txt`)
- Path to the corresponding pre-processed X-ray image crop

---

## 2. Available Linkage Keys

### 2.1 Primary Linkage Key

| Key | Source files | Description |
|---|---|---|
| `ID` | All clinical files + `kxr_sq_bu00.txt` | 7-digit unique participant identifier. Present in every OAI data file as the universal join key. |

### 2.2 Secondary Keys (for image file mapping)

| Key | Source | Description |
|---|---|---|
| `BARCDBU` | `kxr_sq_bu00.txt` | Boston University barcode — uniquely identifies a radiograph acquisition and maps to the DICOM directory name or filename |
| `READPRJ` | `kxr_sq_bu00.txt` | Reader project code — identifies the reading protocol; needed when multiple readings exist for the same image |
| `SIDE` | `kxr_sq_bu00.txt` | Knee side (Right / Left) — determines which knee half to extract from the bilateral DICOM |
| `V00VISITMO` | `kxr_sq_bu00.txt` | Visit month code (00 = baseline) — confirms the correct timepoint |

### 2.3 DICOM File Location Key

DICOM files in the NDA download are organised as:
```
<NDA_download_root>/
  <ParticipantID>/        ← matches `ID`
    <VisitCode>/          ← "00m" for baseline
      <SeriesFolder>/     ← contains the bilateral PA image
        <image>.dcm
```

The `BARCDBU` variable in `kxr_sq_bu00.txt` maps the radiographic reading record directly to the barcode label associated with the DICOM image.

---

## 3. Linkage Strategy

### 3.1 Step-by-Step Join Plan

```
Step 1 — Enrollment baseline
  enrollees.txt  →  filter: V00VISITMO == 00 (baseline)
  Result: 4,796 participant rows with cohort flags

Step 2 — Clinical features
  AllClinical00.txt  →  join on ID  →  add demographics,
  WOMAC, KOOS, injury history, BMI, age, sex, etc.
  Result: 4,796 × (n_features) participant feature table

Step 3 — Radiographic KL labels
  kxr_sq_bu00.txt  →  join on ID  →  add V00XRKLR, V00XRKLL
  and OARSI sub-features per knee side
  Result: up to 9,592 participant-knee rows (bilateral)

Step 4 — Image path mapping
  For each row in Step 3:
    image_path = f"data/xray/processed/{ID}_{SIDE}_V00.png"
  (after DICOM → PNG preprocessing; see Section 4)
  Result: each row has a local image file path

Step 5 — Final merged dataset
  Columns: ID | SIDE | clinical_features... | kl_grade | image_path
  Rows: one per participant-knee (up to 9,592 rows)
```

### 3.2 Entity-Relationship Diagram

```
  enrollees.txt           AllClinical00.txt       kxr_sq_bu00.txt
  ┌─────────────┐         ┌──────────────────┐    ┌────────────────────┐
  │ ID (PK)     │◄───────►│ ID (FK→PK)       │    │ ID (FK)            │
  │ SUBCOHORT   │         │ V00AGE           │    │ SIDE               │
  │ V00COHORT   │         │ V00SEX           │    │ BARCDBU            │
  └─────────────┘         │ V00BMI           │    │ READPRJ            │
                          │ V00WOMKP         │    │ V00XRKLR           │
                          │ V00WOMKS         │    │ V00XRKLL           │
                          │ V00WOMKF         │◄──►│ OARSI features...  │
                          │ V00KOOSPA        │    └────────┬───────────┘
                          │ V00KOOSSY        │             │
                          │ P01INJR/L        │             │ BARCDBU → DICOM path
                          │ P01KSURGR/L      │             ▼
                          │ V00GAISP         │    ┌────────────────────┐
                          └──────────────────┘    │ DICOM Image Files  │
                                                  │ <ID>/00m/<series>/ │
                                                  │ → Bilateral .dcm   │
                                                  │ → Crop → R + L PNG │
                                                  └────────────────────┘
```

---

## 4. Image Preprocessing Pipeline (Pre-Linkage)

Before the image path can be mapped into the merged dataset, raw bilateral DICOMs must be pre-processed into individual single-knee images.

### 4.1 DICOM → PNG Processing Steps

```
For each participant at baseline (V00):
  1. Load bilateral DICOM file using pydicom
  2. Extract pixel array → apply DICOM windowing (VOI LUT)
  3. Normalise pixel values to [0, 255] uint8
  4. Detect knee bounding boxes (heuristic or model-based)
  5. Crop: left half → left knee image; right half → right knee image
  6. Resize both crops to target size (224×224 for EfficientNet / ResNet)
  7. Save as:
       data/xray/train/<kl_grade>/<ID>_R_V00.png
       data/xray/train/<kl_grade>/<ID>_L_V00.png
```

> [!NOTE]
> Step 4 (bounding box detection) is a known challenge with OAI bilateral radiographs. The simplest approach is a midpoint vertical split (left half = left knee, right half = right knee in a PA bilateral image). A more robust approach uses a segmentation or detection model. This will be implemented in Phase 2 (Imaging EDA).

### 4.2 Output Directory Structure

```
data/xray/
  train/
    0/   ← KL grade 0 images (healthy)
    1/   ← KL grade 1
    2/   ← KL grade 2
    3/   ← KL grade 3
    4/   ← KL grade 4 (severe)
  validation/
    0/ 1/ 2/ 3/ 4/
  test/
    0/ 1/ 2/ 3/ 4/
```

This structure is compatible with `keras.preprocessing.image_dataset_from_directory` and `torchvision.datasets.ImageFolder`.

---

## 5. Final Merged Dataset Schema

After all linkage steps are complete, the working dataset will have the following structure:

```python
# One row per participant-knee (up to 9,592 rows)
merged_df.columns = [
    # --- Identifiers ---
    "ID",           # Participant ID (do NOT expose in app outputs)
    "SIDE",         # "R" or "L"

    # --- Demographics ---
    "V00AGE",
    "V00SEX",
    "V00BMI",
    "P02RACE",
    "SUBCOHORT",
    "V00SITE",

    # --- Pain / Symptoms ---
    "V00WOMKP",     # WOMAC Pain
    "V00WOMKS",     # WOMAC Stiffness
    "V00WOMKF",     # WOMAC Function
    "V00KOOSPA",    # KOOS Pain
    "V00KOOSSY",    # KOOS Symptoms
    "V00KOOSAD",    # KOOS ADL
    "V00KOOSSR",    # KOOS Sport/Rec
    "V00KOOSQL",    # KOOS QoL

    # --- Injury History ---
    "P01INJR",      # Right knee injury
    "P01INJL",      # Left knee injury
    "P01KSURGR",    # Right knee surgery
    "P01KSURGL",    # Left knee surgery
    "P01FKNEE",     # Family history

    # --- Physical Performance ---
    "V00GAISP",
    "V00CHAIR",

    # --- Label ---
    "KL_GRADE",     # 0–4 (derived from V00XRKLR or V00XRKLL based on SIDE)

    # --- Image ---
    "IMAGE_PATH",   # Relative path to cropped, preprocessed PNG
]
```

---

## 6. Train / Validation / Test Split Strategy

| Split | Proportion | Method | Notes |
|---|---|---|---|
| Train | 70% | Stratified by KL grade and SIDE | Avoids KL grade imbalance |
| Validation | 15% | Stratified by KL grade and SIDE | Used for hyperparameter tuning |
| Test | 15% | Stratified by KL grade and SIDE | Held out until final evaluation |

> [!IMPORTANT]
> The split **must be performed at the participant level** (by `ID`), not at the knee level. If participant 12345's right and left knee appear in both train and test sets, data leakage occurs. All rows sharing the same `ID` must be assigned to the same split.

### Recommended Split Implementation

```python
from sklearn.model_selection import GroupShuffleSplit

gss = GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=42)
train_val_idx, test_idx = next(gss.split(X, y, groups=df["ID"]))

# Second split: train / validation
gss2 = GroupShuffleSplit(n_splits=1, test_size=0.15/0.85, random_state=42)
train_idx, val_idx = next(gss2.split(X[train_val_idx], y[train_val_idx],
                                      groups=df["ID"].iloc[train_val_idx]))
```

---

## 7. Class Imbalance Considerations

The OAI dataset has an unequal distribution of KL grades at baseline. Expected approximate distribution:

| KL Grade | Expected prevalence | Notes |
|---|---|---|
| 0 | ~40–45% | Healthy / no OA |
| 1 | ~20–25% | Doubtful |
| 2 | ~20–25% | Mild OA |
| 3 | ~8–12% | Moderate OA |
| 4 | ~2–5% | Severe OA |

**Strategies to address imbalance (Phase 3–4):**
- Weighted cross-entropy loss (weight inversely proportional to class frequency)
- Oversampling minority classes (grades 3 and 4) via augmentation
- Binary simplification: OA positive (KL ≥ 2) vs. OA negative (KL ≤ 1) for the clinical risk model

---

## 8. Data Provenance Log Template

This log must be completed when data is downloaded and stored:

```
OA-Detect Data Provenance Log
==============================
Download date:          [DATE]
Downloaded by:          [NAME / INSTITUTION]
NDA data release:       [VERSION]
Files downloaded:
  - AllClinical00.txt   SHA256: [HASH]
  - kxr_sq_bu00.txt     SHA256: [HASH]
  - Enrollees.txt       SHA256: [HASH]
  - [X-ray DICOMs]      Count: [N] files, Total size: [GB]
Storage location:       [SECURE_PATH]
Access credential:      NDA account [USERNAME]
DUC reference:          [DUC_ID]
IRB determination:      [IRB_REF / EXEMPTION_NUMBER]
```

---

## 9. Privacy and De-identification Rules

| Rule | Implementation |
|---|---|
| `ID` is never displayed in Streamlit outputs | Mask or hash before display |
| `IMAGE_PATH` is a local path only | Never transmitted or logged externally |
| `V00SITE` is aggregated, not used individually | Site identifiers must not be used to narrow identification |
| No date variables in outputs | Acquisition dates are for internal tracking only |
| No free-text fields in outputs | OAI does not publish free text, but confirm in data dictionary |
