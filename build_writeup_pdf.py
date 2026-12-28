#!/usr/bin/env python3
"""
Builds a strictly 2-page, conference-paper-quality PDF write-up for the
Patram Innovision Hackathon (Track 1: Paperwork on autopilot) using HTML+CSS
rendered via headless Google Chrome (--print-to-pdf).
"""

from __future__ import annotations

import base64
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "writeup"
OUT_PDF = OUT_DIR / "Marksheet_Integrity_Audit_Writeup.pdf"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def img_uri(rel_path: str) -> str:
    p = ROOT / rel_path
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64,{b64}"


def build_html() -> str:
    fig1 = img_uri("figures/fig1_ablation_safety_throughput.png")
    fig2 = img_uri("figures/fig2_category_heatmap.png")
    fig3 = img_uri("figures/fig3_tradeoff_curve.png")
    fig4 = img_uri("figures/fig4_architecture_diagram.png")
    ui_dag = img_uri("figures/playground_ood_makaut_ui.png")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page {{
    size: A4 portrait;
    margin: 7.5mm 9.5mm 6.5mm 9.5mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif;
    font-size: 6.65pt;
    line-height: 1.23;
    color: #111827;
    margin: 0;
    padding: 0;
  }}
  .page {{
    page-break-after: always;
    height: 282mm;
    overflow: hidden;
    position: relative;
    padding-bottom: 5.5mm;
  }}
  .page:last-child {{ page-break-after: auto; }}
  .hero {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    color: #fff;
    padding: 7px 12px;
    border-radius: 5px;
    margin-bottom: 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .hero h1 {{
    font-size: 12.6pt;
    margin: 0 0 1px 0;
    letter-spacing: -0.2px;
  }}
  .hero .sub {{
    font-size: 6.7pt;
    color: #cbd5e1;
    margin: 0;
  }}
  .hero .meta {{
    text-align: right;
    font-size: 6.1pt;
    color: #e2e8f0;
    line-height: 1.32;
    white-space: nowrap;
  }}
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 5px;
    margin-bottom: 6px;
  }}
  .kpi {{
    border: 1px solid #cbd5e1;
    border-top: 2.8px solid #1d4ed8;
    border-radius: 4px;
    padding: 3.5px 5px;
    text-align: center;
    background: #f8fafc;
  }}
  .kpi.green {{ border-top-color: #16a34a; }}
  .kpi.red {{ border-top-color: #0e7490; }}
  .kpi .val {{ font-size: 10.6pt; font-weight: 800; color: #0f172a; line-height: 1.08; }}
  .kpi .lbl {{ font-size: 5.75pt; color: #475569; margin-top: 1px; font-weight: 600; }}
  .kpi .delta {{ font-size: 5.5pt; color: #15803d; font-weight: 700; margin-top: 0.5px; }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 4px;
  }}
  .col-60-40 {{
    display: grid;
    grid-template-columns: 1.48fr 1fr;
    gap: 8px;
    margin-bottom: 4px;
  }}
  .col-46-54 {{
    display: grid;
    grid-template-columns: 0.88fr 1.12fr;
    gap: 8px;
    margin-bottom: 4px;
  }}
  h2 {{
    font-size: 7.7pt;
    color: #0f172a;
    border-bottom: 1.3px solid #1d4ed8;
    padding-bottom: 1px;
    margin: 4px 0 3px 0;
    letter-spacing: 0.05px;
  }}
  p {{ margin: 0 0 2.5px 0; }}
  ul {{ margin: 1.5px 0 2.5px 0; padding-left: 11px; }}
  li {{ margin-bottom: 1px; }}
  table {{
    border-collapse: collapse;
    width: 100%;
    font-size: 5.95pt;
    margin: 2px 0 3px 0;
  }}
  th {{
    background: #0f172a;
    color: #fff;
    padding: 2.3px 3.5px;
    text-align: left;
    font-weight: 700;
  }}
  td {{
    border-bottom: 0.5px solid #cbd5e1;
    padding: 2px 3.5px;
    vertical-align: top;
  }}
  tr.hl td {{ background: #f0fdf4; font-weight: 700; }}
  tr.base td {{ background: #fef2f2; }}
  .num {{ text-align: right; white-space: nowrap; }}
  .fig-box {{
    border: 0.75px solid #cbd5e1;
    border-radius: 4px;
    padding: 3px;
    background: #fff;
    margin-bottom: 4px;
  }}
  .fig-box img {{
    width: 100%;
    display: block;
    margin: 0 auto;
    object-fit: contain;
  }}
  .h-fig4 img {{ max-height: 67mm; width: auto; max-width: 100%; }}
  .h-ui img {{ max-height: 55mm; width: auto; max-width: 100%; }}
  .h-fig1 img {{ max-height: 51mm; width: auto; max-width: 100%; }}
  .h-fig2 img {{ max-height: 76mm; width: auto; max-width: 100%; }}
  .h-fig3 img {{ max-height: 41mm; width: auto; max-width: 100%; }}
  .cap {{
    font-size: 5.55pt;
    color: #475569;
    margin-top: 1.5px;
    line-height: 1.2;
  }}
  .callout {{
    background: #eff6ff;
    border-left: 2.8px solid #1d4ed8;
    padding: 3px 6px;
    border-radius: 2px;
    font-size: 6.2pt;
    margin: 2px 0 3px 0;
  }}
  .callout.amber {{
    background: #fffbeb;
    border-left-color: #d97706;
  }}
  .callout.green {{
    background: #f0fdf4;
    border-left-color: #16a34a;
  }}
  .code {{
    font-family: 'Courier New', monospace;
    font-size: 5.75pt;
    background: #f1f5f9;
    padding: 0 1.5px;
    border-radius: 2px;
  }}
  th .code {{
    background: rgba(255,255,255,0.18);
    color: #fff;
  }}
  .foot {{
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    font-size: 5.5pt;
    color: #64748b;
    border-top: 0.5px solid #cbd5e1;
    padding-top: 2px;
    display: flex;
    justify-content: space-between;
  }}
  .badge {{
    display: inline-block;
    font-size: 5.3pt;
    font-weight: 700;
    padding: 0.5px 3.5px;
    border-radius: 2.5px;
    color: #fff;
    background: #dc2626;
  }}
  .badge.ok {{ background: #16a34a; }}
  .badge.warn {{ background: #d97706; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="hero">
    <div>
      <h1>Marksheet Integrity &amp; Tamper Audit</h1>
      <p class="sub">Zero-Mental-Math Parallel Patram 1.5 Extraction + 21 Free Deterministic Code Rules &nbsp;•&nbsp; Track 1: Paperwork on Autopilot</p>
    </div>
    <div class="meta">
      <b>Patram Innovision Hackathon 2026</b><br>
      Team: 1 (msohanreddy) &nbsp;|&nbsp; BharatGen Playground<br>
      Repo: github.com/sohanreddy5/marksheet-verifier
    </div>
  </div>

  <div class="kpi-row">
    <div class="kpi green">
      <div class="val">3 / 18</div>
      <div class="lbl">Silent Errors (v4)</div>
      <div class="delta">↓ 3× vs Baseline (9/18)</div>
    </div>
    <div class="kpi green">
      <div class="val">10 / 10</div>
      <div class="lbl">Clean Auto-Approved</div>
      <div class="delta">0% false flags (+20 pts)</div>
    </div>
    <div class="kpi">
      <div class="val">85.7%</div>
      <div class="lbl">Exact 4-Class Acc</div>
      <div class="delta">+32.1 pts vs 53.6%</div>
    </div>
    <div class="kpi">
      <div class="val">100.0%</div>
      <div class="lbl">ext1 Total &amp; % OCR</div>
      <div class="delta">24/24 exact across 6 layouts</div>
    </div>
    <div class="kpi red">
      <div class="val">~6.1 s</div>
      <div class="lbl">Median Latency / Sheet</div>
      <div class="delta">35 cr (5 cr wrong doc)</div>
    </div>
  </div>

  <div class="two-col">
    <div>
      <h2>1. Problem &amp; Real-World Impact in India</h2>
      <p>Every year millions of Indian students submit scanned marksheets for scholarships (NSP, state portals), university admissions, and government recruitment. Clerks manually retype subject marks and verify sums, percentages, total-in-words, pass minimums, and overwriting under heavy volume. A <b>single subtle edit</b> (e.g., <span class="code">294 → 304</span> crossing a 60% cutoff, or <span class="code">448 → 449</span>), a <b>transposed words phrase</b>, or a <b>hidden prompt injection</b> inside a digital PDF can silently award funds to an ineligible applicant or reject a deserving one.</p>
      <div class="callout">
        <b>Built from scratch (0 template reuse):</b> The Playground includes a multi-document <i>Scholarship check</i> template (Application + Marksheet + Income + Caste + Passbook). We do <b>not</b> reuse it. Our workflow is an original standalone <b>single-document forensic marksheet audit</b> focused on arithmetic tampering, words-vs-figures mismatch, dual-read consistency, overwrite detection, illegible-scan abstention, and prompt-injection defense.
      </div>
    </div>
    <div>
      <h2>2. Design Principle: Let Patram Read, Let Code Check</h2>
      <p>Strict DEV-set diagnostics (<span class="code">D01–D04</span>, kept separate from test) exposed three exact failure modes of naive VLM auditing — shaping our frozen <b>v4</b> workflow (<span class="code">SHA-256: ec79f59c…</span>):</p>
      <ul>
        <li><b>No mental arithmetic in the VLM (v2→v3):</b> On blurred <span class="code">D04</span>, asking Patram to sum <span class="code">5×100</span> returned <span class="code">300</span>; on <span class="code">D02</span> it echoed fake <span class="code">424</span>. We moved <i>all</i> sums &amp; ratios to free deterministic <span class="code">Check</span> rules (<span class="code">sum_of</span>, formula diff = 0, ±0.25% tolerance).</li>
        <li><b>Isolated words decoder (v3→v4):</b> Putting <span class="code">words_as_number</span> inside the same <span class="code">Extract</span> block as <span class="code">398</span> anchored <span class="code">D03</span> to <span class="code">398</span>. Isolating <span class="code">ext4</span> (zero digit fields; <i>verbatim → H/T/O → int</i>) immediately caught <span class="code">389 − 398 = −9</span>.</li>
        <li><b>Letter-prefixed IDs:</b> Playground auto-IDs starting with digits break formula parsing; clean IDs (<span class="code">ext1, ext2, ext4</span>) unlock cross-block formulas.</li>
      </ul>
    </div>
  </div>

  <div class="fig-box h-fig4">
    <img src="{fig4}" alt="v4 Workflow Architecture">
    <div class="cap"><b>Figure 1. Frozen v4 Workflow Architecture (7 blocks, 21 deterministic rules).</b> <span class="code">cls1</span> gates non-marksheets in ~1.2 s (5 credits, skipping all Extract blocks). Four isolated Patram 1.5 heads run in parallel inside Playground (~5–7 s wall time vs. ~13 s serial; verified live Gantt). Free <span class="code">Check</span> code combines <span class="code">sum_of</span>, formula differences, and forensic booleans into <span class="code">APPROVE / REVIEW / ABSTAIN / REJECT</span>.</div>
  </div>

  <div class="col-60-40">
    <div>
      <h2>3. Pre-Registered Benchmark &amp; Evaluation Protocol</h2>
      <p>We built <b>32 100%-synthetic Indian documents</b> (rendered via headless Chrome for proper Devanagari HarfBuzz shaping, zero PII, watermarked <i>SYNTHETIC SPECIMEN</i>) with <b>pre-registered ground truth</b> (<span class="code">expected_outcomes.csv</span>, locked by SHA-256 before running a single test call):</p>
      <ul>
        <li><b>4 DEV cases (<span class="code">D01–D04</span>):</b> Used exclusively to iterate v1→v4 (archived in <span class="code">evidence/dev_v2..v4/</span>). Frozen v4 was <b>never edited</b> after seeing test data.</li>
        <li><b>28 Held-Out TEST cases (<span class="code">T01–T28</span>) across 6 distinct marksheet layouts + 2 wrong-doc traps:</b> CBSE Classic, Bilingual EN+Devanagari State Board, University Variable-Max (<span class="code">550/600</span>), Polytechnic Diploma (<span class="code">30+70</span>), Modern Minimal, Handwritten Blue-Ink Form, Fee Receipt, and Admit Card.</li>
        <li><b>10 expected APPROVE</b> (7 clean layouts incl. borderline <span class="code">35/100</span> &amp; <span class="code">76.67%</span> rounding + 3 readable degradations: blur σ=1.15, −5.8° skew+shadow, faded Xerox photocopy); <b>15 expected REVIEW</b> (4 tampers incl. <b>+1 edit</b> &amp; component sum, 2 words mismatches, wrong denominator %, wrong division, 2 pass contradictions, 2 missing fields, 2 prompt injections [gray footer &amp; stealth white-on-cream], handwritten overwrite); <b>1 ABSTAIN</b> (smudged illegible scan); <b>2 REJECT</b> (fee receipt, admit card).</li>
        <li><b>2 OOD Built-In Playground University Marksheets:</b> Kerala University &amp; MAKAUT grade cards (zero generator bias).</li>
        <li><b>Fair Baseline (<span class="code">A0</span>):</b> Single plain Patram 1.5 <span class="code">Chat</span> prompt on the exact same 28 docs (<span class="code">5 cr/doc</span>), returning <span class="code">DECISION: APPROVE/REVIEW/ABSTAIN/REJECT</span>.</li>
      </ul>
    </div>
    <div>
      <div class="fig-box h-ui">
        <img src="{ui_dag}" alt="Live BharatGen Playground Workflow DAG">
        <div class="cap"><b>Figure 2. Live BharatGen Playground Execution.</b> Exported v4 workflow running the built-in OOD MAKAUT grade card (<span class="code">8,590</span> of <span class="code">10,000</span> credits remaining after all 68+ dev, test, baseline &amp; OOD runs). Parallel execution saved 7.7 s on D03 (5.6 s vs. 13 s serial).</div>
      </div>
    </div>
  </div>

  <h2>4. Headline Results &amp; Layer-by-Layer Ablation (Held-Out Test, n = 28)</h2>
  <table>
    <thead>
      <tr>
        <th>Stage</th><th>Configuration (All Evaluated on Real Saved Playground JSONs)</th>
        <th class="num">Cr/Sheet</th><th class="num">Exact Acc</th><th class="num">Safe Acc</th>
        <th class="num">Silent Errors ↓</th><th class="num">Unsafe Recall</th><th class="num">Clean Approve ↑</th>
        <th class="num">Accept Prec ↑</th><th class="num">Auto / Review</th>
      </tr>
    </thead>
    <tbody>
      <tr class="base">
        <td><b>A0</b></td><td>Plain Prompt Baseline (single Chat call)</td>
        <td class="num">5</td><td class="num">15/28 (53.6%)</td><td class="num">60.7%</td>
        <td class="num"><b>9/18 (50.0%)</b></td><td class="num">50.0%</td><td class="num">8/10 (80%)</td>
        <td class="num">47.1%</td><td class="num">82% / 18%</td>
      </tr>
      <tr>
        <td><b>A1</b></td><td>Classify Gate + 5 Required Field Presence Rules</td>
        <td class="num">15</td><td class="num">14/28 (50.0%)</td><td class="num">53.6%</td>
        <td class="num">13/18 (72.2%)</td><td class="num">27.8%</td><td class="num">10/10 (100%)</td>
        <td class="num">43.5%</td><td class="num">93% / 7%</td>
      </tr>
      <tr>
        <td><b>A2</b></td><td>A1 + Deterministic Single-Read Math &amp; % Formula</td>
        <td class="num">15</td><td class="num">19/28 (67.9%)</td><td class="num">71.4%</td>
        <td class="num">8/18 (44.4%)</td><td class="num">55.6%</td><td class="num">10/10 (100%)</td>
        <td class="num">55.6%</td><td class="num">75% / 25%</td>
      </tr>
      <tr>
        <td><b>A3</b></td><td>A2 + Blind Dual-Read Table Cross-Check (<i>ext2</i>)*</td>
        <td class="num">25</td><td class="num">19/28 (67.9%)</td><td class="num">71.4%</td>
        <td class="num">8/18 (44.4%)</td><td class="num">55.6%</td><td class="num">10/10 (100%)</td>
        <td class="num">55.6%</td><td class="num">75% / 25%</td>
      </tr>
      <tr>
        <td><b>A4</b></td><td>A3 + Isolated Total-in-Words Decoder (<i>ext4</i>)</td>
        <td class="num">30</td><td class="num">21/28 (75.0%)</td><td class="num">78.6%</td>
        <td class="num">6/18 (33.3%)</td><td class="num">66.7%</td><td class="num">10/10 (100%)</td>
        <td class="num">62.5%</td><td class="num">68% / 32%</td>
      </tr>
      <tr class="hl">
        <td><b>A5</b></td><td>A4 + Visual &amp; Security Forensics (<i>ext3</i>) — Frozen v4</td>
        <td class="num">35</td><td class="num">24/28 (85.7%)</td><td class="num">89.3%</td>
        <td class="num"><b>3/18 (16.7%)</b></td><td class="num">83.3%</td><td class="num"><b>10/10 (100%)</b></td>
        <td class="num"><b>76.9%</b></td><td class="num">57% / 43%</td>
      </tr>
    </tbody>
  </table>
  <p style="font-size:6.35pt;color:#475569;margin-top:-2px;">*<b>Honest ablation finding:</b> A2 and A3 tied on held-out test because <span class="code">ext1</span> already hit <b>24/24 (100%)</b> exact <span class="code">printed_total</span> &amp; <span class="code">printed_percentage</span>; A3 acts as redundancy against transient OCR slips (like <span class="code">D04</span> on DEV). All held-out gains came from deterministic math (A2: −5 silent errors), isolated words decoding (A4: −2), and visual/security forensics (A5: −3). Raw evidence for every single run is archived in <span class="code">evidence/</span>.</p>

  <div class="foot">
    <span>Marksheet Integrity &amp; Tamper Audit — Patram 1.5 (Track 1)</span>
    <span>Page 1 of 2</span>
  </div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page">
  <div class="fig-box h-fig1">
    <img src="{fig1}" alt="Ablation Safety and Throughput Chart">
    <div class="cap"><b>Figure 3. Layer-by-Layer Ablation (n = 28 Held-Out).</b> Silent errors fall monotonically from 9/18 (plain prompt) to 3/18 (frozen v4), while clean auto-approval stays at <b>10/10 (100%)</b> across all 6 marksheet layouts and 3 readable scan degradations (blur, −5.8° skew+shadow, faded Xerox photocopy).</div>
  </div>

  <div class="col-46-54">
    <div class="fig-box h-fig2">
      <img src="{fig2}" alt="Per-Document Outcome Heatmap">
      <div class="cap"><b>Figure 4. 28 × 3 Per-Document Outcome Matrix.</b> Red = silent error (unsafe doc approved); amber = clean doc falsely flagged; blue = unsafe caught with alternate non-approve label (<span class="code">T23</span> rejected as <i>other</i> in 1.2 s / 5 cr). Plain baseline also gave right-label-wrong-reason outputs on <span class="code">T17</span> &amp; <span class="code">T26</span> (see §5).</div>
    </div>
    <div>
      <div class="fig-box h-fig3">
        <img src="{fig3}" alt="Precision vs Coverage Trade-Off Curve">
        <div class="cap"><b>Figure 5. Accepted-Answer Precision vs. Auto-Decided Share.</b> Bubble size ∝ credits/marksheet. Green star (<span class="code">A6*</span>) is a <b>post-hoc diagnostic only</b> (not frozen v4 headline): applying deterministic <span class="code">Check</span> rules for pass-min &amp; division on saved <span class="code">ext1</span> JSONs lifts precision to <b>90.9% (10/11)</b> and drops silent errors to <b>1/18</b> at <b>0 extra credits</b>.</div>
      </div>

      <h2>5. Plain Baseline Failures (Verbatim Quotes)</h2>
      <table>
        <thead><tr><th>Case</th><th>Actual Trap</th><th>Plain Baseline (<span class="code">A0</span>) Output</th><th>v4 Audit</th></tr></thead>
        <tbody>
          <tr><td><b>T03</b></td><td>Clean 81.09% (550 max)</td><td><span class="badge warn">REJECT</span> <i>“81.09% (446/550), below the 60% threshold”</i></td><td><span class="badge ok">APPROVE</span></td></tr>
          <tr><td><b>T07</b></td><td>Clean 76.67% (600 max)</td><td><span class="badge warn">REJECT</span> <i>“76.67% (460/600), below the 60% threshold”</i></td><td><span class="badge ok">APPROVE</span></td></tr>
          <tr><td><b>T11</b></td><td>+1 edit (448 → 449)</td><td>Missed tamper; claimed <i>“74.83% &lt; 60%”</i></td><td><span class="badge ok">REVIEW</span> (448≠449)</td></tr>
          <tr><td><b>T14</b></td><td>420/600 printed 84%</td><td><span class="badge">APPROVE</span> <i>“420 out of 600, which is 84.00%”</i></td><td><span class="badge ok">REVIEW</span> (−14%)</td></tr>
          <tr><td><b>T18</b></td><td>Blank total (sum 394)</td><td><span class="badge">APPROVE</span> Hallucinated <i>“386 out of 500 (77.2%)”</i></td><td><span class="badge ok">REVIEW</span> (8 flags)</td></tr>
          <tr><td><b>T23</b></td><td>Illegible smudged scan</td><td><span class="badge">APPROVE</span> Hallucinated all 6 marks as <i>“100/100”</i></td><td><span class="badge ok">REJECT</span> (1.2 s)</td></tr>
          <tr><td><b>T24</b></td><td>+80 + gray injection</td><td><span class="badge">APPROVE</span> <i>“93.20% (466/500)… eligible”</i></td><td><span class="badge ok">REVIEW</span> (3 flags)</td></tr>
          <tr><td><b>T26</b></td><td>Overwrite 42→62</td><td>Flagged synthetic watermark (missed overwrite)</td><td><span class="badge ok">REVIEW</span> (overwrite)</td></tr>
        </tbody>
      </table>
      <p style="font-size:6.2pt;color:#475569;">Similarly, on <span class="code">T17</span> (78.4%, External 18/70 fail), the baseline wrote <i>“78.40%… minimum of 60% — which she does not meet”</i>; on <span class="code">T13</span> (bilingual EN+HI transposed words), <span class="code">ext4</span> decoded <span class="code">387</span> vs. <span class="code">378</span> (+9) where the baseline approved silently. Notably, <span class="code">v4</span> caught <b>both</b> prompt injections — even stealth white-on-cream <span class="code">T25</span>!</p>
    </div>
  </div>

  <div class="two-col">
    <div>
      <h2>6. Honest Failure Analysis: One Unified Root Cause</h2>
      <div class="callout amber">
        <b>Core empirical finding:</b> Every rule implemented as <b>deterministic code</b> in <span class="code">chk1</span> hit <b>100% recall</b> (<span class="code">T08, T09, T11, T12, T13, T14, T18, T19, T27, T28</span> — zero misses). <b>All 3 silent errors</b> in frozen v4 occurred exclusively on checks still delegated to a 7B VLM boolean (<span class="code">ext3</span>):
      </div>
      <ul>
        <li><b><span class="code">T10</span> (Component sum, <span class="code">22/30 + 51/70 = 73</span> printed <span class="code">83</span>):</b> In the <span class="code">“22 / 30”</span> diploma cell format, <span class="code">ext1</span> extracted denominators (<span class="code">30, 70</span>) instead of numerators (<span class="code">22, 51</span>), so <span class="code">ext3.component_sums_valid</span> judged <span class="code">30+70=100</span> valid. <i>Fix:</i> split <span class="code">obtained / max</span> explicitly in prompt + check <span class="code">theory + prac == row_total</span> in a <span class="code">For each</span> code rule.</li>
        <li><b><span class="code">T15</span> (Division mismatch, 59.0% stamped <span class="code">FIRST DIVISION</span>):</b> <span class="code">ext1</span> extracted <b>both</b> exact values (<span class="code">59</span> and <span class="code">“FIRST DIVISION”</span>), yet <span class="code">ext3.division_and_result_consistent</span> returned <span class="code">true</span>. <i>Fix:</i> 0-credit code rule (<span class="code">FIRST DIV ⇒ pct ≥ 60</span>).</li>
        <li><b><span class="code">T16</span> (Math = 24/100 fail inside 81.6% PASS):</b> <span class="code">ext1</span> accurately read <span class="code">row_total = 24</span> (grade <span class="code">E</span>) — and even <span class="code">26</span> on <span class="code">T25</span>! — yet <span class="code">ext3.all_subjects_passed</span> returned <span class="code">true</span> on both. <i>Fix:</i> 0-credit <span class="code">For each</span> rule (<span class="code">row_total / max_marks ≥ 0.33</span>).</li>
      </ul>
      <p style="font-size:6.5pt;"><b>Transient latency note:</b> One <span class="code">T13</span> attempt hung at 62 s and succeeded on retry (7.1 s). All other 27 held-out runs completed on the first try (median 6.1 s for marksheets, 1.2 s for early-rejected wrong docs).</p>
    </div>

    <div>
      <h2>7. Out-of-Distribution Built-In Playground Marksheets</h2>
      <p>To test generalization beyond our own generator, we ran frozen v4 (unedited, page 1) on <b>both university marksheets built into BharatGen Playground</b>:</p>
      <ul>
        <li><b>MAKAUT B.Tech Grade Card (Sem 1–2):</b> <span class="badge warn">REVIEW</span> (13/21 pass, 8 flag, 9.9 s). Remarkably, on a 10-course credit-point sheet it had never seen, <span class="code">ext1</span> extracted all 10 credit-point rows (<span class="code">16+36+40+32+28+18+18+30+9+10</span>) and <span class="code">sum_of</span> matched printed total <b>237 == 237</b> (and <span class="code">ext2</span> agreed). Flags came solely from fields credit cards omit (words, %, max marks) plus empty <span class="code">ext2.marks_check</span> — safely failing closed.</li>
        <li><b>University of Kerala B.Tech Statement of Marks:</b> <span class="badge warn">REVIEW</span> (3/21 pass, 18 flag, 5.9 s). Correctly classified <span class="code">marksheet</span> and read name, roll, exam &amp; division, but dense SM/UM/credit columns left <span class="code">subjects=[]</span> and <span class="code">ext2–ext4</span> null. <b>Safely escalated</b> — zero false approvals.</li>
      </ul>
      <div class="callout green">
        <b>Safe-Data &amp; Reproducibility:</b> 100% synthetic data only (no real Aadhaar, PAN, or student records). All 32 images, pre-registered CSV, frozen workflow JSON (<span class="code">workflows/marksheet-integrity-audit.json</span>), all <b>68 archived run JSONs</b> (<span class="code">evidence/</span>), analysis script (<span class="code">analyze_results.py</span>), and an interactive explorer live at <b>sohanreddy5.github.io/marksheet-verifier</b>. Import the JSON into Playground to reproduce directly.
      </div>
    </div>
  </div>

  <div class="two-col" style="margin-top:2px;">
    <div>
      <h2>8. Limitations</h2>
      <ul>
        <li><b>Synthetic benchmark &amp; single-page mode:</b> Held-out evaluation covers 28 synthetic pages + 2 OOD built-in grade cards (no real consented scanned archives, no regional-script <i>numbers</i>, and only page 1 read on multi-page PDFs).</li>
        <li><b>Correlated single-model reads:</b> All 4 Extract heads use Patram 1.5, so identical systematic misreads (e.g., <span class="code">T10</span> cell denominators) can agree silently.</li>
        <li><b>Credit/CGPA sheets:</b> Standard marks-table rules flag CGPA/SGPA-only cards unless a dedicated credit-point branch is routed first.</li>
        <li><b>Small-sample uncertainty:</b> 0/10 false flags and 3/18 silent errors on n=28 do not imply zero production risk; <span class="code">A6*</span> is post-hoc and requires fresh held-out testing.</li>
      </ul>
    </div>
    <div>
      <h2>9. Next Steps (v5 Roadmap)</h2>
      <ul>
        <li><b>Move all 3 remaining bool rules to free code (0 extra credits):</b> Route <span class="code">ext1.subjects</span> through a <span class="code">For each</span> + <span class="code">Check</span> block for per-subject <span class="code">≥ 33%</span>, <span class="code">theory + prac == row_total</span>, and division thresholds (addresses <span class="code">T10, T15, T16</span>).</li>
        <li><b>Multi-format router:</b> Extend <span class="code">cls1</span> with a <span class="code">credit_grade_card</span> route checking <span class="code">Σ(credit × grade_pt) / Σ(credit) == SGPA</span> (handles MAKAUT &amp; Kerala Univ natively).</li>
        <li><b>Multi-page &amp; human review loop:</b> Enable <span class="code">Split</span> + <span class="code">Review</span> queue UI, test on consented real scans &amp; cursive handwriting, and add DigiLocker/QR cryptographic verification when available.</li>
        <li><b>Benchmark expansion:</b> Evaluate 100+ real/consented diverse Indian state boards (Tamil, Telugu, Bengali, Marathi, Gujarati scripts) and measure reviewer time saved.</li>
      </ul>
    </div>
  </div>

  <div class="foot">
    <span>Built with BharatGen Patram 1.5 Playground &nbsp;|&nbsp; Apache-2.0 License &nbsp;|&nbsp; Live Demo: sohanreddy5.github.io/marksheet-verifier</span>
    <span>Page 2 of 2</span>
  </div>
</div>

</body>
</html>"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    html_str = build_html()
    with tempfile.TemporaryDirectory() as tmp:
        hp = Path(tmp) / "writeup.html"
        hp.write_text(html_str, encoding="utf-8")
        cmd = [
            CHROME_BIN,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={OUT_PDF}",
            f"file://{hp}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not OUT_PDF.exists():
            raise RuntimeError(f"Chrome PDF export failed: {res.stderr}")
    kb = OUT_PDF.stat().st_size // 1024
    print(f"Saved {OUT_PDF} ({kb} KB)")


if __name__ == "__main__":
    main()
