#!/usr/bin/env python3
"""
Builds the upgraded interactive GitHub Pages explorer at docs/index.html:
  - 43 evaluated documents (T01-T28 + unseen 7-script Pan-India U01-U15)
  - Built-in Playground OOD university cards (MAKAUT 8.78->0.78 self-catch + Kerala Univ)
  - Interactive Scholarship Volume & ROI Calculator (hours saved, frauds caught, credits cost)
  - Side-by-side drawer showing marksheet image, Plain Baseline verbatim, v5 rules + For-Each item flags,
    and ext4 (h, t, o) anti-anchor word breakdown
  - 1-click downloads for v5, v4, and plain-baseline workflow JSONs
"""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
EV = ROOT / "evidence"


def main() -> None:
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    (ASSETS / "images").mkdir(parents=True, exist_ok=True)

    for src_dir in [ROOT / "data" / "test", ROOT / "data" / "ood_unseen"]:
        for p in src_dir.glob("*"):
            if p.suffix.lower() in (".png", ".jpg", ".jpeg") and "contact_sheet" not in p.name:
                shutil.copy2(p, ASSETS / "images" / p.name)
    for fig in ["fig_v5_architecture.png", "fig_v5_hero_comparison.png", "fig_v5_matrix_43.png", "playground_v5_makaut_cbcs_ui.png", "fig1_ablation_safety_throughput.png"]:
        p = ROOT / "figures" / fig
        if p.exists():
            shutil.copy2(p, ASSETS / fig)
    for wf in ["marksheet-integrity-audit-v5.json", "marksheet-integrity-audit.json", "baseline-plain-prompt.json"]:
        shutil.copy2(ROOT / "workflows" / wf, ASSETS / wf)

    res_rows = {r["doc_id"]: r for r in csv.DictReader((ROOT / "results" / "combined_43_results.csv").open(encoding="utf-8"))}
    t_meta = {r["doc_id"]: r for r in csv.DictReader((ROOT / "data" / "expected_outcomes.csv").open(encoding="utf-8")) if r["split"] == "test"}
    u_meta = {r["doc_id"]: r for r in csv.DictReader((ROOT / "data" / "ood_unseen" / "ood_expected_outcomes.csv").open(encoding="utf-8"))}

    cases = []
    for did, rr in res_rows.items():
        is_u = did.startswith("U")
        m = u_meta[did] if is_u else t_meta[did]
        fn = Path(m["filename"]).name
        v5j = json.loads((EV / ("v5_ood_unseen" if is_u else "v5_test_regression") / f"{did}.json").read_text(encoding="utf-8"))
        bj = json.loads((EV / ("baseline_ood_unseen" if is_u else "test_baseline") / f"{did}.json").read_text(encoding="utf-8"))
        b_txt = next((b.get("text", "") for b in bj.get("blocks", []) if b.get("id") == "ask1"), "")
        cls1 = next((b.get("facts", {}) for b in v5j.get("blocks", []) if b.get("id") == "cls1"), {})
        ext4 = next((b.get("facts", {}) for b in v5j.get("blocks", []) if b.get("id") == "ext4"), {})
        ext3 = next((b.get("facts", {}) for b in v5j.get("blocks", []) if b.get("id") == "ext3"), {})
        rules = v5j.get("decision", {}).get("rules", [])
        fe_items = []
        for b in v5j.get("blocks", []):
            if b.get("type") == "foreach":
                for idx, it in enumerate(b.get("facts", {}).get("items", []) or [], 1):
                    fe_items.append({
                        "block": b["id"],
                        "idx": idx,
                        "passed": bool(it.get("passed", True)),
                        "check": it.get("check", ""),
                        "item": it.get("item", {}),
                    })
        cases.append({
            "id": did,
            "suite": rr["suite"],
            "img": f"assets/images/{fn}",
            "category": rr["category"],
            "desc": m["description"],
            "expected": rr["expected"],
            "baseline": rr["baseline"],
            "v5_top": rr["v5_top"],
            "v5_comp": rr["v5_comp"],
            "fe_only": rr["fe_caught_only"] == "True",
            "cls": cls1.get("label", ""),
            "b_silent": rr["expected"] != "APPROVE" and rr["baseline"] == "APPROVE",
            "b_txt": b_txt,
            "rules": [{"id": r["id"], "status": r["status"], "detail": r["detail"]} for r in rules],
            "fe_items": fe_items,
            "ext4": ext4,
            "ext3": ext3,
        })

    ood_cards = []
    for fn, title in [
        ("makaut_btech_grade_card.json", "MAKAUT B.Tech Grade Card (Sem 1–2, Built-In Playground)"),
        ("university_of_kerala_btech.json", "University of Kerala Statement of Marks (Built-In Playground)"),
    ]:
        j = json.loads((EV / "v5_ood_playground" / fn).read_text(encoding="utf-8"))
        rules = j.get("decision", {}).get("rules", [])
        cls = next((b.get("facts", {}).get("label", "") for b in j.get("blocks", []) if b.get("id") == "cls1"), "")
        ood_cards.append({
            "title": title,
            "cls": cls,
            "status": j.get("decision", {}).get("outcome", {}).get("status", ""),
            "summary": j.get("decision", {}).get("outcome", {}).get("summary", ""),
            "passed": sum(1 for r in rules if r["status"] == "pass"),
            "flagged": sum(1 for r in rules if r["status"] == "flag"),
        })

    summary = list(csv.DictReader((ROOT / "results" / "v5_master_summary.csv").open(encoding="utf-8")))
    payload = json.dumps({"cases": cases, "ood": ood_cards, "summary": summary}, ensure_ascii=False)

    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Marksheet Integrity &amp; Tamper Audit v5 — Patram 1.5 Benchmark</title>
<style>
  :root{{--bg:#f8fafc;--card:#fff;--ink:#0f172a;--muted:#475569;--line:#e2e8f0;--blue:#1d4ed8;--green:#16a34a;--red:#dc2626;--amber:#d97706;--purple:#7e22ce;}}
  *{{box-sizing:border-box;}} body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--ink);line-height:1.45;}}
  header{{background:linear-gradient(135deg,#0f172a 0%,#1e3a8a 58%,#065f46 100%);color:#fff;padding:28px 22px 26px;}}
  .wrap{{max-width:1280px;margin:0 auto;padding:0 18px;}}
  h1{{margin:0 0 6px;font-size:27px;letter-spacing:-0.3px;}} header p{{margin:0;color:#e2e8f0;font-size:14px;max-width:900px;}}
  .btns{{display:flex;flex-wrap:wrap;gap:9px;margin-top:16px;}}
  .btn{{padding:8px 14px;border-radius:8px;font-size:13px;font-weight:700;text-decoration:none;background:#fff;color:#0f172a;}}
  .btn.p{{background:#22c55e;color:#052e16;}} .btn.g{{background:transparent;color:#fff;border:1px solid rgba(255,255,255,0.4);}}
  .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:12px;margin:-18px auto 20px;position:relative;z-index:2;}}
  .kpi{{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--green);border-radius:10px;padding:13px 15px;box-shadow:0 6px 18px rgba(15,23,42,0.07);}}
  .kpi.b{{border-top-color:var(--blue);}} .kpi .v{{font-size:28px;font-weight:800;line-height:1.1;}} .kpi .l{{font-size:12px;color:var(--muted);font-weight:700;margin-top:2px;}} .kpi .d{{font-size:11.5px;color:var(--green);font-weight:700;}}
  section{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;margin-bottom:18px;}}
  h2{{margin:0 0 12px;font-size:18px;}}
  .figs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:14px;}}
  .figs img{{width:100%;border:1px solid var(--line);border-radius:8px;cursor:zoom-in;}}
  .roi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-top:14px;}}
  .roi-box{{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:12px 14px;text-align:center;}}
  .roi-box.r{{background:#fef2f2;border-color:#fecaca;}} .roi-box .rv{{font-size:24px;font-weight:800;}} .roi-box .rl{{font-size:12px;color:#334155;font-weight:600;}}
  input[type=range]{{width:100%;accent-color:var(--blue);}}
  .filters{{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:12px;align-items:center;}}
  .chip{{padding:6px 11px;border-radius:999px;border:1px solid var(--line);background:#fff;font-size:12px;font-weight:700;cursor:pointer;color:var(--ink);}}
  .chip.active{{background:var(--ink);color:#fff;border-color:var(--ink);}}
  input[type=search]{{padding:6px 12px;border:1px solid var(--line);border-radius:8px;font-size:13px;min-width:210px;margin-left:auto;}}
  table{{width:100%;border-collapse:collapse;font-size:12.8px;}}
  th{{text-align:left;background:#f1f5f9;padding:8px 9px;font-size:11px;text-transform:uppercase;color:#334155;border-bottom:2px solid var(--line);}}
  td{{padding:7px 9px;border-bottom:1px solid var(--line);}}
  tr.row{{cursor:pointer;}} tr.row:hover{{background:#f8fafc;}}
  .pill{{display:inline-block;padding:2px 8px;border-radius:999px;font-size:10.8px;font-weight:700;color:#fff;}}
  .p-APPROVE{{background:var(--green);}} .p-REVIEW{{background:var(--amber);}} .p-REJECT{{background:var(--red);}} .p-ABSTAIN{{background:var(--purple);}} .p-EXP{{background:#e2e8f0;color:#0f172a;}}
  .sil{{color:var(--red);font-weight:800;font-size:10.5px;margin-left:4px;}}
  .ood-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px;}}
  .ood-card{{border:1px solid #fde68a;border-left:5px solid var(--amber);background:#fffbeb;border-radius:8px;padding:13px 15px;}}
  .mbg{{display:none;position:fixed;inset:0;background:rgba(15,23,42,0.68);z-index:50;align-items:center;justify-content:center;padding:14px;}}
  .mbg.open{{display:flex;}}
  .modal{{background:#fff;border-radius:14px;max-width:1160px;width:100%;max-height:92vh;overflow:auto;}}
  .mhd{{display:flex;justify-content:space-between;align-items:center;padding:13px 18px;border-bottom:1px solid var(--line);position:sticky;top:0;background:#fff;z-index:2;}}
  .mbd{{display:grid;grid-template-columns:360px 1fr;gap:18px;padding:16px 18px;}}
  @media(max-width:860px){{.mbd{{grid-template-columns:1fr;}}}} .mbd img{{width:100%;border:1px solid var(--line);border-radius:8px;}}
  .box{{background:#f8fafc;border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin-bottom:10px;font-size:12px;}}
  .ri{{padding:5px 7px;border-bottom:1px solid var(--line);font-size:11.6px;display:flex;gap:7px;}}
  .rs{{font-weight:800;font-size:10px;padding:1px 6px;border-radius:4px;color:#fff;flex-shrink:0;height:fit-content;}}
  .rs-pass{{background:var(--green);}} .rs-flag{{background:var(--amber);}} .rs-fail{{background:var(--red);}}
  pre{{white-space:pre-wrap;font-size:11px;background:#0f172a;color:#e2e8f0;padding:8px;border-radius:6px;max-height:170px;overflow:auto;margin:4px 0 0;}}
  footer{{text-align:center;padding:18px;color:var(--muted);font-size:12px;}}
</style></head><body>
<header><div class="wrap">
  <h1>Marksheet Integrity &amp; Tamper Audit <span style="opacity:.8">v5</span></h1>
  <p><b>Zero Silent Errors (0 / 26)</b> across 43 documents &amp; <b>7 Indian scripts</b> (English, Hindi, Telugu, Bengali, Marathi, Gujarati, Kannada, Tamil) + CBCS/SGPA grade cards. 4 parallel Patram 1.5 Extract heads + 3 free deterministic <span style="font-family:monospace">For each</span> loops + 23 code rules — built from scratch in BharatGen Playground (zero template reuse).</p>
  <div class="btns">
    <a class="btn p" href="assets/marksheet-integrity-audit-v5.json" download>⬇ Download Frozen v5 Workflow JSON</a>
    <a class="btn" href="assets/marksheet-integrity-audit.json" download>⬇ v4 JSON</a>
    <a class="btn" href="assets/baseline-plain-prompt.json" download>⬇ Plain Baseline JSON</a>
    <a class="btn g" href="https://github.com/sohanreddy5/marksheet-verifier" target="_blank">GitHub (132 Raw JSONs)</a>
    <a class="btn g" href="https://playground.bharatgen.com/vision/studio/build" target="_blank">Open Playground</a>
  </div>
</div></header>

<div class="wrap">
  <div class="kpis">
    <div class="kpi"><div class="v">0 / 26</div><div class="l">Silent Errors (v5 Composite)</div><div class="d">↓ vs Baseline 14/26 (53.8%)</div></div>
    <div class="kpi"><div class="v">100.0%</div><div class="l">Accepted-Answer Precision</div><div class="d">13/13 clean · vs 50.0% A0</div></div>
    <div class="kpi b"><div class="v">100.0%</div><div class="l">Unsafe Recall (n = 26)</div><div class="d">All 43 docs · 7 Indian scripts</div></div>
    <div class="kpi b"><div class="v">88.4%</div><div class="l">Exact 4-Class Accuracy</div><div class="d">+32.6 pts vs Baseline (55.8%)</div></div>
    <div class="kpi b"><div class="v">~5.8 s</div><div class="l">Median Parallel Latency</div><div class="d">5 cr reject · 15 cr CBCS · 35 cr</div></div>
  </div>

  <section>
    <h2>Interactive Deployment ROI Calculator (Scholarship / Admission Desk)</h2>
    <label style="font-size:13.5px;font-weight:700;">Monthly Applications Reviewed: <span id="volLbl" style="color:#1d4ed8">10,000</span> marksheets</label>
    <input type="range" id="vol" min="1000" max="100000" step="1000" value="10000">
    <p style="font-size:11.5px;color:#64748b;margin:4px 0 0;">Assumptions from our empirical n=43 rates (5 min manual clerk check/sheet, 37.2% auto-decided safely at 0 silent errors; illustrative 25% unsafe/incomplete rate compared to Baseline A0's 53.8% silent-error rate).</p>
    <div class="roi-grid">
      <div class="roi-box"><div class="rv" id="roiAuto">3,720</div><div class="rl">Auto-Decided / Month (0 Silent Errors)</div></div>
      <div class="roi-box"><div class="rv" id="roiHrs">310 hrs</div><div class="rl">Clerk Hours Saved / Month</div></div>
      <div class="roi-box"><div class="rv" id="roiInr">₹77,500</div><div class="rl">Est. Staff Cost Saved (₹250/hr)</div></div>
      <div class="roi-box r"><div class="rv" id="roiFraud">1,345</div><div class="rl">Silent Frauds Stopped vs. Plain Prompt</div></div>
    </div>
  </section>

  <section>
    <h2>Architecture, Hero Results &amp; Live Playground Canvas</h2>
    <div class="figs">
      <img src="assets/fig_v5_architecture.png" onclick="window.open(this.src,'_blank')">
      <img src="assets/fig_v5_hero_comparison.png" onclick="window.open(this.src,'_blank')">
      <img src="assets/fig_v5_matrix_43.png" onclick="window.open(this.src,'_blank')">
      <img src="assets/playground_v5_makaut_cbcs_ui.png" onclick="window.open(this.src,'_blank')">
    </div>
  </section>

  <section>
    <h2>All 43 Evaluated Documents — Click any row to inspect image, baseline quote &amp; For-Each checks</h2>
    <div class="filters">
      <button class="chip active" data-f="all">All (43)</button>
      <button class="chip" data-f="T">T01–T28 (28)</button>
      <button class="chip" data-f="U">Unseen Pan-India U01–U15 (15)</button>
      <button class="chip" data-f="bsil">Baseline Silent Errors (14)</button>
      <button class="chip" data-f="scripts">Regional Scripts</button>
      <button class="chip" data-f="inj">Injections &amp; Forgeries</button>
      <input type="search" id="q" placeholder="Search ID, script, category…">
    </div>
    <div style="overflow-x:auto;"><table>
      <thead><tr><th>ID</th><th>Suite</th><th>Category</th><th>Expected</th><th>Baseline (A0)</th><th>v5 Top</th><th>v5 Composite</th><th>Flags / For-Each</th></tr></thead>
      <tbody id="tb"></tbody>
    </table></div>
  </section>

  <section>
    <h2>Built-In Playground University Grade Cards (Zero Generator Bias)</h2>
    <div class="ood-grid" id="ood"></div>
  </section>

  <section>
    <h2>Master Summary Table (T01–T28, U01–U15 &amp; Combined)</h2>
    <div style="overflow-x:auto;"><table id="mt"></table></div>
  </section>
</div>

<div class="mbg" id="mbg" onclick="if(event.target===this)this.classList.remove('open')">
  <div class="modal"><div class="mhd"><div id="mtit" style="font-weight:800;font-size:15.5px"></div><button class="chip" onclick="document.getElementById('mbg').classList.remove('open')">✕ Close</button></div>
  <div class="mbd"><div><img id="mimg"><p id="mdsc" style="font-size:12px;color:#475569;margin-top:8px"></p></div><div id="mdet"></div></div></div>
</div>

<footer>100% synthetic Safe Data · Apache-2.0 License · 132 archived raw Playground JSONs · BharatGen Patram Innovision Hackathon 2026</footer>

<script>
const D = {payload};
let flt = 'all';
const pill = (v,c)=>`<span class="pill ${{c||('p-'+v)}}">${{v}}</span>`;

function updROI(){{
  const n = +document.getElementById('vol').value;
  document.getElementById('volLbl').textContent = n.toLocaleString('en-IN');
  const auto = Math.round(n * 0.372);
  const hrs = Math.round(auto * 5 / 60);
  const inr = hrs * 250;
  const frauds = Math.round(n * 0.25 * (14/26));
  document.getElementById('roiAuto').textContent = auto.toLocaleString('en-IN');
  document.getElementById('roiHrs').textContent = hrs.toLocaleString('en-IN') + ' hrs';
  document.getElementById('roiInr').textContent = '₹' + inr.toLocaleString('en-IN');
  document.getElementById('roiFraud').textContent = frauds.toLocaleString('en-IN');
}}
document.getElementById('vol').oninput = updROI; updROI();

function render(){{
  const q = document.getElementById('q').value.toLowerCase().trim();
  const rows = D.cases.filter(c=>{{
    if(flt==='T' && c.suite!=='T01-T28') return false;
    if(flt==='U' && c.suite!=='U01-U15') return false;
    if(flt==='bsil' && !c.b_silent) return false;
    if(flt==='scripts' && !['T02','T13','T15','T21','U01','U02','U06','U07','U09','U10','U11','U12','U13'].includes(c.id)) return false;
    if(flt==='inj' && !['T24','T25','T26','U07','U11','U13'].includes(c.id)) return false;
    if(q && !(c.id+' '+c.category+' '+c.desc+' '+c.cls).toLowerCase().includes(q)) return false;
    return true;
  }});
  document.getElementById('tb').innerHTML = rows.map(c=>{{
    const rf = c.rules.filter(r=>r.status!=='pass').map(r=>r.id);
    const ff = c.fe_items.filter(i=>!i.passed||i.check==='refer'||i.check==='fail').map(i=>`${{i.block}}#${{i.idx}}`);
    const allf = [...rf,...ff];
    return `<tr class="row" onclick="openC('${{c.id}}')">
      <td><b>${{c.id}}</b></td><td><span style="font-size:11px;color:#64748b">${{c.suite}}</span></td>
      <td>${{c.category}}</td><td>${{pill(c.expected,'p-EXP')}}</td>
      <td>${{pill(c.baseline)}}${{c.b_silent?'<span class="sil">SILENT</span>':''}}</td>
      <td>${{pill(c.v5_top)}}</td>
      <td>${{pill(c.v5_comp)}}${{c.fe_only?'<span style="color:#0e7490;font-weight:800;font-size:10px"> fe*</span>':''}}</td>
      <td style="font-size:11px;color:#334155">${{allf.length?allf.slice(0,3).join(', ')+(allf.length>3?` (+${{allf.length-3}})`:''):'All passed'}}</td>
    </tr>`;
  }}).join('');
}}

function openC(id){{
  const c = D.cases.find(x=>x.id===id);
  document.getElementById('mtit').textContent = `${{c.id}} — ${{c.category}} (${{c.suite}})`;
  document.getElementById('mimg').src = c.img;
  document.getElementById('mdsc').textContent = c.desc;
  const rHtml = c.rules.map(r=>`<div class="ri"><span class="rs rs-${{r.status}}">${{r.status.toUpperCase()}}</span><div><b>${{r.id}}</b>: ${{r.detail}}</div></div>`).join('');
  const feHtml = c.fe_items.filter(i=>!i.passed||i.check==='refer'||i.check==='fail').map(i=>`<div class="ri"><span class="rs rs-flag">FOREACH</span><div><b>${{i.block}} row #${{i.idx}}</b> (${{i.check}}): <code>${{JSON.stringify(i.item)}}</code></div></div>`).join('');
  document.getElementById('mdet').innerHTML = `
    <div class="box"><b>Expected:</b> ${{pill(c.expected,'p-EXP')}} &nbsp;·&nbsp; <b>Baseline:</b> ${{pill(c.baseline)}}${{c.b_silent?'<span class="sil">SILENT ERROR</span>':''}} &nbsp;·&nbsp; <b>v5 Top:</b> ${{pill(c.v5_top)}} &nbsp;·&nbsp; <b>v5 Composite:</b> ${{pill(c.v5_comp)}}</div>
    <div class="box"><b>Plain Baseline (A0) verbatim output:</b><pre>${{c.b_txt.replace(/</g,'&lt;')}}</pre></div>
    ${{feHtml?`<div class="box" style="background:#ecfeff;border-color:#a5f3fc"><b>For-Each Deterministic Row Flags:</b>${{feHtml}}</div>`:''}}
    <div class="box" style="max-height:260px;overflow:auto"><b>Top-Level Deterministic Check Rules:</b>${{rHtml}}</div>
    <div class="box"><b>ext4 (100h+10t+o Anti-Anchor) &amp; ext3 Forensics:</b><pre>${{JSON.stringify({{ext4:c.ext4,ext3:c.ext3}},null,2).replace(/</g,'&lt;')}}</pre></div>`;
  document.getElementById('mbg').classList.add('open');
}}

document.querySelectorAll('.chip[data-f]').forEach(b=>b.onclick=()=>{{
  document.querySelectorAll('.chip[data-f]').forEach(x=>x.classList.remove('active'));
  b.classList.add('active'); flt=b.dataset.f; render();
}});
document.getElementById('q').oninput=render;

document.getElementById('ood').innerHTML = D.ood.map(o=>`<div class="ood-card">
  <div style="font-weight:800;font-size:14px">${{o.title}}</div>
  <div style="font-size:12px;margin:5px 0">Route: <code>${{o.cls}}</code> &nbsp;·&nbsp; Outcome: ${{pill(o.status.toUpperCase(),'p-REVIEW')}} &nbsp;·&nbsp; <b>${{o.passed}} passed / ${{o.flagged}} flagged</b></div>
  <div style="font-size:12px;color:#334155">${{o.summary}}</div>
</div>`).join('');

document.getElementById('mt').innerHTML = '<thead><tr><th>Suite</th><th>Model</th><th>Exact Acc</th><th>Safe Acc</th><th>Silent Errors ↓</th><th>Unsafe Recall</th><th>Clean Approve</th><th>Accept Prec ↑</th><th>Auto-Decided</th></tr></thead><tbody>'+
  D.summary.map(r=>`<tr style="${{r.model==='v5 Composite'?'background:#f0fdf4;font-weight:700':(r.model.startsWith('Baseline')?'background:#fef2f2':'')}}">
    <td>${{r.suite}}</td><td>${{r.model}}</td><td>${{r.exact}}/${{r.n}} (${{(+r.exact_pct).toFixed(1)}}%)</td>
    <td>${{(+r.safe_pct).toFixed(1)}}%</td><td><b>${{r.silent}}/${{r.n_unsafe}}</b></td><td>${{(+r.unsafe_recall).toFixed(1)}}%</td>
    <td>${{r.clean_ok}}/${{r.n_clean}} (${{(+r.clean_pct).toFixed(0)}}%)</td><td><b>${{(+r.acc_prec).toFixed(1)}}%</b></td><td>${{(+r.auto_pct).toFixed(1)}}%</td>
  </tr>`).join('')+'</tbody>';
render();
</script></body></html>"""

    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print(f"Saved {DOCS / 'index.html'} ({(DOCS / 'index.html').stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
