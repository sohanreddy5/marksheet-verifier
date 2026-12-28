#!/usr/bin/env python3
"""Generates a clean vector-crisp schematic of the frozen v4 Playground workflow."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent / "figures" / "fig4_architecture_diagram.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(11.4, 4.9), dpi=300)
ax.set_xlim(0, 12.2)
ax.set_ylim(0, 5.4)
ax.axis("off")
fig.patch.set_facecolor("white")


def box(x, y, w, h, title, sub, fc="#f8fafc", ec="#1e293b", tc="#0f172a", badge=None, bc="#1d4ed8", title_y=0.62, sub_y=0.28):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.12",
                       facecolor=fc, edgecolor=ec, linewidth=1.35, zorder=2)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h * title_y, title, ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=tc, zorder=3)
    ax.text(x + w / 2, y + h * sub_y, sub, ha="center", va="center",
            fontsize=6.35, color="#334155", linespacing=1.32, zorder=3)
    if badge:
        bw = 0.72 if len(badge) <= 5 else 0.88
        bp = FancyBboxPatch((x + w - bw - 0.04, y + h - 0.08), bw, 0.21,
                            boxstyle="round,pad=0.015,rounding_size=0.07",
                            facecolor=bc, edgecolor="white", linewidth=0.8, zorder=5)
        ax.add_patch(bp)
        ax.text(x + w - bw / 2 - 0.04, y + h + 0.025, badge, ha="center", va="center",
                fontsize=5.6, fontweight="bold", color="white", zorder=6)


def arrow(x1, y1, x2, y2, color="#334155", label=None, lx=None, ly=None, style="-|>"):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                        mutation_scale=11, linewidth=1.25, color=color, zorder=1)
    ax.add_patch(a)
    if label:
        ax.text(lx if lx is not None else (x1 + x2) / 2,
                ly if ly is not None else (y1 + y2) / 2 + 0.16,
                label, ha="center", va="center", fontsize=6.2, fontweight="bold",
                color=color, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.92), zorder=4)


# Title
ax.text(6.1, 5.10, "Marksheet Integrity & Tamper Audit — Frozen v4 Workflow Architecture",
        ha="center", va="center", fontsize=12.0, fontweight="bold", color="#0f172a")
ax.text(6.1, 4.78, "4 Isolated Parallel Patram 1.5 Extract Heads  •  Zero Mental Math in the VLM  •  21 Free Deterministic Code Rules",
        ha="center", va="center", fontsize=7.8, color="#475569")

# Stage 1: Upload + Classify
box(0.25, 2.25, 1.55, 1.05, "doc1: Upload", "Marksheet image\nor PDF (<=8 pg)", fc="#f1f5f9", ec="#475569", badge="0 cr", bc="#64748b", title_y=0.60, sub_y=0.27)
box(2.25, 2.25, 1.75, 1.05, "cls1: Classify", "marksheet / receipt\nadmit card / other", fc="#eff6ff", ec="#1d4ed8", badge="5 cr", bc="#1d4ed8", title_y=0.60, sub_y=0.27)
arrow(1.86, 2.77, 2.19, 2.77)

# Early Reject Branch
box(2.20, 0.42, 1.85, 0.80, "Early REJECT", "Wrong doc stops\n(no Extract calls)", fc="#fef2f2", ec="#dc2626", tc="#991b1b", badge="5 cr total", bc="#dc2626", title_y=0.60, sub_y=0.26)
arrow(3.12, 2.19, 3.12, 1.29, color="#dc2626", label="not marksheet", lx=3.85, ly=1.74)

# Stage 2: 4 Parallel Extract Heads
panel = FancyBboxPatch((4.55, 0.46), 2.95, 4.02, boxstyle="round,pad=0.05,rounding_size=0.16",
                       facecolor="#f8fafc", edgecolor="#94a3b8", linewidth=1.0, linestyle="--", zorder=0)
ax.add_patch(panel)
ax.text(6.02, 4.30, "PARALLEL PATRAM 1.5 READS (Isolated Contexts)", ha="center", va="center",
        fontsize=6.3, fontweight="bold", color="#475569")

box(4.78, 3.28, 2.50, 0.78, "ext1: Primary Read", "Scalars + typed subjects table\n(single & 2-column layouts)", fc="#eff6ff", ec="#1d4ed8", badge="10 cr", bc="#1d4ed8", title_y=0.60, sub_y=0.27)
box(4.78, 2.34, 2.50, 0.78, "ext2: Blind Cross-Read", "Re-reads digits & marks_check\ntable (NO mental sums)", fc="#ecfeff", ec="#0e7490", badge="10 cr", bc="#0e7490", title_y=0.60, sub_y=0.27)
box(4.78, 1.40, 2.50, 0.78, "ext4: Isolated Words", "Verbatim -> H/T/O -> integer\n(ZERO digit fields — anti-anchor)", fc="#f5f3ff", ec="#6d28d9", badge="5 cr", bc="#6d28d9", title_y=0.60, sub_y=0.27)
box(4.78, 0.56, 2.50, 0.70, "ext3: Visual Forensics", "7 crisp bools: legibility, fail,\noverwrite, prompt injection", fc="#fff7ed", ec="#c2410c", badge="5 cr", bc="#c2410c", title_y=0.60, sub_y=0.26)

for ty in [3.67, 2.73, 1.79, 0.91]:
    arrow(4.06, 2.77, 4.72, ty, color="#1d4ed8")

# Stage 3: Free Deterministic Check Block
box(7.98, 1.28, 2.08, 2.72,
    "chk1: Code Rules\n(21 Checks)",
    "• Doc kind == marksheet\n• 5x Required fields read\n• sum_of(ext1) == total\n• sum_of(ext2) == total\n• sum_of max (var-max OK)\n• Dual-read diff == 0\n• Words int - total == 0\n• % formula tol ±0.25%\n• Component/pass/div OK\n• Overwrite / injection /\n  legibility bool gates",
    fc="#f0fdf4", ec="#15803d", tc="#14532d", badge="0 cr", bc="#15803d", title_y=0.84, sub_y=0.39)

for ty in [3.67, 2.73, 1.79, 0.91]:
    arrow(7.34, ty, 7.92, 2.64, color="#15803d")

# Stage 4: Outcomes
box(10.52, 3.30, 1.45, 0.74, "APPROVE", "21/21 pass\nAuto-cleared", fc="#dcfce7", ec="#16a34a", tc="#14532d", title_y=0.62, sub_y=0.28)
box(10.52, 2.30, 1.45, 0.74, "REVIEW", "Flagged rule\nHuman queue", fc="#fef3c7", ec="#d97706", tc="#92400e", title_y=0.62, sub_y=0.28)
box(10.52, 1.32, 1.45, 0.72, "ABSTAIN", "Illegible scan\nNo guessing", fc="#f3e8ff", ec="#7e22ce", tc="#581c87", title_y=0.62, sub_y=0.28)
box(10.52, 0.36, 1.45, 0.70, "REJECT", "Not marksheet", fc="#fee2e2", ec="#dc2626", tc="#991b1b", title_y=0.60, sub_y=0.27)

arrow(10.12, 3.00, 10.46, 3.67, color="#16a34a")
arrow(10.12, 2.66, 10.46, 2.67, color="#d97706")
arrow(10.12, 2.24, 10.46, 1.68, color="#7e22ce")

# Clean bottom polyline from Early REJECT to REJECT (never crosses ext3!)
ax.plot([3.12, 3.12, 11.24, 11.24], [0.37, 0.19, 0.19, 0.32], color="#dc2626", linewidth=1.25, zorder=1)
arrow(11.24, 0.25, 11.24, 0.33, color="#dc2626")
ax.text(7.2, 0.19, "r_doc_kind fail -> early exit", ha="center", va="center", fontsize=6.2, fontweight="bold",
        color="#dc2626", bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none"), zorder=4)

# Footer note
ax.text(6.1, -0.02, "Built from scratch in BharatGen Playground (no ready-made template reused). Typical marksheet: 35 credits (~6–8s parallel latency). Wrong document: 5 credits (~1.5s).",
        ha="center", va="center", fontsize=6.4, color="#64748b")

fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", dpi=300)
plt.close(fig)
print(f"Saved {OUT}")
