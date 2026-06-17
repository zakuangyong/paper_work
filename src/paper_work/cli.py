from __future__ import annotations

import argparse
import json
from pathlib import Path

from paper_work.analysis import analyze_method, plan_experiment
from paper_work.discovery import fetch_arxiv
from paper_work.downloader import download_pdf
from paper_work.github_audit import audit_github_repo
from paper_work.links import extract_paper_links
from paper_work.orchestrator import run_pipeline
from paper_work.paths import DB_PATH
from paper_work.pdf import extract_pdf_text
from paper_work.storage import connect, get_analyses, get_paper, init_db, list_papers


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def cmd_discover(args: argparse.Namespace) -> int:
    papers = fetch_arxiv(
        query=args.query,
        categories=args.category,
        max_results=args.max_results,
        days=args.days,
    )
    if args.output:
        _write_json(Path(args.output), papers)
    else:
        print(json.dumps(papers, indent=2, ensure_ascii=False))
    return 0


def cmd_parse_pdf(args: argparse.Namespace) -> int:
    text = extract_pdf_text(Path(args.pdf))
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


def cmd_audit_repo(args: argparse.Namespace) -> int:
    audit = audit_github_repo(args.url)
    if args.output:
        _write_json(Path(args.output), audit)
    else:
        print(json.dumps(audit, indent=2, ensure_ascii=False))
    return 0


def cmd_init_db(args: argparse.Namespace) -> int:
    path = init_db(Path(args.db) if args.db else DB_PATH)
    print(f"Initialized database: {path}")
    return 0


def cmd_download_pdf(args: argparse.Namespace) -> int:
    paper = json.loads(Path(args.paper_json).read_text(encoding="utf-8"))
    if isinstance(paper, list):
        paper = paper[0]
    path = download_pdf(paper)
    print(path)
    return 0


def cmd_extract_links(args: argparse.Namespace) -> int:
    paper = json.loads(Path(args.paper_json).read_text(encoding="utf-8"))
    if isinstance(paper, list):
        paper = paper[0]
    parsed_text = Path(args.text).read_text(encoding="utf-8") if args.text else ""
    links = extract_paper_links(paper, parsed_text, include_abs_page=not args.no_abs_page)
    print(json.dumps(links.as_dict(), indent=2, ensure_ascii=False))
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    paper = json.loads(Path(args.paper_json).read_text(encoding="utf-8"))
    if isinstance(paper, list):
        paper = paper[0]
    parsed_text = Path(args.text).read_text(encoding="utf-8") if args.text else ""
    payload = analyze_method(paper, parsed_text)
    if args.output:
        _write_json(Path(args.output), payload)
    else:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    paper = json.loads(Path(args.paper_json).read_text(encoding="utf-8"))
    method = json.loads(Path(args.method_json).read_text(encoding="utf-8"))
    payload = plan_experiment(paper, method)
    if args.output:
        _write_json(Path(args.output), payload)
    else:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    result = run_pipeline(
        query=args.query,
        categories=args.category,
        max_results=args.max_results,
        days=args.days,
        download=not args.no_download,
        parse_pdf=not args.no_parse_pdf,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    init_db()
    with connect() as conn:
        papers = list_papers(conn, limit=args.limit)
    print(json.dumps(papers, indent=2, ensure_ascii=False))
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    init_db()
    with connect() as conn:
        paper = get_paper(conn, args.paper_id)
        analyses = get_analyses(conn, args.paper_id)
    print(json.dumps({"paper": paper, "analyses": analyses}, indent=2, ensure_ascii=False))
    return 0


def cmd_web(args: argparse.Namespace) -> int:
    try:
        import uvicorn  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install Web UI support with: pip install -e .[web]") from exc

    uvicorn.run("paper_work.web:app", host=args.host, port=args.port, reload=args.reload)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="paper-work")
    subparsers = parser.add_subparsers(dest="command", required=True)

    discover = subparsers.add_parser("discover", help="Fetch candidate papers from arXiv.")
    discover.add_argument("--query", default="", help="Free-text arXiv query.")
    discover.add_argument("--category", action="append", default=[], help="arXiv category, e.g. cs.CV.")
    discover.add_argument("--max-results", type=int, default=10)
    discover.add_argument("--days", type=int, default=None, help="Only keep papers from recent N days.")
    discover.add_argument("--output", help="Write JSON to this path.")
    discover.set_defaults(func=cmd_discover)

    parse_pdf = subparsers.add_parser("parse-pdf", help="Extract text from a PDF.")
    parse_pdf.add_argument("pdf")
    parse_pdf.add_argument("--output")
    parse_pdf.set_defaults(func=cmd_parse_pdf)

    audit_repo = subparsers.add_parser("audit-repo", help="Inspect a GitHub repository.")
    audit_repo.add_argument("url")
    audit_repo.add_argument("--output")
    audit_repo.set_defaults(func=cmd_audit_repo)

    init = subparsers.add_parser("init-db", help="Initialize the SQLite database.")
    init.add_argument("--db")
    init.set_defaults(func=cmd_init_db)

    download = subparsers.add_parser("download-pdf", help="Download a PDF from a paper JSON file.")
    download.add_argument("paper_json")
    download.set_defaults(func=cmd_download_pdf)

    links = subparsers.add_parser("extract-links", help="Extract project/code/dataset links.")
    links.add_argument("paper_json")
    links.add_argument("--text")
    links.add_argument("--no-abs-page", action="store_true")
    links.set_defaults(func=cmd_extract_links)

    analyze = subparsers.add_parser("analyze", help="Analyze a parsed paper with LLM fallback.")
    analyze.add_argument("paper_json")
    analyze.add_argument("--text")
    analyze.add_argument("--output")
    analyze.set_defaults(func=cmd_analyze)

    plan = subparsers.add_parser("plan", help="Create a minimal experiment plan.")
    plan.add_argument("paper_json")
    plan.add_argument("method_json")
    plan.add_argument("--output")
    plan.set_defaults(func=cmd_plan)

    run = subparsers.add_parser("run", help="Run the full discovery-to-report pipeline.")
    run.add_argument("--query", required=True)
    run.add_argument("--category", action="append", default=[])
    run.add_argument("--max-results", type=int, default=5)
    run.add_argument("--days", type=int, default=None)
    run.add_argument("--no-download", action="store_true")
    run.add_argument("--no-parse-pdf", action="store_true")
    run.set_defaults(func=cmd_run)

    list_cmd = subparsers.add_parser("list", help="List papers in the local database.")
    list_cmd.add_argument("--limit", type=int, default=20)
    list_cmd.set_defaults(func=cmd_list)

    show = subparsers.add_parser("show", help="Show one paper and its analyses.")
    show.add_argument("paper_id")
    show.set_defaults(func=cmd_show)

    web = subparsers.add_parser("web", help="Start the Web UI.")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=8765)
    web.add_argument("--reload", action="store_true")
    web.set_defaults(func=cmd_web)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
