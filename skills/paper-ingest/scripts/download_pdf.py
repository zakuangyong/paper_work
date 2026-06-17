from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from paper_work.downloader import download_pdf  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Download a paper PDF from JSON metadata.")
    parser.add_argument("paper_json")
    args = parser.parse_args()

    paper = json.loads(Path(args.paper_json).read_text(encoding="utf-8"))
    if isinstance(paper, list):
        paper = paper[0]
    print(download_pdf(paper))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

