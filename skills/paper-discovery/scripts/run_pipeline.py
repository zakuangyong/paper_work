from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from paper_work.orchestrator import run_pipeline  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run discovery-to-report pipeline.")
    parser.add_argument("--query", required=True)
    parser.add_argument("--category", action="append", default=["cs.CV"])
    parser.add_argument("--max-results", type=int, default=3)
    parser.add_argument("--no-download", action="store_true")
    parser.add_argument("--no-parse-pdf", action="store_true")
    args = parser.parse_args()

    result = run_pipeline(
        query=args.query,
        categories=args.category,
        max_results=args.max_results,
        download=not args.no_download,
        parse_pdf=not args.no_parse_pdf,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

