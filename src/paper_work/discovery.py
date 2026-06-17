from __future__ import annotations

import datetime as dt
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ARXIV_API = "https://export.arxiv.org/api/query"
ATOM = {"atom": "http://www.w3.org/2005/Atom"}


def _build_search_query(query: str, categories: list[str]) -> str:
    parts = []
    if query:
        parts.append(f'all:"{query}"')
    if categories:
        cat_query = " OR ".join(f"cat:{category}" for category in categories)
        parts.append(f"({cat_query})")
    return " AND ".join(parts) if parts else "cat:cs.CV"


def _text(entry: ET.Element, name: str) -> str:
    value = entry.find(f"atom:{name}", ATOM)
    return " ".join(value.text.split()) if value is not None and value.text else ""


def fetch_arxiv(
    query: str = "",
    categories: list[str] | None = None,
    max_results: int = 10,
    days: int | None = None,
) -> list[dict[str, object]]:
    categories = categories or ["cs.CV"]
    params = {
        "search_query": _build_search_query(query, categories),
        "start": "0",
        "max_results": str(max_results),
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    url = f"{ARXIV_API}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as response:
        xml = response.read()

    root = ET.fromstring(xml)
    cutoff = None
    if days is not None:
        cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)

    papers: list[dict[str, object]] = []
    for entry in root.findall("atom:entry", ATOM):
        published_raw = _text(entry, "published")
        published = dt.datetime.fromisoformat(published_raw.replace("Z", "+00:00"))
        if cutoff and published < cutoff:
            continue

        links = {
            link.attrib.get("title", link.attrib.get("type", "link")): link.attrib.get("href")
            for link in entry.findall("atom:link", ATOM)
        }
        paper_categories = [
            category.attrib["term"]
            for category in entry.findall("atom:category", ATOM)
            if "term" in category.attrib
        ]
        papers.append(
            {
                "id": _text(entry, "id").rsplit("/", 1)[-1],
                "title": _text(entry, "title"),
                "authors": [
                    _text(author, "name") for author in entry.findall("atom:author", ATOM)
                ],
                "summary": _text(entry, "summary"),
                "published": published_raw,
                "updated": _text(entry, "updated"),
                "categories": paper_categories,
                "primary_category": paper_categories[0] if paper_categories else None,
                "abs_url": _text(entry, "id"),
                "pdf_url": links.get("pdf"),
            }
        )
    return papers

