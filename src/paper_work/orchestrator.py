from __future__ import annotations

from pathlib import Path
from typing import Any

from paper_work.analysis import analyze_method, plan_experiment, write_paper_card
from paper_work.discovery import fetch_arxiv
from paper_work.downloader import download_pdf
from paper_work.github_audit import audit_github_repo
from paper_work.links import extract_paper_links
from paper_work.paths import PROCESSED_DIR, REPORTS_DIR, safe_id
from paper_work.pdf import extract_pdf_text
from paper_work.storage import (
    add_artifact,
    connect,
    create_run,
    finish_run,
    init_db,
    update_paper_links,
    upsert_analysis,
    upsert_paper,
)


def run_pipeline(
    query: str,
    categories: list[str] | None = None,
    max_results: int = 5,
    days: int | None = None,
    download: bool = True,
    parse_pdf: bool = True,
    db_path: Path | None = None,
) -> dict[str, Any]:
    init_db(db_path)
    categories = categories or ["cs.CV"]

    with connect(db_path) as conn:
        run_id = create_run(conn, query)
        conn.commit()
        processed: list[dict[str, Any]] = []
        try:
            papers = fetch_arxiv(query=query, categories=categories, max_results=max_results, days=days)
            for paper in papers:
                result = process_paper(
                    paper,
                    download=download,
                    parse_pdf=parse_pdf,
                    db_path=db_path,
                )
                processed.append(result)
            message = f"Processed {len(processed)} papers."
            finish_run(conn, run_id, "completed", message)
            conn.commit()
            return {"run_id": run_id, "status": "completed", "message": message, "papers": processed}
        except Exception as exc:
            finish_run(conn, run_id, "failed", str(exc))
            conn.commit()
            raise


def process_paper(
    paper: dict[str, Any],
    download: bool = True,
    parse_pdf: bool = True,
    db_path: Path | None = None,
) -> dict[str, Any]:
    init_db(db_path)
    paper_id = str(paper["id"])
    parsed_text = ""
    pdf_path: Path | None = None
    parse_error: str | None = None

    with connect(db_path) as conn:
        upsert_paper(conn, paper)

        if download:
            try:
                pdf_path = download_pdf(paper)
                add_artifact(
                    conn,
                    paper_id=paper_id,
                    kind="pdf",
                    path=str(pdf_path),
                    url=str(paper.get("pdf_url") or ""),
                )
            except Exception as exc:
                parse_error = f"PDF download failed: {exc}"

        if parse_pdf and pdf_path:
            try:
                parsed_text = extract_pdf_text(pdf_path)
                text_path = PROCESSED_DIR / f"{safe_id(paper_id)}.txt"
                text_path.parent.mkdir(parents=True, exist_ok=True)
                text_path.write_text(parsed_text, encoding="utf-8")
                add_artifact(
                    conn,
                    paper_id=paper_id,
                    kind="parsed_text",
                    path=str(text_path),
                    content=parsed_text[:100_000],
                )
            except Exception as exc:
                parse_error = f"PDF parse failed: {exc}"

        links = extract_paper_links(paper, parsed_text)
        paper["project_url"] = links.project_url
        paper["code_url"] = links.code_url
        paper["dataset_urls"] = links.dataset_urls
        update_paper_links(conn, paper_id, links.project_url, links.code_url, links.dataset_urls)
        upsert_analysis(conn, paper_id, "links", links.as_dict())

        method = analyze_method(paper, parsed_text)
        upsert_analysis(conn, paper_id, "method", method)

        repro = _audit_repo_if_available(paper)
        if repro:
            upsert_analysis(conn, paper_id, "repro", repro)

        plan = plan_experiment(paper, method, repro)
        upsert_analysis(conn, paper_id, "experiment_plan", plan)

        report = write_paper_card(paper, method, repro or {}, plan)
        report_path = REPORTS_DIR / f"{safe_id(paper_id)}.md"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report, encoding="utf-8")
        add_artifact(conn, paper_id, "paper_card", path=str(report_path), content=report)

        conn.commit()

    return {
        "id": paper_id,
        "title": paper.get("title"),
        "pdf_path": str(pdf_path) if pdf_path else None,
        "project_url": links.project_url,
        "code_url": links.code_url,
        "dataset_urls": links.dataset_urls,
        "report_path": str(report_path),
        "warning": parse_error,
    }


def _audit_repo_if_available(paper: dict[str, Any]) -> dict[str, Any] | None:
    code_url = paper.get("code_url")
    if not isinstance(code_url, str) or "github.com" not in code_url.lower():
        return None
    try:
        return audit_github_repo(code_url)
    except Exception as exc:
        return {
            "repo_url": code_url,
            "reproducibility_score": 0,
            "risk_level": "unknown",
            "risk_signals": [f"GitHub audit failed: {exc}"],
        }

