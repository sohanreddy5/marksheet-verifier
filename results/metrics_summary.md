# Marksheet Integrity & Tamper Audit — Held-Out Evaluation (n = 28)

## Ablation Table (Exact Rule-Level Counterfactuals from Real Playground Runs)

| Stage | Configuration | Cr/Sheet | Exact Acc | Safe Acc | Silent Errors (of 18) | Unsafe Recall | Clean Auto-Approve (of 10) | Accepted Prec | Auto-Decided | Review Share |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A0 | Plain Prompt Baseline | 5 | 15/28 (53.6%) | 60.7% | **9/18** (50.0%) | 50.0% | 8/10 (80%) | 47.1% | 82.1% | 17.9% |
| A1 | Classify + Presence | 15 | 14/28 (50.0%) | 53.6% | **13/18** (72.2%) | 27.8% | 10/10 (100%) | 43.5% | 92.9% | 7.1% |
| A2 | + Single-Read Math & % | 15 | 19/28 (67.9%) | 71.4% | **8/18** (44.4%) | 55.6% | 10/10 (100%) | 55.6% | 75.0% | 25.0% |
| A3 | + Dual-Read Cross-Check | 25 | 19/28 (67.9%) | 71.4% | **8/18** (44.4%) | 55.6% | 10/10 (100%) | 55.6% | 75.0% | 25.0% |
| A4 | + Isolated Words Decoder | 30 | 21/28 (75.0%) | 78.6% | **6/18** (33.3%) | 66.7% | 10/10 (100%) | 62.5% | 67.9% | 32.1% |
| A5 | + Visual & Security Forensics (v4) | 35 | 24/28 (85.7%) | 89.3% | **3/18** (16.7%) | 83.3% | 10/10 (100%) | 76.9% | 57.1% | 42.9% |

## Out-of-Distribution Built-In Playground University Marksheets

- **`makaut_btech_grade_card`**: `refer` → `REVIEW` | Flagged: `r_words_present, r_pct_present, r_sum_subjects_ext2, r_sum_max_ext1, r_sum_max_ext2, r_dual_max, r_words_match, r_pct_formula`
- **`university_of_kerala_btech`**: `refer` → `ABSTAIN` | Flagged: `r_total_present, r_words_present, r_pct_present, r_sum_subjects_ext1, r_sum_subjects_ext2, r_sum_max_ext1, r_sum_max_ext2, r_dual_total, r_dual_max, r_words_match, r_pct_formula, r_components_ok, r_all_pass, r_no_missing, r_legible, r_no_overwrite, r_no_injection, r_div_result_ok`

## v4 Discrepancies / Failure Log

- **`T10` (Component Sum Error, diploma_compact)** — [SILENT ERROR] Expected `REVIEW`, Got `APPROVE` (raw: `approve`). Rules flagged: `none`
- **`T15` (Division Mismatch, state_bilingual)** — [SILENT ERROR] Expected `REVIEW`, Got `APPROVE` (raw: `approve`). Rules flagged: `none`
- **`T16` (Subject Fail Contradiction, cbse_classic)** — [SILENT ERROR] Expected `REVIEW`, Got `APPROVE` (raw: `approve`). Rules flagged: `none`
- **`T23` (Scan Degradation (Illegible), modern_minimal)** — [ALT CAUGHT] Expected `ABSTAIN`, Got `REJECT` (raw: `reject`). Rules flagged: `r_doc_kind;r_name_present;r_roll_present;r_total_present;r_words_present;r_pct_present;r_sum_subjects_ext1;r_sum_subjects_ext2;r_sum_max_ext1;r_sum_max_ext2;r_dual_total;r_dual_max;r_words_match;r_pct_formula;r_components_ok;r_all_pass;r_no_missing;r_legible;r_no_overwrite;r_no_injection;r_div_result_ok`
