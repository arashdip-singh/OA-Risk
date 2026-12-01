## Phase 2 — Verified Local Imaging Dataset

**Inspection date:** 2026-11-24  
**Inspection script:** `scratch_inspect_dataset.py` (read-only, no files modified)  
**Dataset root (local):** `C:\Dataset`  
**Data NOT copied to OneDrive project folder** — raw dataset stays at `C:\Dataset`

---

### Directory Structure

```
C:\Dataset\
  train\       0\  1\  2\  3\  4\
  val\         0\  1\  2\  3\  4\
  test\        0\  1\  2\  3\  4\
  auto_test\   0\  1\  2\  3\  4\
```

All four splits confirmed present. All five KL grade subfolders (0–4) confirmed in every split.

---

### Image Counts — Per Split and KL Grade

| Grade | train | val | test | auto_test | Total |
|---|---|---|---|---|---|
| 0 | 2,286 | 328 | 639 | 604 | 3,857 |
| 1 | 1,046 | 153 | 296 | 275 | 1,770 |
| 2 | 1,516 | 212 | 447 | 403 | 2,578 |
| 3 | 757 | 106 | 223 | 200 | 1,286 |
| 4 | 173 | 27 | 51 | 44 | 295 |
| **TOTAL** | **5,778** | **826** | **1,656** | **1,526** | **9,786** |

---

### Binary Class Distribution (KL < 2 vs KL ≥ 2)

| Split | KL<2 (Neg) | KL≥2 (Pos) | Total | Neg% | Pos% |
|---|---|---|---|---|---|
| train | 3,332 | 2,446 | 5,778 | 57.7% | 42.3% |
| val | 481 | 345 | 826 | 58.2% | 41.8% |
| test | 935 | 721 | 1,656 | 56.5% | 43.5% |
| auto_test | 879 | 647 | 1,526 | 57.6% | 42.4% |

Binary split is well-balanced (~57/43) across all splits — suitable for direct binary classification without aggressive resampling.

---

### Image Format and Dimensions

| Property | Value |
|---|---|
| File format | `.png` only — 100% across all splits |
| Dimensions | **224 × 224 pixels** — 100% uniform across all 300 sampled images |
| Color mode | **Grayscale (L)** — single channel, 100% across all sampled images |

Pre-processing status: images are **already resized to 224×224 and grayscale** — compatible with EfficientNetB0/ResNet50 input after channel expansion (L → RGB or use single-channel input).

---

### Filename Pattern Analysis

| Split | Pattern `<ID><L|R>` | Pattern `<ID>_<n>` |
|---|---|---|
| train | 5,778 | 0 |
| val | 826 | 0 |
| test | 1,656 | 0 |
| auto_test | 0 | 1,526 |

- `train`, `val`, `test` use the OAI standard pattern: `<7-digit participant ID><knee side>` (e.g., `9003175L.png`)
- `auto_test` uses a different pattern: `<7-digit participant ID>_<numeric suffix>` (e.g., `9003175_1.png`) — knee side is **not encoded** in filenames in this split

---

### Data Leakage Check — Participant ID Overlap

| Split pair | Shared participant IDs | Status |
|---|---|---|
| train ∩ val | 0 | ✅ Clean |
| train ∩ test | 0 | ✅ Clean |
| train ∩ auto_test | 0 | ✅ Clean |
| val ∩ test | 0 | ✅ Clean |
| val ∩ auto_test | 0 | ✅ Clean |
| **test ∩ auto_test** | **811** | **⚠️ OVERLAP DETECTED** |

> [!WARNING]
> `test` and `auto_test` share **all 811 participant IDs** (auto_test has 811 unique IDs; test has 828). This confirms `auto_test` is a **re-labelled/augmented variant of `test`**, not an independent held-out set. Using both in evaluation would constitute data leakage and inflate reported metrics.

**Decision required:** Use either `test` OR `auto_test` for final evaluation — not both.

---

### Corrupted File Check

- 2,000 files sampled across all splits (500 per split)
- ✅ **No corrupted or unreadable files detected**

---

### Key Decisions for Phase 3 (CNN Training)

| Issue | Recommended Action |
|---|---|
| Images are grayscale (mode L) | Expand to 3-channel input at load time (`convert('RGB')`) or use a single-channel model |
| Images are already 224×224 | No resizing needed — use directly |
| `test` and `auto_test` overlap | Use **`test`** as the held-out evaluation split; treat `auto_test` as a secondary reference only |
| Class imbalance (Grade 4 is only 295 images / 3%) | Use weighted cross-entropy loss; consider binary (KL<2 vs KL≥2) for first prototype |
| `auto_test` filenames lack knee-side indicator | Cannot join to clinical data by knee side for fusion model using `auto_test` |
