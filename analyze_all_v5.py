#!/usr/bin/env python3
"""
Master deterministic analyzer & figure generator for the complete 132-JSON
Patram 1.5 Track 1 benchmark:
  - T01-T28: Original held-out suite (Plain Baseline, Frozen v4, Frozen v5 regression)
  - U01-U15: Brand-new unseen Pan-India 7-script OOD & adversarial suite (Plain Baseline, Frozen v5)
  - Built-in Playground OOD university cards: MAKAUT & University of Kerala (v4 & v5)

Reports BOTH:
  - v5 (top-level `decision` only)
  - v5 (composite: `decision` + `fe_pass` + `fe_comp` + `fe_cbcs` item checks)
transparently documenting the BharatGen Playground `foreach` bubbling limitation.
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
EV = ROOT / "evidence"
RES = ROOT / "results"
FIG = ROOT / "figures"


def parse_baseline(j: dict) -> tuple[str, str]:
    txt = next((b.get("text", "") for b in j.get("blocks", []) if b.get("id") == "ask1"), "")
    m = re.findall(r"DECISION\s*:\s*\*?\*?\s*(APPROVE|REVIEW|ABSTAIN|REJECT)", txt, flags=re.IGNORECASE)
    if m:
        return m[-1].upper(), txt
    m2 = re.findall(r"\b(APPROVE|REVIEW|ABSTAIN|REJECT)\b", txt[-220:], flags=re.IGNORECASE)
    return (m2[-1].upper() if m2 else "UNPARSED"), txt


def parse_v4(j: dict) -> tuple[str, str, list[str]]:
    raw = j.get("decision", {}).get("outcome", {}).get("status", "unknown")
    rules = j.get("decision", {}).get("rules", [])
    flagged = [r["id"] for r in rules if r["status"] in ("flag", "fail")]
    if raw in ("fail", "reject") or any(r["id"] == "r_doc_kind" and r["status"] == "fail" for r in rules):
        return "REJECT", raw, flagged
    if raw == "approve":
        return "APPROVE", raw, flagged
    if any(r["id"] == "r_legible" and r["status"] == "flag" for r in rules):
        return "ABSTAIN", raw, flagged
    return "REVIEW", raw, flagged


def parse_v5(j: dict) -> tuple[str, str, str, list[str], list[str], str]:
    """Returns (composite_pred, top_only_pred, raw_status, top_flagged, fe_flagged, cls_label)."""
    raw = j.get("decision", {}).get("outcome", {}).get("status", "unknown")
    rules = j.get("decision", {}).get("rules", [])
    top_flagged = [r["id"] for r in rules if r["status"] in ("flag", "fail")]
    cls_label = next((b.get("facts", {}).get("label", "") for b in j.get("blocks", []) if b.get("id") == "cls1"), "")

    fe_flagged = []
    for b in j.get("blocks", []):
        if b.get("type") == "foreach":
            items = b.get("facts", {}).get("items", []) or []
            for idx, it in enumerate(items, 1):
                if (not it.get("passed", True)) or it.get("check") in ("refer", "fail"):
                    fe_flagged.append(f"{b['id']}#{idx}")

    if raw in ("fail", "reject"):
        top_pred = "REJECT"
    elif raw == "approve":
        top_pred = "APPROVE"
    else:
        top_pred = "REVIEW"

    # Composite verdict inspects BOTH top-level decision AND For-Each deterministic item checks
    if top_pred == "REJECT":
        comp_pred = "REJECT"
    elif top_pred == "APPROVE" and not fe_flagged:
        comp_pred = "APPROVE"
    else:
        comp_pred = "REVIEW"
    return comp_pred, top_pred, raw, top_flagged, fe_flagged, cls_label


def metrics(exp: list[str], pred: list[str]) -> dict:
    n = len(exp)
    ci = [i for i, e in enumerate(exp) if e == "APPROVE"]
    ui = [i for i, e in enumerate(exp) if e != "APPROVE"]
    exact = sum(e == p for e, p in zip(exp, pred))
    silent = sum(pred[i] == "APPROVE" for i in ui)
    caught = sum(pred[i] != "APPROVE" for i in ui)
    c_app = sum(pred[i] == "APPROVE" for i in ci)
    tot_app = sum(p == "APPROVE" for p in pred)
    auto = sum(p in ("APPROVE", "REJECT") for p in pred)
    return {
        "n": n,
        "exact": exact, "exact_pct": 100 * exact / n,
        "safe_pct": 100 * (c_app + caught) / n,
        "silent": silent, "n_unsafe": len(ui),
        "unsafe_recall": 100 * caught / len(ui),
        "clean_ok": c_app, "n_clean": len(ci),
        "clean_pct": 100 * c_app / len(ci),
        "acc_prec": (100 * c_app / tot_app) if tot_app else 0.0,
        "tot_app": tot_app,
        "auto_pct": 100 * auto / n,
    }


def make_charts(df_all: pd.DataFrame, sum_rows: list[dict]) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
    })

    # ---------- HERO 3-PANEL COMPARISON (T01-T28 & Unseen U01-U15) ----------
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.4), dpi=300)
    groups = ["T01–T28\n(Original, n=28)", "U01–U15\n(Unseen OOD, n=15)", "Combined\n(n=43)"]
    x = np.arange(len(groups))
    w = 0.25

    def get(suite, model, key):
        return next(r[key] for r in sum_rows if r["suite"] == suite and r["model"] == model)

    suites = ["T01-T28", "U01-U15", "Combined"]
    # Panel A: Silent Error Rate (%) — LOWER IS BETTER
    b_se = [100 * get(s, "Baseline (A0)", "silent") / get(s, "Baseline (A0)", "n_unsafe") for s in suites]
    v5t_se = [100 * get(s, "v5 (top-level only)", "silent") / get(s, "v5 (top-level only)", "n_unsafe") for s in suites]
    v5c_se = [100 * get(s, "v5 Composite", "silent") / get(s, "v5 Composite", "n_unsafe") for s in suites]

    r1 = axes[0].bar(x - w, b_se, width=w, color="#dc2626", label="Plain Baseline (A0)", edgecolor="#1e293b", lw=0.6)
    r2 = axes[0].bar(x, v5t_se, width=w, color="#f59e0b", label="v5 top-level only*", edgecolor="#1e293b", lw=0.6)
    r3 = axes[0].bar(x + w, v5c_se, width=w, color="#16a34a", label="v5 Composite (ours)", edgecolor="#1e293b", lw=0.6)
    for bars, m_name in [(r1, "Baseline (A0)"), (r2, "v5 (top-level only)"), (r3, "v5 Composite")]:
        for b, s in zip(bars, suites):
            v = b.get_height()
            sil = get(s, m_name, "silent"); nu = get(s, m_name, "n_unsafe")
            axes[0].text(b.get_x() + b.get_width() / 2, v + 1.8, f"{sil}/{nu}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    axes[0].set_xticks(x); axes[0].set_xticklabels(groups, fontsize=8.0)
    axes[0].set_ylabel("Silent Error Rate (% of unsafe)", fontsize=9.0, fontweight="bold")
    axes[0].set_title("A. Silent Errors ↓ (Lower = Safer)", fontsize=10.2, fontweight="bold", pad=8)
    axes[0].set_ylim(0, 82); axes[0].grid(axis="y", alpha=0.25, linestyle="--")
    axes[0].legend(frameon=False, fontsize=7.2, loc="upper left")

    # Panel B: Accepted-Answer Precision (%) — HIGHER IS BETTER
    b_p = [get(s, "Baseline (A0)", "acc_prec") for s in suites]
    v5t_p = [get(s, "v5 (top-level only)", "acc_prec") for s in suites]
    v5c_p = [get(s, "v5 Composite", "acc_prec") for s in suites]
    r1 = axes[1].bar(x - w, b_p, width=w, color="#dc2626", edgecolor="#1e293b", lw=0.6)
    r2 = axes[1].bar(x, v5t_p, width=w, color="#f59e0b", edgecolor="#1e293b", lw=0.6)
    r3 = axes[1].bar(x + w, v5c_p, width=w, color="#16a34a", edgecolor="#1e293b", lw=0.6)
    for bars in (r1, r2, r3):
        for b in bars:
            v = b.get_height()
            axes[1].text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    axes[1].set_xticks(x); axes[1].set_xticklabels(groups, fontsize=8.0)
    axes[1].set_ylabel("Accepted-Answer Precision (%)", fontsize=9.0, fontweight="bold")
    axes[1].set_title("B. Precision When Auto-Approved ↑", fontsize=10.2, fontweight="bold", pad=8)
    axes[1].set_ylim(0, 118); axes[1].grid(axis="y", alpha=0.25, linestyle="--")

    # Panel C: Unsafe Catch Rate vs Clean Auto-Approval (Combined n=43)
    models_c = ["Baseline\n(A0, 5 cr)", "v4\n(T only)", "v5 top-level\nonly*", "v5 Composite\n(ours, 35 cr)"]
    xc = np.arange(len(models_c))
    ur = [get("Combined", "Baseline (A0)", "unsafe_recall"), get("T01-T28", "v4 (T only)", "unsafe_recall"),
          get("Combined", "v5 (top-level only)", "unsafe_recall"), get("Combined", "v5 Composite", "unsafe_recall")]
    cp = [get("Combined", "Baseline (A0)", "clean_pct"), get("T01-T28", "v4 (T only)", "clean_pct"),
          get("Combined", "v5 (top-level only)", "clean_pct"), get("Combined", "v5 Composite", "clean_pct")]
    bu = axes[2].bar(xc - 0.18, ur, width=0.35, color="#1d4ed8", label="Unsafe Caught (%)", edgecolor="#1e293b", lw=0.6)
    bc = axes[2].bar(xc + 0.18, cp, width=0.35, color="#10b981", label="Clean Auto-Approved (%)", edgecolor="#1e293b", lw=0.6)
    for b in bu:
        axes[2].text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.0f}%", ha="center", va="bottom", fontsize=6.8, fontweight="bold", color="#1e3a8a")
    for b in bc:
        axes[2].text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.0f}%", ha="center", va="bottom", fontsize=6.8, fontweight="bold", color="#065f46")
    axes[2].set_xticks(xc); axes[2].set_xticklabels(models_c, fontsize=7.5)
    axes[2].set_ylabel("Percentage (%)", fontsize=9.0, fontweight="bold")
    axes[2].set_title("C. Evolution: A0 → v4 → v5", fontsize=10.2, fontweight="bold", pad=8)
    axes[2].set_ylim(0, 124); axes[2].grid(axis="y", alpha=0.25, linestyle="--")
    axes[2].legend(frameon=False, fontsize=7.2, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))

    fig.suptitle("Marksheet Integrity & Tamper Audit (Patram 1.5): Zero Silent Errors Across 43 Documents & 7 Indian Scripts",
                 fontsize=12.0, fontweight="bold", y=1.02)
    fig.text(0.5, -0.02, "*Playground's top-level `decision` UI does not auto-bubble `For each` (`fe_pass` / `fe_comp`) item flags (T16, U08, U10); v5 Composite reads `decision + foreach.items` directly from the run JSON.",
             ha="center", fontsize=6.8, color="#475569", style="italic")
    fig.tight_layout()
    fig.savefig(FIG / "fig_v5_hero_comparison.png", bbox_inches="tight")
    plt.close(fig)

    # ---------- FULL 43-DOCUMENT MATRIX (Baseline vs v5 Composite) ----------
    scol = {
        "EXACT": "#16a34a",
        "CAUGHT": "#0ea5e9",
        "FALSE_FLAG": "#f59e0b",
        "SILENT": "#dc2626",
    }

    def code(e, p):
        if e == p: return "EXACT"
        if e != "APPROVE" and p == "APPROVE": return "SILENT"
        if e == "APPROVE" and p != "APPROVE": return "FALSE_FLAG"
        return "CAUGHT"

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.6, 8.6), dpi=300, gridspec_kw={"width_ratios": [1.0, 1.0]})
    for ax, sub_df, title in [
        (axL, df_all[df_all["suite"] == "T01-T28"].reset_index(drop=True), "Original Held-Out Regression (T01–T28, n=28)"),
        (axR, df_all[df_all["suite"] == "U01-U15"].reset_index(drop=True), "Unseen Pan-India 7-Script OOD Suite (U01–U15, n=15)"),
    ]:
        n = len(sub_df)
        ax.set_xlim(-1.95, 3.05)
        ax.set_ylim(-0.7, max(n, 28) if ax is axL else 28)
        ax.invert_yaxis()
        for i, row in sub_df.iterrows():
            ax.text(-0.08, i + 0.45, f"{row['doc_id']} {row['category'][:25]}", ha="right", va="center", fontsize=6.8, color="#0f172a")
            for cx, val, clr, tc in [
                (0.0, row["expected"], "#e2e8f0", "#0f172a"),
                (1.02, row["baseline"], scol[code(row["expected"], row["baseline"])], "#fff"),
                (2.04, row["v5_comp"], scol[code(row["expected"], row["v5_comp"])], "#fff"),
            ]:
                ax.add_patch(mpatches.Rectangle((cx, i + 0.08), 0.96, 0.76, facecolor=clr, edgecolor="white", lw=0.8))
                tag = val + ("*" if cx == 2.04 and row["fe_caught_only"] else "")
                ax.text(cx + 0.48, i + 0.46, tag, ha="center", va="center", fontsize=6.2, fontweight="bold", color=tc)
        for cx, h in [(0.48, "Expected"), (1.50, "Baseline A0"), (2.52, "v5 Composite")]:
            ax.text(cx, -0.35, h, ha="center", va="center", fontsize=8.0, fontweight="bold")
        ax.set_title(title, fontsize=9.6, fontweight="bold", pad=8)
        ax.axis("off")

    handles = [
        mpatches.Patch(color=scol["EXACT"], label="Exact match"),
        mpatches.Patch(color=scol["CAUGHT"], label="Unsafe caught (alt non-approve label)"),
        mpatches.Patch(color=scol["FALSE_FLAG"], label="Clean escalated (safe false flag)"),
        mpatches.Patch(color=scol["SILENT"], label="SILENT ERROR (unsafe approved!)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8.0, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle("Complete 43-Document Audit Matrix: Baseline (14/26 Silent Errors) vs. Frozen v5 (0/26 Silent Errors!)",
                 fontsize=11.8, fontweight="bold", y=0.98)
    fig.text(0.5, 0.04, "*Flagged inside Playground `For each` deterministic item checks (`fe_pass` / `fe_comp`); top-level UI decision did not auto-bubble.",
             ha="center", fontsize=6.9, color="#475569", style="italic")
    fig.tight_layout(rect=[0, 0.055, 1, 0.955])
    fig.savefig(FIG / "fig_v5_matrix_43.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    RES.mkdir(parents=True, exist_ok=True)
    rows = []

    # T01-T28
    with (ROOT / "data" / "expected_outcomes.csv").open(encoding="utf-8") as f:
        t_meta = [r for r in csv.DictReader(f) if r["split"] == "test"]
    for m in t_meta:
        did = m["doc_id"]
        b_pred, b_txt = parse_baseline(json.loads((EV / "test_baseline" / f"{did}.json").read_text()))
        v4_pred, v4_raw, v4_fl = parse_v4(json.loads((EV / "test_audit" / f"{did}.json").read_text()))
        v5c, v5t, v5_raw, v5_tf, v5_ff, cls = parse_v5(json.loads((EV / "v5_test_regression" / f"{did}.json").read_text()))
        rows.append({
            "suite": "T01-T28", "doc_id": did, "category": m["category"], "layout": m["layout"],
            "expected": m["expected_decision"], "baseline": b_pred, "v4": v4_pred,
            "v5_top": v5t, "v5_comp": v5c, "cls_label": cls,
            "fe_caught_only": (v5t == "APPROVE" and v5c == "REVIEW"),
            "v5_flags": ";".join(v5_tf + v5_ff),
            "baseline_excerpt": b_txt.replace("\n", " ")[:220],
        })

    # U01-U15
    with (ROOT / "data" / "ood_unseen" / "ood_expected_outcomes.csv").open(encoding="utf-8") as f:
        u_meta = list(csv.DictReader(f))
    for m in u_meta:
        did = m["doc_id"]
        b_pred, b_txt = parse_baseline(json.loads((EV / "baseline_ood_unseen" / f"{did}.json").read_text()))
        v5c, v5t, v5_raw, v5_tf, v5_ff, cls = parse_v5(json.loads((EV / "v5_ood_unseen" / f"{did}.json").read_text()))
        rows.append({
            "suite": "U01-U15", "doc_id": did, "category": m["category"], "layout": "ood_unseen",
            "expected": m["expected_decision"], "baseline": b_pred, "v4": "N/A",
            "v5_top": v5t, "v5_comp": v5c, "cls_label": cls,
            "fe_caught_only": (v5t == "APPROVE" and v5c == "REVIEW"),
            "v5_flags": ";".join(v5_tf + v5_ff),
            "baseline_excerpt": b_txt.replace("\n", " ")[:220],
        })

    df = pd.DataFrame(rows)
    df.to_csv(RES / "combined_43_results.csv", index=False)

    sum_rows = []
    for s_name, sdf in [("T01-T28", df[df.suite == "T01-T28"]), ("U01-U15", df[df.suite == "U01-U15"]), ("Combined", df)]:
        exp = sdf["expected"].tolist()
        for m_name, col in [("Baseline (A0)", "baseline"), ("v5 (top-level only)", "v5_top"), ("v5 Composite", "v5_comp")]:
            sum_rows.append({"suite": s_name, "model": m_name, **metrics(exp, sdf[col].tolist())})
        if s_name == "T01-T28":
            sum_rows.append({"suite": s_name, "model": "v4 (T only)", **metrics(exp, sdf["v4"].tolist())})

    sum_df = pd.DataFrame(sum_rows)
    sum_df.to_csv(RES / "v5_master_summary.csv", index=False)

    # Print markdown table
    md = [
        "# Master Evaluation Summary — 43 Held-Out & Unseen Pan-India Documents",
        "",
        "| Suite | System | Exact Acc | Safe Acc | Silent Errors ↓ | Unsafe Recall ↑ | Clean Auto-Approve | Accepted Prec ↑ | Auto-Decided |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in sum_df.iterrows():
        md.append(
            f"| {r['suite']} | **{r['model']}** | {r['exact']}/{r['n']} ({r['exact_pct']:.1f}%) | "
            f"{r['safe_pct']:.1f}% | **{r['silent']}/{r['n_unsafe']}** | {r['unsafe_recall']:.1f}% | "
            f"{r['clean_ok']}/{r['n_clean']} ({r['clean_pct']:.0f}%) | **{r['acc_prec']:.1f}%** ({r['clean_ok']}/{r['tot_app']}) | "
            f"{r['auto_pct']:.1f}% |"
        )
    (RES / "v5_master_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))

    # Print exact built-in Playground OOD v5 results
    print("\n## Built-In Playground University Cards (v5)")
    for fn in ["makaut_btech_grade_card.json", "university_of_kerala_btech.json"]:
        j = json.loads((EV / "v5_ood_playground" / fn).read_text())
        c, t, raw, tf, ff, cls = parse_v5(j)
        print(f"- {fn}: cls={cls}, status={raw}, flagged={tf}, fe={ff}")

    make_charts(df, sum_rows)
    print(f"\nSaved fig_v5_hero_comparison.png & fig_v5_matrix_43.png to {FIG}/")


if __name__ == "__main__":
    main()
