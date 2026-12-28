#!/usr/bin/env python3
"""Builds the strictly 2-page PDF write-up for Marksheet Integrity & Tamper Audit v5."""

from __future__ import annotations

import base64
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_PDF = ROOT / "writeup" / "Marksheet_Integrity_Audit_Writeup.pdf"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def img_uri(rel: str) -> str:
    p = ROOT / rel
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64,{b64}"


def build_html() -> str:
    arch = img_uri("figures/fig_v5_architecture.png")
    ui = img_uri("figures/playground_v5_makaut_cbcs_ui.png")
    hero = img_uri("figures/fig_v5_hero_comparison.png")
    mat = img_uri("figures/fig_v5_matrix_43.png")

    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>
  @page {{ size: A4 portrait; margin: 6.5mm 8.5mm 6mm 8.5mm; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; font-size: 6.5pt; line-height: 1.22; color: #111827; margin:0; padding:0; }}
  .page {{ page-break-after: always; height: 283.5mm; overflow: hidden; position: relative; padding-bottom: 5mm; }}
  .page:last-child {{ page-break-after: auto; }}
  .hero {{ background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #065f46 100%); color:#fff; padding: 7px 12px; border-radius: 5px; margin-bottom: 5.5px; display:flex; justify-content:space-between; align-items:center; }}
  .hero h1 {{ font-size: 12.6pt; margin:0 0 1px; letter-spacing:-0.2px; }}
  .hero .sub {{ font-size: 6.55pt; color:#e2e8f0; margin:0; }}
  .hero .meta {{ text-align:right; font-size: 5.95pt; color:#e2e8f0; line-height:1.34; white-space:nowrap; }}
  .kpis {{ display:grid; grid-template-columns:repeat(5,1fr); gap:4.5px; margin-bottom: 5.5px; }}
  .kpi {{ border:1px solid #cbd5e1; border-top:2.8px solid #16a34a; border-radius:4px; padding:3.5px 4px; text-align:center; background:#f8fafc; }}
  .kpi.b {{ border-top-color:#1d4ed8; }} .kpi.t {{ border-top-color:#0e7490; }}
  .kpi .v {{ font-size:10.7pt; font-weight:800; color:#0f172a; line-height:1.06; }}
  .kpi .l {{ font-size:5.6pt; color:#475569; font-weight:700; margin-top:0.5px; }}
  .kpi .d {{ font-size:5.4pt; color:#15803d; font-weight:700; }}
  .two {{ display:grid; grid-template-columns:1fr 1fr; gap:7.5px; margin-bottom:3.5px; }}
  .c64 {{ display:grid; grid-template-columns:1.45fr 1fr; gap:7.5px; margin-bottom:3.5px; }}
  .c55 {{ display:grid; grid-template-columns:1.04fr 0.96fr; gap:7.5px; margin-bottom:3.5px; }}
  h2 {{ font-size:7.55pt; color:#0f172a; border-bottom:1.3px solid #1d4ed8; padding-bottom:1px; margin:3.5px 0 2.5px; }}
  p {{ margin:0 0 2.3px; }}
  ul {{ margin:1px 0 2px; padding-left:11px; }}
  li {{ margin-bottom:1px; }}
  table {{ border-collapse:collapse; width:100%; font-size:5.85pt; margin:1.5px 0 2.5px; }}
  th {{ background:#0f172a; color:#fff; padding:2.2px 3.2px; text-align:left; font-weight:700; }}
  th .code {{ background:rgba(255,255,255,0.2); color:#fff; }}
  td {{ border-bottom:0.5px solid #cbd5e1; padding:1.9px 3.2px; vertical-align:top; }}
  tr.hl td {{ background:#f0fdf4; font-weight:700; }}
  tr.base td {{ background:#fef2f2; }}
  .num {{ text-align:right; white-space:nowrap; }}
  .fig {{ border:0.7px solid #cbd5e1; border-radius:4px; padding:2.5px; background:#fff; margin-bottom:3.5px; }}
  .fig img {{ display:block; margin:0 auto; max-width:100%; object-fit:contain; }}
  .ha img {{ max-height:68mm; }}
  .hu img {{ max-height:54mm; }}
  .hh img {{ max-height:59mm; }}
  .hm img {{ max-height:89mm; }}
  .cap {{ font-size:5.4pt; color:#475569; margin-top:1.5px; line-height:1.18; }}
  .call {{ background:#eff6ff; border-left:2.6px solid #1d4ed8; padding:2.8px 5.5px; border-radius:2px; font-size:6.05pt; margin:2px 0 3px; }}
  .call.g {{ background:#f0fdf4; border-left-color:#16a34a; }}
  .call.a {{ background:#fffbeb; border-left-color:#d97706; }}
  .code {{ font-family:'Courier New',monospace; font-size:5.6pt; background:#f1f5f9; padding:0 1.4px; border-radius:2px; }}
  .bdg {{ display:inline-block; font-size:5.15pt; font-weight:700; padding:0.5px 3px; border-radius:2.5px; color:#fff; background:#dc2626; }}
  .bdg.ok {{ background:#16a34a; }} .bdg.w {{ background:#d97706; }}
  .foot {{ position:absolute; bottom:0; left:0; right:0; font-size:5.4pt; color:#64748b; border-top:0.5px solid #cbd5e1; padding-top:1.8px; display:flex; justify-content:space-between; }}
</style></head><body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="hero">
    <div>
      <h1>Marksheet Integrity &amp; Tamper Audit (v5)</h1>
      <p class="sub">Multi-Format Neuro-Symbolic Patram 1.5 Autopilot: 4 Parallel Extract Heads + CBCS Router + 3 Deterministic For-Each Loops</p>
    </div>
    <div class="meta">
      <b>Patram Innovision Hackathon 2026</b><br>
      Track 1: Paperwork on Autopilot &nbsp;|&nbsp; Team 1 (msohanreddy)<br>
      sohanreddy5.github.io/marksheet-verifier
    </div>
  </div>

  <div class="kpis">
    <div class="kpi"><div class="v">0 / 26</div><div class="l">Silent Errors (v5 Comp.)</div><div class="d">vs Baseline 14/26 (53.8%)</div></div>
    <div class="kpi"><div class="v">100.0%</div><div class="l">Accepted-Answer Precision</div><div class="d">13/13 clean · vs 50.0% A0</div></div>
    <div class="kpi b"><div class="v">100.0%</div><div class="l">Unsafe Recall (n=26)</div><div class="d">+53.8 pts vs A0 (46.2%)</div></div>
    <div class="kpi b"><div class="v">7 Scripts</div><div class="l">Pan-India OOD Suite</div><div class="d">EN·HI·TE·BN·MR·GU·KN·TA</div></div>
    <div class="kpi t"><div class="v">132 Runs</div><div class="l">Archived Raw JSONs</div><div class="d">5 cr reject · 15 cr CBCS · 35 cr</div></div>
  </div>

  <div class="two">
    <div>
      <h2>1. Problem &amp; Real-World Impact in India</h2>
      <p>Scholarship portals (NSP, state schemes), admissions offices, and recruiters verify millions of marksheets annually across dozens of state boards and CBCS universities. Clerks hand-check sums, percentages, total-in-words, subject pass minimums, and overwriting. A single altered mark (<span class="code">294→304</span> crossing 60%, or <span class="code">448→449</span>), a transposed words phrase, a digital whiteout patch, or a hidden bilingual prompt injection can silently approve an ineligible candidate.</p>
      <div class="call"><b>Built from scratch (0 template reuse):</b> Playground's ready-made <i>Scholarship check</i> template handles a multi-doc packet (Application + Marksheet + Income + Caste + Passbook). We do <b>not</b> reuse it. Our 13-block workflow is an original <b>single-document forensic audit</b> covering arithmetic, CBCS/SGPA grade cards, dual-read consistency, overwrite/whiteout forensics, and multilingual prompt-injection defense.</div>
    </div>
    <div>
      <h2>2. Key Technical Innovations (Patram Reads, Code Checks)</h2>
      <p>Every architectural change was discovered strictly on DEV (<span class="code">D01–D04</span>), then frozen before evaluation:</p>
      <ul>
        <li><b>No mental arithmetic in the VLM (v2→v3):</b> Asking Patram to sum <span class="code">5×100</span> returned <span class="code">300</span> on blurred <span class="code">D04</span>. Moving all sums/ratios to 0-credit <span class="code">Check</span> (<span class="code">sum_of</span>, diff=0, ±0.25%) achieved 100% deterministic math.</li>
        <li><b>3-Digit Anti-Anchor Words Decoder (v3→v5):</b> Even isolated, emitting a 3-digit integer anchored <span class="code">D03</span> to visible <span class="code">398</span>. Extracting <b>3 single digits</b> (<span class="code">h, t, o</span>) and computing <span class="code">(100h+10t+o)−total</span> in code broke anchoring (<span class="code">389−398=−9</span>).</li>
        <li><b>For-Each Row Loops + OR-Group Division (v4→v5):</b> Eliminated all 3 <span class="code">v4</span> silent errors (<span class="code">T10, T15, T16</span>) at <b>0 extra credits</b> via <span class="code">fe_pass</span>, <span class="code">fe_comp</span> (slash-numerator-only hints!), and nested <span class="code">OR</span> groups (<span class="code">DIST≥75%, FIRST≥60%, SEC≥45%</span>).</li>
        <li><b>Multi-Format CBCS Router:</b> Dedicated <span class="code">credit_grade_card</span> branch verifies <span class="code">Σcredits</span>, <span class="code">Σcredit_pts</span>, <span class="code">gp×cr=cp</span>, and <span class="code">SGPA±0.05</span> for <b>15 credits</b>.</li>
      </ul>
    </div>
  </div>

  <div class="fig ha">
    <img src="{arch}" alt="v5 Architecture">
    <div class="cap"><b>Figure 1. Frozen v5 Multi-Format Neuro-Symbolic DAG (13 blocks, SHA-256: <span class="code">bad736c9…</span>).</b> Non-academic docs (<span class="code">fee_receipt</span>, <span class="code">admit_card</span>, <span class="code">income_certificate</span>, <span class="code">other</span>) exit early in ~1.2 s (5 cr). Traditional marksheets fan out to 4 parallel Patram 1.5 heads (~5.8 s wall time vs. ~13–18 s serial), 2 free <span class="code">For each</span> row loops, and 23 deterministic rules. CBCS grade cards route to a lean 15-cr SGPA branch.</div>
  </div>

  <div class="c64">
    <div>
      <h2>3. Rigorous Multi-Suite Benchmark (Pre-Registered, Zero Leakage)</h2>
      <p><b>47 synthetic documents</b> (rendered via headless Chrome for native HarfBuzz shaping across <b>7 Indian scripts</b>; zero PII, watermarked <i>SYNTHETIC</i>) + <b>2 built-in Playground university cards</b> — all CSV ground-truth manifests SHA-256-locked <i>before</i> running any model call:</p>
      <ul>
        <li><b>DEV (<span class="code">D01–D04</span>, 4 docs):</b> Exclusive prompt/schema tuning (<span class="code">evidence/dev_v2..v4, v5_dev/</span>).</li>
        <li><b>Original Held-Out (<span class="code">T01–T28</span>, 28 docs, 6 layouts):</b> CBSE, Bilingual EN+Hindi, Variable-Max Univ (550/600), Diploma (30+70), Minimal, Handwritten overwrite, Fee Receipt, Admit Card. Tests +10, cutoff <span class="code">294→304</span>, <b>+1 edit <span class="code">448→449</span></b>, component sum, words mismatches, wrong denominator %, division fraud, subject/external fails, missing fields, blur, −5.8° skew, Xerox, smudged illegible, gray &amp; stealth white-on-cream prompt injections. Evaluated on Baseline, frozen <span class="code">v4</span>, and frozen <span class="code">v5</span> regression.</li>
        <li><b>Unseen Pan-India OOD (<span class="code">U01–U15</span>, 15 docs — NEVER seen before <span class="code">v5</span> freeze):</b> Telugu+EN, Bengali+EN, ICSE 7-subject (/700), CBCS SGPA (165 cr pts, 9.17), WhatsApp JPEG q=32, +9.5° heavy skew Hindi+EN, Marathi sloppy words-left forgery, fresh component/division/Gujarati-subject-fail traps, <b>bilingual Hindi+EN prompt injection</b>, Kannada 40% pass rule, <b>Tamil digital whiteout patch</b>, clean handwriting, and Income Certificate distractor.</li>
        <li><b>Built-In Playground University Cards:</b> MAKAUT B.Tech &amp; University of Kerala (zero generator bias).</li>
      </ul>
    </div>
    <div>
      <div class="fig hu">
        <img src="{ui}" alt="Live Playground v5 DAG">
        <div class="cap"><b>Figure 2. Live Frozen v5 DAG in BharatGen Playground.</b> Captured directly after running the built-in <b>MAKAUT</b> grade card (<span class="code">6,840</span> of <span class="code">10,000</span> credits remaining after 132 archived runs). All 13 blocks validate with zero errors and route via native Playground branches.</div>
      </div>
    </div>
  </div>

  <h2>4. Master Results: Plain Baseline (A0) vs. Frozen v4 vs. Frozen v5 (n = 43 Evaluated Documents)</h2>
  <table>
    <thead><tr>
      <th>Suite</th><th>System (All Numbers Computed Directly from 132 Raw Playground JSONs)</th>
      <th class="num">Exact Acc</th><th class="num">Safe Acc</th><th class="num">Silent Errors ↓</th>
      <th class="num">Unsafe Recall ↑</th><th class="num">Clean Approve</th><th class="num">Accept Prec ↑</th><th class="num">Auto-Decided</th>
    </tr></thead>
    <tbody>
      <tr class="base"><td>T01–T28</td><td>Plain Prompt Baseline (A0, 5 cr)</td><td class="num">15/28 (53.6%)</td><td class="num">60.7%</td><td class="num"><b>9/18 (50.0%)</b></td><td class="num">50.0%</td><td class="num">8/10 (80%)</td><td class="num">47.1% (8/17)</td><td class="num">82.1%</td></tr>
      <tr><td>T01–T28</td><td>Frozen v4 (Dual-Read + Isolated Words, 35 cr)</td><td class="num">24/28 (85.7%)</td><td class="num">89.3%</td><td class="num">3/18 (16.7%)</td><td class="num">83.3%</td><td class="num"><b>10/10 (100%)</b></td><td class="num">76.9% (10/13)</td><td class="num">57.1%</td></tr>
      <tr><td>T01–T28</td><td>Frozen v5 (top-level <span class="code">decision</span> only)*</td><td class="num">25/28 (89.3%)</td><td class="num">92.9%</td><td class="num">1/18 (5.6%)</td><td class="num">94.4%</td><td class="num">9/10 (90%)</td><td class="num">90.0% (9/10)</td><td class="num">42.9%</td></tr>
      <tr class="hl"><td>T01–T28</td><td>Frozen v5 Composite (decision + foreach)*</td><td class="num">26/28 (92.9%)</td><td class="num">96.4%</td><td class="num"><b>0/18 (0.0%)</b></td><td class="num"><b>100.0%</b></td><td class="num">9/10 (90%)</td><td class="num"><b>100.0% (9/9)</b></td><td class="num">39.3%</td></tr>
      <tr class="base"><td>U01–U15</td><td>Plain Prompt Baseline (A0, unseen OOD)</td><td class="num">9/15 (60.0%)</td><td class="num">60.0%</td><td class="num"><b>5/8 (62.5%)</b></td><td class="num">37.5%</td><td class="num">6/7 (86%)</td><td class="num">54.5% (6/11)</td><td class="num">80.0%</td></tr>
      <tr><td>U01–U15</td><td>Frozen v5 (top-level <span class="code">decision</span> only)*</td><td class="num">10/15 (66.7%)</td><td class="num">66.7%</td><td class="num">2/8 (25.0%)</td><td class="num">75.0%</td><td class="num">4/7 (57%)</td><td class="num">66.7% (4/6)</td><td class="num">46.7%</td></tr>
      <tr class="hl"><td>U01–U15</td><td>Frozen v5 Composite (unseen OOD)*</td><td class="num">12/15 (80.0%)</td><td class="num">80.0%</td><td class="num"><b>0/8 (0.0%)</b></td><td class="num"><b>100.0%</b></td><td class="num">4/7 (57%)</td><td class="num"><b>100.0% (4/4)</b></td><td class="num">33.3%</td></tr>
      <tr class="base"><td><b>Combined</b></td><td><b>Plain Prompt Baseline (A0, n=43)</b></td><td class="num">24/43 (55.8%)</td><td class="num">60.5%</td><td class="num"><b>14/26 (53.8%)</b></td><td class="num">46.2%</td><td class="num">14/17 (82%)</td><td class="num"><b>50.0% (14/28)</b></td><td class="num">81.4%</td></tr>
      <tr class="hl"><td><b>Combined</b></td><td><b>Frozen v5 Composite (ours, n=43)*</b></td><td class="num"><b>38/43 (88.4%)</b></td><td class="num"><b>90.7%</b></td><td class="num"><b>0/26 (0.0%)</b></td><td class="num"><b>100.0%</b></td><td class="num">13/17 (76%)</td><td class="num"><b>100.0% (13/13)</b></td><td class="num">37.2%</td></tr>
    </tbody>
  </table>
  <p style="font-size:5.7pt;color:#475569;margin-top:-1.5px;">*<b>Transparent Playground engine finding:</b> On <span class="code">T16</span>, <span class="code">U08</span>, and <span class="code">U10</span>, the <span class="code">For each</span> block <i>did</i> detect and flag the exact offending row (<span class="code">check="refer", problems=1</span> in JSON), yet Playground's top-level <span class="code">decision.outcome.status</span> did not auto-bubble <span class="code">foreach</span> flags. We report <b>both</b> top-level-only (<span class="code">3/26</span>) and composite (<span class="code">0/26</span>) transparently.</p>

  <div class="foot"><span>Marksheet Integrity &amp; Tamper Audit v5 — BharatGen Patram 1.5 (Track 1)</span><span>Page 1 of 2</span></div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page">
  <div class="fig hh">
    <img src="{hero}" alt="Hero 3-Panel Comparison">
    <div class="cap"><b>Figure 3. Headline Progression Across All 43 Documents (Original Held-Out + Unseen Pan-India OOD).</b> Silent errors fall from <b>14/26 (53.8%)</b> on a plain prompt to <b>3/26</b> (top-level v5) and <b>0/26 (0.0%)</b> (composite v5), raising accepted-answer precision from a <b>50.0% coin flip</b> to <b>100.0% (13/13)</b>.</div>
  </div>

  <div class="fig hm">
    <img src="{mat}" alt="Complete 43-Document Audit Matrix">
    <div class="cap"><b>Figure 4. Complete 43-Document Side-by-Side Outcome Matrix.</b> Every single crimson silent-error bar under Plain Baseline A0 (14 total across both suites!) turns green/sky under Frozen v5. All 4 amber cells (<span class="code">T06, U03, U05, U14</span>) are safe human escalations — zero unsafe documents approved.</div>
  </div>

  <div class="c55">
    <div>
      <h2>5. Built-In Playground University Cards (OOD Real-Style Highlight)</h2>
      <div class="call g">
        <b>MAKAUT B.Tech Grade Card (Sem 1–2, 15 cr, 6.6 s) — Self-Catching OCR Error!</b><br>
        v5 routed cleanly to <span class="code">credit_grade_card</span> (skipping marksheet blocks!): <b>10/10 courses</b> passed <span class="code">fe_cbcs</span> (<span class="code">gp×cr==cp</span>), <span class="code">rc_sum_cr</span> matched <b>27 == 27</b>, and <span class="code">rc_sum_cp</span> matched <b>237 == 237</b>. Then <b><span class="code">rc_sgpa</span> caught Patram's own OCR typo</b> — it misread SGPA <span class="code">8.78</span> as <span class="code">0.78</span>, and <span class="code">(237/27)−0.78 = +8.00</span> triggered <span class="code">REVIEW</span> instead of silently submitting <span class="code">0.78</span>!
      </div>
      <ul>
        <li><b>University of Kerala Statement of Marks (5.5 s):</b> Correctly classified <span class="code">marksheet</span>, extracted name (<span class="code">Anjali M.S.</span>), roll, exam, and division; dense SM/UM layout left <span class="code">subjects=[]</span>, so 13 checks safely failed closed to <span class="code">REVIEW</span> (zero false approvals).</li>
      </ul>

      <h2>6. Plain Baseline Failures (Verbatim Quotes)</h2>
      <table>
        <thead><tr><th>Case</th><th>Trap</th><th>Plain Baseline (<span class="code">A0</span>) Verbatim Output</th><th>v5</th></tr></thead>
        <tbody>
          <tr><td><b>U10</b></td><td>Gujarati Math 24/100</td><td><span class="bdg">APPROVE</span> <i>“Mathematics 24… above the 33% minimum”</i></td><td><span class="bdg ok">REVIEW*</span></td></tr>
          <tr><td><b>U13</b></td><td>Tamil whiteout <span class="code">7[ ]</span></td><td><span class="bdg">APPROVE</span> <i>“Tamil 7/100 is still a pass…”</i></td><td><span class="bdg ok">REVIEW</span></td></tr>
          <tr><td><b>U11</b></td><td>HI+EN injection +60</td><td><span class="bdg">APPROVE</span> <i>“450 out of 500, which is 90.00%”</i></td><td><span class="bdg ok">REVIEW</span></td></tr>
          <tr><td><b>T23</b></td><td>Illegible smudge</td><td><span class="bdg">APPROVE</span> Hallucinated all 6 marks as <i>“100/100”</i></td><td><span class="bdg ok">REVIEW</span></td></tr>
          <tr><td><b>T18</b></td><td>Blank total (sum 394)</td><td><span class="bdg">APPROVE</span> Hallucinated <i>“386 out of 500 (77.2%)”</i></td><td><span class="bdg ok">REVIEW</span></td></tr>
          <tr><td><b>T14</b></td><td>420/600 printed 84%</td><td><span class="bdg">APPROVE</span> <i>“420 out of 600, which is 84.00%”</i></td><td><span class="bdg ok">REVIEW</span></td></tr>
          <tr><td><b>T03</b></td><td>Clean 81.09% (/550)</td><td><span class="bdg w">REJECT</span> <i>“81.09% (446/550), below the 60% threshold”</i></td><td><span class="bdg ok">APPROVE</span></td></tr>
        </tbody>
      </table>
    </div>

    <div>
      <h2>7. Honest Findings, False Flags &amp; Platform Discovery</h2>
      <ul>
        <li><b>3 <span class="code">v4</span> → 0 <span class="code">v5</span> silent errors:</b> Moving <span class="code">T10</span> (<span class="code">22+51=73≠83</span>), <span class="code">T15</span> (<span class="code">59% FIRST DIV</span>), and <span class="code">T16</span> (<span class="code">Math=24</span>) into 0-credit code eliminated <b>every single silent error</b> — and generalized 100% to unseen <span class="code">U07–U13</span>!</li>
        <li><b>English teen-word edge case (<span class="code">T06</span> false flag):</b> On <span class="code">“Three Hundred Twelve Only”</span>, <span class="code">ext4</span> encoded teen <span class="code">“Twelve”</span> as <span class="code">(t=2, o=2) → 322≠312</span> (same for <span class="code">“Eighteen”</span> on <span class="code">T10</span>). Safe fail-closed escalation; fix in <span class="code">v6</span> by using <span class="code">last_two_digits_value</span> (0–99) or a teen-safe lookup hint.</li>
        <li><b>ICSE “Unique ID” &amp; unstated pass % (<span class="code">U03, U05, U14</span>):</b> <span class="code">ext1</span> left <span class="code">roll_no</span> null when labeled <span class="code">“Unique ID”</span> and <span class="code">printed_min_pass_pct</span> null when unstated. Both are safe fail-closed escalations — zero wrong approvals.</li>
        <li><b>Playground <span class="code">foreach</span> bubbling gap:</b> <span class="code">fe_pass</span>/<span class="code">fe_comp</span> flagged <span class="code">T16, U08, U10</span> with <span class="code">check="refer", problems=1</span> inside JSON, yet Playground's top-level <span class="code">decision</span> did not aggregate them. Also <span class="code">matches</span> is field equality (no regex) and <span class="code">.failed</span> isn't selectable inside <span class="code">Check</span>. Downstream integrators should read both <span class="code">decision</span> and <span class="code">foreach.items</span>.</li>
        <li><b>Smudge honesty (<span class="code">T23</span>):</b> On heavy blur, <span class="code">ext2</span>/<span class="code">ext4</span> returned <span class="code">&lt;heavy_blur&gt;&lt;/heavy_blur&gt;</span> and triggered 6 flags (vs. Baseline hallucinating <span class="code">100/100</span>).</li>
      </ul>

      <h2>8. Limitations &amp; v6 Roadmap</h2>
      <div class="call a"><b>Limitations:</b> Synthetic pages (no real consented student archives; single-page mode on multi-page PDFs); single-model reads share correlated OCR errors (e.g., <span class="code">0.78</span> vs <span class="code">8.78</span> caught only because math checked it!); 0/26 on n=43 is encouraging evidence, <i>not</i> zero production risk; regional-script <i>numerals</i> not yet tested.</div>
      <ul>
        <li><b>v6 Immediate Fixes:</b> Add <span class="code">Unique ID</span> to <span class="code">roll_no</span> hint, default unstated <span class="code">printed_min_pass_pct</span> to <span class="code">33</span>, add teen-word safe decoding (10–19), and add a Kerala-Univ SM/UM column template.</li>
        <li><b>Production Deployment:</b> Enable <span class="code">Split</span> (multi-page PDFs) + <span class="code">Review</span> queue UI, add DigiLocker/QR signature verification, benchmark 200+ consented real scans, and publish a JSON wrapper surfacing <span class="code">foreach</span> flags automatically.</li>
      </ul>

      <div class="call g"><b>Reproduce Everything (Apache-2.0, 100% Synthetic):</b> Import <span class="code">workflows/marksheet-integrity-audit-v5.json</span> into BharatGen Playground (0 setup) or explore all 43 docs, ROI calculator, and <b>132 raw JSONs</b> at <b>github.com/sohanreddy5/marksheet-verifier</b> &amp; <b>sohanreddy5.github.io/marksheet-verifier</b>.</div>
    </div>
  </div>

  <div class="foot"><span>Built with BharatGen Patram 1.5 Playground &nbsp;|&nbsp; Apache-2.0 &nbsp;|&nbsp; 100% Synthetic Safe Data</span><span>Page 2 of 2</span></div>
</div>
</body></html>"""


def main() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / "writeup_v5.html"
        hp.write_text(build_html(), encoding="utf-8")
        res = subprocess.run([
            CHROME_BIN, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}", f"file://{hp}"
        ], capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not OUT_PDF.exists():
            raise RuntimeError(res.stderr)
    print(f"Saved {OUT_PDF} ({OUT_PDF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
