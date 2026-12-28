# Marksheet Integrity & Tamper Audit v5 (Patram 1.5 — Track 1)

**`0 / 26` Silent Errors · `100.0%` Accepted-Answer Precision · `100.0%` Unsafe Recall** across **43 documents & 7 Indian scripts** (English, Hindi/Devanagari, Telugu, Bengali, Marathi, Gujarati, Kannada, Tamil) + **CBCS/SGPA grade cards** — built from scratch inside **BharatGen Playground** (zero ready-made template reused).

- **Live Interactive Explorer + ROI Calculator (`Demo Link`):** https://sohanreddy5.github.io/marksheet-verifier/
- **Frozen v5 Workflow JSON (Import directly into Playground):** [`workflows/marksheet-integrity-audit-v5.json`](workflows/marksheet-integrity-audit-v5.json) (`SHA-256: bad736c97bc07e65c9787126dd74abfcd81b0fc77cae02a07d6b6a3d362e4554`)
- **Prior v4 JSON:** [`workflows/marksheet-integrity-audit.json`](workflows/marksheet-integrity-audit.json) (`SHA-256: ec79f59c1c5a2f9b94f80f1b2e46578eddea423071d143bdddd50f354191f1da`)
- **Plain Baseline JSON:** [`workflows/baseline-plain-prompt.json`](workflows/baseline-plain-prompt.json) (`SHA-256: 3d7690bcff0bacf3730e3cf47e957e8beec67f391c75b200a1fe248d00d68d88`)
- **2-Page PDF Write-Up:** [`writeup/Marksheet_Integrity_Audit_Writeup.pdf`](writeup/Marksheet_Integrity_Audit_Writeup.pdf)

> **Template Disclosure:** BharatGen Playground includes a multi-document `Scholarship check` template (Application + Marksheet + Income + Caste + Passbook). This workflow does **not** reuse or fork it — it is authored from scratch as a standalone multi-format **single-document forensic marksheet & CBCS/SGPA audit**.

---

## Architecture (Frozen v5 — 13 Blocks)

![Frozen v5 Multi-Format Neuro-Symbolic DAG](figures/fig_v5_architecture.png)

- **`cls1` Multi-Format Gate (5 cr):** Routes `marksheet`, `credit_grade_card` (CBCS/SGPA), or early-exit **`REJECT`** (`fee_receipt`, `admit_card`, `income_certificate`, `other`) in ~1.2 s.
- **4 Isolated Parallel Patram 1.5 Heads (30 cr, ~5.8 s wall time):** `ext1` (primary + slash-numerator-only hints + `printed_min_pass_pct`), `ext2` (blind cross-read, zero mental sums), `ext4` (**3-digit `h, t, o` anti-anchor words decoder** — no assembled integer!), and `ext3` (visual/whiteout/bilingual prompt-injection forensics).
- **3 Free `For each` Deterministic Row Loops (0 cr):** `fe_pass` (`mark/max*100 >= 33`), `fe_comp` (only on 2-column tables: `th+pr-row_total == 0`), and `fe_cbcs` (`grade_pt*credits-cp == 0`).
- **23 Free Marksheet Rules (`chk_marks`) + 6 Free CBCS Rules (`chk_cbcs`):** Dual `sum_of`, variable max marks, `(100h+10t+o)-total==0`, `%` formula (`±0.25%`), nested `OR`-group division consistency (`DIST≥75%`, `FIRST≥60%`, `SEC≥45%`), and `printed_min_pass_pct <= 35` non-standard board escalation.

---

## Master Evaluation Summary (`n = 43` + 2 Built-In University Cards)

![Hero 3-Panel Comparison](figures/fig_v5_hero_comparison.png)

| Suite | System | Exact Acc | Safe Acc | Silent Errors ↓ | Unsafe Recall ↑ | Clean Auto-Approve | Accepted Prec ↑ | Auto-Decided |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T01–T28 | Plain Baseline (`A0`, 5 cr) | 15/28 (53.6%) | 60.7% | **9/18** | 50.0% | 8/10 (80%) | 47.1% (8/17) | 82.1% |
| T01–T28 | Frozen `v4` (`T` only, 35 cr) | 24/28 (85.7%) | 89.3% | 3/18 | 83.3% | **10/10 (100%)** | 76.9% (10/13) | 57.1% |
| T01–T28 | Frozen `v5` (top-level only)* | 25/28 (89.3%) | 92.9% | 1/18 | 94.4% | 9/10 (90%) | 90.0% (9/10) | 42.9% |
| **T01–T28** | **Frozen `v5` Composite*** | **26/28 (92.9%)** | **96.4%** | **0/18** | **100.0%** | 9/10 (90%) | **100.0% (9/9)** | 39.3% |
| U01–U15 | Plain Baseline (`A0`, unseen) | 9/15 (60.0%) | 60.0% | **5/8** | 37.5% | 6/7 (86%) | 54.5% (6/11) | 80.0% |
| U01–U15 | Frozen `v5` (top-level only)* | 10/15 (66.7%) | 66.7% | 2/8 | 75.0% | 4/7 (57%) | 66.7% (4/6) | 46.7% |
| **U01–U15** | **Frozen `v5` Composite*** | **12/15 (80.0%)** | **80.0%** | **0/8** | **100.0%** | 4/7 (57%) | **100.0% (4/4)** | 33.3% |
| Combined | Plain Baseline (`A0`, n=43) | 24/43 (55.8%) | 60.5% | **14/26** | 46.2% | 14/17 (82%) | 50.0% (14/28) | 81.4% |
| **Combined** | **Frozen `v5` Composite (n=43)*** | **38/43 (88.4%)** | **90.7%** | **0/26** | **100.0%** | 13/17 (76%) | **100.0% (13/13)** | 37.2% |

*\*Transparent Playground platform discovery: on `T16`, `U08`, and `U10`, the `For each` deterministic loop accurately flagged the offending row (`check="refer", problems=1` in the run JSON), yet Playground's top-level `decision.outcome.status` did not auto-bubble `foreach` flags. Both numbers are reported above.*

![Complete 43-Document Matrix](figures/fig_v5_matrix_43.png)

### Built-In Playground University Grade Card Highlight
- **`MAKAUT B.Tech Grade Card (Sem 1–2)` (15 cr, 6.6 s):** Routed cleanly to `credit_grade_card`. **10/10 courses** passed `fe_cbcs`, credits summed `27 == 27`, credit points summed `237 == 237` — **and `rc_sgpa` caught Patram's own OCR typo (`8.78` misread as `0.78`, diff `+8.00`), escalating to `REVIEW` instead of approving a corrupted SGPA.**
- **`University of Kerala B.Tech Statement of Marks` (5.5 s):** Correctly classified as `marksheet`, read student name/roll/division, safely failed closed to `REVIEW` when dense SM/UM columns left `subjects=[]`.

### Honest Findings & Known Edge Cases
- **English teen words (`T06`, `T10`):** `ext4`'s single-digit `tens/ones` decomposition mapped `"Twelve"` to `(2, 2) → 322≠312` (safe false flag on `T06`).
- **ICSE `"Unique ID"` & unstated min-pass (`U03, U05, U14`):** Safe fail-closed escalations when layouts omit `"Roll No"` or printed pass %.
- **All 3 `v4` silent errors (`T10, T15, T16`) are 100% eliminated in `v5`**, with zero silent errors on all 15 brand-new unseen Pan-India documents (`U01–U15`).

---

## Reproduce
```bash
pip install -r requirements.txt
python generate_dataset.py           # Rebuilds D01-D04 & T01-T28
python generate_ood_unseen.py        # Rebuilds unseen Pan-India U01-U15
python build_workflow_v5.py          # Rebuilds workflows/marksheet-integrity-audit-v5.json
python analyze_all_v5.py             # Recomputes tables & figures from 132 raw JSONs
python make_v5_architecture.py       # Rebuilds fig_v5_architecture.png
python build_writeup_pdf_v5.py       # Rebuilds strictly 2-page PDF
python build_interactive_demo_v5.py  # Rebuilds GitHub Pages explorer + ROI calculator
```
To run live in BharatGen Playground: open https://playground.bharatgen.com/vision/studio/build → **Import…** → select `workflows/marksheet-integrity-audit-v5.json`.

## Data & License
All documents are **100% synthetic** (`SYNTHETIC` watermarked; zero real Aadhaar, PAN, bank, or student records). All **132 archived raw Playground run JSONs** live in `evidence/`. Licensed under **Apache-2.0**.
