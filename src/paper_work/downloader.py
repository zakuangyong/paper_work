from __future__ import annotations

import urllib.request
from pathlib import Path

from paper_work.paths import RAW_DIR, safe_id


def download_pdf(
    paper: dict[str, object],
    output_dir: Path | None = None,
    timeout: int = 120,
) -> Path:
    pdf_url = paper.get("pdf_url")
    if not isinstance(pdf_url, str) or not pdf_url:
        raise ValueError(f"Paper {paper.get('id')} has no pdf_url")

    output_dir = output_dir or RAW_DIR / "pdfs"
    output_dir.mkdir(parents=True, exist_ok=True)
    paper_id = safe_id(str(paper.get("id", "paper")))
    output_path = output_dir / f"{paper_id}.pdf"

    request = urllib.request.Request(pdf_url, headers={"User-Agent": "paper_work/0.1"})
    tmp_path = output_path.with_suffix(".pdf.tmp")
    total = 0
    with urllib.request.urlopen(request, timeout=timeout) as response:
        content_type = response.headers.get("Content-Type", "")
        first = response.read(5)
        if not first.startswith(b"%PDF"):
            raise RuntimeError(f"Downloaded content is not a PDF: {content_type}")
        with tmp_path.open("wb") as handle:
            handle.write(first)
            total += len(first)
            while True:
                chunk = response.read(1024 * 256)
                if not chunk:
                    break
                handle.write(chunk)
                total += len(chunk)
    if total <= 5:
        raise RuntimeError(f"Downloaded content is not a PDF: {content_type}")
    tmp_path.replace(output_path)
    return output_path
