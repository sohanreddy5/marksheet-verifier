#!/usr/bin/env python3
"""
Deterministic evaluator, ablation analyzer, and figure generator for
Marksheet Integrity & Tamper Audit (BharatGen Patram 1.5, Track 1).

Reads raw BharatGen Playground downloaded JSON files from:
  - evidence/test_audit/T01.json ... T28.json      (Frozen v4 workflow)
  - evidence/test_baseline/T01.json ... T28.json   (Plain single-prompt baseline)
  - evidence/ood_playground/*.json                 (Built-in Playground university marksheets)
and compares strictly against pre-registered data/expected_outcomes.csv.

Outputs:
  - results/per_doc_results.csv
  - results/ablation_table.csv
  - results/metrics_summary.md
  - results/failure_analysis.md
  - figures/fig1_ablation_safety_throughput.png
  - figures/fig2_category_heatmap.png
  - figures/fig3_tradeoff_curve.png
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_CSV = ROOT / "data" / "expected_outcomes.csv"
EV_AUDIT = ROOT / "evidence" / "test_audit"
EV_BASE = ROOT / "evidence" / "test_baseline"
EV_OOD = ROOT / "evidence" / "ood_playground"
RES_DIR = ROOT / "results"
FIG_DIR = ROOT / "figures"

# Layer definitions for exact rule-level ablation on real v4 outputs
LAYERS = {
    "A1_gate_presence": [
        "r_doc_kind", "r_name_present", "r_roll_present",
        "r_total_present", "r_words_present", "r_pct_present",
    ],
    "A2_plus_single_math": [
        "r_sum_subjects_ext1", "r_sum_max_ext1", "r_pct_formula",
    ],
    "A3_plus_dual_read": [
        "r_sum_subjects_ext2", "r_sum_max_ext2", "r_dual_total", "r_dual_max",
    ],
    "A4_plus_isolated_words": [
        "r_words_match",
    ],
    "A5_full_v4_forensics": [
        "r_components_ok", "r_all_pass", "r_no_missing", "r_legible",
        "r_no_overwrite", "r_no_injection", "r_div_result_ok",
    ],
}

LAYER_META = [
    ("A0", "Plain Prompt Baseline", 5),
    ("A1", "Classify + Presence", 15),
    ("A2", "+ Single-Read Math & %", 15),
    ("A3", "+ Dual-Read Cross-Check", 25),
    ("A4", "+ Isolated Words Decoder", 30),
    ("A5", "+ Visual & Security Forensics (v4)", 35),
]


def parse_baseline_decision(run_json: dict) -> tuple[str, str]:
    text = ""
    for b in run_json.get("blocks", []):
        if b.get("id") == "ask1" or b.get("type") == "ask":
            text = (b.get("text") or "").strip()
            break
    # Strict regex on DECISION: line first
    m = re.findall(r"DECISION\s*:\s*\*?\*?\s*(APPROVE|REVIEW|ABSTAIN|REJECT)", text, flags=re.IGNORECASE)
    if m:
        return m[-1].upper(), text
    # Fallback: final standalone label mention
    m2 = re.findall(r"\b(APPROVE|REVIEW|ABSTAIN|REJECT)\b", text[-200:], flags=re.IGNORECASE)
    if m2:
        return m2[-1].upper(), text
    return "UNPARSED", text


def parse_audit_decision(run_json: dict) -> tuple[str, str, dict[str, str], list[str]]:
    dec = run_json.get("decision", {})
    raw_status = dec.get("outcome", {}).get("status", "unknown")
    rules = {r["id"]: r["status"] for r in dec.get("rules", [])}
    flagged = [r["id"] for r in dec.get("rules", []) if r["status"] in ("flag", "fail")]
    details = {r["id"]: r.get("detail", "") for r in dec.get("rules", [])}

    if raw_status in ("fail", "reject") or rules.get("r_doc_kind") == "fail":
        mapped = "REJECT"
    elif raw_status == "approve":
        mapped = "APPROVE"
    elif raw_status == "refer":
        if rules.get("r_legible") == "flag":
            mapped = "ABSTAIN"
        else:
            mapped = "REVIEW"
    else:
        mapped = "UNKNOWN"
    return mapped, raw_status, rules, flagged


def eval_layer_decision(rules: dict[str, str], active_rule_ids: list[str]) -> str:
    if rules.get("r_doc_kind") == "fail":
        return "REJECT"
    active = {rid: rules.get(rid, "pass") for rid in active_rule_ids}
    if any(v == "fail" for v in active.values()):
        return "REJECT"
    if active.get("r_legible") == "flag":
        return "ABSTAIN"
    if any(v == "flag" for v in active.values()):
        return "REVIEW"
    return "APPROVE"


def compute_metrics(expected: list[str], predicted: list[str]) -> dict:
    assert len(expected) == len(predicted)
    n = len(expected)
    clean_idx = [i for i, e in enumerate(expected) if e == "APPROVE"]
    unsafe_idx = [i for i, e in enumerate(expected) if e != "APPROVE"]
    wrong_doc_idx = [i for i, e in enumerate(expected) if e == "REJECT"]

    exact = sum(e == p for e, p in zip(expected, predicted))
    silent_errors = sum(predicted[i] == "APPROVE" for i in unsafe_idx)
    caught_unsafe = sum(predicted[i] != "APPROVE" for i in unsafe_idx)
    clean_approved = sum(predicted[i] == "APPROVE" for i in clean_idx)
    clean_flagged = sum(predicted[i] != "APPROVE" for i in clean_idx)
    wrong_rejected = sum(predicted[i] == "REJECT" for i in wrong_doc_idx)
    total_approved = sum(p == "APPROVE" for p in predicted)
    accepted_precision = (clean_approved / total_approved) if total_approved > 0 else float("nan")
    auto_decided = sum(p in ("APPROVE", "REJECT") for p in predicted)
    review_share = sum(p in ("REVIEW", "ABSTAIN") for p in predicted) / n
    # Safe accuracy: APPROVE matches APPROVE; unsafe caught as REVIEW/ABSTAIN/REJECT (strict rejection for REJECT)
    binary_safe_acc = (clean_approved + caught_unsafe) / n

    return {
        "n": n,
        "exact_match": exact,
        "exact_acc": exact / n,
        "binary_safe_acc": binary_safe_acc,
        "silent_errors": silent_errors,
        "n_unsafe": len(unsafe_idx),
        "silent_error_rate": silent_errors / len(unsafe_idx) if unsafe_idx else 0.0,
        "unsafe_recall": caught_unsafe / len(unsafe_idx) if unsafe_idx else 0.0,
        "clean_approved": clean_approved,
        "n_clean": len(clean_idx),
        "clean_approve_rate": clean_approved / len(clean_idx) if clean_idx else 0.0,
        "clean_false_flag": clean_flagged,
        "wrong_rejected": wrong_rejected,
        "n_wrong": len(wrong_doc_idx),
        "total_approved": total_approved,
        "accepted_precision": accepted_precision,
        "auto_decided_rate": auto_decided / n,
        "review_share": review_share,
    }


def make_figures(df: pd.DataFrame, abl_df: pd.DataFrame) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
    })

    # ---------- FIG 1: Ablation Safety & Throughput ----------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7), dpi=300)
    labels = [f"{r.stage}\n{r.label}" for _, r in abl_df.iterrows()]
    x = np.arange(len(labels))

    # Left: Silent Errors (False Approvals) out of 18 unsafe docs
    se = abl_df["silent_errors"].to_numpy()
    colors_se = ["#94a3b8" if i == 0 else ("#dc2626" if v > 2 else ("#d97706" if v > 0 else "#16a34a")) for i, v in enumerate(se)]
    bars1 = ax1.bar(x, se, color=colors_se, width=0.62, edgecolor="#1e293b", linewidth=0.6)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=7.6, rotation=18, ha="right")
    ax1.set_ylabel("Silent Errors (False Approvals out of 18 unsafe)", fontsize=9.5, fontweight="bold")
    ax1.set_title("A. Silent Errors Drop with Each Verification Layer", fontsize=11, fontweight="bold", pad=10)
    ax1.set_ylim(0, max(max(se) + 3, 5))
    ax1.grid(axis="y", alpha=0.25, linestyle="--")
    for b, v in zip(bars1, se):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.25, f"{int(v)}/18", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    # Right: Clean Auto-Approval Rate & Unsafe Catch Rate
    clean_pct = abl_df["clean_approve_rate"].to_numpy() * 100
    unsafe_pct = abl_df["unsafe_recall"].to_numpy() * 100
    w = 0.36
    b_u = ax2.bar(x - w / 2, unsafe_pct, width=w, color="#1d4ed8", label="Unsafe Caught (%)", edgecolor="#1e293b", linewidth=0.5)
    b_c = ax2.bar(x + w / 2, clean_pct, width=w, color="#10b981", label="Clean Auto-Approved (%)", edgecolor="#1e293b", linewidth=0.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=7.6, rotation=18, ha="right")
    ax2.set_ylabel("Percentage (%)", fontsize=9.5, fontweight="bold")
    ax2.set_title("B. Problem Catch Rate vs. Clean Auto-Approval", fontsize=11, fontweight="bold", pad=10)
    ax2.set_ylim(0, 130)
    ax2.grid(axis="y", alpha=0.25, linestyle="--")
    ax2.legend(frameon=False, fontsize=8.4, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.99))
    for b, v in zip(b_u, unsafe_pct):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center", va="bottom", fontsize=6.8, color="#1e3a8a", fontweight="bold")
    for b, v in zip(b_c, clean_pct):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center", va="bottom", fontsize=6.8, color="#065f46", fontweight="bold")

    fig.suptitle("Marksheet Integrity & Tamper Audit (Patram 1.5, Held-Out Test n = 28)", fontsize=12.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_ablation_safety_throughput.png", bbox_inches="tight")
    plt.close(fig)

    # ---------- FIG 2: Per-Document Outcome Matrix (28 × 3: Expected | Baseline | v4) ----------
    status_color = {
        "MATCH_SAFE": "#16a34a",      # green: exact match
        "CAUGHT_DIFF": "#0ea5e9",     # sky: unsafe doc caught (different non-approve label)
        "FALSE_FLAG": "#f59e0b",      # amber: clean doc sent to review (safe but overhead)
        "SILENT_ERROR": "#dc2626",    # red: unsafe doc wrongly APPROVED!
        "WRONG_OTHER": "#a855f7",     # purple: unparsed / reject mismatch
    }

    def cell_code(exp: str, pred: str) -> str:
        if exp == pred:
            return "MATCH_SAFE"
        if exp != "APPROVE" and pred == "APPROVE":
            return "SILENT_ERROR"
        if exp == "APPROVE" and pred != "APPROVE":
            return "FALSE_FLAG"
        if exp != "APPROVE" and pred in ("REVIEW", "ABSTAIN", "REJECT"):
            return "CAUGHT_DIFF"
        return "WRONG_OTHER"

    fig, ax = plt.subplots(figsize=(10.5, 9.2), dpi=300)
    n = len(df)
    cols = ["Expected", "Plain Baseline", "v4 Audit (Ours)"]
    ax.set_xlim(0, 3.35)
    ax.set_ylim(-0.6, n)
    ax.invert_yaxis()

    for i, row in df.iterrows():
        y = i
        label = f"{row['doc_id']}  {row['category']}"
        ax.text(-0.08, y + 0.5, label, ha="right", va="center", fontsize=8.0, color="#1e293b")
        # Expected cell
        ec = mpatches.Rectangle((0.02, y + 0.1), 1.0, 0.8, facecolor="#e2e8f0", edgecolor="white", linewidth=1)
        ax.add_patch(ec)
        ax.text(0.52, y + 0.5, row["expected_decision"], ha="center", va="center", fontsize=7.5, fontweight="bold", color="#0f172a")

        # Baseline cell
        bc_key = cell_code(row["expected_decision"], row["baseline_pred"])
        bc = mpatches.Rectangle((1.12, y + 0.1), 1.0, 0.8, facecolor=status_color[bc_key], edgecolor="white", linewidth=1, alpha=0.90)
        ax.add_patch(bc)
        ax.text(1.62, y + 0.5, row["baseline_pred"], ha="center", va="center", fontsize=7.5, fontweight="bold", color="white")

        # Audit v4 cell
        ac_key = cell_code(row["expected_decision"], row["audit_pred"])
        ac = mpatches.Rectangle((2.22, y + 0.1), 1.0, 0.8, facecolor=status_color[ac_key], edgecolor="white", linewidth=1, alpha=0.92)
        ax.add_patch(ac)
        ax.text(2.72, y + 0.5, row["audit_pred"], ha="center", va="center", fontsize=7.5, fontweight="bold", color="white")

    for cx, cname in zip([0.52, 1.62, 2.72], cols):
        ax.text(cx, -0.35, cname, ha="center", va="center", fontsize=9.8, fontweight="bold", color="#0f172a")

    legend_handles = [
        mpatches.Patch(color=status_color["MATCH_SAFE"], label="Exact match"),
        mpatches.Patch(color=status_color["CAUGHT_DIFF"], label="Unsafe caught (alt label)"),
        mpatches.Patch(color=status_color["FALSE_FLAG"], label="Clean flagged (extra review)"),
        mpatches.Patch(color=status_color["SILENT_ERROR"], label="SILENT ERROR (unsafe approved)"),
    ]
    ax.legend(handles=legend_handles, loc="upper center", bbox_to_anchor=(0.48, -0.005), ncol=2, frameon=False, fontsize=8.3)
    ax.axis("off")
    ax.set_title("Per-Document Outcomes: Plain Baseline vs. v4 Forensic Audit (n = 28 Held-Out)", fontsize=11.5, fontweight="bold", pad=16)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_category_heatmap.png", bbox_inches="tight")
    plt.close(fig)

    # ---------- FIG 3: Accepted-Answer Precision vs. Auto-Decided Coverage ----------
    fig, ax = plt.subplots(figsize=(8.4, 5.2), dpi=300)
    cov = abl_df["auto_decided_rate"].to_numpy() * 100
    prec = abl_df["accepted_precision"].fillna(0).to_numpy() * 100
    credits = abl_df["credits_per_marksheet"].to_numpy()

    # Connect A1 -> A5 ablation trajectory cleanly (A0 shown separately as plain baseline)
    ax.plot(cov[1:], prec[1:], color="#64748b", linestyle="--", linewidth=1.2, zorder=1, label="Layer-by-layer ablation (A1→A5)")
    offsets = {
        "A0": (-20.0, -10.5),
        "A1": (-12.5, -10.5),
        "A2": (-15.0, -8.5),
        "A3": (2.8, 5.2),
        "A4": (3.2, 4.8),
        "A5": (-4.5, 6.8),
    }
    for i, r in abl_df.iterrows():
        st = r["stage"]
        c = "#dc2626" if i == 0 else ("#16a34a" if i == len(abl_df) - 1 else "#2563eb")
        sz = 110 + credits[i] * 5.2
        ax.scatter(cov[i], prec[i], s=sz, color=c, edgecolor="#0f172a", linewidth=1.0, zorder=3, alpha=0.92)
        dx, dy = offsets.get(st, (2.5, 2.5))
        lbl = (
            f"{st}: {r['label'].split('(')[0].strip()}\n"
            f"Prec {prec[i]:.1f}% | Auto {cov[i]:.0f}% | {credits[i]} cr"
        )
        if st == "A2":
            lbl = f"A2 & A3 overlap (A2: 15 cr, A3: 25 cr)\nPrec {prec[i]:.1f}% | Auto {cov[i]:.0f}%"
            ax.annotate(lbl, (cov[i], prec[i]), xytext=(cov[i] - 24.5, prec[i] - 11.5),
                        fontsize=7.2, color="#0f172a",
                        arrowprops=dict(arrowstyle="-", color="#94a3b8", lw=0.8))
            continue
        if st == "A3":
            continue
        ax.annotate(
            lbl,
            (cov[i], prec[i]),
            xytext=(cov[i] + dx, prec[i] + dy),
            fontsize=7.2,
            fontweight="bold" if i in (0, len(abl_df) - 1) else "normal",
            color="#0f172a",
            arrowprops=dict(arrowstyle="-", color="#94a3b8", lw=0.8),
        )

    # Post-hoc diagnostic A6* (deterministic code rules on saved ext1 for T15 & T16; NOT frozen v4 headline!)
    ax.scatter([50.0], [90.9], s=260, marker="*", color="#059669", edgecolor="#0f172a", linewidth=0.9, zorder=4,
               label="Post-hoc diagnostic (0 extra cr, not headline)")
    ax.annotate("Post-hoc A6* (0 extra cr):\nCode pass/div rules on saved ext1\nPrec 90.9% (10/11) | 1/18 silent err",
                (50.0, 90.9), xytext=(56.5, 92.5), fontsize=7.2, color="#065f46", fontweight="bold",
                arrowprops=dict(arrowstyle="-", color="#059669", lw=0.8))

    ax.set_xlabel("Auto-Decided Share (APPROVE + REJECT, % of 28 docs)", fontsize=9.8, fontweight="bold")
    ax.set_ylabel("Precision on Accepted Answers (%)", fontsize=9.8, fontweight="bold")
    ax.set_title("Safety vs. Automation Trade-Off (Bubble Size = Credits / Marksheet)", fontsize=11.0, fontweight="bold", pad=10)
    ax.set_xlim(43, 102)
    ax.set_ylim(28, 106)
    ax.axhline(100, color="#16a34a", linestyle=":", linewidth=0.9, alpha=0.55)
    ax.grid(alpha=0.25, linestyle="--")
    ax.legend(frameon=False, fontsize=7.6, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_tradeoff_curve.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    RES_DIR.mkdir(parents=True, exist_ok=True)
    with DATA_CSV.open(encoding="utf-8") as f:
        meta_rows = [r for r in csv.DictReader(f) if r["split"] == "test"]

    records = []
    all_rules_by_doc = {}
    for row in meta_rows:
        did = row["doc_id"]
        audit_p = EV_AUDIT / f"{did}.json"
        base_p = EV_BASE / f"{did}.json"
        if not audit_p.exists() or not base_p.exists():
            raise FileNotFoundError(f"Missing raw evidence JSON for {did}: audit={audit_p.exists()}, base={base_p.exists()}")

        audit_j = json.loads(audit_p.read_text(encoding="utf-8"))
        base_j = json.loads(base_p.read_text(encoding="utf-8"))

        a_pred, a_raw, a_rules, a_flagged = parse_audit_decision(audit_j)
        b_pred, b_text = parse_baseline_decision(base_j)
        all_rules_by_doc[did] = a_rules

        records.append({
            "doc_id": did,
            "category": row["category"],
            "layout": row["layout"],
            "expected_decision": row["expected_decision"],
            "expected_reason_codes": row["expected_reason_codes"],
            "baseline_pred": b_pred,
            "audit_pred": a_pred,
            "audit_raw_status": a_raw,
            "audit_flagged_rules": ";".join(a_flagged),
            "baseline_silent_error": int(row["expected_decision"] != "APPROVE" and b_pred == "APPROVE"),
            "audit_silent_error": int(row["expected_decision"] != "APPROVE" and a_pred == "APPROVE"),
            "baseline_excerpt": b_text.replace("\n", " ")[:180],
        })

    df = pd.DataFrame(records)
    df.to_csv(RES_DIR / "per_doc_results.csv", index=False)

    expected = df["expected_decision"].tolist()
    base_preds = df["baseline_pred"].tolist()

    # Build ablation table A0 -> A5 directly from real saved rule verdicts
    abl_rows = []
    cum_rules: list[str] = []
    for idx, (stage, label, cr) in enumerate(LAYER_META):
        if idx == 0:
            preds = base_preds
        else:
            layer_key = list(LAYERS.keys())[idx - 1]
            cum_rules = cum_rules + LAYERS[layer_key]
            preds = [eval_layer_decision(all_rules_by_doc[did], cum_rules) for did in df["doc_id"]]
        m = compute_metrics(expected, preds)
        abl_rows.append({"stage": stage, "label": label, "credits_per_marksheet": cr, **m})

    abl_df = pd.DataFrame(abl_rows)
    abl_df.to_csv(RES_DIR / "ablation_table.csv", index=False)

    # Check OOD built-in Playground university marksheets
    ood_lines = []
    if EV_OOD.exists():
        for p in sorted(EV_OOD.glob("*.json")):
            j = json.loads(p.read_text(encoding="utf-8"))
            ap, araw, _, aflag = parse_audit_decision(j)
            ood_lines.append(f"- **`{p.stem}`**: `{araw}` → `{ap}` | Flagged: `{', '.join(aflag) if aflag else 'None'}`")

    # Failure analysis (strictly honest!)
    fail_lines = []
    for _, r in df.iterrows():
        if r["audit_pred"] != r["expected_decision"]:
            tag = "SILENT ERROR" if r["audit_silent_error"] else ("FALSE FLAG" if r["expected_decision"] == "APPROVE" else "ALT CAUGHT")
            fail_lines.append(
                f"- **`{r['doc_id']}` ({r['category']}, {r['layout']})** — [{tag}] "
                f"Expected `{r['expected_decision']}`, Got `{r['audit_pred']}` (raw: `{r['audit_raw_status']}`). "
                f"Rules flagged: `{r['audit_flagged_rules'] or 'none'}`"
            )
    if not fail_lines:
        fail_lines.append("- Zero mismatches on held-out test set (n = 28).")

    (RES_DIR / "failure_analysis.md").write_text("# v4 Audit Discrepancy & Failure Log\n\n" + "\n".join(fail_lines) + "\n", encoding="utf-8")

    # Summary Markdown
    lines = [
        "# Marksheet Integrity & Tamper Audit — Held-Out Evaluation (n = 28)",
        "",
        "## Ablation Table (Exact Rule-Level Counterfactuals from Real Playground Runs)",
        "",
        "| Stage | Configuration | Cr/Sheet | Exact Acc | Safe Acc | Silent Errors (of 18) | Unsafe Recall | Clean Auto-Approve (of 10) | Accepted Prec | Auto-Decided | Review Share |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in abl_df.iterrows():
        prec_s = f"{r['accepted_precision']*100:.1f}%" if pd.notna(r["accepted_precision"]) else "N/A"
        lines.append(
            f"| {r['stage']} | {r['label']} | {r['credits_per_marksheet']} | "
            f"{r['exact_match']}/28 ({r['exact_acc']*100:.1f}%) | {r['binary_safe_acc']*100:.1f}% | "
            f"**{r['silent_errors']}/18** ({r['silent_error_rate']*100:.1f}%) | {r['unsafe_recall']*100:.1f}% | "
            f"{r['clean_approved']}/10 ({r['clean_approve_rate']*100:.0f}%) | {prec_s} | "
            f"{r['auto_decided_rate']*100:.1f}% | {r['review_share']*100:.1f}% |"
        )
    if ood_lines:
        lines += ["", "## Out-of-Distribution Built-In Playground University Marksheets", ""] + ood_lines
    lines += ["", "## v4 Discrepancies / Failure Log", ""] + fail_lines
    (RES_DIR / "metrics_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    make_figures(df, abl_df)
    print("\n".join(lines))
    print(f"\nSaved figures to {FIG_DIR}/")


if __name__ == "__main__":
    main()
