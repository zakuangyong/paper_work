# paper_work

`paper_work` is a skills-based research workflow for discovering CV / 3D papers, extracting structured summaries, auditing reproducibility, and planning fast validation experiments.

The first version focuses on:

- arXiv discovery for `cs.CV`, `cs.LG`, `cs.GR`, `eess.IV`, and related keywords.
- Automatic PDF download and text ingestion.
- Project, code, and dataset link extraction.
- SQLite storage for papers, artifacts, analyses, runs, and reports.
- OpenAI-compatible LLM analysis with rule-based fallbacks.
- Full discovery-to-report orchestration.
- Optional local Web UI.
- CV / 3D method analysis schemas.
- GitHub repository reproducibility checks.
- Minimal experiment planning and report templates.

## Layout

```text
skills/
  paper-discovery/           Find and normalize candidate papers.
  paper-ingest/              Download or parse paper artifacts.
  cv-method-analyzer/        Extract method structure for CV and 3D papers.
  reproducibility-auditor/   Inspect code, weights, data, and engineering risk.
  experiment-planner/        Create minimal validation plans.
  report-writer/             Produce paper cards and validation reports.
src/paper_work/              Shared Python helpers and CLI.
data/                        Local raw and processed artifacts.
reports/                     Generated notes and validation reports.
configs/                     Project configuration.
```

## Quick Start

```powershell
cd E:\work\paper_work
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[pdf,web,llm]
paper-work init-db
paper-work run --query "3D Gaussian Splatting segmentation" --category cs.CV --max-results 3
paper-work web
```

Use skill folders as agent instructions. Scripts inside skills are intentionally plain Python so they can also be called by workers or scheduled jobs.

## Pipeline

```text
paper-discovery
  -> paper-ingest
  -> cv-method-analyzer
  -> reproducibility-auditor
  -> experiment-planner
  -> report-writer
```

`paper-work run` executes the full chain:

1. Query arXiv.
2. Store paper records in SQLite.
3. Download PDFs into `data/raw/pdfs`.
4. Parse PDF text into `data/processed`.
5. Extract project, code, and dataset links from abstracts, PDFs, and arXiv pages.
6. Generate method analysis through the LLM layer or rule-based fallback.
7. Audit GitHub repositories when found.
8. Generate minimal validation plans and Markdown paper cards in `reports`.

LLM configuration is optional. Copy the example config and fill the `[llm]` section:

```powershell
Copy-Item configs\pipeline.example.toml configs\pipeline.toml
```

```toml
[llm]
provider = "openai"
model = "gpt-4.1-mini"
api_key = "sk-..."
base_url = "https://api.openai.com/v1"
```

`configs/pipeline.toml` is ignored by git. You can also point to another config with `PAPER_WORK_CONFIG`. Environment variables `OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_BASE_URL`, and `OPENAI_PROVIDER` still override the config file when set.

Without an API key, the pipeline still runs and produces conservative rule-based outputs.

## Commands

```powershell
paper-work discover --query "3D reconstruction" --category cs.CV --max-results 5
paper-work run --query "3D segmentation" --category cs.CV --max-results 3
paper-work list
paper-work show 2606.18250v1
paper-work web --port 8765
```
