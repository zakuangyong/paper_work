from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from paper_work.paths import DB_PATH, ensure_workspace


SCHEMA = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS papers (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  authors_json TEXT NOT NULL,
  summary TEXT NOT NULL,
  published TEXT,
  updated TEXT,
  categories_json TEXT NOT NULL,
  primary_category TEXT,
  abs_url TEXT,
  pdf_url TEXT,
  project_url TEXT,
  code_url TEXT,
  dataset_urls_json TEXT DEFAULT '[]',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS artifacts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  paper_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  path TEXT,
  url TEXT,
  content TEXT,
  metadata_json TEXT DEFAULT '{}',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (paper_id) REFERENCES papers(id)
);

CREATE TABLE IF NOT EXISTS analyses (
  paper_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (paper_id, kind),
  FOREIGN KEY (paper_id) REFERENCES papers(id)
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  query TEXT,
  status TEXT NOT NULL,
  message TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> bool:
        try:
            super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()
        return False


def connect(path: Path | None = None) -> sqlite3.Connection:
    ensure_workspace()
    conn = sqlite3.connect(path or DB_PATH, factory=ClosingConnection)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: Path | None = None) -> Path:
    db_path = path or DB_PATH
    ensure_workspace()
    with connect(db_path) as conn:
        conn.executescript(SCHEMA)
    return db_path


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def upsert_paper(conn: sqlite3.Connection, paper: dict[str, Any]) -> None:
    conn.execute(
        """
        INSERT INTO papers (
          id, title, authors_json, summary, published, updated, categories_json,
          primary_category, abs_url, pdf_url, project_url, code_url, dataset_urls_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
          title=excluded.title,
          authors_json=excluded.authors_json,
          summary=excluded.summary,
          published=excluded.published,
          updated=excluded.updated,
          categories_json=excluded.categories_json,
          primary_category=excluded.primary_category,
          abs_url=excluded.abs_url,
          pdf_url=excluded.pdf_url,
          project_url=COALESCE(excluded.project_url, papers.project_url),
          code_url=COALESCE(excluded.code_url, papers.code_url),
          dataset_urls_json=excluded.dataset_urls_json,
          updated_at=CURRENT_TIMESTAMP
        """,
        (
            paper["id"],
            paper.get("title", ""),
            _json(paper.get("authors", [])),
            paper.get("summary", ""),
            paper.get("published"),
            paper.get("updated"),
            _json(paper.get("categories", [])),
            paper.get("primary_category"),
            paper.get("abs_url"),
            paper.get("pdf_url"),
            paper.get("project_url"),
            paper.get("code_url"),
            _json(paper.get("dataset_urls", [])),
        ),
    )


def add_artifact(
    conn: sqlite3.Connection,
    paper_id: str,
    kind: str,
    path: str | None = None,
    url: str | None = None,
    content: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    conn.execute(
        """
        INSERT INTO artifacts (paper_id, kind, path, url, content, metadata_json)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (paper_id, kind, path, url, content, _json(metadata or {})),
    )


def upsert_analysis(
    conn: sqlite3.Connection,
    paper_id: str,
    kind: str,
    payload: dict[str, Any],
) -> None:
    conn.execute(
        """
        INSERT INTO analyses (paper_id, kind, payload_json)
        VALUES (?, ?, ?)
        ON CONFLICT(paper_id, kind) DO UPDATE SET
          payload_json=excluded.payload_json,
          created_at=CURRENT_TIMESTAMP
        """,
        (paper_id, kind, _json(payload)),
    )


def update_paper_links(
    conn: sqlite3.Connection,
    paper_id: str,
    project_url: str | None,
    code_url: str | None,
    dataset_urls: list[str],
) -> None:
    conn.execute(
        """
        UPDATE papers
        SET project_url=COALESCE(?, project_url),
            code_url=COALESCE(?, code_url),
            dataset_urls_json=?,
            updated_at=CURRENT_TIMESTAMP
        WHERE id=?
        """,
        (project_url, code_url, _json(dataset_urls), paper_id),
    )


def create_run(conn: sqlite3.Connection, query: str) -> int:
    cursor = conn.execute(
        "INSERT INTO pipeline_runs (query, status) VALUES (?, 'running')",
        (query,),
    )
    return int(cursor.lastrowid)


def finish_run(conn: sqlite3.Connection, run_id: int, status: str, message: str) -> None:
    conn.execute(
        "UPDATE pipeline_runs SET status=?, message=? WHERE id=?",
        (status, message, run_id),
    )


def list_papers(conn: sqlite3.Connection, limit: int = 50) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT * FROM papers ORDER BY published DESC, updated_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [_decode_paper(row) for row in rows]


def get_paper(conn: sqlite3.Connection, paper_id: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM papers WHERE id=?", (paper_id,)).fetchone()
    return _decode_paper(row) if row else None


def get_analyses(conn: sqlite3.Connection, paper_id: str) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT kind, payload_json FROM analyses WHERE paper_id=?",
        (paper_id,),
    ).fetchall()
    return {row["kind"]: json.loads(row["payload_json"]) for row in rows}


def recent_runs(conn: sqlite3.Connection, limit: int = 10) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT * FROM pipeline_runs ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(row) for row in rows]


def _decode_paper(row: sqlite3.Row) -> dict[str, Any]:
    paper = dict(row)
    paper["authors"] = json.loads(paper.pop("authors_json") or "[]")
    paper["categories"] = json.loads(paper.pop("categories_json") or "[]")
    paper["dataset_urls"] = json.loads(paper.pop("dataset_urls_json") or "[]")
    return paper
