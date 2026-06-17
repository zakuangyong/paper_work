from __future__ import annotations

from pathlib import Path


def extract_pdf_text(path: Path) -> str:
    try:
        import fitz  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install PDF support with: pip install -e .[pdf]") from exc

    chunks: list[str] = []
    with fitz.open(path) as doc:
        for page_number, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            chunks.append(f"\n\n[page {page_number}]\n{text}")
    return "".join(chunks).strip()

