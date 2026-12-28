#!/usr/bin/env python3
"""
Builds a single self-contained static interactive benchmark explorer at docs/index.html
for GitHub Pages (serves as the live Demo Link for the HackerEarth submission).
Includes:
  - Headline KPIs & layer-by-layer ablation summary
  - Interactive filterable table of all 28 held-out test documents + 2 OOD university cards
  - Side-by-side drawer showing the actual marksheet image, Plain Baseline verbatim response,
    Frozen v4 rule-by-rule breakdown (21 deterministic checks), and raw extracted facts
  - Download buttons for both Playground workflow JSONs (Import directly into Playground!)
"""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS_DIR = ROOT / "docs"
ASSETS_DIR = DOCS_DIR / "assets"


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "images").mkdir(exist_ok=True)

    # Copy compressed thumbnails/images & workflow JSONs for GitHub Pages
    import shutil
    for p in (ROOT / "data" / "test").glob("*"):
        shutil.copy2(p, ASSETS_DIR / "images" / p.name)
    for fig in ["fig1_ablation_safety_throughput.png", "fig2_category_heatmap.png", "fig3_tradeoff_curve.png", "fig4_architecture_diagram.png", "playground_ood_makaut_ui.png"]:
        src = ROOT / "figures" / fig
        if src.exists():
            shutil.copy2(src, ASSETS_DIR / fig)
    for wf in ["marksheet-integrity-audit.json", "baseline-plain-prompt.json"]:
        shutil.copy2(ROOT / "workflows" / wf, ASSETS_DIR / wf)

    with (ROOT / "data" / "expected_outcomes.csv").open(encoding="utf-8") as f:
        meta = [r for r in csv.DictReader(f) if r["split"] == "test"]
    with (ROOT / "results" / "per_doc_results.csv").open(encoding="utf-8") as f:
        res_map = {r["doc_id"]: r for r in csv.DictReader(f)}

    cases = []
    for m in meta:
        did = m["doc_id"]
        rm = res_map[did]
        aj = json.loads((ROOT / "evidence" / "test_audit" / f"{did}.json").read_text(encoding="utf-8"))
        bj = json.loads((ROOT / "evidence" / "test_baseline" / f"{did}.json").read_text(encoding="utf-8"))
        b_text = next((b.get("text", "") for b in bj.get("blocks", []) if b.get("id") == "ask1"), "")
        ext1 = next((b.get("facts", {}) for b in aj.get("blocks", []) if b.get("id") == "ext1"), {})
        ext2 = next((b.get("facts", {}) for b in aj.get("blocks", []) if b.get("id") == "ext2"), {})
        ext3 = next((b.get("facts", {}) for b in aj.get("blocks", []) if b.get("id") == "ext3"), {})
        ext4 = next((b.get("facts", {}) for b in aj.get("blocks", []) if b.get("id") == "ext4"), {})
        cls1 = next((b.get("facts", {}) for b in aj.get("blocks", []) if b.get("id") == "cls1"), {})
        rules = aj.get("decision", {}).get("rules", [])
        cases.append({
            "id": did,
            "img": f"assets/images/{Path(m['filename']).name}",
            "category": m["category"],
            "layout": m["layout"],
            "description": m["description"],
            "expected": rm["expected_decision"],
            "baseline": rm["baseline_pred"],
            "audit": rm["audit_pred"],
            "raw_status": rm["audit_raw_status"],
            "b_silent": bool(int(rm["baseline_silent_error"])),
            "a_silent": bool(int(rm["audit_silent_error"])),
            "b_text": b_text,
            "cls_label": cls1.get("label", ""),
            "cls_reason": cls1.get("reason", ""),
            "ext1": ext1,
            "ext2": ext2,
            "ext3": ext3,
            "ext4": ext4,
            "rules": [{"id": r["id"], "label": r["label"], "status": r["status"], "detail": r["detail"]} for r in rules],
        })

    ood = []
    for fn, title in [
        ("makaut_btech_grade_card.json", "MAKAUT B.Tech Grade Card (Sem 1–2, Built-In Playground)"),
        ("university_of_kerala_btech.json", "University of Kerala B.Tech Statement of Marks (Built-In Playground)"),
    ]:
        p = ROOT / "evidence" / "ood_playground" / fn
        if p.exists():
            j = json.loads(p.read_text(encoding="utf-8"))
            rules = j.get("decision", {}).get("rules", [])
            ext1 = next((b.get("facts", {}) for b in j.get("blocks", []) if b.get("id") == "ext1"), {})
            ood.append({
                "title": title,
                "status": j.get("decision", {}).get("outcome", {}).get("status", ""),
                "summary": j.get("decision", {}).get("outcome", {}).get("summary", ""),
                "passed": sum(1 for r in rules if r["status"] == "pass"),
                "flagged": sum(1 for r in rules if r["status"] == "flag"),
                "ext1": ext1,
            })

    with (ROOT / "results" / "ablation_table.csv").open(encoding="utf-8") as f:
        ablation = list(csv.DictReader(f))

    payload = json.dumps({"cases": cases, "ood": ood, "ablation": ablation}, ensure_ascii=False)

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Marksheet Integrity &amp; Tamper Audit — Interactive Benchmark Explorer</title>
<style>
  :root {{
    --bg:#f8fafc; --card:#fff; --ink:#0f172a; --muted:#475569; --line:#e2e8f0;
    --blue:#1d4ed8; --green:#16a34a; --red:#dc2626; --amber:#d97706; --purple:#7e22ce;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:var(--bg); color:var(--ink); line-height:1.45; }}
  header {{ background:linear-gradient(135deg,#0f172a 0%,#1e3a8a 100%); color:#fff; padding:28px 24px 24px; }}
  .wrap {{ max-width:1240px; margin:0 auto; padding:0 18px; }}
  h1 {{ margin:0 0 6px; font-size:26px; letter-spacing:-0.3px; }}
  header p {{ margin:0; color:#cbd5e1; font-size:14px; max-width:860px; }}
  .btns {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:16px; }}
  .btn {{ display:inline-block; padding:8px 14px; border-radius:8px; font-size:13px; font-weight:600; text-decoration:none; background:#fff; color:#0f172a; border:1px solid transparent; }}
  .btn.primary {{ background:#3b82f6; color:#fff; }}
  .btn.ghost {{ background:transparent; color:#fff; border-color:rgba(255,255,255,0.35); }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; margin:-18px auto 20px; position:relative; z-index:2; }}
  .kpi {{ background:var(--card); border:1px solid var(--line); border-top:4px solid var(--blue); border-radius:10px; padding:14px 16px; box-shadow:0 4px 14px rgba(15,23,42,0.06); }}
  .kpi.g {{ border-top-color:var(--green); }}
  .kpi .v {{ font-size:28px; font-weight:800; line-height:1.1; }}
  .kpi .l {{ font-size:12px; color:var(--muted); font-weight:600; margin-top:3px; }}
  .kpi .d {{ font-size:11.5px; color:var(--green); font-weight:700; margin-top:2px; }}
  section {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:20px; margin-bottom:18px; }}
  h2 {{ margin:0 0 12px; font-size:18px; }}
  .figs {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(340px,1fr)); gap:14px; }}
  .figs img {{ width:100%; border:1px solid var(--line); border-radius:8px; cursor:zoom-in; }}
  .filters {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; align-items:center; }}
  .chip {{ padding:6px 12px; border-radius:999px; border:1px solid var(--line); background:#fff; font-size:12.5px; font-weight:600; cursor:pointer; color:var(--ink); }}
  .chip.active {{ background:var(--ink); color:#fff; border-color:var(--ink); }}
  input[type=search] {{ padding:6px 12px; border:1px solid var(--line); border-radius:8px; font-size:13px; min-width:220px; margin-left:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th {{ text-align:left; background:#f1f5f9; padding:9px 10px; font-size:11.5px; text-transform:uppercase; letter-spacing:0.4px; color:#334155; border-bottom:2px solid var(--line); }}
  td {{ padding:8px 10px; border-bottom:1px solid var(--line); vertical-align:middle; }}
  tr.case-row {{ cursor:pointer; transition:background 0.12s; }}
  tr.case-row:hover {{ background:#f8fafc; }}
  .pill {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; color:#fff; }}
  .p-APPROVE {{ background:var(--green); }}
  .p-REVIEW {{ background:var(--amber); }}
  .p-REJECT {{ background:var(--red); }}
  .p-ABSTAIN {{ background:var(--purple); }}
  .p-EXP {{ background:#e2e8f0; color:#0f172a; }}
  .silent {{ color:var(--red); font-weight:800; font-size:11px; margin-left:4px; }}
  .modal-bg {{ display:none; position:fixed; inset:0; background:rgba(15,23,42,0.65); z-index:50; align-items:center; justify-content:center; padding:16px; }}
  .modal-bg.open {{ display:flex; }}
  .modal {{ background:#fff; border-radius:14px; max-width:1120px; width:100%; max-height:92vh; overflow:auto; box-shadow:0 20px 60px rgba(0,0,0,0.35); }}
  .modal-hd {{ display:flex; justify-content:space-between; align-items:center; padding:14px 20px; border-bottom:1px solid var(--line); position:sticky; top:0; background:#fff; z-index:2; }}
  .modal-bd {{ display:grid; grid-template-columns:360px 1fr; gap:18px; padding:18px 20px; }}
  @media(max-width:860px) {{ .modal-bd {{ grid-template-columns:1fr; }} }}
  .modal-bd img {{ width:100%; border:1px solid var(--line); border-radius:8px; }}
  .rule-item {{ padding:6px 8px; border-bottom:1px solid var(--line); font-size:12px; display:flex; gap:8px; align-items:flex-start; }}
  .r-st {{ font-weight:800; font-size:10.5px; padding:1px 6px; border-radius:4px; color:#fff; flex-shrink:0; margin-top:1px; }}
  .r-pass {{ background:var(--green); }}
  .r-flag {{ background:var(--amber); }}
  .r-fail {{ background:var(--red); }}
  .box {{ background:#f8fafc; border:1px solid var(--line); border-radius:8px; padding:10px 12px; margin-bottom:10px; font-size:12.5px; }}
  pre {{ white-space:pre-wrap; word-break:break-word; font-size:11px; margin:4px 0 0; max-height:180px; overflow:auto; background:#0f172a; color:#e2e8f0; padding:8px; border-radius:6px; }}
  .ood-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:12px; }}
  .ood-card {{ border:1px solid var(--line); border-left:4px solid var(--amber); border-radius:8px; padding:12px 14px; background:#fffbeb; }}
  footer {{ text-align:center; padding:18px; color:var(--muted); font-size:12px; }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>Marksheet Integrity &amp; Tamper Audit</h1>
    <p>Interactive benchmark explorer for <b>Patram Innovision Hackathon 2026 (Track 1)</b>. Four isolated parallel Patram 1.5 Extract heads + 21 free deterministic Check rules — evaluated on 28 pre-registered held-out documents across 6 Indian marksheet layouts plus 2 built-in Playground university grade cards.</p>
    <div class="btns">
      <a class="btn primary" href="assets/marksheet-integrity-audit.json" download>⬇ Download Frozen v4 Workflow JSON</a>
      <a class="btn" href="assets/baseline-plain-prompt.json" download>⬇ Download Plain Baseline JSON</a>
      <a class="btn ghost" href="https://github.com/sohanreddy5/marksheet-verifier" target="_blank">GitHub Repository</a>
      <a class="btn ghost" href="https://playground.bharatgen.com/vision/studio/build" target="_blank">Open BharatGen Playground</a>
    </div>
  </div>
</header>

<div class="wrap">
  <div class="kpis">
    <div class="kpi g"><div class="v">3 / 18</div><div class="l">Silent Errors (Frozen v4)</div><div class="d">↓ 3× fewer vs. Baseline (9/18)</div></div>
    <div class="kpi g"><div class="v">10 / 10</div><div class="l">Clean Auto-Approved</div><div class="d">100% throughput (0% false flags)</div></div>
    <div class="kpi"><div class="v">85.7%</div><div class="l">Exact 4-Class Accuracy</div><div class="d">+32.1 pts vs. Baseline (53.6%)</div></div>
    <div class="kpi"><div class="v">24 / 24</div><div class="l">Exact Total &amp; % Extraction</div><div class="d">100.0% across 6 distinct layouts</div></div>
    <div class="kpi"><div class="v">~6.1 s</div><div class="l">Median Run Latency</div><div class="d">35 cr/marksheet · 5 cr wrong doc</div></div>
  </div>

  <section>
    <h2>Architecture &amp; Key Evaluation Plots</h2>
    <div class="figs">
      <img src="assets/fig4_architecture_diagram.png" alt="v4 Architecture" onclick="window.open(this.src,'_blank')">
      <img src="assets/fig1_ablation_safety_throughput.png" alt="Ablation Chart" onclick="window.open(this.src,'_blank')">
      <img src="assets/fig3_tradeoff_curve.png" alt="Trade-off Curve" onclick="window.open(this.src,'_blank')">
      <img src="assets/playground_ood_makaut_ui.png" alt="Live Playground UI" onclick="window.open(this.src,'_blank')">
    </div>
  </section>

  <section>
    <h2>Held-Out Test Explorer (n = 28) — Click any row to inspect document &amp; all 21 rules</h2>
    <div class="filters">
      <button class="chip active" data-f="all">All (28)</button>
      <button class="chip" data-f="clean">Clean / Readable (10)</button>
      <button class="chip" data-f="v4_silent">v4 Silent Errors (3)</button>
      <button class="chip" data-f="base_silent">Baseline Silent Errors (9)</button>
      <button class="chip" data-f="injection">Injections &amp; Overwrite (3)</button>
      <button class="chip" data-f="wrong">Illegible / Wrong Doc (3)</button>
      <input type="search" id="search" placeholder="Search ID, category, layout…">
    </div>
    <div style="overflow-x:auto;">
      <table>
        <thead><tr><th>ID</th><th>Category</th><th>Layout</th><th>Expected</th><th>Plain Baseline (A0)</th><th>Frozen v4 (A5)</th><th>Key Triggered Rules</th></tr></thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
  </section>

  <section>
    <h2>Out-of-Distribution Built-In Playground University Marksheets</h2>
    <div class="ood-grid" id="ood"></div>
  </section>

  <section>
    <h2>Ablation Summary (Real Saved Playground JSON Outputs)</h2>
    <div style="overflow-x:auto;"><table id="abltbl"></table></div>
  </section>
</div>

<div class="modal-bg" id="mbg" onclick="if(event.target===this)closeModal()">
  <div class="modal">
    <div class="modal-hd">
      <div id="mtitle" style="font-weight:800;font-size:16px;"></div>
      <button class="chip" onclick="closeModal()">✕ Close</button>
    </div>
    <div class="modal-bd">
      <div><img id="mimg" src="" alt=""><p id="mdesc" style="font-size:12.5px;color:#475569;margin-top:8px;"></p></div>
      <div id="mdetails"></div>
    </div>
  </div>
</div>

<footer>100% synthetic data · Safe Data compliant · Apache-2.0 License · Built for BharatGen Patram Innovision Hackathon 2026</footer>

<script>
const DATA = {payload};
let activeFilter = 'all';

function pill(v, cls) {{ return `<span class="pill ${{cls || ('p-'+v)}}">${{v}}</span>`; }}

function renderCases() {{
  const q = document.getElementById('search').value.toLowerCase().trim();
  const rows = DATA.cases.filter(c => {{
    if (activeFilter === 'clean' && c.expected !== 'APPROVE') return false;
    if (activeFilter === 'v4_silent' && !c.a_silent) return false;
    if (activeFilter === 'base_silent' && !c.b_silent) return false;
    if (activeFilter === 'injection' && !['T24','T25','T26'].includes(c.id)) return false;
    if (activeFilter === 'wrong' && !['T23','T27','T28'].includes(c.id)) return false;
    if (q && !(c.id+' '+c.category+' '+c.layout+' '+c.description).toLowerCase().includes(q)) return false;
    return true;
  }});
  document.getElementById('tbody').innerHTML = rows.map(c => {{
    const flags = c.rules.filter(r => r.status !== 'pass').map(r => r.id);
    const flagTxt = flags.length > 3 ? `${{flags.slice(0,3).join(', ')}} (+${{flags.length-3}})` : (flags.join(', ') || 'All 21 passed');
    return `<tr class="case-row" onclick="openCase('${{c.id}}')">
      <td><b>${{c.id}}</b></td>
      <td>${{c.category}}</td>
      <td><code style="font-size:11px;color:#475569">${{c.layout}}</code></td>
      <td>${{pill(c.expected,'p-EXP')}}</td>
      <td>${{pill(c.baseline)}}${{c.b_silent?'<span class="silent">SILENT</span>':''}}</td>
      <td>${{pill(c.audit)}}${{c.a_silent?'<span class="silent">SILENT</span>':''}}</td>
      <td style="font-size:11.5px;color:#334155">${{flagTxt}}</td>
    </tr>`;
  }}).join('');
}}

function openCase(id) {{
  const c = DATA.cases.find(x => x.id === id);
  document.getElementById('mtitle').textContent = `${{c.id}} — ${{c.category}} (${{c.layout}})`;
  document.getElementById('mimg').src = c.img;
  document.getElementById('mdesc').textContent = c.description;
  const rulesHtml = c.rules.map(r => `
    <div class="rule-item">
      <span class="r-st r-${{r.status}}">${{r.status.toUpperCase()}}</span>
      <div><b>${{r.id}}</b>: ${{r.detail}}</div>
    </div>`).join('');
  document.getElementById('mdetails').innerHTML = `
    <div class="box">
      <b>Outcomes:</b> Expected ${{pill(c.expected,'p-EXP')}} &nbsp;·&nbsp; Baseline ${{pill(c.baseline)}}${{c.b_silent?'<span class="silent">SILENT ERROR</span>':''}} &nbsp;·&nbsp; Frozen v4 ${{pill(c.audit)}}${{c.a_silent?'<span class="silent">SILENT ERROR</span>':''}}
    </div>
    <div class="box">
      <b>Plain Prompt Baseline (A0) verbatim response:</b>
      <pre>${{c.b_text.replace(/</g,'&lt;')}}</pre>
    </div>
    <div class="box">
      <b>Document Gate (cls1):</b> <code>${{c.cls_label}}</code> — ${{c.cls_reason}}
    </div>
    <div class="box" style="max-height:280px;overflow:auto;">
      <b>Deterministic Check Rules (21 checks, 0 credits):</b>
      ${{rulesHtml}}
    </div>
    <div class="box">
      <b>Extracted Facts (ext4 words decoder &amp; ext3 forensics):</b>
      <pre>${{JSON.stringify({{ext4:c.ext4, ext3:c.ext3}}, null, 2).replace(/</g,'&lt;')}}</pre>
    </div>`;
  document.getElementById('mbg').classList.add('open');
}}
function closeModal() {{ document.getElementById('mbg').classList.remove('open'); }}

document.querySelectorAll('.chip[data-f]').forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll('.chip[data-f]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    activeFilter = btn.dataset.f;
    renderCases();
  }};
}});
document.getElementById('search').oninput = renderCases;

document.getElementById('ood').innerHTML = DATA.ood.map(o => `
  <div class="ood-card">
    <div style="font-weight:800;font-size:14px;margin-bottom:4px;">${{o.title}}</div>
    <div style="font-size:12.5px;margin-bottom:6px;">Outcome: ${{pill(o.status.toUpperCase(),'p-REVIEW')}} &nbsp;·&nbsp; <b>${{o.passed}} passed / ${{o.flagged}} flagged</b></div>
    <div style="font-size:12px;color:#334155;">${{o.summary}}</div>
  </div>`).join('');

const ablHead = '<thead><tr><th>Stage</th><th>Configuration</th><th>Cr/Sheet</th><th>Exact Acc</th><th>Safe Acc</th><th>Silent Errors</th><th>Clean Approve</th><th>Accept Prec</th><th>Review Share</th></tr></thead>';
const ablBody = '<tbody>' + DATA.ablation.map(r => `<tr>
  <td><b>${{r.stage}}</b></td><td>${{r.label}}</td><td>${{r.credits_per_marksheet}}</td>
  <td>${{r.exact_match}}/28 (${{(+r.exact_acc*100).toFixed(1)}}%)</td>
  <td>${{(+r.binary_safe_acc*100).toFixed(1)}}%</td>
  <td><b>${{r.silent_errors}}/18</b></td>
  <td>${{r.clean_approved}}/10 (${{(+r.clean_approve_rate*100).toFixed(0)}}%)</td>
  <td>${{(+r.accepted_precision*100).toFixed(1)}}%</td>
  <td>${{(+r.review_share*100).toFixed(1)}}%</td>
</tr>`).join('') + '</tbody>';
document.getElementById('abltbl').innerHTML = ablHead + ablBody;

renderCases();
</script>
</body>
</html>"""

    (DOCS_DIR / "index.html").write_text(page, encoding="utf-8")
    kb = (DOCS_DIR / "index.html").stat().st_size // 1024
    print(f"Saved {DOCS_DIR / 'index.html'} ({kb} KB) + copied assets to {ASSETS_DIR}")


if __name__ == "__main__":
    main()
