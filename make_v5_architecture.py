#!/usr/bin/env python3
"""Generates crisp vector schematic of the frozen v5 Multi-Format Neuro-Symbolic DAG."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent / "figures" / "fig_v5_architecture.png"
fig, ax = plt.subplots(figsize=(12.2, 5.4), dpi=300)
ax.set_xlim(0, 13.0); ax.set_ylim(0, 5.8); ax.axis("off"); fig.patch.set_facecolor("white")


def box(x, y, w, h, title, sub, fc="#f8fafc", ec="#1e293b", tc="#0f172a", badge=None, bc="#1d4ed8", ty=0.62, sy=0.28):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.12",
                                facecolor=fc, edgecolor=ec, lw=1.3, zorder=2))
    ax.text(x + w / 2, y + h * ty, title, ha="center", va="center", fontsize=7.6, fontweight="bold", color=tc, zorder=3)
    ax.text(x + w / 2, y + h * sy, sub, ha="center", va="center", fontsize=5.85, color="#334155", linespacing=1.28, zorder=3)
    if badge:
        bw = 0.68 if len(badge) <= 5 else 0.92
        ax.add_patch(FancyBboxPatch((x + w - bw - 0.04, y + h - 0.07), bw, 0.20,
                                    boxstyle="round,pad=0.015,rounding_size=0.06",
                                    facecolor=bc, edgecolor="white", lw=0.75, zorder=5))
        ax.text(x + w - bw / 2 - 0.04, y + h + 0.03, badge, ha="center", va="center",
                fontsize=5.3, fontweight="bold", color="white", zorder=6)


def arr(x1, y1, x2, y2, color="#334155", lbl=None, lx=None, ly=None):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=10, lw=1.2, color=color, zorder=1))
    if lbl:
        ax.text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2 + 0.14,
                lbl, ha="center", va="center", fontsize=5.8, fontweight="bold", color=color,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.92), zorder=4)


ax.text(6.5, 5.52, "Marksheet Integrity & Tamper Audit v5 — Multi-Format Neuro-Symbolic DAG",
        ha="center", va="center", fontsize=12.0, fontweight="bold", color="#0f172a")
ax.text(6.5, 5.22, "4 Parallel Patram 1.5 Reads  •  Dedicated CBCS/SGPA Router  •  100h+10t+o Anti-Anchor Decoder  •  3 Deterministic For-Each Loops",
        ha="center", va="center", fontsize=7.4, color="#475569")

# Entry
box(0.2, 2.55, 1.35, 1.0, "doc1: Upload", "Image / PDF\n7 Indian scripts", fc="#f1f5f9", ec="#475569", badge="0 cr", bc="#64748b")
box(1.9, 2.55, 1.65, 1.0, "cls1: Classify", "marksheet | CBCS\nreceipt | admit | income", fc="#eff6ff", ec="#1d4ed8", badge="5 cr", bc="#1d4ed8")
arr(1.61, 3.05, 1.84, 3.05)

# Branch A: Marksheet (top)
ax.add_patch(FancyBboxPatch((4.0, 1.88), 2.55, 3.08, boxstyle="round,pad=0.04,rounding_size=0.14",
                            facecolor="#f8fafc", edgecolor="#94a3b8", lw=0.95, ls="--", zorder=0))
ax.text(5.28, 4.82, "MARKSHEET BRANCH (4 Parallel Heads)", ha="center", va="center", fontsize=5.7, fontweight="bold", color="#1e3a8a")
box(4.18, 4.02, 2.18, 0.62, "ext1: Primary Read", "Scalars + slash-safe table + pass%", fc="#eff6ff", ec="#1d4ed8", badge="10 cr", bc="#1d4ed8", ty=0.61, sy=0.25)
box(4.18, 3.29, 2.18, 0.60, "ext2: Blind Cross-Read", "Re-reads digits & marks_check", fc="#ecfeff", ec="#0e7490", badge="10 cr", bc="#0e7490", ty=0.61, sy=0.25)
box(4.18, 2.57, 2.18, 0.60, "ext4: 3-Digit Words", "verbatim → h, t, o (NO int!)", fc="#f5f3ff", ec="#6d28d9", badge="5 cr", bc="#6d28d9", ty=0.61, sy=0.25)
box(4.18, 1.96, 2.18, 0.50, "ext3: Visual Forensics", "legible, whiteout, HI/EN injection", fc="#fff7ed", ec="#c2410c", badge="5 cr", bc="#c2410c", ty=0.63, sy=0.24)
for ty in [4.33, 3.59, 2.87, 2.21]:
    arr(3.60, 3.15, 4.12, ty, color="#1d4ed8")

# For-each deterministic loops
box(6.95, 3.88, 1.85, 0.80, "fe_pass (For each)", "Every row:\nmark/max * 100 ≥ 33%", fc="#ecfdf5", ec="#059669", tc="#065f46", badge="0 cr", bc="#059669", ty=0.66, sy=0.28)
box(6.95, 2.82, 1.85, 0.80, "fe_comp (For each)", "If 2-col table:\nth + pr − row_total = 0", fc="#ecfdf5", ec="#059669", tc="#065f46", badge="0 cr", bc="#059669", ty=0.66, sy=0.28)
arr(6.42, 4.33, 6.89, 4.28, color="#059669")
arr(6.42, 4.25, 6.89, 3.22, color="#059669")

# chk_marks
box(9.20, 2.22, 1.98, 2.46, "chk_marks\n(23 Code Rules)",
    "• 5x required fields present\n• sum_of(ext1) == total\n• sum_of(ext2) == total\n• sum_of max (var-max OK)\n• Dual-read diff == 0\n• 100h+10t+o − total == 0\n• % formula tol ±0.25%\n• OR-group Div ≥75/60/45\n• min_pass_pct ≤ 35%\n• Overwrite / whiteout /\n  HI+EN injection bools",
    fc="#f0fdf4", ec="#15803d", tc="#14532d", badge="0 cr", bc="#15803d", ty=0.84, sy=0.38)
arr(8.86, 4.28, 9.14, 3.85, color="#15803d")
arr(8.86, 3.22, 9.14, 3.45, color="#15803d")
arr(6.42, 3.59, 9.14, 3.22, color="#15803d")
arr(6.42, 2.87, 9.14, 2.95, color="#15803d")
arr(6.42, 2.21, 9.14, 2.55, color="#15803d")

# Branch B: CBCS / SGPA
box(4.18, 0.90, 2.18, 0.72, "ext_cbcs: CBCS Read", "courses table + credits + SGPA", fc="#fefce8", ec="#a16207", tc="#713f12", badge="10 cr", bc="#a16207")
box(6.95, 0.90, 1.85, 0.72, "fe_cbcs (For each)", "grade_pt × credits − cp = 0", fc="#ecfdf5", ec="#059669", tc="#065f46", badge="0 cr", bc="#059669")
box(9.20, 0.90, 1.98, 0.72, "chk_cbcs (6 Rules)", "Σcr, Σcp, SGPA ±0.05", fc="#f0fdf4", ec="#15803d", tc="#14532d", badge="0 cr", bc="#15803d")
arr(3.45, 2.50, 4.12, 1.26, color="#a16207", lbl="CBCS", lx=3.55, ly=1.78)
arr(6.42, 1.26, 6.89, 1.26, color="#059669")
arr(8.86, 1.26, 9.14, 1.26, color="#15803d")

# Branch C: Early Reject Gate
box(4.18, 0.14, 4.62, 0.50, "chk_gate: Early REJECT (receipt / admit / income / other)",
    "Stops before Extract — 5 cr total, ~1.2 s", fc="#fef2f2", ec="#dc2626", tc="#991b1b", badge="5 cr total", bc="#dc2626", ty=0.63, sy=0.25)
arr(2.72, 2.49, 4.12, 0.39, color="#dc2626", lbl="non-academic", lx=3.02, ly=0.98)

# Outcomes
box(11.55, 3.68, 1.25, 0.72, "APPROVE", "0 flags & 0 fe\nAuto-cleared", fc="#dcfce7", ec="#16a34a", tc="#14532d")
box(11.55, 2.55, 1.25, 0.72, "REVIEW", "Flag or fe fail\nHuman queue", fc="#fef3c7", ec="#d97706", tc="#92400e")
box(11.55, 1.25, 1.25, 0.68, "CBCS OK /\nREVIEW", "SGPA verified", fc="#fef9c3", ec="#a16207", tc="#713f12", ty=0.62, sy=0.22)
box(11.55, 0.14, 1.25, 0.50, "REJECT", "Early exit", fc="#fee2e2", ec="#dc2626", tc="#991b1b")
arr(11.24, 3.65, 11.49, 4.04, color="#16a34a")
arr(11.24, 3.15, 11.49, 2.91, color="#d97706")
arr(11.24, 1.26, 11.49, 1.56, color="#a16207")
arr(8.86, 0.39, 11.49, 0.39, color="#dc2626")

ax.text(6.5, -0.02, "Frozen v5 SHA-256: bad736c9…  •  0 ready-made templates reused  •  Marksheet: 35 cr (~5.8s)  •  CBCS Card: 15 cr (~6.6s)  •  Wrong Doc: 5 cr (~1.2s)",
        ha="center", va="center", fontsize=6.0, color="#64748b")
fig.tight_layout(); fig.savefig(OUT, bbox_inches="tight", dpi=300); plt.close(fig)
print(f"Saved {OUT}")
