# OAI Dataset Access Guide

**Project:** OA-Detect — Osteoarthritis Risk Marker Screening  
**Authority:** NIH NIMH Data Archive (NDA)  
**Official Portal:** [https://nda.nih.gov/oai](https://nda.nih.gov/oai)  
**Status:** Pre-access — do not download data until access is confirmed

> [!CAUTION]
> OAI data is controlled-access human subjects research data. Downloading or using this data without completing the formal access procedure below is a violation of NIH data use terms and potentially of applicable law. Never commit raw OAI data files to any version control system.

---

## 1. Access Pathway Overview

```
Step 1: Institutional eligibility check
         ↓
Step 2: Create / verify NDA account (eRA Commons or Login.gov)
         ↓
Step 3: Submit Data Access Request (DAR) for OAI Permission Group
         ↓
Step 4: Institution signs Data Use Certification (DUC) via Signing Official
         ↓
Step 5: IRB determination at your institution
         ↓
Step 6: Access granted → query, filter, download
         ↓
Step 7: Local secure storage and project-level data handling
```

---

## 2. Eligibility Requirements

| Requirement | Details |
|---|---|
| **Institutional affiliation** | Must be affiliated with a NIH-recognised research institution |
| **eRA Commons account** | Required for PI-level authentication; register at https://commons.era.nih.gov |
| **Login.gov alternative** | Accepted for account creation at nda.nih.gov |
| **Federalwide Assurance (FWA)** | Institution must hold an active FWA from the US DHHS Office for Human Research Protections (OHRP) |
| **Authorised Signing Official** | Institutional Business Official (not the PI) must co-sign the Data Use Certification |

> [!IMPORTANT]
> Individual researchers cannot approve their own access. The institution's Authorised Signing Official (often in the Office of Sponsored Programs or Research Compliance) must co-sign the Data Use Certification (DUC).

---

## 3. Step-by-Step Access Procedure

### Step 1 — Create Your NDA Account
1. Navigate to: **https://nda.nih.gov/oai**
2. Click **Login** in the top-right corner.
3. Authenticate via **Login.gov** or **eRA Commons** credentials.
4. If you don't have an account, click **Create Account** and complete registration with your institutional email.

### Step 2 — Request OAI Permission Group Access
1. Once logged in, click your name or avatar (top-right) → select **My Account**.
2. Click **Data Permissions** in the left-hand menu.
3. Scroll to **Request Access to a Permission Group**.
4. Search for `Osteoarthritis Initiative`.
5. Click **Request Access** → **Start Request**.
6. Review the data use terms and human subjects research acknowledgements.
7. Complete the **Data Use Statement** (DUS): describe your project, intended use, and security arrangements.
8. Submit the request.

### Step 3 — Data Use Certification (DUC)
- After submission, NDA generates a **Data Use Certification (DUC)** document.
- This must be **signed by your institution's Authorised Signing Official** — typically through the Office of Sponsored Programs or Research Compliance.
- Route the DUC through your institutional channels for signature.
- NDA will email confirmation once the signed DUC is received.

### Step 4 — IRB Determination
- Consult your institution's IRB or Human Research Protection Office.
- Request a formal determination of whether your secondary-use analysis constitutes human subjects research or qualifies for an exemption under 45 CFR 46.
- Obtain the IRB determination letter or exemption notice.
- Some institutions require this before the DUC is countersigned.

### Step 5 — Access Granted
- NDA will notify you by email when your permission group access is approved.
- Access is typically granted within **5–10 business days** of full DUC receipt.
- You will then be able to query, filter, and download datasets via the NDA web portal or the NDA Download Manager tool.

---

## 4. Downloading Data

### 4.1 Clinical / Tabular Data
- Use the NDA Web Portal: https://nda.nih.gov/oai
- Navigate to the **Data** section → select the OAI collection.
- Filter by: **data type = clinical**, **visit = baseline (V00)**.
- Download files include:
  - `AllClinical00.txt` — comprehensive baseline clinical file
  - `Enrollees.txt` — cohort enrollment and demographics
  - `kxr_sq_bu00.txt` — baseline KL grades and semi-quantitative X-ray readings
  - Associated data dictionaries (PDF or Excel)

### 4.2 Imaging Data (X-rays)
- Navigate to the **Images** section in the NDA portal.
- Filter by: **modality = Radiograph / X-ray**, **visit = baseline**.
- Use the **NDA Download Manager** (a Java application) for bulk DICOM downloads.
  - Download URL: https://nda.nih.gov/tools/nda-tools.html
- Baseline X-ray DICOMs are organised as:
  ```
  <ParticipantID>/<VisitCode>/<SeriesFolder>/<image>.dcm
  ```

### 4.3 Recommended Download Sequence for OA-Detect

| Priority | File | Reason |
|---|---|---|
| 1 (first) | `AllClinical00.txt` + data dictionary | Lightweight; needed for EDA |
| 2 (first) | `Enrollees.txt` + data dictionary | Lightweight; cohort structure |
| 3 (first) | `kxr_sq_bu00.txt` + data dictionary | Lightweight; KL labels |
| 4 (second) | Baseline X-ray DICOMs (V00 only) | Large (~100–200 GB); download after clinical EDA |

---

## 5. Data Security Requirements

The NDA Data Use Certification imposes the following obligations:

| Obligation | Detail |
|---|---|
| **Secure storage** | Data must be stored on institutional secure infrastructure (encrypted drives, password-protected systems, or approved secure servers) |
| **No public sharing** | Raw OAI data files must never be shared publicly, posted to GitHub, or placed on cloud storage without NDA approval |
| **No re-identification** | Participant identifiers must never be used to attempt to identify individuals |
| **Data destruction** | Upon project completion, data must be destroyed per the DUC terms |
| **Breach reporting** | Any data breach or unauthorised access must be reported to NDA promptly |
| **Publication acknowledgement** | Publications must acknowledge the OAI and NDA per the required citation format |

---

## 6. Required Acknowledgement for Publications

Any publication using OAI data must include the following acknowledgement:

> *"The OAI is a public-private partnership comprised of five contracts (N01-AR-2-2258; N01-AR-2-2259; N01-AR-2-2260; N01-AR-2-2261; N01-AR-2-2262) funded by the National Institutes of Health, a branch of the Department of Health and Human Services, and conducted by the OAI Study Investigators. Private funding partners include Merck Research Laboratories; Novartis Pharmaceuticals Corporation, GlaxoSmithKline; and Pfizer, Inc. Private sector funding for the OAI is managed by the Foundation for the National Institutes of Health. This manuscript was prepared using an OAI public use data set and does not necessarily reflect the opinions or views of the OAI investigators, the NIH, or the private funding partners."*

---

## 7. Timeline Estimate

| Step | Estimated Duration |
|---|---|
| Account creation | 1–2 days |
| Data access request + DUC routing | 3–7 business days |
| IRB determination | 1–4 weeks (varies by institution) |
| NDA approval (after signed DUC) | 5–10 business days |
| Clinical data download | < 1 hour |
| Baseline X-ray DICOM download | Several hours to 1–2 days (depending on bandwidth) |
| **Total (realistic)** | **3–8 weeks from application to data in hand** |

---

## 8. Useful Links

| Resource | URL |
|---|---|
| OAI NDA Portal | https://nda.nih.gov/oai |
| OAI Knowledgebase | https://www.oaiknowledgebase.com |
| NDA Download Tools | https://nda.nih.gov/tools/nda-tools.html |
| eRA Commons Registration | https://commons.era.nih.gov |
| OHRP FWA Information | https://www.hhs.gov/ohrp/register-irbs-and-obtain-fwas |
