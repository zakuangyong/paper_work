from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from paper_work.discovery import fetch_arxiv  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch paper records from arXiv.")
    parser.add_argument("--query", default="")
    parser.add_argument("--category", action="append", default=[])
    parser.add_argument("--max-results", type=int, default=10)
    parser.add_argument("--days", type=int, default=None)
    parser.add_argument("--output")
    args = parser.parse_args()

    papers = fetch_arxiv(args.query, args.category, args.max_results, args.days)
    payload = json.dumps(papers, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(payload, encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

