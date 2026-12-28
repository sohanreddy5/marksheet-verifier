# Marksheet Integrity & Tamper Audit (Patram 1.5 — Track 1)

**Zero-mental-math parallel Patram 1.5 extraction + 21 free deterministic `Check` rules**, built from scratch inside **BharatGen Playground** (no ready-made template reused).

Every uploaded document returns an auditable decision: **`APPROVE`**, **`REVIEW`** (human-in-the-loop), **`ABSTAIN`** (illegible scan), or **`REJECT`** (wrong document type).

- **Live Interactive Benchmark Explorer (`Demo Link`):** https://sohanreddy5.github.io/marksheet-verifier/
- **Frozen Workflow JSON (Import directly into Playground):** [`workflows/marksheet-integrity-audit.json`](workflows/marksheet-integrity-audit.json) (`SHA-256: ec79f59c1c5a2f9b94f80f1b2e46578eddea423071d143bdddd50f354191f1da`)
- **Plain Baseline JSON:** [`workflows/baseline-plain-prompt.json`](workflows/baseline-plain-prompt.json) (`SHA-256: 3d7690bcff0bacf3730e3cf47e957e8beec67f391c75b200a1fe248d00d68d88`)
- **2-Page Write-Up PDF:** [`writeup/Marksheet_Integrity_Audit_Writeup.pdf`](writeup/Marksheet_Integrity_Audit_Writeup.pdf)

> **Template Disclosure:** BharatGen Playground includes a multi-document `Scholarship check` template (Application + Marksheet + Income + Caste + Passbook). This workflow does **not** reuse or fork that template — it is authored from scratch as a standalone single-document **Marksheet Integrity & Tamper Audit**.

---

## Architecture

![Frozen v4 Architecture](figures/fig4_architecture_diagram.png)

1. **`doc1` (`Document`, 0 cr):** Single-page upload (PNG/JPG/PDF).
2. **`cls1` (`Classify`, 5 cr):** Gates `marksheet` vs. `fee_receipt`, `admit_card`, `other`. Non-marksheets exit early as **`REJECT`** in ~1.2 s (5 credits total, skipping all Extract blocks).
3. **4 isolated parallel Patram 1.5 `Extract` heads (30 cr total, ~5–7 s wall latency):**
   - **`ext1` (Primary Structured Read, 10 cr):** Typed scalars + `subjects` table (single- and two-column layouts).
   - **`ext2` (Blind Cross-Read, 10 cr):** Re-reads digits + `marks_check` table — **zero mental sums in the VLM**.
   - **`ext4` (Isolated Total-in-Words Decoder, 5 cr):** Zero digit fields in schema (`verbatim → hundreds/tens/ones → integer`) to prevent autoregressive anchoring.
   - **`ext3` (Visual & Security Forensics, 5 cr):** 7 crisp booleans (legibility, missing field, component sum, pass min, division consistency, handwritten overwrite, prompt injection).
4. **`chk1` (`Check`, 0 cr, 21 deterministic rules):** `sum_of` on both `ext1` & `ext2` independently, variable-max summation, dual-read subtraction diffs (`== 0`), isolated words diff (`== 0`), percentage formula (`tol ±0.25%`), required-field checks, and forensic boolean gates.

---

## Held-Out Results (`n = 28`, Zero Tuning After DEV Freeze)

![Ablation Safety vs Throughput](figures/fig1_ablation_safety_throughput.png)

| Stage | Configuration | Cr/Sheet | Exact Acc | Safe Acc | Silent Errors (of 18) | Unsafe Recall | Clean Auto-Approve (of 10) | Accepted Prec | Auto / Review |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **A0** | Plain Prompt Baseline | 5 | 15/28 (53.6%) | 60.7% | **9/18 (50.0%)** | 50.0% | 8/10 (80%) | 47.1% | 82.1% / 17.9% |
| A1 | Classify + Presence | 15 | 14/28 (50.0%) | 53.6% | 13/18 (72.2%) | 27.8% | 10/10 (100%) | 43.5% | 92.9% / 7.1% |
| A2 | + Single-Read Math & % | 15 | 19/28 (67.9%) | 71.4% | 8/18 (44.4%) | 55.6% | 10/10 (100%) | 55.6% | 75.0% / 25.0% |
| A3 | + Dual-Read Cross-Check* | 25 | 19/28 (67.9%) | 71.4% | 8/18 (44.4%) | 55.6% | 10/10 (100%) | 55.6% | 75.0% / 25.0% |
| A4 | + Isolated Words Decoder | 30 | 21/28 (75.0%) | 78.6% | 6/18 (33.3%) | 66.7% | 10/10 (100%) | 62.5% | 67.9% / 32.1% |
| **A5** | **+ Visual & Security Forensics (Frozen v4)** | **35** | **24/28 (85.7%)** | **89.3%** | **3/18 (16.7%)** | **83.3%** | **10/10 (100%)** | **76.9%** | **57.1% / 42.9%** |

*\*A2 and A3 tied on held-out test because `ext1` hit **24/24 (100.0%)** exact `printed_total` and `printed_percentage` extraction; A3 serves as defense-in-depth redundancy against transient OCR slips (observed on DEV `D04`).*

![Per-Document Outcomes](figures/fig2_category_heatmap.png)

### Out-of-Distribution Built-In Playground University Marksheets
- **`MAKAUT B.Tech Grade Card (Sem 1–2)`:** `REVIEW` (`13/21` pass, `8` flagged, `9.9 s`). Extracted all 10 courses' credit points (`16+36+40+32+28+18+18+30+9+10`) and summed them deterministically to **`237 == 237`**, matching `ext2`. Safely escalated because credit-point grade cards omit words, %, and max marks.
- **`University of Kerala B.Tech Statement of Marks`:** `REVIEW` (`3/21` pass, `18` flagged, `5.9 s`). Classified accurately as `marksheet`, read student name/roll/division, safely failed closed when dense SM/UM/credit columns left `subjects=[]`.

### Honest Failure Analysis (`T10`, `T15`, `T16`)
Every rule executed in deterministic `Check` code hit **100% recall**. All 3 silent errors in frozen v4 occurred solely on checks still delegated to a 7B VLM boolean (`ext3`):
- **`T10`** (Component sum `22/30 + 51/70 = 73` printed `83`): `ext1` copied denominators `30, 70` from `"22 / 30"`, so `ext3.component_sums_valid` judged `30+70=100` valid.
- **`T15`** (`59.0%` stamped `FIRST DIVISION`): `ext1` extracted both exact values (`59`, `"FIRST DIVISION"`), yet `ext3.division_and_result_consistent` returned `true`.
- **`T16`** (`Math = 24/100` hidden inside `81.6% PASS`): `ext1` extracted `24` (grade `E`), yet `ext3.all_subjects_passed` returned `true`.
- Moving pass-min and division checks from `ext3` into free deterministic rules on the saved `ext1` JSONs (post-hoc diagnostic `A6*`, **not** counted in the frozen v4 headline) drops silent errors to **1/18** and lifts accepted precision to **90.9% (10/11)** at **0 extra credits**.

---

## Reproduce

### 1. Run in BharatGen Playground (Zero GPU)
1. Open https://playground.bharatgen.com/vision/studio/build.
2. Click **Import…** and select `workflows/marksheet-integrity-audit.json` (or `workflows/baseline-plain-prompt.json`).
3. Upload any image from `data/test/` (or `data/dev/`, or Playground's own built-in synthetic university marksheets) and click **Run it live**.

### 2. Re-run Analysis & Regenerate All Data / Figures / PDF
```bash
pip install -r requirements.txt
python generate_dataset.py       # Rebuilds all 32 synthetic docs + pre-registered CSV/JSON
python build_workflows.py        # Rebuilds exact frozen workflow JSONs
python analyze_results.py        # Recomputes tables & fig1–fig3 from evidence/*.json
python make_architecture_diagram.py
python build_writeup_pdf.py      # Exports strictly 2-page PDF write-up
python build_interactive_demo.py # Exports docs/index.html for GitHub Pages
```

## Repository Structure
- `workflows/` — Frozen Playground workflow JSONs (import-ready).
- `data/dev/` (`D01–D04`) & `data/test/` (`T01–T28`) — 32 synthetic documents across 6 distinct marksheet layouts + 2 wrong-doc traps, plus pre-registered `expected_outcomes.csv` / `.json`.
- `evidence/` — **68 archived raw downloaded Playground run JSONs** (`dev_v2/`, `dev_v3/`, `dev_v4/`, `test_audit/`, `test_baseline/`, `ood_playground/`).
- `results/` — Generated CSV/Markdown tables and failure log.
- `figures/` — Publication-grade plots (`fig1`–`fig4`) + live Playground UI screenshots.
- `writeup/` — 2-page PDF write-up.
- `docs/` — Static interactive explorer (GitHub Pages).

## Data & License
All documents in `data/` are **100% synthetic** with fictional names, roll numbers, institutions, and seals (`SYNTHETIC SPECIMEN` watermarked). No real Aadhaar, PAN, bank, or student records are included. Code and documentation are released under **Apache-2.0**.
