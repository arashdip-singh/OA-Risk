# OAI Data Acquisition Readiness Checklist

**Project:** OA-Detect — Osteoarthritis Risk Marker Screening  
**Phase:** 1 — Dataset Acquisition Preparation  
**Prepared:** 2026-11-24  
**Sources:** NIH NDA (nda.nih.gov), OAI Knowledgebase (oaiknowledgebase.com), NIH eRA Commons documentation  
**Status:** Pre-access — no data has been downloaded

> [!CAUTION]
> OAI data is controlled-access human subjects research data. Downloading or using this data without completing the formal NDA access procedure is a violation of NIH data use terms. Never commit raw OAI data files to any version control system. Never store data on personal devices or cloud storage without institutional security approval.

> [!IMPORTANT]
> **Legend for this document:**
> - 🔴 **MANDATORY** — Required by NIH/NDA policy. No exceptions.
> - 🟡 **INSTITUTION-DEPENDENT** — Required by most institutions; exact process varies. Check with your university.
> - 🟢 **RECOMMENDED** — Best practice; not formally required but strongly advised.

---

## Part A — Who Does What: Roles and Responsibilities

### A.1 — Can a Student Researcher Request OAI Data Directly?

**No.** NIH and NDA policy require the Data Access Request (DAR) and Data Use Certification (DUC) to be submitted by a **permanent employee at the PI level**. This is a hard requirement, not a guideline.

| Role | Person | Requirement |
|---|---|---|
| **Lead Recipient / PI** | Your faculty supervisor | 🔴 MANDATORY — Must be a permanent institutional employee with an active eRA Commons **PI role** |
| **Other Recipient (data user)** | You (the student) | 🔴 MANDATORY — Must be explicitly listed on the DAR by the PI; must have your own NDA account |
| **Signing Official (SO)** | Institutional Business Official | 🔴 MANDATORY — Must co-sign the DUC; typically in Office of Sponsored Programs or Research Compliance |
| **IT Security Officer** | Institutional IT | 🟡 INSTITUTION-DEPENDENT — May be required to attest to data storage environment security |

> [!IMPORTANT]
> Students, postdocs, and graduate students **cannot act as Lead Recipient**. Your faculty supervisor must submit the request and legally accept responsibility for compliance. You are added as "Other Recipient" and gain access through that listing.

### A.2 — Faculty Supervisor as Lead Recipient / PI

Yes — a faculty supervisor is the **correct and required** person to act as Lead Recipient. They must meet all of the following:

- [ ] 🔴 Hold an active **eRA Commons account** with **PI role** (not just a user/trainee role)
- [ ] 🔴 Be a **permanent employee** of an NIH-registered institution
- [ ] 🔴 Have **direct oversight** of the student and data access environment
- [ ] 🔴 Understand and accept **legal accountability** for all DUC compliance obligations

> [!NOTE]
> The PI cannot simultaneously act as the institution's Signing Official on the same application. These must be two separate individuals.

### A.3 — Role of the Institutional Signing Official

The Signing Official (SO) is an Authorised Business Official — typically in the Office of Sponsored Programs, Research Administration, or Research Compliance — who legally binds the institution to the DUC terms.

The SO must:
- [ ] 🔴 Be registered in eRA Commons with an active **Signing Official (SO) role**
- [ ] 🔴 Verify the institution holds an active **Federalwide Assurance (FWA)** from OHRP
- [ ] 🔴 Attest that institutional IT systems comply with **NIST SP 800-171** or **ISO/IEC 27001/27002** standards
- [ ] 🔴 Electronically co-sign the DUC via the NDA portal workflow
- [ ] 🟡 Coordinate with institutional IT Security to verify data storage environment before signing

> [!NOTE]
> The SO does not need to understand the science. Their role is purely institutional legal compliance. Contact your Office of Sponsored Programs early — they process many such requests and have established procedures.

---

## Part B — Account Setup

### B.1 — Your NDA Account (Student)

**You personally need to do this:**

- [ ] 🔴 **Step 1:** Go to [https://login.gov](https://login.gov) and create a Login.gov account using your **institutional/university email address** (not Gmail, Outlook.com, etc.)
  - Set up two-factor authentication (authenticator app recommended)
- [ ] 🔴 **Step 2:** Go to [https://nda.nih.gov](https://nda.nih.gov)
  - Click **Login** (top-right corner)
  - Click **Sign in with RAS** (NIH Researcher Auth Service)
  - Select **Login.gov** as your authentication provider
  - Authenticate with your Login.gov credentials
- [ ] 🔴 **Step 3:** Complete the NDA profile registration
  - Fill in: Full name, institutional email, institution name, role (Graduate Student / Researcher)
  - Click **Create New NDA Account**
  - If you have an older NDA account, link it to your Login.gov identity when prompted
- [ ] 🟢 Record your NDA username and institutional email used — you will need these when your PI lists you on the DAR

**Reference:** [https://nda.nih.gov](https://nda.nih.gov) → Login → Sign in with RAS

### B.2 — Your eRA Commons Account (Student, if not already set up)

- [ ] 🔴 You **cannot** create your own eRA Commons account directly
- [ ] 🔴 Contact your university's **Office of Sponsored Programs** (OSP) or **Research Office** and ask them to create an eRA Commons account for you with a **Graduate Student / Trainee role**
- [ ] 🔴 Provide them with your institutional email address
- [ ] 🟢 Confirm the account is linked to your NDA profile once created

> [!NOTE]
> eRA Commons registration is administered by the institution, not the individual. Processing time varies (1–5 business days typically).

### B.3 — Faculty PI Account Verification

**Your faculty supervisor needs to verify:**

- [ ] 🔴 Active eRA Commons account exists and is in **PI role** (login at [https://commons.era.nih.gov](https://commons.era.nih.gov))
- [ ] 🔴 eRA Commons account is linked to Login.gov for NDA access
- [ ] 🔴 Active NDA account at [https://nda.nih.gov](https://nda.nih.gov) using institutional email
- [ ] 🟢 If no eRA Commons PI account exists, the PI must contact the institution's OSP to register — allow **1–2 weeks**

---

## Part C — Institutional Pre-Checks

Before submitting the access request, verify these institutional requirements are met:

### C.1 — Federalwide Assurance (FWA)

- [ ] 🔴 Confirm your institution holds an active **FWA** from the HHS Office for Human Research Protections (OHRP)
  - Check: [https://ohrp.hhs.gov](https://ohrp.hhs.gov) → FWA Search
  - Most universities have this; smaller institutions or startups may not
- [ ] 🔴 The FWA number will be needed during the DUC process

### C.2 — IRB Determination

- [ ] 🟡 Contact your institution's **IRB or Human Research Protection Program (HRPP)**
- [ ] 🟡 Request a formal written determination: does your secondary analysis of de-identified OAI data constitute human subjects research?
  - Likely outcomes: **Exempt** (most common for secondary analysis of de-identified data) or **Expedited review required** (depends on institution)
  - Full IRB board review is unlikely for secondary analysis of de-identified data, but your institution's policy governs
- [ ] 🟡 Obtain the IRB determination letter, exemption notice, or reference number — keep on file
- [ ] 🟡 Some institutions require this determination before the SO will co-sign the DUC

> [!NOTE]
> NIH/NDA policy does **not** universally mandate a full IRB protocol for secondary analysis of publicly released de-identified data. However, your institution's local IRB policy always takes precedence. Getting the determination is the correct and conservative approach.

### C.3 — Data Storage Environment

- [ ] 🔴 Identify where you will store the data **before** submitting the access request (required in the DUC)
  - Acceptable: Institutional secure server, university HPC cluster, university-approved research storage
  - Not acceptable: Personal laptop, personal external drive, Dropbox, Google Drive, OneDrive personal, GitHub
- [ ] 🟡 Verify with your institution's IT Security that your storage environment meets **NIST SP 800-171** or **ISO/IEC 27001** standards
- [ ] 🟡 Ask if your institution has an approved **secure research data storage service** (many universities offer this)
- [ ] 🟢 For baseline V00 data only, plan for approximately **200–250 GB** of storage minimum (clinical files are small; baseline DICOM X-rays are ~100–200 GB)

---

## Part D — Submitting the Data Access Request

**Note:** The PI initiates this. You (the student) provide information and are added as a team member.

### D.1 — Submitting the OAI Permission Group Request

**PI action on the NDA portal:**

- [ ] 🔴 PI logs into [https://nda.nih.gov/oai](https://nda.nih.gov/oai) using their eRA Commons-linked credentials
- [ ] 🔴 Navigate to: **My Account** (top-right) → **Data Permissions**
- [ ] 🔴 Scroll to: **Request Access to a Permission Group**
- [ ] 🔴 Search for: **Osteoarthritis Initiative**
- [ ] 🔴 Click: **Request Access** → **Start Request**
- [ ] 🔴 Complete the **Data Use Statement (DUS)**:
  - Project title (use: "OA-Detect: Osteoarthritis Risk Marker Screening")
  - Description of intended use (secondary analysis for AI/ML classification model development)
  - Team members and their roles
  - Data security and storage arrangements
- [ ] 🔴 Add student (you) as **Other Recipient / Key Personnel**:
  - Use your NDA account email
  - Specify role: Graduate Researcher / Student Investigator
- [ ] 🔴 Submit the request → system routes to Signing Official

### D.2 — Signing Official Co-Signature

- [ ] 🔴 SO receives email notification from NDA system
- [ ] 🔴 SO reviews and electronically signs the DUC via NDA portal
- [ ] 🔴 SO attests to institutional IT compliance (NIST SP 800-171 / ISO 27001)
- [ ] 🟡 SO may require your IRB determination letter before signing
- [ ] 🟡 Allow **3–7 business days** for SO routing at most institutions

### D.3 — NDA Approval

- [ ] 🔴 After signed DUC is received, NDA processes the request
- [ ] 🔴 Approval notification arrives by email to both PI and listed team members
- [ ] 🔴 Typical processing time after full DUC receipt: **5–10 business days**
- [ ] 🟢 Total realistic timeline from starting application to access: **3–8 weeks** (dominated by IRB determination and SO routing)

---

## Part E — Downloading Clinical Tabular Data

**Once access is confirmed:**

### E.1 — Downloading `AllClinical00` and `Enrollees`

- [ ] 🔴 Navigate to: [https://nda.nih.gov/oai](https://nda.nih.gov/oai) → log in
- [ ] 🔴 Go to the **Data** section → **Full Downloads**
- [ ] 🔴 Locate **All Clinical datasets** category
- [ ] 🔴 Download each file individually:

| File | Format to download | Priority |
|---|---|---|
| `AllClinical00` | ASCII (`.txt`) + data dictionary (PDF) | 🔴 First |
| `Enrollees` | ASCII (`.txt`) + data dictionary (PDF) | 🔴 First |
| `kxr_sq_bu00` | ASCII (`.txt`) + data dictionary (PDF) | 🔴 First |
| All data dictionaries | PDF or Excel | 🔴 First — download before reading any variables |

- [ ] 🔴 Each file downloads as a **`.zip` archive** containing the data file, codebook, and PDF documentation
- [ ] 🔴 Extract to: `OA-Detect/data/clinical/`

> [!TIP]
> Download the **ASCII (`.txt`) format**, not the SAS format, unless you have a SAS licence. The ASCII files work directly with pandas.

### E.2 — File Verification (Clinical Data)

- [ ] 🟢 Verify file integrity with PowerShell after each download:
  ```powershell
  Get-FileHash -Path "data\clinical\AllClinical00.txt" -Algorithm SHA256
  ```
  Compare the hash against the value shown in the NDA download portal (if provided).
- [ ] 🟢 Confirm expected row count: `AllClinical00.txt` should have approximately **4,796 rows** (one per participant) plus a header row
- [ ] 🟢 Confirm expected columns: open the data dictionary PDF first, then verify columns match

---

## Part F — Downloading Baseline V00 Knee Radiographs

DICOM image downloads are significantly larger (~100–200 GB for V00 only) and require a different tool.

### F.1 — Install the NDA Download Manager

- [ ] 🔴 Download from: [https://nda.nih.gov/nda/nda-tools.html](https://nda.nih.gov/nda/nda-tools.html)
  - Windows: Download the `.exe` installer
  - Requires **Java Runtime Environment** — install Java 11+ if not present
- [ ] 🔴 Install the NDA Download Manager on the machine connected to your secure storage location
- [ ] 🟢 Alternatively: NDA also provides a command-line tool (`downloadcmd`) for scripted downloads — check the same tools page

### F.2 — Build an Image Data Package on the NDA Portal

- [ ] 🔴 On [https://nda.nih.gov/oai](https://nda.nih.gov/oai), navigate to **Query and Download** or **Images** section
- [ ] 🔴 Apply these filters:
  - **Study/Collection:** Osteoarthritis Initiative (OAI)
  - **Modality:** Radiograph / X-ray
  - **Visit:** Baseline / V00 (visit code 00, approximately 0 months)
  - **Image type:** Bilateral PA Fixed-Flexion Knee Radiograph
- [ ] 🔴 Add filtered results to your **Filter Cart**
- [ ] 🔴 Create a **Data Package** from the cart — NDA assigns a package ID
- [ ] 🔴 Download the **package manifest file** (`datastructure_manifest.txt` or equivalent) — this lists all image file paths and metadata

> [!NOTE]
> The manifest file maps each DICOM image to its participant ID (`ID`), visit code, and series. This is the metadata layer that connects images to `kxr_sq_bu00.txt` reading records via `BARCDBU` and `ID`.

### F.3 — Download DICOM Images

- [ ] 🔴 Open NDA Download Manager → log in with NDA credentials
- [ ] 🔴 Import the manifest or Data Package ID from Step F.2
- [ ] 🔴 Set download destination to your secure institutional storage location
- [ ] 🔴 Initiate download — the tool handles:
  - Resumable batch download (critical for 100–200 GB files)
  - DICOM file organisation by participant/visit/series
  - Integrity verification of downloaded files

Expected directory structure after download:
```
<download_root>/
  <ParticipantID>/
    00m/           ← baseline visit folder
      <SeriesName>/
        <image>.dcm   ← bilateral PA fixed-flexion radiograph
```

- [ ] 🟢 After download: spot-check 5–10 random participants by opening a DICOM file with a free viewer (e.g., 3D Slicer, MicroDicom) to confirm images loaded correctly

### F.4 — Image Download Verification

- [ ] 🔴 Record total file count and total size in `docs/data_provenance_log.md`
- [ ] 🔴 Cross-reference participant count: should approach **4,796 participant folders** (bilateral = one DICOM per participant at baseline in most cases)
- [ ] 🟢 Verify manifest completeness:
  ```python
  import pandas as pd, os

  manifest = pd.read_csv("datastructure_manifest.txt", sep="\t")
  downloaded = set(os.listdir("<download_root>"))
  missing = [p for p in manifest["participant_id"].unique() if str(p) not in downloaded]
  print(f"Missing participant folders: {len(missing)}")
  ```

---

## Part G — Storage, Security and Compliance

### G.1 — Secure Storage Requirements

| Requirement | Detail | Mandatory? |
|---|---|---|
| Institutional secure storage | University server, HPC cluster, or approved research drive | 🔴 MANDATORY |
| Encryption at rest | AES-256 (most institutional storage provides this) | 🔴 MANDATORY |
| Encryption in transit | TLS 1.2+ for all network transfers | 🔴 MANDATORY |
| Access control | Only persons listed on the DUC may access data | 🔴 MANDATORY |
| No personal devices | Data must not be stored on personal laptops or external drives | 🔴 MANDATORY |
| No public cloud | No Dropbox, Google Drive, OneDrive personal, iCloud | 🔴 MANDATORY |
| No GitHub/GitLab | Raw OAI data files must never be committed to version control | 🔴 MANDATORY |
| Audit trail | Log who accesses data files and when | 🟡 INSTITUTION-DEPENDENT |

### G.2 — Post-Download Data Provenance Log

Immediately after download, complete the provenance log template in `data_linkage_plan.md`:

```
OA-Detect Data Provenance Log
==============================
Download date:          [DATE]
Downloaded by:          [NAME / INSTITUTION]
NDA data release:       [VERSION NUMBER — check NDA portal]
DUC reference:          [DUC_ID from NDA]
IRB determination:      [IRB_REF / EXEMPTION_NUMBER]
Files downloaded:
  - AllClinical00.txt       Rows: [N]      SHA256: [HASH]
  - kxr_sq_bu00.txt         Rows: [N]      SHA256: [HASH]
  - Enrollees.txt           Rows: [N]      SHA256: [HASH]
  - Data dictionaries:      [LIST PDF FILENAMES]
  - X-ray DICOMs:           Count: [N] files   Total: [GB]
Storage location:       [SECURE_PATH — institutional server]
Access credential:      NDA account [USERNAME]
```

---

## Part H — Useful Links Reference

| Resource | URL |
|---|---|
| OAI NDA Portal | https://nda.nih.gov/oai |
| NDA Homepage | https://nda.nih.gov |
| Login.gov (account creation) | https://login.gov |
| eRA Commons | https://commons.era.nih.gov |
| NDA Download Tools | https://nda.nih.gov/nda/nda-tools.html |
| OAI Knowledgebase | https://www.oaiknowledgebase.com |
| OHRP FWA Search | https://ohrp.hhs.gov |
| NIMH NDA User Guide | https://nda.nih.gov/training/modules/training.html |

---

## Final Summary: Who Does What

### Actions You (the Student) Must Complete Personally

| # | Action | Where | Estimated Time |
|---|---|---|---|
| 1 | Create Login.gov account with institutional email + 2FA | login.gov | 30 minutes |
| 2 | Create NDA account via Login.gov/RAS | nda.nih.gov | 15 minutes |
| 3 | Request eRA Commons account from your university OSP | Office of Sponsored Programs | 1–5 business days (OSP must create it) |
| 4 | Provide your faculty supervisor with your NDA email to list you on the DAR | Email your supervisor | Immediate |
| 5 | Identify secure institutional storage location for data | IT / Supervisor | Before submitting DAR |
| 6 | After access approved: Download `AllClinical00.txt` + data dictionary | nda.nih.gov portal | < 1 hour |
| 7 | After access approved: Download `Enrollees.txt` + data dictionary | nda.nih.gov portal | < 1 hour |
| 8 | After access approved: Download `kxr_sq_bu00.txt` + data dictionary | nda.nih.gov portal | < 1 hour |
| 9 | Verify downloaded files (row counts, SHA256 if provided) | PowerShell / Python | 1–2 hours |
| 10 | Complete data provenance log | docs/data_provenance_log.md | 30 minutes |
| 11 | Install NDA Download Manager + Java | nda.nih.gov/nda/nda-tools.html | 1 hour |
| 12 | Build image data package (V00 baseline X-rays) on NDA portal | nda.nih.gov portal | 1–2 hours |
| 13 | Download baseline DICOM images (~100–200 GB) | NDA Download Manager | Several hours to 1–2 days |

### Actions Requiring University Involvement

| # | Action | University Contact | Estimated Time |
|---|---|---|---|
| 1 | Confirm institution has active FWA (or obtain one if not) | Office of Sponsored Programs / Research Compliance | Check: 1 day; Obtain if missing: months |
| 2 | Faculty supervisor: verify/set up eRA Commons PI account | Supervisor → Office of Sponsored Programs | 1–10 business days |
| 3 | Submit IRB determination request for secondary data use | IRB Office / HRPP | 1–4 weeks (varies by institution) |
| 4 | Faculty supervisor: submit Data Access Request on NDA, listing you as Other Recipient | Supervisor action on nda.nih.gov | 1–2 hours (after accounts ready) |
| 5 | Institutional Signing Official: review and co-sign DUC | Office of Sponsored Programs → SO | 3–7 business days |
| 6 | Institutional IT: attest to storage environment security (NIST SP 800-171) | IT Security Office | 1–2 weeks (may overlap with IRB) |
| 7 | NDA: approve access after full DUC receipt | NDA Data Access Committee | 5–10 business days |

### Realistic Critical Path

```
Week 1:
  → You: Create Login.gov + NDA account
  → You: Request eRA Commons account from OSP
  → Supervisor: Verify PI eRA Commons account
  → You + Supervisor: Submit IRB determination request
  → You: Identify secure storage

Week 2–4:
  → IRB determination under review (most time-consuming step)
  → Supervisor: Submit DAR on NDA (can begin even before IRB, but IRB letter needed for DUC)
  → SO: Co-sign DUC (1 week after DAR submitted)

Week 4–6:
  → NDA: Approve access (5–10 business days after full DUC)
  → You: Download clinical files (< 1 hour each)
  → You: Begin Phase 2 EDA on clinical data

Week 5–7 (parallel):
  → You: Build image package and download DICOMs (several days download time)
  → You: Begin Phase 2 imaging EDA after DICOMs arrive
```

> [!TIP]
> The **IRB determination** is the most variable step. Submit it in Week 1, in parallel with everything else. If your institution has a fast-track pathway for secondary data use exemptions, ask for it explicitly.

---

*Document prepared for OA-Detect Phase 1. Sources: NIH NDA (nda.nih.gov), OAI Knowledgebase (oaiknowledgebase.com), NIH eRA Commons documentation, NDA user guides. All requirements verified as of 2026-11-24.*
