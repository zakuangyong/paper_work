from __future__ import annotations

import json

from paper_work.orchestrator import run_pipeline
from paper_work.storage import connect, get_analyses, get_paper, init_db, list_papers, recent_runs

try:
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import HTMLResponse, JSONResponse
except ImportError as exc:  # pragma: no cover
    raise RuntimeError("Install Web UI support with: pip install -e .[web]") from exc


app = FastAPI(title="paper_work")


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return HTML


@app.get("/api/state")
def api_state() -> JSONResponse:
    init_db()
    with connect() as conn:
        return JSONResponse(
            {
                "papers": list_papers(conn, limit=100),
                "runs": recent_runs(conn, limit=10),
            }
        )


@app.get("/api/papers/{paper_id}")
def api_paper(paper_id: str) -> JSONResponse:
    init_db()
    with connect() as conn:
        paper = get_paper(conn, paper_id)
        if paper is None:
            raise HTTPException(status_code=404, detail="Paper not found")
        analyses = get_analyses(conn, paper_id)
    return JSONResponse({"paper": paper, "analyses": analyses})


@app.post("/api/run")
async def api_run(request: Request) -> JSONResponse:
    payload = await request.json()
    query = str(payload.get("query") or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")
    categories = payload.get("categories") or ["cs.CV"]
    max_results = int(payload.get("max_results") or 3)
    result = run_pipeline(
        query=query,
        categories=categories,
        max_results=max(1, min(max_results, 20)),
        days=payload.get("days"),
        download=bool(payload.get("download", True)),
        parse_pdf=bool(payload.get("parse_pdf", True)),
    )
    return JSONResponse(result)


HTML = r"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>paper_work</title>
  <style>
    :root {
      color-scheme: light;
      --ink: #172026;
      --muted: #5b6670;
      --line: #d8dee4;
      --paper: #f7f8f5;
      --surface: #ffffff;
      --accent: #1f7a6b;
      --accent-strong: #14584e;
      --amber: #b65f00;
      --blue: #2f5fa7;
      --rose: #9b3557;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      background: var(--paper);
      color: var(--ink);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
    }
    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      padding: 18px 28px;
      border-bottom: 1px solid var(--line);
      background: var(--surface);
    }
    h1 {
      margin: 0;
      font-size: 22px;
      line-height: 1.2;
      font-weight: 720;
    }
    main {
      display: grid;
      grid-template-columns: 380px minmax(0, 1fr);
      min-height: calc(100vh - 68px);
    }
    aside {
      border-right: 1px solid var(--line);
      background: #fbfbf8;
      padding: 20px;
    }
    section {
      padding: 22px 28px;
      min-width: 0;
    }
    label {
      display: block;
      margin: 14px 0 6px;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
    }
    input, select {
      width: 100%;
      min-height: 38px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 8px 10px;
      background: var(--surface);
      color: var(--ink);
      font: inherit;
    }
    .row {
      display: grid;
      grid-template-columns: 1fr 110px;
      gap: 10px;
      align-items: end;
    }
    .toggles {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin: 12px 0;
    }
    .toggle {
      display: flex;
      align-items: center;
      gap: 8px;
      min-height: 36px;
      padding: 8px 10px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--surface);
      color: var(--muted);
      font-size: 13px;
    }
    .toggle input { width: auto; min-height: auto; }
    button {
      width: 100%;
      min-height: 40px;
      border: 0;
      border-radius: 6px;
      padding: 9px 12px;
      background: var(--accent);
      color: white;
      font-weight: 700;
      cursor: pointer;
    }
    button:hover { background: var(--accent-strong); }
    button:disabled { opacity: .55; cursor: wait; }
    .status {
      margin-top: 12px;
      color: var(--muted);
      font-size: 13px;
      line-height: 1.45;
      min-height: 20px;
    }
    .metrics {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }
    .metric {
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--surface);
      padding: 14px;
    }
    .metric b {
      display: block;
      font-size: 24px;
      line-height: 1.1;
    }
    .metric span {
      color: var(--muted);
      font-size: 12px;
      font-weight: 650;
      text-transform: uppercase;
    }
    .workspace {
      display: grid;
      grid-template-columns: minmax(0, 1.15fr) minmax(320px, .85fr);
      gap: 18px;
      align-items: start;
    }
    .panel {
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--surface);
      overflow: hidden;
    }
    .panel h2 {
      margin: 0;
      padding: 13px 14px;
      border-bottom: 1px solid var(--line);
      font-size: 14px;
      line-height: 1.2;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }
    th, td {
      padding: 11px 12px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
      font-size: 13px;
    }
    th {
      color: var(--muted);
      font-size: 11px;
      text-transform: uppercase;
      background: #fafafa;
    }
    tr { cursor: pointer; }
    tr:hover td { background: #f4f9f7; }
    .title-cell {
      overflow-wrap: anywhere;
      font-weight: 650;
    }
    .tag {
      display: inline-flex;
      align-items: center;
      min-height: 22px;
      padding: 2px 7px;
      border-radius: 999px;
      color: white;
      font-size: 12px;
      font-weight: 700;
      background: var(--blue);
    }
    .tag.amber { background: var(--amber); }
    .tag.rose { background: var(--rose); }
    .detail {
      padding: 14px;
      font-size: 13px;
      line-height: 1.5;
    }
    .detail h3 {
      margin: 14px 0 6px;
      font-size: 13px;
      text-transform: uppercase;
      color: var(--muted);
    }
    .detail pre {
      overflow: auto;
      max-height: 300px;
      padding: 10px;
      border-radius: 6px;
      background: #101820;
      color: #e8edf1;
      font-size: 12px;
    }
    a { color: var(--accent-strong); }
    @media (max-width: 980px) {
      main, .workspace { grid-template-columns: 1fr; }
      aside { border-right: 0; border-bottom: 1px solid var(--line); }
      .metrics { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <h1>paper_work</h1>
    <span id="clock" class="status"></span>
  </header>
  <main>
    <aside>
      <form id="run-form">
        <label for="query">Query</label>
        <input id="query" name="query" value="3D reconstruction" autocomplete="off">
        <div class="row">
          <div>
            <label for="category">Category</label>
            <select id="category">
              <option value="cs.CV">cs.CV</option>
              <option value="cs.LG">cs.LG</option>
              <option value="cs.GR">cs.GR</option>
              <option value="eess.IV">eess.IV</option>
              <option value="cs.RO">cs.RO</option>
            </select>
          </div>
          <div>
            <label for="max-results">Count</label>
            <input id="max-results" type="number" min="1" max="20" value="3">
          </div>
        </div>
        <div class="toggles">
          <label class="toggle"><input id="download" type="checkbox" checked> PDF</label>
          <label class="toggle"><input id="parse-pdf" type="checkbox" checked> Parse</label>
        </div>
        <button id="run-button" type="submit">Run Pipeline</button>
        <div id="status" class="status"></div>
      </form>
    </aside>
    <section>
      <div class="metrics">
        <div class="metric"><b id="paper-count">0</b><span>Papers</span></div>
        <div class="metric"><b id="code-count">0</b><span>Code Links</span></div>
        <div class="metric"><b id="run-count">0</b><span>Runs</span></div>
      </div>
      <div class="workspace">
        <div class="panel">
          <h2>Paper Queue</h2>
          <table>
            <thead>
              <tr><th style="width:52%">Title</th><th>Area</th><th style="width:95px">Code</th></tr>
            </thead>
            <tbody id="papers"></tbody>
          </table>
        </div>
        <div class="panel">
          <h2>Selected Paper</h2>
          <div id="detail" class="detail">Select a paper.</div>
        </div>
      </div>
    </section>
  </main>
  <script>
    const state = { papers: [], runs: [] };
    const $ = (id) => document.getElementById(id);

    function fmt(value) {
      return value ? String(value) : "";
    }

    async function refresh() {
      const res = await fetch("/api/state");
      const data = await res.json();
      state.papers = data.papers || [];
      state.runs = data.runs || [];
      $("paper-count").textContent = state.papers.length;
      $("code-count").textContent = state.papers.filter(p => p.code_url).length;
      $("run-count").textContent = state.runs.length;
      renderPapers();
    }

    function renderPapers() {
      $("papers").innerHTML = state.papers.map(p => `
        <tr onclick="loadPaper('${p.id.replaceAll("'", "\\'")}')">
          <td class="title-cell">${escapeHtml(p.title)}</td>
          <td><span class="tag">${escapeHtml(p.primary_category || "paper")}</span></td>
          <td>${p.code_url ? '<span class="tag amber">found</span>' : '<span class="tag rose">none</span>'}</td>
        </tr>
      `).join("");
    }

    async function loadPaper(id) {
      const res = await fetch(`/api/papers/${encodeURIComponent(id)}`);
      const data = await res.json();
      const p = data.paper;
      const method = data.analyses.method || {};
      const plan = data.analyses.experiment_plan || {};
      $("detail").innerHTML = `
        <strong>${escapeHtml(p.title)}</strong>
        <p>${escapeHtml(p.summary || "")}</p>
        <h3>Links</h3>
        <p>${link(p.abs_url, "arXiv")} ${link(p.pdf_url, "PDF")} ${link(p.project_url, "Project")} ${link(p.code_url, "Code")}</p>
        <h3>Method</h3>
        <p>${escapeHtml(method.one_sentence_method || "")}</p>
        <h3>Validation</h3>
        <p>${escapeHtml(plan.goal || "")}</p>
        <h3>Structured Analysis</h3>
        <pre>${escapeHtml(JSON.stringify(data.analyses, null, 2))}</pre>
      `;
    }

    function link(url, label) {
      return url ? `<a href="${escapeHtml(url)}" target="_blank" rel="noreferrer">${label}</a>` : "";
    }

    function escapeHtml(value) {
      return fmt(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
    }

    $("run-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      $("run-button").disabled = true;
      $("status").textContent = "Running...";
      try {
        const payload = {
          query: $("query").value,
          categories: [$("category").value],
          max_results: Number($("max-results").value),
          download: $("download").checked,
          parse_pdf: $("parse-pdf").checked
        };
        const res = await fetch("/api/run", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Pipeline failed");
        $("status").textContent = data.message || "Completed.";
        await refresh();
      } catch (err) {
        $("status").textContent = err.message;
      } finally {
        $("run-button").disabled = false;
      }
    });

    $("clock").textContent = new Date().toLocaleString();
    refresh();
  </script>
</body>
</html>
"""

