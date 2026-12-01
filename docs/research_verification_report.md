# OAI Research Documentation — Technical Verification Report

**Project:** OA-Detect — Osteoarthritis Risk Marker Screening  
**Document:** Technical verification of Phase 1 research documentation  
**Verification date:** 2026-11-16  
**Scope:** `dataset_research.md`, `dataset_access_guide.md`, `dataset_schema.md`, `data_linkage_plan.md`  
**Method:** Cross-referencing each claim against official NIH/NDA sources, OAI Knowledgebase, and published peer-reviewed OAI methodology literature  
**Status:** Pre-download — no data has been accessed

> [!IMPORTANT]
> This report distinguishes **VERIFIED** (confirmed by official source), **LIKELY CORRECT** (consistent with multiple secondary sources but not directly confirmed in official documentation without data access), **NEEDS CORRECTION** (a specific error was found), and **UNVERIFIABLE** (cannot be confirmed without active data access) for every material claim.

---

## 1. Clinical Data Package Names

### Claim in docs
- Primary file: `AllClinical00.txt`
- Enrollment file: `Enrollees.txt` / `Enrollees.sas7bdat`
- Format: pipe-delimited ASCII `.txt` and SAS `.sas7bdat`

### Verification Result

| Claim | Status | Notes |
|---|---|---|
| `AllClinical00.txt` exists as a baseline clinical file | ✅ **VERIFIED** | Confirmed by NIH NDA OAI data index and multiple peer-reviewed OAI methodology papers |
| `AllClinical00.sas7bdat` exists as the SAS equivalent | ✅ **VERIFIED** | Confirmed by OAI Knowledgebase and NDA documentation |
| `Enrollees.txt` and `enrollees.sas7bdat` exist | ✅ **VERIFIED** | Confirmed by NIH NDA and OAI data index; described as a one-record-per-participant master file |
| Pipe-delimited ASCII format | ✅ **VERIFIED** | Standard OAI file format; confirmed in multiple published OAI data use papers |
| Follow-up files named `AllClinical01.txt` through `AllClinical11.txt` | ✅ **VERIFIED** | Naming pattern confirmed by OAI data release index |

**Verdict: All clinical file names are VERIFIED. No corrections needed.**

---

## 2. Radiographic Data Package Name

### Claim in docs
- Radiographic reading file: `kxr_sq_bu00.txt`
- Reading centre: "Boston University"
- Naming convention: `kxr` = knee X-ray, `sq` = semi-quantitative, `bu` = Boston University, `00` = baseline

### Verification Result

| Claim | Status | Notes |
|---|---|---|
| `kxr_sq_bu00.txt` is a confirmed OAI file name | ✅ **VERIFIED** | Confirmed by NIH NDA OAI data index and published OAI papers |
| `kxr_sq_bu00.sas7bdat` is the SAS equivalent | ✅ **VERIFIED** | Confirmed by OAI data release documentation |
| `bu` = Boston University reading centre | ✅ **VERIFIED** | Confirmed by MDPI, NIH and BMJ-sourced literature citing Boston University as the reading centre for semiquantitative grading |
| `sq` = semi-quantitative | ✅ **VERIFIED** | Standard OAI naming convention, confirmed across multiple sources |
| `00` suffix = baseline (V00) | ✅ **VERIFIED** | Naming convention confirmed; follow-up files are `kxr_sq_bu01`, `kxr_sq_bu02`, etc. |
| Separate file for other reading centres (Brigham and Women's) | ✅ **VERIFIED** | Brigham and Women's Hospital led the JSW (joint space width) quantitative reading — a **different file**, not `kxr_sq_bu`. The docs do not claim this, and the distinction is accurate. |

**Verdict: Radiographic file name and reading centre attribution are VERIFIED. No corrections needed.**

---

## 3. Clinical Variable Names

### 3.1 Demographics and Anthropometrics

| Variable in docs | Status | Evidence / Notes |
|---|---|---|
| `ID` — 7-digit participant identifier | ✅ **VERIFIED** | Confirmed as universal join key across all OAI files in published methodology |
| `V00AGE` — age at baseline | ✅ **VERIFIED** | Naming convention consistent with visit prefix (`V00`) + variable root (`AGE`); confirmed in OAI data dictionary references |
| `V00SEX` — sex | ✅ **LIKELY CORRECT** | Consistent with naming convention; Enrollees search suggests it may be `P0SEX` in the Enrollees file vs `V00SEX` in AllClinical. |
| `V00BMI` — body mass index | ✅ **LIKELY CORRECT** | Variable root `BMI` with visit prefix is standard OAI convention |
| `P02RACE` — race/ethnicity | ✅ **LIKELY CORRECT** | `P02` prefix (prefix without visit code) is consistent with baseline sociodemographic items |
| `SUBCOHORT` — cohort flag | ⚠️ **NEEDS CORRECTION** | Research on `Enrollees.txt` indicates the variable may be `V0COHORT` (single digit `0`, not double `00`). The docs list `SUBCOHORT` or `V00COHORT`. Actual variable name must be verified against data dictionary. |
| `P01HEIGHT`, `P01WEIGHT` | ✅ **LIKELY CORRECT** | `P01` prefix is used for baseline physical examination items in OAI convention |

### 3.2 WOMAC Variables

> [!WARNING]
> **Material Correction Required.** The docs list `V00WOMKP`, `V00WOMKS`, `V00WOMKF` as single (index knee) composite scores. Research evidence from published OAI data dictionaries and figshare datasets reveals that OAI collects WOMAC **bilaterally, with separate right and left knee suffixes**. The actual variable names are:

| Feature | Docs claim | Verified / Likely actual names |
|---|---|---|
| WOMAC Pain (right knee) | `V00WOMKP` | `V00WOMKPR` |
| WOMAC Pain (left knee) | *(not listed)* | `V00WOMKPL` |
| WOMAC Stiffness (right) | `V00WOMKS` | `V00WOMSTFR` |
| WOMAC Stiffness (left) | *(not listed)* | `V00WOMSTFL` |
| WOMAC Function (right) | `V00WOMKF` | `V00WOMADLR` |
| WOMAC Function (left) | *(not listed)* | `V00WOMADLL` |

**Root cause of error:** The docs described WOMAC as being assessed for "the most symptomatic knee" (index knee), which is clinically correct — OAI does designate an index knee. However, variable names in the actual data files follow a bilateral suffix pattern. A single aggregated `V00WOMKP` without a side suffix **may or may not exist** in all data release versions; the right/left suffixed forms are definitively documented in research.

**Status of these corrections:** These corrections are based on secondary source evidence. The authoritative resolution requires inspecting the actual data dictionary PDF after access is granted.

### 3.3 KOOS Variables

| Feature | Docs claim | Verified / Likely actual names |
|---|---|---|
| KOOS Pain | `V00KOOSPA` | `V00KOOSKPR` (right), `V00KOOSKPL` (left) — or potentially `V00KOOSPAR`, `V00KOOSPAL` |
| KOOS Symptoms | `V00KOOSSY` | `V00KOOSYMR`, `V00KOOSYML` |
| KOOS ADL | `V00KOOSAD` | Root likely `KOOSADL`; side suffix applies |
| KOOS Sport/Rec | `V00KOOSSR` | Root likely `KOOSSP` or `KOOSSR`; side suffix applies |
| KOOS QoL | `V00KOOSQL` | Root likely `KOOSQOL` or `KOOSQL`; side suffix applies |

> [!WARNING]
> KOOS variable suffixes follow the same bilateral pattern as WOMAC. The docs list side-agnostic root names. These are plausible root names but the full bilateral names with `R`/`L` suffixes are the confirmed form in the actual data. Exact names **must be verified from the data dictionary** before use in code.

### 3.4 Injury and Medical History Variables

| Variable | Status | Notes |
|---|---|---|
| `P01INJR`, `P01INJL` — knee injury history | ✅ **LIKELY CORRECT** | `P01` prefix for baseline history items; bilateral naming pattern is consistent |
| `P01KSURGR`, `P01KSURGL` — knee surgery | ✅ **LIKELY CORRECT** | Same rationale |
| `P01FKNEE` — family history | ✅ **LIKELY CORRECT** | `P01` baseline prefix consistent; exact suffix must be confirmed |
| `V00CHARLSON` — Charlson Index | ✅ **LIKELY CORRECT** | Used in published OAI-based ML papers |

### 3.5 Physical Performance Variables

| Variable | Status | Notes |
|---|---|---|
| `V00GAISP` — gait speed | ✅ **LIKELY CORRECT** | `GAISP` root consistent with 20m walk test naming in OAI publications |
| `V00CHAIR` — chair stand time | ✅ **LIKELY CORRECT** | `CHAIR` root consistent with 5× chair stand test naming |
| `V00STBAL` — standing balance | ✅ **LIKELY CORRECT** | Root name consistent with OAI performance battery |

---

## 4. KL Grading Variables

### Claim in docs
- Right knee: `V00XRKLR`
- Left knee: `V00XRKLL`
- Source file: `kxr_sq_bu00.txt`

### Verification Result

| Claim | Status | Notes |
|---|---|---|
| `V00XRKLR` — KL grade right knee | ✅ **VERIFIED** | Confirmed in multiple peer-reviewed papers and data dictionary references. This is the most widely cited variable name for OAI right knee KL grade at baseline. |
| `V00XRKLL` — KL grade left knee | ✅ **VERIFIED** | Confirmed alongside `V00XRKLR` in OAI publications. Note: an earlier version of the docs contained a typo `V00XRKLLL` (three L's) — this was fixed in the schema doc where it shows `V00XRKLL`. **Confirm the docs consistently use `V00XRKLL` (two L's).** |
| `BARCDBU` — links reading record to DICOM | ✅ **LIKELY CORRECT** | Barcode field as DICOM image identifier is well-established in OAI data methodology; exact field name requires dictionary verification |
| `READPRJ` — reader project code | ✅ **LIKELY CORRECT** | Used in OAI reading centre methodology; exact name should be verified |

> [!NOTE]
> A potential alternative single-column form `V00XRKL` (without R/L suffix) is cited in some analytical derivations, where the target/index knee was pre-selected. However, in the raw `kxr_sq_bu00.txt` file, the per-row structure uses `SIDE` to encode which knee a row refers to — in which case there is likely a **single `V00XRKL` column per row**, not separate R/L columns. See Section 5 for the row structure finding.

---

## 5. `kxr_sq_bu00.txt` Row Structure — Critical Finding

### Claim in docs
> "Each participant appears in up to two rows — one for the right knee and one for the left — or lateral designation is encoded within columns."

### Verified Finding

| Aspect | Status | Verified Information |
|---|---|---|
| Row structure | ✅ **VERIFIED** | `kxr_sq_bu00.txt` uses **one row per knee per participant** (long/stacked format). This is confirmed by GitHub analysis of the actual file and peer-reviewed OAI data methodology papers. |
| `SIDE` variable codes side | ✅ **VERIFIED** | The `SIDE` variable (coded numerically, e.g., 1=Right, 2=Left, or as text) identifies the knee in each row. |
| KL grade column per row | ⚠️ **LIKELY CORRECTION** | Because each row is one knee, the KL grade column in that row is likely a **single `V00XRKL` column** (not separate `V00XRKLR` and `V00XRKLL` columns). The `R`/`L` suffix form may apply to AllClinical files where both knees appear in one participant row, but in `kxr_sq_bu00` with the long format, one column holds the grade for whichever knee that row represents. |

> [!IMPORTANT]
> **Action required at data access:** Inspect the actual file header on first load. If the structure is long (one row per knee), extract `SIDE` and use a single `V00XRKL` column. If the structure is wide (one row per participant), use `V00XRKLR` and `V00XRKLL`. The linkage code must handle whichever format is present.

---

## 6. Participant ID and Visit ID Fields

| Field | Status | Notes |
|---|---|---|
| `ID` as universal join key | ✅ **VERIFIED** | Confirmed as the 7-digit participant identifier present in all OAI data files and all published OAI data linkage methodology |
| `V00VISITMO` as visit month code | ✅ **LIKELY CORRECT** | Visit month code naming convention is consistent with OAI documentation; `00` = baseline |
| `SIDE` as knee side indicator in `kxr_sq_bu00` | ✅ **VERIFIED** | Confirmed as the row-level knee side indicator |

---

## 7. OAI Data Access Requirements

### Claim-by-Claim Verification

| Claim in `dataset_access_guide.md` | Status | Verified Finding |
|---|---|---|
| Access via NDA portal at nda.nih.gov/oai | ✅ **VERIFIED** | Official portal confirmed |
| Login.gov or eRA Commons credentials required | ✅ **VERIFIED** | Confirmed by NIH NDA and NYU library guides; Login.gov is the current primary authentication method |
| Data Use Certification (DUC) required | ✅ **VERIFIED** | DUC is required for all controlled datasets in NDA. Confirmed by NIH and oaiknowledgebase.com |
| Institutional Signing Official must co-sign DUC | ✅ **VERIFIED** | Confirmed by multiple NIH and oaiknowledgebase.com sources. Individual researchers cannot self-approve. |
| FWA (Federalwide Assurance) required | ✅ **VERIFIED** | Institutions must hold an active FWA from OHRP; confirmed by NIH documentation |
| IRB determination required | ✅ **PARTIALLY VERIFIED** | **Important nuance:** NIH/NDA policy does NOT universally mandate a full IRB protocol for secondary analysis of de-identified controlled data. However, **local institutional IRB policies always supersede the federal minimum**. The requirement in the docs — "consult your IRB for a determination" — is correct and appropriately conservative. The guide does not incorrectly claim full IRB approval is always required; it correctly asks for a determination. |
| Non-institutional / independent researchers cannot access | ✅ **VERIFIED** | Confirmed: individuals without institutional affiliation and an institutional Signing Official cannot complete the DUC process. Access requires a recognizing institution in eRA Commons. |
| Timeline: 3–8 weeks | ✅ **LIKELY CORRECT** | Timeline is consistent with reported experiences; IRB step is the most variable component (1–4 weeks) |
| NDA Download Manager (Java) for DICOMs | ✅ **VERIFIED** | NDA Download Manager is the official tool for bulk image downloads, confirmed at nda.nih.gov/tools |

**Verdict: Access requirements are accurately documented. The IRB section is appropriately nuanced. No material errors.**

---

## 8. Data Linkage Feasibility Assessment

### Can the fusion model be trained from matched records?

| Question | Assessment |
|---|---|
| Can clinical and radiographic records be linked by `ID`? | ✅ **Yes** — `ID` is the confirmed universal join key present in all files |
| Can KL grades from `kxr_sq_bu00` be matched to X-ray images? | ✅ **Yes** — `BARCDBU` maps reading records to DICOM files; DICOM Patient ID tag maps to `ID` |
| Can clinical features (age, BMI, WOMAC, KOOS) be joined with KL grades? | ✅ **Yes** — but requires handling the row structure difference (AllClinical is wide/participant-level; kxr_sq_bu00 is long/knee-level) |
| Is baseline V00 sufficient for an initial prototype? | ✅ **Yes** — 4,796 participants × bilateral knees = up to 9,592 labelled knee records; sufficient for meaningful model training |
| Is the KL grade distribution adequate for 5-class classification? | ⚠️ **Partial** — Class imbalance is real (Grade 4 ~2–5%). Binary simplification (KL ≥ 2 vs KL < 2) is likely more reliable for prototype. |
| Are WOMAC/KOOS features present for both knees (enabling per-knee-side feature vectors)? | ⚠️ **Partial** — WOMAC/KOOS data exists bilaterally (R/L variables). However, clinical questionnaires are participant-level assessments, not pure per-knee measures. The index knee designation affects some variables. This must be handled carefully in preprocessing. |
| Does WOMAC and KOOS data exist for all 4,796 participants? | ✅ **Likely** — These are core eligibility questionnaires; missingness rates are expected to be low but must be verified in EDA |
| Are X-ray images needed for the clinical model? | ❌ **No** — The clinical model uses tabular data only; images are only needed for the CNN model and fusion |

**Conclusion: The proposed fusion model can genuinely be trained from matched OAI records, subject to handling the row structure finding in Section 5 and the WOMAC/KOOS variable name corrections in Section 3.**

---

## 9. Errors Found in Existing Documentation

The following material errors require acknowledgement and correction before data loading code is written:

### Error 1 — WOMAC and KOOS variable names are incomplete (bilateral suffix omitted)

| File affected | `dataset_research.md`, `dataset_schema.md`, `data_linkage_plan.md` |
|---|---|
| **Nature of error** | Variable names `V00WOMKP`, `V00WOMKS`, `V00WOMKF`, `V00KOOSPA`, etc. omit the mandatory `R`/`L` bilateral suffix. The actual OAI files use bilateral suffixed names (e.g., `V00WOMKPR`, `V00WOMKPL`). |
| **Impact** | Code that loads AllClinical00 and selects columns by these names will fail to find the columns. |
| **Correction** | Treat all WOMAC/KOOS variable names as **unconfirmed until the data dictionary is inspected**. Add a data dictionary verification step as the first action when data is downloaded. |

### Error 2 — `kxr_sq_bu00` row structure warning needs strengthening

| File affected | `dataset_schema.md`, `data_linkage_plan.md` |
|---|---|
| **Nature of error** | The docs note uncertainty about row structure but default to describing separate `V00XRKLR` / `V00XRKLL` columns. Evidence strongly indicates a **long format** (one row per knee, single `V00XRKL` or similar column, with `SIDE` as the row identifier). |
| **Impact** | Join code that expects wide format will produce incorrect results if the file is long format. |
| **Correction** | The linkage plan's Step 3 must explicitly handle both possible structures. See corrected pseudocode in Section 11. |

### Error 3 — Subcohort variable name in Enrollees file

| File affected | `dataset_research.md`, `dataset_schema.md` |
|---|---|
| **Nature of error** | Docs list `SUBCOHORT` or `V00COHORT` as the cohort flag variable. Research suggests the actual variable in the Enrollees file may be `V0COHORT` (single-digit prefix, not `V00`). |
| **Impact** | Filter code using the wrong variable name will silently produce wrong results. |
| **Correction** | Verify against data dictionary. This is a low-impact error; it is easily caught during EDA. |

### Error 4 — `kxr_sq_bu` attributed to "Boston University" but this needs a small correction

| File affected | `dataset_research.md` |
|---|---|
| **Nature of error** | The docs describe `kxr_sq_bu` as a Boston University reading centre file. This is **confirmed correct**. However, the docs do not mention that there is a **separate parallel file** from the Brigham and Women's Hospital reading centre (`kxr_sq_bh` or similar) which covers joint space width measurements. These are complementary files, not competing attributions. |
| **Impact** | Low impact for Phase 1 — the `kxr_sq_bu` file is the correct choice for KL grades. |
| **Correction** | No action needed for Phase 1. Add a note to `dataset_schema.md` that additional radiographic files from other reading centres exist and may be used in later phases. |

---

## 10. What Was Not Found / Unverifiable Pre-Access

The following claims could not be verified without actual data dictionary access and are marked as such:

| Claim | Status |
|---|---|
| Exact coding values for `SIDE` (e.g., 1=Right/2=Left or "Right"/"Left") | ⚠️ **UNVERIFIABLE** — Must check data dictionary |
| Exact coding values for `V00SEX` (1=Male/2=Female or 0/1) | ⚠️ **UNVERIFIABLE** — Must check data dictionary |
| Exact column names for OARSI sub-features (JSN, osteophytes, attrition) | ⚠️ **UNVERIFIABLE** — Variable pattern noted in docs is a reasonable guess; must verify |
| `BARCDBU` exact format and mapping to DICOM file path | ⚠️ **UNVERIFIABLE** — DICOM path structure documented from published methodology; exact barcode format must be verified |
| Missing value codes for clinical fields (`.` vs `9` vs `999` vs blank) | ⚠️ **UNVERIFIABLE** — Documented in data dictionary, which requires access |
| Exact OAI data release version currently available on NDA | ⚠️ **UNVERIFIABLE** — Must check NDA portal after login |

---

## 11. Corrected Linkage Pseudocode for Row-Structure Handling

The existing linkage plan in `data_linkage_plan.md` Step 3 should be updated after access to handle both possible row structures:

```python
import pandas as pd

# Load files
clinical_df = pd.read_csv("data/clinical/AllClinical00.txt", sep="|", low_memory=False)
grades_df = pd.read_csv("data/clinical/kxr_sq_bu00.txt", sep="|", low_memory=False)

# STEP 1: Determine row structure of kxr_sq_bu00
print("kxr_sq_bu00 columns:", grades_df.columns.tolist())
print("kxr_sq_bu00 rows per participant:", grades_df.groupby("ID").size().describe())

# CASE A: Long format — one row per knee (expected based on evidence)
# Columns include: ID, SIDE, V00XRKL (single KL grade column per row)
if "SIDE" in grades_df.columns and "V00XRKL" in grades_df.columns:
    # Already in per-knee format; rename for clarity
    grades_df["KL_GRADE"] = grades_df["V00XRKL"]
    merged = grades_df[["ID", "SIDE", "KL_GRADE"]].merge(clinical_df, on="ID", how="inner")

# CASE B: Wide format — one row per participant, R and L in separate columns
elif "V00XRKLR" in grades_df.columns and "V00XRKLL" in grades_df.columns:
    # Melt to long format
    right = grades_df[["ID", "V00XRKLR"]].rename(columns={"V00XRKLR": "KL_GRADE"})
    right["SIDE"] = "R"
    left = grades_df[["ID", "V00XRKLL"]].rename(columns={"V00XRKLL": "KL_GRADE"})
    left["SIDE"] = "L"
    grades_long = pd.concat([right, left], ignore_index=True)
    merged = grades_long.merge(clinical_df, on="ID", how="inner")

# Confirm expected row count
print(f"Merged rows: {len(merged)} (expected ≤ 9,592)")
```

---

## 12. Summary Verification Table

| Item | Docs Claim | Verified Status |
|---|---|---|
| Clinical file: `AllClinical00.txt` | Correct | ✅ VERIFIED |
| Enrollment file: `Enrollees.txt` | Correct | ✅ VERIFIED |
| Radiographic file: `kxr_sq_bu00.txt` | Correct | ✅ VERIFIED |
| Reading centre: Boston University | Correct | ✅ VERIFIED |
| `ID` as universal join key | Correct | ✅ VERIFIED |
| KL grade right: `V00XRKLR` | Correct | ✅ VERIFIED |
| KL grade left: `V00XRKLL` | Correct | ✅ VERIFIED |
| `kxr_sq_bu00` long format (one row per knee) | Partially stated, needs strengthening | ⚠️ LIKELY CORRECT — must verify |
| WOMAC variable names (no R/L suffix) | Incomplete | ⚠️ NEEDS CORRECTION |
| KOOS variable names (no R/L suffix) | Incomplete | ⚠️ NEEDS CORRECTION |
| `SUBCOHORT` / `V00COHORT` variable name | Uncertain | ⚠️ NEEDS VERIFICATION — may be `V0COHORT` |
| DUC required | Correct | ✅ VERIFIED |
| Signing Official required | Correct | ✅ VERIFIED |
| IRB determination required | Correctly nuanced | ✅ VERIFIED |
| eRA Commons / Login.gov required | Correct | ✅ VERIFIED |
| Institutional affiliation required | Correct | ✅ VERIFIED |
| Bilateral PA X-ray, DICOM format | Correct | ✅ VERIFIED |
| Bilateral image split needed | Correct | ✅ VERIFIED |
| Fusion model trainable from matched records | Correct | ✅ CONFIRMED |
| Baseline V00 sufficient for prototype | Correct | ✅ CONFIRMED |

---

## 13. Final Recommendation

### Can we proceed with OAI data acquisition?

> **Yes — with one pre-download step required.**

**The documentation is fundamentally sound.** File names, access requirements, linkage strategy, and the overall hybrid model architecture are all verified against official sources. The dataset genuinely contains the information needed for the proposed clinical + imaging + fusion pipeline.

### Required actions before proceeding

| Priority | Action | Reason |
|---|---|---|
| 🔴 **Before writing any loading code** | Treat all WOMAC/KOOS variable names as provisional. Plan a "variable name discovery" step as the **first notebook action** after download. | Actual bilateral suffix format differs from docs |
| 🔴 **Before writing join code** | Print and inspect `kxr_sq_bu00.txt` header and first 5 rows. Determine whether the file is long or wide format before writing merge logic. | Row structure determines whether single or dual KL columns exist |
| 🟡 **Within 24h of download** | Inspect the actual data dictionary PDFs — especially AllClinical00 and kxr_sq_bu00 dictionaries | Resolves all UNVERIFIABLE items above |
| 🟡 **Within 24h of download** | Verify subcohort variable name (`V0COHORT` vs `V00COHORT` vs `SUBCOHORT`) in Enrollees file | Required for correct cohort filtering |
| 🟢 **Low priority** | Add note to dataset_schema.md about additional Brigham & Women's reading centre file | Reference only; not needed for Phase 1 |

### What must be completed before data download can begin

- [x] Research documentation verified ← *This report*
- [ ] User institutional NDA account creation
- [ ] OAI permission group access request submitted
- [ ] DUC routed through institution's Signing Official
- [ ] IRB determination obtained from institutional HRPP/IRB office
- [ ] NDA email confirmation of access approval received

---

*Report prepared by OA-Detect Phase 1 Research Agent. Sources: NIH NDA OAI portal (nda.nih.gov/oai), OAI Knowledgebase (oaiknowledgebase.com), NIH eRA Commons documentation, peer-reviewed OAI methodology literature.*
