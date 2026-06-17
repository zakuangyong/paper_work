from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from paper_work.github_audit import audit_github_repo  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a GitHub repository for repro signals.")
    parser.add_argument("url")
    parser.add_argument("--output")
    args = parser.parse_args()

    audit = audit_github_repo(args.url)
    payload = json.dumps(audit, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(payload, encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

