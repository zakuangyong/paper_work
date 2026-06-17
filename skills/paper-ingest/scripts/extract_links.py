from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from paper_work.links import extract_paper_links  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract project, code, and dataset links.")
    parser.add_argument("paper_json")
    parser.add_argument("--text")
    args = parser.parse_args()

    paper = json.loads(Path(args.paper_json).read_text(encoding="utf-8"))
    if isinstance(paper, list):
        paper = paper[0]
    parsed_text = Path(args.text).read_text(encoding="utf-8") if args.text else ""
    print(json.dumps(extract_paper_links(paper, parsed_text).as_dict(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

