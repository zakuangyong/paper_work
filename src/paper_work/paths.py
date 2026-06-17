from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
DB_PATH = DATA_DIR / "paper_work.sqlite3"


def ensure_workspace() -> None:
    for path in [RAW_DIR, PROCESSED_DIR, REPORTS_DIR, RAW_DIR / "pdfs"]:
        path.mkdir(parents=True, exist_ok=True)


def safe_id(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in ".-_" else "_" for ch in value)

